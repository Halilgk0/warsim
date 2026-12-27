// Işık huzmeleri (2026-12-27): güneş bulutların arasından inerken havadaki pusu aydınlatır, gölgede kalan hava karanlık kalır.
// Yalnız ışık ayarı "Tam" iken ve kalitede varsa (Yüksek, Ultra) çizilir; parlama ışığının (bloom.ts) yoluna eklenir.
//
//   1. RAYS: ekranın dörtte bir boyunda (en çok ~300 satır; ekran büyüse de yük aynı) her pikselden bakış ışını yürünür, zemindeki
//      bulut gölgesinin haritasından (clouds.ts cloudMap, aynı izdüşüm) o noktaya güneş gelip gelmediği okunur. Huzme yerdeki
//      aydınlık lekede biter. Açık gökte hiçbir şey eklenmez: ışık, yakınında bulut olan yerde (haritanın bulanık katı) görünür.
//   2. SOFTEN: adımların yeri piksel başına kaydırılır (basamak yerine ince kum), 4 × 4 piksellik ortalama kumu siler; derinliği
//      çok farklı piksel karışmaz.
//   3. Ekrana (bloom.ts birleştirme geçişi): dört komşudan derinliği tutanlar alınır, sahneye yumuşak doyumla eklenir.
//
// Kamera bulutların üstündeyse huzme bulutun önüne geçmez: ışının bulut katını kestiği yerdeki örtü kadar azalır.

import * as THREE from 'three';

/** Bulut tabanı (m): huzme bunun altındaki havada görünür (kümülüs tabanı 1,5–2,3 km). */
const TOP = 1950;
/** Bakış ışını katın içinde en çok bu kadar yürünür (m). */
const REACH = 24000;
/** İnce bulutun yarık karosu (m): yarıklar 0,5–2 km (içleri ikinci, dar örnekle bölünür). Yalnız dar olsalar uzağa bakan ışın onlarcasını
 *  keser, huzmeler birbirini siler. */
const GAP = 19000;
/** Yürüyüşün adım sayısı. */
const STEPS = 36;
/** Küçük hedefin en çok satırı (ekran yüksekliği bölünür). */
const ROWS = 300;

export const RAYS_FS = /* glsl */ `
  uniform sampler2D depthTex;
  uniform sampler2D cloudMap;
  uniform sampler2D gaps;
  uniform vec4 cloudShadow;
  uniform float cloudH;
  uniform vec3 camPos;
  uniform vec3 camX;
  uniform vec3 camY;
  uniform vec3 camZ;
  uniform vec3 sun;
  uniform vec2 nearFar;
  varying vec2 vUv;
  float viewZ( float d ) {
    #ifdef LOGZ
      return exp2( d * log2( nearFar.y + 1.0 ) ) - 1.0;
    #else
      return nearFar.x * nearFar.y / ( nearFar.y - d * ( nearFar.y - nearFar.x ) );
    #endif
  }
  /** Noktadan güneşe doğru bulut katına çıkılan yer (m, bulutlarla sürüklenen eksende). */
  vec2 skyAt( vec3 p ) {
    return p.xz + sun.xz * ( ( cloudH - p.y ) / max( sun.y, 0.05 ) ) - cloudShadow.xy;
  }
  /**
   * O noktaya inen ışığın çevresinden farkı: artı huzme, eksi gölge. Bulutların arasındaki açıklık tül gibi ince bulutla da
   * bölünür (gaps: 0,5–2 km'lik yarıklar): yalnız kümülüslerin gölgesiyle havada koyu sütunlar kalıyor, parlak huzme çıkmıyordu.
   * Ortalaması sıfıra yakın: açık gökte ve uzun yolda perde gibi pus eklenmez.
   */
  float beam( vec2 q ) {
    vec2 cp = q * cloudShadow.z + 0.5;
    float cover = textureLod( cloudMap, cp, 0.6 ).r;
    float around = textureLod( cloudMap, cp, 4.6 ).r;
    float gap = smoothstep( 0.5, 0.76, textureLod( gaps, q * ${(1 / GAP).toFixed(8)}, 0.0 ).r * 0.58 + textureLod( gaps, q.yx * ${(1 / 6400).toFixed(8)} + 0.3, 0.0 ).r * 0.42 );
    float lit = ( 1.0 - smoothstep( 0.05, 0.5, cover ) ) * ( 0.12 + 0.88 * gap );
    return ( lit - 0.27 * ( 1.0 - around ) ) * smoothstep( 0.03, 0.2, around );
  }
  void main() {
    vec2 ndc = vUv * 2.0 - 1.0;
    vec3 dir = camZ + camX * ndc.x + camY * ndc.y;
    float len = length( dir );
    vec3 rd = dir / len;
    float dist = viewZ( texture2D( depthTex, vUv ).r ) * len;
    float t0 = 0.0;
    float t1 = dist;
    float open = 1.0;
    if ( camPos.y > ${TOP.toFixed(1)} ) {
      // Yukarıdan: kata girilen yer; oradaki bulut huzmeyi örter
      t0 = rd.y < -0.01 ? ( camPos.y - ${TOP.toFixed(1)} ) / - rd.y : 1e9;
      vec3 e = camPos + rd * t0;
      open = 1.0 - textureLod( cloudMap, ( e.xz - cloudShadow.xy ) * cloudShadow.z + 0.5, 1.5 ).r;
    } else if ( rd.y > 1e-4 ) t1 = min( t1, ( ${TOP.toFixed(1)} - camPos.y ) / rd.y );
    t1 = min( t1, t0 + ${REACH.toFixed(1)} );
    float span = t1 - t0;
    float ray = 0.0;
    if ( span > 1.0 ) {
      float n = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
      for ( int i = 0; i < ${STEPS}; i++ ) {
        float s = ( float( i ) + n ) * ${(1 / STEPS).toFixed(6)};
        float t = t0 + span * s;
        vec3 p = camPos + rd * t;
        // Kameranın dibindeki huzme sayılmaz: bütün ekranı boz bir perde gibi kaplıyordu
        ray += beam( skyAt( p ) ) * smoothstep( 400.0, 4000.0, t ) * exp( - max( p.y, 0.0 ) * ${(1 / 2600).toFixed(8)} - ( t - t0 ) * ${(1 / 9000).toFixed(8)} );
      }
      ray *= ${(1 / STEPS).toFixed(6)} * ( 1.0 - exp( - span * ${(1 / 2600).toFixed(8)} ) ) * open;
      // Güneşe doğru bakınca pus çok daha parlak (ileri saçılma); yandan ve yukarıdan bakınca da görünür kalır. Güneş ufka
      // yakınken yukarıdan bakışta söner: neredeyse yatay huzme yerde uzun kahverengi bir şerit gibi duruyordu
      float c = max( dot( rd, sun ), 0.0 );
      float high = smoothstep( 0.2, 0.6, sun.y );
      ray *= mix( 0.5, 1.3, smoothstep( 0.12, 0.6, - rd.y ) ) * smoothstep( 0.1, 0.34, sun.y ) + mix( mix( 1.3, 3.2, high ), 7.0, smoothstep( -0.14, 0.04, rd.y ) ) * mix( c * c * c, c * c, high );
      ray /= 1.0 + 1.6 * abs( ray );
    }
    // Huzmenin yerdeki ucu: zemin orada biraz daha aydınlık, aralarda biraz koyu (gökte yok)
    float spot = dist < ${REACH.toFixed(1)} * 1.6 && camPos.y + rd.y * dist < ${TOP.toFixed(1)} ? beam( skyAt( camPos + rd * dist ) ) * open * smoothstep( 0.1, 0.34, sun.y ) : 0.0;
    gl_FragColor = vec4( ray, min( dist, ${REACH.toFixed(1)} * 2.0 ) * 0.001, spot, 1.0 );
  }
`;

export const SOFTEN_FS = /* glsl */ `
  uniform sampler2D src;
  void main() {
    ivec2 lim = textureSize( src, 0 ) - 1;
    ivec2 p = ivec2( gl_FragCoord.xy );
    vec2 c = texelFetch( src, p, 0 ).rg;
    vec2 sum = vec2( 0.0 );
    float wsum = 0.0;
    for ( int j = -2; j < 2; j++ ) for ( int i = -2; i < 2; i++ ) {
      vec3 s = texelFetch( src, clamp( p + ivec2( i, j ), ivec2( 0 ), lim ), 0 ).rgb;
      float w = 1.0 / ( 1.0 + 40.0 * abs( s.g - c.g ) / ( c.g + 0.05 ) );
      sum += s.rb * w;
      wsum += w;
    }
    gl_FragColor = vec4( sum.x / wsum, c.g, sum.y / wsum, 1.0 );
  }
`;

/** Birleştirme geçişine: huzmenin bu pikselde havaya eklediği ışık (x; eksiyse gölge) ve yerdeki ucu (y); derinliği tutan komşulardan. */
export const SHAFT_PARS = /* glsl */ `
  uniform sampler2D rays;
  uniform sampler2D depthTex;
  uniform vec2 nearFar;
  uniform vec3 rayColor;
  uniform float rayDark;
  vec2 shaftAt( vec2 uv ) {
    float d = texelFetch( depthTex, ivec2( gl_FragCoord.xy ), 0 ).r;
    #ifdef LOGZ
      float z = exp2( d * log2( nearFar.y + 1.0 ) ) - 1.0;
    #else
      float z = nearFar.x * nearFar.y / ( nearFar.y - d * ( nearFar.y - nearFar.x ) );
    #endif
    z = min( z, ${(REACH * 2).toFixed(1)} ) * 0.001;
    ivec2 lim = textureSize( rays, 0 ) - 1;
    vec2 q = uv * vec2( lim + 1 ) - 0.5;
    ivec2 b = ivec2( floor( q ) );
    vec2 f = q - vec2( b );
    vec2 sum = vec2( 0.0 );
    float wsum = 0.0;
    for ( int j = 0; j < 2; j++ ) for ( int i = 0; i < 2; i++ ) {
      vec3 s = texelFetch( rays, clamp( b + ivec2( i, j ), ivec2( 0 ), lim ), 0 ).rgb;
      float w = ( i == 0 ? 1.0 - f.x : f.x ) * ( j == 0 ? 1.0 - f.y : f.y );
      w = ( w + 0.01 ) / ( 1.0 + 12.0 * abs( s.g - z ) / ( z + 0.05 ) );
      sum += s.rb * w;
      wsum += w;
    }
    return sum / wsum;
  }
`;

/** Bulut gölgesinin değerleri (clouds.ts cloudU; oradan alınmaz, içe aktarma döngüye girerdi). */
export interface CloudU {
  cloudMap: THREE.IUniform<THREE.Texture | null>;
  cloudShadow: THREE.IUniform<THREE.Vector4>;
  cloudH: THREE.IUniform<number>;
}

/** Döşenebilir yumuşak gürültü (128², üç oktav): ince bulutun yarıkları. */
function gapTexture(): THREE.DataTexture {
  const N = 128;
  let s = 20261227;
  const rnd = () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
  const sum = new Float32Array(N * N);
  let lo = Infinity;
  let hi = -Infinity;
  for (const [P, a] of [[8, 1], [16, 0.7], [32, 0.35]] as const) {
    const g = Float32Array.from({ length: P * P }, rnd);
    const c = N / P;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const x = i / c;
        const y = j / c;
        const i0 = Math.floor(x);
        const j0 = Math.floor(y);
        const fx = x - i0;
        const fy = y - j0;
        const u = fx * fx * (3 - 2 * fx);
        const v = fy * fy * (3 - 2 * fy);
        const at = (p: number, q: number) => g[(q % P) * P + (p % P)];
        sum[j * N + i] += a * ((at(i0, j0) * (1 - u) + at(i0 + 1, j0) * u) * (1 - v) + (at(i0, j0 + 1) * (1 - u) + at(i0 + 1, j0 + 1) * u) * v);
      }
    }
  }
  for (const v of sum) {
    lo = Math.min(lo, v);
    hi = Math.max(hi, v);
  }
  const t = new THREE.DataTexture(Uint8Array.from(sum, (v) => Math.round((255 * (v - lo)) / (hi - lo))), N, N, THREE.RedFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

type Pass = (mat: THREE.ShaderMaterial, out: THREE.WebGLRenderTarget | null, clear: boolean) => void;

const _x = new THREE.Vector3();
const _y = new THREE.Vector3();
const _z = new THREE.Vector3();

/** Bakış ve ışık: her karede bir kez (gameRenderer.ts). */
export class Shafts {
  /** Huzmenin gücü (0: geçişler çalışmaz). */
  strength = 0;
  /** Birleştirme geçişinin değerleri (bloom.ts). */
  readonly out = {
    rays: { value: null as THREE.Texture | null },
    depthTex: { value: null as THREE.Texture | null },
    nearFar: { value: new THREE.Vector2(1, 2) },
    rayColor: { value: new THREE.Color(0, 0, 0) },
    /** Huzmelerin arasındaki gölgeli havanın karartması ve yerdeki uçların gücü. */
    rayDark: { value: 0 },
  };
  readonly materials: THREE.ShaderMaterial[];
  private a: THREE.WebGLRenderTarget | null = null;
  private b: THREE.WebGLRenderTarget | null = null;
  private readonly ray: THREE.ShaderMaterial;
  private readonly soften: THREE.ShaderMaterial;

  constructor(make: (fs: string, uniforms: Record<string, THREE.IUniform>) => THREE.ShaderMaterial, clouds: CloudU, logz: boolean) {
    this.ray = make(RAYS_FS, {
      depthTex: this.out.depthTex, nearFar: this.out.nearFar, cloudMap: clouds.cloudMap, gaps: { value: gapTexture() }, cloudShadow: clouds.cloudShadow, cloudH: clouds.cloudH,
      camPos: { value: new THREE.Vector3() }, camX: { value: new THREE.Vector3() }, camY: { value: new THREE.Vector3() }, camZ: { value: new THREE.Vector3() },
      sun: { value: new THREE.Vector3(0, 1, 0) },
    });
    if (logz) this.ray.defines.LOGZ = 1;
    this.soften = make(SOFTEN_FS, { src: { value: null } });
    this.materials = [this.ray, this.soften];
  }

  /** Kameranın yönleri ve güneş. sunColor: güneş ışığının rengi (doğrusal). */
  aim(camera: THREE.PerspectiveCamera, sunDir: THREE.Vector3, sunColor: THREE.Color, strength: number): void {
    this.strength = strength;
    if (strength <= 0) return;
    const u = this.ray.uniforms;
    camera.matrixWorld.extractBasis(_x, _y, _z);
    const t = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom;
    (u.camPos.value as THREE.Vector3).setFromMatrixPosition(camera.matrixWorld);
    (u.camX.value as THREE.Vector3).copy(_x).multiplyScalar(t * camera.aspect);
    (u.camY.value as THREE.Vector3).copy(_y).multiplyScalar(t);
    (u.camZ.value as THREE.Vector3).copy(_z).negate();
    (u.sun.value as THREE.Vector3).copy(sunDir);
    this.out.nearFar.value.set(camera.near, camera.far);
    const m = Math.max(sunColor.r, sunColor.g, sunColor.b, 1e-3);
    // Pusun içinden geçen ışık biraz sıcak: beyaz huzme yeşilin üstünde gri duman gibi duruyordu
    const c = this.out.rayColor.value.copy(sunColor).multiplyScalar(strength / m);
    c.g *= 0.96;
    c.b *= 0.84;
    this.out.rayDark.value = Math.min(1, strength * 0.4);
  }

  /** Küçük hedefe huzmeler (w, h: sahne hedefinin boyu). */
  draw(pass: Pass, depth: THREE.Texture, w: number, h: number): void {
    const div = Math.max(3, Math.ceil(h / ROWS));
    const rw = Math.max(1, Math.ceil(w / div));
    const rh = Math.max(1, Math.ceil(h / div));
    if (!this.a || !this.b) {
      const make = () => new THREE.WebGLRenderTarget(rw, rh, {
        type: THREE.HalfFloatType, depthBuffer: false, stencilBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter,
      });
      this.a = make();
      this.b = make();
    } else if (this.a.width !== rw || this.a.height !== rh) {
      this.a.setSize(rw, rh);
      this.b.setSize(rw, rh);
    }
    this.out.depthTex.value = depth;
    pass(this.ray, this.a, true);
    this.soften.uniforms.src.value = this.a.texture;
    pass(this.soften, this.b, true);
    this.out.rays.value = this.b.texture;
  }

  release(): void {
    this.a?.dispose();
    this.b?.dispose();
    this.a = null;
    this.b = null;
  }
}
