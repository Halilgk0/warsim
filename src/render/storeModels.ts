// Dış yüklerin modelleri (2026-12-19): bomba, yakıt tankı, roket, top gondolu ve askıları gerçek ölçüde (metre; burun +z,
// üst +y, yükün ortası başlangıçta). Eskiden yük türü başına tek renkli 6–8 yüzlü kaba gövde ve kutu askıydı.
// Renk ve parlaklık köşelerde (models.ts ayrıntı malzemesi: color, dk): yük ayrı gölgelendirici istemez, örnekli ağla çizilir.
//  - Bomba ülkesine göre: ABD ve İngiliz GP bombaları kutu kuyruk, burun tapası ve kanatçığı, iki askı kulağı; ABD zeytin
//    yeşili ve sarı bantlı (dolu), İngiliz koyu yeşil ve kırmızı bantlı; Alman SC bombaları yuvarlak burun, yan tapa, tek askı
//    kuşağı, halka destekli kuyruk ve kuyruk konisinde sarı şeritler; Sovyet FAB sivri burun, kutu kuyruk; Japon bombaları
//    halka destekli kuyruk, iki askı kuşağı.
//  - Yakıt tankı uçağın alt renginde (ABD'de çıplak metal), yatay birleşme flanşı (ABD: çevre dikişleri), dolum kapağı; jet
//    tankı kuyruk kanatçıklı; karın tankı yassı.
//  - Roket gerçek ölçüsünde (RS-82, RP-3, HVAR): harp başlığı, motor borusu, lüle, dört kanatçık; rayı ülkesine göre (RS-82
//    ve RP-3 uzun ray, HVAR sıfır boylu iki ayak).
//  - Askı (pilon) profilli, altında kilit ve yalpa destekleri; yük atılınca askı yerinde kalır (ayrı örnekli ağ).
//  - Yakın görünüşte (2026-12-29; kullanıcı: "detaylı uçağın altında o kadar iyi durmuyorlar") boyalı yüzeyin ince işi gölgelendiricide
//    (storeMaterial): ton farkı, akıntı ve kir, soyulan boya; bombada kaynak dikişi, tankta perçin sırası, askıda gömme vida. Köşe
//    Look.k ile türünü, sd ile en yakın dikişe uzaklığını taşır. Şablon yazılar ortak küçük bir dokudan (stencilTexture).
// Ayrıntı: 1 yakın (Orta, Yüksek), 0 Düşük kalite, 2 uzak (uçak seyrek kopyaya geçince; birkaç düzine üçgen).

import * as THREE from 'three';
import type { HardpointKind, StoreDef } from '../sim/aircraft/stores';
import { ATMO_PARS, linkAtmosphere } from './atmosphere';
import { noiseTexture } from './nozzle';

/** k: boyalı yüzeyin ince işi (yalnız yakın görünüşte): 1 çelik gövde (kaynak dikişi), 2 sac (perçin), 3 askı (gömme vida), 4 şablon yazı. */
export interface Look { color: number; shine: number; k?: 1 | 2 | 3 | 4 }
type Prof = [number, number][];

const _e1 = new THREE.Vector3();
const _e2 = new THREE.Vector3();
const _fn = new THREE.Vector3();
const _av = new THREE.Vector3();

/** İndekssiz üçgen kümesi: konum, normal, köşe rengi ve dk (ışıma 0, parlaklık). */
class Tris {
  private readonly p: number[] = [];
  private readonly n: number[] = [];
  private readonly c: number[] = [];
  private readonly k: number[] = [];
  /** Yakın görünüşte: en yakın dikişe uzaklık (z, m) ve yükseklik; yazıda doku koordinatı. */
  private readonly s: number[] = [];
  /** Çevre dikişlerinin z'leri (yüzeyin türü 1–3 olan üçgenler en yakınını taşır). */
  seams: number[] = [];
  /** Sıradaki üçgenlerin doku koordinatı (şablon yazı). */
  uv: [number, number][] | null = null;
  private readonly col = new THREE.Color();
  private m: THREE.Matrix4 | null = null;
  private readonly nm = new THREE.Matrix3();
  private readonly v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  private readonly w = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];

  constructor(private readonly fine = false) {}

  place(m: THREE.Matrix4 | null): void {
    this.m = m;
    if (m) this.nm.getNormalMatrix(m);
  }

  tri(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, na: THREE.Vector3, nb: THREE.Vector3, nc: THREE.Vector3, look: Look): void {
    const [p0, p1, p2] = this.v;
    const [n0, n1, n2] = this.w;
    p0.copy(a); p1.copy(b); p2.copy(c);
    n0.copy(na); n1.copy(nb); n2.copy(nc);
    if (this.m) {
      for (const p of this.v) p.applyMatrix4(this.m);
      for (const n of this.w) n.applyMatrix3(this.nm).normalize();
    }
    _fn.crossVectors(_e1.subVectors(p1, p0), _e2.subVectors(p2, p0));
    if (_fn.lengthSq() < 1e-14) return;
    // Sarım normale uysun: çift yüzlü malzeme ön yüzü sarımdan bilir, ters sarımda ışık normali de ters döner
    const flip = _fn.dot(_av.copy(n0).add(n1).add(n2)) < 0;
    const order = flip ? [0, 2, 1] : [0, 1, 2];
    this.col.setHex(look.color);
    const kind = this.fine ? (look.k ?? 0) : 0;
    let zs = 1e3;
    if (kind > 0 && kind < 4) {
      const zc = (p0.z + p1.z + p2.z) / 3;
      for (const z of this.seams) if (Math.abs(z - zc) < Math.abs(zs - zc)) zs = z;
    }
    for (const i of order) {
      const p = this.v[i];
      const n = this.w[i];
      this.p.push(p.x, p.y, p.z);
      this.n.push(n.x, n.y, n.z);
      this.c.push(this.col.r, this.col.g, this.col.b);
      this.k.push(kind, look.shine);
      if (!this.fine) continue;
      if (kind === 4 && this.uv) this.s.push(...this.uv[i]);
      else this.s.push(p.z - zs, p.y);
    }
  }

  geo(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('dk', new THREE.Float32BufferAttribute(this.k, 2));
    if (this.fine) g.setAttribute('sd', new THREE.Float32BufferAttribute(this.s, 2));
    g.computeBoundingSphere();
    return g;
  }
}

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- yakın görünüşün malzemesi

const STEN = 512;
const STEN_H = 768;
const STEN_ROW = 24;
let stenCv: CanvasRenderingContext2D | null = null;
let stenTex: THREE.CanvasTexture | null = null;
const stenRows = new Map<string, { row: number; w: number } | null>();

/** Bütün yüklerin şablon yazıları tek dokuda, satır başına bir yazı (saydam zeminde beyaz). */
function stencilTexture(): THREE.Texture {
  if (stenTex) return stenTex;
  const cv = document.createElement('canvas');
  cv.width = STEN;
  cv.height = STEN_H;
  stenCv = cv.getContext('2d')!;
  stenTex = new THREE.CanvasTexture(cv);
  stenTex.anisotropy = 4;
  return stenTex;
}

function stencilRow(text: string): { row: number; w: number } | null {
  const have = stenRows.get(text);
  if (have !== undefined) return have;
  if (typeof document === 'undefined' || stenRows.size >= Math.floor(STEN_H / STEN_ROW)) return null;
  stencilTexture();
  const g = stenCv!;
  const row = stenRows.size;
  g.font = '700 20px "Arial Narrow", "Roboto Condensed", Arial, sans-serif';
  g.textBaseline = 'middle';
  g.fillStyle = '#fff';
  const w = Math.min(STEN - 6, Math.ceil(g.measureText(text).width));
  g.fillText(text, 3, row * STEN_ROW + STEN_ROW / 2 + 1, STEN - 6);
  stenTex!.needsUpdate = true;
  const out = { row, w: w + 6 };
  stenRows.set(text, out);
  return out;
}

/** Gövdenin yanına (sg: +1 sol, −1 sağ) sarılan bir satır yazı: zc ortası, y ekseninden kayma, h harf yüksekliği (wMax'a sığacak kadar küçülür); at(z): o z'de kesitin yarı eni ve yarı yüksekliği. */
function stencil(t: Tris, text: string, sg: 1 | -1, zc: number, dy: number, hMax: number, color: number, at: (z: number) => [number, number], cy = 0, wMax = Infinity): void {
  const c = stencilRow(text);
  if (!c) return;
  const h = Math.min(hMax, (wMax * STEN_ROW) / c.w);
  const w = (c.w / STEN_ROW) * h;
  const look: Look = { color, shine: 0.3, k: 4 };
  const NZ = 5;
  const NA = 2;
  const P = (i: number, j: number) => {
    // Bakana göre soldan sağa: sol yanda önden arkaya, sağ yanda arkadan öne
    const z = zc + sg * (0.5 - i / NZ) * w;
    const [a, b] = at(z);
    const y = dy + (0.5 - j / NA) * h;
    const s = Math.min(0.98, Math.max(-0.98, y / b));
    const x = a * Math.sqrt(1 - s * s);
    const n = V((sg * x) / (a * a), y / (b * b), 0).normalize();
    return { p: V(sg * x, cy + y, z).addScaledVector(n, 0.0016), n, uv: [(i / NZ) * (c.w / STEN), 1 - (c.row * STEN_ROW + (j / NA) * STEN_ROW) / STEN_H] as [number, number] };
  };
  for (let i = 0; i < NZ; i++) for (let j = 0; j < NA; j++) {
    const a = P(i, j);
    const b = P(i + 1, j);
    const d = P(i, j + 1);
    const e = P(i + 1, j + 1);
    t.uv = [a.uv, d.uv, e.uv];
    t.tri(a.p, d.p, e.p, a.n, d.n, e.n, look);
    t.uv = [a.uv, e.uv, b.uv];
    t.tri(a.p, e.p, b.p, a.n, e.n, b.n, look);
  }
  t.uv = null;
}

/**
 * Dış yüklerin yakın görünüşü (Orta, Yüksek): küçük parçaların malzemesi (models.ts detailMaterial) ve boyalı yüzeyin ince işi. Uzak görünüşte ve
 * küçük parçalarda (dk.x 0) o malzemeyle aynıdır.
 */
export function storeMaterial(): THREE.Material {
  const m = new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0x3a3a3a, shininess: 36, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    shader.uniforms.uNoise = { value: noiseTexture() };
    shader.uniforms.uSten = { value: stencilTexture() };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 dk;\nattribute vec2 sd;\nvarying vec2 vDk;\nvarying vec2 vSd;\nvarying vec3 vPs;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvDk = dk;\nvSd = sd;\nvPs = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', /* glsl */ `#include <common>
        ${ATMO_PARS}
        uniform highp sampler3D uNoise;
        uniform sampler2D uSten;
        varying vec2 vDk;
        varying vec2 vSd;
        varying vec3 vPs;
        // Bir sıra yuvarlak baş (perçin, vida): u sıra boyunca, v sıradan uzaklık (m); aralık ve yarıçap. Uzakta söner
        float headRow( float u, float v, float gap, float r ) {
          float s = u / gap;
          float on = 1.0 - smoothstep( 0.22, 0.6, fwidth( s ) );
          float d = length( vec2( ( fract( s ) - 0.5 ) * gap, v ) );
          return on * ( ( 1.0 - smoothstep( r, r * 1.5, d ) ) * 0.24 - 0.3 * ( 1.0 - smoothstep( r * 0.2, r * 0.62, length( vec2( ( fract( s ) - 0.5 ) * gap, v - r * 0.3 ) ) ) ) );
        }`)
      .replace('#include <color_fragment>', /* glsl */ `#include <color_fragment>
        float sk = floor( vDk.x + 0.5 );
        float skSpec = 1.0;
        if ( sk > 3.5 ) {
          if ( texture2D( uSten, vSd ).a < 0.4 ) discard;
        } else if ( sk > 0.5 ) {
          vec2 nA = texture( uNoise, vPs * vec3( 0.9, 0.9, 0.5 ) ).rg - 0.5;
          vec2 nB = texture( uNoise, vPs * 4.3 + 0.37 ).rg - 0.5;
          float ang = atan( vPs.x, vPs.y );
          // Boyanın ton farkı, akış boyunca uzanan ince izler, altta toz ve yağ
          float run = texture( uNoise, vec3( ang * 0.31831, vPs.z * 0.17, 0.2 ) ).g - 0.5;
          vec3 c = diffuseColor.rgb * ( 1.0 + 0.2 * nA.r + 0.13 * nB.g + 0.16 * run );
          c *= 1.0 - 0.16 * smoothstep( 0.1, -1.0, vPs.y / max( length( vPs.xy ), 0.02 ) ) * ( 0.7 + nA.g );
          float d = abs( vSd.x );
          float fw = fwidth( vSd.x );
          float thinl = min( 1.0, 0.0035 / max( fw, 1e-5 ) );
          if ( sk < 1.5 ) {
            // Çelik gövde: halka kaynak dikişi, dibinde kir, yer yer soyulup çeliği gösteren boya
            float bead = 1.0 - smoothstep( 0.0045, 0.007, d );
            c *= 1.0 + bead * thinl * 0.12 * sin( ang * length( vPs.xy ) * 620.0 ) * ( 1.0 - smoothstep( 0.6, 1.6, fw * 620.0 ) );
            c *= 1.0 - 0.3 * thinl * ( 1.0 - smoothstep( 0.0, 0.0025 + fw, abs( d - 0.0075 ) ) );
            c *= 1.0 - 0.2 * exp( - d * 26.0 ) * ( 0.75 + nB.r );
            vec2 nC = texture( uNoise, vPs * 11.0 + 0.61 ).rg - 0.5;
            float chip = smoothstep( 0.455, 0.49, nC.r * 0.72 + nC.g * 0.38 + nA.g * 0.34 );
            c = mix( c, vec3( 0.17, 0.155, 0.135 ), chip * 0.7 );
            skSpec += chip;
          } else {
            // Sac: ek yeri, iki yanında baş sıraları, ekten geriye akan kir
            c *= 1.0 - 0.5 * thinl * ( 1.0 - smoothstep( 0.0008, 0.0017 + fw, d ) );
            c *= 1.0 - 0.17 * exp( - d * 24.0 ) * ( 0.75 + nB.r ) - 0.14 * step( vSd.x, 0.0 ) * exp( vSd.x * 7.0 ) * smoothstep( 0.0, 0.3, run + nB.r * 0.5 );
            if ( d < 0.03 ) c *= 1.0 - ( sk < 2.5 ? headRow( ang * length( vPs.xy ), d - 0.012, 0.026, 0.003 ) : headRow( vSd.y, d - 0.014, 0.045, 0.0036 ) );
          }
          diffuseColor.rgb = c;
          skSpec *= 1.0 + 0.7 * nB.r - 0.5 * nA.g;
        }`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= vDk.y * skSpec;')
      .replace('#include <opaque_fragment>', /* glsl */ `
        // Çıplak metal tank göğü ve ufkun altındaki yeri yansıtır (yanındaki kaplama gibi)
        if ( sk > 1.5 && sk < 2.5 && vDk.y > 1.2 ) {
          vec3 tN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
          vec3 tV = normalize( ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz );
          vec3 tR = reflect( tV, tN );
          vec3 env = mix( atmoSky( normalize( vec3( tR.x, abs( tR.y ) + 0.05, tR.z ) ) ), atmoSky( normalize( vec3( tR.x, 0.06, tR.z ) ) ) * vec3( 0.34, 0.32, 0.27 ), smoothstep( 0.28, -0.6, tR.y ) );
          env = mix( vec3( dot( env, vec3( 0.3, 0.59, 0.11 ) ) ), env, 0.4 );
          outgoingLight = mix( outgoingLight, diffuseColor.rgb * env * 1.8, 0.42 );
        }
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'acStore';
  return m;
}

interface RevOpt {
  seg: number;
  look: Look | ((z: number, a: number) => Look);
  /** Keskin köşeler (profil sırası): normal iki yanda ayrı. */
  sharp?: number[];
  /** Kesit ölçeği (yassı tank, oval gondol) ve eksenin yüksekliği. */
  sx?: number;
  sy?: number;
  cy?: number;
}

/**
 * Eksen (z) çevresinde döndürülmüş profil. prof [z, r]: burundan kuyruğa (z azalarak) dış yüz, tersi iç yüz. Açı tepeden (+y)
 * +x'e doğru; dilim ortaları 0, 2π/seg… (tepede ve yanlarda dilim ortası: şerit ve askı kulağı düz yüze oturur).
 */
function revolve(t: Tris, prof: Prof, o: RevOpt): void {
  const { seg } = o;
  const sx = o.sx ?? 1;
  const sy = o.sy ?? 1;
  const cy = o.cy ?? 0;
  const a0 = -Math.PI / seg;
  const look = typeof o.look === 'function' ? o.look : () => o.look as Look;
  const sn: [number, number][] = [];
  for (let i = 0; i < prof.length - 1; i++) {
    const dz = prof[i + 1][0] - prof[i][0];
    const dr = prof[i + 1][1] - prof[i][1];
    const l = Math.hypot(dz, dr) || 1;
    sn.push([-dz / l, dr / l]);
  }
  const sharp = new Set(o.sharp ?? []);
  const nAt = (i: number, s: number): [number, number] => {
    if (sharp.has(i)) return sn[s];
    const a = sn[i - 1];
    const b = sn[i];
    if (!a) return b;
    if (!b) return a;
    const r = a[0] + b[0];
    const z = a[1] + b[1];
    const l = Math.hypot(r, z) || 1;
    return [r / l, z / l];
  };
  const P = (z: number, r: number, a: number) => V(r * sx * Math.sin(a), cy + r * sy * Math.cos(a), z);
  const N = (n: [number, number], a: number) => V((n[0] * Math.sin(a)) / sx, (n[0] * Math.cos(a)) / sy, n[1]).normalize();
  for (let i = 0; i < prof.length - 1; i++) {
    const [z0, r0] = prof[i];
    const [z1, r1] = prof[i + 1];
    if (z0 === z1 && r0 === r1) continue;
    const m0 = nAt(i, i);
    const m1 = nAt(i + 1, i);
    for (let k = 0; k < seg; k++) {
      const aa = a0 + (k * 2 * Math.PI) / seg;
      const ab = a0 + ((k + 1) * 2 * Math.PI) / seg;
      const lk = look((z0 + z1) / 2, k * ((2 * Math.PI) / seg));
      const p00 = P(z0, r0, aa);
      const p01 = P(z0, r0, ab);
      const p10 = P(z1, r1, aa);
      const p11 = P(z1, r1, ab);
      const n00 = N(m0, aa);
      const n01 = N(m0, ab);
      const n10 = N(m1, aa);
      const n11 = N(m1, ab);
      if (r1 > 1e-6) t.tri(p00, p10, p11, n00, n10, n11, lk);
      if (r0 > 1e-6) t.tri(p00, p11, p01, n00, n11, n01, lk);
    }
  }
}

/** Profilin z'deki yarıçapı (burundan kuyruğa sıralı profil). */
function profR(prof: Prof, z: number): number {
  for (let i = 0; i < prof.length - 1; i++) {
    const [z0, r0] = prof[i];
    const [z1, r1] = prof[i + 1];
    if (z <= z0 && z >= z1 && z0 !== z1) return r0 + ((r1 - r0) * (z - z0)) / (z1 - z0);
  }
  return 0;
}

/** Profili verilen z'lerde böl (renk bandının kenarı keskin olsun). */
function cut(prof: Prof, zs: number[]): Prof {
  const out: Prof = [];
  for (let i = 0; i < prof.length; i++) {
    out.push(prof[i]);
    const b = prof[i + 1];
    if (!b) break;
    const [z0, r0] = prof[i];
    const inner = zs.filter((z) => (z < z0 && z > b[0]) || (z > z0 && z < b[0])).sort((p, q) => (b[0] < z0 ? q - p : p - q));
    for (const z of inner) out.push([z, r0 + ((b[1] - r0) * (z - z0)) / (b[0] - z0)]);
  }
  return out;
}

/** Düz levha: dış hat (u, v) düzleminde dışbükey çokgen, o + u·U + v·W; kalınlık w (0: tek yüz, çift yüzlü malzeme). */
function plate(t: Tris, pts: [number, number][], o: THREE.Vector3, U: THREE.Vector3, W: THREE.Vector3, w: number, look: Look): void {
  const n = V(0, 0, 0).crossVectors(U, W).normalize();
  const at = (u: number, v: number, s: number) => o.clone().addScaledVector(U, u).addScaledVector(W, v).addScaledVector(n, s);
  const top = pts.map(([u, v]) => at(u, v, w / 2));
  const bot = pts.map(([u, v]) => at(u, v, -w / 2));
  const nn = n.clone().negate();
  for (let i = 1; i < pts.length - 1; i++) {
    t.tri(top[0], top[i], top[i + 1], n, n, n, look);
    if (w > 0) t.tri(bot[0], bot[i + 1], bot[i], nn, nn, nn, look);
  }
  if (w <= 0) return;
  let cu = 0;
  let cv = 0;
  for (const [u, v] of pts) {
    cu += u / pts.length;
    cv += v / pts.length;
  }
  const c = at(cu, cv, 0);
  for (let i = 0; i < pts.length; i++) {
    const j = (i + 1) % pts.length;
    const e = V(0, 0, 0).subVectors(top[j], top[i]);
    const s = V(0, 0, 0).crossVectors(e, n).normalize();
    const mid = top[i].clone().add(top[j]).multiplyScalar(0.5);
    if (s.dot(mid.sub(c)) < 0) s.negate();
    t.tri(top[i], top[j], bot[j], s, s, s, look);
    t.tri(top[i], bot[j], bot[i], s, s, s, look);
  }
}

/** Dikdörtgen kutu (eksenlere paralel). */
function box(t: Tris, x: number, y: number, z: number, sx: number, sy: number, sz: number, look: Look): void {
  const hx = sx / 2;
  const hz = sz / 2;
  plate(t, [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]], V(x, y, z), V(1, 0, 0), V(0, 0, 1), sy, look);
}

const _q = new THREE.Quaternion();
const _zAxis = new THREE.Vector3(0, 0, 1);

/** a'dan b'ye boru (uçlar kapalı): çubuk, namlu, yalpa desteği. */
function tube(t: Tris, a: THREE.Vector3, b: THREE.Vector3, ra: number, rb: number, seg: number, look: Look, caps = true): void {
  const d = V(0, 0, 0).subVectors(b, a);
  const L = d.length();
  if (L < 1e-6) return;
  _q.setFromUnitVectors(_zAxis, d.divideScalar(L));
  t.place(new THREE.Matrix4().compose(a, _q, V(1, 1, 1)));
  const prof: Prof = caps ? [[L, 0], [L, rb], [0, ra], [0, 0]] : [[L, rb], [0, ra]];
  revolve(t, prof, { seg, look, sharp: caps ? [1, 2] : [] });
  t.place(null);
}

/**
 * Dikey uzatılmış kesit (xz düzleminde, dışbükey kapalı halka; burundan saat yönünde): askı gövdesi. Yanlar yumuşak, alt kapak düz.
 * top: üst uçtaki kesit ayrıysa (aynı sayıda nokta): yanlar ve ön kenar ona doğru eğilir.
 */
function prism(t: Tris, sec: [number, number][], y0: number, y1: number, look: Look, sharpTail = true, top = sec): void {
  const n = sec.length;
  const en: THREE.Vector3[] = [];
  let cx = 0;
  let cz = 0;
  for (const [x, z] of sec) {
    cx += x / n;
    cz += z / n;
  }
  for (let i = 0; i < n; i++) {
    const [x0, z0] = sec[i];
    const [x1, z1] = sec[(i + 1) % n];
    const s = V(z1 - z0, 0, -(x1 - x0)).normalize();
    if (s.x * ((x0 + x1) / 2 - cx) + s.z * ((z0 + z1) / 2 - cz) < 0) s.negate();
    if (top !== sec) {
      const T = V((top[i][0] + top[(i + 1) % n][0] - x0 - x1) / 2, y1 - y0, (top[i][1] + top[(i + 1) % n][1] - z0 - z1) / 2);
      s.addScaledVector(T, -s.dot(T) / T.lengthSq()).normalize();
    }
    en.push(s);
  }
  // Arka kenar (en geride kalan noktalar) keskin
  const zMin = Math.min(...sec.map((p) => p[1]));
  const vn = (i: number, e: number) => (sharpTail && sec[i][1] < zMin + 1e-6 ? en[e] : en[(i + n - 1) % n].clone().add(en[i]).normalize());
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a0 = V(sec[i][0], y0, sec[i][1]);
    const a1 = V(top[i][0], y1, top[i][1]);
    const b0 = V(sec[j][0], y0, sec[j][1]);
    const b1 = V(top[j][0], y1, top[j][1]);
    const na = vn(i, i);
    const nb = vn(j, i);
    t.tri(a0, b0, b1, na, nb, nb, look);
    t.tri(a0, b1, a1, na, nb, na, look);
  }
  const down = V(0, -1, 0);
  const c = V(cx, y0, cz);
  for (let i = 0; i < n; i++) t.tri(c, V(sec[(i + 1) % n][0], y0, sec[(i + 1) % n][1]), V(sec[i][0], y0, sec[i][1]), down, down, down, look);
}

/** NACA 00xx kalınlık dağılımı (önden arkaya u; yarı kalınlık, en çok 0,5). */
const foilHalf = (u: number) => 5 * (0.2969 * Math.sqrt(u) - 0.126 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4);

/** Simetrik kanat kesiti (ön +z): veter c, en kalın yer th; nokta sayısı ayrıntıya göre. */
function airfoil(c: number, th: number, q: number, z0 = 0): [number, number][] {
  const st = q === 1 ? [0.04, 0.12, 0.25, 0.42, 0.62, 0.82, 1] : [0.2, 0.55, 1];
  // Arka kenar 4 mm küt
  const half = (u: number) => Math.max(0.002 / th, foilHalf(u));
  const right: [number, number][] = st.map((u) => [-half(u) * th, z0 + c / 2 - u * c]);
  const left: [number, number][] = st.slice().reverse().map((u) => [half(u) * th, z0 + c / 2 - u * c]);
  return [[0, z0 + c / 2], ...right, ...left];
}

// ---------------------------------------------------------------- renkler

const METAL = { color: 0x3c3c41, shine: 1 };
const BRASS = { color: 0x9b8f67, shine: 1.6 };
const STEEL = { color: 0x8d9094, shine: 1.6 };
const NOZZLE = { color: 0x232325, shine: 0.6 };
const BARREL = { color: 0x2c2c30, shine: 1.3 };

/** Bomba ülkesi: boya, kuyruk, burun. */
type BombStyle = 'us' | 'uk' | 'de' | 'su' | 'jpn' | 'jpa';

export function bombStyle(id: string, nation: string | null): BombStyle {
  if (id.startsWith('sc')) return 'de';
  if (id.startsWith('fab')) return 'su';
  if (id.startsWith('jpa')) return 'jpa';
  if (id.startsWith('jp')) return 'jpn';
  return nation === 'uk' || nation === 'ukd' || nation === 'ukn' ? 'uk' : 'us';
}

interface BombPaint {
  body: number;
  /** Renk bantları: burundan oran [başı, sonu, renk]. */
  bands: [number, number, number][];
  tail: 'box' | 'ring';
  nose: 'fuze' | 'round';
  /** Askı: iki kulak (ABD, İngiliz, Sovyet), tek kuşak (Alman), iki kuşak (Japon). */
  hang: 'lugs' | 'band' | 'bands';
  prof: Prof;
}

const YELLOW = 0xc9a42c;
// Profiller: [burundan oran, yarıçap oranı]; tapa ve kuyruk ayrı
const GP: Prof = [[0.05, 0.16], [0.06, 0.34], [0.09, 0.58], [0.13, 0.77], [0.18, 0.9], [0.24, 0.975], [0.3, 1], [0.56, 1], [0.6, 0.985], [0.67, 0.88], [0.75, 0.7], [0.82, 0.55], [0.86, 0.5]];
const SC: Prof = [[0, 0], [0.008, 0.3], [0.03, 0.56], [0.07, 0.78], [0.12, 0.92], [0.18, 0.985], [0.24, 1], [0.54, 1], [0.6, 0.97], [0.68, 0.84], [0.76, 0.66], [0.83, 0.5], [0.85, 0.47]];
const FAB: Prof = [[0.05, 0.13], [0.08, 0.34], [0.13, 0.58], [0.19, 0.78], [0.26, 0.92], [0.33, 0.99], [0.38, 1], [0.6, 1], [0.66, 0.95], [0.74, 0.8], [0.82, 0.62], [0.87, 0.52]];
const JPB: Prof = [[0.05, 0.15], [0.07, 0.36], [0.11, 0.6], [0.16, 0.8], [0.22, 0.93], [0.28, 0.99], [0.33, 1], [0.55, 1], [0.6, 0.97], [0.68, 0.84], [0.77, 0.64], [0.85, 0.47], [0.88, 0.42]];

const BOMB: Record<BombStyle, BombPaint> = {
  // ABD: zeytin yeşili, dolu bombada burun ve kuyrukta sarı bant (1942'den)
  us: { body: 0x4d4f35, bands: [[0.165, 0.195, YELLOW], [0.535, 0.56, YELLOW]], tail: 'box', nose: 'fuze', hang: 'lugs', prof: GP },
  // İngiliz: koyu yeşil, burunda kırmızı bant (dolu)
  uk: { body: 0x37432f, bands: [[0.14, 0.17, 0xa3332b]], tail: 'box', nose: 'fuze', hang: 'lugs', prof: GP },
  // Alman SC: gri yeşil, kuyruk konisinde sarı şeritler (yarıçapta, kanatçıkların arasında)
  de: { body: 0x62665a, bands: [], tail: 'ring', nose: 'round', hang: 'band', prof: SC },
  su: { body: 0x5a625a, bands: [], tail: 'box', nose: 'fuze', hang: 'lugs', prof: FAB },
  jpn: { body: 0x50555a, bands: [], tail: 'ring', nose: 'fuze', hang: 'bands', prof: JPB },
  jpa: { body: 0x5f604d, bands: [], tail: 'ring', nose: 'fuze', hang: 'bands', prof: JPB },
};

/** Profil oranlarını gerçek ölçüye çevir (z burundan geriye). */
const scaleProf = (prof: Prof, L: number, R: number): Prof => prof.map(([f, r]) => [L / 2 - f * L, r * R]);

/** Uzak görünüşte profilin seyrek hâli: uçlar ve en geniş yerin iki ucu. */
function thinProf(prof: Prof): Prof {
  if (prof.length <= 6) return prof;
  const keep = new Set([0, prof.length - 1]);
  const max = Math.max(...prof.map((p) => p[1]));
  const wide = prof.map((p, i) => (p[1] >= max * 0.97 ? i : -1)).filter((i) => i >= 0);
  keep.add(wide[0]);
  keep.add(wide[wide.length - 1]);
  keep.add(Math.round(wide[0] / 2));
  keep.add(Math.round((wide[wide.length - 1] + prof.length - 1) / 2));
  return prof.filter((_, i) => keep.has(i));
}

/** Kanatçıklar (X düzeni: askıya ve yere çarpmasın): kökü eksende, dış ucu rTip; ön kenar geriye yatık. */
function fins(t: Tris, rTip: number, zFront: number, zBack: number, sweep: number, w: number, look: Look, q: number, rRoot = 0): void {
  for (let k = 0; k < (q === 2 ? 2 : 4); k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const U = V(Math.sin(a), Math.cos(a), 0);
    // Uzakta iki çapraz levha (eksenden iki yana)
    const r0 = q === 2 ? -rTip : rRoot;
    const pts: [number, number][] = q === 2
      ? [[r0, zBack], [rTip, zBack], [rTip, zFront - sweep], [r0, zFront - sweep]]
      : [[r0, zBack], [rTip, zBack], [rTip, zFront - sweep], [r0, zFront]];
    plate(t, pts, V(0, 0, 0), U, V(0, 0, 1), q === 2 ? 0 : w, look);
  }
}

/** Askı kulağı (halka) tepede; z'de, gövdenin yarıçapı R. */
function lug(t: Tris, z: number, R: number, q: number): void {
  const r = THREE.MathUtils.clamp(R * 0.09, 0.016, 0.03);
  if (q !== 1) {
    box(t, 0, R + r * 0.7, z, r * 0.5, r * 1.6, r * 2, METAL);
    return;
  }
  const g = new THREE.TorusGeometry(r, r * 0.26, 4, 10).rotateY(Math.PI / 2).translate(0, R + r * 0.8, z).toNonIndexed();
  const p = g.getAttribute('position');
  const n = g.getAttribute('normal');
  const a = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)];
  const b = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)];
  for (let i = 0; i < p.count; i += 3) {
    for (let j = 0; j < 3; j++) {
      a[j].fromBufferAttribute(p, i + j);
      b[j].fromBufferAttribute(n, i + j);
    }
    t.tri(a[0], a[1], a[2], b[0], b[1], b[2], METAL);
  }
  box(t, 0, R + 0.002, z, r * 0.9, r * 0.5, r * 2.6, METAL);
}

/** Bombanın yanındaki şablon yazı (iki satır) ve rengi: türü ve patlayıcısı. */
function bombText(id: string, style: BombStyle): { a: string; b: string; color: number } | null {
  const n = /^(lb|fab)(\d+)$/.exec(id);
  if (!n) return null;
  if (n[1] === 'fab') return { a: `ФАБ-${n[2]}`, b: 'ТРОТИЛ', color: 0x23261f };
  if (style === 'uk') return { a: `G.P. ${n[2]} LB MK IV`, b: 'AMATOL', color: 0xb9b29a };
  const an: Record<string, string> = { 100: 'AN-M30A1', 250: 'AN-M57A1', 500: 'AN-M64A1', 1000: 'AN-M65A1' };
  return { a: `BOMB GP ${n[2]} LB ${an[n[2]] ?? ''}`, b: 'TRITONAL', color: YELLOW };
}

/** Bomba (askısız): gövde, tapa, kuyruk, askı kulakları ya da kuşakları. */
function bomb(t: Tris, id: string, style: BombStyle, L: number, R: number, q: number): void {
  const s = BOMB[style];
  const seg = q === 1 ? 24 : q === 0 ? 8 : 6;
  const paint: Look = { color: s.body, shine: 0.45, k: 1 };
  const zOf = (f: number) => L / 2 - f * L;
  t.seams = [zOf(0.235), zOf(0.605)];
  const bandAt = (z: number) => s.bands.find(([b0, b1]) => z <= zOf(b0) && z >= zOf(b1));
  let prof = scaleProf(s.prof, L, R);
  const tailEnd = prof[prof.length - 1];
  // Kuyruk ucu: konik başlık (kuyruk tapası) ya da düz kapak
  prof = [...prof, [tailEnd[0] - R * 0.08, tailEnd[1] * 0.7], [tailEnd[0] - R * 0.16, 0]];
  if (q === 2) prof = thinProf(prof);
  else if (q === 1) prof = cut(prof, s.bands.flatMap(([b0, b1]) => [zOf(b0), zOf(b1)]));
  const nose = prof[0];
  if (s.nose === 'fuze' && nose[1] > 0) prof = [[nose[0], 0], ...prof];
  const coneStart = zOf(style === 'de' ? 0.6 : 0.62);
  revolve(t, prof, {
    seg, sharp: s.nose === 'fuze' ? [1, prof.length - 3] : [prof.length - 3],
    look: (z, a) => {
      const b = q === 1 ? bandAt(z) : undefined;
      if (b) return { color: b[2], shine: 0.45, k: 1 };
      // Alman SC: kuyruk konisinde tepe, alt ve yanlarda sarı şerit (kanatçıklar 45°'de)
      if (style === 'de' && q === 1 && z < coneStart && z > tailEnd[0]) {
        const m = a % (Math.PI / 2);
        if (m < 0.2 || m > Math.PI / 2 - 0.2) return { color: YELLOW, shine: 0.45, k: 1 };
      }
      return paint;
    },
  });
  // Burun tapası ve kanatçıklı kurma pervanesi (ABD, İngiliz, Sovyet, Japon)
  const zn = nose[0];
  if (s.nose === 'fuze' && q !== 2) {
    const fr = nose[1];
    const fl = L * 0.05;
    revolve(t, [[zn + fl, 0], [zn + fl, fr * 0.42], [zn + fl * 0.7, fr * 0.7], [zn + fl * 0.25, fr * 0.92], [zn, fr * 0.95]], {
      seg: q === 1 ? 12 : 6, sharp: [1, 4], look: BRASS,
    });
    if (q === 1) {
      // Kurma teli: askının önünden gövdenin sırtı boyunca tapanın pervanesine (bomba düşünce tel askıda kalır, pervane döner)
      const body = scaleProf(s.prof, L, R);
      const wire = [0.23, 0.17, 0.12, 0.085, 0.06].map((f) => V(0, profR(body, zOf(f)) + 0.012, zOf(f)));
      wire.push(V(0, fr * 0.75, zn + fl * 0.5));
      for (let i = 0; i < wire.length - 1; i++) tube(t, wire[i], wire[i + 1], 0.0025, 0.0025, 4, STEEL, false);
      const zv = zn + fl * 0.55;
      for (const sg of [-1, 1]) {
        const tw = 0.45 * sg;
        plate(t, [[fr * 0.5, -fl * 0.12], [fr * 2.6, -fl * 0.16], [fr * 2.6, fl * 0.16], [fr * 0.5, fl * 0.12]], V(0, 0, zv), V(sg, 0, 0), V(0, Math.sin(tw), Math.cos(tw)), 0.002, STEEL);
      }
    }
  }
  if (q === 2) {
    fins(t, R * 0.95, zOf(0.66), zOf(1), 0, 0, paint, 2);
    return;
  }
  // Kuyruk: X düzeninde dört kanatçık; kutu (kare, kenarları yatay ve dikey) ya da halka destek
  const wFin = Math.max(0.004, R * 0.025);
  const zf0 = zOf(style === 'de' ? 0.58 : 0.62);
  const zf1 = zOf(1);
  const finLook: Look = { color: s.body, shine: 0.4, k: 1 };
  if (s.tail === 'box') {
    const h = R * 0.95;
    fins(t, h * Math.SQRT2, zf0, zf1, L * 0.06, wFin, finLook, q);
    const zb = zOf(style === 'su' ? 0.8 : 0.83);
    const sides: [THREE.Vector3, THREE.Vector3][] = [[V(0, h, 0), V(1, 0, 0)], [V(0, -h, 0), V(1, 0, 0)], [V(h, 0, 0), V(0, 1, 0)], [V(-h, 0, 0), V(0, 1, 0)]];
    for (const [o, U] of sides) plate(t, [[-h, zf1], [h, zf1], [h, zb], [-h, zb]], o, U, V(0, 0, 1), wFin, finLook);
    // İç çapraz destekler (kutunun ön kenarında)
    if (q === 1) for (const [o, U] of sides) plate(t, [[-h * 0.98, zb - L * 0.012], [h * 0.98, zb - L * 0.012], [h * 0.98, zb], [-h * 0.98, zb]], o, U, V(0, 0, 1), wFin * 2.2, finLook);
  } else {
    const rr = R * 0.93;
    fins(t, rr, zf0, zf1, L * 0.05, wFin, finLook, q);
    const zr = zOf(0.86);
    const th = Math.max(0.004, R * 0.03);
    revolve(t, [[zr, rr + th], [zf1, rr + th], [zf1, rr - th], [zr, rr - th], [zr, rr + th]], { seg, sharp: [0, 1, 2, 3, 4], look: finLook });
    // Alman SC 250 ve üstü: kanatçık köklerinde ikinci (iç) destek çemberi
    if (style === 'de' && q === 1 && R > 0.15) {
      const zi = zOf(0.93);
      revolve(t, [[zi, R * 0.62], [zi - L * 0.02, R * 0.62], [zi - L * 0.02, R * 0.58], [zi, R * 0.58], [zi, R * 0.62]], { seg: 12, sharp: [0, 1, 2, 3, 4], look: finLook });
    }
  }
  // Kanatçık takımının gövdeye bağlandığı bilezik
  if (q === 1) {
    const zc = coneStart + L * 0.01;
    const rb = (z: number) => profR(prof, z);
    revolve(t, [[zc + L * 0.012, rb(zc + L * 0.012) - 0.002], [zc + L * 0.006, rb(zc) + R * 0.025], [zc - L * 0.006, rb(zc) + R * 0.025], [zc - L * 0.012, rb(zc - L * 0.012) - 0.002]], { seg, look: { color: s.body, shine: 0.6 } });
    // Kuyruk tapası ve kurma kanatçıkları (arkadan görünür)
    const zt = tailEnd[0] - R * 0.3;
    tube(t, V(0, 0, tailEnd[0] - R * 0.1), V(0, 0, zt), R * 0.14, R * 0.12, 8, BRASS);
    if (s.nose === 'fuze') for (const sg of [-1, 1]) plate(t, [[R * 0.08, -R * 0.03], [R * 0.36, -R * 0.04], [R * 0.36, R * 0.04], [R * 0.08, R * 0.03]], V(0, 0, zt - R * 0.03), V(0, sg, 0), V(0.4 * sg, 0, 0.92), 0.002, STEEL);
  }
  const txt = q === 1 ? bombText(id, style) : null;
  if (txt) {
    const h = THREE.MathUtils.clamp(R * 0.27, 0.022, 0.06);
    const at = (z: number): [number, number] => [profR(prof, z), profR(prof, z)];
    for (const sg of [1, -1] as const) {
      stencil(t, txt.a, sg, zOf(0.385), h * 0.6, h, txt.color, at, 0, L * 0.27);
      stencil(t, txt.b, sg, zOf(0.385), -h * 0.6, h * 0.8, txt.color, at, 0, L * 0.2);
    }
  }
  // Askı: kulaklar ya da kuşak(lar)
  if (s.hang === 'lugs') {
    const d = THREE.MathUtils.clamp(L * 0.11, 0.17, 0.38);
    const zc = zOf(0.4);
    lug(t, zc + d, R, q);
    lug(t, zc - d, R, q);
  } else {
    const zs = s.hang === 'band' ? [zOf(0.4)] : [zOf(0.3), zOf(0.52)];
    for (const zb of zs) {
      if (q === 1) revolve(t, [[zb + L * 0.018, R * 0.995], [zb + L * 0.015, R * 1.025], [zb - L * 0.015, R * 1.025], [zb - L * 0.018, R * 0.995]], { seg, look: METAL });
      lug(t, zb, R * 1.02, q);
    }
  }
  // Alman SC: yan tapa (gövdenin sağında, enine elektrikli tapanın başı)
  if (style === 'de' && q === 1) {
    const zt = zOf(0.33);
    tube(t, V(-R * 0.96, 0, zt), V(-R * 1.03, 0, zt), R * 0.11, R * 0.1, 10, BRASS);
  }
}

/** Yakıt tankı biçimleri. */
const TANK: Prof = [[0, 0], [0.012, 0.25], [0.035, 0.47], [0.07, 0.66], [0.12, 0.81], [0.19, 0.92], [0.28, 0.985], [0.38, 1], [0.5, 0.985], [0.62, 0.93], [0.73, 0.82], [0.83, 0.65], [0.91, 0.44], [0.97, 0.2], [1, 0.05], [1, 0]];
const JET_TANK: Prof = [[0, 0], [0.01, 0.2], [0.035, 0.42], [0.08, 0.66], [0.15, 0.85], [0.23, 0.96], [0.3, 1], [0.62, 1], [0.7, 0.96], [0.8, 0.82], [0.9, 0.58], [0.97, 0.3], [1, 0.12], [1, 0]];
const TIP_TANK: Prof = [[0, 0], [0.012, 0.18], [0.04, 0.4], [0.09, 0.64], [0.16, 0.84], [0.25, 0.96], [0.33, 1], [0.66, 1], [0.75, 0.95], [0.85, 0.8], [0.93, 0.56], [0.98, 0.3], [1, 0.1], [1, 0]];

/** F-104'ün kanat ucu (170 galon) ve kanat altı (195 galon) tankı: uzun sivri burun, sivrilen kuyruk (fotoğraftan ölçüldü). */
const STAR_TANK: Prof = [[0, 0], [0.005, 0.15], [0.038, 0.32], [0.09, 0.55], [0.146, 0.73], [0.222, 0.885], [0.28, 0.96], [0.37, 1], [0.56, 1], [0.656, 0.965], [0.75, 0.84], [0.844, 0.59], [0.89, 0.42], [0.94, 0.25], [1, 0.04], [1, 0]];
const STAR_TANKS = new Set(['tip500', 'tank575']);
/** MiG-19'un 760 litresi, F-100 ve F-84F'nin 275 galonu: silindire yakın uzun gövde, sivrilen iki uç. */
const LONG_TANK: Prof = [[0, 0], [0.008, 0.16], [0.03, 0.36], [0.075, 0.6], [0.13, 0.79], [0.2, 0.92], [0.28, 0.985], [0.34, 1], [0.6, 1], [0.68, 0.965], [0.77, 0.85], [0.86, 0.64], [0.93, 0.4], [0.98, 0.17], [1, 0.05], [1, 0]];

/** Hunter'ın tankları: sırtı koyu deniz grisi, altı krem. */
const UK_TANKS = new Set(['tank364', 'tank836', 'tank727']);
UK_TANKS.add('tank909');
const UK_TANK_TOP: Look = { color: 0x7c8082, shine: 0.6, k: 2 };
const UK_TANK_LOW: Look = { color: 0xc6c3b5, shine: 0.6, k: 2 };
/** Scimitar'ınki donanma boyasında. */
const NAVY_TANK_TOP: Look = { color: 0x565e65, shine: 0.6, k: 2 };
const NAVY_TANK_LOW: Look = { color: 0xd6d8d5, shine: 0.6, k: 2 };

export interface StoreColors {
  /** Uçağın alt rengi (askı, tank, gondol). */
  under: number;
  /** Çıplak metal tank (ABD). */
  metalTanks: boolean;
}

const darker = (c: number, k: number) => new THREE.Color(c).multiplyScalar(k).getHex();

/**
 * İngiliz gövde altı tankı (Spitfire'ın "slipper" tankı, Meteor'un karın tankı): askısız, gövdeye yaslı yassı tank (2026-12-19;
 * yuvarlak tank askıda sarkıyor, Spitfire'da duruşta yere değiyordu). Attacker'ınki zaten yassı (tank850).
 */
export function slipperTank(st: StoreDef, kind: HardpointKind, nation: string | null): boolean {
  return st.kind === 'tank' && kind === 'center' && st.id !== 'tank850' && (nation === 'uk' || nation === 'ukd' || nation === 'ukn');
}

/** Tankın biçimi: kesit ölçeği ve tepe yüksekliği (yassı karın tankı ekseni yukarı kayar, askısı kısa kalır). */
function tankShape(id: string, slipper = false): { prof: Prof; sx: number; sy: number } {
  if (slipper) return { prof: TANK, sx: 1.4, sy: 0.5 };
  if (id === 'tank850') return { prof: TANK, sx: 1.3, sy: 0.62 };
  if (id === 'tank450') return { prof: JET_TANK, sx: 1, sy: 1 };
  if (id === 'tank590' || id === 'tank890' || id === 'tank400' || id === 'tank510' || UK_TANKS.has(id)) return { prof: LONG_TANK, sx: 1, sy: 1 };
  if (id === 'tip550' || id === 'tip150') return { prof: TIP_TANK, sx: 1, sy: 1 };
  if (STAR_TANKS.has(id)) return { prof: STAR_TANK, sx: 1, sy: 1 };
  return { prof: TANK, sx: 1, sy: 1 };
}

/** Jet tankının yanındaki yazı: yakıtı ve hacmi (adından); eski uçaklarda yok. */
function tankText(st: StoreDef, nation: string | null): string | null {
  const l = /\(([\d.]+) L\)/.exec(st.name)?.[1];
  const v = l ? Number(l.replace('.', '')) : 0;
  if (v < 580 && nation !== 'brd4') return null;
  if (nation?.startsWith('brd')) return `KRAFTSTOFF JP-4  ${v} L`;
  if (nation?.startsWith('ddr')) return `KRAFTSTOFF T-1  ${v} L`;
  if (nation === 'su50') return `ТОПЛИВО Т-1  ${v} Л`;
  if (nation?.startsWith('us')) return `FUEL JP-4  ${Math.round(v / 18.927) * 5} US GAL`;
  return null;
}

function tank(t: Tris, st: StoreDef, L: number, R: number, q: number, col: StoreColors, nation: string | null, slipper = false): void {
  const { prof: p0, sx, sy } = tankShape(st.id, slipper);
  const cy = (1 - sy) * R;
  const metal = col.metalTanks;
  const two = UK_TANKS.has(st.id);
  const [tt, tl] = st.id === 'tank727' ? [NAVY_TANK_TOP, NAVY_TANK_LOW] : [UK_TANK_TOP, UK_TANK_LOW];
  const paint: Look = two ? tt : metal ? { color: 0xb3b7bb, shine: 1.5, k: 2 } : { color: col.under, shine: 0.6, k: 2 };
  const seam: Look = metal ? { color: 0x83878c, shine: 1.2 } : { color: darker(col.under, 0.82), shine: 0.5 };
  const seg = q === 1 ? 28 : q === 0 ? 8 : 6;
  let prof = scaleProf(p0, L, R);
  if (q === 2) prof = thinProf(prof);
  // Sac halkaların ekleri (perçinli; gölgelendirici çizer): aralarının ortasından bölünür, her parça kendi ekine en yakın
  t.seams = [0.085, 0.27, 0.46, 0.65, 0.85].map((f) => L / 2 - f * L);
  if (q === 1) prof = cut(prof, t.seams.slice(1).map((z, i) => (z + t.seams[i]) / 2));
  revolve(t, prof, { seg, sx, sy, cy, sharp: [prof.length - 2], look: two ? (_z, a) => (Math.cos(a) > -0.18 ? tt : tl) : paint });
  if (q === 2) return;
  const rAt = (z: number) => profR(prof, z);
  if (q === 1) {
    // Birleşme flanşı (iki yarım: yatay düzlemde) ya da çevre dikişleri (ABD)
    if (!metal) {
      const steps = prof.filter(([, r]) => r > 0.01);
      const out = 0.013;
      // Sol ve sağ şerit (parça parça: dış hat dışbükey değil)
      for (const sg of [-1, 1]) {
        for (let i = 0; i < steps.length - 1; i++) {
          const [za, ra] = steps[i];
          const [zb, rb] = steps[i + 1];
          plate(t, [[sg * (ra * sx - 0.01), za], [sg * (ra * sx + out), za], [sg * (rb * sx + out), zb], [sg * (rb * sx - 0.01), zb]], V(0, cy, 0), V(1, 0, 0), V(0, 0, 1), 0.007, seam);
        }
      }
    }
    // Dolum kapağı (tepede, önde) ve havalandırma borusu (arkada)
    const zc = L / 2 - L * 0.24;
    const top = cy + rAt(zc) * sy;
    // Kapağın çevresinde kırmızı halka, altta boşaltma tapası
    tube(t, V(0, top - 0.006, zc), V(0, top + 0.002, zc), 0.064, 0.064, 18, { color: 0x9c2f27, shine: 0.5 });
    tube(t, V(0, top - 0.01, zc), V(0, top + 0.022, zc), 0.045, 0.04, 12, seam);
    const low = cy - rAt(0) * sy;
    tube(t, V(0, low + 0.008, 0), V(0, low - 0.006, 0), 0.03, 0.026, 10, seam);
    const txt = tankText(st, nation);
    if (txt) {
      const h = THREE.MathUtils.clamp(R * 0.2, 0.034, 0.055);
      for (const sg of [1, -1] as const) stencil(t, txt, sg, L * 0.13, R * 0.3 * sy, h, 0x26282a, (z) => [rAt(z) * sx, rAt(z) * sy], cy);
    }
    tube(t, V(0, top + 0.022, zc), V(0, top + 0.03, zc), 0.028, 0.02, 10, METAL);
    const zv = -L / 2 + L * 0.1;
    tube(t, V(0, cy + rAt(zv) * sy - 0.01, zv), V(0, cy + rAt(zv) * sy + 0.035, zv - 0.05), 0.008, 0.008, 5, METAL);
    // Yakıt ve hava borusu: askının arkasından tankın sırtına (dirsekli)
    if (st.id !== 'tip550' && st.id !== 'tip500' && st.id !== 'tip150' && !slipper) {
      const zp = L * 0.07 - THREE.MathUtils.clamp(L * 0.3, 0.34, 1.1) * 0.3;
      const y0 = cy + rAt(zp) * sy;
      const a = V(0.035, y0 + 0.1, zp);
      const b = V(0.05, y0 + 0.03, zp - 0.06);
      tube(t, a, b, 0.012, 0.012, 6, METAL);
      tube(t, b, V(0.05, y0 - 0.01, zp - 0.07), 0.016, 0.016, 6, METAL);
    }
  }
  // F-104 tankı: kuyrukta iki yatay kanatçık; uçtakinde ayrıca yüksek dik kanatçık ve altında kısa bir tane
  if (STAR_TANKS.has(st.id)) {
    const zt = (f: number) => L / 2 - f * L;
    const fin = (u: THREE.Vector3, h: number, f0: number, f1: number, f2: number, f3: number) =>
      plate(t, [[0.03, zt(f3)], [h, zt(f2)], [h, zt(f1)], [0.03, zt(f0)]], V(0, 0, 0), u, V(0, 0, 1), q === 2 ? 0 : 0.016, paint);
    for (const s of [1, -1]) fin(V(s, 0, 0), 0.36, 0.875, 0.93, 0.985, 0.998);
    if (st.id === 'tip500') {
      fin(V(0, 1, 0), 0.48, 0.885, 0.912, 0.985, 1.012);
      if (q !== 2) fin(V(0, -1, 0), 0.22, 0.89, 0.9, 0.98, 1);
    }
  }
  // MiG-19 tankı: kuyrukta iki yatay kanatçık
  if (st.id === 'tank590') {
    const zt = (f: number) => L / 2 - f * L;
    for (const s of [1, -1]) plate(t, [[0.03, zt(0.985)], [R * 1.25, zt(0.97)], [R * 1.25, zt(0.9)], [0.03, zt(0.82)]], V(0, 0, 0), V(s, 0, 0), V(0, 0, 1), q === 2 ? 0 : 0.012, paint);
  }
  // Su-7'nin tankları: kuyrukta iki kısa yatay kanatçık, ortada iki kırmızı kuşak ve aralarında ince sarı şerit
  if (st.id === 'tank510') {
    const zt = (f: number) => L / 2 - f * L;
    for (const s of [1, -1]) plate(t, [[0.03, zt(0.985)], [R * 1.15, zt(0.975)], [R * 1.15, zt(0.915)], [0.03, zt(0.85)]], V(0, 0, 0), V(s, 0, 0), V(0, 0, 1), q === 2 ? 0 : 0.012, paint);
    if (q === 1) {
      const ring = (f: number, w: number, color: number) => {
        const zb = zt(f);
        const r = rAt(zb);
        revolve(t, [[zb + w, r * 0.998], [zb + w * 0.94, r + 0.0025], [zb - w * 0.94, r + 0.0025], [zb - w, r * 0.998]], { seg, look: { color, shine: 0.5 } });
      };
      ring(0.37, 0.035, 0x9c2f27);
      ring(0.57, 0.035, 0x9c2f27);
      ring(0.47, 0.012, YELLOW);
    }
  }
  // Hunter'ın 230 galonluğu: kuyrukta geriye yatık, uçları aşağı sarkan iki kanatçık; altta iki küçük kutu (fotoğraftan)
  if (st.id === 'tank836') {
    const zt = (f: number) => L / 2 - f * L;
    for (const s of [1, -1]) plate(t, [[0.03, zt(0.995)], [R * 1.6, zt(1.07)], [R * 1.6, zt(1.04)], [0.05, zt(0.9)]], V(0, cy, 0), V(s * 0.956, -0.292, 0), V(0, 0, 1), 0.014, UK_TANK_TOP);
    if (q === 1) for (const f of [0.38, 0.55]) tube(t, V(0, cy - R * 0.97, zt(f)), V(0, cy - R * 1.13, zt(f)), 0.075, 0.07, 4, UK_TANK_LOW);
  }
  // MiG-21'in PTB-490'ı: kuyrukta X düzeninde dört kanatçık
  if (st.id === 'tank400') fins(t, R * 1.6, -L / 2 + L * 0.17, -L / 2 + L * 0.015, L * 0.07, 0.01, paint, q);
  // Jet tankı: kuyrukta dört küçük kanatçık
  if (st.id === 'tank450' && !slipper) fins(t, R * 1.35, -L / 2 + L * 0.2, -L / 2 + L * 0.01, L * 0.08, Math.max(0.006, R * 0.025), paint, q);
}

/**
 * Roketler: gerçek ölçü (RS-82: 82 mm, 0,6 m; RP-3: 76 mm motor, 60 lb harp başlığı 152 mm; HVAR: 127 mm, 1,73 m; S-5: 57 mm, 0,88 m; SNEB:
 * 68 mm, 0,91 m). fold: gondoldan çıkınca açılan geriye yatık kanatçıklar (sayısı, ucunun kuyruktan geri payı, eni).
 */
interface RocketDef { L: number; head: Prof; motor: Prof; headLook: Look; motorLook: Look; band?: [number, number, number]; fin: { r: number; c: number; sweep: number }; fold?: { n: number; back: number; w: number }; bodyR: number; topR: number }
const ROCKET_DEFS: Record<string, RocketDef> = {
  rs82: {
    L: 0.66, bodyR: 0.041, topR: 0.041,
    head: [[0, 0], [0, 0.007], [0.025, 0.011], [0.03, 0.02], [0.06, 0.031], [0.1, 0.038], [0.14, 0.041]],
    motor: [[0.14, 0.041], [0.6, 0.041], [0.635, 0.036], [0.635, 0.02], [0.66, 0.017], [0.66, 0]],
    headLook: { color: 0x707262, shine: 0.6 }, motorLook: { color: 0x4b5446, shine: 0.6 },
    fin: { r: 0.1, c: 0.13, sweep: 0.0 },
  },
  rp3: {
    L: 1.4, bodyR: 0.038, topR: 0.076,
    head: [[0, 0], [0, 0.02], [0.03, 0.046], [0.08, 0.068], [0.13, 0.076], [0.33, 0.076], [0.36, 0.07], [0.37, 0.04]],
    motor: [[0.37, 0.038], [1.37, 0.038], [1.39, 0.03], [1.39, 0.018], [1.4, 0.017], [1.4, 0]],
    headLook: { color: 0x3f4739, shine: 0.5 }, motorLook: { color: 0x7d7f77, shine: 0.7 },
    fin: { r: 0.13, c: 0.25, sweep: 0.0 },
  },
  hvar: {
    L: 1.73, bodyR: 0.0635, topR: 0.0635,
    head: [[0, 0], [0, 0.012], [0.04, 0.03], [0.1, 0.05], [0.16, 0.06], [0.22, 0.0635], [0.42, 0.0635]],
    motor: [[0.42, 0.0635], [1.67, 0.0635], [1.7, 0.055], [1.7, 0.03], [1.73, 0.028], [1.73, 0]],
    headLook: { color: 0x4d4f35, shine: 0.45 }, motorLook: { color: 0x8a8d91, shine: 0.8 }, band: [0.28, 0.31, YELLOW],
    fin: { r: 0.155, c: 0.27, sweep: 0.05 },
  },
  s5: {
    L: 0.88, bodyR: 0.0285, topR: 0.0285,
    head: [[0, 0], [0, 0.005], [0.018, 0.0105], [0.05, 0.0135], [0.053, 0.0175], [0.1, 0.0245], [0.15, 0.0285], [0.3, 0.0285]],
    motor: [[0.3, 0.0285], [0.8, 0.0285], [0.825, 0.024], [0.88, 0.024], [0.88, 0.017], [0.86, 0]],
    headLook: { color: 0x565c4c, shine: 0.55 }, motorLook: { color: 0x8b8f8a, shine: 0.9 }, band: [0.165, 0.18, 0xa8402f],
    fin: { r: 0.115, c: 0.07, sweep: 0 }, fold: { n: 8, back: 0.055, w: 0.02 },
  },
  sneb: {
    L: 0.91, bodyR: 0.034, topR: 0.034,
    head: [[0, 0], [0, 0.006], [0.022, 0.013], [0.055, 0.0165], [0.058, 0.021], [0.11, 0.029], [0.16, 0.034], [0.34, 0.034]],
    motor: [[0.34, 0.034], [0.82, 0.034], [0.85, 0.028], [0.91, 0.028], [0.91, 0.02], [0.89, 0]],
    headLook: { color: 0x474c3a, shine: 0.5 }, motorLook: { color: 0xa9aca6, shine: 0.8 }, band: [0.18, 0.2, YELLOW],
    fin: { r: 0.12, c: 0.075, sweep: 0 }, fold: { n: 8, back: 0.045, w: 0.024 },
  },
};
const rocketDef = (id: string) => ROCKET_DEFS[id] ?? ROCKET_DEFS.hvar;

function rocket(t: Tris, st: { id: string }, q: number): void {
  const d = rocketDef(st.id);
  const z = (s: number) => d.L / 2 - s;
  const seg = q === 1 ? 12 : q === 0 ? 6 : 5;
  const toZ = (p: Prof): Prof => p.map(([s, r]) => [z(s), r]);
  let head = toZ(d.head);
  let motor = toZ(d.motor);
  if (q === 2) {
    head = [head[0], head[head.length - 1]];
    motor = [motor[0], motor[motor.length - 2], motor[motor.length - 1]];
  }
  const band = d.band;
  if (band && q === 1) head = cut(head, [z(band[0]), z(band[1])]);
  revolve(t, head, { seg, sharp: [1], look: (zz) => (band && q === 1 && zz <= z(band[0]) && zz >= z(band[1]) ? { color: band[2], shine: 0.45 } : { ...d.headLook, k: 1 }) });
  revolve(t, motor, { seg, sharp: [motor.length - 4, motor.length - 3, motor.length - 2], look: (zz) => (zz < z(d.L - 0.03) ? NOZZLE : { ...d.motorLook, k: 1 }) });
  if (!d.fold || q === 2) {
    fins(t, d.fin.r, z(d.L - d.fin.c - 0.03), z(d.L - 0.03), d.fin.sweep, 0.004, d.motorLook, q, d.bodyR * 0.8);
    return;
  }
  // Açılmış kanatçıklar: kuyruğun çevresinde, uçları geride
  const zb = z(d.L - 0.012);
  for (let k = 0; k < d.fold.n; k++) {
    const a = ((k + 0.5) / d.fold.n) * Math.PI * 2;
    plate(t, [[d.bodyR * 0.75, zb], [d.fin.r, zb - d.fold.back], [d.fin.r, zb - d.fold.back + d.fold.w * 0.8], [d.bodyR * 0.75, zb + d.fold.w * 1.6]], V(0, 0, 0), V(Math.sin(a), Math.cos(a), 0), V(0, 0, 1), q === 1 ? 0.002 : 0, { color: 0x9da19e, shine: 1.1 });
  }
}

/**
 * Roket gondolları (2026-12-29): ORO-57K (ortada bir, çevresinde yedi boru), Matra 116M (1 + 6 + 12). Önü düz, boruların ağzı koyu; arkaya
 * doğru daralır, ucu açık. rings: [yarıçap, boru sayısı].
 */
interface RocketPodDef { L: number; R: number; tube: number; rings: [number, number][]; prof: Prof; look: Look; seams: number[]; text: string }
const ROCKET_PODS: Record<string, RocketPodDef> = {
  oro57k: {
    L: 1.22, R: 0.12, tube: 0.03, rings: [[0, 1], [0.079, 7]],
    prof: [[0, 0], [0, 0.11], [0.012, 0.12], [0.92, 0.12], [1.08, 0.104], [1.22, 0.078], [1.22, 0.062], [1.1, 0.055], [1.1, 0]],
    look: { color: 0x8d918d, shine: 0.85, k: 2 }, seams: [0.07, 0.5, 0.9], text: 'ОРО-57К',
  },
  matra116: {
    L: 1.5, R: 0.197, tube: 0.0355, rings: [[0, 1], [0.077, 6], [0.152, 12]],
    prof: [[0, 0], [0, 0.186], [0.014, 0.197], [1.12, 0.197], [1.32, 0.158], [1.5, 0.098], [1.5, 0.08], [1.36, 0.07], [1.36, 0]],
    look: { color: 0xb4b7b0, shine: 0.6, k: 2 }, seams: [0.09, 0.56, 1.06], text: 'MATRA 116M  19 × 68 MM',
  },
  // Matra 155: on sekiz boru (6 + 12), önü hafif konik (Hunter, Buccaneer)
  matra155: {
    L: 1.88, R: 0.19, tube: 0.0355, rings: [[0.073, 6], [0.147, 12]],
    prof: [[0, 0], [0, 0.178], [0.016, 0.19], [1.42, 0.19], [1.68, 0.15], [1.88, 0.1], [1.88, 0.082], [1.72, 0.07], [1.72, 0]],
    look: { color: 0xa9ada7, shine: 0.6, k: 2 }, seams: [0.1, 0.7, 1.36], text: 'MATRA 155  18 × 68 MM',
  },
  // J/LAU-3: on dokuz boru (1 + 6 + 12), önü ve arkası düz, beyaz (F-1)
  jlau3: {
    L: 1.52, R: 0.2, tube: 0.0365, rings: [[0, 1], [0.079, 6], [0.155, 12]],
    prof: [[0, 0], [0, 0.19], [0.012, 0.2], [1.4, 0.2], [1.47, 0.194], [1.52, 0.186], [1.52, 0.17], [1.42, 0.16], [1.42, 0]],
    look: { color: 0xc9ccc8, shine: 0.6, k: 2 }, seams: [0.1, 0.5, 1.02], text: 'J/LAU-3A  19 × 70 MM',
  },
  // 5 + 11 boru
  ub16: {
    L: 1.88, R: 0.16, tube: 0.0305, rings: [[0.056, 5], [0.117, 11]],
    prof: [[0, 0], [0, 0.148], [0.03, 0.16], [1.3, 0.16], [1.6, 0.128], [1.88, 0.085], [1.88, 0.07], [1.72, 0.06], [1.72, 0]],
    look: { color: 0x9a9e99, shine: 0.75, k: 2 }, seams: [0.1, 0.64, 1.27], text: 'УБ-16-57У',
  },
};
/** Gondolun boyu ve yarıçapı (yerleşim ve askı için). */
export const rocketPodSize = (id: string): [number, number] => [ROCKET_PODS[id].L, ROCKET_PODS[id].R];

function rocketPod(t: Tris, st: StoreDef, q: number): void {
  const d = ROCKET_PODS[st.id];
  const z = (s: number) => d.L / 2 - s;
  const seg = q === 1 ? 26 : q === 0 ? 9 : 6;
  let prof: Prof = d.prof.map(([s, r]) => [z(s), r]);
  t.seams = d.seams.map(z);
  if (q === 2) prof = [[z(0), 0], [z(0), d.R], [z(d.prof[3][0]), d.R], [z(d.L), d.prof[5][1]], [z(d.L), 0]];
  else if (q === 1) prof = cut(prof, t.seams.slice(1).map((v, i) => (v + t.seams[i]) / 2));
  const back = z(d.L) + 0.001;
  // Ön yüz ve arka ağzın içi koyu (is); gövde sac
  const face: Look = { color: darker(d.look.color, 0.42), shine: 0.4 };
  revolve(t, prof, { seg, sharp: q === 2 ? [1, 3] : [1, prof.length - 4, prof.length - 3], look: (zz, a) => (zz > z(0.006) ? face : zz < back + (q === 2 ? 0 : 0.12) && a < 0 ? NOZZLE : d.look) });
  if (q === 2) return;
  const hole: Look = { color: 0x0b0b0c, shine: 0.1 };
  for (const [r, n] of d.rings) for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const x = Math.sin(a) * r;
    const y = Math.cos(a) * r;
    if (q === 1) tube(t, V(x, y, z(0) - 0.004), V(x, y, z(0) + 0.007), d.tube, d.tube, 9, METAL);
    tube(t, V(x, y, z(0) - 0.002), V(x, y, z(0) + (q === 1 ? 0.0085 : 0.004)), d.tube * 0.86, d.tube * 0.86, q === 1 ? 9 : 5, hole);
  }
  // Arka ağız: gazın çıktığı koyu açıklık
  tube(t, V(0, 0, back + 0.02), V(0, 0, back - 0.003), d.prof[5][1] * 0.8, d.prof[5][1] * 0.8, q === 1 ? 14 : 6, hole);
  if (q !== 1) return;
  // İki çember (kuşak), tepede askı kulakları, altta boşaltma deliği
  for (const s of [0.18, 0.62]) {
    const zb = z(d.L * s);
    revolve(t, [[zb + 0.014, d.R * 0.998], [zb + 0.012, d.R + 0.004], [zb - 0.012, d.R + 0.004], [zb - 0.014, d.R * 0.998]], { seg, look: { color: darker(d.look.color, 0.86), shine: d.look.shine } });
  }
  lug(t, z(d.L * 0.3), d.R, q);
  lug(t, z(d.L * 0.52), d.R, q);
  const h = d.R * 0.24;
  for (const sg of [1, -1] as const) stencil(t, d.text, sg, z(d.L * 0.4), d.R * 0.1, h, 0x26282a, () => [d.R, d.R], 0, d.L * 0.4);
}

/** Top gondolları: kaporta, namlu, ağız freni ya da alev gizleyici, kovan atma oluğu. */
interface PodDef { L: number; prof: Prof; sx: number; barrel: { len: number; r: number }; muzzle: { len: number; r: number; brake: boolean } }
const POD_DEFS: Record<string, PodDef> = {
  // MG 151/20 kanat altı gondolu (Bf 109 G, Fw 190): kısa, oval kesitli kaporta
  pod151: { L: 1.35, sx: 0.88, prof: [[0, 0.03], [0.02, 0.07], [0.08, 0.105], [0.18, 0.13], [0.32, 0.14], [0.9, 0.14], [1.1, 0.12], [1.25, 0.08], [1.35, 0.03], [1.35, 0]], barrel: { len: 0.42, r: 0.02 }, muzzle: { len: 0.07, r: 0.027, brake: false } },
  // MK 101 (Hs 129 B-2/R2): gövde altında uzun gondol, uzun namlu ve ağız freni
  pod101: { L: 1.75, sx: 1.15, prof: [[0, 0.04], [0.03, 0.08], [0.1, 0.12], [0.22, 0.15], [0.4, 0.16], [1.2, 0.16], [1.45, 0.13], [1.65, 0.07], [1.75, 0.03], [1.75, 0]], barrel: { len: 0.95, r: 0.03 }, muzzle: { len: 0.16, r: 0.048, brake: true } },
  // Vickers S (Hurricane IID): uzun ince kaporta, küt burun, uzun namlu
  podvs: { L: 1.75, sx: 1, prof: [[0, 0.035], [0.015, 0.075], [0.05, 0.105], [0.12, 0.125], [0.22, 0.13], [1.35, 0.13], [1.55, 0.11], [1.7, 0.06], [1.75, 0.02], [1.75, 0]], barrel: { len: 0.7, r: 0.026 }, muzzle: { len: 0.11, r: 0.034, brake: false } },
};
const podDef = (id: string) => POD_DEFS[id] ?? POD_DEFS.pod151;

function gunpod(t: Tris, st: StoreDef, R: number, q: number, col: StoreColors): void {
  const d = podDef(st.id);
  const k = R / Math.max(...d.prof.map((p) => p[1]));
  const total = d.L + d.barrel.len + d.muzzle.len;
  const z0 = -total / 2 + d.L;
  const paint: Look = { color: col.under, shine: 0.6, k: 2 };
  const seg = q === 1 ? 24 : q === 0 ? 8 : 6;
  let prof: Prof = [[z0, 0], ...d.prof.map(([s, r]): [number, number] => [z0 - s, r * k])];
  t.seams = [0.07, 0.2, 0.42, 0.68, 0.9].map((f) => z0 - d.L * f);
  if (q === 2) prof = thinProf(prof);
  else if (q === 1) prof = cut(prof, t.seams.slice(1).map((z, i) => (z + t.seams[i]) / 2));
  // Namlunun çevresi barut isiyle koyu
  const soot: Look = { color: darker(col.under, 0.62), shine: 0.35, k: 2 };
  const near: Look = { color: darker(col.under, 0.84), shine: 0.5, k: 2 };
  revolve(t, prof, { seg, sx: d.sx, sharp: [1, prof.length - 2], look: (z) => (q !== 1 ? paint : z > z0 - d.L * 0.03 ? soot : z > z0 - d.L * 0.09 ? near : paint) });
  // Namlu ve ağzı
  const zm = z0 + d.barrel.len;
  if (q === 2) {
    box(t, 0, 0, z0 + (d.barrel.len + d.muzzle.len) / 2, d.barrel.r * 2, d.barrel.r * 2, d.barrel.len + d.muzzle.len, BARREL);
    return;
  }
  tube(t, V(0, 0, z0 - 0.02), V(0, 0, zm), d.barrel.r, d.barrel.r * 0.92, q === 1 ? 10 : 5, BARREL);
  if (d.muzzle.brake && q === 1) {
    // Ağız freni: iki halka arasında yarıklar
    tube(t, V(0, 0, zm), V(0, 0, zm + d.muzzle.len * 0.35), d.muzzle.r, d.muzzle.r, 12, BARREL);
    tube(t, V(0, 0, zm + d.muzzle.len * 0.35), V(0, 0, zm + d.muzzle.len * 0.6), d.muzzle.r * 0.62, d.muzzle.r * 0.62, 10, NOZZLE);
    tube(t, V(0, 0, zm + d.muzzle.len * 0.6), V(0, 0, zm + d.muzzle.len), d.muzzle.r, d.muzzle.r * 0.92, 12, BARREL);
  } else tube(t, V(0, 0, zm), V(0, 0, zm + d.muzzle.len), d.muzzle.r, d.muzzle.r * 0.9, q === 1 ? 10 : 5, BARREL);
  if (q === 1) {
    // Namlunun kaportaya girdiği bilezik, kovan atma oluğu (altta), erişim kapağı (yanda)
    tube(t, V(0, 0, z0 + 0.01), V(0, 0, z0 - 0.03), d.barrel.r * 1.7, d.barrel.r * 1.7, 12, METAL);
    const zs = z0 - d.L * 0.55;
    box(t, 0, -R * 0.97, zs, R * 0.32, R * 0.12, d.L * 0.14, NOZZLE);
    for (const sg of [-1, 1]) plate(t, [[-d.L * 0.12, -R * 0.2], [d.L * 0.12, -R * 0.2], [d.L * 0.12, R * 0.18], [-d.L * 0.12, R * 0.18]], V(sg * R * d.sx * 0.99, 0, z0 - d.L * 0.42), V(0, 0, 1), V(0, 1, 0), 0.005, { color: darker(col.under, 0.9), shine: 0.6, k: 2 });
    // Kapağın mandalları, namlu gazının çıktığı yarıklar, altta kaportayı tutan menteşe
    for (const sg of [-1, 1]) {
      for (const f of [0.32, 0.42, 0.52]) box(t, sg * R * d.sx * 1.0, -R * 0.23, z0 - d.L * f, 0.008, 0.014, 0.03, METAL);
      for (let i = 0; i < 4; i++) {
        const zv = z0 - d.L * (0.11 + i * 0.022);
        const rv = profR(prof, zv);
        plate(t, [[-0.007, -rv * 0.34], [0.007, -rv * 0.34], [0.007, rv * 0.34], [-0.007, rv * 0.34]], V(sg * rv * d.sx * 0.985, 0, zv), V(0, 0, 1), V(0, 1, 0), 0.004, NOZZLE);
      }
    }
    box(t, 0, -R * 1.0, z0 - d.L * 0.3, 0.014, 0.012, d.L * 0.16, METAL);
  }
}

/** Askının ölçüleri: yükün tepesi (askının alt ucu) ve uçağın yüzeyi (askının üst ucu, 5 cm içeride). */
export interface Mount {
  kind: HardpointKind;
  /** Gövdeye yaslı yassı tank (slipperTank): askı yok. */
  slipper?: boolean;
  /** Direk uçağın modelinde (G.91): yalnız kilit ve direğin altından inen yalpa destekleri çizilir. */
  own?: boolean;
  /** Yükle yüzey arası (models.ts hardpointSlots: gövde altı 0,12, kanat altı ve ray 0,1 m). */
  gap: number;
  /** Yerleşimdeki yarıçap (yükün zarfı). */
  R: number;
  L: number;
  /**
   * Askının üst ucu (yükün ekseninden): uçağın yüzeyi askının önünde, ortasında ve arkasında yoklanır, en yükseğinin 5 cm
   * içi (kanadın alt yüzü hücum kenarına doğru kalkar: sabit yükseklikte askının ön ucu havada kalıyordu). Yoksa R + gap + 0,05.
   */
  top?: number;
  /**
   * Askının kanattaki ucu [arka, ön] (yükün ortasına göre): alt ucu hücum kenarının önüne taşan askının ön kenarı kanattan başlayıp öne eğik
   * iner (F-104 ve MiG-19'un tankları). Yoksa iki uç aynı boyda.
   */
  root?: [number, number];
  /** Uçağın kendi eğik askısı (z'ler yükün ortasına göre). */
  swept?: SweptPylon;
  /** Eğik askının üstündeki kanadın alt yüzü: [z, y], yükün eksenine göre. */
  line?: [number, number][];
}

/**
 * Uçağın kendi kanat askısı (Scimitar, Buccaneer): yandan eğik yassı levha, alt ucu önde; üstünde kanada yaslı kök kaportası. z çiftleri [arka, ön],
 * yükün ya da füzenin ortasına göre; levhanın alt ucu askının boyuyla eğime göre öne kayar.
 */
export interface SweptPylon {
  /** Levhanın kanattaki ucu. */
  top: [number, number];
  /** Ön ve arka kenarın eğimi (bir metre aşağıda kaç metre öne). */
  lead: number;
  trail: number;
  /** Levhanın kalınlığı. */
  w: number;
  /** Kök kaportası: kanattaki ve alttaki boyu, kanattan sarkması, eni. */
  root: [number, number];
  rootBot: [number, number];
  depth: number;
  rootW: number;
  /** Kök kaportası aşağı doğru levhaya daralıyorsa alt ucunun eni (Buccaneer'in etek gibi açılan kökü). */
  rootWB?: number;
  /** Füze rayı ve yüksekliği. */
  rail: [number, number];
  railH: number;
}

/** Eğik askıyı kanattan (yTop; yüzey z'ye göre değişiyorsa surf) yBot'a çizer. */
function sweptPylon(t: Tris, s: SweptPylon, x: number, yTop: number, yBot: number, depth: number, paint: Look, q: number, surf?: (z: number) => number | null): void {
  const h = yTop - yBot;
  const ya = surf ? (z: number) => (surf(z) ?? yTop) + 0.03 : undefined;
  vane(t, V(x, yTop, 0), V(x, yBot, 0), s.top, [s.top[0] + h * s.trail, s.top[1] + h * s.lead], s.w, paint, q, ya);
  if (q === 2) return;
  // Levhaya daralan kök kaportası kanattan her yerde aynı kadar sarkar
  const yb = ya && s.rootWB !== undefined ? (z: number) => ya(z) - 0.03 - s.depth : undefined;
  vane(t, V(x, yTop, 0), V(x, yTop - depth, 0), s.root, s.rootBot, s.rootW, paint, q, ya, s.rootWB, yb);
}

/**
 * Alt ucu z0…z1 olan düz askının kanattaki ucu [arka, ön]: ön ucu hücum kenarının önünde (ya da kanadın ince burnunda) kalıyorsa kanadın içinde
 * başlar; kalan boy kısaysa arka ucu da geriye uzar. Askı baştan sona kanadın altındaysa undefined. y: askının üst ucunun yüksekliği.
 */
export function pylonRoot(z0: number, z1: number, y: number, under: (z: number) => number | null, over: (z: number) => number | null): [number, number] | undefined {
  const inside = (z: number) => {
    const u = under(z);
    return u !== null && u <= y && (over(z) ?? Infinity) >= y + 0.004;
  };
  let f = z1;
  while (f > z0 + 0.1 && !inside(f)) f -= 0.02;
  if (f === z1 || f <= z0 + 0.1) return undefined;
  f -= 0.02;
  let r = z0;
  while (f - r < (z1 - z0) * 0.62 && inside(r - 0.02)) r -= 0.02;
  return [Math.round(r * 100) / 100, Math.round(f * 100) / 100];
}

/** Askının boyu ve yükün ortasına göre yeri (z): yoklama da bunu kullanır. */
export function pylonSpan(st: StoreDef, m: Mount): { z0: number; z1: number } | null {
  if (m.kind === 'tip' || m.kind === 'bay') return null;
  if (m.swept) return { z0: m.swept.top[0], z1: m.swept.top[1] };
  if (st.kind === 'rocket' && !st.rounds) {
    const d = rocketDef(st.id);
    if (st.id === 'hvar') return { z0: d.L / 2 - 1.32 - 0.08, z1: d.L / 2 - 0.52 + 0.08 };
    const r0 = st.id === 'rs82' ? -0.12 : 0.1;
    const r1 = st.id === 'rs82' ? d.L + 0.1 : d.L + 0.15;
    const len = r1 - r0;
    return { z0: d.L / 2 - (r0 + len * 0.78) - 0.09, z1: d.L / 2 - (r0 + len * 0.18) + 0.09 };
  }
  if (st.kind === 'gunpod') {
    const d = podDef(st.id);
    const z0 = -(d.L + d.barrel.len + d.muzzle.len) / 2 + d.L;
    const c = d.L * 0.72;
    const zc = z0 - d.L * 0.48;
    return { z0: zc - c / 2, z1: zc + c / 2 };
  }
  const { c, zc } = pylonChord(st, m);
  return { z0: zc - c / 2, z1: zc + c / 2 };
}

function pylonChord(st: StoreDef, m: Mount): { c: number; zc: number } {
  const c = THREE.MathUtils.clamp(m.L * (st.kind === 'tank' ? 0.3 : 0.34), 0.34, m.kind === 'center' ? 1.3 : 1.1);
  return { c, zc: m.L * (st.kind === 'tank' ? 0.07 : 0.1) };
}

/** Askı (pilon), kilit ve yalpa destekleri; roketlerde ray ya da ayaklar; gondollarda geniş kaporta. */
function pylon(t: Tris, st: StoreDef, m: Mount, q: number, col: StoreColors): void {
  if (m.kind === 'tip' || m.kind === 'bay' || m.slipper) return;
  const yTop = m.top ?? m.R + m.gap + 0.05;
  const paint: Look = { color: darker(col.under, 0.94), shine: 0.55, k: 3 };
  if (st.kind === 'rocket' && !st.rounds) {
    const d = rocketDef(st.id);
    const z = (s: number) => d.L / 2 - s;
    if (st.id === 'hvar') {
      // Sıfır boylu rampa: önde ve arkada birer ayak, altında roketin kulağını tutan pabuç
      for (const s of [0.52, 1.32]) {
        // Ön ayak kanadın hücum kenarından taşıyorsa kanadın altına çekilir (F8F'in dış roketi; Mount.root ön ucu)
        const zc = Math.min(z(s), m.root ? m.root[1] - 0.08 : Infinity);
        if (q === 2) {
          box(t, 0, (d.topR + yTop) / 2, zc, 0.03, yTop - d.topR, 0.12, paint);
          continue;
        }
        prism(t, airfoil(0.16, 0.035, q, zc), d.topR + 0.025, yTop, paint);
        box(t, 0, d.topR + 0.014, zc, 0.034, 0.024, 0.07, METAL);
      }
      return;
    }
    // Ray (RS-82 ve RP-3): roketin üstünde boylu boyunca, iki ayakla kanada bağlı
    const yr = d.topR + 0.012;
    const r0 = st.id === 'rs82' ? -0.12 : 0.1;
    const r1 = st.id === 'rs82' ? d.L + 0.1 : d.L + 0.15;
    const zc = (z(r0) + z(r1)) / 2;
    const len = r1 - r0;
    box(t, 0, yr + 0.012, zc, 0.034, 0.024, len, paint);
    if (q === 1) {
      box(t, 0, yr - 0.002, zc, 0.05, 0.006, len * 0.98, METAL);
      // Roketi raya asan iki eyer (RP-3 motor borusu harp başlığından ince)
      for (const s of st.id === 'rp3' ? [0.62, 1.2] : [0.2, 0.5]) box(t, 0, (d.bodyR + yr) / 2, z(s), 0.028, yr - d.bodyR + 0.004, 0.05, METAL);
    }
    for (const s of [r0 + len * 0.18, r0 + len * 0.78]) {
      if (q === 2) box(t, 0, (yr + yTop) / 2, z(s), 0.03, yTop - yr, 0.12, paint);
      else prism(t, airfoil(0.18, 0.032, q, z(s)), yr + 0.02, yTop, paint);
    }
    return;
  }
  // Gondol: geniş, uzun kaporta (top kanadın altına neredeyse yapışık)
  if (st.kind === 'gunpod') {
    const d = podDef(st.id);
    const total = d.L + d.barrel.len + d.muzzle.len;
    const z0 = -total / 2 + d.L;
    const c = d.L * 0.72;
    const zc = z0 - d.L * 0.48;
    const y0 = m.R * 0.75;
    if (q === 2) box(t, 0, (y0 + yTop) / 2, zc, m.R * 0.9, yTop - y0, c, paint);
    else {
      t.seams = [zc + c * 0.24, zc - c * 0.22];
      prism(t, airfoil(c, m.R * 0.95, q, zc), y0, yTop, { color: col.under, shine: 0.6, k: 3 });
    }
    return;
  }
  // Bomba ve tank askısı: profilli gövde; altında kilit, önünde ve arkasında yalpa destekleri
  const { sy, sx } = st.kind === 'tank' ? tankShape(st.id) : { sy: 1, sx: 1 };
  const cy = st.kind === 'tank' ? (1 - sy) * m.R : 0;
  const topY = cy + m.R * sy;
  let { c, zc } = pylonChord(st, m);
  if (m.swept) {
    // Eğik askının alt ucu: kilit ve yalpa destekleri onun boyunca
    const h = yTop - topY;
    const [a, b] = [m.swept.top[0] + h * m.swept.trail, m.swept.top[1] + h * m.swept.lead];
    c = Math.min((b - a) * 0.8, m.L * 0.5);
    zc = (a + b) / 2;
  }
  if (m.own) {
    // Direğin alt kenarı ince (22 mm): kilit bloğu onu sarar
    const y1 = topY + m.gap + 0.03;
    box(t, 0, (topY - 0.012 + y1) / 2, zc, 0.052, y1 - topY + 0.012, c * 0.8, METAL);
    if (q !== 1) return;
    const an = (46 * Math.PI) / 180;
    for (const dz of [c * 0.3, -c * 0.3]) {
      for (const sg of [-1, 1]) {
        const b = V(sg * m.R * sx * Math.sin(an) * 1.02, cy + m.R * sy * Math.cos(an) * 1.02, zc + dz);
        tube(t, V(sg * 0.022, topY + m.gap + 0.014, zc + dz), b, 0.011, 0.011, 6, METAL);
        tube(t, b, b.clone().add(V(sg * Math.sin(an), Math.cos(an), 0).multiplyScalar(-0.012)), 0.022, 0.022, 8, METAL);
      }
    }
    return;
  }
  const th = THREE.MathUtils.clamp(c * 0.11, 0.045, 0.1);
  const yBot = topY - 0.012;
  if (m.swept) {
    const L = m.line ?? [];
    const surf = L.length > 1 ? (z: number) => {
      const i = Math.min(L.length - 2, Math.max(0, L.findIndex((p) => p[0] >= z) - 1));
      const [a, b] = [L[i], L[i + 1]];
      return a[1] + (b[1] - a[1]) * THREE.MathUtils.clamp((z - a[0]) / (b[0] - a[0]), 0, 1);
    } : undefined;
    sweptPylon(t, m.swept, 0, yTop, yBot, m.swept.depth + 0.05, paint, q, surf);
  } else if (q === 2) {
    const [a, b] = m.root ?? [zc - c / 2, zc + c / 2];
    box(t, 0, (yBot + yTop) / 2, (zc + (a + b) / 2) / 2, th, yTop - yBot, (c + b - a) / 2, paint);
  }
  if (q === 2) return;
  if (!m.swept) {
    t.seams = [zc + c * 0.24, zc - c * 0.22];
    prism(t, airfoil(c, th, q, zc), yBot, yTop, paint, true, m.root && airfoil(m.root[1] - m.root[0], th, q, (m.root[0] + m.root[1]) / 2));
  }
  if (q !== 1) return;
  // Kilit (bomba rafı): askının altında koyu blok
  if (st.kind === 'bomb') box(t, 0, yBot + 0.012, zc, th * 0.8, 0.035, c * 0.5, METAL);
  // Yalpa destekleri: askının iki yanından yükün omzuna (50°) inen çubuklar, uçta tampon
  const ang = (50 * Math.PI) / 180;
  for (const dz of [c * 0.36, -c * 0.36]) {
    for (const sg of [-1, 1]) {
      const zz = zc + dz;
      // Üst ucu askının yan yüzünde
      const a = V(sg * ((m.swept ? m.swept.w / 2 : foilHalf(0.5 - dz / c) * th) - 0.004), yBot + 0.035, zz);
      const b = V(sg * m.R * sx * Math.sin(ang) * 1.02, cy + m.R * sy * Math.cos(ang) * 1.02, zz);
      tube(t, a, b, 0.011, 0.011, 6, METAL);
      tube(t, b, b.clone().add(V(sg * Math.sin(ang), Math.cos(ang), 0).multiplyScalar(-0.012)), 0.022, 0.022, 8, METAL);
    }
  }
}

/**
 * AIM-9B Sidewinder: 2,83 m, 127 mm. Önde cam başlık ve çıplak metal güdüm bölümü, X düzeninde delta kumanda kanatçıkları (38 cm);
 * sarı bantlı harp başlığı, camlı tapa halkası, kahverengi bantlı motor; arkada 56 cm açıklıklı kanatlar ve uçlarında dişli
 * çark biçimli rolleronlar (dönüşü söndüren küçük jiroskoplar). Eksen +z, askı kulakları +y'de.
 */
export const AIM9 = { L: 2.83, R: 0.0635 } as const;
const MISSILE = {
  body: { color: 0xdbdbd4, shine: 0.6 }, guide: { color: 0x8b8a82, shine: 1.3 }, glass: { color: 0x17201d, shine: 2.6 },
  canard: { color: 0x474845, shine: 0.7 }, wing: { color: 0xd2d2cb, shine: 0.6 }, seam: { color: 0x55554f, shine: 0.7 },
  brown: { color: 0x5a3b22, shine: 0.45 }, clear: { color: 0x9aa3a0, shine: 2.4 }, radome: { color: 0xe4e0d2, shine: 0.35 },
} as const;

/**
 * Türün kendine özgü burnu, kumanda kanatçığı ve kanat açıklığı (2026-12-26; designation-systems.net'in ölçülü çizimi ve China Lake
 * fotoğrafı: B, D ve C yan yana). s, AIM-9B'nin burnundan geriye metre; bütün türlerin kuyruğu s = 2,83'te, uzun burun eksi s'ye uzar:
 * ray, askı ve kulakların yeri değişmez. Kanatçık [eksenden uzaklık, s] köşelerinden, dışbükey parçalar hâlinde.
 */
interface MissileShape {
  /** Arayıcının camı ya da radom ve onu tutan halka. */
  dome: [number, number][];
  glass: Look;
  ring: [number, number][];
  /** Halkadan tam çapa genişleyen güdüm bölümü. */
  nose: [number, number][];
  guide: Look;
  canard: [number, number][][];
  canardLook: Look;
  /** Kanatçığın döndüğü mil. */
  shaft: number;
  /** Arka kanatların yarı açıklığı. */
  fin: number;
  /** Gövdesi Sidewinder'ın bölümlerinden ayrı olan tür (R-3S): bölümler, arka kanat [eksenden uzaklık, s], lülenin iç yarıçapı, kulaklar. */
  own?: { parts: [number, number, Look][]; joints: [number, number][]; wing: [number, number][]; bore: number; lugs: number[]; text: string };
}

const AR = AIM9.R;
/** R-3S'in boyası. */
const K13 = {
  body: { color: 0xdfded7, shine: 0.75 }, fin: { color: 0xd9d7cf, shine: 0.6 }, band: { color: 0x4b463f, shine: 0.6 }, tail: { color: 0xb9b7af, shine: 0.7 },
  joint: { color: 0xb5b3ab, shine: 0.6 }, bare: { color: 0x77704f, shine: 0.55 }, patch: { color: 0xf0efe9, shine: 0.6 }, lug: { color: 0x26272a, shine: 0.7 },
} as const;
const MISSILE_SHAPES: Record<string, MissileShape> = {
  // Küt burun: neredeyse tam çapta cam kubbe; ok biçimli küçük kanatçıklar
  aim9b: {
    dome: [[0, 0], [0.003, 0.018], [0.011, 0.034], [0.025, 0.0475], [0.043, 0.0555], [0.056, 0.058]], glass: MISSILE.glass,
    ring: [[0.054, 0.0605], [0.074, 0.0625]], nose: [[0.074, 0.0625], [0.12, AR]], guide: MISSILE.guide,
    canard: [[[0.066, 0.27], [0.188, 0.488], [0.188, 0.508], [0.066, 0.455]]], canardLook: MISSILE.canard, shaft: 0.385, fin: 0.28,
  },
  // Hava Kuvvetleri: uzun konik burunda küçük kubbe
  aim9e: {
    dome: [[-0.17, 0], [-0.168, 0.012], [-0.162, 0.021], [-0.15, 0.0285], [-0.135, 0.0325]], glass: MISSILE.glass,
    ring: [[-0.137, 0.0352], [-0.12, 0.0378]], nose: [[-0.12, 0.0378], [-0.04, 0.0485], [0.03, 0.0575], [0.08, 0.0622], [0.11, AR]], guide: MISSILE.guide,
    canard: [[[0.066, 0.262], [0.195, 0.548], [0.195, 0.571], [0.066, 0.555]]], canardLook: MISSILE.canard, shaft: 0.43, fin: 0.28,
  },
  // Kare uçlu çift delta kanatçıklar: türün imzası
  aim9j: {
    dome: [[-0.22, 0], [-0.218, 0.016], [-0.21, 0.031], [-0.196, 0.042], [-0.18, 0.0465]], glass: MISSILE.glass,
    ring: [[-0.182, 0.0488], [-0.166, 0.0505]], nose: [[-0.166, 0.0505], [-0.05, 0.0562], [0.06, 0.061], [0.16, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.315], [0.195, 0.622], [0.195, 0.73], [0.066, 0.7]], [[0.195, 0.622], [0.275, 0.654], [0.275, 0.749], [0.195, 0.73]]], canardLook: MISSILE.wing, shaft: 0.55, fin: 0.29,
  },
  // Donanma: sivrilen beyaz burun, saydam kubbe, uzun ok kanatçıklar, geniş kanatlar
  aim9d: {
    dome: [[-0.04, 0], [-0.038, 0.015], [-0.031, 0.027], [-0.019, 0.0355], [-0.005, 0.0395]], glass: MISSILE.clear,
    ring: [[-0.007, 0.0418], [0.01, 0.045]], nose: [[0.01, 0.045], [0.11, 0.0535], [0.21, 0.0602], [0.3, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.32], [0.19, 0.545], [0.19, 0.566], [0.066, 0.512]]], canardLook: MISSILE.wing, shaft: 0.435, fin: 0.315,
  },
  // R-3S (K-13): baştan sona beyaz gövde, küt burnun ortasında küçük koyu cam, arkaya yatık sivri kanatçıklar, köşesi kesik geniş kanatlar;
  // uçlarındaki dümencikler boyasız, haki (kullanıcının videosundan ölçüldü, 2026-12-31)
  r3s: {
    dome: [[-0.012, 0], [-0.0105, 0.018], [-0.006, 0.031], [0.001, 0.04], [0.007, 0.0435]], glass: MISSILE.glass,
    ring: [[0.004, 0.0475], [0.011, 0.0545]], nose: [[0.011, 0.0545], [0.022, 0.0595], [0.042, AR]], guide: K13.body,
    canard: [[[0.064, 0.3], [0.186, 0.566], [0.186, 0.598], [0.064, 0.53]]], canardLook: K13.fin, shaft: 0.455, fin: 0.265,
    own: {
      parts: [[0.62, 0.862, K13.body], [0.862, 0.9, K13.band], [0.9, 2.79, K13.body], [2.79, 2.83, K13.tail]], joints: [[0.288, 0.002], [0.618, 0.002], [1.695, 0.009], [2.236, 0.002]],
      wing: [[0.058, 2.812], [0.265, 2.812], [0.265, 2.42], [0.058, 2.222]], bore: 0.76, lugs: [0.965, 1.73, 2.34], text: 'Р-3С',
    },
  },
  // Radar güdümlü: tam çapta yarım küre radom, kanatçıklar daha geride
  aim9c: {
    dome: [[-0.04, 0], [-0.037, 0.019], [-0.027, 0.0375], [-0.01, 0.052], [0.012, 0.061], [0.03, AR]], glass: MISSILE.radome,
    ring: [[0.03, AR], [0.2, AR]], nose: [[0.2, AR], [0.21, AR]], guide: MISSILE.body,
    canard: [[[0.066, 0.42], [0.19, 0.64], [0.19, 0.662], [0.066, 0.612]]], canardLook: MISSILE.wing, shaft: 0.535, fin: 0.315,
  },
};

/**
 * İngiliz füzeleri (2027-01-01; kullanıcının görsellerinden ölçüldü): gövdesi Sidewinder'a benzemeyen türler. s, burundan geriye metre; ortası başlangıç
 * noktasında. Firestreak: sekiz yüzlü kalem uçlu cam burun, iki koyu cam bilezik, beyaz gövde. Red Top: yarım küre cam, geniş zeytin kanatlar.
 * SRAAM: kanatsız; atılana dek tüpünde durur (tüp askının parçası: tubeRack), kuyruktaki küçük yüzeyleri tüpten çıkınca açılır.
 */
interface UkMissile { L: number; R: number; shaft: number; fin: [number, number][]; finLook: Look }
const UKM = {
  white: { color: 0xe2e2dc, shine: 0.75 }, dark: { color: 0x232424, shine: 1.6 }, collar: { color: 0x30312f, shine: 0.7 }, pane: { color: 0xb4b9b3, shine: 2.6 }, rib: { color: 0xe9e8e0, shine: 0.6 },
  grey: { color: 0xc3c7c2, shine: 0.85 }, olive: { color: 0x74775f, shine: 0.45 }, sooty: { color: 0x565848, shine: 0.5 }, band: { color: 0x7d8068, shine: 0.5 }, strake: { color: 0xd3d3cb, shine: 1.1 },
  tube: { color: 0xa6a7a3, shine: 1.7, k: 2 }, seam: { color: 0x7f817c, shine: 0.6 },
} as const;
const UK_MISSILES: Record<string, UkMissile> = {
  firestreak: { L: 3.19, R: 0.1115, shaft: 2.82, fin: [[0.1, 2.77], [0.27, 2.755], [0.27, 2.88], [0.1, 2.86]], finLook: UKM.white },
  redtop: { L: 3.32, R: 0.115, shaft: 3.11, fin: [[0.105, 2.99], [0.305, 3.17], [0.305, 3.2], [0.105, 3.18]], finLook: UKM.olive },
  sraam: { L: 2.75, R: 0.082, shaft: 2.66, fin: [[0.078, 2.58], [0.16, 2.64], [0.16, 2.72], [0.078, 2.72]], finLook: UKM.grey },
};
/**
 * Yerden atılan füzeler (2027-01-02; kullanıcının görsellerinden ölçüldü): yalnız uçarken çizilir, araçtaki dördü kendi modelinin parçası. s, burundan
 * geriye metre. MIM-72C: koyu gri sivri burunda ok kanatçıklar, zeytin gövdede beyaz bantlar, geniş kanatlar. 9M37M: baştan sona açık gri, küçük
 * kanatçıklar, yanlarda ikişer koyu tapa camı, kuyrukta kanatlar ve dümencikler.
 */
interface SamMissile { L: number; R: number; shaft: number; canard: [number, number][]; canardLook: Look; bars?: Look; fin: [number, number][]; finLook: Look; nose: [number, number][]; parts: [number, number, Look][]; rings: number[]; bore: number }
const SAM = {
  grey: { color: 0x4f5157, shine: 1.1 }, olive: { color: 0x615839, shine: 0.55 }, white: { color: 0xcfcbbd, shine: 0.55 }, pale: { color: 0x959080, shine: 0.6 }, red: { color: 0x70463c, shine: 0.5 },
  eye: { color: 0x2c3640, shine: 1.8 },
} as const;
const SAM_MISSILES: Record<string, SamMissile> = {
  mim72c: {
    L: 2.9, R: 0.0635, shaft: 0.45, canard: [[0.06, 0.27], [0.215, 0.53], [0.215, 0.555], [0.06, 0.55]], canardLook: SAM.grey, fin: [[0.058, 2.3], [0.315, 2.47], [0.315, 2.85], [0.058, 2.85]], finLook: SAM.olive,
    nose: [[0, 0], [0.004, 0.018], [0.014, 0.032], [0.03, 0.039], [0.17, 0.052], [0.33, 0.061], [0.46, 0.0635]],
    parts: [[0.46, 0.64, SAM.grey], [0.64, 0.79, SAM.white], [0.79, 0.84, SAM.olive], [0.84, 0.93, SAM.white], [0.93, 1.44, SAM.olive], [1.44, 1.5, SAM.white], [1.5, 2.84, SAM.olive]], rings: [0.815, 1.135, 2.17, 2.215, 2.26], bore: 0.05,
  },
  '9m37m': {
    L: 2.19, R: 0.06, shaft: 0.28, canard: [[0.056, 0.2], [0.1, 0.325], [0.1, 0.345], [0.056, 0.345]], canardLook: SAM.pale, bars: SAM.red, fin: [[0.056, 1.71], [0.18, 1.83], [0.18, 1.965], [0.056, 1.945]], finLook: SAM.pale,
    nose: [[0, 0], [0.005, 0.027], [0.016, 0.043], [0.03, 0.049], [0.2, 0.0595], [0.22, 0.06]], parts: [[0.22, 2.1, SAM.pale]], rings: [0.19, 0.345, 0.5, 0.97], bore: 0.034,
  },
};

function samMissile(t: Tris, d: SamMissile, q: number, part: 'all' | 'body' | 'canard'): void {
  const { L, R } = d;
  const z = (s: number) => L / 2 - s;
  const W = V(0, 0, 1);
  const th = 0.008;
  // Kanatçık ve üstündeki üç şerit (uzakta şeritler yok)
  const canard = (U: THREE.Vector3, at: (s: number) => number): void => {
    plate(t, d.canard.map(([r, s]): [number, number] => [r, at(s)]), V(0, 0, 0), U, W, th, d.canardLook);
    if (!d.bars || q === 2) return;
    const [[r0, s0], [r1, s1]] = d.canard;
    const edge = (s: number) => Math.min(r1, r0 + ((s - s0) / (s1 - s0)) * (r1 - r0)) - 0.004;
    for (const a of [0.238, 0.274, 0.31]) plate(t, [[R + 0.001, at(a)], [edge(a), at(a)], [edge(a + 0.026), at(a + 0.026)], [R + 0.001, at(a + 0.026)]], V(0, 0, 0), U, W, th + 0.003, d.bars);
  };
  if (part === 'canard') return canard(V(0, 1, 0), (s) => d.shaft - s);
  const seg = q === 1 ? 20 : q === 0 ? 10 : 6;
  const last = d.parts[d.parts.length - 1];
  const pts = q === 2 ? [d.nose[0], d.nose[3], d.nose[d.nose.length - 1]] : d.nose;
  // Burnun ucu arayıcının camı
  revolve(t, pts.map(([s, r]): [number, number] => [z(s), r]), { seg, look: (zz) => (zz > z(d.nose[2][0]) ? SAM.eye : d.parts[0][2]) });
  for (const [a, b, l] of d.parts) revolve(t, [[z(a), R], [z(b), R]], { seg, look: l });
  // Kuyruk: lüleye doğru biraz daralır
  if (q === 2) revolve(t, [[z(last[1]), R], [z(L), d.bore], [z(L), 0]], { seg, sharp: [1], look: (zz) => (zz < z(L - 0.001) ? NOZZLE : last[2]) });
  else revolve(t, [[z(last[1]), R], [z(last[1] + (L - last[1]) * 0.5), R * 0.96], [z(L), d.bore], [z(L - 0.07), d.bore * 0.7], [z(L - 0.07), 0]], { seg, sharp: [2, 3], look: (zz) => (zz < z(L - 0.006) ? NOZZLE : last[2]) });
  if (q === 1) for (const s of d.rings) revolve(t, [[z(s - 0.008), R * 0.99], [z(s - 0.006), R + 0.0018], [z(s + 0.006), R + 0.0018], [z(s + 0.008), R * 0.99]], { seg, look: last[2] });
  for (let k = 0; k < (q === 2 ? 2 : 4); k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const U = V(Math.sin(a), Math.cos(a), 0);
    const blade = (p: [number, number][], l: Look) => {
      if (q === 2) plate(t, [...p.map(([r, s]): [number, number] => [r, z(s)]), ...p.slice().reverse().map(([r, s]): [number, number] => [-r, z(s)])], V(0, 0, 0), U, W, 0, l);
      else plate(t, p.map(([r, s]): [number, number] => [r, z(s)]), V(0, 0, 0), U, W, th, l);
    };
    blade(d.fin, d.finLook);
    if (part === 'all') {
      if (q === 2) blade(d.canard, d.canardLook);
      else canard(U, z);
    }
    if (q !== 1 || d.L > 2.5) continue;
    // 9M37M: tapanın camları (her yanda iki) ve kuyruktaki dümencik
    const Y = V(Math.sin(a + Math.PI / 4), Math.cos(a + Math.PI / 4), 0);
    for (const s of [0.805, 0.865]) tube(t, Y.clone().multiplyScalar(R - 0.004).add(V(0, 0, z(s))), Y.clone().multiplyScalar(R + 0.002).add(V(0, 0, z(s))), 0.014, 0.013, 10, SAM.eye);
    plate(t, [[0.05, z(2.085)], [0.105, z(2.085)], [0.105, z(2.055)], [0.05, z(2.05)]], V(0, 0, 0), U, W, 0.006, SAM.pale);
  }
}

/** Türün boyu ve yarıçapı (askının, alevin ve dumanın yeri). */
export const missileSize = (id: string): { L: number; R: number } => UK_MISSILES[id] ?? SAM_MISSILES[id] ?? AIM9;

function ukMissile(t: Tris, id: string, d: UkMissile, q: number, part: 'all' | 'body' | 'canard'): void {
  const { L, R } = d;
  const z = (s: number) => L / 2 - s;
  const W = V(0, 0, 1);
  if (part === 'canard') {
    plate(t, d.fin.map(([r, s]): [number, number] => [r, d.shaft - s]), V(0, 0, 0), V(0, 1, 0), W, id === 'sraam' ? 0.005 : 0.012, d.finLook);
    return;
  }
  const seg = q === 1 ? 24 : q === 0 ? 10 : 6;
  const cyl = (a: number, b: number, l: Look, r = R) => revolve(t, [[z(a), r], [z(b), r]], { seg, look: l });
  const tail = (pts: [number, number][], bore: number, l: Look) => {
    const e = pts[pts.length - 1];
    revolve(t, pts.map(([s, r]): [number, number] => [z(s), r]), { seg, look: l });
    if (q === 2) revolve(t, [[z(e[0]), e[1]], [z(e[0]), 0]], { seg, sharp: [0], look: NOZZLE });
    else revolve(t, [[z(e[0]), e[1]], [z(e[0]), bore], [z(e[0] - 0.12), bore * 0.72], [z(e[0] - 0.12), 0]], { seg, sharp: [0, 1, 2], look: NOZZLE });
  };
  const four = (f: (U: THREE.Vector3, n: THREE.Vector3) => void) => {
    for (let k = 0; k < (q === 2 ? 2 : 4); k++) {
      const a = Math.PI / 4 + (k * Math.PI) / 2;
      const U = V(Math.sin(a), Math.cos(a), 0);
      f(U, V(0, 0, 0).crossVectors(U, W).normalize());
    }
  };
  /** Uzakta karşılıklı iki kanat tek levha. */
  const blade = (U: THREE.Vector3, p: [number, number][], th: number, l: Look) => {
    if (q === 2) plate(t, [...p.map(([r, s]): [number, number] => [r, z(s)]), ...p.slice().reverse().map(([r, s]): [number, number] => [-r, z(s)])], V(0, 0, 0), U, W, 0, l);
    else plate(t, p.map(([r, s]): [number, number] => [r, z(s)]), V(0, 0, 0), U, W, th, l);
  };
  if (id === 'firestreak') {
    // Kalem uç: sekiz düz cam, aralarında beyaz kaburgalar; ucunda küçük sarı başlık
    const n = q === 2 ? 4 : 8;
    const at = (k: number, s: number, r: number) => V(Math.sin(((k + 0.5) / n) * 2 * Math.PI) * r, Math.cos(((k + 0.5) / n) * 2 * Math.PI) * r, z(s));
    for (let k = 0; k < n; k++) {
      const [a, b, c] = [at(k, 0.3, 0.104), at(k + 1, 0.3, 0.104), V(0, 0, z(0.006))];
      const nn = V(0, 0, 0).crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
      if (nn.dot(a) < 0) nn.negate();
      t.tri(a, b, c, nn, nn, nn, UKM.pane);
      if (q === 1) tube(t, at(k, 0.3, 0.1045), at(k, 0.02, 0.007), 0.0032, 0.0022, 4, UKM.rib);
    }
    if (q === 1) tube(t, V(0, 0, z(0.022)), V(0, 0, z(-0.004)), 0.008, 0.004, 8, { color: 0xc49a2e, shine: 0.7 });
    revolve(t, [[z(0.3), 0.104], [z(0.3), 0.1105], [z(0.33), R]], { seg, sharp: [0, 1], look: UKM.collar });
    const ends = [0.33, 0.455, 0.515, 0.915, 0.97, 2.9];
    for (let i = 0; i < 5; i++) cyl(ends[i], ends[i + 1], i % 2 ? UKM.dark : UKM.white);
    tail([[2.9, R], [3.04, R * 0.985], [3.13, R * 0.94], [3.19, R * 0.84]], 0.062, UKM.white);
    if (q === 1) for (const s of [1.22, 1.58, 2.34, 2.72]) cyl(s, s + 0.008, UKM.seam, R + 0.0006);
    four((U) => blade(U, [[0.1, 1.595], [0.375, 1.834], [0.375, 2.264], [0.1, 2.22]], 0.017, UKM.white));
    if (q !== 2) four((U, n2) => {
      if (part === 'all') blade(U, d.fin, 0.012, UKM.white);
      // Kanat kökünün iki yanında bağlantı köşebendi
      if (q === 1) for (const e of [-1, 1]) plate(t, [[-0.011, z(2.3)], [0.011, z(2.3)], [0.011, z(1.52)], [-0.011, z(1.52)]], U.clone().multiplyScalar(R + 0.001).addScaledVector(n2, e * 0.018), n2, W, 0.006, UKM.white);
    });
    // Yanlarda kablo oluğu
    if (q === 1) for (const e of [-1, 1]) box(t, e * (R + 0.002), 0, z(2.0), 0.014, 0.03, 1.5, UKM.white);
    return;
  }
  if (id === 'redtop') {
    revolve(t, ([[0, 0], [0.005, 0.03], [0.018, 0.058], [0.04, 0.082], [0.07, 0.1]] as [number, number][]).filter((_, i) => q === 1 || i % 2 === 0).map(([s, r]): [number, number] => [z(s), r]), { seg: q === 1 ? 20 : 8, look: MISSILE.clear });
    revolve(t, [[z(0.07), 0.1], [z(0.07), 0.108], [z(0.1), R]], { seg, sharp: [0, 1], look: STEEL });
    for (const [a, b, l] of [[0.1, 0.88, UKM.grey], [0.88, 0.94, UKM.band], [0.94, 2.95, UKM.grey], [2.95, 3.01, UKM.band], [3.01, 3.1, UKM.white]] as const) cyl(a, b, l);
    tail([[3.1, R], [3.2, R * 0.97], [3.32, R * 0.86]], 0.07, UKM.sooty);
    if (q === 1) for (const s of [0.215, 1.01, 1.41, 2.62]) cyl(s, s + 0.008, UKM.seam, R + 0.0006);
    four((U, n2) => {
      blade(U, [[0.1, 1.79], [0.455, 1.915], [0.455, 2.18], [0.235, 2.49], [0.1, 2.49]], 0.014, UKM.olive);
      if (q === 2) return;
      if (part === 'all') blade(U, d.fin, 0.01, UKM.olive);
      // Kanat kökünü saran, öne doğru incelen parlak kaporta
      for (const e of q === 1 ? [-1, 1] : []) plate(t, [[-0.012, z(2.5)], [0.012, z(2.5)], [0.012, z(1.72)], [0, z(1.46)], [-0.012, z(1.72)]], U.clone().multiplyScalar(R + 0.002).addScaledVector(n2, e * 0.014), n2, W, 0.01, UKM.strake);
    });
    if (q !== 1) return;
    // İki yanda boydan boya kablo oluğu, altında ve üstünde zeytin uyarı levhaları
    for (const e of [-1, 1]) {
      box(t, e * (R + 0.003), 0, z(1.7), 0.014, 0.028, 1.94, UKM.strake);
      for (const s of [0.52, 1.24, 2.74]) for (const a of [0.9, 2.24]) plate(t, [[-0.011, -0.1], [0.011, -0.1], [0.011, 0.1], [-0.011, 0.1]], V(e * Math.sin(a) * (R + 0.0005), Math.cos(a) * (R + 0.0005), z(s)), V(Math.cos(a), -e * Math.sin(a), 0), W, 0.001, UKM.band);
    }
    return;
  }
  // SRAAM: cam kubbe, düz silindir
  revolve(t, ([[0, 0], [0.006, 0.026], [0.02, 0.048], [0.042, 0.065], [0.075, 0.076]] as [number, number][]).filter((_, i) => q === 1 || i % 2 === 0).map(([s, r]): [number, number] => [z(s), r]), { seg: q === 1 ? 20 : 8, look: MISSILE.clear });
  revolve(t, [[z(0.075), 0.076], [z(0.1), R]], { seg, sharp: [0], look: STEEL });
  for (const [a, b, l] of [[0.1, 0.62, UKM.grey], [0.62, 0.66, UKM.band], [0.66, 2.62, UKM.white]] as const) cyl(a, b, l);
  tail([[2.62, R], [2.75, R * 0.9]], 0.055, STEEL);
}

/** part: 'body' kanatçıksız gövde; 'canard' tek kanatçık, mili başlangıç noktasında, açıklığı +y'de (uçuşta ayrı döner). */
function missile(t: Tris, id: string, q: number, part: 'all' | 'body' | 'canard' = 'all'): void {
  const uk = UK_MISSILES[id];
  if (uk) return ukMissile(t, id, uk, q, part);
  const sam = SAM_MISSILES[id];
  if (sam) return samMissile(t, sam, q, part);
  const { L, R } = AIM9;
  const f = MISSILE_SHAPES[id] ?? MISSILE_SHAPES.aim9b;
  const z = (s: number) => L / 2 - s;
  const zr = (p: [number, number][]) => p.map(([s, r]): [number, number] => [z(s), r]);
  const seg = q === 1 ? 20 : q === 0 ? 10 : 6;
  if (part === 'canard') {
    for (const c of f.canard) plate(t, c.map(([r, s]): [number, number] => [r, f.shaft - s]), V(0, 0, 0), V(0, 1, 0), V(0, 0, 1), 0.0065, f.canardLook);
    tube(t, V(0, R * 0.96, 0), V(0, R * 1.16, 0), 0.016, 0.013, 10, f.own ? K13.lug : STEEL);
    return;
  }
  const own = f.own;
  if (q === 2) {
    const full = f.nose[f.nose.length - 1][0];
    const d = f.dome[f.dome.length - 1];
    revolve(t, zr([f.dome[0], [d[0], d[1]], [full, R]]), { seg, look: (zz) => (zz > z(d[0]) ? f.glass : f.guide) });
    revolve(t, [[z(full), R], [z(0.62), R]], { seg, look: f.guide });
    revolve(t, [[z(0.62), R], [z(L), R], [z(L), 0]], { seg, sharp: [1], look: (zz) => (zz < z(L - 0.001) ? NOZZLE : MISSILE.body) });
  } else {
    // Cam kubbe (radar güdümlüde radom) ve onu tutan halka, sonra güdüm bölümü
    revolve(t, zr(f.dome), { seg: q === 1 ? 16 : 8, look: f.glass });
    revolve(t, zr(f.ring), { seg, sharp: [0], look: id === 'aim9c' ? f.glass : STEEL });
    revolve(t, zr([...f.nose, [0.62, R]]), { seg, look: f.guide });
    // Bölümler: birleşme çizgileri, sarı harp başlığı bandı, tapanın camları, kahverengi motor bandı, arka halka
    const at: [number, number, Look][] = [
      [0.62, 0.632, MISSILE.seam], [0.632, 0.7, MISSILE.body], [0.7, 0.735, { color: YELLOW, shine: 0.5 }], [0.735, 0.985, MISSILE.body],
      [0.985, 0.995, MISSILE.seam], [0.995, 1.09, MISSILE.guide], [1.09, 1.1, MISSILE.seam], [1.1, 1.3, MISSILE.body], [1.3, 1.335, MISSILE.brown],
      [1.335, 2.77, MISSILE.body], [2.77, 2.82, STEEL],
    ];
    for (const [a, b, l] of own?.parts ?? at) revolve(t, [[z(a), R], [z(b), R]], { seg, look: l });
    if (own) {
      // Geniş, koyu lüle ağzı; bölümlerin birleştiği ince bilezikler
      const dark = z(L - 0.12);
      revolve(t, [[z(L), R], [z(L), R * own.bore], [z(L - 0.01), R * own.bore * 0.96], [dark, R * own.bore * 0.7], [dark, 0]], { seg, sharp: [1, 3], look: (zz) => (zz < z(L - 0.006) ? K13.tail : NOZZLE) });
      if (q === 1) for (const [s, w] of own.joints) revolve(t, [[z(s - w - 0.0015), R * 0.995], [z(s - w), R + 0.0014], [z(s + w), R + 0.0014], [z(s + w + 0.0015), R * 0.995]], { seg, look: K13.joint });
    } else revolve(t, [[z(2.82), R], [z(L), R * 0.93], [z(L), R * 0.8], [z(L - 0.04), R * 0.62], [z(L - 0.07), 0]], { seg, sharp: [1, 2], look: (zz) => (zz > z(L - 0.004) ? NOZZLE : STEEL) });
    if (q === 1 && !own) {
      // Etki tapasının pencereleri: çepeçevre sekiz koyu cam
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2 + Math.PI / 8;
        const U = V(Math.cos(a), -Math.sin(a), 0);
        plate(t, [[-0.013, -0.024], [0.013, -0.024], [0.013, 0.024], [-0.013, 0.024]], V(Math.sin(a) * R * 0.998, Math.cos(a) * R * 0.998, z(1.042)), U, V(0, 0, 1), 0.004, MISSILE.glass);
      }
    }
  }
  const n = q === 2 ? 2 : 4;
  for (let k = 0; k < n; k++) {
    const a = Math.PI / 4 + (k * Math.PI) / 2;
    const U = V(Math.sin(a), Math.cos(a), 0);
    const W = V(0, 0, 1);
    const o = V(0, 0, 0);
    if (q === 2) {
      const w = f.fin - 0.01;
      const front = own ? 2.36 : 2.45;
      plate(t, [[-w, z(2.8)], [w, z(2.8)], [w, z(front)], [-w, z(front)]], o, U, W, 0, own ? K13.fin : MISSILE.wing);
      if (part === 'body') continue;
      const all = f.canard.flat();
      const tip = Math.max(...all.map((p) => p[0])) - 0.015;
      const back = Math.max(...all.map((p) => p[1])) - 0.02;
      plate(t, [[-tip, z(back)], [tip, z(back)], [0.05, z(all[0][1])], [-0.05, z(all[0][1])]], o, U, W, 0, f.canardLook);
      continue;
    }
    // Kumanda kanatçığı ve kökünde dönme mili
    if (part === 'all') for (const c of f.canard) plate(t, c.map(([r, s]): [number, number] => [r, z(s)]), o, U, W, 0.0065, f.canardLook);
    const hub = (c0: Look) => {
      if (part === 'all' && q === 1) tube(t, U.clone().multiplyScalar(R * 0.96).add(V(0, 0, z(f.shaft))), U.clone().multiplyScalar(R * 1.16).add(V(0, 0, z(f.shaft))), 0.016, 0.013, 10, c0);
    };
    if (own) {
      // Geniş kanat, köşede haki dümencik ve önünde beyaz levha; dibi boyunca bağlantı köşebendi
      plate(t, own.wing.map(([r, s]): [number, number] => [r, z(s)]), o, U, W, 0.008, K13.fin);
      const w = f.fin;
      plate(t, [[w - 0.062, z(2.836)], [w + 0.001, z(2.836)], [w + 0.001, z(2.742)], [w - 0.062, z(2.742)]], o, U, W, 0.0135, K13.bare);
      if (q !== 1) continue;
      plate(t, [[w - 0.062, z(2.741)], [w - 0.001, z(2.741)], [w - 0.001, z(2.696)], [w - 0.062, z(2.696)]], o, U, W, 0.0092, K13.patch);
      const nn = V(0, 0, 0).crossVectors(U, W).normalize();
      const c = U.clone().multiplyScalar(w - 0.03).add(V(0, 0, z(2.772)));
      tube(t, c.clone().addScaledVector(nn, -0.0085), c.clone().addScaledVector(nn, 0.0085), 0.019, 0.019, 14, K13.lug);
      tube(t, c.clone().addScaledVector(nn, -0.0105), c.clone().addScaledVector(nn, 0.0105), 0.006, 0.006, 8, STEEL);
      // Dümenciğin arkaya taşan pimi
      tube(t, U.clone().multiplyScalar(w - 0.012).add(V(0, 0, z(2.83))), U.clone().multiplyScalar(w - 0.012).add(V(0, 0, z(2.848))), 0.006, 0.005, 6, METAL);
      for (const sg of [-1, 1]) {
        const at = U.clone().multiplyScalar(R + 0.004).addScaledVector(nn, sg * 0.0075);
        plate(t, [[-0.0075, z(2.79)], [0.0075, z(2.79)], [0.0075, z(2.25)], [-0.0075, z(2.25)]], at, U, W, 0.005, K13.fin);
        for (const s of [2.3, 2.4, 2.5, 2.6, 2.7]) tube(t, at.clone().add(V(0, 0, z(s))), at.clone().add(V(0, 0, z(s))).addScaledVector(nn, sg * 0.0042), 0.0032, 0.0028, 6, K13.joint);
      }
      hub(K13.lug);
      continue;
    }
    // Arka kanat: ince sac, hücum kenarı geriye yatık; arka uçta rolleron kapağı ve dışa taşan tırtıklı çark
    const e = f.fin - 0.28;
    plate(t, [[0.058, z(2.8)], [0.232 + e, z(2.8)], [0.232 + e, z(2.47 + e)], [0.058, z(2.27)]], o, U, W, 0.007, MISSILE.wing);
    plate(t, [[0.232 + e, z(2.7)], [0.28 + e, z(2.7)], [0.28 + e, z(2.53 + e)], [0.232 + e, z(2.47 + e)]], o, U, W, 0.007, MISSILE.wing);
    plate(t, [[0.236 + e, z(2.805)], [0.281 + e, z(2.805)], [0.281 + e, z(2.712)], [0.236 + e, z(2.712)]], o, U, W, 0.0125, STEEL);
    if (q === 1) {
      const nn = V(0, 0, 0).crossVectors(U, W).normalize();
      const c = U.clone().multiplyScalar(0.259 + e).add(V(0, 0, z(2.716)));
      tube(t, c.clone().addScaledVector(nn, -0.007), c.clone().addScaledVector(nn, 0.007), 0.025, 0.025, 14, METAL);
      tube(t, c.clone().addScaledVector(nn, -0.0105), c.clone().addScaledVector(nn, 0.0105), 0.007, 0.007, 8, STEEL);
      hub(STEEL);
    }
  }
  if (own && q === 1) {
    // İkişer koyu askı kulağı; türün adı ve ince uyarı satırları
    for (const s of own.lugs) for (const d of [-0.017, 0.017]) box(t, 0, R + 0.006, z(s + d), 0.036, 0.018, 0.021, K13.lug);
    for (const sg of [1, -1] as const) {
      stencil(t, own.text, sg, z(1.28), 0.012, 0.028, 0x3a3835, () => [R, R]);
      stencil(t, 'НЕ БРАТЬСЯ', sg, z(1.28), -0.012, 0.014, 0x8e2c25, () => [R, R]);
      stencil(t, 'ОПАСНО', sg, z(2.02), 0.0, 0.016, 0x8e2c25, () => [R, R]);
    }
  } else if (q === 1) {
    // Raya oturan üç kulak
    for (const s of [0.93, 1.52, 2.4]) box(t, 0, R + 0.006, z(s), 0.034, 0.018, 0.07, STEEL);
  }
  if (q === 1 && part === 'all') {
    // Başlığı uçağa bağlayan göbek kablosu (atılınca rayda kalır)
    tube(t, V(0, R * 0.9, z(0.5)), V(0, R + 0.03, z(0.545)), 0.009, 0.009, 6, METAL);
    tube(t, V(0, R + 0.03, z(0.545)), V(0, R + 0.03, z(0.62)), 0.009, 0.009, 6, METAL);
  }
}

/** Eksene (z) paralel çokgen kesitli kiriş; uçları daralır (nose, tail: uçtaki kesitin oranı, daralma boyu). */
function beam(t: Tris, sec: [number, number][], z0: number, z1: number, look: Look, nose: [number, number], tail: [number, number]): void {
  let cx = 0;
  let cy = 0;
  for (const [x, y] of sec) {
    cx += x / sec.length;
    cy += y / sec.length;
  }
  const rings: [number, number][] = [[z1, nose[0]], [z1 - nose[1], 1], [z0 + tail[1], 1], [z0, tail[0]]];
  const at = (i: number, k: number) => {
    const [z, s] = rings[i];
    const [x, y] = sec[(k + sec.length) % sec.length];
    return V(cx + (x - cx) * s, cy + (y - cy) * s, z);
  };
  const quad = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, out: THREE.Vector3) => {
    const n = V(0, 0, 0).crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
    if (n.dot(out) < 0) n.negate();
    t.tri(a, b, c, n, n, n, look);
    t.tri(a, c, d, n, n, n, look);
  };
  for (let i = 0; i < 3; i++) for (let k = 0; k < sec.length; k++) {
    const a = at(i, k);
    const b = at(i, k + 1);
    const m = a.clone().add(b).multiplyScalar(0.5).sub(V(cx, cy, a.z));
    quad(a, b, at(i + 1, k + 1), at(i + 1, k), m);
  }
  for (const [i, s] of [[0, 1], [3, -1]] as const) {
    const n = V(0, 0, s);
    for (let k = 1; k < sec.length - 1; k++) t.tri(at(i, 0), at(i, k), at(i, k + 1), n, n, n, look);
  }
}

/** Füzelerin askısı: raylar, çift raylı ara kiriş ve kanat askısı ya da F-8'in gövde yanındaki Y askısı. Model ekseninde kurulur. */
export interface MissileMount {
  kind: 'wing' | 'cheek' | 'tip' | 'center';
  /** Füzelerin eksen konumları (model ekseni) ve askı yönü (füzeden raya, birim). */
  at: { p: THREE.Vector3; up: THREE.Vector3 }[];
  /** Kanadın alt yüzü (x, z) ya da gövdenin yan yüzü (y, z → |x|). */
  surface: (a: number, z: number) => number | null;
  /** Kanadın üst yüzü (x, z): askı ince yerde üstten çıkmasın. */
  over?: (x: number, z: number) => number | null;
  /** Ters Y çift rayın kollara ayrıldığı yer (|x|, y). */
  fork?: readonly [number, number];
  /** Füzenin türü (MissileDef.id): İngiliz füzelerinin kendi askıları var. */
  id?: string;
  /** Uçağın kendi eğik kanat askısı (z'ler füzenin ortasına göre). */
  swept?: SweptPylon;
}

/**
 * Yassı askı gövdesi: a'dan b'ye (xy düzleminde; z'leri sıfır) uzanan, boyuna (z) levha. Ön kenarı yuvarlak, yanları düz, arkası incelir.
 * za, zb: iki uçtaki [arka, ön] z; ya, yb: a ya da b ucunun yüksekliği z'ye göre değişiyorsa (kanadın alt yüzünü izler); wb: b ucunun eni.
 */
function vane(t: Tris, a: THREE.Vector3, b: THREE.Vector3, za: [number, number], zb: [number, number], w: number, look: Look, q: number, ya?: (z: number) => number, wb = w, yb?: (z: number) => number): void {
  const side = V(0, 0, 0).crossVectors(b.clone().sub(a), V(0, 0, 1)).normalize();
  // Kesit: önden arkaya oran ve yarı kalınlık oranı
  const half: [number, number][] = q === 1 ? [[0, 0], [0.006, 0.5], [0.02, 0.82], [0.045, 1], [0.78, 1], [1, 0.16]] : [[0, 0.4], [0.035, 1], [0.8, 1], [1, 0.16]];
  const ring = [...half.map(([u, s]) => [u, s] as const), ...half.slice().reverse().filter(([, s]) => s > 0).map(([u, s]) => [u, -s] as const)];
  const n = ring.length;
  const at = (i: number, end: 0 | 1) => {
    const [u, s] = ring[i % n];
    const [z0, z1] = end ? zb : za;
    const z = z1 + (z0 - z1) * u;
    const p = (end ? b : a).clone().addScaledVector(side, (s * (end ? wb : w)) / 2).setZ(z);
    const yz = end ? yb : ya;
    if (yz) p.y = yz(z);
    return p;
  };
  const len = (za[1] - za[0] + zb[1] - zb[0]) / 2;
  const en = ring.map(([u, s], i) => {
    const [v, r] = ring[(i + 1) % n];
    // Kenarın dış normali (yan, z): halka önden +yana, arkadan −yana döner
    const ds = ((r - s) * w) / 2;
    const dz = -(v - u) * len;
    const nn = side.clone().multiplyScalar(-dz).add(V(0, 0, ds)).normalize();
    if (wb === w) return nn;
    // Daralan levha: normal, üstten alta giden kenara dik
    const T = b.clone().sub(a).setZ(0).addScaledVector(side, ((s + r) / 4) * (wb - w));
    return nn.addScaledVector(T, -nn.dot(T) / T.lengthSq()).normalize();
  });
  const mid = half.length;
  // Arka kenar keskin, gerisi yumuşak
  const vn = (i: number, e: number) => (i % n === mid - 1 || i % n === mid ? en[e % n] : en[(i + n - 1) % n].clone().add(en[i % n]).normalize());
  for (let i = 0; i < n; i++) {
    const [a0, a1, b0, b1] = [at(i, 0), at(i + 1, 0), at(i, 1), at(i + 1, 1)];
    const na = vn(i, i);
    const nb = vn(i + 1, i);
    t.tri(a0, a1, b1, na, nb, nb, look);
    t.tri(a0, b1, b0, na, nb, na, look);
  }
  // Alt uç kapağı (üst uç kanadın içinde)
  const out = b.clone().sub(a).normalize();
  for (let i = 1; i < n - 1; i++) t.tri(at(0, 1), at(i, 1), at(i + 1, 1), out, out, out, look);
}

/** F-100D'nin ters Y çift rayı (Type IX): kanat altından inen askı, iki kola ayrılıp füzelere uzanır; kolun dibinde perçinli flanş. */
function forkRack(t: Tris, m: MissileMount, fork: readonly [number, number], col: StoreColors, q: number): void {
  const { L, R } = AIM9;
  const metal: Look = { color: darker(col.under, 0.97), shine: col.metalTanks ? 1.1 : 0.6, k: 3 };
  const seam = { color: darker(col.under, 0.66), shine: 0.6 };
  t.seams = m.at.flatMap((s) => [s.p.z + L / 2 - 1.0, s.p.z + L / 2 - 1.62]);
  for (const sg of [-1, 1]) {
    const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
    if (!side.length) continue;
    const zc = side[0].p.z;
    const z = (s: number) => zc + L / 2 - s;
    const knee = V(sg * fork[0], fork[1], 0);
    // Dikey askı: ön kenarı kanadın hücum kenarında, arka kenarı aşağı doğru geriye uzar
    let front = z(0.7);
    while (front > z(1.6) && m.surface(fork[0], front) === null) front -= 0.02;
    // Hücum kenarında kanat ince: askı orada yüzeyin hemen içinde biter
    const under = (zz: number) => (m.surface(fork[0], Math.min(zz, front)) ?? fork[1] + 0.3) + Math.min(0.04, 0.008 + Math.max(0, front - zz) * 0.25);
    const top = V(knee.x, 0, 0);
    vane(t, top, V(knee.x, knee.y - 0.012, 0), [z(1.75), front], [z(2.06), z(0.63)], 0.075, metal, q, under);
    for (const s of side) {
      // Füzenin sırtındaki ray: kanatçıkların arasında, arka kanatların önünde biter
      const y = R + 0.006;
      const a = Math.atan2(s.up.x, s.up.y);
      const r0 = z(2.12) - zc;
      const r1 = z(0.6) - zc;
      t.place(new THREE.Matrix4().makeRotationZ(-a).setPosition(s.p));
      if (q === 2) box(t, 0, y + 0.02, (r0 + r1) / 2, 0.06, 0.045, r1 - r0, metal);
      else beam(t, [[-0.032, y], [0.032, y], [0.036, y + 0.02], [0.03, y + 0.046], [-0.03, y + 0.046], [-0.036, y + 0.02]], r0, r1, metal, [0.45, 0.1], [0.5, 0.12]);
      if (q === 1) {
        // Füzeyi tutan iki kulak ve rayın iki yanında perçin sırası
        for (const k of [0.95, 1.85]) box(t, 0, R + 0.004, z(k) - zc, 0.03, 0.016, 0.07, METAL);
        for (const e of [-1, 1]) for (let i = 0; i < 12; i++) plate(t, [[-0.005, -0.005], [0.005, -0.005], [0.005, 0.005], [-0.005, 0.005]], V(e * 0.0365, y + 0.021, r1 - 0.14 - i * ((r1 - r0 - 0.28) / 11)), V(0, 1, 0), V(0, 0, 1), 0, seam);
      }
      t.place(null);
      const end = s.p.clone().addScaledVector(s.up, y + 0.03).setZ(0);
      vane(t, knee, end, [z(2.04), z(0.64)], [z(2.1), z(0.62)], 0.07, metal, q);
    }
    // Askıdaki bağlantı kapağının derzleri
    if (q === 1) for (const e of [-1, 1]) for (const [y, a, b] of [[knee.y + 0.17, 1.0, 1.62], [knee.y + 0.05, 1.0, 1.62]]) box(t, knee.x + e * 0.0378, y, (z(a) + z(b)) / 2, 0.0015, 0.005, z(a) - z(b), seam);
  }
}

/**
 * SRAAM'in ikili fırlatıcısı (Hunter'ın iç askısı): iki parlak sac tüp yan yana, aralarında beyaz ara kiriş ve önü yuvarlak kaporta. Tüpler askıda kalır,
 * füze atılınca ağzı koyu boşluk görünür.
 */
function tubeRack(t: Tris, m: MissileMount, col: StoreColors, q: number): void {
  const { L } = UK_MISSILES.sraam;
  const Rt = 0.089;
  const white: Look = { color: 0xdfe0db, shine: 0.6 };
  const paint: Look = { color: darker(col.under, 0.97), shine: 0.6, k: 3 };
  const seg = q === 1 ? 24 : q === 0 ? 9 : 6;
  for (const s of m.at) {
    const z = (v: number) => s.p.z + L / 2 - v;
    t.place(new THREE.Matrix4().makeTranslation(s.p.x, s.p.y, 0));
    if (q === 2) revolve(t, [[z(0.09), 0], [z(0.09), Rt], [z(2.75), Rt], [z(2.75), 0]], { seg, sharp: [1, 2], look: UKM.tube });
    else {
      revolve(t, [[z(0.085), Rt], [z(0.2), Rt]], { seg, look: white });
      revolve(t, [[z(0.2), Rt], [z(1.5), Rt], [z(2.64), Rt], [z(2.75), Rt * 0.9]], { seg, look: UKM.tube });
      // Ön ve arka ağzın içi
      revolve(t, [[z(0.9), 0], [z(0.9), Rt * 0.94], [z(0.085), Rt * 0.94], [z(0.085), Rt]], { seg, sharp: [1, 2], look: (zz) => (zz > z(0.09) ? white : NOZZLE) });
      revolve(t, [[z(2.75), Rt * 0.9], [z(2.75), Rt * 0.82], [z(2.62), Rt * 0.78], [z(2.62), 0]], { seg, sharp: [0, 1, 2], look: NOZZLE });
    }
    if (q === 1) for (const [a, b] of [[0.565, 0.6], [1.83, 1.87]]) revolve(t, [[z(a), Rt], [z(a + 0.004), Rt + 0.007], [z(b - 0.004), Rt + 0.007], [z(b), Rt]], { seg, look: STEEL });
    t.place(null);
  }
  for (const sg of [-1, 1]) {
    const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
    if (!side.length) continue;
    // Tek tüp kaldıysa da kiriş askının ortasında
    const xm = side.length > 1 ? (side[0].p.x + side[1].p.x) / 2 : side[0].p.x;
    const { y, z: zc } = side[0].p;
    const z = (v: number) => zc + L / 2 - v;
    t.place(new THREE.Matrix4().makeTranslation(xm, y, 0));
    const lo: [number, number][] = [[-0.075, 0.0], [0.075, 0.0], [0.1, 0.1], [-0.1, 0.1]];
    const mid: [number, number][] = [[-0.085, 0.09], [0.085, 0.09], [0.075, 0.18], [0.055, 0.195], [-0.055, 0.195], [-0.075, 0.18]];
    const top: [number, number][] = [[-0.08, 0.09], [0.08, 0.09], [0.08, 0.2], [0.055, 0.25], [-0.055, 0.25], [-0.08, 0.2]];
    beam(t, lo, z(1.86), z(0.3), white, [0.3, 0.3], [0.8, 0.08]);
    if (q !== 2) beam(t, mid, z(1.84), z(0.9), white, [1, 0.02], [0.8, 0.05]);
    beam(t, top, z(1.06), z(0.54), white, [0.72, 0.07], [0.4, 0.16]);
    if (q === 1) {
      tube(t, V(0, 0.19, z(0.55)), V(0, 0.19, z(0.5)), 0.036, 0.036, 14, white);
      tube(t, V(0, 0.19, z(0.5)), V(0, 0.19, z(0.498)), 0.026, 0.026, 12, NOZZLE);
      for (const s of [1.12, 1.47]) box(t, 0, 0.15, z(s), 0.19, 0.055, 0.1, white);
    }
    t.place(null);
    const c = 0.95;
    const zp = z(1.32);
    let up = -Infinity;
    for (const dz of [c * 0.42, 0, -c * 0.42]) up = Math.max(up, m.surface(Math.abs(xm), zp + dz) ?? -Infinity);
    if (!Number.isFinite(up)) up = y + 0.5;
    t.place(new THREE.Matrix4().makeTranslation(xm, 0, 0));
    if (q === 2) box(t, 0, (y + 0.17 + up) / 2, zp, 0.08, up - y - 0.1, c, paint);
    else prism(t, airfoil(c, 0.085, q, zp), y + 0.17, up + 0.05, paint);
    t.place(null);
  }
}

/**
 * Firestreak ve Red Top'un askısı: füzenin sırtını tutan, iki ucu yuvarlak beyaz kızak ve ondan kanada (Javelin: aşağı ve öne uzanan geniş ok askı) ya da
 * gövdenin yanına (Lightning: yatay kol) giden yassı gövde.
 */
function shoeRack(t: Tris, m: MissileMount, col: StoreColors, q: number): void {
  const { L, R } = missileSize(m.id!);
  const paint: Look = { color: darker(col.under, 0.97), shine: col.metalTanks ? 1.1 : 0.6, k: 3 };
  const red = m.id === 'redtop';
  for (const s of m.at) {
    const z = (v: number) => s.p.z + L / 2 - v;
    const [a, b] = red ? [1.25, 2.45] : [0.97, 2.64];
    t.place(new THREE.Matrix4().makeRotationZ(-Math.atan2(s.up.x, s.up.y)).setPosition(s.p.x, s.p.y, 0));
    const sec: [number, number][] = [[-0.05, R - 0.02], [0.05, R - 0.02], [0.05, R + 0.03], [0.03, R + 0.06], [-0.03, R + 0.06], [-0.05, R + 0.03]];
    if (q === 2) box(t, 0, R + 0.02, z((a + b) / 2), 0.09, 0.08, b - a, paint);
    else beam(t, sec, z(b), z(a), paint, [0.4, 0.16], [0.5, 0.2]);
    t.place(null);
    const foot = s.p.clone().addScaledVector(s.up, R + 0.045).setZ(0);
    if (red || m.kind === 'cheek') {
      // Gövdeye uzanan kısa yatay kol (Lightning'de Firestreak'in de kolu bu)
      const xs = m.surface(s.p.y, s.p.z) ?? Math.abs(s.p.x) - 0.35;
      vane(t, V(Math.sign(s.p.x) * (xs - 0.05), s.p.y, 0), foot, [z(2.6), z(1.1)], [z(2.35), z(1.3)], 0.07, paint, q);
      continue;
    }
    // Kanadın altından öne ve aşağı inen ok biçimli askı; üstü kanadın alt yüzünü izler
    const under = (zz: number) => (m.surface(Math.abs(s.p.x), zz) ?? s.p.y + 0.75) + 0.04;
    vane(t, V(s.p.x, 0, 0), foot, [z(2.95), z(1.78)], [z(2.45), z(1.2)], 0.085, paint, q, under);
    // Askının kökünde, hücum kenarından öne taşan sivri kaporta
    let le = z(2.2);
    while (le < z(0.6) && m.surface(Math.abs(s.p.x), le + 0.02) !== null) le += 0.02;
    const yk = m.surface(Math.abs(s.p.x), le);
    if (yk === null || q === 2) continue;
    t.place(new THREE.Matrix4().makeTranslation(s.p.x, yk + 0.025, 0));
    revolve(t, [[le + 0.3, 0], [le + 0.27, 0.022], [le + 0.17, 0.06], [le + 0.03, 0.093], [le - 0.14, 0.108], [le - 0.4, 0.1], [le - 0.75, 0.06], [le - 1.0, 0.01]], { seg: q === 1 ? 20 : 8, look: paint });
    t.place(null);
  }
}

function missileRack(t: Tris, m: MissileMount, col: StoreColors, q: number): void {
  if (m.id === 'sraam') return tubeRack(t, m, col, q);
  if (m.id === 'firestreak' || m.id === 'redtop') return shoeRack(t, m, col, q);
  const paint: Look = { color: darker(col.under, 0.97), shine: 0.6, k: 3 };
  const { L, R } = AIM9;
  const z0 = L / 2 - 2.74;
  const z1 = L / 2 - 0.64;
  t.seams = m.at.flatMap((s) => [s.p.z + z0 + 0.34, s.p.z + z1 - 0.46]);
  // Ray: füzenin üstünde boylu boyunca; altında kulakların kaydığı koyu yarık
  const rail = (p: THREE.Vector3, up: THREE.Vector3) => {
    const a = Math.atan2(up.x, up.y);
    t.place(new THREE.Matrix4().makeRotationZ(-a).setPosition(p));
    const y = R + 0.012;
    const w = 0.037;
    if (q === 2) box(t, 0, y + 0.045, (z0 + z1) / 2, 0.075, 0.09, z1 - z0, paint);
    else {
      beam(t, [[-w, y], [w, y], [w, y + 0.062], [w * 0.55, y + 0.09], [-w * 0.55, y + 0.09], [-w, y + 0.062]], z0, z1, paint, [0.35, 0.16], [0.55, 0.1]);
      box(t, 0, y + 0.001, (z0 + z1) / 2, 0.026, 0.006, (z1 - z0) * 0.86, METAL);
      if (q === 1) for (const s of [0.3, -0.42]) box(t, 0, y + 0.045, s, 0.079, 0.02, 0.05, { color: darker(col.under, 0.7), shine: 0.5 });
    }
    t.place(null);
    return R + 0.012 + 0.08;
  };
  if (m.swept) {
    const s = m.swept;
    for (const { p } of m.at) {
      t.place(new THREE.Matrix4().makeTranslation(p.x, 0, p.z));
      const y = p.y + R + 0.008;
      const [w, h] = [0.05, s.railH];
      if (q === 2) box(t, 0, y + h / 2, (s.rail[0] + s.rail[1]) / 2, w * 2, h, s.rail[1] - s.rail[0], paint);
      else {
        beam(t, [[-w, y], [w, y], [w, y + h * 0.78], [w * 0.55, y + h], [-w * 0.55, y + h], [-w, y + h * 0.78]], s.rail[0], s.rail[1], paint, [0.4, 0.15], [0.5, 0.15]);
        box(t, 0, y + 0.001, (s.rail[0] + s.rail[1]) / 2, 0.03, 0.006, (s.rail[1] - s.rail[0]) * 0.86, METAL);
      }
      const surf = (z: number) => m.surface(Math.abs(p.x), p.z + z);
      sweptPylon(t, s, 0, surf((s.top[0] + s.top[1]) / 2) ?? y + h + 0.5, y + h - 0.01, s.depth, paint, q, surf);
      t.place(null);
    }
    return;
  }
  if (m.kind === 'tip') {
    // Kanat ucu (F-104): ray doğrudan uca takılı; kökü ucu boydan boya saran ince kaporta
    for (const s of m.at) {
      const y = rail(s.p, s.up);
      t.place(new THREE.Matrix4().makeRotationZ(-Math.atan2(s.up.x, s.up.y)).setPosition(s.p));
      const c: [number, number][] = [[-0.036, y - 0.012], [0.036, y - 0.012], [0.03, y + 0.075], [-0.03, y + 0.075]];
      if (q === 2) box(t, 0, y + 0.03, -0.32, 0.06, 0.09, 1.5, paint);
      else beam(t, c, -1.06, 0.5, paint, [0.45, 0.2], [0.5, 0.14]);
      t.place(null);
    }
    return;
  }
  if (m.kind === 'cheek') {
    for (const sg of [-1, 1]) {
      const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
      if (!side.length) continue;
      for (const s of side) rail(s.p, s.up);
      // Gövdeye oturan kısa kök, ondan yukarı ve aşağı açılan iki kol (tek füzede de ikisi takılı)
      const y0 = (Math.max(...side.map((s) => s.p.y)) + Math.min(...side.map((s) => s.p.y))) / 2;
      const zc = side[0].p.z - 0.15;
      const xs = m.surface(y0, zc) ?? 0.7;
      const knee = V(sg * (xs + 0.1), y0, 0);
      plate(t, [[-0.62, -0.03], [0.5, -0.03], [0.36, 0.17], [-0.5, 0.17]], V(sg * (xs - 0.04), y0, zc), V(0, 0, 1), V(sg, 0, 0), 0.085, paint);
      for (const s of side) {
        const end = s.p.clone().addScaledVector(s.up, R + 0.05).setZ(0);
        const d = end.clone().sub(knee);
        const len = d.length();
        d.normalize();
        plate(t, [[0, -0.48], [len, -0.42], [len, 0.24], [0, 0.34]], V(knee.x, knee.y, zc), d, V(0, 0, 1), 0.06, paint);
      }
    }
    return;
  }
  if (m.fork) {
    forkRack(t, m, m.fork, col, q);
    return;
  }
  if (m.kind === 'center') {
    // F-104'ün gövde altındaki "katamaran"ı: karından inen kısa ayak, iki yana uzanan yassı kol, kolun uçlarında raylar
    let y = -Infinity;
    for (const s of m.at) y = Math.max(y, s.p.y + rail(s.p, s.up));
    y += 0.016;
    const z = m.at[0].p.z - 0.05;
    const h = Math.max(...m.at.map((s) => Math.abs(s.p.x))) + 0.055;
    if (q === 2) box(t, 0, y, z - 0.05, h * 2, 0.05, 1.1, paint);
    else plate(t, [[-h, -0.6], [-0.13, -0.84], [0.13, -0.84], [h, -0.6], [h, 0.34], [0.13, 0.74], [-0.13, 0.74], [-h, 0.34]], V(0, y, z), V(1, 0, 0), V(0, 0, 1), 0.05, paint);
    let up = -Infinity;
    for (const dz of [0.6, 0, -0.7]) up = Math.max(up, m.surface(0, z + dz) ?? -Infinity);
    if (!Number.isFinite(up)) up = y + 0.2;
    if (q === 2) box(t, 0, (y + up) / 2 + 0.02, z - 0.05, 0.15, up - y + 0.05, 1.5, paint);
    else prism(t, airfoil(1.62, 0.17, q, z - 0.05), y + 0.01, up + 0.05, paint);
    return;
  }
  // Kanat altı: aynı yandaki füzeler ortak askıda (ikiyse yatay ara kirişle)
  for (const sg of [-1, 1]) {
    const side = m.at.filter((s) => Math.sign(s.p.x) === sg);
    if (!side.length) continue;
    let top = 0;
    for (const s of side) top = s.p.y + rail(s.p, s.up);
    const xs = side.map((s) => s.p.x);
    const xm = (Math.min(...xs) + Math.max(...xs)) / 2;
    const z = side[0].p.z;
    const wide = Math.max(...xs) - Math.min(...xs);
    let foot = top - 0.02;
    if (wide > 0.1) {
      const h = wide / 2 + 0.05;
      const y = top + 0.012;
      if (q === 2) box(t, xm, y, z - 0.08, h * 2, 0.06, 0.8, paint);
      else plate(t, [[-h, -0.46], [h, -0.46], [h, 0.18], [0.1, 0.4], [-0.1, 0.4], [-h, 0.18]], V(xm, y, z - 0.08), V(1, 0, 0), V(0, 0, 1), 0.055, paint);
      foot = y + 0.02;
    }
    const c = 1.02;
    const zc = z - 0.1;
    let up = -Infinity;
    for (const dz of [c * 0.42, 0, -c * 0.42]) {
      const h = m.surface(Math.abs(xm), zc + dz);
      if (h !== null) up = Math.max(up, h);
    }
    if (!Number.isFinite(up)) up = foot + 0.3;
    const root = pylonRoot(zc - c / 2, zc + c / 2, up + 0.05, (z) => m.surface(Math.abs(xm), z), (z) => m.over?.(Math.abs(xm), z) ?? null);
    t.place(new THREE.Matrix4().makeTranslation(xm, 0, 0));
    if (q === 2) box(t, 0, (foot + up) / 2 + 0.02, zc, 0.08, up - foot + 0.05, c, paint);
    else prism(t, airfoil(c, 0.085, q, zc), foot, up + 0.05, paint, true, root && airfoil(root[1] - root[0], 0.085, q, (root[0] + root[1]) / 2));
    t.place(null);
  }
}

const rocketGeos = new Map<string, THREE.BufferGeometry>();
/** Havadaki roketin geometrisi (id: RocketDef.id; q: 1 yakın, 0 orta, 2 uzak): burun +z, ortası sıfırda. */
export function rocketGeometry(id: string, q: number): THREE.BufferGeometry {
  const key = `${id}|${q}`;
  let g = rocketGeos.get(key);
  if (!g) {
    const t = new Tris(q === 1);
    rocket(t, { id }, q);
    rocketGeos.set(key, (g = t.geo()));
  }
  return g;
}
/** Roketin boyu ve gövde yarıçapı (m). */
export const rocketSize = (id: string): [number, number] => [rocketDef(id).L, rocketDef(id).bodyR];

const missileGeos = new Map<string, THREE.BufferGeometry>();
/** Kumanda kanatçığının mili: eksende yeri (z). */
export const canardShaft = (id: string) => missileSize(id).L / 2 - (UK_MISSILES[id] ?? SAM_MISSILES[id] ?? MISSILE_SHAPES[id] ?? MISSILE_SHAPES.aim9b).shaft;
/** Türün ortak geometrisi (id: MissileDef.id; q: 1 yakın, 0 Düşük, 2 uzak): askıda ve uçuşta aynı model; uçuşta yakında kanatçıklar ayrı. */
export function missileGeometry(id: string, q: number, part: 'all' | 'body' | 'canard' = 'all'): THREE.BufferGeometry {
  const key = `${id}|${q}|${part}`;
  let g = missileGeos.get(key);
  if (!g) {
    const t = new Tris(q === 1);
    missile(t, id, q, part);
    missileGeos.set(key, (g = t.geo()));
  }
  return g;
}

/** Füze askısının geometrisi (model ekseninde, önbelleksiz: çağıran saklar). */
export function missileRackGeometry(m: MissileMount, col: StoreColors, q: number): THREE.BufferGeometry {
  const t = new Tris(q === 1);
  missileRack(t, m, col, q);
  return t.geo();
}

const geoCache = new Map<string, { store: THREE.BufferGeometry; pylon: THREE.BufferGeometry | null }>();

/** Bir yükün ve askısının geometrisi (q: 1 yakın, 0 Düşük, 2 uzak); nation: uçağın ülkesi (bomba boyası). */
export function storeGeometry(st: StoreDef, m: Mount, nation: string | null, col: StoreColors, q: number): { store: THREE.BufferGeometry; pylon: THREE.BufferGeometry | null } {
  const key = `${st.id}|${m.kind}|${m.slipper ? 'y' : m.own ? 'd' : m.swept ? `e${m.swept.top[1].toFixed(3)}:${m.line?.map((p) => p[1].toFixed(3)).join() ?? ''}` : m.root ? `k${m.root.join()}` : ''}${m.gap}|${m.R.toFixed(3)}|${m.L.toFixed(3)}|${(m.top ?? 0).toFixed(3)}|${nation}|${col.under}|${col.metalTanks}|${q}`;
  const hit = geoCache.get(key);
  if (hit) return hit;
  const t = new Tris(q === 1);
  if (st.kind === 'bomb') bomb(t, st.id, bombStyle(st.id, nation), m.L, m.R, q);
  else if (st.kind === 'tank') tank(t, st, m.L, m.R, q, col, nation, m.slipper);
  else if (st.rounds) rocketPod(t, st, q);
  else if (st.kind === 'rocket') rocket(t, st, q);
  else gunpod(t, st, m.R, q, col);
  const p = new Tris(q === 1);
  pylon(p, st, m, q, col);
  const pg = p.geo();
  const out = { store: t.geo(), pylon: pg.getAttribute('position').count ? pg : null };
  geoCache.set(key, out);
  return out;
}
