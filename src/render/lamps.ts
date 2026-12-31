// Yapı ışıkları (hava üssü): pist kenarı, eşik ve pist sonu lambaları, yaklaşma ışıkları, taksi yolu, apron
// projektörleri, engel ışıkları, hangar içi. Her lamba kameraya dönük küçük parıltı: yakında gerçek boyunda, uzakta en
// az birkaç piksel (strateji görünümünde de seçilir). Projektörlerin altında yerde ışık havuzu. Akşam yanar, gündüz
// söner (sönükken üçgenler sıfıra çöker, çizim maliyeti yok); bazıları yanıp söner. Yapı başına iki çizim çağrısı.
// Uçağın lambaları da burada: seyir lambaları küçük, iniş farı yalnız önünden bakınca parlar, yerde ileri uzanan huzmesi görünür
// (2027-01-01; eskiden far her yönden, kanadın içinden bile görünen büyük beyaz bir top, yerdeki ışığı da kopuk bir daireydi).

import * as THREE from 'three';
import { archU } from './arch';
import { additiveNoGlow } from './bloom';

/** Kare başına: bir pikselin derinlik başına metre karşılığı ve zaman (yanıp sönme). */
export const lampU = {
  lampPx: { value: 0.002 },
  lampTime: { value: 0 },
  /** 1: lamba boyu ve kameraya çekilme payı modelin ölçeğiyle küçülür (satın alma hangarı, render/reveal.ts; oyunda 0, eskisi gibi). */
  lampScaled: { value: 0 },
  /** Parıltının çevresindeki halenin gücü (1; satın alma hangarında, yakından bakılan uçakta az: render/reveal.ts). */
  lampHalo: { value: 1 },
  /** Uçak farının yerdeki huzmesinin gücü. */
  beamK: { value: 0.26 },
};

/** Kameradan ve ekran yüksekliğinden (CSS piksel) piksel ölçeği; dünya zamanı. */
export function updateLamps(cam: THREE.PerspectiveCamera, viewH: number, time: number): void {
  lampU.lampPx.value = (2 * Math.tan((cam.fov * Math.PI) / 360)) / Math.max(viewH, 1);
  lampU.lampTime.value = time;
}

/** Lamba renkleri (gerçek havaalanı ışıklarına yakın). */
export const LAMP = {
  edge: 0xffdca0,
  green: 0x58ff8c,
  red: 0xff3a24,
  blue: 0x4f78ff,
  flood: 0xffd28a,
  warm: 0xffb366,
  white: 0xf4f6ff,
  landing: 0xffeed6,
};

type Shader = { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string };

/** Sisin rengi yerine sönümü: eklemeli ışık sisin içinde kaybolur (sis rengini eklemez). */
export const FOG_FADE = /* glsl */ `
  #ifdef USE_FOG
    float fogDist = length( vFogRel );
    vec3 fogDir = vFogRel / max( fogDist, 1e-3 );
    float fogFactor = max( atmoFogAmount( cameraPosition.y, fogDir, fogDist ), smoothstep( fogNear, fogFar, fogDist ) );
    gl_FragColor.rgb *= 1.0 - fogFactor;
  #endif
`;

/**
 * Lamba: örnek matrisinde yalnız yer; lampP = (çekirdek yarıçapı m, en az piksel yarıçapı, yanıp sönme süresi s,
 * evre; eksi piksel yarıçapı: sık dizili süs ampulü, uzakta komşularıyla üst üste bindiği için daha çok söner). Dörtgen çekirdeğin 5 katı: dışı yumuşak hale. Akşamın başında yanar (archNight), sönükken çöker.
 * lampB: x kameraya çekilme payı (m), y uçak farı (1): yalnız camının önünden görünür, huzmesinin içinden bakınca kamaştırır.
 */
function lampShader(shader: Shader): void {
  Object.assign(shader.uniforms, lampU, archU);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nattribute vec4 lampP;\nattribute vec2 lampB;\nuniform float lampPx;\nuniform float lampTime;\nuniform float lampScaled;\nuniform float archNight;\nvarying vec4 vLamp;')
    .replace(
      '#include <project_vertex>',
      /* glsl */ `
      float on = smoothstep( 0.05, 0.45, archNight );
      if ( lampP.z > 0.0 ) on *= step( 0.55, fract( lampTime / lampP.z + lampP.w ) );
      vec4 hv = modelViewMatrix * instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 );
      float depth = max( - hv.z, 1.0 );
      float px = lampPx * depth;
      float ms = mix( 1.0, length( modelViewMatrix[ 0 ].xyz ), lampScaled );
      float pull = lampB.x;
      float dirK = 1.0;
      float grow = 1.0;
      if ( lampB.y > 0.0 ) {
        // Uçak farı burna doğru, hafif aşağı bakar: yandan küçük bir pırıltı, karşıdan kamaştıran ışık, arkadan ve üstten yok.
        // Far kanadın ya da burnun altındadır: önden ama yukarıdan bakınca kanat onu örter
        vec3 lv = - normalize( hv.xyz );
        float c = dot( normalize( mat3( modelViewMatrix ) * vec3( 0.0, - 0.07, 1.0 ) ), lv );
        float b = pow( max( c, 0.0 ), 14.0 );
        on *= step( 0.04, c );
        dirK = smoothstep( 0.04, 0.3, c ) * mix( 0.32, 1.0, b ) * ( 1.0 - 0.5 * smoothstep( 0.05, 0.5, dot( normalize( modelViewMatrix[ 1 ].xyz ), lv ) ) );
        grow = mix( 0.55, 1.6, b );
        pull = mix( pull, 0.35, smoothstep( 0.35, 0.8, c ) );
      }
      float r = max( lampP.x * ms, px * abs( lampP.y ) ) * grow;
      float k = lampP.x * ms * grow / max( r, 1e-4 );
      // Uzakta piksel sınırına dayanan lamba biraz söner (bir sürü lamba ekranı kaplamasın)
      // Dörtgen ±0,1: çekirdeğin 5 katına (r birimiyle ±5) büyür
      vLamp = vec4( position.xy * 50.0, on * clamp( k * 3.0 + 0.45, 0.45, 1.0 ) * ( lampP.y < 0.0 ? clamp( k * 1.7, 0.1, 1.0 ) : 1.0 ) * dirK, step( lampB.x, 1.0 ) );
      // Yere yakın lamba yüzeyin içinde kalmasın: kameraya doğru az çekilir
      hv.xyz *= max( depth - pull * ms, 0.5 * ms ) / depth;
      vec4 mvPosition = vec4( hv.xyz + vec3( position.xy * r * 50.0, 0.0 ) * on, 1.0 );
      gl_Position = projectionMatrix * mvPosition;`,
    );
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform float lampHalo;\nvarying vec4 vLamp;')
    .replace(
      '#include <color_fragment>',
      /* glsl */ `#include <color_fragment>
      float lu = length( vLamp.xy );
      float lCore = 1.0 - smoothstep( 0.55, 1.0, lu );
      // Uçağın lambasında hale merkezden dışa hızla söner (yakından bakılır: kenarı seçilen parlak daire göze batıyordu)
      float lEdge = max( 1.0 - lu * 0.2, 0.0 );
      float lHalo = vLamp.w > 0.5 ? 0.9 * lEdge * lEdge * lEdge : exp( - lu * lu * 0.09 ) * ( 1.0 - smoothstep( 3.5, 5.0, lu ) );
      diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 1.0 ), lCore * 0.55 ) * 2.4;
      diffuseColor.a = ( lCore + 0.5 * lampHalo * lHalo ) * vLamp.z;`,
    )
    .replace('#include <fog_fragment>', FOG_FADE);
}

/** Işık havuzu: yere yatık dörtgen, ortadan dışa sönen sıcak ışık (gece). */
function poolShader(shader: Shader): void {
  Object.assign(shader.uniforms, archU);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float archNight;\nvarying vec3 vPool;')
    .replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
      float on = smoothstep( 0.05, 0.45, archNight );
      vPool = vec3( position.xz * 2.0, on );
      transformed *= on;`,
    );
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vPool;')
    .replace(
      '#include <color_fragment>',
      /* glsl */ `#include <color_fragment>
      float pu = length( vPool.xy );
      float pl = ( 1.0 - smoothstep( 0.0, 1.0, pu ) );
      diffuseColor.a = pl * pl * vPool.z;`,
    )
    .replace('#include <fog_fragment>', FOG_FADE);
}

/**
 * Uçak farının yerdeki huzmesi: yere yatık yamuk, burnun önünden ileri açılıp söner. Parlaklığı ölçülü: betonun derzi, taksi çizgisi
 * ışığın altında seçilir. Eklemeli (alttaki rengi çarpan karışım denendi: gece asfaltı neredeyse siyah, huzme koyu mavi çıkıyordu).
 */
function beamShader(shader: Shader): void {
  Object.assign(shader.uniforms, archU, { beamK: lampU.beamK });
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float archNight;\nvarying vec4 vBeam;')
    .replace(
      '#include <project_vertex>',
      /* glsl */ `
      // Alacakaranlıkta yer zaten aydınlık: far ancak hava karardıkça seçilir
      float on = smoothstep( 0.3, 0.95, archNight );
      float d = mix( 1.0, 58.0, position.z + 0.5 );
      float w0 = instanceMatrix[ 0 ].x;
      vBeam = vec4( position.x * 2.0 * ( w0 + 0.42 * d ), d, w0, on );
      vec4 mvPosition = modelViewMatrix * vec4( instanceMatrix[ 3 ].xyz + vec3( vBeam.x, 0.0, d ) * step( 0.001, on ), 1.0 );
      // Biraz yüksek yüzeye (pist betonu) gömülmesin: kameraya doğru çekilir, ekrandaki yeri değişmez
      mvPosition.xyz *= 1.0 - min( 0.8 / max( length( mvPosition.xyz ), 1.0 ), 0.5 );
      gl_Position = projectionMatrix * mvPosition;`,
    );
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform float beamK;\nvarying vec4 vBeam;')
    .replace(
      '#include <color_fragment>',
      /* glsl */ `
      float bq = vBeam.x / ( vBeam.z + 0.17 * vBeam.y );
      float bi = exp( - bq * bq * 1.5 ) * smoothstep( 1.0, 10.0, vBeam.y ) * ( 1.0 - smoothstep( 24.0, 58.0, vBeam.y ) ) / ( 1.0 + vBeam.y * vBeam.y * 0.0012 );
      diffuseColor.a = bi * beamK * vBeam.w;`,
    )
    .replace('#include <fog_fragment>', FOG_FADE);
}

let lampMat: THREE.MeshBasicMaterial | null = null;
let poolMat: THREE.MeshBasicMaterial | null = null;
let beamMat: THREE.MeshBasicMaterial | null = null;

function materials(): [THREE.MeshBasicMaterial, THREE.MeshBasicMaterial] {
  if (!lampMat || !poolMat) {
    lampMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    lampMat.onBeforeCompile = lampShader;
    lampMat.customProgramCacheKey = () => 'lamp';
    // Yerdeki ışık havuzu ışımaz (parlama ışığı; bloom.ts), ampul ışır
    poolMat = additiveNoGlow(new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }));
    poolMat.onBeforeCompile = poolShader;
    poolMat.customProgramCacheKey = () => 'lampPool';
  }
  return [lampMat, poolMat];
}

function beamMaterial(): THREE.MeshBasicMaterial {
  if (!beamMat) {
    beamMat = additiveNoGlow(new THREE.MeshBasicMaterial({
      color: LAMP.landing, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
    }));
    beamMat.onBeforeCompile = beamShader;
    beamMat.customProgramCacheKey = () => 'lampBeam';
  }
  return beamMat;
}

const LAMP_GEO = new THREE.PlaneGeometry(0.2, 0.2);
const POOL_GEO = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);

/** Uçağın lambası: seyir lambası gövdenin ardındayken görünmez ('body'); iniş farı yalnız önünden ('beam'). Yapı lambası: boş. */
type OnCraft = 'body' | 'beam';
interface Lamp { x: number; y: number; z: number; color: number; r: number; px: number; blink: number; phase: number; dense: boolean; craft?: OnCraft }
interface Pool { x: number; y: number; z: number; r: number; color: number; k: number }
interface Beam { x: number; y: number; z: number; w: number }

/** Lambaları ve ışık havuzlarını toplar; build() iki InstancedMesh ekler (yapı ekseninde). */
export class LampSet {
  private readonly lamps: Lamp[] = [];
  private readonly pools: Pool[] = [];
  private readonly beams: Beam[] = [];

  /** r: çekirdek yarıçapı (m); px: uzakta en az piksel yarıçapı; blink: yanıp sönme süresi (s, 0 sabit); dense: sık dizili süs ampulü. */
  lamp(x: number, y: number, z: number, color: number, r = 0.25, px = 1.4, blink = 0, phase = 0, dense = false, craft?: OnCraft): void {
    this.lamps.push({ x, y, z, color, r, px, blink, phase, dense, craft });
  }

  /** a'dan b'ye düz çizgide, en fazla step aralıkla lamba dizisi (iki uç dahil). */
  row(ax: number, az: number, bx: number, bz: number, step: number, y: number, color: number, r = 0.25, px = 1.4): void {
    const n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / step));
    for (let i = 0; i <= n; i++) this.lamp(ax + ((bx - ax) * i) / n, y, az + ((bz - az) * i) / n, color, r, px);
  }

  /** Yerde ışık havuzu (y: yüzeyin üst kotu), k: parlaklık. */
  pool(x: number, y: number, z: number, r: number, color = LAMP.flood, k = 0.32): void {
    this.pools.push({ x, y, z, r, color, k });
  }

  /** Uçak farının yerdeki huzmesi: (x, z) farın altı, y yerin kotu, +z ileri; w: huzmenin başındaki yarım genişlik (m). */
  beam(x: number, y: number, z: number, w: number): void {
    this.beams.push({ x, y, z, w });
  }

  build(into: THREE.Object3D): void {
    const [lm, pm] = materials();
    const m4 = new THREE.Matrix4();
    const c = new THREE.Color();
    if (this.lamps.length) {
      const n = this.lamps.length;
      const geo = LAMP_GEO.clone();
      geo.userData.owned = true;
      const p = new Float32Array(n * 4);
      const q = new Float32Array(n * 2);
      const mesh = new THREE.InstancedMesh(geo, lm, n);
      this.lamps.forEach((l, i) => {
        mesh.setMatrixAt(i, m4.makeTranslation(l.x, l.y, l.z));
        mesh.setColorAt(i, c.setHex(l.color));
        p.set([l.r, l.dense ? -l.px : l.px, l.blink, l.phase], i * 4);
        q.set([l.craft ? 0.12 : 1.5, l.craft === 'beam' ? 1 : 0], i * 2);
      });
      geo.setAttribute('lampB', new THREE.InstancedBufferAttribute(q, 2));
      geo.setAttribute('lampP', new THREE.InstancedBufferAttribute(p, 4));
      mesh.computeBoundingSphere();
      mesh.boundingSphere!.radius += 150;
      // Saydamlardan sonra (duman ve bulutun önünde kalmasın diye derinlikle sınanır)
      mesh.renderOrder = 4;
      mesh.userData.lamp = true;
      into.add(mesh);
    }
    if (this.pools.length) {
      const mesh = new THREE.InstancedMesh(POOL_GEO, pm, this.pools.length);
      this.pools.forEach((q, i) => {
        mesh.setMatrixAt(i, m4.makeScale(q.r * 2, 1, q.r * 2).setPosition(q.x, q.y + 0.05, q.z));
        mesh.setColorAt(i, c.setHex(q.color).multiplyScalar(q.k));
      });
      mesh.computeBoundingSphere();
      mesh.renderOrder = 2;
      mesh.userData.lamp = true;
      into.add(mesh);
    }
    if (this.beams.length) {
      const mesh = new THREE.InstancedMesh(POOL_GEO, beamMaterial(), this.beams.length);
      this.beams.forEach((b, i) => mesh.setMatrixAt(i, m4.makeScale(b.w, 1, 1).setPosition(b.x, b.y + 0.05, b.z)));
      // Boyu gölgelendiricide: sınır küresi elle
      const s = new THREE.Box3().setFromPoints(this.beams.map((b) => new THREE.Vector3(b.x, b.y, b.z + 29))).getBoundingSphere(new THREE.Sphere());
      s.radius += 42;
      mesh.boundingSphere = s;
      mesh.renderOrder = 2;
      mesh.userData.lamp = true;
      into.add(mesh);
    }
  }
}
