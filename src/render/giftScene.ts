// Yılbaşı sandığı sahnesinin çevresi (ui/giftBox.ts; erken erişim, 2026-12-10, kullanıcı: "arkadaki ağaçlar kötü duruyor; ağaçları ve
// genel sahneyi iyileştir, çok ağır olmasın ama güzel görünsün"). Ormanın içinde, vadiye bakan karlı açıklık:
// - Gök tek gölgelendiricide: ufukta pus, tepede lacivert, ay (hale ve disk) ve kutup ışığı; yıldızlar ayrı noktalar (göz kırpar).
// - İki sıra uzak karlı dağ (yüzleri aya göre açık/koyu, eteği pusta), inişli çıkışlı karlı zemin: açıklık (6,5 m) düz, yanlar tepe,
//   arkada vadi; ağaç diplerinde kar yığını ve mavi gölge, fenerin dibinde sıcak beyaz (köşe rengine pişmiş); döşenen kar dokusu.
// - Ladinler beş çeşit: çok katlı, dal uçları sarkık, karı katların üstünde, altları koyu; örnekli (çeşit başına bir çizim).
// - Işık zincirli, süslü ve yıldızlı yılbaşı ağacı; sıcak ışıklı fener direği ve dibinde karla örtülü eski sandıklar; kayalar; vadide
//   sis; karda parıltı.
// Bedel (2026-12-10, 844×390, 3× piksel): Orta/Yüksek ~73 bin üçgen ve 27 çizim, Düşük ~50 bin ve 19 (yan tepe ve vadide daha az
// ağaç, sis ve parıltı yok). Gerçek ışık yalnız fenerde, gölge yok. Gök ve dağlar opak çizimlerin sonunda (önü kapalı pikselde
// çalışmaz). İşlemci 4× yavaşken kare başına +0,6–0,8 ms; masaüstü ekran kartında 0,15–0,25 ms.

import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

type V3 = [number, number, number];
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;

/** Uzağın pus rengi: sis, göğün ufku ve dağların eteği aynı renk (ayrım görünmesin). */
export const GIFT_HAZE = 0x3a5487;
/** Sahnenin sisi (giftBox kurar): açıklık berrak, yan tepeler hafif, vadi ve ötesi pusta. */
export const GIFT_FOG: [number, number] = [22, 92];
/** Kameranın bekleme yeri (giftBox camPos): vadinin açısı buna göre. */
const CAM_Z = 11;

function rng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  };
}

const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** Yumuşak yuvarlak leke (parıltı, sis, ampul). */
function softDot(hard: number): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(hard, 'rgba(255,255,255,0.7)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ------------------------------------------------------------------ zemin

/** Döşenen kar dokusu (256 px, kenarları birleşir): rüzgâr dalgaları, soluk lekeler, ince tane. Zeminin rengiyle çarpılır. */
function snowTile(): THREE.CanvasTexture {
  const S = 256;
  const c = document.createElement('canvas');
  c.width = c.height = S;
  const x = c.getContext('2d')!;
  x.fillStyle = '#f6f8fc';
  x.fillRect(0, 0, S, S);
  const r = rng(61);
  const wrap = (draw: (ox: number, oy: number) => void) => {
    for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) draw(ox, oy);
  };
  // Soluk lekeler (biraz mavi, biraz koyu)
  for (let i = 0; i < 26; i++) {
    const px = r() * S;
    const py = r() * S;
    const rad = 18 + r() * 46;
    const a = 0.05 + r() * 0.07;
    wrap((ox, oy) => {
      const g = x.createRadialGradient(px + ox, py + oy, 0, px + ox, py + oy, rad);
      g.addColorStop(0, `rgba(170, 186, 222, ${a})`);
      g.addColorStop(1, 'rgba(170, 186, 222, 0)');
      x.fillStyle = g;
      x.fillRect(px + ox - rad, py + oy - rad, rad * 2, rad * 2);
    });
  }
  // Rüzgâr dalgaları: soldan sağa uzanan ince çizgiler (bir yanı koyu, bir yanı açık)
  x.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const y0 = r() * S;
    const amp = 4 + r() * 10;
    const ph = r() * Math.PI * 2;
    const len = 0.35 + r() * 0.5;
    const start = r() * S;
    for (const [dy, col] of [[0, 'rgba(150, 168, 210, 0.11)'], [2.2, 'rgba(255, 255, 255, 0.32)']] as const) {
      wrap((ox, oy) => {
        x.strokeStyle = col;
        x.lineWidth = 2.8;
        x.beginPath();
        for (let k = 0; k <= 24; k++) {
          const u = start + (k / 24) * len * S;
          const yy = y0 + dy + Math.sin((u / S) * Math.PI * 4 + ph) * amp;
          if (k === 0) x.moveTo(u + ox, yy + oy);
          else x.lineTo(u + ox, yy + oy);
        }
        x.stroke();
      });
    }
  }
  // İnce tane
  for (let i = 0; i < 900; i++) {
    const v = r();
    x.fillStyle = v < 0.5 ? `rgba(160, 176, 214, ${0.12 + r() * 0.15})` : `rgba(255, 255, 255, ${0.4 + r() * 0.5})`;
    x.fillRect(r() * S, r() * S, 1, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 4;
  return t;
}

/** Vadinin ağırlığı: sandığın tam arkasında (−z) 1, yanlarda söner. */
function valleyW(x: number, z: number): number {
  const phi = Math.atan2(x, -z);
  return Math.exp(-((phi / 0.78) ** 2));
}

/** Zeminin yüksekliği (m): açıklık (6,5 m) düz; çevresi hafif çanak, yanlarda tepeler, arkada vadiye iniş. */
export function giftGround(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const v = valleyW(x, z);
  const und = (0.15 * Math.sin(x * 0.53 + 0.7) * Math.sin(z * 0.41 - 0.4) + 0.07 * Math.sin(x * 1.21 + z * 0.87 + 2.1)) * smooth(6.5, 11, d);
  const rim = 0.75 * smooth(6.5, 20, d) * (1 - 0.7 * v);
  const side = (1 - v) * smooth(15, 55, d) * (4.6 + 1.8 * Math.sin(Math.atan2(z, x) * 3.3 + 1.1)) * (1 - smooth(-2, 12, z));
  const drop = v * (-9 * smooth(18, 62, d) - 6 * smooth(62, 108, d));
  return und + rim + side + drop;
}

interface Tree { x: number; z: number; h: number; v: number; rot: number; lean: number }

/** Zemin: kutupsal ızgara (yakında sık), renk ağaç diplerinde gölgeli; ağaç diplerinde kar yığını. */
function groundMesh(trees: Tree[], warm: { x: number; z: number }[]): THREE.Mesh {
  const R = 112;
  const NR = 38;
  const NS = 84;
  const near = trees.filter((t) => Math.hypot(t.x, t.z) < 46);
  const mound = (x: number, z: number): number => {
    let m = 0;
    for (const t of near) {
      const s = t.h / 6;
      const dd = (x - t.x) ** 2 + (z - t.z) ** 2;
      m += 0.28 * s * Math.exp(-dd / (1.1 * s * s + 0.2));
    }
    return m;
  };
  const pos: number[] = [];
  const col: number[] = [];
  const uv: number[] = [];
  const snow = new THREE.Color(0xeef3fa);
  const blue = new THREE.Color(0xa7b7d6);
  const warmSnow = new THREE.Color(0xfff0dc);
  const c = new THREE.Color();
  for (let j = 0; j <= NR; j++) {
    const r = R * (j / NR) ** 1.85;
    for (let i = 0; i < NS; i++) {
      const a = (i / NS) * TAU + (j % 2 ? Math.PI / NS : 0);
      const x = Math.cos(a) * r;
      const z = Math.sin(a) * r;
      pos.push(x, giftGround(x, z) + mound(x, z), z);
      uv.push(x / 9, z / 9);
      // Ağaç dibinde gölge (ay sol arkadan: gölge sağ öne biraz kayık), hafif dalga
      let sh = 0;
      for (const t of near) {
        const s = t.h / 6;
        const dd = (x - t.x - 0.35 * s) ** 2 + (z - t.z - 0.3 * s) ** 2;
        sh = Math.max(sh, Math.exp(-dd / (1.8 * s * s + 0.3)));
      }
      let lit = 0;
      for (const w of warm) lit = Math.max(lit, Math.exp(-((x - w.x) ** 2 + (z - w.z) ** 2) / 9));
      // Fenerin ve süslü ağacın dibinde kar sıcak beyaz (mavi ay ışığıyla karışınca pembeleşmesin)
      c.copy(snow).lerp(blue, 0.55 * sh * (1 - lit)).lerp(warmSnow, 0.6 * lit);
      // Ön taraf (kameraya yakın) gölgede: göz sandığa gider, alttaki düğmeler ve sonuç kartı karla yarışmaz
      const k = (0.97 + 0.03 * Math.sin(x * 2.3 + z * 1.7)) * (1 - 0.2 * smooth(0.5, 6, z - 0.12 * Math.abs(x)));
      col.push(c.r * k, c.g * k, c.b * k);
    }
  }
  const idx: number[] = [];
  for (let j = 0; j < NR; j++) {
    for (let i = 0; i < NS; i++) {
      const a = j * NS + i;
      const b = j * NS + ((i + 1) % NS);
      const c2 = (j + 1) * NS + i;
      const d2 = (j + 1) * NS + ((i + 1) % NS);
      idx.push(a, b, c2, b, d2, c2);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, map: snowTile() }));
  m.name = 'kar';
  return m;
}

// ------------------------------------------------------------------ ladin

interface SpruceOpt { seed: number; tiers: number; tips: number; radius: number; droop: number; snow: number; inner: boolean }
interface TierInfo { x: number; z: number; y: number; r: number; droop: number }

const C_SNOW = [0xeef4fd, 0xe0eaf8, 0xd2def2];
const C_NEEDLE = [0x2a5644, 0x2f5f4a, 0x24503e, 0x31614b];
const C_TIP = 0x3b7259;
const C_UNDER = 0x15322a;

/**
 * Ladin (birim yükseklik, dibi y = 0): gövde ve katlar. Her kat yıldız biçimli bir etek: uçlar sarkık, aralar içeride; üst yüzü
 * gövdeye yakın yerde çoğunlukla karlı, uçlara doğru öbek öbek; alt yüzü koyu. Katlar rastgele döner ve biraz kayar (dümdüz koni
 * olmasın). Kuzey ladini oranı: genişlik yüksekliğin ~yarısı.
 */
function spruceGeo(o: SpruceOpt): { geo: THREE.BufferGeometry; tiers: TierInfo[] } {
  const r = rng(o.seed);
  const pos: number[] = [];
  const col: number[] = [];
  const c = new THREE.Color();
  const pick = (a: number[]) => a[Math.floor(r() * a.length)];
  /** up: +1 yüzün normali yukarı (dışa), −1 aşağı; sarım ona göre çevrilir. */
  const tri = (a: V3, b: V3, d: V3, color: number, up: number) => {
    const ux = b[0] - a[0];
    const uz = b[2] - a[2];
    const vx = d[0] - a[0];
    const vz = d[2] - a[2];
    const ny = uz * vx - ux * vz;
    const [p, q] = ny * up >= 0 ? [b, d] : [d, b];
    pos.push(...a, ...p, ...q);
    c.setHex(color);
    for (let k = 0; k < 3; k++) col.push(c.r, c.g, c.b);
  };
  const tiers: TierInfo[] = [];
  let ox = 0;
  let oz = 0;
  for (let i = 0; i < o.tiers; i++) {
    const t = i / (o.tiers - 1);
    const yb = 0.11 + 0.74 * t + (r() - 0.5) * 0.015;
    const R = Math.max(0.035, o.radius * (1 - 0.88 * t) ** 1.05 * (0.9 + 0.2 * r()));
    const hh = 0.16 - 0.05 * t;
    ox += (r() - 0.5) * 0.012;
    oz += (r() - 0.5) * 0.012;
    const apex: V3 = [ox, yb + hh, oz];
    const n = o.tips * 2;
    const rot = r() * TAU;
    const ring: V3[] = [];
    for (let j = 0; j < n; j++) {
      const a = rot + (j / n) * TAU + (r() - 0.5) * (TAU / n) * 0.4;
      const tip = j % 2 === 0;
      const rr = tip ? R * (0.8 + 0.4 * r()) : R * (0.48 + 0.16 * r());
      const y = tip ? yb - o.droop * rr * (0.6 + 0.8 * r()) : yb + hh * 0.08;
      ring.push([ox + Math.cos(a) * rr, y, oz + Math.sin(a) * rr]);
    }
    tiers.push({ x: ox, z: oz, y: yb, r: R, droop: o.droop });
    const snowy = Math.min(1, o.snow * (0.7 + 0.6 * t));
    if (o.inner) {
      const inner = ring.map((p): V3 => [apex[0] + (p[0] - apex[0]) * 0.5, apex[1] + (p[1] - apex[1]) * 0.5 + hh * 0.05, apex[2] + (p[2] - apex[2]) * 0.5]);
      for (let j = 0; j < n; j++) {
        const k = (j + 1) % n;
        tri(apex, inner[j], inner[k], r() < 0.35 + 0.6 * snowy ? pick(C_SNOW) : pick(C_NEEDLE), 1);
        tri(inner[j], ring[j], ring[k], r() < snowy * 0.75 ? pick(C_SNOW) : j % 2 === 0 ? C_TIP : pick(C_NEEDLE), 1);
        tri(inner[j], ring[k], inner[k], r() < snowy * 0.55 ? pick(C_SNOW) : pick(C_NEEDLE), 1);
      }
    } else {
      for (let j = 0; j < n; j++) tri(apex, ring[j], ring[(j + 1) % n], r() < snowy * 0.8 ? pick(C_SNOW) : pick(C_NEEDLE), 1);
    }
    const under: V3 = [ox, yb - hh * 0.06, oz];
    for (let j = 0; j < n; j++) tri(under, ring[(j + 1) % n], ring[j], C_UNDER, -1);
  }
  // Tepe filizi
  const top = tiers[tiers.length - 1];
  const tipY = top.y + 0.16 - 0.05;
  for (let j = 0; j < 4; j++) {
    const a0 = (j / 4) * TAU;
    const a1 = ((j + 1) / 4) * TAU;
    const w = 0.022;
    tri([ox, 1.0, oz], [ox + Math.cos(a0) * w, tipY, oz + Math.sin(a0) * w], [ox + Math.cos(a1) * w, tipY, oz + Math.sin(a1) * w], j % 2 ? C_NEEDLE[0] : C_SNOW[1], 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const trunk = new THREE.CylinderGeometry(0.022, 0.034, 0.22, 6).translate(0, 0.1, 0).toNonIndexed();
  trunk.deleteAttribute('uv');
  const tc = new Float32Array(trunk.getAttribute('position').count * 3);
  c.setHex(0x4a3527);
  for (let i = 0; i < tc.length; i += 3) tc.set([c.r, c.g, c.b], i);
  trunk.setAttribute('color', new THREE.BufferAttribute(tc, 3));
  return { geo: mergeGeometries([g, trunk])!, tiers };
}

const SPRUCES: SpruceOpt[] = [
  // Uzun ince, dolgun, genç (küçük, karlı), uzak (iç halkasız, ucuz), orta uzak (iç halkasız)
  { seed: 11, tiers: 10, tips: 9, radius: 0.27, droop: 0.42, snow: 0.6, inner: true },
  { seed: 23, tiers: 9, tips: 9, radius: 0.34, droop: 0.36, snow: 0.55, inner: true },
  { seed: 37, tiers: 7, tips: 8, radius: 0.34, droop: 0.3, snow: 0.7, inner: true },
  { seed: 41, tiers: 7, tips: 7, radius: 0.3, droop: 0.38, snow: 0.55, inner: false },
  { seed: 53, tiers: 9, tips: 8, radius: 0.31, droop: 0.4, snow: 0.6, inner: false },
];

/**
 * Ağaçların yerleri (sabit tohum): açıklığın kenarı, yan tepeler ve vadideki orman. Sandığın arkası (vadi) açık kalır. lite: Düşük
 * kalitede yan tepelerde ve vadide daha az ağaç (açıklığın kenarı aynı).
 */
function layoutTrees(keep: [number, number, number][], lite: boolean): Tree[] {
  const r = rng(77);
  const out: Tree[] = [];
  const theta = (x: number, z: number) => Math.abs(Math.atan2(x, CAM_Z - z)) / DEG;
  const free = (x: number, z: number, rad: number) =>
    keep.every(([kx, kz, kr]) => Math.hypot(x - kx, z - kz) > kr + rad) && out.every((t) => Math.hypot(x - t.x, z - t.z) > rad + t.h * 0.2);
  const place = (n: number, rMin: number, rMax: number, hMin: number, hMax: number, vista: number, variants: number[], zMax: number) => {
    let left = n;
    for (let k = 0; k < 4000 && left > 0; k++) {
      const a = r() * TAU;
      const d = rMin + Math.sqrt(r()) * (rMax - rMin);
      const x = Math.cos(a) * d;
      const z = Math.sin(a) * d;
      if (z > zMax || Math.hypot(x, z - CAM_Z) < 8.5) continue;
      const h = hMin + r() * (hMax - hMin);
      if (theta(x, z) < vista) continue;
      if (!free(x, z, h * 0.2)) continue;
      out.push({ x, z, h, v: variants[Math.floor(r() * variants.length)], rot: r() * TAU, lean: (r() - 0.5) * 0.06 });
      left--;
    }
  };
  // Açıklığın kenarı: yüksek ağaçlar vadinin iki yanında; vadinin önünde birkaç genç ladin
  place(22, 8.5, 19, 3.6, 7.6, 15, [0, 0, 1], 0);
  place(4, 11, 16, 1.3, 2.2, 0, [2], 0);
  // Yan tepeler: sık orman
  place(lite ? 28 : 46, 19, 46, 5, 9, 17, [4, 4, 4, 1], 3);
  // Vadideki orman: uzak, pusta
  place(lite ? 45 : 115, 24, 95, 5.5, 9, 0, [3], -14);
  return out;
}

// ------------------------------------------------------------------ gök, dağlar

/** Gök kubbesi: renk geçişi, ay (disk ve hale), kutup ışığı (gölgelendiricide, zamanla dalgalanır). */
function skyDome(moonDir: THREE.Vector3): { mesh: THREE.Mesh; mat: THREE.ShaderMaterial } {
  const u = new THREE.Vector3(0, 1, 0).cross(moonDir).normalize();
  const v = moonDir.clone().cross(u).normalize();
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      zenith: { value: new THREE.Color(0x040a1c) },
      mid: { value: new THREE.Color(0x11244f) },
      haze: { value: new THREE.Color(GIFT_HAZE) },
      moonDir: { value: moonDir.clone() },
      moonU: { value: u },
      moonV: { value: v },
      moonCol: { value: new THREE.Color(0xfff2d6) },
      time: { value: 0 },
    },
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() {
        vDir = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 zenith; uniform vec3 mid; uniform vec3 haze;
      uniform vec3 moonDir; uniform vec3 moonU; uniform vec3 moonV; uniform vec3 moonCol;
      uniform float time;
      varying vec3 vDir;
      float blob( vec2 p, vec2 c, float r ) { return 1.0 - smoothstep( r * 0.55, r, length( p - c ) ); }
      void main() {
        vec3 d = normalize( vDir );
        float e = d.y;
        vec3 c = mix( haze, mid, smoothstep( -0.01, 0.17, e ) );
        c = mix( c, zenith, smoothstep( 0.17, 0.85, e ) );
        // Ay: geniş hale, parlak hale, disk (kenar kararması ve denizler)
        float m = max( dot( d, moonDir ), 0.0 );
        c += moonCol * ( 0.05 * pow( m, 14.0 ) + 0.14 * pow( m, 260.0 ) + 0.35 * pow( m, 3600.0 ) );
        vec2 p = vec2( dot( d, moonU ), dot( d, moonV ) ) / 0.026;
        float disc = ( 1.0 - smoothstep( 0.93, 1.0, length( p ) ) ) * step( 0.0, dot( d, moonDir ) );
        float mare = 1.0 - 0.16 * blob( p, vec2( -0.3, 0.25 ), 0.42 ) - 0.12 * blob( p, vec2( 0.28, -0.05 ), 0.32 ) - 0.1 * blob( p, vec2( -0.05, -0.45 ), 0.3 );
        c = mix( c, moonCol * mare * ( 1.0 - 0.12 * dot( p, p ) ), disc );
        // Kutup ışığı: sağ arkada, alt kenarı keskin, yukarı doğru söner; dikey ışınlar yavaşça kayar
        float az = atan( d.x, -d.z );
        float w = exp( -pow( ( az - 0.38 ) / 0.7, 2.0 ) );
        float base = 0.1 + 0.03 * sin( az * 4.0 + time * 0.11 ) + 0.015 * sin( az * 9.0 - time * 0.19 );
        float h = e - base;
        float band = smoothstep( 0.0, 0.03, h ) * exp( -max( h, 0.0 ) * 5.0 );
        float rays = 0.5 + 0.5 * sin( az * 34.0 + 2.0 * sin( az * 6.0 + time * 0.33 ) + time * 0.2 );
        rays = 0.35 + 0.65 * rays * ( 0.7 + 0.3 * sin( az * 81.0 - time * 0.45 ) );
        vec3 ac = mix( vec3( 0.12, 0.85, 0.52 ), vec3( 0.42, 0.28, 0.82 ), smoothstep( 0.04, 0.24, h ) );
        c += ac * band * rays * w * 0.22;
        gl_FragColor = vec4( c, 1.0 );
        #include <colorspace_fragment>
      }`,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(370, 40, 20), mat);
  // Opak çizimlerin en sonunda: ağaçların, karın ve dağların arkasında kalan piksellerde gölgelendirici hiç çalışmaz (derinlik
  // testi eler). Telefonda sahnenin en pahalı parçasıydı.
  mesh.renderOrder = 10;
  mesh.frustumCulled = false;
  mesh.name = 'gok';
  return { mesh, mat };
}

/** Yıldızlar: ufkun 3° üstünden tepeye; bir kısmı göz kırpar. */
function starField(dpr: number): { points: THREE.Points; base: Float32Array; tw: Float32Array } {
  const r = rng(5);
  const N = 520;
  const pos = new Float32Array(N * 3);
  const col = new Float32Array(N * 3);
  const base = new Float32Array(N);
  const tw = new Float32Array(N);
  const lo = Math.sin(3 * DEG);
  for (let i = 0; i < N; i++) {
    const y = lo + (1 - lo) * r() ** 0.8;
    const a = r() * TAU;
    const h = Math.sqrt(1 - y * y);
    pos.set([Math.cos(a) * h * 350, y * 350, Math.sin(a) * h * 350], i * 3);
    base[i] = 0.25 + 0.75 * r() ** 2.2;
    tw[i] = r() < 0.3 ? 1 + r() * 3 : 0;
    const k = base[i];
    // Renk: çoğu beyaz, bazıları mavimsi ya da sarımsı
    const tint = r();
    col.set(tint < 0.15 ? [k * 0.8, k * 0.88, k] : tint > 0.88 ? [k, k * 0.92, k * 0.78] : [k, k, k], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
  const points = new THREE.Points(g, new THREE.PointsMaterial({
    size: 2.2 * dpr, sizeAttenuation: false, vertexColors: true, map: softDot(0.35), transparent: true, depthWrite: false, fog: false,
  }));
  points.renderOrder = -9;
  points.frustumCulled = false;
  return { points, base, tw };
}

/**
 * Dağ sırası (açık renkli, ışıksız; yüzler aya göre açık/koyu pişmiş): sırt, omuz ve etek satırları; üst bant karlı, etek pus
 * rengine söner. a0–a1: kameranın önünden (−z) sağa açı.
 */
function mountainRange(R: number, a0: number, a1: number, n: number, hMin: number, hMax: number, seed: number, snow: number, rock: number, snowLine: number): THREE.BufferGeometry {
  const r = rng(seed);
  const top: V3[] = [];
  const mid: V3[] = [];
  const bot: V3[] = [];
  const P = (a: number, rad: number, y: number): V3 => [Math.sin(a) * rad, y, -Math.cos(a) * rad];
  // Sırt: keskin tepeli katmanlar (1 − |sin|), büyükten küçüğe; arada rastgele küçük oynama
  const ridge = (a: number): number => {
    let v = 0;
    let amp = 1;
    let f = 1;
    let sum = 0;
    for (let o = 0; o < 4; o++) {
      v += amp * (1 - Math.abs(Math.sin(a * f * 4.3 + seed * 1.7 + o * 2.3)));
      sum += amp;
      amp *= 0.48;
      f *= 2.3;
    }
    return v / sum;
  };
  for (let i = 0; i <= n; i++) {
    const a = a0 + ((a1 - a0) * i) / n;
    const k = Math.min(1, Math.max(0, ridge(a) + (r() - 0.5) * 0.06));
    const h = hMin + (hMax - hMin) * k ** 1.6;
    top.push(P(a, R, h));
    mid.push(P(a + (r() - 0.5) * 0.012, R - 5 - r() * 8, h * (0.42 + r() * 0.2)));
    bot.push(P(a, R - 22, -50));
  }
  const pos: number[] = [];
  const col: number[] = [];
  const L = new THREE.Vector3(-0.65, 0.45, 0.3).normalize();
  const cSnow = new THREE.Color(snow);
  const cRock = new THREE.Color(rock);
  const cHaze = new THREE.Color(GIFT_HAZE);
  const c = new THREE.Color();
  const n3 = new THREE.Vector3();
  const tri = (a: V3, b: V3, d: V3) => {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    n3.set(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx).normalize();
    // Yüz kameraya (merkeze) dönük olsun
    let [p, q] = [b, d];
    if (n3.x * -a[0] + n3.y * -a[1] + n3.z * -a[2] < 0) {
      [p, q] = [d, b];
      n3.negate();
    }
    const yAvg = (a[1] + b[1] + d[1]) / 3;
    const ymax = Math.max(a[1], b[1], d[1]);
    const isSnow = yAvg > snowLine * ymax + r() * 3 && ymax > hMin * 0.6;
    const lit = 0.62 + 0.38 * Math.max(0, n3.dot(L));
    c.copy(isSnow ? cSnow : cRock).multiplyScalar(lit);
    c.lerp(cHaze, 1 - smooth(-6, hMax * 0.7, yAvg) * 0.9);
    pos.push(...a, ...p, ...q);
    for (let k = 0; k < 3; k++) col.push(c.r, c.g, c.b);
  };
  for (let i = 0; i < n; i++) {
    tri(top[i], mid[i], top[i + 1]);
    tri(top[i + 1], mid[i], mid[i + 1]);
    tri(mid[i], bot[i], mid[i + 1]);
    tri(mid[i + 1], bot[i], bot[i + 1]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return g;
}

// ------------------------------------------------------------------ yılbaşı ağacı, fener, sandıklar, kayalar

const BULB_COLORS = [0xffd27a, 0xff5a4a, 0x8dffa6, 0x7fb6ff, 0xfff0c8, 0xffa040];

interface Festive { group: THREE.Group; bulbs: THREE.Points; phase: Float32Array; speed: Float32Array; tint: Float32Array; glow: THREE.Mesh; starGlow: THREE.Sprite }

/** Süslü ladin: ışık zinciri (katların kenarından sarkan ampuller), toplar, tepede yıldız ve dibinde sıcak parıltı. */
function festiveTree(x: number, z: number, h: number, dot: THREE.Texture): Festive {
  const group = new THREE.Group();
  const y0 = giftGround(x, z);
  group.position.set(x, y0 - 0.1, z);
  const { geo, tiers } = spruceGeo({ seed: 58, tiers: 9, tips: 9, radius: 0.36, droop: 0.34, snow: 0.32, inner: true });
  const tree = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
  tree.scale.setScalar(h);
  group.add(tree);
  const r = rng(91);
  const pts: number[] = [];
  const balls: THREE.Vector3[] = [];
  const ballCol: number[] = [];
  const BALL = [0xc81f2c, 0xe2b13c, 0xd8dee8, 0x2f62c4, 0xc81f2c];
  tiers.forEach((t, i) => {
    if (i === 0 || i >= tiers.length - 1) return;
    const n = Math.round(4 + 9 * (t.r / tiers[0].r));
    const off = i * 0.9;
    for (let k = 0; k < n; k++) {
      const a = off + (k / n) * TAU + (r() - 0.5) * 0.25;
      const rr = t.r * (0.86 + r() * 0.1);
      pts.push((t.x + Math.cos(a) * rr) * h, (t.y - t.droop * rr * 0.75) * h, (t.z + Math.sin(a) * rr) * h);
      if (k % 3 === 1 && r() < 0.8) {
        const b = a + (TAU / n) * 0.5;
        balls.push(new THREE.Vector3((t.x + Math.cos(b) * rr * 0.92) * h, (t.y - t.droop * rr * 0.9) * h - 0.08, (t.z + Math.sin(b) * rr * 0.92) * h));
        ballCol.push(BALL[Math.floor(r() * BALL.length)]);
      }
    }
  });
  const N = pts.length / 3;
  const col = new Float32Array(N * 3);
  const tint = new Float32Array(N * 3);
  const phase = new Float32Array(N);
  const speed = new Float32Array(N);
  const cc = new THREE.Color();
  for (let i = 0; i < N; i++) {
    cc.setHex(BULB_COLORS[i % BULB_COLORS.length]);
    tint.set([cc.r, cc.g, cc.b], i * 3);
    phase[i] = r() * TAU;
    speed[i] = 1.2 + r() * 2.2;
  }
  const bg = new THREE.BufferGeometry();
  bg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  bg.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
  const bulbs = new THREE.Points(bg, new THREE.PointsMaterial({
    size: 0.42, map: dot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
  }));
  group.add(bulbs);
  // Toplar
  const ballGeo = new THREE.IcosahedronGeometry(0.11, 1);
  const bm = new THREE.InstancedMesh(ballGeo, new THREE.MeshPhongMaterial({ shininess: 90, specular: 0x9a9a9a }), balls.length);
  const m4 = new THREE.Matrix4();
  balls.forEach((p, i) => {
    bm.setMatrixAt(i, m4.makeTranslation(p.x, p.y, p.z));
    bm.setColorAt(i, cc.setHex(ballCol[i]));
  });
  group.add(bm);
  // Yıldız: beş köşe, iki yüzlü, altın; parıltı
  const shape = new THREE.Shape();
  for (let k = 0; k < 10; k++) {
    const a = Math.PI / 2 + (k / 10) * TAU;
    const rr = k % 2 ? 0.12 : 0.3;
    if (k === 0) shape.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
    else shape.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
  }
  const star = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.06, bevelEnabled: false }).translate(0, 0, -0.03), new THREE.MeshBasicMaterial({ color: 0xffd76a }));
  star.position.set(0, h * 1.0 + 0.2, 0);
  star.rotation.y = Math.atan2(-x, CAM_Z - z);
  group.add(star);
  const starGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: 0xffd889, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.6 }));
  starGlow.position.copy(star.position);
  starGlow.scale.setScalar(1.1);
  group.add(starGlow);
  // Dipte sıcak parıltı (karın üstünde)
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    map: dot, color: 0xffb764, transparent: true, opacity: 0.3, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  glow.position.set(0, 0.25, 0);
  glow.scale.set(h * 1.25, 1, h * 1.25);
  group.add(glow);
  return { group, bulbs, phase, speed, tint, glow, starGlow };
}

function woodBox(w: number, h: number, d: number, x: number, y: number, z: number, ry: number, color: number, snowCap: boolean): THREE.BufferGeometry[] {
  const out: THREE.BufferGeometry[] = [];
  const paint = (g: THREE.BufferGeometry, hex: number) => {
    const n = g.index ? g.toNonIndexed() : g;
    n.deleteAttribute('uv');
    const cc = new THREE.Color(hex);
    const a = new Float32Array(n.getAttribute('position').count * 3);
    for (let i = 0; i < a.length; i += 3) a.set([cc.r, cc.g, cc.b], i);
    n.setAttribute('color', new THREE.BufferAttribute(a, 3));
    return n;
  };
  const place = (g: THREE.BufferGeometry) => g.rotateY(ry).translate(x, y, z);
  out.push(place(paint(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), color)));
  // Köşe çıtaları (koyu), kapakta kar
  const dark = new THREE.Color(color).multiplyScalar(0.62).getHex();
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) out.push(place(paint(new THREE.BoxGeometry(0.06, h + 0.01, 0.06).translate(sx * (w / 2 - 0.02), h / 2, sz * (d / 2 - 0.02)), dark)));
  out.push(place(paint(new THREE.BoxGeometry(w + 0.01, 0.07, d + 0.01).translate(0, h * 0.5, 0), dark)));
  if (snowCap) out.push(place(paint(new THREE.BoxGeometry(w * 0.96, 0.09, d * 0.94).translate(0, h + 0.04, 0), 0xf2f6fc)));
  return out;
}

interface Lantern { group: THREE.Group; light: THREE.PointLight; glow: THREE.Sprite; core: THREE.MeshBasicMaterial }

/** Fener direği: ahşap direk ve kol, ucunda asılı fener (sıcak ışık); dibinde karla örtülü eski ikmal sandıkları. */
function lanternPost(x: number, z: number, dot: THREE.Texture): Lantern {
  const group = new THREE.Group();
  group.position.set(x, giftGround(x, z) - 0.08, z);
  // Kol açıklığa (sandığa) dönük
  group.rotation.y = Math.atan2(-z, x) + Math.PI;
  const wood = 0x5b4332;
  const parts: THREE.BufferGeometry[] = [];
  const paint = (g: THREE.BufferGeometry, hex: number) => {
    const n = g.index ? g.toNonIndexed() : g;
    n.deleteAttribute('uv');
    const cc = new THREE.Color(hex);
    const a = new Float32Array(n.getAttribute('position').count * 3);
    for (let i = 0; i < a.length; i += 3) a.set([cc.r, cc.g, cc.b], i);
    n.setAttribute('color', new THREE.BufferAttribute(a, 3));
    return n;
  };
  parts.push(paint(new THREE.BoxGeometry(0.15, 2.5, 0.15).translate(0, 1.25, 0), wood));
  parts.push(paint(new THREE.BoxGeometry(0.8, 0.08, 0.08).translate(0.36, 2.36, 0), wood));
  parts.push(paint(new THREE.BoxGeometry(0.05, 0.55, 0.05).rotateZ(-0.78).translate(0.17, 2.14, 0), wood));
  parts.push(paint(new THREE.BoxGeometry(0.17, 0.05, 0.17).translate(0, 2.52, 0), 0xf2f6fc));
  // Fener: tepe, dört dikme, taban, askı
  const lx = 0.68;
  const ly = 1.93;
  parts.push(paint(new THREE.ConeGeometry(0.16, 0.13, 4).rotateY(Math.PI / 4).translate(lx, ly + 0.21, 0), 0x2b2b2d));
  parts.push(paint(new THREE.ConeGeometry(0.1, 0.03, 4).rotateY(Math.PI / 4).translate(lx, ly + 0.285, 0), 0xf2f6fc));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) parts.push(paint(new THREE.BoxGeometry(0.022, 0.3, 0.022).translate(lx + sx * 0.085, ly, sz * 0.085), 0x2b2b2d));
  parts.push(paint(new THREE.BoxGeometry(0.21, 0.035, 0.21).translate(lx, ly - 0.16, 0), 0x2b2b2d));
  parts.push(paint(new THREE.BoxGeometry(0.02, 0.17, 0.02).translate(lx, ly + 0.36, 0), 0x2b2b2d));
  // Eski sandıklar (sandığın yanında, direğin dibinde)
  parts.push(...woodBox(0.95, 0.62, 0.72, 0.15, 0, 0.55, 0.25, 0x7d5f42, true));
  parts.push(...woodBox(0.62, 0.46, 0.55, 0.2, 0.62, 0.5, -0.15, 0x8a6a4a, true));
  parts.push(...woodBox(0.7, 0.5, 0.6, -0.75, 0, 0.35, 0.55, 0x75583d, true));
  const body = new THREE.Mesh(mergeGeometries(parts)!, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
  group.add(body);
  const core = new THREE.MeshBasicMaterial({ color: 0xffc77a });
  const glass = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.24, 0.15), core);
  glass.position.set(lx, ly, 0);
  group.add(glass);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: 0xffb25e, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55 }));
  glow.position.set(lx, ly, 0);
  glow.scale.setScalar(1.6);
  group.add(glow);
  const light = new THREE.PointLight(0xffad62, 6, 12, 1.3);
  light.position.set(lx, ly, 0);
  group.add(light);
  return { group, light, glow, core };
}

/** Karla örtülü kayalar: üste bakan yüzler karlı. */
function rocks(spots: [number, number, number, number][]): THREE.Mesh {
  const geos: THREE.BufferGeometry[] = [];
  const r = rng(13);
  const snow = new THREE.Color(0xeef3fa);
  const stone = new THREE.Color(0x5b6474);
  for (const [x, z, s, ry] of spots) {
    // Çokyüzlü geometri zaten indekssiz (toNonIndexed konsola uyarı yazıyordu)
    const g = new THREE.DodecahedronGeometry(0.5, 0);
    g.deleteAttribute('uv');
    g.scale(s * (1.1 + r() * 0.3), s * (0.55 + r() * 0.2), s * (0.9 + r() * 0.3));
    g.rotateY(ry);
    g.translate(x, giftGround(x, z) + s * 0.08, z);
    g.computeVertexNormals();
    const nrm = g.getAttribute('normal');
    const a = new Float32Array(nrm.count * 3);
    for (let i = 0; i < nrm.count; i += 3) {
      const ny = (nrm.getY(i) + nrm.getY(i + 1) + nrm.getY(i + 2)) / 3;
      const cc = ny > 0.22 ? snow : stone;
      for (let k = 0; k < 3; k++) a.set([cc.r, cc.g, cc.b], (i + k) * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(a, 3));
    geos.push(g);
  }
  return new THREE.Mesh(mergeGeometries(geos)!, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
}

// ------------------------------------------------------------------ sahne

export interface GiftScene {
  root: THREE.Group;
  /** Kare başına: yıldızlar, ampuller, parıltılar göz kırpar, fener titrer, kutup ışığı dalgalanır, sis kayar. */
  update(t: number, dt: number): void;
}

/**
 * Sahnenin çevresini kurar (sandık, paraşüt, ışıklar giftBox'ta). dpr: çizicinin piksel oranı (yıldız boyu). lite: Düşük kalite
 * (telefonların çoğu ve pil tasarrufu): yan tepelerde ve vadide daha az ağaç, vadi sisi ve kar parıltısı yok.
 */
export function buildGiftScene(dpr: number, lite: boolean): GiftScene {
  const root = new THREE.Group();
  root.name = 'sandik-cevre';
  const dot = softDot(0.32);
  const MOON_AZ = -9 * DEG;
  const MOON_EL = 6 * DEG;
  const moonDir = new THREE.Vector3(Math.sin(MOON_AZ) * Math.cos(MOON_EL), Math.sin(MOON_EL), -Math.cos(MOON_AZ) * Math.cos(MOON_EL));
  const sky = skyDome(moonDir);
  root.add(sky.mesh);
  const stars = starField(dpr);
  root.add(stars.points);
  const far = mountainRange(235, -95 * DEG, 95 * DEG, 120, 12, 30, 3, 0x7088b6, 0x33497a, 0.55);
  const nearR = mountainRange(160, -80 * DEG, 80 * DEG, 90, 4, 14, 9, 0x5e76a3, 0x22385f, 0.62);
  const hills = new THREE.Mesh(mergeGeometries([far, nearR])!, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }));
  // Ağaç ve kardan sonra, göğden önce: önü kapalı yerde elenir, göğün yerini kapatır
  hills.renderOrder = 5;
  hills.name = 'daglar';
  root.add(hills);

  // Yılbaşı ağacı ve fener yerleri; açıklık ve fişeğin yeri boş kalır
  const FEST = { x: 5.0, z: -7.5, h: 4.2 };
  const LANT = { x: -4.0, z: -4.2 };
  const keep: [number, number, number][] = [[FEST.x, FEST.z, 2.6], [LANT.x, LANT.z, 2.4], [1.65, 1.15, 1.2], [0, 0, 6.4]];
  const trees = layoutTrees(keep, lite);
  // Çizim sırası (opak): sandık ve maket (0), ağaçlar (1), kar (2), dağlar (5), gök (10): önde kalan önce çizilir, arkasındaki
  // pikseller derinlik testinde elenir
  const ground = groundMesh([...trees, { x: FEST.x, z: FEST.z, h: FEST.h, v: 1, rot: 0, lean: 0 }], [LANT, FEST]);
  ground.renderOrder = 2;
  root.add(ground);

  // Ladinler: çeşit başına örnekli tek çizim
  const treeMat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const m4 = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  SPRUCES.forEach((opt, vi) => {
    // Kameraya yakından uzağa (aynı çizimdeki ağaçlar birbirini boşuna boyamasın)
    const list = trees.filter((t) => t.v === vi).sort((a, b) => Math.hypot(a.x, a.z - CAM_Z) - Math.hypot(b.x, b.z - CAM_Z));
    if (!list.length) return;
    const mesh = new THREE.InstancedMesh(spruceGeo(opt).geo, treeMat, list.length);
    list.forEach((t, i) => {
      e.set(t.lean, t.rot, t.lean * 0.6);
      m4.compose(new THREE.Vector3(t.x, giftGround(t.x, t.z) - 0.12, t.z), q.setFromEuler(e), new THREE.Vector3(t.h, t.h, t.h));
      mesh.setMatrixAt(i, m4);
    });
    mesh.computeBoundingSphere();
    mesh.name = `ladin${vi}`;
    mesh.renderOrder = 1;
    root.add(mesh);
  });

  const fest = festiveTree(FEST.x, FEST.z, FEST.h, dot);
  root.add(fest.group);
  const lant = lanternPost(LANT.x, LANT.z, dot);
  root.add(lant.group);
  root.add(rocks([[-7.2, -0.6, 1.0, 0.4], [7.4, 0.4, 0.8, 1.3], [-2.8, -8.2, 0.7, 2.2], [3.1, -8.9, 0.9, 0.9], [-8.6, 3.2, 1.2, 2.8]]));

  // Vadide sis: geniş, soluk, yavaşça kayan kartlar
  const mist: THREE.Sprite[] = [];
  const mr = rng(19);
  for (let i = 0; i < (lite ? 0 : 7); i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot(0.12), color: 0xa9bde0, transparent: true, depthWrite: false, opacity: 0.1 + mr() * 0.08, fog: false }));
    const x = -40 + (i / 6) * 80 + (mr() - 0.5) * 10;
    const z = -38 - mr() * 34;
    s.position.set(x, giftGround(x, z) + 2 + mr() * 2, z);
    s.scale.set(34 + mr() * 20, 6 + mr() * 3, 1);
    s.userData.x0 = x;
    s.userData.ph = mr() * TAU;
    mist.push(s);
    root.add(s);
  }

  // Karda parıltı: kameranın önündeki karda küçük ışıltılar
  const SP = lite ? 0 : 260;
  const spPos = new Float32Array(SP * 3);
  const spCol = new Float32Array(SP * 3);
  const spPh = new Float32Array(SP);
  const sr = rng(29);
  for (let i = 0; i < SP; i++) {
    const a = sr() * TAU;
    const d = 2.5 + Math.sqrt(sr()) * 13;
    const x = Math.cos(a) * d;
    const z = Math.sin(a) * d - 1;
    spPos.set([x, giftGround(x, z) + 0.03, z], i * 3);
    spPh[i] = sr() * TAU;
  }
  const spGeo = new THREE.BufferGeometry();
  spGeo.setAttribute('position', new THREE.BufferAttribute(spPos, 3));
  spGeo.setAttribute('color', new THREE.BufferAttribute(spCol, 3).setUsage(THREE.DynamicDrawUsage));
  const sparkle = new THREE.Points(spGeo, new THREE.PointsMaterial({
    size: 0.07, map: dot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
  }));
  if (SP) root.add(sparkle);

  const starCol = stars.points.geometry.getAttribute('color') as THREE.BufferAttribute;
  const starBase = Float32Array.from(starCol.array as Float32Array);
  const bulbCol = fest.bulbs.geometry.getAttribute('color') as THREE.BufferAttribute;
  const glowMat = fest.glow.material as THREE.MeshBasicMaterial;
  let starTick = 0;

  return {
    root,
    update(t: number, dt: number) {
      sky.mat.uniforms.time.value = t;
      // Yıldızlar (onda bir karede yeter: yavaş göz kırpma)
      starTick += dt;
      if (starTick > 0.1) {
        starTick = 0;
        const a = starCol.array as Float32Array;
        for (let i = 0; i < stars.tw.length; i++) {
          if (!stars.tw[i]) continue;
          const k = 0.55 + 0.45 * Math.sin(t * stars.tw[i] + i * 1.7);
          a[i * 3] = starBase[i * 3] * k;
          a[i * 3 + 1] = starBase[i * 3 + 1] * k;
          a[i * 3 + 2] = starBase[i * 3 + 2] * k;
        }
        starCol.needsUpdate = true;
      }
      // Ampuller: her biri kendi hızında söner, yanar
      const b = bulbCol.array as Float32Array;
      let sum = 0;
      for (let i = 0; i < fest.phase.length; i++) {
        const k = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * fest.speed[i] + fest.phase[i])) ** 2;
        b[i * 3] = fest.tint[i * 3] * k;
        b[i * 3 + 1] = fest.tint[i * 3 + 1] * k;
        b[i * 3 + 2] = fest.tint[i * 3 + 2] * k;
        sum += k;
      }
      bulbCol.needsUpdate = true;
      glowMat.opacity = 0.18 + 0.14 * (sum / Math.max(1, fest.phase.length));
      fest.starGlow.scale.setScalar(1.05 + 0.1 * Math.sin(t * 2.1));
      // Fener: alevin titremesi
      const f = 0.9 + 0.06 * Math.sin(t * 13.7) + 0.04 * Math.sin(t * 23.1 + 1.3);
      lant.light.intensity = 6 * f;
      (lant.glow.material as THREE.SpriteMaterial).opacity = 0.5 * f;
      // Parıltılar
      if (SP) {
        for (let i = 0; i < SP; i++) {
          const k = Math.max(0, Math.sin(t * 1.7 + spPh[i] * 3.1)) ** 24;
          spCol[i * 3] = spCol[i * 3 + 1] = spCol[i * 3 + 2] = k * 0.9;
        }
        spGeo.getAttribute('color').needsUpdate = true;
      }
      for (const s of mist) s.position.x = s.userData.x0 + Math.sin(t * 0.05 + s.userData.ph) * 4;
    },
  };
}
