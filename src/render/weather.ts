// Hava durumu (2026-12-31, kullanıcı isteği: kış haritası kalkınca yağmur; bulutların rengi ve yoğunluğu her yerde aynı olmasın).
//
// Haritanın üstünde rüzgârla akan tek bir hava alanı var: her yerin 0..1 arası bir hava değeri (w). Alçakta güneşli ve az bulutlu,
// ortada parçalı bulutlu, yüksekte kapalı ve yağmurlu. Üç boyda gürültünün toplamı: 60 km'lik hava kütlesi, 21 km'lik cephe, 8 km'lik
// sağanak; küçükler daha hızlı yürür. Bulutlar (clouds.ts), bulut gölgesi, göğün kapalılığı, yağmur (rain.ts), ıslaklık (wet.ts) ve
// yağmurun sesi hep bu değerden: yağmur koyu bulutun altında yağar, bulut geçince diner.
//
// Alan dünya zamanından ve harekâtın kimliğinden hesaplanır: durum tutulmaz, kayda yazılmaz, çok oyunculuda herkes aynı havayı görür.
// Yalnız görsel: simülasyon havayı bilmez. Ekran kartı aynı alanı aynı gürültü dokusundan kendisi okur (WX_PARS), işlemci yalnız
// birkaç noktayı (kameranın baktığı yer) hesaplar.

import * as THREE from 'three';
import { clamp, smoothstep } from '../core/math';
import { noiseAt, noiseU } from './noiseTex';

/** Hava alanının katmanları: hücre boyu (m), yürüyüş hızı (m/sn), payı. */
const LAYERS = [
  { size: 60000, vx: 8, vz: -2.6, k: 0.4 },
  { size: 21000, vx: 14, vz: -4.6, k: 0.38 },
  { size: 8200, vx: 17.5, vz: -5.8, k: 0.22 },
];

/**
 * Hava değerinden örtüye: açık hava bulutlarının doluluğu, yağmur bulutlarının doluluğu, yağış. Yağışın aralığı geniş: yağmurun çoğu
 * ince (yağışlı sürenin ~%58'i ince, %27'si orta, %15'i sağanak). 0,58–0,70 iken sağanak %43'tü (kullanıcı: "ince ince yağacak").
 */
export const WX = { fair: [0.27, 0.5], storm: [0.535, 0.635], rain: [0.58, 0.8] } as const;

export const fairOf = (w: number): number => smoothstep(WX.fair[0], WX.fair[1], w);
export const stormOf = (w: number): number => smoothstep(WX.storm[0], WX.storm[1], w);
export const rainOf = (w: number): number => smoothstep(WX.rain[0], WX.rain[1], w);

/** Ekran kartının okuduğu değerler. wxL: xy kayma (hücre), z 1 / hücre boyu, w pay. wxOn: 0 iken hava hep eski sabit gök. */
export const wxU = {
  wxL: { value: LAYERS.map((l) => new THREE.Vector4(0, 0, 1 / l.size, l.k)) },
  wxOn: { value: 0 },
  noiseTex: noiseU.noiseTex,
};

/** wxAt: dünyadaki yerin hava değeri; wxFair, wxStorm, wxRain: örtüler. Köşe gölgelendiricisinde de çalışır. */
export const WX_PARS = /* glsl */ `
  uniform sampler2D noiseTex;
  uniform vec4 wxL[ 3 ];
  uniform float wxOn;
  float wxNoise( vec2 c ) {
    vec2 i = floor( c );
    vec2 f = c - i;
    f = f * f * ( 3.0 - 2.0 * f );
    return textureLod( noiseTex, ( mod( i, 256.0 ) + f + 0.5 ) / 256.0, 0.0 ).r;
  }
  float wxAt( vec2 p ) {
    return wxNoise( p * wxL[ 0 ].z + wxL[ 0 ].xy ) * wxL[ 0 ].w + wxNoise( p * wxL[ 1 ].z + wxL[ 1 ].xy ) * wxL[ 1 ].w
      + wxNoise( p * wxL[ 2 ].z + wxL[ 2 ].xy ) * wxL[ 2 ].w;
  }
  float wxFair( float w ) { return wxOn > 0.5 ? smoothstep( ${WX.fair[0]}, ${WX.fair[1]}, w ) : 1.0; }
  float wxStorm( float w ) { return wxOn * smoothstep( ${WX.storm[0]}, ${WX.storm[1]}, w ); }
  float wxRain( float w ) { return wxOn * smoothstep( ${WX.rain[0]}, ${WX.rain[1]}, w ); }
`;

function hash(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

/** Kameranın bulunduğu yerin havası, hepsi 0..1: bulutların altında mı, göğün kapalılığı, yağış, güneşin bulutlardan geçen payı. */
export interface WxHere {
  on: boolean;
  under: number;
  storm: number;
  rain: number;
  sun: number;
}

export class Weather {
  /** Katmanların başlangıç yeri (hücre): haritadan ve harekâttan. */
  private readonly seed = LAYERS.map(() => ({ x: 0, z: 0 }));
  private key = '';
  /** Son update'in zamanı (sn). */
  time = 0;
  /** Oyunda mı (ana menüde, senaryolarda ve video kaydında hava olayı yok; game.ts her karede koyar). */
  allowed = false;
  /** Kameranın bulunduğu yerin havası (look). */
  readonly here: WxHere = { on: false, under: 0, storm: 0, rain: 0, sun: 1 };

  /** Harita ve harekât: her harekâtın havası başka. */
  setKey(key: string): void {
    if (key === this.key) return;
    this.key = key;
    this.seed.forEach((s, i) => {
      const h = hash(`${key}:hava${i}`);
      s.x = (h & 0xffff) / 256;
      s.z = (h >>> 16) / 256;
    });
  }

  /** Katmanın o andaki kayması (hücre). */
  private shift(i: number, time: number): { x: number; z: number } {
    const l = LAYERS[i];
    return { x: this.seed[i].x - (l.vx * time) / l.size, z: this.seed[i].z - (l.vz * time) / l.size };
  }

  /** Yerin hava değeri 0..1. */
  at(x: number, z: number, time = this.time): number {
    let w = 0;
    for (let i = 0; i < LAYERS.length; i++) {
      const s = this.shift(i, time);
      w += noiseAt(x / LAYERS[i].size + s.x, z / LAYERS[i].size + s.z) * LAYERS[i].k;
    }
    return w;
  }

  /** Yerdeki yağış 0..1 (kamera nerede olursa olsun). */
  rainAt(x: number, z: number): number {
    return rainOf(this.at(x, z));
  }

  /**
   * Yerin ıslaklığı 0..1: son dakikaların yağışından (alan zamanın işlevi olduğu için geçmişi yeniden hesaplanır, tutulmaz). Yağmur
   * başlayınca yarım dakikada ıslanır, dinince ~4 dakikada kurur.
   */
  wetAt(x: number, z: number): number {
    let w = 0;
    for (let i = 0; i < 9; i++) {
      const ago = i * 30;
      const r = Math.min(1, rainOf(this.at(x, z, this.time - ago)) * 2.2) * (i ? 1 - ago / 270 : 0.55);
      if (r > w) w = r;
    }
    return w;
  }

  /** Ekran kartının değerleri bu ana. */
  sync(time: number, on: boolean): void {
    this.time = time;
    wxU.wxOn.value = on ? 1 : 0;
    for (let i = 0; i < LAYERS.length; i++) {
      const s = this.shift(i, time);
      wxU.wxL.value[i].x = s.x - 256 * Math.floor(s.x / 256);
      wxU.wxL.value[i].y = s.z - 256 * Math.floor(s.z / 256);
    }
  }

  /**
   * Kameranın havası (sync'ten sonra, her kare). ceil: bulut tabanının yüksekliği (m); sun: o noktaya bulutlardan geçen güneş payı
   * (clouds.ts lightAt). Bulutların üstüne çıkınca yağmur ve kapalı gök kalmaz: 900 m'lik geçişte açılır. Güneş payı yumuşak değişir
   * (bulut kenarı gözü kamaştırmasın), kamera sıçrayınca hemen.
   */
  look(cam: THREE.Vector3, ceil: number, sun: number, dt: number): WxHere {
    const h = this.here;
    h.on = wxU.wxOn.value > 0.5;
    if (!h.on) return Object.assign(h, { under: 0, storm: 0, rain: 0, sun: 1 });
    const w = this.at(cam.x, cam.z);
    h.under = 1 - smoothstep(ceil, ceil + 900, cam.y);
    h.storm = stormOf(w) * h.under;
    h.rain = rainOf(w) * h.under;
    h.sun += (sun - h.sun) * (cam.distanceToSquared(this.lookAt) > 250000 ? 1 : 1 - Math.exp(-dt / 0.7));
    this.lookAt.copy(cam);
    return h;
  }

  private readonly lookAt = new THREE.Vector3(0, -1e9, 0);

  /** Deneme: (x, z)'nin hava değeri o an want olsun (sağanakta: bulutun ortası orada). */
  bring(x: number, z: number, time: number, want: number): void {
    let best = 9;
    let pick = this.seed.map((s) => ({ ...s }));
    let r = 12345;
    const rnd = () => ((r = (Math.imul(r, 1103515245) + 12345) >>> 0) / 4294967296);
    for (let k = 0; k < 4000 && best > 0.01; k++) {
      this.seed.forEach((s) => {
        s.x = rnd() * 256;
        s.z = rnd() * 256;
      });
      const off = Math.abs(this.at(x, z, time) - want);
      if (off < best) {
        best = off;
        pick = this.seed.map((s) => ({ ...s }));
      }
    }
    this.seed.forEach((s, i) => Object.assign(s, pick[i]));
  }
}

export const clamp01 = (v: number): number => clamp(v, 0, 1);

/**
 * Bir bulutun o andaki hâli: x doluluk (0 yok .. 1 tam), y büyüklük çarpanı, z koyuluk. rank: bulutun sırası 0..1 (hava kapandıkça
 * küçük sıralılar önce belirir), kind: 0 kümülüs, 1 stratokümülüs, 2 sirrüs, 3 yağmur bulutu. top: yağmur bulutlarının payı (kamera
 * bulutların üstündeyken seyrelir: harita okunur kalsın). Sağanak veren bulut daha da koyu (1,3'e dek). Parçacıklar (clouds.ts) ve gölge haritası (cloudShade.ts) ortak kullanır.
 * Doluluk yavaş açılır (hava değerinde 0,04 ≈ yarım dakikadan uzun): bulut birden belirmez.
 */
export const CLOUD_STATE = /* glsl */ `
  vec3 wxCloud( float w, float rank, float kind, float top ) {
    if ( kind > 2.5 ) {
      float s = wxStorm( w ) * top;
      return vec3( smoothstep( rank * 0.72 - 0.04, rank * 0.72 + 0.28, s ) * smoothstep( 0.0, 0.1, s ), 1.0, 1.0 + 0.3 * smoothstep( 0.55, 1.0, wxRain( w ) ) );
    }
    if ( wxOn < 0.5 || kind > 1.5 ) return vec3( 1.0, 1.0, 0.0 );
    float t = smoothstep( 0.36, 0.6, w );
    // Yağmur bulutunun içinde kalan küçük bulut sayılmaz: hem görünmez hem boşa çizilir
    float p = smoothstep( rank * 0.8 - 0.1, rank * 0.8 + 0.2, wxFair( w ) ) * ( 1.0 - 0.85 * smoothstep( 0.45, 1.0, wxStorm( w ) ) );
    return vec3( p, mix( 0.74, 1.24, t ), 0.55 * t * t );
  }
`;

/** CLOUD_STATE'in işlemcideki karşılığı: seçim, uçağı aydınlatan güneş payı ve alevin önündeki perde buradan. */
export function cloudState(w: number, rank: number, kind: number, top: number, on: boolean, out: { p: number; g: number }): void {
  out.g = 1;
  if (kind > 2.5) {
    const s = on ? stormOf(w) * top : 0;
    out.p = smoothstep(rank * 0.72 - 0.04, rank * 0.72 + 0.28, s) * smoothstep(0, 0.1, s);
    return;
  }
  out.p = 1;
  if (!on || kind > 1.5) return;
  out.p = smoothstep(rank * 0.8 - 0.1, rank * 0.8 + 0.2, fairOf(w)) * (1 - 0.85 * smoothstep(0.45, 1, stormOf(w)));
  out.g = 0.74 + 0.5 * smoothstep(0.36, 0.6, w);
}
