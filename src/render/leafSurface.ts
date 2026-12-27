// Yakın ağaçların yüzeyi (2026-12-27; leafTrees.ts): Blender modellerinin yaprak kitlesi düz renkli yumuşak top gibi duruyordu.
// Modelin kendi ekseninde (metre) üç yönden okunan karo doku: yaprakta üst üste binen sivri yapraklar, ladinde iğneli sürgünler.
// İki boyda: tek tek yaprak (2,4 m'lik karo) ve dal ucu öbekleri (11 m'lik karo). Eğim normali büker (kar da bu normale konar),
// ton rengi koyultup açar, kenardaki yaprak araları kesilir (taç çizgisi pürüzlü olur). Kabukta boyuna çatlak, rengi daha az kızıl.
// Kışın yapraklı ağacın dokusu çıplak dallara döner (leafSeason): dal araları her yerde boş, içeriden gövde ve kollar görünür.
import * as THREE from 'three';
import { mulberry32 } from '../core/math';

type TreeShader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

/** Karo: rg eğim, b ton (ortalaması 0,5), a örtü (0 yaprak arası). leaf sivri yapraklar, needle iğneli ince sürgünler, twig çıplak dallar. */
export function leafTexture(kind: 'leaf' | 'needle' | 'twig'): THREE.DataTexture {
  const S = 256;
  const needle = kind !== 'leaf';
  const twig = kind === 'twig';
  const rng = mulberry32(twig ? 33091 : needle ? 90417 : 71233);
  const sx = new Float32Array(S * S);
  const sy = new Float32Array(S * S);
  const tone = new Float32Array(S * S);
  const cover = new Float32Array(S * S);
  /** Sivri uçlu şerit (yaprak ya da iğne); sonra çizilen üstte ve daha açık. */
  const blade = (cx: number, cy: number, an: number, a: number, b: number, tx: number, ty: number, top: number) => {
    const ca = Math.cos(an);
    const sa = Math.sin(an);
    const r = Math.ceil(Math.max(a, b));
    for (let y = -r; y <= r; y++) {
      for (let x = -r; x <= r; x++) {
        const u = (x * ca + y * sa) / a;
        const v = (y * ca - x * sa) / b;
        const w = 1 - u * u;
        if (w <= 0 || Math.abs(v) > w) continue;
        const k = ((((Math.round(cy) + y) % S) + S) % S) * S + ((((Math.round(cx) + x) % S) + S) % S);
        // Ortası oluklu ya da sırtlı: iki yanı ters yöne bakar, orta damar koyu
        const side = (v / w) * 0.5;
        sx[k] = tx - sa * side;
        sy[k] = ty + ca * side;
        tone[k] = top * (0.82 + 0.18 * (1 - Math.abs(v) / w)) * (Math.abs(v) < 0.16 && !needle ? 0.86 : 1);
        cover[k] = 1;
      }
    }
  };
  const n = twig ? 105 : needle ? 330 : 1050;
  for (let i = 0; i < n; i++) {
    const top = 0.22 + 0.78 * Math.pow(i / n, 0.8) * (0.8 + 0.2 * rng());
    const cx = rng() * S;
    const cy = rng() * S;
    const tx = (rng() - 0.5) * 1.1;
    const ty = (rng() - 0.5) * 1.1;
    if (!needle) blade(cx, cy, rng() * Math.PI * 2, 8 + rng() * 6, 4 + rng() * 2.6, tx, ty, top);
    else if (twig) {
      // Dal: kıvrılan ince eksen, ucuna doğru incelen yan dallar
      let an = rng() * Math.PI * 2;
      let x = cx;
      let y = cy;
      const seg = 5 + Math.floor(rng() * 3);
      for (let j = 0; j < seg; j++) {
        an += (rng() - 0.5) * 0.5;
        const w = 2.3 - (1.2 * j) / seg;
        x += Math.cos(an) * 8;
        y += Math.sin(an) * 8;
        blade(x, y, an, 9, w, tx, ty, top);
        const s = j % 2 ? 1 : -1;
        const b = an + s * (0.6 + rng() * 0.4);
        const l = 7 + rng() * 6;
        blade(x + Math.cos(b) * l, y + Math.sin(b) * l, b, l, 1.25, tx + s * 0.2, ty, top);
      }
    } else {
      // Sürgün: eksen boyunca iki yana eğik iğneler
      const an = rng() * Math.PI * 2;
      const len = 14 + rng() * 10;
      for (let j = 0; j < 9; j++) {
        const f = j / 8 - 0.5;
        const px = cx + Math.cos(an) * f * len;
        const py = cy + Math.sin(an) * f * len;
        for (const s of [-1, 1]) blade(px + Math.cos(an + s * 0.8) * 5, py + Math.sin(an + s * 0.8) * 5, an + s * 0.8, 7, 1.5, tx + s * 0.25, ty, top);
      }
    }
  }
  let mean = 0;
  for (const t of tone) mean += t;
  mean /= tone.length;
  const u8 = (v: number) => Math.round(255 * Math.min(1, Math.max(0, v)));
  const d = new Uint8Array(S * S * 4);
  for (let k = 0; k < tone.length; k++) {
    d[k * 4] = u8(0.5 + sx[k] * 0.5);
    d[k * 4 + 1] = u8(0.5 + sy[k] * 0.5);
    d[k * 4 + 2] = u8((tone[k] / mean) * 0.5);
    d[k * 4 + 3] = u8(cover[k] * (0.35 + 0.65 * Math.min(1, tone[k] / mean)));
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

const cache = new Map<string, THREE.Texture>();
/** Bir kez üretilir (leafTrees.ts ve groundTrees.ts ortak kullanır). */
export function leafMap(kind: 'leaf' | 'needle' | 'twig'): THREE.Texture {
  let t = cache.get(kind);
  if (!t) cache.set(kind, (t = leafTexture(kind)));
  return t;
}

/** Yapraklıların dokusu ve çıplaklığı mevsimle değişir; ladininki hep aynı. */
const broadU = { leafMap: { value: null as THREE.Texture | null }, leafBare: { value: 0 } };

/** Mevsim (leafTrees.ts her karede): kışın yapraklı ağaç çıplak dal dokusuna geçer. */
export function leafSeason(winter: boolean): void {
  if (!broadU.leafMap.value) return;
  broadU.leafMap.value = leafMap(winter ? 'twig' : 'leaf');
  broadU.leafBare.value = winter ? 1 : 0;
}

/** Ağaç gölgelendiricisine yüzey ayrıntısı (linkSnow'dan önce çağır: kar bükülmüş normale konar). */
export function leafSurface(shader: TreeShader, needle: boolean): void {
  if (!needle) broadU.leafMap.value ??= leafMap('leaf');
  Object.assign(shader.uniforms, needle ? { leafMap: { value: leafMap('needle') }, leafBare: { value: 0 } } : broadU);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vLeafP;\nvarying vec3 vLeafN;\nvarying vec2 vLeafX;\nvarying float vLeafK;')
    .replace('#include <begin_vertex>', /* glsl */ `#include <begin_vertex>
      // Modelin kendi köşe rengi: yeşil baskınsa yaprak, kızıl baskınsa kabuk
      vLeafK = smoothstep( 0.0, 0.02, color.g - color.r );
      vLeafP = position * length( instanceMatrix[ 1 ].xyz ) + vec3( fract( instanceMatrix[ 3 ].x * 0.137 ) * 11.0, 0.0, fract( instanceMatrix[ 3 ].z * 0.173 ) * 11.0 );
      vLeafN = normal;
      vLeafX = normalize( instanceMatrix[ 0 ].xz );`);
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', /* glsl */ `#include <common>
      uniform sampler2D leafMap;
      uniform float leafBare;
      varying vec3 vLeafP;
      varying vec3 vLeafN;
      varying vec2 vLeafX;
      varying float vLeafK;
      vec3 leafBend = vec3( 0.0 );
      float leafCut = 1.0;`)
    .replace('#include <color_fragment>', /* glsl */ `#include <color_fragment>
      {
        vec3 w = pow( abs( normalize( vLeafN ) ), vec3( 5.0 ) ) + 1e-4;
        w /= w.x + w.y + w.z;
        vec2 px = vec2( 1.0, vLeafK > 0.5 ? 1.0 : 0.16 );
        vec4 ax = texture2D( leafMap, vLeafP.zy * px / 2.4 ), ay = texture2D( leafMap, vLeafP.xz / 2.4 ), az = texture2D( leafMap, vLeafP.xy * px / 2.4 );
        vec4 bx = texture2D( leafMap, vLeafP.zy / 11.0 ), by = texture2D( leafMap, vLeafP.xz / 11.0 ), bz = texture2D( leafMap, vLeafP.xy / 11.0 );
        vec4 fine = ax * w.x + ay * w.y + az * w.z;
        vec4 bunch = bx * w.x + by * w.y + bz * w.z;
        vec2 sx = ax.rg + bx.rg - 1.0, sy = ay.rg + by.rg - 1.0, sz = az.rg + bz.rg - 1.0;
        leafBend = vec3( 0.0, sx.y, sx.x ) * w.x + vec3( sy.x, 0.0, sy.y ) * w.y + vec3( sz.x, sz.y, 0.0 ) * w.z;
        leafBend *= vLeafK > 0.5 ? 1.25 : 0.5;
        leafCut = mix( 1.0, fine.a, vLeafK );
        if ( leafCut < 0.24 * leafBare ) discard;
        vec3 leafy = diffuseColor.rgb;
        // Tek tonlu zümrüt yeşili yerine: hafif solgun, öbekten öbeğe sarıya çalan
        float l = dot( leafy, vec3( 0.299, 0.587, 0.114 ) );
        leafy = mix( vec3( l ) * vec3( 1.04, 1.0, 0.66 ), leafy, 0.72 ) * mix( vec3( 0.88, 0.98, 1.0 ), vec3( 1.16, 1.03, 0.8 ), smoothstep( 0.3, 0.7, bunch.b ) );
        leafy *= ( 0.28 + 1.44 * fine.b ) * ( 0.6 + 0.8 * bunch.b )${needle ? ' * 1.4' : ''};
        vec3 bark = mix( vec3( dot( diffuseColor.rgb, vec3( 0.4, 0.4, 0.2 ) ) ) * vec3( 1.08, 1.0, 0.9 ), diffuseColor.rgb, 0.45 ) * ( 0.5 + fine.b );
        diffuseColor.rgb = mix( bark, leafy, vLeafK );
      }`)
    .replace('#include <normal_fragment_begin>', /* glsl */ `#include <normal_fragment_begin>
      {
        // Tacın kenarında yaprak araları boş: çizgisi balon gibi düz durmasın
        float rim = 1.0 - smoothstep( 0.08, 0.5, abs( dot( normal, normalize( vViewPosition ) ) ) );
        if ( leafCut < 0.5 * rim ) discard;
        vec3 bw = vec3( vLeafX.x * leafBend.x - vLeafX.y * leafBend.z, leafBend.y, vLeafX.y * leafBend.x + vLeafX.x * leafBend.z );
        normal = normalize( normal + ( viewMatrix * vec4( bw, 0.0 ) ).xyz );
      }`);
}
