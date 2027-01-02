// Jet çıkış ağzı ve art yakıcı alevi (2026-12-25).
//
// Lüle: gövdenin açık bırakılan arka ucuna (models.ts NozzleDef) kurulur. Art yakıcılıda yapraklar menteşelerinden döner; açıklığı
// simülasyondan gelir (engine.nozzle: önce lüle açılır, sonra alev tutuşur; sönünce kapanır). İçeride delikli gömlek, iki halkalı alev
// tutucu, difüzör konisi. Art yakıcısız jette (J42, J65) sabit boru, egzoz konisi ve destekleri.
//
// Alev: egzozun kapladığı hacimde ışın yürütülür (kapalı bir kılıfın ön yüzünden girilir). Yapı gerçek süpersonik jetinki: basınç fazlası
// dudakta genişler, şok dalgaları eksende birleşip parlak "şok elmasları" kurar, bir sonraki hücrede tekrarlanıp söner; çevresinde
// türbülanslı turuncu alev, ağza yakın ince mavi-mor örtü. Hücre boyu ve alevin uzunluğu lülenin basınç oranıyla (irtifa, Mach) büyür.
// Rengi, boyu ve elmasları lülenin tipine göre (LOOKS).
// Işık eklenir; turuncu gövde arkasını yalnız biraz örter (parlak gökte beyazlamasın): gündüz arkasındaki yer ve gök seçilir. 2026-12-26'ya
// kadar ağza yakın yerde neredeyse opaktı (kullanıcı bildirimi).
//
// Çizim sırası: bulutlardan sonra. Önündeki bulutun payını (veil) gameRenderer.ts bulutlardan sorar (clouds.ts veil).

import * as THREE from 'three';
import { ATMO_PARS, linkAtmosphere } from './atmosphere';
import { glowTwinMaterial } from './bloom';
import type { NozzleDef } from './models';
import { warmMesh } from './warm';

type Rgb = readonly [number, number, number];

/** Lülenin o anki hâli (simülasyondan; çizimin kendi yumuşatması yok). */
export interface NozzleState {
  /** Yaprakların açıklığı 0–1, alev 0–1, motor devri 0–1. */
  open: number;
  flame: number;
  spool: number;
  mach: number;
  /** Havanın yoğunluğu (deniz seviyesi 1). */
  sigma: number;
  time: number;
  /** 0 gündüz, 1 gece: göz karanlığa alışınca alev daha parlak görünür. */
  night: number;
  /** Kamera ile uçak arasındaki bulutun geçirdiği ışık payı (yoksa 1). */
  veil?: number;
}

/** Yaprak düzeni: menteşe yarıçapı ve yeri, boyu, kapalı ve açık uç yarıçapı (hepsi açıklığın iç yarıçapı r cinsinden). */
interface Ring {
  n: number;
  rh: number;
  zh: number;
  len: number;
  closed: number;
  open: number;
  thick: number;
  /** Dış sacın bombesi (r) ve komşu yaprakla uçta açılan çentik (yaprağın yarı eninin payı; yalnız iki yaprakta bir). */
  bulge: number;
  notch: number;
  /** Rölantide ve park hâlinde açıklık (0–1): J79'un lülesi gaz verilince kapanır, art yakıcıyla yeniden açılır. J57'ninki hep kapalıdır. */
  idle?: number;
}

type RingKind = Exclude<NozzleDef['kind'], 'pipe' | 'tube'>;
/** Art yakıcısız sabit boru. */
const plain = (k: NozzleDef['kind']): k is 'pipe' | 'tube' => k === 'pipe' || k === 'tube';

const RINGS: Record<RingKind, Ring> = {
  // F-100D: gövde dudağından arkaya uzanan geniş, hafif bombeli yapraklar; ucu çift sac, arası koyu ve ince kaburgalı
  j57a: { n: 24, rh: 0.985, zh: 0.02, len: 0.68, closed: 0.745, open: 0.915, thick: 0.085, bulge: 0.026, notch: 0 },
  // F-8: gövde halkasının içinde, geride ikinci halkaya menteşeli yapraklar; ejektörün gölgesinde koyu, yalnız uçları parlak
  j57n: { n: 16, rh: 0.79, zh: 0.44, len: 0.48, closed: 0.62, open: 0.75, thick: 0.034, bulge: 0, notch: 0.34 },
  // F-104: J79'un çok yapraklı ıraksak lülesi. Gövde halkasının içinden 16–27 cm çıkan 24 koyu yaprak, uçları dişli; park hâlinde deliği
  // halkanın ~%87'si (kullanıcının arkadan ve yandan görselleri)
  j79: { n: 24, rh: 0.965, zh: 0.12, len: 0.6, closed: 0.7, open: 0.93, thick: 0.03, bulge: 0.01, notch: 0.13, idle: 0.74 },
  // MiG-19: RD-9B. Gövde halkasının içinde, geride sekiz geniş koyu levha; aralarında dikdörtgen kertikler (kullanıcının arkadan görseli)
  rd9: { n: 8, rh: 0.915, zh: 0.42, len: 0.4, closed: 0.775, open: 0.875, thick: 0.03, bulge: 0, notch: 0 },
  // MiG-17F: VK-1F. Gövdenin kenarı halkayı örter; içeride dar, kara yapraklar
  vk1f: { n: 12, rh: 0.95, zh: 0.3, len: 0.36, closed: 0.8, open: 0.9, thick: 0.03, bulge: 0, notch: 0 },
  // MiG-21: R-11F-300. Geniş, kara ağız; gövde kenarının içinde iki ince çember, geride halkanın itildiği kısa yapraklar (kullanıcının görselleri)
  r11: { n: 24, rh: 0.925, zh: 0.34, len: 0.34, closed: 0.8, open: 0.9, thick: 0.025, bulge: 0, notch: 0 },
  // Su-7B: AL-7F. Geniş gövde halkasının dibinde kara çember; ondan içeri daralan yirmi dört levha, biri açık biri koyu (kullanıcının görselleri)
  al7: { n: 48, rh: 0.905, zh: 0.17, len: 0.7, closed: 0.71, open: 0.755, thick: 0.02, bulge: 0, notch: 0 },
  // Javelin: Sapphire 7R. Uzun boruda ağızdan yalnız karanlık; derinde kısa kara yapraklar (kullanıcının arkadan görselleri)
  saph: { n: 16, rh: 0.955, zh: 0.95, len: 0.34, closed: 0.8, open: 0.88, thick: 0.03, bulge: 0, notch: 0 },
  // Lightning: Avon 301R. Parlak çelik halkanın içinde, geride çok dar yapraklı, adım adım açılan lüle
  avonr: { n: 24, rh: 0.945, zh: 0.3, len: 0.42, closed: 0.74, open: 0.87, thick: 0.03, bulge: 0, notch: 0 },
  // T-2 ve F-1: TF40-IHI-801A (Adour). Daralan sacın içinde koyu halka; derinde sekiz düz levhanın açtığı sekizgen (kullanıcının arkadan görselleri)
  tf40: { n: 8, rh: 0.93, zh: 0.34, len: 0.5, closed: 0.68, open: 0.86, thick: 0.03, bulge: 0, notch: 0 },
};

/** Art yakıcı alevinin tipe göre görünüşü; renkler doğrusal. */
interface FlameLook {
  /** Dururken, deniz seviyesinde boyu (r) ve karanlıkta gözün seçtiği soluk kuyruğun payı. */
  len: number;
  dusk: number;
  /** Şok hücresinin boyu (çarpan); elmasların parlaklığı, eni (jetin payı) ve hücre başına sönmesi. */
  cell: number;
  gem: number;
  gemW: number;
  damp: number;
  /** Halka alev tutucudan çıkan alevin boru gibi parlayan kenarı ve boyuna ince çizgileri (0–1). */
  tube: number;
  streak: number;
  /** Ağızdaki akkor özün alev boyundaki payı. */
  core: number;
  /** Kenar, gövde, akkor öz, kuyruk, elmas. */
  colors: readonly [Rgb, Rgb, Rgb, Rgb, Rgb];
  /** Düzgün ışıyan, kenarı keskin gaz sütunu (plazma): iç tüplerin açıklığı dar, türbülansı az jet. */
  plasma?: boolean;
  /** Alevin lülenin içine vurduğu ışık: zayıfken ve en güçlüyken (yoksa turuncudan sarıya). */
  hot?: readonly [Rgb, Rgb];
}

/**
 * Fotoğraflardan (2026-12-27; kullanıcı: "F8u2 after burner boyu ve rengi F100 ile aynı mı gerçekten?"). J57 iki uçakta da var, itkisi
 * yakın: boyları birbirine yakın, karanlıkta uçağın ~%40'ı. Renkleri ayrı:
 * - F-100 (alacakaranlık kalkışları, gece motor denemesi): ağızda sarı-beyaz, düzgünce turuncuya döner, elmasları zor seçilir;
 *   gündüz soluk turuncu ince bir perde.
 * - F-8 (uçak gemisinden kalkış): ağızda krem, sonra somon pembesi ve mora çalan kuyruk; kenarları iki parlak çizgi, çizgi çizgi.
 * - F-104 (J79, gece kalkışları): ağızda sarı-beyaz, sonra somon rengi alevde eşit aralı 8–10 parlak elmas, ucu koyu kızıl.
 * - MiG-19 (iki RD-9B, kullanıcının gece görselleri): ağızda krem-şeftali kubbe, sonra eni neredeyse değişmeyen, içi düz, kenarı ince ve
 *   parlak iki ayrı pembe sütun; ucu morumsu söner. Dumanlı alev değil, ışıyan gaz (2026-12-29; kullanıcı: "plazma gibi durmuyor").
 */
const LOOKS: Record<RingKind, FlameLook> = {
  j57a: {
    len: 9.6, dusk: 0.34, cell: 1, gem: 0.15, gemW: 0.75, damp: 0.3, tube: 0.3, streak: 0.55, core: 0.7,
    colors: [[0.95, 0.13, 0.014], [1.1, 0.33, 0.055], [1.45, 0.98, 0.46], [0.8, 0.14, 0.035], [1, 0.6, 0.36]],
  },
  j57n: {
    len: 10, dusk: 0.34, cell: 1.08, gem: 0.1, gemW: 0.9, damp: 0.2, tube: 0.9, streak: 1.5, core: 0.58,
    colors: [[0.95, 0.11, 0.045], [1.05, 0.27, 0.13], [1.5, 1.05, 0.72], [0.92, 0.17, 0.17], [1, 0.62, 0.5]],
  },
  j79: {
    len: 11, dusk: 0.42, cell: 0.92, gem: 0.66, gemW: 1.2, damp: 0.075, tube: 0.25, streak: 1.2, core: 0.4,
    colors: [[0.9, 0.1, 0.045], [1, 0.25, 0.12], [1.45, 0.92, 0.36], [0.5, 0.05, 0.05], [1, 0.52, 0.36]],
  },
  rd9: {
    len: 10.4, dusk: 0.12, cell: 1.15, gem: 0.05, gemW: 0.8, damp: 0.25, tube: 0.35, streak: 1.2, core: 0.42,
    colors: [[1.3, 0.38, 0.21], [0.84, 0.215, 0.27], [1.2, 0.56, 0.47], [0.56, 0.12, 0.16], [0.5, 0.16, 0.34]],
    plasma: true, hot: [[1, 0.3, 0.17], [1, 0.58, 0.38]],
  },
  // Fotoğrafı yok: kendi kuşağının (RD-9B) ışıyan sütunu, daha kısa ve tek
  vk1f: {
    len: 9.2, dusk: 0.12, cell: 1.1, gem: 0.06, gemW: 0.8, damp: 0.25, tube: 0.35, streak: 1.2, core: 0.44,
    colors: [[1.3, 0.4, 0.2], [0.88, 0.235, 0.25], [1.22, 0.6, 0.46], [0.58, 0.13, 0.14], [0.55, 0.18, 0.32]],
    plasma: true, hot: [[1, 0.3, 0.17], [1, 0.58, 0.38]],
  },
  // MiG-21 (R-11F, kullanıcının gece görselleri): tek, ince uzun, turuncu sütun; içinde eşit aralı soluk halkalar, ucu sönük kızıl. Arkadan
  // soluk şeftali, taç yapraklı disk (2026-12-30, kullanıcı: "rengi fazla pembemsi", halkalar "çok değil az")
  r11: {
    len: 13.5, dusk: 0.14, cell: 0.95, gem: 0.17, gemW: 0.95, damp: 0.1, tube: 0.4, streak: 1.3, core: 0.4,
    colors: [[1.23, 0.375, 0.135], [0.83, 0.225, 0.13], [1.34, 0.79, 0.49], [0.48, 0.092, 0.055], [1, 0.8, 0.68]],
    plasma: true, hot: [[1, 0.32, 0.14], [1, 0.69, 0.46]],
  },
  // Su-7B (AL-7F, kullanıcının gece görselleri): kalın, düz kenarlı somon-turuncu sütun; içinde soluk dik kuşaklar ve boyuna çizgiler, ucu
  // kızıl. Arkadan taç yapraklı pembe-beyaz disk
  al7: {
    len: 11.5, dusk: 0.14, cell: 0.8, gem: 0.13, gemW: 1, damp: 0.1, tube: 0.45, streak: 1.5, core: 0.45,
    colors: [[1.25, 0.41, 0.17], [0.86, 0.255, 0.145], [1.35, 0.8, 0.53], [0.5, 0.105, 0.065], [1, 0.8, 0.66]],
    plasma: true, hot: [[1, 0.36, 0.22], [1, 0.7, 0.56]],
  },
  // Javelin (Sapphire 7R, kullanıcının gündüz görselleri): düz turuncu, oldukça saydam sütun, ucu kızıl; arkadan sekiz parlak benekli disk
  saph: {
    len: 10.5, dusk: 0.14, cell: 1, gem: 0.07, gemW: 0.9, damp: 0.2, tube: 0.35, streak: 1.3, core: 0.42,
    colors: [[1.25, 0.4, 0.12], [0.88, 0.25, 0.1], [1.38, 0.78, 0.44], [0.5, 0.09, 0.045], [1, 0.7, 0.5]],
    plasma: true, hot: [[1, 0.3, 0.13], [1, 0.66, 0.44]],
  },
  // Lightning (Avon 301R, kullanıcının gece videosu): ince uzun iki somon pembesi sütun; boydan boya eşit aralı sıkı halkalar, ucu mora çalar
  avonr: {
    len: 18.5, dusk: 0.13, cell: 0.67, gem: 0.52, gemW: 1.05, damp: 0.045, tube: 0.42, streak: 0.7, core: 0.3,
    colors: [[1.02, 0.3, 0.42], [0.84, 0.235, 0.255], [1.3, 0.72, 0.55], [0.35, 0.07, 0.26], [1, 0.68, 0.58]],
    plasma: true, hot: [[1, 0.34, 0.2], [1, 0.72, 0.54]],
  },
  // T-2 ve F-1 (TF40-IHI-801A, kullanıcının gece videosu): orta boyda pembemsi kızıl iki sütun; lülenin içi açık pembe, çok parlak
  tf40: {
    len: 11.5, dusk: 0.15, cell: 0.9, gem: 0.3, gemW: 1, damp: 0.1, tube: 0.4, streak: 0.8, core: 0.36,
    colors: [[1.15, 0.33, 0.3], [0.9, 0.235, 0.225], [1.4, 0.82, 0.74], [0.42, 0.075, 0.14], [1, 0.76, 0.72]],
    plasma: true, hot: [[1, 0.42, 0.32], [1, 0.8, 0.72]],
  },
};

/** Alevin çıktığı düzlem (açıklıktan arkaya, r) ve oradaki yarıçap. */
export function flameExit(kind: NozzleDef['kind'], open: number): { z: number; r: number } {
  if (plain(kind)) return { z: 0, r: 0.9 };
  const g = RINGS[kind];
  const r = g.closed + (g.open - g.closed) * open;
  const phi = Math.asin((g.rh - r) / g.len);
  return { z: g.zh - g.len * Math.cos(phi), r: r - g.thick * 0.5 };
}

// ---------------------------------------------------------------- geometri

const lin = (hex: number): Rgb => {
  const c = new THREE.Color(hex);
  return [c.r, c.g, c.b];
};
const mul = (c: Rgb, k: number): Rgb => [c[0] * k, c[1] * k, c[2] * k];
const mixc = (a: Rgb, b: Rgb, k: number): Rgb => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

const METAL = lin(0xa19c94);
const STRAW = lin(0x9c8a6c);
const BLUED = lin(0x747b8c);
const SOOT = lin(0x2b2725);
const INNER = lin(0x43474d);
// Isıda kararmış yaprak sacı: kahveye çalan ve maviye çalan çelik
const BROWNED = lin(0x8a7a6c);
const STEEL = lin(0x868b95);

interface Look {
  color: Rgb;
  /** Alevle parlama payı, metal yansıması payı. */
  glow: number;
  shine: number;
}

/**
 * Lüle parçaları tek ağda. nz: x yaprağın açısı (−10: sabit parça), y yaprak boyunca yer, z alevde parlama, w metal parlaklığı; ph: yaprağın
 * menteşesi (yarıçap, z). Yaprağın köşesi menteşe eksenindedir: x yüzeyden dışa pay, y yaprak ekseninden açı, z menteşeden arkaya uzaklık.
 */
class Builder {
  readonly pos: number[] = [];
  readonly nor: number[] = [];
  readonly col: number[] = [];
  readonly nz: number[] = [];
  readonly ph: number[] = [];

  vert(p: Rgb, n: Rgb, l: Look, th = -10, t = 0, rh = 0, zh = 0): void {
    this.pos.push(...p);
    this.nor.push(...n);
    this.col.push(...l.color);
    this.nz.push(th, t, l.glow, l.shine);
    this.ph.push(rh, zh);
  }

  /** z ekseni çevresinde dönel yüzey. profile: [z, r]; inward: içe bakan yüz. */
  rev(profile: [number, number][], seg: number, look: (z: number, i: number) => Look, inward = false): void {
    const s = inward ? -1 : 1;
    const slope = profile.map((_, i) => {
      const a = profile[Math.max(0, i - 1)];
      const b = profile[Math.min(profile.length - 1, i + 1)];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return [(b[0] - a[0]) / l, (b[1] - a[1]) / l] as const;
    });
    for (let i = 0; i < profile.length - 1; i++) {
      for (let k = 0; k < seg; k++) {
        const at = (j: number, m: number) => {
          const a = (m / seg) * Math.PI * 2;
          const [z, r] = profile[j];
          const [dz, dr] = slope[j];
          // Profilin dış normali: (dz, dr) dik; yarıçap yönü |dz|, eksen yönü −dr
          const nr = Math.abs(dz) * s;
          const na = -dr * Math.sign(dz || 1) * s;
          this.vert([Math.sin(a) * r, Math.cos(a) * r, z], [Math.sin(a) * nr, Math.cos(a) * nr, na], look(z, j));
        };
        const q = [[i, k], [i + 1, k], [i + 1, k + 1], [i, k], [i + 1, k + 1], [i, k + 1]];
        for (const [j, m] of q) at(j, m);
      }
    }
  }

  /** Kutu (destek, çubuk): merkez, yarı boylar, z ekseni çevresinde dönüş. */
  box(c: Rgb, h: Rgb, rot: number, l: Look): void {
    const cs = Math.cos(rot);
    const sn = Math.sin(rot);
    const R = (x: number, y: number): [number, number] => [x * cs + y * sn, -x * sn + y * cs];
    const F: [Rgb, Rgb, Rgb][] = [
      [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 1, 0], [1, 0, 0], [0, 0, 1]],
      [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [1, 0, 0], [0, 1, 0]],
    ];
    for (const [n, u, v] of F) {
      const p = (a: number, b: number) => {
        const x = (n[0] + u[0] * a + v[0] * b) * h[0];
        const y = (n[1] + u[1] * a + v[1] * b) * h[1];
        const z = (n[2] + u[2] * a + v[2] * b) * h[2];
        const [rx, ry] = R(x, y);
        const [nx, ny] = R(n[0], n[1]);
        // c yarıçap yönünde verilir: aynı dönüşle yerine gider
        const [cx, cy] = R(c[0], c[1]);
        this.vert([cx + rx, cy + ry, c[2] + z], [nx, ny, n[2]], l);
      };
      p(-1, -1); p(1, -1); p(1, 1); p(-1, -1); p(1, 1); p(-1, 1);
    }
  }

  /**
   * Bir yaprak: dış ve iç sac (dışı bulge kadar bombeli), yan kenarlar, ucu. cut: ucunda çentik açılan yan (−1, 1; 0 yok).
   * tip: 0 düz alın; 1 çift sacın iki parlak kenarı, arası koyu oluk ve ince kaburgalar (F-100); 2 bütün alın parlak (F-8).
   */
  petal(th: number, g: Ring, half: number, r: number, look: (t: number, inner: boolean) => Look, na: number, tip: 0 | 1 | 2, cut = 0): void {
    const rh = g.rh * r;
    const zh = g.zh * r;
    const L = g.len * r;
    const T = g.thick * r;
    const v = (dr: number, d: number, a: number, n: Rgb, l: Look) => this.vert([dr, d, a], n, l, th, a / L, rh, zh);
    // Bombe menteşede ve uçta sıfır; sac kenarı çentikte uca doğru daralır
    const out = (a: number) => g.bulge * r * 4 * (a / L) * (1 - a / L);
    const wide = (s: number, a: number) => s * half * (s === cut ? 1 - g.notch * Math.max(0, (a / L - 0.3) / 0.7) ** 1.6 : 1);
    const nOut = (a: number): Rgb => {
      const k = (g.bulge * 4 * (1 - (2 * a) / L)) / g.len;
      const l = Math.hypot(1, k);
      return [1 / l, 0, -k / l];
    };
    for (let i = 0; i < na; i++) {
      const a0 = (i / na) * L;
      const a1 = ((i + 1) / na) * L;
      for (const inner of [false, true]) {
        const d0 = inner ? -T : out(a0);
        const d1 = inner ? -T : out(a1);
        const n0: Rgb = inner ? [-1, 0, 0] : nOut(a0);
        const n1: Rgb = inner ? [-1, 0, 0] : nOut(a1);
        const l0 = look(a0 / L, inner);
        const l1 = look(a1 / L, inner);
        v(d0, wide(-1, a0), a0, n0, l0); v(d0, wide(1, a0), a0, n0, l0); v(d1, wide(1, a1), a1, n1, l1);
        v(d0, wide(-1, a0), a0, n0, l0); v(d1, wide(1, a1), a1, n1, l1); v(d1, wide(-1, a1), a1, n1, l1);
      }
      for (const s of [-1, 1]) {
        const n: Rgb = [0, s, 0];
        const l = { color: mul(SOOT, 1.2), glow: 0.25, shine: 0 };
        v(out(a0), wide(s, a0), a0, n, l); v(out(a1), wide(s, a1), a1, n, l); v(-T, wide(s, a1), a1, n, l);
        v(out(a0), wide(s, a0), a0, n, l); v(-T, wide(s, a1), a1, n, l); v(-T, wide(s, a0), a0, n, l);
      }
    }
    const nt: Rgb = [0, 0, 1];
    const [h0, h1] = [wide(-1, L), wide(1, L)];
    /** Uca bakan küçük levha: d0–d1 kalınlıkta, u0–u1 ende. */
    const face = (d0: number, d1: number, u0: number, u1: number, a: number, l: Look): void => {
      v(d0, u0, a, nt, l); v(d0, u1, a, nt, l); v(d1, u1, a, nt, l);
      v(d0, u0, a, nt, l); v(d1, u1, a, nt, l); v(d1, u0, a, nt, l);
    };
    const bright = { color: mul(mixc(METAL, STEEL, 0.4), 0.72), glow: 0.3, shine: 0.45 };
    if (tip !== 1) {
      face(0, -T, h0, h1, L, tip ? bright : { color: mul(SOOT, 0.9), glow: 0.5, shine: 0 });
      return;
    }
    // Oluğun dibi biraz içeride: iki sacın arası karanlık; dış sacın kenarı parlak, içtekininki isli
    const e = 0.013 * r;
    face(-e, -T + e, h0, h1, L - 0.05 * r, { color: mul(SOOT, 0.35), glow: 0.5, shine: 0 });
    face(0, -e, h0, h1, L, bright);
    face(-T + e, -T, h0, h1, L, { ...bright, color: mul(bright.color, 0.8) });
    for (let k = 0; k < 2; k++) {
      const c = h0 + ((k + 0.5) / 2) * (h1 - h0);
      const w = (h1 - h0) * 0.035;
      face(-e, -T + e, c - w, c + w, L - 0.008 * r, { color: mul(METAL, 0.42), glow: 0.35, shine: 0.3 });
    }
  }
}

/** Yaprak başına ton: hepsi aynı metal, ısıdan ayrı ayrı kararmış. */
const jitter = (i: number) => 0.9 + 0.2 * (((i * 7919 + 13) % 97) / 97);

/** Borunun içi, alev tutucu, koni: her tipte. exitZ: borunun başladığı yer (r). */
function interior(b: Builder, r: number, detail: number, o: { r0: number; r1: number; z0: number; z1: number; burner: boolean; tone?: number }): void {
  const seg = detail ? 48 : 20;
  const tone = o.tone ?? 1;
  const dark = (z: number) => Math.max(0.05, Math.exp(-Math.max(0, z / r - o.z0) * 1.15));
  const steps = detail ? 8 : 3;
  const prof: [number, number][] = [];
  for (let i = 0; i <= steps; i++) {
    const k = i / steps;
    prof.push([(o.z0 + (o.z1 - o.z0) * k) * r, (o.r0 + (o.r1 - o.r0) * Math.min(1, k * 2.2)) * r]);
  }
  b.rev(prof, seg, (z) => ({ color: mul(mixc(INNER, SOOT, Math.min(1, z / r / o.z1)), dark(z) * tone), glow: 0.55 + 0.45 * Math.min(1, Math.max(0, z / r / o.z1)), shine: 0.12 }), true);
  // Borunun dibi (türbin): koyu disk
  const zt = o.z1 * r;
  b.rev([[zt, o.r1 * r], [zt + 0.001, 0.01]], seg, () => ({ color: mul(SOOT, 0.22 * tone), glow: 0.9, shine: 0 }), true);
  if (!detail) return;
  // Türbin / difüzör kanatçıkları
  const blades = o.burner ? 18 : 30;
  for (let i = 0; i < blades; i++) {
    b.box([0, o.r1 * r * 0.66, zt - 0.03 * r], [0.012 * r, o.r1 * r * 0.32, 0.03 * r], (i / blades) * Math.PI * 2, { color: mul(METAL, 0.07 * tone), glow: 0.8, shine: 0.08 });
  }
  if (o.burner) {
    // Alev tutucu: iç içe iki V kesitli halka ve ışınsal kolları
    const zf = (o.z0 + (o.z1 - o.z0) * 0.62) * r;
    for (const [rr, w] of [[0.3, 0.05], [0.55, 0.055]] as const) {
      const g = { color: mul(METAL, 0.11 * tone), glow: 1.6, shine: 0.12 };
      b.rev([[zf + 0.07 * r, rr * r], [zf - 0.03 * r, (rr + w) * r]], 40, () => g);
      b.rev([[zf - 0.03 * r, (rr - w) * r], [zf + 0.07 * r, rr * r]], 40, () => g, true);
      b.rev([[zf - 0.03 * r, (rr + w) * r], [zf + 0.05 * r, rr * r]], 40, () => ({ color: mul(SOOT, 0.4 * tone), glow: 2, shine: 0 }), true);
      b.rev([[zf + 0.05 * r, rr * r], [zf - 0.03 * r, (rr - w) * r]], 40, () => ({ color: mul(SOOT, 0.4 * tone), glow: 2, shine: 0 }));
    }
    for (let i = 0; i < 8; i++) b.box([0, 0.42 * r, zf + 0.04 * r], [0.014 * r, 0.32 * r, 0.05 * r], (i / 8) * Math.PI * 2, { color: mul(METAL, 0.09 * tone), glow: 1.4, shine: 0.1 });
    // Difüzör konisi
    b.rev([[zt - 0.62 * r, 0.001 * r], [zt - 0.35 * r, 0.14 * r], [zt - 0.02 * r, 0.26 * r]], 24, () => ({ color: mul(METAL, 0.09 * tone), glow: 1, shine: 0.1 }));
  } else {
    // Art yakıcısız jet: egzoz konisi ağızdan görünür, dört destek
    const zc = zt - 0.02 * r;
    const len = Math.min(1.25, o.z1 - o.z0 - 0.2) * r;
    b.rev([[zc - len, 0.03 * r], [zc - len * 0.86, 0.12 * r], [zc - len * 0.5, 0.29 * r], [zc, 0.43 * r]], 28, (z) => ({ color: mul(mixc(STRAW, METAL, 0.5), 0.5 * dark(z) + 0.05), glow: 0.4, shine: 0.45 }));
    for (let i = 0; i < 4; i++) b.box([0, 0.58 * r, zc - len * 0.3], [0.016 * r, 0.27 * r, 0.12 * r], (i / 4) * Math.PI * 2 + 0.4, { color: mul(METAL, 0.22), glow: 0.4, shine: 0.3 });
  }
}

/**
 * MiG-19'un lülesi (kullanıcının arkadan görseli): gövde halkasının karanlık içinde ince bir çember, arkasında sekiz geniş levha ve aralarında
 * sekiz dikdörtgen kertik. Hepsi neredeyse kara; levhaların kenarı, kertiklerin dibi ve içlerindeki ikişer kol ince, kahverengi parlar.
 */
function rd9(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.rd9;
  const line = { color: mul(BROWNED, 0.42), glow: 0.16, shine: 0.3 };
  const sheet = { color: mul(SOOT, 0.2), glow: 0.14, shine: 0.04 };
  // Gövde halkasından lüleye karanlık boşluk, içinde ince çember
  b.rev([[0, 0.99 * r], [0.46 * r, 0.955 * r]], seg, (z) => ({ color: mul(SOOT, 0.3 * Math.exp((-z / r) * 1.9)), glow: 0.05, shine: 0 }), true);
  b.rev([[0.44 * r, 0.96 * r], [0.441 * r, 0.9 * r]], seg, () => ({ color: mul(SOOT, 0.16), glow: 0.05, shine: 0 }), true);
  if (detail) b.rev([[0.3 * r, 0.957 * r], [0.301 * r, 0.944 * r]], seg, () => line);
  const step = (Math.PI * 2) / g.n;
  const half = 0.2;
  const [rh, zh, L] = [g.rh * r, g.zh * r, g.len * r];
  for (let i = 0; i < g.n; i++) {
    const th = (i + 0.5) * step;
    b.petal(th, g, half, r, (t, inner) => (inner ? { color: mul(SOOT, 0.5), glow: 0.75, shine: 0.05 } : { ...sheet, color: mul(sheet.color, (0.7 + 0.3 * t) * jitter(i)) }), 1, 0);
    if (!detail) continue;
    // Levhanın ince parlayan kenarları: iki yanı ve ucu
    const strip = (a0: number, a1: number, y0: number, y1: number) => {
      const v = (a: number, y: number) => b.vert([0.004 * r, y, a], [1, 0, 0], line, th, a / L, rh, zh);
      v(a0, y0); v(a0, y1); v(a1, y1); v(a0, y0); v(a1, y1); v(a1, y0);
    };
    strip(0, L, half - 0.009, half);
    strip(0, L, -half, -half + 0.009);
    strip(L - 0.013 * r, L, -half, half);
    // Kertiğin dibi (kısa iki kiriş) ve içindeki iki kol
    const c = i * step;
    for (const s of [-1, 1]) {
      b.box([0, 0.906 * r, zh - 0.012 * r], [0.088 * r, 0.0055 * r, 0.004 * r], c + s * 0.098, line);
      b.box([0, 0.842 * r, zh - 0.07 * r], [0.0045 * r, 0.062 * r, 0.02 * r], c + s * 0.066, { ...line, color: mul(METAL, 0.24) });
    }
  }
  interior(b, r, detail, { r0: 0.925, r1: 0.76, z0: 0.43, z1: 3.1, burner: true, tone: 0.16 });
}

/** MiG-17F: gövdenin eğik kesilmiş kenarının içinde ince bir çember, arkasında on iki dar, neredeyse kara yaprak. */
function vk1f(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.vk1f;
  const line = { color: mul(BROWNED, 0.4), glow: 0.16, shine: 0.3 };
  b.rev([[0, 0.995 * r], [0.34 * r, 0.97 * r]], seg, (z) => ({ color: mul(SOOT, 0.3 * Math.exp((-z / r) * 1.9)), glow: 0.05, shine: 0 }), true);
  b.rev([[0.33 * r, 0.975 * r], [0.331 * r, 0.93 * r]], seg, () => ({ color: mul(SOOT, 0.16), glow: 0.05, shine: 0 }), true);
  if (detail) b.rev([[0.12 * r, 0.985 * r], [0.121 * r, 0.955 * r]], seg, () => line);
  const step = (Math.PI * 2) / g.n;
  const half = (step / 2) * 0.955;
  for (let i = 0; i < g.n; i++) {
    b.petal(i * step, g, half, r, (t, inner) => (inner ? { color: mul(SOOT, 0.5), glow: 0.75, shine: 0.05 } : { color: mul(mixc(SOOT, BROWNED, 0.2), (0.12 + 0.05 * t) * jitter(i)), glow: 0.14, shine: 0.03 }), detail ? 3 : 1, 0);
    // Yaprakların arasından görünen ince kollar
    if (detail) b.box([0, 0.885 * r, (g.zh - 0.17) * r], [0.006 * r, 0.03 * r, 0.13 * r], (i + 0.5) * step, { ...line, color: mul(METAL, 0.1) });
  }
  interior(b, r, detail, { r0: 0.94, r1: 0.76, z0: 0.31, z1: 3.1, burner: true, tone: 0.16 });
}

/** MiG-21: gövde kenarının içinde kara boşluk, iki ince soluk çember, geride yirmi dört kısa kara yaprak. */
function r11(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.r11;
  const line = { color: mul(BROWNED, 0.3), glow: 0.2, shine: 0.2 };
  b.rev([[0, 0.995 * r], [0.37 * r, 0.975 * r]], seg, (z) => ({ color: mul(SOOT, 0.26 * Math.exp((-z / r) * 2.2)), glow: 0.08, shine: 0 }), true);
  b.rev([[0.36 * r, 0.98 * r], [0.361 * r, 0.9 * r]], seg, () => ({ color: mul(SOOT, 0.12), glow: 0.1, shine: 0 }), true);
  if (detail) {
    b.rev([[0.1 * r, 0.992 * r], [0.101 * r, 0.968 * r]], seg, () => line);
    b.rev([[0.23 * r, 0.955 * r], [0.231 * r, 0.922 * r]], seg, () => ({ ...line, color: mul(BROWNED, 0.42) }));
  }
  const step = (Math.PI * 2) / g.n;
  const half = (step / 2) * 0.97;
  for (let i = 0; i < g.n; i++) b.petal(i * step, g, half, r, (t, inner) => (inner ? { color: mul(SOOT, 0.45), glow: 0.8, shine: 0.05 } : { color: mul(mixc(SOOT, BROWNED, 0.15), (0.1 + 0.04 * t) * jitter(i)), glow: 0.16, shine: 0.02 }), detail ? 2 : 1, 0);
  interior(b, r, detail, { r0: 0.915, r1: 0.78, z0: 0.35, z1: 3.3, burner: true, tone: 0.14 });
}

/** Su-7B: gövde halkasının içinde kara basamak, ondan içeri daralan levhalar (biri açık biri koyu), ortası kara. */
function al7(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.al7;
  const line = { color: mul(METAL, 0.42), glow: 0.3, shine: 0.35 };
  b.rev([[-0.08 * r, r], [0.17 * r, 0.985 * r]], seg, () => ({ color: mul(SOOT, 0.34), glow: 0.1, shine: 0.02 }), true);
  b.rev([[0.165 * r, 0.99 * r], [0.17 * r, 0.9 * r]], seg, () => ({ color: mul(SOOT, 0.42), glow: 0.14, shine: 0.05 }), true);
  if (detail) b.rev([[0.02 * r, 0.997 * r], [0.021 * r, 0.982 * r]], seg, () => ({ ...line, color: mul(BROWNED, 0.3) }));
  const step = (Math.PI * 2) / g.n;
  for (let i = 0; i < g.n; i++) {
    const lit = i % 2 === 0;
    b.petal(i * step, g, (step / 2) * (lit ? 0.96 : 1.02), r, (t, inner) => {
      if (inner) return { color: mul(SOOT, (lit ? 0.4 : 0.14) * jitter(i)), glow: 0.8, shine: lit ? 0.1 : 0.01 };
      return { color: mul(mixc(SOOT, METAL, lit ? 0.3 : 0), (lit ? 0.13 + 0.05 * t : 0.05) * jitter(i)), glow: 0.3, shine: lit ? 0.14 : 0.01 };
    }, detail ? 2 : 1, lit ? 2 : 0);
    // Açık levhaların menteşesindeki ince parlak çerçeveli toka
    if (detail && lit) {
      const at = (a: number, o: number) => g.rh - ((g.rh - 0.72) * a) / g.len + o;
      for (const a of [0.012, 0.115]) b.box([0, at(a, 0.007) * r, (g.zh - a) * r], [0.042 * r, 0.0045 * r, 0.0045 * r], i * step, line);
      for (const k of [-1, 1]) b.box([k * 0.04 * r, at(0.064, 0.009) * r, (g.zh - 0.064) * r], [0.004 * r, 0.006 * r, 0.052 * r], i * step, line);
    }
  }
  // Levhaların menteşesinden derindeki boruya: arada gövdenin içi görünmesin
  b.rev([[(g.zh + 0.002) * r, (g.rh - 0.004) * r], [0.4 * r, 0.85 * r], [0.73 * r, 0.762 * r]], seg, () => ({ color: mul(SOOT, 0.12), glow: 0.8, shine: 0.04 }), true);
  interior(b, r, detail, { r0: 0.76, r1: 0.7, z0: 0.72, z1: 3, burner: true, tone: 0.12 });
}

/** Javelin: uzun, kara boru; derinde kısa yapraklar ve alev tutucu. Yapraklar açılıp kapanırken ağızdan zor seçilir. */
function saph(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.saph;
  b.rev([[0, r], [0.35 * r, 0.985 * r], [0.97 * r, 0.965 * r]], seg, (z) => ({ color: mul(SOOT, 0.34 * Math.exp((-z / r) * 2.1)), glow: 0.3, shine: 0.03 }), true);
  b.rev([[0.96 * r, 0.97 * r], [0.961 * r, 0.92 * r]], seg, () => ({ color: mul(METAL, 0.1), glow: 0.35, shine: 0.1 }), true);
  const step = (Math.PI * 2) / g.n;
  for (let i = 0; i < g.n; i++) b.petal(i * step, g, (step / 2) * 0.96, r, (_, inner) => (inner ? { color: mul(SOOT, 0.4), glow: 0.8, shine: 0.05 } : { color: mul(SOOT, 0.16 * jitter(i)), glow: 0.3, shine: 0.03 }), 1, 0);
  interior(b, r, detail, { r0: 0.945, r1: 0.78, z0: 0.96, z1: 3.6, burner: true, tone: 0.14 });
}

/** Lightning: çelik halkanın içinde dar yapraklar; yaprakların arkasında karanlık boru. */
function avonr(b: Builder, r: number, detail: number): void {
  const seg = detail ? 48 : 20;
  const g = RINGS.avonr;
  const line = { color: mul(METAL, 0.3), glow: 0.25, shine: 0.35 };
  b.rev([[0, 0.995 * r], [0.33 * r, 0.97 * r]], seg, (z) => ({ color: mul(mixc(SOOT, METAL, 0.12), 0.5 * Math.exp((-z / r) * 2.4)), glow: 0.15, shine: 0.08 }), true);
  b.rev([[0.32 * r, 0.975 * r], [0.321 * r, 0.92 * r]], seg, () => ({ color: mul(SOOT, 0.16), glow: 0.1, shine: 0 }), true);
  if (detail) b.rev([[0.14 * r, 0.985 * r], [0.141 * r, 0.955 * r]], seg, () => line);
  const step = (Math.PI * 2) / g.n;
  for (let i = 0; i < g.n; i++) {
    b.petal(i * step, g, (step / 2) * 0.965, r, (t, inner) => (inner ? { color: mul(SOOT, 0.5), glow: 0.8, shine: 0.05 } : { color: mul(mixc(SOOT, STEEL, 0.25), (0.16 + 0.12 * t) * jitter(i)), glow: 0.2, shine: 0.12 }), detail ? 2 : 1, detail ? 2 : 0);
  }
  interior(b, r, detail, { r0: 0.935, r1: 0.76, z0: 0.31, z1: 3.1, burner: true, tone: 0.15 });
}

/** T-2 ve F-1: koyu halkanın dibinde sekiz düz levha; ağız sekizgen. */
function tf40(b: Builder, r: number, detail: number): void {
  const seg = detail ? 40 : 16;
  const g = RINGS.tf40;
  b.rev([[0, 0.995 * r], [0.36 * r, 0.96 * r]], seg, (z) => ({ color: mul(mixc(SOOT, METAL, 0.18), 0.55 * Math.exp((-z / r) * 2)), glow: 0.2, shine: 0.1 }), true);
  b.rev([[0.35 * r, 0.965 * r], [0.351 * r, 0.9 * r]], seg, () => ({ color: mul(SOOT, 0.2), glow: 0.2, shine: 0 }), true);
  if (detail) b.rev([[0.17 * r, 0.985 * r], [0.172 * r, 0.945 * r]], seg, () => ({ color: mul(METAL, 0.22), glow: 0.25, shine: 0.25 }));
  const step = (Math.PI * 2) / g.n;
  for (let i = 0; i < g.n; i++) b.petal((i + 0.5) * step, g, (step / 2) * 0.985, r, (t, inner) => (inner ? { color: mul(SOOT, 0.5), glow: 0.8, shine: 0.05 } : { color: mul(mixc(SOOT, STEEL, 0.3), (0.2 + 0.14 * t) * jitter(i)), glow: 0.3, shine: 0.14 }), detail ? 2 : 1, detail ? 2 : 0);
  interior(b, r, detail, { r0: 0.92, r1: 0.74, z0: 0.35, z1: 2.9, burner: true, tone: 0.15 });
}

function build(kind: NozzleDef['kind'], r: number, detail: number): Builder {
  const b = new Builder();
  const seg = detail ? 48 : 20;
  if (kind === 'saph' || kind === 'avonr' || kind === 'tf40') {
    (kind === 'saph' ? saph : kind === 'avonr' ? avonr : tf40)(b, r, detail);
    return b;
  }
  if (kind === 'tube') {
    // Uzun kuyruk borusu: ağız dudağa kadar gelir, içi kara; derinde borunun ek yerinin soluk halkası
    b.rev([[0, r], [0.35 * r, 0.985 * r], [0.9 * r, 0.965 * r]], seg, (z) => ({ color: mul(SOOT, 0.34 * Math.exp((-z / r) * 2.2)), glow: 0.5, shine: 0.04 }), true);
    b.rev([[0.9 * r, 0.965 * r], [0.94 * r, 0.862 * r], [2.1 * r, 0.82 * r], [2.101 * r, 0.01]], seg, () => ({ color: mul(SOOT, 0.1), glow: 0.8, shine: 0 }), true);
    if (detail) b.rev([[0.925 * r, 0.868 * r], [0.94 * r, 0.85 * r]], seg, () => ({ color: mul(METAL, 0.12), glow: 0.4, shine: 0.12 }), true);
    return b;
  }
  if (kind === 'pipe') {
    // Boru ağzı gövde dudağının biraz içinde: ince metal halka, arada karanlık boşluk
    b.rev([[0.0, 0.985 * r], [0.16 * r, 0.985 * r], [0.17 * r, 0.9 * r]], seg, () => ({ color: mul(SOOT, 0.5), glow: 0, shine: 0 }), true);
    b.rev([[0.02 * r, 0.93 * r], [0.2 * r, 0.93 * r]], seg, () => ({ color: mixc(METAL, STRAW, 0.6), glow: 0.1, shine: 0.6 }));
    b.rev([[0.02 * r, 0.93 * r], [0.021 * r, 0.9 * r]], seg, () => ({ color: mixc(METAL, BLUED, 0.4), glow: 0.1, shine: 0.6 }));
    interior(b, r, detail, { r0: 0.9, r1: 0.8, z0: 0.02, z1: 2.1, burner: false });
    return b;
  }
  if (kind === 'rd9') {
    rd9(b, r, detail);
    return b;
  }
  if (kind === 'vk1f') {
    vk1f(b, r, detail);
    return b;
  }
  if (kind === 'r11') {
    r11(b, r, detail);
    return b;
  }
  if (kind === 'al7') {
    al7(b, r, detail);
    return b;
  }
  const g = RINGS[kind];
  const A = kind !== 'j57n';
  const J79 = kind === 'j79';
  const half = (Math.PI / g.n) * (A ? 0.988 : 0.972);
  for (let i = 0; i < g.n; i++) {
    const th = (i / g.n) * Math.PI * 2;
    const j = jitter(i);
    const blue = ((i * 31) % 11) / 11;
    b.petal(th, g, half, r, (t, inner) => {
      if (inner) return { color: mul(mixc(INNER, SOOT, 0.35 + 0.4 * t), 0.9 * j), glow: 0.75, shine: 0.12 };
      // Dış sac: ısıda kararmış çelik; kimi yaprak kahveye, kimi maviye çalar, menteşenin dibi ve ucu daha koyu
      const heat = mixc(mixc(BROWNED, STEEL, 0.05 + 0.6 * blue), BLUED, 0.25 * Math.max(0, t - 0.5));
      const edge = (0.82 + 0.18 * Math.min(1, t / 0.12)) * (1 - 0.22 * Math.max(0, (t - 0.8) / 0.2));
      // F-8'inki iki halkanın gölgesinde: menteşede neredeyse kara, uca doğru biraz açılır
      if (J79) return { color: mul(mixc(heat, SOOT, 0.25), 0.5 * j * edge), glow: 0.06, shine: 0.42 };
      return A ? { color: mul(heat, 1.2 * j * edge), glow: 0.05, shine: 0.55 } : { color: mul(heat, (0.1 + 0.22 * t * t) * j), glow: 0.3, shine: 0.12 };
    }, detail ? 5 : 1, detail ? (A && !J79 ? 1 : 2) : 0, A && !J79 ? 0 : i % 2 ? 1 : -1);
    if (!detail) continue;
    // Yaprakların arasını kapatan iç contalar (lüle açılınca aralıklarda görünür)
    b.petal(th + Math.PI / g.n, { ...g, rh: g.rh - g.thick * 0.9, thick: 0.012, len: g.len * (A ? 0.9 : 0.97), bulge: 0, notch: 0 }, half * 0.42, r,
      () => ({ color: mul(SOOT, 1.1), glow: 0.6, shine: 0.1 }), 1, 0);
  }
  if (A) {
    // Menteşe halkası: dudakla yaprakların arasındaki koyu aralık ve borunun ağzı
    b.rev([[0.03 * r, 1.0 * r], [0.05 * r, 0.915 * r]], seg, () => ({ color: mul(SOOT, 0.6), glow: 0.1, shine: 0 }), true);
    // Borunun ağzı yaprakların iç sacının dışında biraz geriye taşar: menteşede ince kara çizgi kalmaz
    interior(b, r, detail, { r0: 0.912, r1: 0.74, z0: -0.01, z1: 2.7, burner: true });
    // J79: yaprakları iten kollar deliğin içinde halka gibi dizilir (arkadan bakınca karanlıkta parlayan 24 çift)
    if (J79 && detail) {
      for (let i = 0; i < g.n; i++) {
        for (const s of [-1, 1]) {
          b.box([0, 0.874 * r, 0.25 * r], [0.01 * r, 0.036 * r, 0.13 * r], ((i + 0.5) / g.n) * Math.PI * 2 + s * 0.045, { color: mul(METAL, 0.36), glow: 0.35, shine: 0.45 });
        }
      }
    }
  } else {
    // Gövde halkasıyla ikinci halkanın arası: karanlık ejektör boşluğu; ikinci halkanın ince parlak dudağı. Sade gövdenin
    // halkası az köşeli: düz kenarları içeri girdiği için boşluk onda biraz dar
    const wall = detail ? 0.985 : 0.945;
    b.rev([[0.0, wall * r], [1.1 * r, (wall - 0.025) * r]], seg, (z) => ({ color: mul(SOOT, 0.55 * Math.exp((-z / r) * 1.6)), glow: 0.03, shine: 0 }), true);
    b.rev([[1.1 * r, 0.97 * r], [1.101 * r, 0.75 * r]], seg, () => ({ color: mul(SOOT, 0.1), glow: 0, shine: 0 }), true);
    const lip = { color: mul(METAL, 0.62), glow: 0.08, shine: 0.6 };
    b.rev([[0.2 * r, 0.845 * r], [0.95 * r, 0.845 * r]], seg, (z) => ({ ...lip, color: mul(METAL, 0.5 * Math.exp((-z / r) * 1.4)) }));
    b.rev([[0.2 * r, 0.845 * r], [0.201 * r, 0.8 * r]], seg, () => lip);
    b.rev([[0.2 * r, 0.8 * r], [0.46 * r, 0.8 * r]], seg, () => ({ color: mul(INNER, 0.6), glow: 0.2, shine: 0.1 }), true);
    // Yaprakları iten çubuklar: halkanın içinde ikişer ikişer, sekiz yerde
    if (detail) {
      for (let i = 0; i < 8; i++) {
        for (const s of [-1, 1]) {
          b.box([0, 0.752 * r, 0.33 * r], [0.007 * r, 0.036 * r, 0.09 * r], ((i + 0.5) / 8) * Math.PI * 2 + s * 0.035, { color: mul(METAL, 0.32), glow: 0.2, shine: 0.3 });
        }
      }
    }
    // Sade modelde boru yaprakların dışından başlar: köşe sayıları farklı, birbirinin içinden çıkan sivri uçlar olmasın
    interior(b, r, detail, { r0: detail ? 0.775 : 0.795, r1: 0.7, z0: detail ? 0.4 : 0.45, z1: 2.9, burner: true });
  }
  return b;
}

/** Üçgenlerin sarımını köşe normaline uydur (çift yüzlü malzemede ters sarımlı üçgen ters aydınlanır). Yapraklar kapalı hâlde ölçülür. */
function fixWinding(b: Builder, kind: NozzleDef['kind']): Builder {
  const phi = plain(kind) ? 0 : petalAngles(kind)[0];
  const s = pose(b, phi);
  const swap = (l: number[], w: number, i: number, j: number) => {
    for (let k = 0; k < w; k++) [l[i * w + k], l[j * w + k]] = [l[j * w + k], l[i * w + k]];
  };
  for (let i = 0; i < b.pos.length / 3; i += 3) {
    const p = (k: number) => new THREE.Vector3(s.pos[(i + k) * 3], s.pos[(i + k) * 3 + 1], s.pos[(i + k) * 3 + 2]);
    const n = p(1).sub(p(0)).cross(p(2).sub(p(0)));
    if (n.x * s.nor[i * 3] + n.y * s.nor[i * 3 + 1] + n.z * s.nor[i * 3 + 2] >= 0) continue;
    swap(b.pos, 3, i + 1, i + 2);
    swap(b.nor, 3, i + 1, i + 2);
    swap(b.col, 3, i + 1, i + 2);
    swap(b.nz, 4, i + 1, i + 2);
    swap(b.ph, 2, i + 1, i + 2);
  }
  return b;
}

/** Yaprakları phi eğiminde (radyan, içe) model eksenine çevirir: gölgelendiricideki dönüşün aynısı. */
function pose(b: Builder, phi: number): { pos: number[]; nor: number[] } {
  const cs = Math.cos(phi);
  const sn = Math.sin(phi);
  const pos: number[] = [];
  const nor: number[] = [];
  for (let i = 0; i < b.pos.length / 3; i++) {
    const th = b.nz[i * 4];
    let [x, y, z] = [b.pos[i * 3], b.pos[i * 3 + 1], b.pos[i * 3 + 2]];
    let [nx, ny, nz] = [b.nor[i * 3], b.nor[i * 3 + 1], b.nor[i * 3 + 2]];
    if (th > -9) {
      const rad = (b.ph[i * 2] + x * cs - z * sn) / Math.cos(y);
      const ax = z * cs + x * sn;
      const nr = nx * cs - nz * sn;
      const na = nz * cs + nx * sn;
      const nt = ny;
      const a = th + y;
      z = b.ph[i * 2 + 1] - ax;
      x = Math.sin(a) * rad;
      y = Math.cos(a) * rad;
      nx = Math.sin(th) * nr + Math.cos(th) * nt;
      ny = Math.cos(th) * nr - Math.sin(th) * nt;
      nz = -na;
    }
    pos.push(x, y, z);
    nor.push(nx, ny, nz);
  }
  return { pos, nor };
}

const geoCache = new Map<string, THREE.BufferGeometry>();

const liveKey = (kind: NozzleDef['kind'], r: number, detail: number): string => `${kind}|${r.toFixed(3)}|${detail}`;

function liveGeo(kind: NozzleDef['kind'], r: number, detail: number): THREE.BufferGeometry {
  const key = liveKey(kind, r, detail);
  let live = geoCache.get(key);
  if (!live) {
    const b = fixWinding(build(kind, r, detail), kind);
    live = new THREE.BufferGeometry();
    live.setAttribute('position', new THREE.Float32BufferAttribute(b.pos, 3));
    live.setAttribute('normal', new THREE.Float32BufferAttribute(b.nor, 3));
    live.setAttribute('color', new THREE.Float32BufferAttribute(b.col, 3));
    live.setAttribute('nz', new THREE.Float32BufferAttribute(b.nz, 4));
    live.setAttribute('ph', new THREE.Float32BufferAttribute(b.ph, 2));
    // Yaprak köşeleri menteşe ekseninde yazılı: sınır küresi elle
    live.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, r), r * 3.4);
    geoCache.set(key, live);
  }
  return live;
}

/** Lülelerin hareketli geometrileri, anahtarlarıyla (models.ts packModel: işçide kurulur, sayfaya gider; burada kalmaz). Düz boruda boş. */
export function takeNozzles(defs: readonly NozzleDef[], detail: number): [string, THREE.BufferGeometry][] {
  if (defs.every((d) => plain(d.kind))) return [];
  const out = new Map(defs.map((d): [string, THREE.BufferGeometry] => [liveKey(d.kind, d.r, detail), liveGeo(d.kind, d.r, detail)]));
  for (const k of out.keys()) geoCache.delete(k);
  return [...out];
}

/** takeNozzles'ın verdikleri sayfadaki önbelleğe. */
export function giveNozzles(list: [string, THREE.BufferGeometry][]): void {
  for (const [k, g] of list) if (!geoCache.has(k)) geoCache.set(k, g);
}

/** Yaprağın eğimi (radyan, içe): kapalı ve açık. */
function petalAngles(kind: RingKind): [number, number] {
  const g = RINGS[kind];
  return [Math.asin((g.rh - g.closed) / g.len), Math.asin((g.rh - g.open) / g.len)];
}

/** Lülenin görünen açıklığı: art yakıcının açtığı (open) ya da motor rölantideyken kendi açıklığı (idle); gaz verilince kapanır. */
function openNow(kind: RingKind, open: number, spool: number): number {
  const k = Math.min(1, Math.max(0, (spool - 0.62) / 0.3));
  return Math.max(open, (RINGS[kind].idle ?? 0) * (1 - k * k * (3 - 2 * k)));
}

/**
 * Lülenin duran hâli (park eden uçak, uzak ve Düşük görünüş, hangar ve ansiklopedi resimleri): yapraklar motor dururkenki yerinde, köşeler model
 * ekseninde. Renk köşede, metal parlaklığı nzw'de (models.ts küçük parça malzemesinin dk.y'si).
 */
export function staticNozzle(d: NozzleDef, detail: number): { pos: number[]; nor: number[]; col: number[]; shine: number[] } {
  const b = fixWinding(build(d.kind, d.r, detail), d.kind);
  let phi = 0;
  if (!plain(d.kind)) {
    const [shut, wide] = petalAngles(d.kind);
    phi = shut + (wide - shut) * (RINGS[d.kind].idle ?? 0);
  }
  const s = pose(b, phi);
  return {
    pos: s.pos.map((v, i) => v + d.p[i % 3]), nor: s.nor, col: b.col,
    shine: Array.from({ length: b.pos.length / 3 }, (_, i) => b.nz[i * 4 + 3]),
  };
}

// ---------------------------------------------------------------- lülenin malzemesi

interface MetalU {
  /** Alevin lülenin içine vurduğu ışık: zayıfken, güçlüyken. */
  uHot: THREE.IUniform<THREE.Vector3[]>;
  /** x açıklık, y alevin içerideki ışığı, z yaprakların ısı parlaması, w türbinin kuru güçteki soluk ışığı. */
  uN: THREE.IUniform<THREE.Vector4>;
  uPhi: THREE.IUniform<THREE.Vector2>;
  uTime: THREE.IUniform<number>;
}

function metalMaterial(u: MetalU): THREE.MeshPhongMaterial {
  const m = new THREE.MeshPhongMaterial({ vertexColors: true, specular: 0x8a8680, shininess: 34, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', /* glsl */ `#include <common>
        attribute vec4 nz;
        attribute vec2 ph;
        uniform vec4 uN;
        uniform vec2 uPhi;
        varying vec4 vNz;
        varying vec3 vLoc;`)
      .replace('#include <beginnormal_vertex>', /* glsl */ `#include <beginnormal_vertex>
        float nPhi = mix( uPhi.x, uPhi.y, uN.x );
        vec2 nCs = vec2( cos( nPhi ), sin( nPhi ) );
        if ( nz.x > -9.0 ) {
          float nr = normal.x * nCs.x - normal.z * nCs.y;
          float na = normal.z * nCs.x + normal.x * nCs.y;
          vec2 e = vec2( sin( nz.x ), cos( nz.x ) );
          objectNormal = vec3( e * nr + vec2( e.y, - e.x ) * normal.y, - na );
        }`)
      .replace('#include <begin_vertex>', /* glsl */ `#include <begin_vertex>
        if ( nz.x > -9.0 ) {
          // Yaprak menteşesinden döner; eni açıyla ölçülür: yarıçap küçülünce daralır, halka hep kapalı kalır (düz yüzlü)
          float pr = ( ph.x + position.x * nCs.x - position.z * nCs.y ) / cos( position.y );
          float pa = nz.x + position.y;
          transformed = vec3( sin( pa ) * pr, cos( pa ) * pr, ph.y - position.z * nCs.x - position.x * nCs.y );
        }
        vNz = nz;
        vLoc = transformed;`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', /* glsl */ `#include <common>
        ${ATMO_PARS}
        uniform vec4 uN;
        uniform float uTime;
        uniform vec3 uHot[ 2 ];
        varying vec4 vNz;
        varying vec3 vLoc;`)
      .replace('#include <color_fragment>', /* glsl */ `#include <color_fragment>
        float nIn = clamp( ( vNz.z - 0.45 ) * 4.0, 0.0, 1.0 ) * step( vNz.x, -9.0 );
        // Gömleğin soğutma delikleri: sıra sıra nokta (yalnız yakında; uzakta sönüp düz renge döner)
        vec2 hq = vec2( atan( vLoc.x, vLoc.y ) * 15.28, vLoc.z * 26.0 );
        hq.x += 0.5 * mod( floor( hq.y ), 2.0 );
        vec2 hf = fract( hq ) - 0.5;
        float hw = max( fwidth( hq.x ), fwidth( hq.y ) );
        float hole = ( 1.0 - smoothstep( 0.13, 0.2 + hw, length( hf ) ) ) * ( 1.0 - smoothstep( 0.25, 0.7, hw ) ) * nIn;
        diffuseColor.rgb *= 1.0 - 0.75 * hole;
        // Yaprakların dış sacında ısı ve is çizgileri: yaprak boyunca uzanan ince ton farkları (uzakta söner)
        if ( vNz.x > -9.0 ) {
          float sa = atan( vLoc.x, vLoc.y ) * 24.0;
          float s0 = fract( sin( floor( sa ) * 12.9898 ) * 43758.5453 ), s1 = fract( sin( floor( sa + 1.0 ) * 12.9898 ) * 43758.5453 );
          float sk = mix( s0, s1, smoothstep( 0.0, 1.0, fract( sa ) ) ) - 0.5;
          float sb = atan( vLoc.x, vLoc.y ) * 71.0;
          sk += 0.5 * ( mix( fract( sin( floor( sb ) * 78.233 ) * 43758.5453 ), fract( sin( floor( sb + 1.0 ) * 78.233 ) * 43758.5453 ), fract( sb ) ) - 0.5 );
          diffuseColor.rgb *= 1.0 + sk * ( 0.2 + 0.25 * vNz.y ) * ( 1.0 - smoothstep( 0.4, 1.0, fwidth( sa ) ) );
        }`)
      .replace('#include <opaque_fragment>', /* glsl */ `
        vec3 nN = normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
        vec3 nV = normalize( ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz );
        vec3 nR = reflect( nV, nN );
        // Yerin yansıması ufkun rengiyle söner (gece sabit renk, alttaki yaprakları sarı parlatıyordu)
        vec3 nEnv = mix( atmoSky( normalize( vec3( nR.x, abs( nR.y ) + 0.05, nR.z ) ) ), atmoSky( normalize( vec3( nR.x, 0.06, nR.z ) ) ) * vec3( 0.19, 0.18, 0.135 ), smoothstep( 0.05, -0.35, nR.y ) );
        outgoingLight = mix( outgoingLight, diffuseColor.rgb * nEnv * 2.1, vNz.w * 0.62 );
        // Alevin içerideki ışığı: derinde sarı-beyaz, ağza doğru turuncu (plazmada krem ve pembe); ince titreme
        float nG = uN.y * vNz.z * ( 0.92 + 0.08 * sin( uTime * 71.0 + vLoc.z * 9.0 ) );
        vec3 nHot = mix( uHot[ 0 ], uHot[ 1 ], clamp( nG * 0.5 - 0.1, 0.0, 1.0 ) );
        outgoingLight += nHot * nG * ( 1.0 - 0.6 * hole ) * ( 0.7 + 0.5 * clamp( vLoc.z, 0.0, 1.0 ) );
        // Uzun yakışta kızaran yapraklar; kuru güçte türbinin soluk kızıllığı
        outgoingLight += vec3( 0.5, 0.09, 0.012 ) * uN.z * smoothstep( 0.25, 1.0, vNz.y ) * step( -9.0, vNz.x );
        outgoingLight += vec3( 0.5, 0.12, 0.02 ) * uN.w * vNz.z * vNz.z * 0.35 * smoothstep( 0.25, 1.1, vLoc.z );
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'jetNozzle';
  return m;
}

// ---------------------------------------------------------------- alev

let noise: THREE.Data3DTexture | null = null;
/** Döşenebilen 32³ gürültü: kırmızıda iri, yeşilde ince lekeler (türbülans; dış yüklerin boyasındaki kir ve ton farkı da bunu okur). */
export function noiseTexture(): THREE.Data3DTexture {
  if (noise) return noise;
  const N = 32;
  let seed = 4177;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const lattice = (n: number) => Float32Array.from({ length: n * n * n }, rnd);
  const sample = (l: Float32Array, n: number, x: number, y: number, z: number) => {
    const s = (t: number) => t * t * (3 - 2 * t);
    const [ix, iy, iz] = [Math.floor(x), Math.floor(y), Math.floor(z)];
    const [fx, fy, fz] = [s(x - ix), s(y - iy), s(z - iz)];
    const g = (a: number, b: number, c: number) => l[((((c % n) + n) % n) * n + (((b % n) + n) % n)) * n + (((a % n) + n) % n)];
    const m = (a: number, b: number, k: number) => a + (b - a) * k;
    return m(
      m(m(g(ix, iy, iz), g(ix + 1, iy, iz), fx), m(g(ix, iy + 1, iz), g(ix + 1, iy + 1, iz), fx), fy),
      m(m(g(ix, iy, iz + 1), g(ix + 1, iy, iz + 1), fx), m(g(ix, iy + 1, iz + 1), g(ix + 1, iy + 1, iz + 1), fx), fy), fz);
  };
  const a = lattice(4);
  const b = lattice(8);
  const c = lattice(16);
  const data = new Uint8Array(N * N * N * 4);
  for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const at = (l: Float32Array, n: number) => sample(l, n, (x / N) * n, (y / N) * n, (z / N) * n);
    const lo = at(a, 4) * 0.6 + at(b, 8) * 0.4;
    const hi = at(b, 8) * 0.45 + at(c, 16) * 0.55;
    const i = ((z * N + y) * N + x) * 4;
    data[i] = Math.round(255 * Math.min(1, Math.max(0, (lo - 0.5) * 1.7 + 0.5)));
    data[i + 1] = Math.round(255 * Math.min(1, Math.max(0, (hi - 0.5) * 1.7 + 0.5)));
    data[i + 3] = 255;
  }
  noise = new THREE.Data3DTexture(data, N, N, N);
  noise.format = THREE.RGBAFormat;
  noise.minFilter = THREE.LinearFilter;
  noise.magFilter = THREE.LinearFilter;
  noise.wrapS = noise.wrapT = noise.wrapR = THREE.RepeatWrapping;
  noise.needsUpdate = true;
  return noise;
}

interface FlameU {
  uNoise: THREE.IUniform<THREE.Texture>;
  /** x alev 0–1, y boy (r), z hücre boyu (r), w zaman. */
  uA: THREE.IUniform<THREE.Vector4>;
  /** x çıkış düzlemi (r, arkaya −), y çıkış yarıçapı (r), z parlaklık, w gece. */
  uB: THREE.IUniform<THREE.Vector4>;
  /** x öndeki bulutun geçirdiği pay, y gazın yoğunluğu (tutuşurken ve sönerken seyrek). */
  uV: THREE.IUniform<THREE.Vector2>;
  /** Adım sayısı (ekrandaki boya göre). */
  uSteps: THREE.IUniform<number>;
  uSeed: THREE.IUniform<number>;
  uCamL: THREE.IUniform<THREE.Vector3>;
  /** 1: plazma sütunu (FlameLook.plasma). */
  uPl: THREE.IUniform<number>;
  /** Tipin görünüşü: elmasın parlaklığı, hücre başına sönmesi, boru payı, çizgi payı; akkor özün boyu ve elmasın eni; beş renk (FlameLook). */
  uLk: THREE.IUniform<THREE.Vector4>;
  uCore: THREE.IUniform<THREE.Vector2>;
  uFc: THREE.IUniform<THREE.Vector3[]>;
}

/** Kılıfın en geniş yarıçapı, borunun içindeki ucu, art yakıcı ve roket alevinde arkaya uzanışı (r). */
const HULL_R = 1.45;
const HULL_IN = 1.25;
const HULL_JET = 19;
const HULL_ROCKET = 14;

const FLAME_GLSL = /* glsl */ `
  uniform highp sampler3D uNoise;
  uniform vec4 uA;
  uniform vec4 uB;
  uniform vec2 uV;
  uniform float uSteps;
  uniform float uSeed;
  uniform vec3 uCamL;
  uniform vec4 uLk;
  uniform vec2 uCore;
  uniform float uPl;
  uniform vec3 uFc[ 5 ];
  varying vec3 vP;
  /*
   * Alevin bir noktası (r cinsinden; z ileri). Dönen: rgb parlayan gazın rengi, a yoğunluğu (birim yolda örttüğü pay);
   * add: örtmeden eklenen ışık (şok elmasları, mavi örtü, hale).
   */
  vec4 flameAt( vec3 p, out vec3 add ) {
    add = vec3( 0.0 );
    float s = uB.x - p.z;
    float rho = length( p.xy );
    float Re = uB.y;
    #ifdef ROCKET
      if ( s < 0.0 ) return vec4( 0.0 );
    #endif
    if ( s < 0.0 ) {
      // Borunun içi (yalnız ağızdan bakınca): alev tutucudan ağza dolan gaz
      float w = smoothstep( Re, Re * 0.3, rho );
      #ifdef ROCKET
        return vec4( vec3( 1.0, 0.4, 0.08 ), w * 0.2 );
      #else
        // Karanlıkta ağız akkor bir disk; gündüz alev tutucu seçilir
        return vec4( mix( vec3( 1.0, 0.4, 0.08 ), uFc[ 2 ] * ( 1.0 - 0.72 * uPl * uB.w ), max( uPl, 0.75 * uB.w ) ), w * ( 0.2 + 0.7 * uB.w + 0.25 * uPl * ( 1.0 - uB.w ) ) );
      #endif
    }
    float u = s / uA.y;
    if ( u >= 1.0 ) return vec4( 0.0 );
    // Türbülans: akış yönünde uzamış, hızla geriye akan lekeler
    vec3 q = vec3( p.xy * 0.46 + uSeed, s * 0.12 - uA.w * 7.0 );
    vec2 n = texture( uNoise, q ).rg - 0.5;
    float n2 = texture( uNoise, q * vec3( 2.3, 2.3, 2.0 ) + vec3( 0.37, 0.11, 0.0 ) ).g - 0.5;
    // Şok hücreleri: sınır her hücrede şişip daralır, arkaya doğru söner
    float ph = s / uA.z;
    float ci = floor( ph );
    float f = ph - ci;
    #ifdef ROCKET
      float damp = exp( - ci * 0.27 ) * ( 1.0 - smoothstep( 0.45, 0.85, u ) );
    #else
      float damp = exp( - ci * uLk.y ) * ( 1.0 - smoothstep( 0.5, 0.9, u ) );
    #endif
    float Rj = Re * ( 1.0 + 0.1 * sin( 3.14159 * f ) * damp );
    // Zarf: ağızda dolu; ucu sivrilmez, karışarak seyrelir
    #ifdef ROCKET
      // Katı yakıtlı motor: küçük ağızdan çıkan gaz hemen genişler; beyaz-sarı, neredeyse örtücü, ucu yırtık
      float env = Re * ( 1.0 + 2.3 * smoothstep( 0.0, 0.32, u ) ) * pow( 1.0 - u, 0.5 );
      float e = rho / max( env, 0.02 );
      float en = e + ( n.x * 1.1 + n2 * 0.9 ) * mix( 0.12, 0.95, u );
      float core = exp( - 2.6 * e * e ) * ( 1.0 - smoothstep( 0.1, 0.95, u ) );
      float bd = smoothstep( 1.0, 0.35, en ) * smoothstep( 1.0, 0.7, u );
      vec3 rc = mix( vec3( 1.0, 0.2, 0.025 ), vec3( 1.15, 0.52, 0.12 ), smoothstep( 1.0, 0.3, en ) );
      rc = mix( rc, vec3( 1.7, 1.35, 0.85 ), core );
      add += vec3( 1.0, 0.5, 0.18 ) * exp( - max( 0.0, e - 0.6 ) * 3.0 ) * smoothstep( 1.0, 0.4, u ) * ( 0.05 + 0.12 * uB.w ) + vec3( 1.2, 0.85, 0.45 ) * core * 0.5;
      return vec4( rc * ( 1.0 + 0.7 * n2 ), bd * mix( 3.4, 1.1, u ) );
    #else
    if ( uPl > 0.5 ) {
      // Plazma sütunu: içi düz ve saydam, kenarı ince parlak bir kabuk, ağızda akkor kubbe. Türbülans yalnız kenarı dalgalandırır ve ucu yırtar
      float wav = n.x * 0.6 + n2 * 0.8;
      float taper = mix( 1.0, 0.6, smoothstep( 0.05, 1.0, u ) );
      float Rc = Re * taper * ( 1.0 + 0.05 * sin( 3.14159 * f ) * exp( - ci * 0.2 ) );
      float e = rho / Rc + wav * mix( 0.07, 0.44, u );
      float tail = 1.0 - smoothstep( 0.42, 1.0, u + n.x * 0.3 * u );
      float fill = smoothstep( 1.0, 0.84, e );
      float skin = smoothstep( 1.02, 0.95, e ) * smoothstep( 0.76, 0.93, e );
      // Akış boyunca çok ince iplikler
      float fil = texture( uNoise, vec3( p.xy * 0.42 + uSeed, s * 0.022 - uA.w * 2.0 ) ).g - 0.5;
      // Ağızdaki kubbe (şok diski): dışbükey, kenarı parlak bir yay
      float dl = length( vec2( rho / ( Re * 1.02 ), s / ( Re * 1.35 ) ) );
      float dome = smoothstep( 1.0, 0.72, dl );
      float arc = exp( - pow( ( dl - 0.97 ) / 0.07, 2.0 ) ) * smoothstep( 1.05, 0.7, rho / Re );
      float cool = exp( - s * 0.62 );
      vec3 col = mix( uFc[ 1 ], uFc[ 3 ], smoothstep( 0.25, 0.9, u ) );
      col = mix( col, mix( uFc[ 0 ], uFc[ 3 ] * 1.5, smoothstep( 0.3, 0.95, u ) ), skin );
      col = mix( col, uFc[ 2 ], max( dome, 0.5 * cool ) );
      // Gece sönük: kırmızı kanal doyunca pembe turuncuya kayıyordu (kaynak görsellerin renkleri ölçülerek)
      col *= ( 1.0 + 0.55 * fil ) * mix( 1.0, 0.34 + 0.14 * skin, uB.w );
      // Kılıfın eflatun parıltısı, kubbenin yayı ve hücrelerin eksendeki hafif aydınlığı örtmeden eklenir
      float cellLit = exp( - pow( ( f - 0.5 ) / 0.22, 2.0 ) ) * smoothstep( 0.75, 0.1, rho / Rc ) * exp( - ci * 0.17 ) * smoothstep( 0.03, 0.12, u );
      add += uFc[ 4 ] * ( 0.5 * skin * ( 0.35 + 0.65 * exp( - s * 0.22 ) ) + 0.12 * exp( - max( 0.0, e - 0.9 ) * 6.0 ) * step( 0.9, e ) ) * tail * mix( 0.1, 0.035, uB.w );
      add += uFc[ 2 ] * arc * mix( 0.1, 0.24, uB.w );
      add += ( uFc[ 1 ] + vec3( 0.12, 0.1, 0.12 ) ) * cellLit * tail * mix( 0.03, 0.006, uB.w );
      // Soluk halkalar: şokların eksende birleştiği yerde gaz yeniden parlar, araları hafif koyu (uLk.x; MiG-19 ve MiG-17'de yok)
      float gem = max( 0.0, uLk.x - 0.06 );
      float hx = ( f - 0.52 + 0.05 * wav ) / 0.2;
      float hal = exp( - hx * hx ) * smoothstep( 0.98, 0.35, rho / Rc ) * exp( - ci * uLk.y ) * smoothstep( 0.03, 0.12, u );
      col *= 1.0 - gem * 1.7 * ( 1.0 - hal ) * smoothstep( 0.04, 0.16, u ) * ( 1.0 - 0.8 * skin );
      add += uFc[ 4 ] * hal * tail * gem * mix( 0.55, 0.5, uB.w );
      return vec4( col, ( fill * 0.62 + skin * 0.8 + dome * 0.9 ) * tail * mix( 1.15, 0.85, u ) * mix( 0.72, 1.6, uB.w ) );
    }
    float env = Rj * ( 1.0 + 0.12 * smoothstep( 0.0, 0.3, u ) ) * pow( 1.0 - u, 0.32 );
    float e = rho / max( env, 0.02 );
    float en = e + ( n.x * 0.9 + n2 * 0.55 ) * mix( 0.1, 0.62, u );
    float body = smoothstep( 1.0, mix( 0.45, - 0.1, u ), en ) * smoothstep( 1.0, 0.5, u );
    // Halka alev tutucudan çıkan gaz kenarda daha parlak yanar: ağızdan sonra alev çubuk değil boru
    float ring = mix( 1.0, 0.4 + 1.1 * smoothstep( 0.1, 0.7, e ), uLk.z * smoothstep( 0.03, 0.26, u ) );
    // Ağızda bütün kesit akkor, arkaya doğru yalnız öz; kenar ve kuyruk koyu
    float hot = mix( 1.0, exp( - 2.2 * e * e ), smoothstep( 0.0, 0.2, u ) ) * ( 1.0 - smoothstep( 0.02, uCore.x, u + n.x * 0.12 ) );
    vec3 col = mix( uFc[ 0 ], uFc[ 1 ], smoothstep( 1.0, 0.3, en ) );
    col = mix( mix( col, uFc[ 3 ], smoothstep( 0.3, 0.95, u ) ), uFc[ 2 ], hot );
    // Akış boyunca uzanan ince parlak çizgiler (alev tutucunun kolları ve püskürtücüler): jet düz bir renk değil
    float n3 = texture( uNoise, vec3( p.xy * 0.28 + uSeed, s * 0.03 - uA.w * 2.0 ) ).g - 0.5;
    float line = max( 0.0, 1.0 + 2.8 * n3 * uLk.w * smoothstep( 0.0, 0.2, u ) );
    col *= ( 1.0 + 0.8 * n2 * ( 0.3 + 0.8 * u ) ) * mix( 1.0, line, 0.55 );
    float dens = body * ring * line * mix( 1.35, 0.4, sqrt( u ) );
    // Elmaslar: şoklar eksende birleşince (Mach diski) gaz yeniden tutuşur; öne kısa, arkaya doğru sivrilen iki uçlu koni, kenarı belirgin
    float x = f - 0.56;
    float dm = 1.0 - ( x < 0.0 ? - x / 0.3 : x / 0.44 ) - rho / ( Rj * uCore.y );
    float dia = ( 0.5 * smoothstep( 0.0, 0.3, dm + n2 * 0.1 ) + 0.75 * smoothstep( 0.2, 0.95, dm ) ) * damp;
    // J79 (gemW 1'in üstünde): elmas değil, kesiti dolduran geniş kuşak; kenarı yumuşak, içi çizgili
    float bx = x + 0.1 * e * e + n2 * 0.12;
    float band = smoothstep( 1.0, 1.25, uCore.y );
    dia = mix( dia, exp( - bx * bx * mix( 11.0, 26.0, uB.w ) ) * smoothstep( 1.12, 0.35, e ) * ( 0.75 + 0.5 * n.y ) * damp, band );
    // Dudaktan eksene inen, eksenden dudağa dönen ince şok yüzeyleri (kenara doğru söner: çaprazdan balon çeperi gibi duruyordu)
    float ln = f < 0.6 ? 1.0 - f / 0.6 : ( f - 0.6 ) / 0.4;
    float sh = ( e - ln * 0.88 ) / 0.075;
    float shock = exp( - sh * sh ) * damp * smoothstep( 0.92, 0.25, e );
    // Gündüz kuşaklar tek parça alevin içinde hafif parlaklıklar: gece kadar ayrık olunca alev ayrı ayrı toplara benziyordu
    add += uLk.x * uFc[ 4 ] * ( dia * mix( mix( 0.26, 0.13, band ), 0.5, uB.w ) + 0.8 * shock * mix( 0.07, 0.2, uB.w ) );
    dens *= 1.0 + 0.55 * band * ( 1.0 - uB.w );
    // Karışım katmanı ağza yakın yerde mavi-mor yanar
    float vx = rho / Rj;
    add += vec3( 0.05, 0.06, 0.62 ) * smoothstep( 0.72, 0.98, vx ) * smoothstep( 1.16, 1.0, vx ) * exp( - s * 0.75 ) * ( 0.03 + 0.04 * uB.w ) * ( 0.25 + 0.45 * uLk.z );
    // Çevresindeki ince hale (gece belirgin)
    add += uFc[ 0 ] * exp( - max( 0.0, e - 0.7 ) * 5.0 ) * smoothstep( 1.0, 0.5, u ) * ( 0.004 + 0.03 * uB.w );
    return vec4( col, dens );
    #endif
  }
  // Örtmeden eklenen ışık (çıktı tonlamadan sonra toplanır) ve alevin arkasını örten payı
  vec3 flAdd;
  float flO;
  // Gazın yoğunluğundan ışıyan ve örten paylar: alev ışıktır, duman değil; ışıdığından az örter
  #ifdef ROCKET
    const float FL_E = 1.0;
    const float FL_O = 0.85;
  #else
    // Gündüz ince, kızıl bir perde (arkası görünür; ağızda ~%50, kuyrukta ~%10 örter), gece ışıyan alev. Gece daha çok örter: karlı
    // gecenin mavisi alevin rengine karışıp turuncuyu pembe-beyaza çeviriyordu
    #define FL_E mix( 0.42, 0.95, uB.w )
    #define FL_O mix( 0.38, 0.62 + 0.4 * uPl, uB.w )
  #endif
  vec4 flameMarch() {
    vec3 ro = vP;
    vec3 rd = normalize( vP - uCamL );
    // Çıkış: kılıfın silindiri, arka ucu ve borunun içi
    float a = dot( rd.xy, rd.xy );
    float b = dot( ro.xy, rd.xy );
    float c = dot( ro.xy, ro.xy ) - ${(HULL_R * HULL_R).toFixed(4)};
    float tR = a > 1e-6 ? ( - b + sqrt( max( b * b - a * c, 0.0 ) ) ) / a : 1e3;
    float zEnd = uB.x - uA.y;
    float tZ = rd.z > 1e-5 ? ( ${HULL_IN.toFixed(2)} - ro.z ) / rd.z : rd.z < -1e-5 ? ( zEnd - ro.z ) / rd.z : 1e3;
    float t0 = 0.0;
    float t1 = clamp( min( tR, tZ ), 0.0, uA.y + 3.0 );
    // Ağız düzlemi: içerisi yalnız ağızdan görünür; önden gelen ışın lülenin sacını delip geçemez
    float tp = abs( rd.z ) > 1e-5 ? ( uB.x - ro.z ) / rd.z : -1.0;
    float rp = length( ro.xy + rd.xy * tp );
    if ( ro.z > uB.x ) {
      if ( rd.z > -1e-5 || rp < uB.y * 1.04 ) discard;
      t0 = max( tp, 0.0 );
    } else if ( rd.z > 0.0 && tp > 0.0 && rp > uB.y * 0.97 ) {
      t1 = min( t1, tp );
    }
    float len = max( t1 - t0, 0.0 );
    float N = min( uSteps * ( 1.0 + abs( rd.z ) ), max( 6.0, ceil( len / 0.1 ) ) );
    float dt = len / N;
    float j = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) + uA.w * 7.13 );
    vec3 acc = vec3( 0.0 );
    flAdd = vec3( 0.0 );
    float T = 1.0;
    float back = 0.0;
    float t = t0 + dt * j;
    // Boyuna bakınca yol uzar: içerideki alev tutucu görünsün diye gaz o yönde daha saydam
    float thin = mix( 1.0, 0.3, rd.z * rd.z );
    for ( int i = 0; i < 80; i ++ ) {
      if ( float( i ) >= N ) break;
      vec3 add;
      vec4 e = flameAt( ro + rd * t, add );
      float tau = e.a * uV.y * thin * dt;
      float da = 1.0 - exp( - tau * FL_E );
      back += tau * FL_O;
      acc += T * e.rgb * da;
      flAdd += T * add * thin * dt;
      T *= 1.0 - da;
      t += dt;
    }
    flAdd *= uB.z;
    flO = 1.0 - exp( - back );
    float A = 1.0 - T;
    return vec4( acc * uB.z / max( A, 1e-4 ), A );
  }
`;

function flamePatch(u: FlameU, twin: boolean, rocket: boolean): (s: { uniforms: Record<string, THREE.IUniform>; vertexShader: string; fragmentShader: string }) => void {
  return (shader) => {
    linkAtmosphere(shader);
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${rocket ? '#define ROCKET\n' : ''}${FLAME_GLSL}`)
      .replace('#include <color_fragment>', /* glsl */ `
        vec4 fl = flameMarch();
        if ( fl.a + flAdd.r + flAdd.b < 0.004 ) discard;
        diffuseColor = ${twin ? 'vec4( ( fl.rgb * fl.a + flAdd ) * uV.x, 1.0 )' : 'fl'};`);
    if (twin) return;
    shader.fragmentShader = shader.fragmentShader
      // Gazın rengi örtücülüğüyle çarpılır, elmasların ışığı üstüne eklenir (ikisi de tonlamadan ve sRGB'den sonra); sis ikisini de söndürür
      .replace('#include <premultiplied_alpha_fragment>', '')
      .replace('#include <fog_fragment>', /* glsl */ `
        vec4 flA = vec4( flAdd, 1.0 );
        #if defined( TONE_MAPPING )
          flA.rgb = toneMapping( flA.rgb );
        #endif
        gl_FragColor = vec4( gl_FragColor.rgb * gl_FragColor.a + linearToOutputTexel( flA ).rgb, flO ) * uV.x;
        #ifdef USE_FOG
          float fogDist = length( vFogRel );
          vec3 fogDir = vFogRel / max( fogDist, 1e-3 );
          float fogFactor = max( atmoFogAmount( cameraPosition.y, fogDir, fogDist ), smoothstep( fogNear, fogFar, fogDist ) );
          gl_FragColor *= 1.0 - fogFactor;
        #endif`);
  };
}

/** Alevin kılıfı (r cinsinden): ağızda borunun içinde, arkada max'a uzanan kapalı yüzey. z = 0 çıkış düzlemi. */
const hullGeo = new Map<number, THREE.BufferGeometry>();
function hull(max: number): THREE.BufferGeometry {
  const have = hullGeo.get(max);
  if (have) return have;
  const seg = 20;
  // [arkaya uzaklık (r; sonuncular boyun oranı), yarıçap]: gölgelendirici kılıfın silindirinden (HULL_R) çıkışı kendisi bulur
  const rings: [number, number][] = [[-HULL_IN, 0.62], [0, 0.92], [0.3, 1.2], [1.0, HULL_R], [max * 0.57, HULL_R], [max, 0.9]];
  const pos: number[] = [];
  const k = 1 / Math.cos(Math.PI / seg);
  const at = (i: number, j: number) => {
    const a = (j / seg) * Math.PI * 2;
    pos.push(Math.sin(a) * rings[i][1] * k, Math.cos(a) * rings[i][1] * k, -rings[i][0]);
  };
  for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < seg; j++) {
    at(i, j); at(i + 1, j + 1); at(i + 1, j);
    at(i, j); at(i, j + 1); at(i + 1, j + 1);
  }
  // Uçlar
  for (let j = 0; j < seg; j++) {
    const n = rings.length - 1;
    pos.push(0, 0, -rings[n][0]);
    at(n, j); at(n, j + 1);
    pos.push(0, 0, -rings[0][0]);
    at(0, j + 1); at(0, j);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  hullGeo.set(max, g);
  return g;
}

const _cam = new THREE.Vector3();
const _inv = new THREE.Matrix4();

export interface JetState {
  /** Alev 0–1; boy, hücre boyu, çıkış düzlemi ve yarıçapı r cinsinden. */
  flame: number;
  len: number;
  cell: number;
  exitZ: number;
  exitR: number;
  gain: number;
  night: number;
  time: number;
  steps: number;
  bloom: boolean;
  /** Öndeki bulutun geçirdiği pay ve gazın yoğunluğu (yoksa 1). */
  veil: number;
  dens?: number;
}

/** Tek alev: kılıf ağı, parlama ikizi ve değişkenleri. Art yakıcı (look) ve füzenin katı yakıtlı motoru ('rocket') aynı gölgelendiriciyi paylaşır. */
export class FlameJet {
  readonly mesh: THREE.Mesh;
  private readonly twin: THREE.Mesh;
  private readonly u: FlameU;

  constructor(r: number, seed: number, look: FlameLook | 'rocket') {
    const rocket = look === 'rocket';
    const lk = rocket ? LOOKS.j57a : look;
    const u: FlameU = {
      uNoise: { value: noiseTexture() }, uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector4() }, uV: { value: new THREE.Vector2(1, 1) }, uSteps: { value: 24 },
      uSeed: { value: seed }, uCamL: { value: new THREE.Vector3() },
      uLk: { value: new THREE.Vector4(lk.gem, lk.damp, lk.tube, lk.streak) }, uCore: { value: new THREE.Vector2(lk.core, lk.gemW) }, uPl: { value: !rocket && lk.plasma ? 1 : 0 }, uFc: { value: lk.colors.map((c) => new THREE.Vector3(...c)) },
    };
    this.u = u;
    const key = rocket ? 'rocketFlame' : 'jetFlame';
    const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true });
    mat.onBeforeCompile = flamePatch(u, false, rocket);
    mat.customProgramCacheKey = () => key;
    const geo = hull(rocket ? HULL_ROCKET : HULL_JET);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.scale.setScalar(r);
    mesh.frustumCulled = false;
    mesh.visible = false;
    // Bulutlardan sonra (clouds.ts: en çok 2,5), ateş ve dumandan önce; öndeki bulutu perde (uV.x) hesaba katar
    mesh.renderOrder = 2.6;
    const twin = new THREE.Mesh(geo, glowTwinMaterial({}, flamePatch(u, true, rocket), key));
    twin.frustumCulled = false;
    twin.visible = false;
    twin.renderOrder = 2.62;
    mesh.add(twin);
    this.mesh = mesh;
    this.twin = twin;
    // Kameranın alev eksenindeki yeri (ışının başı)
    const setCam = (_r: unknown, _s: unknown, camera: THREE.Camera) => {
      _inv.copy(mesh.matrixWorld).invert();
      u.uCamL.value.copy(_cam.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(_inv));
    };
    mesh.onBeforeRender = setCam;
    twin.onBeforeRender = setCam;
  }

  hide(): void {
    this.mesh.visible = false;
  }

  set(s: JetState): void {
    this.mesh.visible = true;
    this.twin.visible = s.bloom;
    this.u.uA.value.set(s.flame, s.len, s.cell, s.time);
    this.u.uB.value.set(s.exitZ, s.exitR, s.gain, s.night);
    this.u.uV.value.set(s.veil, s.dens ?? 1);
    this.u.uSteps.value = s.steps;
  }

  dispose(): void {
    (this.mesh.material as THREE.Material).dispose();
    (this.twin.material as THREE.Material).dispose();
  }
}

/** Lülenin içindeki ışığın iki rengi; tipin kendi rengi yoksa turuncudan sarıya. */
const hotOf = (hot: FlameLook['hot']): THREE.IUniform<THREE.Vector3[]> => ({ value: (hot ?? ([[1, 0.17, 0.018], [1.25, 0.7, 0.2]] as const)).map((c) => new THREE.Vector3(...c)) });

/** Önceden derlenecekler (gameRenderer.ts prepareJets): görünmeyen bir lüle, art yakıcı alevi ve füze motorunun alevi. */
export function warmFlames(): THREE.Object3D[] {
  const u: MetalU = { uN: { value: new THREE.Vector4() }, uPhi: { value: new THREE.Vector2() }, uTime: { value: 0 }, uHot: hotOf(undefined) };
  return [warmMesh(metalMaterial(u), 'tek'), new FlameJet(1, 0, LOOKS.j57a).mesh, new FlameJet(1, 0, 'rocket').mesh];
}

const _at = new THREE.Vector3();

/** Bir uçağın lüleleri ve alevleri. group modelin köküne takılır. */
export class NozzleRig {
  readonly group = new THREE.Group();
  /** Lülenin metali (uçak ekranda küçükken gizlenir; alev kalır). */
  readonly metals: THREE.Mesh[] = [];
  /** Alevin o anki ışığı (yere vuran parıltı için, burnerGlow.ts): lülenin yeri ve alevin boyu (m, model), parlaklık 0–1; rose: plazma sütunu. */
  readonly light: { at: readonly [number, number, number]; len: number; k: number; rose: boolean } = { at: [0, 0, 0], len: 0, k: 0, rose: false };
  private readonly metalU: MetalU;
  private readonly parts: { def: NozzleDef; metal: THREE.Mesh; jet: FlameJet | null }[] = [];
  /** Yaprakların ısınması (yavaş kızarır, yavaş soğur). */
  private heat = 0;
  private last = 0;

  /** Alevin ışığı kuyruğa vursun diye lülelerin hemen arkası (dünya konumu, güç; en çok iki). root: uçağın kökü. */
  lightTail(out: THREE.Vector4[], root: THREE.Object3D, night: number): void {
    const s = root.scale.x;
    const w = 2.6 * this.light.k * THREE.MathUtils.smoothstep(night, 0.05, 0.75) * s * s;
    out.forEach((o, i) => {
      const d = this.parts[i]?.def;
      if (!d) return void (o.w = 0);
      _at.set(d.p[0], d.p[1], d.p[2] - d.r * 0.9).multiplyScalar(s).applyQuaternion(root.quaternion).add(root.position);
      o.set(_at.x, _at.y, _at.z, w);
    });
  }

  constructor(defs: readonly NozzleDef[], detail: number) {
    const ab = defs.find((d) => !plain(d.kind));
    const phi = ab && !plain(ab.kind) ? petalAngles(ab.kind) : [0, 0];
    const hot = ab && !plain(ab.kind) ? LOOKS[ab.kind].hot : undefined;
    this.metalU = { uN: { value: new THREE.Vector4() }, uPhi: { value: new THREE.Vector2(phi[0], phi[1]) }, uTime: { value: 0 }, uHot: hotOf(hot) };
    const mat = metalMaterial(this.metalU);
    defs.forEach((def, i) => {
      const metal = new THREE.Mesh(liveGeo(def.kind, def.r, detail), mat);
      metal.position.set(...def.p);
      this.group.add(metal);
      this.metals.push(metal);
      let jet: FlameJet | null = null;
      if (!plain(def.kind)) {
        jet = new FlameJet(def.r, i * 0.37 + 0.11, LOOKS[def.kind]);
        jet.mesh.position.copy(metal.position);
        this.group.add(jet.mesh);
      }
      this.parts.push({ def, metal, jet });
    });
  }

  /** Her kare. px: uçağın ekrandaki yarıçapı (adım sayısı ve metalin görünmesi buna göre); steps: kalitenin en çok adımı. */
  update(s: NozzleState, px: number, steps: number, bloom: boolean): void {
    const dt = Math.min(0.25, Math.max(0, s.time - this.last));
    this.last = s.time;
    this.heat += (s.flame - this.heat) * (1 - Math.exp(-dt / (s.flame > this.heat ? 5 : 3)));
    // İnce titreme: alev hiçbir an sabit değil
    const t = s.time;
    const flick = 1 + 0.035 * Math.sin(t * 47) + 0.03 * Math.sin(t * 83 + 1.7) + 0.02 * Math.sin(t * 131 + 0.6);
    // Tutuşma ve sönme yumuşak: soluk ve kısa başlar, iki saniyede uzayıp parlar. Eskiden ilk anda parlayıp sönüyordu, patlama gibiydi
    // (2026-12-26). Ses de aynı eğriyi izler (audio/engines.ts)
    const fl = s.flame * s.flame * (3 - 2 * s.flame);
    const ab = this.parts.find((p) => !plain(p.def.kind))?.def.kind;
    const open = ab && !plain(ab) ? openNow(ab, s.open, s.spool) : s.open;
    this.metalU.uN.value.set(open, fl * flick * (0.85 + 0.75 * s.night), this.heat * (0.35 + 0.65 * s.night), Math.max(0, s.spool - 0.55) * (0.03 + 1.2 * s.night));
    // Gölgelendiricide saat 500 sn'de başa sarar: gürültü tam sayıda kaymış olur, dikiş görünmez (büyük sayıda kayan nokta titrerdi)
    const ts = t % 500;
    this.metalU.uTime.value = ts;
    // Basınç oranı: yerde ~2,2; hızla ve irtifayla büyür. Hücre boyu ≈ 1,2 · çap · √(Mj² − 1)
    const npr = 2.1 * (1 + 0.2 * s.mach * s.mach) ** 3.2 / Math.max(0.35, s.sigma ** 0.12);
    const mj2 = Math.max(0.12, 5 * (npr ** 0.2857 - 1) - 1);
    this.light.k = 0;
    for (const p of this.parts) {
      if (!p.jet || plain(p.def.kind)) continue;
      if (s.flame <= 0.015) {
        p.jet.hide();
        continue;
      }
      const ex = flameExit(p.def.kind, open);
      const lk = LOOKS[p.def.kind];
      const cell = lk.cell * Math.min(3.4, Math.max(1.15, 1.22 * 2 * ex.r * Math.sqrt(mj2)));
      // Tutuşurken alev ağızdan arkaya büyür
      const grow = 0.14 + 0.86 * fl ** 0.8;
      const len = Math.min(HULL_JET - 0.9, (lk.len + 2.4 * Math.min(1.5, s.mach) + 1.8 * (1 - s.sigma)) * (1 + lk.dusk * s.night) * grow) * (1 + 0.03 * Math.sin(t * 29) + 0.02 * Math.sin(t * 61 + 2));
      this.light.at = p.def.p;
      this.light.len = len * p.def.r;
      this.light.k = fl * flick * (s.veil ?? 1);
      this.light.rose = !!lk.plasma;
      p.jet.set({
        flame: s.flame, len, cell, exitZ: ex.z, exitR: ex.r, gain: flick * (0.25 + 0.75 * fl) * (1 + 0.45 * s.night), night: s.night,
        veil: s.veil ?? 1, dens: 0.15 + 0.85 * fl,
        time: ts, steps: Math.max(6, Math.min(steps, px * 0.45)), bloom,
      });
    }
  }

  dispose(): void {
    for (const p of this.parts) {
      (p.metal.material as THREE.Material).dispose();
      p.jet?.dispose();
    }
  }
}
