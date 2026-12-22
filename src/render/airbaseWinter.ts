// Kış haritasında hava üssü (2026-12-12, erken erişim; kullanıcı: "ufak bir panayır havası verecek süslemeler", "karların
// toplanmış olduğu yerleri iyi ayarla, her yerde aynı seviyede olmaz"). Panayırın kendisi winterFair.ts'te.
// - Küreme: pist, taksi yolları ve bağlantıların kenarında küremenin yığdığı setler; yüksekliği ve eni boyunca değişir, pistin
//   batısında (rüzgârın geldiği yan, kar oradan yürür) yüksek. Yol ağızları, apron ve park yerleri açık, pist başlarında yok
//   (uçaklar alçaktan geçer). Apron köşelerinde ve kavşaklarda kümeler, yanlarında iki kar küreyen kamyon. Setler levhaların
//   (pist omzu, taksi yolu, çevre yolu, bağlantılar, apron, T2 sahası) kenarına oturur (snowBank y0; 2026-12-18): levhalar araziden
//   ~1 m yüksek, eskiden araziden yükselen set levhanın üstüne ancak çıkıyor, uzaktan görünmüyordu.
// - Süsler: hangar kemerinin kenarında ve T2'nin alnında ampuller, kapı kirişinde iri çelenk ve üstünde büyük kapı çelengi;
//   hangarların arasında flamalı ampul dizileri; karargâhta, koğuşlarda ve evlerde saçak ampulleri; giriş yolunun üstünde
//   ışık dizileri, kapıda şeker çubuğu takı; projektör direklerinde kırmızı-beyaz bant ve fiyonk.
// Yerler structures.ts'teki üs yerleşimine göre (yapı ekseninde): oradaki yol ya da hangar değişirse burası da değişir.
// Bedel: setler (~13,4 km) ve 19 küme Yüksek ~41 bin, Orta ~24 bin, Düşük ~9 bin üçgen (snowPile.ts BANK, snowHeap; boyuna adım
// aşağıda); süsler ~15 bin (kendi ağlarında ve lamba takımında: üs yıkılınca gizlenir; structures.ts decorParts).

import { SURF, type ArchBatch, type RawParts } from './arch';
import { BOX } from './props';
import { snowBank, snowDetail, snowHeap } from './snowPile';
import { BULB, OCT, Paint, bare, bow, cane, eaveLights, festoon, garlands, star, wreath, type FestiveSink, type V3 } from './winterDecor';
import { cityParts as P } from './cityModels';
import type { LampSet } from './lamps';
import { vehicleTarget } from './airfieldVehicles';

type Rng = () => number;

/** Küreme setleri ve kümeler (yapı ekseninde; b.build'den önce ham parçalara). coarse: Düşük kalite. */
export function airbaseBanks(raw: RawParts, seed: number): void {
  // Boyuna adım kaliteye göre (Düşük 14, Orta 8, Yüksek 6 m; kesit sırası da: snowPile.ts BANK)
  const step = [14, 8, 6][snowDetail()];
  let k = 0;
  /**
   * Levhanın q sabit kenarında a'dan b'ye set (y0: levhanın üstü, m; set onun üstünden h yükselir); gaps: açık kalan aralıklar; out:
   * levhanın dışı, yatık yüzün baktığı yan (+1 / −1). alongX: kenar x boyunca.
   */
  const line = (q: number, a: number, b: number, gaps: [number, number][], h: number, w: number, out: number, y0: number, alongX = false): void => {
    let from = a;
    const run = (to: number): void => {
      const L = to - from;
      if (L < 14) return;
      const n = Math.max(1, Math.round(L / 70));
      const pts: [number, number][] = [];
      // Etek levhanın kenarında düz; küremenin izi dış yüzde yılanır (snowBank)
      for (let i = 0; i <= n; i++) {
        const t = from + (L * i) / n;
        pts.push(alongX ? [t, q] : [q, t]);
      }
      snowBank(raw, pts, h, w, seed + k * 13, step, 0.22, alongX ? out < 0 : out > 0, y0);
      k++;
    };
    for (const [g0, g1] of gaps.slice().sort((p, r) => p[0] - r[0])) {
      run(g0);
      from = Math.max(from, g1);
    }
    run(b);
  };
  const hole = (z: number, r: number): [number, number] => [z - r, z + r];
  // Pist (asfalt omuz ±38, üstü 1,05 m): batıda yüksek, doğuda alçak; üç bağlantının ağzı açık
  line(-38, -1080, 1080, [-800, 0, 800].map((z) => hole(z, 15)), 1.9, 8.8, -1, 1.05);
  line(38, -1080, 1080, [], 1.35, 7.4, 1, 1.05);
  // Paralel taksi yolu (x −161…−139, üstü 1 m): doğusunda bağlantılar, batısında apron, park yerleri ve tesis hangarlarının yolu açık
  line(-139, -1150, 1150, [-800, 0, 800].map((z) => hole(z, 16)), 0.85, 5.6, 1, 1);
  line(-161, -1150, 1150, [hole(0, 328), hole(-560, 10), hole(-700, 10), hole(980, 10), hole(1110, 10), hole(-620, 13), hole(630, 13)], 1.1, 6.2, -1, 1);
  // Doğudaki çevre yolu (x 84…100, üstü 0,95 m): dağıtma platformları ve çadır hangarların önü açık
  line(84, -1150, 1150, [], 0.8, 5.2, -1, 0.95);
  line(100, -1150, 1150, [hole(0, 64), ...[-900, -600, -300, 300, 600, 900].map((z) => hole(z, 9))], 0.95, 5.6, 1, 0.95);
  // Bağlantılar (z ±11, üstü 0,95 m)
  for (const z of [-800, 0, 800]) for (const s of [-1, 1]) line(z + s * 11, -130, -49, [], 0.7, 4.8, s, 0.95, true);
  // Apronun iki ucu (z ±320; güneyde hangar arkası yolun ağzı açık) ve T2 sahasının güney kenarı (z 1176); ikisinin de üstü 0,9 m
  line(-320, -372, -172, [], 1.25, 6.6, -1, 0.9, true);
  line(320, -376, -172, [[-368, -352]], 1.4, 7, 1, 0.9, true);
  line(1176, -372, -170, [], 1.0, 6, -1, 0.9, true);
  // Kümeler: küremenin karı ittiği köşeler (apronun iki ucu, hangarların yanı, T2 önü, çadırların önü)
  const heaps: [number, number, number, number][] = [
    [-388, -336, 8, 3.1], [-374, -331, 5, 1.7], [-384, 338, 9, 3.5], [-172, 339, 6.5, 2.3], [-171, -338, 7.5, 2.8], [-181, -344, 5, 1.6],
    [-392, -150, 7, 2.5], [-393, 152, 8, 2.9], [-389, 163, 4.5, 1.4], [-382, 1238, 6.5, 2.3], [-128, 1248, 6, 2.0], [105, 69, 5.5, 2.0], [106, -70, 6.5, 2.4],
    [-128, 24, 4.6, 1.5], [-52, -26, 4.2, 1.3], [-128, 823, 5, 1.7], [-128, -777, 4.8, 1.6], [-243, 772, 5, 1.7], [-366, 640, 4.4, 1.4],
  ];
  heaps.forEach(([x, z, r, h], i) => snowHeap(raw, x, z, r, h, seed + i * 7, 0.32));
}

/** Kar küreyen kamyon: burnunda eğik sarı bıçak. (x, z), ry yönü, y zemin kotu. Orta ve Yüksek'te Blender modeli (kureme). */
function plough(b0: ArchBatch, r: Rng, x: number, z: number, ry: number, y: number): void {
  const b = vehicleTarget(b0, 'kureme', x, y, z, ry);
  P.truck(b, r, x, z, ry, y);
  const p = new Paint();
  p.at(x, y, z, ry);
  // Bıçak: içbükey iki sıra, sağa 25° dönük
  const c = Math.cos(0.42);
  const s = Math.sin(0.42);
  const q = (u: number, v: number, d: number): V3 => [u * c + d * s, v, 3.9 + d * c - u * s];
  for (const [v0, d0, v1, d1, col] of [[0.05, 0.35, 0.55, 0, 0xd8a02a], [0.55, 0, 1.25, 0.28, 0xe0aa30]]) {
    p.quad(q(-1.9, v0, d0), q(1.9, v0, d0), q(1.9, v1, d1), q(-1.9, v1, d1), col, true);
  }
  for (const u of [-0.7, 0.7]) p.rope([u, 0.6, 2.7], [u * c, 0.6, 3.8], 0.16, 0x3a3d3a);
  // Tepe lambası
  p.add(OCT, 0.16, 0.2, 0.16, 0, 2.45, 0.9, 0xf08a1c);
  p.flush(b, bare(SURF.metal));
}

/** Kemer hangarın ön yüzü: kenar boyunca ampuller, kapı kirişinde iri çelenk, üstünde büyük kapı çelengi. */
export function hangarDecor(b: ArchBatch, lamps: LampSet | null, ex: number, cz: number, h: number): void {
  const HW = 26;
  const OPEN = 18;
  const doorH = 0.92 * h * Math.sqrt(1 - (OPEN / HW) ** 2);
  const at = (t: number): V3 => [ex + 0.5, Math.sin(t) * (h - 0.15), cz + Math.cos(t) * (HW - 0.2)];
  const n = 11;
  const arc: number[][] = [];
  for (let i = 0; i < n; i++) arc.push([...at(Math.PI * (0.05 + (0.9 * i) / n)), ...at(Math.PI * (0.05 + (0.9 * (i + 1)) / n))]);
  garlands(b, { eaves: arc, rakes: [], doors: [] }, 3);
  eaveLights(b, lamps, { eaves: arc, rakes: [], doors: [] }, () => 0.5, 1.5, 2.6);
  const p = new Paint();
  for (let i = 0; i <= 22; i++) {
    const q = at(Math.PI * (0.05 + (0.9 * i) / 22));
    p.add(OCT, 0.4, 0.46, 0.46, ex + 0.95, q[1] - 0.5, q[2], BULB[i % 4]);
  }
  star(p, ex + 0.7, h + 1.5, cz, 2.1, Math.PI / 2);
  lamps?.lamp(ex + 1.2, h + 1.5, cz, 0xffe6a0, 0.6, 1.5);
  p.flush(b, bare(SURF.plain));
  garlands(b, { eaves: [[ex + 1.0, doorH + 0.9, cz - OPEN, ex + 1.0, doorH + 0.9, cz + OPEN]], rakes: [], doors: [] }, 3);
  wreath(b, ex + 0.55, doorH + 1.5 + (h - doorH - 1.5) * 0.46, cz, Math.PI / 2, ((h - doorH - 1.5) * 0.4) / 0.46);
}

/** T2 hangarın alnı (kapısı −z'ye bakar, alın z): iki eğik kenarda ve yan saçaklarda ampul, ortada çelenk. */
function t2Decor(b: ArchBatch, lamps: LampSet | null, cx: number, r: Rng): void {
  const z = 1244.4;
  const H = 8.6;
  const W = 17.4;
  eaveLights(b, lamps, {
    eaves: [[cx - W, H, z, cx, H + 3.6, z], [cx, H + 3.6, z, cx + W, H, z], [cx - W, H - 0.1, z + 2, cx - W, H - 0.1, 1291], [cx + W, H - 0.1, z + 2, cx + W, H - 0.1, 1291]],
    rakes: [], doors: [],
  }, r, 1.5, 2.4);
  garlands(b, { eaves: [[cx - 14, H - 0.2, z - 0.4, cx + 14, H - 0.2, z - 0.4]], rakes: [], doors: [] }, 2.4);
  wreath(b, cx, H + 1.5, z - 0.1, Math.PI, 3.2);
}

/**
 * Üssün süsleri. hangars: kemer hangarların [ön yüz x, z, yükseklik]'i; camp: yaşam bölgesinin saçakları (model kurulurken
 * toplanır, cityModels setFestiveSink). lamps null: gece ışığı yok (Düşük kalite).
 */
export function airbaseDecor(b: ArchBatch, lamps: LampSet | null, r: Rng, hangars: number[][], camp: FestiveSink): void {
  for (const [ex, cz, h] of hangars) hangarDecor(b, lamps, ex, cz, h);
  for (const x of [-345, -280]) t2Decor(b, lamps, x, r);

  // Hangarların arasında, apronun batı kenarında: şeker çubuğu direkler ve flamalı ampul dizileri
  const p = new Paint();
  for (const [a, e] of [[-268, -34], [34, 268]]) {
    const n = 9;
    let prev: V3 | null = null;
    for (let i = 0; i <= n; i++) {
      const z = a + ((e - a) * i) / n;
      cane(p, -378, z, 6.4, 0.17, 0.7, Math.PI / 2);
      const q: V3 = [-377.3, 6.2, z];
      if (prev) festoon(p, lamps, prev, q, 1.5, 9, 9, 1.15, i % 2 ? 1.8 : 0);
      prev = q;
    }
  }
  // Giriş yolunun (x = −360) üstünde karşılıklı direkler arasında ışık dizileri
  for (let i = 0; i < 7; i++) {
    const z = 346 + i * 44;
    for (const s of [-1, 1]) cane(p, -360 + s * 6.2, z, 6.6, 0.15, 0.6, s > 0 ? -Math.PI / 2 : Math.PI / 2);
    festoon(p, lamps, [-366, 6.4, z], [-354, 6.4, z], 1.1, 8, 7, 0.85);
  }
  // Ana kapı (batı çiti, yol z = 650): iki iri şeker çubuğundan tak, ortada yıldız
  const g0 = cane(p, -680, 640.5, 8.2, 0.34, 2.6, 0, 8);
  const g1 = cane(p, -680, 659.5, 8.2, 0.34, 2.6, Math.PI, 8);
  festoon(p, lamps, [g0[0], g0[1] + 0.4, g0[2]], [g1[0], g1[1] + 0.4, g1[2]], 0.5, 7, 6, 0.9);
  star(p, -680, 7.6, 650, 1.7, Math.PI / 2);
  lamps?.lamp(-680, 7.4, 650, 0xffe6a0, 0.5, 1.4);
  for (const z of [640.5, 659.5]) wreath(b, -680.35, 3.4, z, -Math.PI / 2, 2.2);
  // Apron projektörlerinde kırmızı-beyaz bantlar ve fiyonk
  for (const z of [-300, -150, 0, 150, 300]) {
    p.at(-180, 1.4, z).tube(Array.from({ length: 7 }, (_, i): V3 => [0, i * 0.75, 0]), 0.24, 6, [0xc22a2a, 0xf4efe6]);
    p.at(0, 0, 0);
    bow(b, -179.6, 6.4, z, Math.PI / 2, 2.6);
  }
  p.flush(b, bare(SURF.plain));

  // Karargâh (H planlı, düz çatı 6,5 m): saçakta ampul ve çelenk, kapıda çelenk
  const hq: number[][] = [];
  for (const [x0, z0, x1, z1] of [[-293, 447, -257, 457], [-293, 483, -257, 493]]) {
    hq.push([x0, 6.45, z1 + 0.1, x1, 6.45, z1 + 0.1], [x1 + 0.1, 6.45, z1, x1 + 0.1, 6.45, z0], [x1, 6.45, z0 - 0.1, x0, 6.45, z0 - 0.1], [x0 - 0.1, 6.45, z0, x0 - 0.1, 6.45, z1]);
  }
  eaveLights(b, lamps, { eaves: hq, rakes: [], doors: [] }, r, 1.3, 1.7);
  garlands(b, { eaves: [hq[0], hq[1], hq[4], hq[5]], rakes: [], doors: [] }, 1.7);
  wreath(b, -269.9, 3.6, 470, Math.PI / 2, 2.4);
  // Yaşam bölgesi: yalnız saçak ampulleri (uzak; ucuz)
  eaveLights(b, lamps, { eaves: camp.eaves, rakes: [], doors: [] }, r, 1.9, 1.7);
  for (const z of [330, 405, 480]) wreath(b, -641.4, 5.2, z, Math.PI / 2, 2.4);
  wreath(b, -556.9, 4.2, 430, Math.PI / 2, 2.2);

  // Kar küreyen kamyonlar: apronun kuzey ucundaki yolda (asfalt 0,3 m), bıçağı aprona dönük; apronun güneydoğu köşesinde (beton
  // 0,9 m). Eskiden apronun kenarına taşıyor, betonun kotunda havada duruyordu
  plough(b, r, -360, 338, Math.PI, 0.3);
  plough(b, r, -188, -308, 2.5, 0.9);
  // Panayır yolunda iki yön tabelası (ok biçimli tahta)
  for (const [x, z, ry] of [[-353.5, 556, Math.PI / 2], [-286, 640, Math.PI]]) {
    b.add(BOX, 0.14, 2.6, 0.14, x, 0, z, ry, 0x6a5238, SURF.wood);
    b.add(BOX, 1.7, 0.42, 0.08, x, 1.9, z, ry, 0xb02a28, SURF.wood);
    b.add(BOX, 1.4, 0.36, 0.08, x, 1.4, z, ry + 0.5, 0x2c6a3e, SURF.wood);
  }
}
