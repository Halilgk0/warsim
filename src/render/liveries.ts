// Gerçek boyalar ve ulusal armalar: her model savaş döneminin tipik boyasıyla çizilir (takım rengiyle değil; dost ve
// düşman etiket renginden ve bilgi panelinden anlaşılır). Renkler dönemin boya standartlarının yaklaşık sRGB
// karşılıkları (RAF, RLM, ANA/FS, AMT, IJN). Boya, kamuflaj deseni, panel dokusu ve armalar gölgelendiricide
// çizilir (skin.ts): desen yüzlere değil modelin kendi eksenine oturur, armalar kavisli gövdeye çıkartma gibi yapışır.
//
// Kamuflaj türleri gerçeğe göre:
//   - wavy: RAF, sert kenarlı dalgalı lekeler (şablonla boyanırdı);
//   - splinter: erken Luftwaffe (RLM 70/71, 71/02), köşeli "kıymık" parçalar;
//   - soft: püskürtme, yumuşak kenarlı (geç Luftwaffe 74/75, 81/82; Sovyet AMT; modern iki ton gri).
// Yapı malzemesi dokuyu belirler: metal (panel çizgileri, perçin sıraları, panel tonları), ahşap (kontrplak:
// pürüzsüz, yalnız büyük birleşim çizgileri), kumaş (gövde arkası: nervür bantları ve aralarında hafif sarkma).

import * as THREE from 'three';

// RAF
const DARK_EARTH = 0x66523a;
const DARK_GREEN = 0x435038;
const OCEAN_GREY = 0x6c7276;
const SKY = 0xc4c8a4;
const MED_SEA_GREY = 0x9da3a6;
const NIGHT = 0x232427;
const XD_SEA_GREY = 0x434b50;
const SLATE_GREY = 0x5c6468;
const DARK_SEA_GREY = 0x525c60;
// Donanmanın ılıman deniz düzeni (Temperate Sea Scheme): Extra Dark Sea Grey ile Dark Slate Grey, altı Sky
const DARK_SLATE_GREY = 0x4a5446;
const PRU_BLUE = 0x5a7389;
// Çöl düzeni (Orta Doğu ve Akdeniz): Dark Earth ile Middle Stone, altı Azure Blue
const MIDDLE_STONE = 0xa98c5c;
const AZURE_BLUE = 0x6f93b8;
// Luftwaffe (RLM)
const RLM70 = 0x3b4737;
const RLM71 = 0x505c42;
const RLM02 = 0x7a7b6c;
const RLM63 = 0x9c9d8a;
const RLM65 = 0x9fb4c4;
const RLM74 = 0x4a5158;
const RLM75 = 0x6f7276;
const RLM76 = 0xb7c4cc;
const RLM81 = 0x5c5644;
const RLM82 = 0x4b5b3c;
const RLM04 = 0xd9b13a;
/** He 162: baştan sona düz açık gri (kullanıcı kararı, 2026-12-22). */
const HE162_GREY = 0x9fa2a1;
// ABD
const OLIVE_DRAB = 0x4b4c35;
const NEUTRAL_GREY = 0x8e9090;
const GLOSSY_SEA_BLUE = 0x22304a;
const SEA_BLUE = 0x2d3b58;
const INT_BLUE = 0x50637c;
const NAVY_WHITE = 0xe2e3de;
const BLUE_GRAY = 0x5c6f83;
const LIGHT_GRAY = 0xc7c9c4;
/** Donanmanın 1955 düzeni: açık martı grisi (FS 36440). */
const GULL_GRAY = 0xb4b3a6;
// ABD, Vietnam "SEA" düzeni ve geç dönem griler (FS 595)
const FS30219 = 0x9b8565;
const FS34102 = 0x5e6a40;
const FS34079 = 0x3f4835;
const FS36622 = 0xd3d3cb;
const FS36320 = 0x8b9298;
const FS36375 = 0xa6abae;
const FS36170 = 0x5f6467;
const FS36176 = 0x6d7377;
// Fransa (Rafale)
const FR_GREY_DARK = 0x7f8a92;
const FR_GREY = 0x939da4;
// Sovyet (AMT)
const AMT4 = 0x4d5932;
const AMT6 = 0x363634;
const AMT7 = 0x93b2c4;
const AMT11 = 0x6f7f8a;
const AMT12 = 0x4c565d;
const AII_GREEN = 0x4d5e35;
// Japonya
const AMEIRO = 0xb5b096;
/** Japon ordusu (IJA): koyu yeşil üst, gri-yeşil alt (hairyokushoku), pervane ve göbekte kırmızımsı kahve astar. */
const IJA_GREEN = 0x3f4a33;
const IJA_GREY = 0xa9ad9a;
const IJA_RED_BROWN = 0x6b3a2c;
/** Ordunun 1944 sonrası fabrika boyası: koyu zeytin (ohryoku nana go shoku). */
const IJA_OLIVE = 0x4f4d36;
const IJA_BROWN = 0x5c4632;
/** Japon donanması (IJN) 1943 sonrası: koyu yeşil üst (D1), gri alt (J3). */
const IJN_GREEN = 0x2e4034;
/** Çıplak alüminyum: gümüş gri. Daha açığı güneşte beyaz boya gibi görünüyordu; parlaklığı yansıma ve parlama verir. */
const ALUMINIUM = 0xadb3b8;

export type Finish = 'matte' | 'gloss' | 'metal';
export type Camo = 'wavy' | 'splinter' | 'soft';
export type Skin = 'metal' | 'wood';

export interface Livery {
  /** Üst yüz ve yan kamuflaj renkleri (bir, iki ya da üç ton). */
  top: number[];
  /** Alt yüz. */
  under: number;
  finish: Finish;
  /** Desen türü (iki ve üç tonda; varsayılan dalgalı). */
  camo?: Camo;
  /** Yanlar alt renkte, üstünde seyrek benek (Luftwaffe 1941 sonrası avcı düzeni). */
  highSides?: boolean;
  /** Burun üstünde parlama önleyici bant ya da renkli burun. `low`: yalnız kodla boyanan modelde (dokulu burun çıplak metal kalır). */
  nose?: { color: number; len: number; top?: boolean; low?: boolean };
  /** Sade modelde (Düşük) gölgelendiriciyle çizilen süslü boya (skin.ts skPaint): 1 kızıl diş, 2 yaban arısı, 3 orman sisi. */
  paint?: 1 | 2 | 3;
  /** Üç tonlu ABD Donanması düzeni: üst, yan, alt ayrı. */
  sides?: number;
  /** Yapı malzemesi (doku): varsayılan metal. */
  skin?: Skin;
  /** Gövdenin bu z'den gerisi farklı kaplama (Hurricane: kumaş; Il-2: ahşap). */
  aft?: { z: number; skin: 'fabric' | 'wood' };
  /**
   * Yıpranma (0..1, yakında): panel kenarlarında ve hücum kenarlarında dökülen boya (altından alüminyum), koyu akış
   * izleri, taneli püskürtme yüzeyi ve yüzeyden yüzeye değişen parlama (tek parlaklık plastik gibi duruyordu).
   */
  worn?: number;
  /** Boya tonu çarpanı (1 = olduğu gibi). */
  tone?: number;
  /** Yanlarda alt renk üstüne sık üst renk benekleri (0..1; geç Luftwaffe jetleri, Me 262). */
  mottle?: number;
  /** Alt kanatta arma yok: Bombardıman Komutanlığının gece düzeni (siyah alt yüzde rozet taşınmazdı). */
  noUnderMarks?: boolean;
}

const two = (a: number, b: number, under: number, o: Partial<Livery> = {}): Livery => ({ top: [a, b], under, finish: 'matte', ...o });
const metal = (o: Partial<Livery> = {}): Livery => ({ top: [ALUMINIUM], under: ALUMINIUM, finish: 'metal', ...o });
const gloss = (c: number): Livery => ({ top: [c], under: c, finish: 'gloss' });

/** Model anahtarına göre boya. */
export const LIVERIES: Record<string, Livery> = {
  // İngiliz: 1940 Dark Earth / Dark Green, 1941 sonrası Ocean Grey / Dark Green
  hurricane: two(DARK_EARTH, DARK_GREEN, SKY, { aft: { z: -1.5, skin: 'fabric' } }),
  seahurricane: two(XD_SEA_GREY, DARK_SLATE_GREY, SKY, { aft: { z: -1.5, skin: 'fabric' } }),
  hurricane4: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY, { aft: { z: -1.5, skin: 'fabric' } }),
  spitfire: two(DARK_EARTH, DARK_GREEN, SKY),
  spitfire5: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  spitfire9: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  spitfire14: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  tempest: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  typhoon: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  meteor: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY),
  // Meteor F.8: 1950–55 RAF avcıları yüksek hız gümüşü (sonra kamuflaj)
  meteor8: metal(),
  hornet: metal(),
  mosquito: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY, { skin: 'wood' }),
  // Whirlwind: 1941 ağustosundan gündüz avcı boyası (Ocean Grey / Dark Green, altı Medium Sea Grey). Sky göbekler naselin
  // önünde, gövdenin burnundan (z 2,15) ileride: burun rengi yalnız göbekleri tutar (modelin önü göbek ucu, z 2,45)
  whirlwind: two(OCEAN_GREY, DARK_GREEN, MED_SEA_GREY, { nose: { color: SKY, len: 0.29 } }),
  // Beaufighter Mk VIC: Akdeniz filolarının çöl boyası (Dark Earth / Middle Stone, altı Azure Blue)
  beaufighter: two(DARK_EARTH, MIDDLE_STONE, AZURE_BLUE),
  blenheim: two(DARK_EARTH, DARK_GREEN, SKY),
  lancaster: two(DARK_EARTH, DARK_GREEN, NIGHT, { noUnderMarks: true }),
  // Halifax B Mk III: Bombardıman Komutanlığının gece düzeni, üstte Dark Earth / Dark Green, yanlar ve altlar Night
  halifax: two(DARK_EARTH, DARK_GREEN, NIGHT, { noUnderMarks: true }),
  canberra: two(SLATE_GREY, DARK_GREEN, NIGHT),
  seafury: { top: [XD_SEA_GREY], under: SKY, finish: 'matte' },
  // Attacker (Fleet Air Arm, 1951–54): Extra Dark Sea Grey üst, Sky yanlar ve alt
  attacker: { top: [XD_SEA_GREY], sides: SKY, under: SKY, finish: 'matte' },
  // Vampire FB.5: 1950'lerin RAF avcı-bombardıman düzeni, Dark Green / Dark Sea Grey üstte, PRU Blue altta
  vampire: two(DARK_GREEN, DARK_SEA_GREY, PRU_BLUE),
  // Alman: erken dönem köşeli kıymık deseni, 1941 sonrası avcılarda yumuşak benekli griler
  bf109e: two(RLM71, RLM02, RLM65, { camo: 'splinter', nose: { color: RLM04, len: 0.9 } }),
  bf109f: two(RLM74, RLM75, RLM76, { camo: 'soft', highSides: true }),
  bf109g: two(RLM74, RLM75, RLM76, { camo: 'soft', highSides: true }),
  fw190: two(RLM74, RLM75, RLM76, { camo: 'soft', highSides: true }),
  // Fw 190 D-9 (1944–45): üstte RLM 81 / 82, altı ve yanlar RLM 76, yanlarda 81/82 benekleri
  fw190d: two(RLM81, RLM82, RLM76, { camo: 'soft', highSides: true, mottle: 1 }),
  bf110: two(RLM71, RLM02, RLM65, { camo: 'splinter' }),
  ju87b: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  ju87d: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  he111: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  ju88: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  // Me 262: üstte 81/82 yumuşak desen, yanlarda (gövde, nasel, kuyruk) 76 üstüne sık 81/82 benekleri; kullanılmış uçak
  me262: two(RLM81, RLM82, RLM76, { camo: 'soft', worn: 1, tone: 0.92, mottle: 1 }),
  me262u4: two(RLM81, RLM82, RLM76, { camo: 'soft', worn: 1, tone: 0.92, mottle: 1 }),
  // Baştan sona düz açık gri (kullanıcının görselleri, 2026-12-22; dokulu modelde doku.py he162 aynı renk)
  he162: { top: [HE162_GREY], under: HE162_GREY, finish: 'matte' },
  ar234: two(RLM81, RLM82, RLM76, { camo: 'soft' }),
  // Ar 234 C-3: savaşın son aylarının 81/82 üstü 76, kullanılmış
  ar234c: two(RLM81, RLM82, RLM76, { camo: 'soft', worn: 1 }),
  // ABD: geç dönem çıplak metal; erken dönem zeytin yeşili; donanma lacivert
  p51d: metal({ nose: { color: OLIVE_DRAB, len: 2.6, top: true } }),
  p47: metal({ nose: { color: OLIVE_DRAB, len: 3.0, top: true } }),
  p38: metal(),
  b17: { top: [OLIVE_DRAB], under: NEUTRAL_GREY, finish: 'matte' },
  b29: metal(),
  a26: metal(),
  sabre: metal(),
  // JASDF F-86F: çıplak metal
  sabre40: metal(),
  p80: metal(),
  f84: metal(),
  // F9F-2: donanmanın parlak deniz mavisi (1955'e dek)
  f9f: gloss(0x2c3e4d),
  // F-84F: hava kuvvetlerinin 1960'lardaki açık gri boyası (FS 16473); silah levhaları ve hava girişi dudağı dokuda çıplak metal
  f84f: gloss(0xb3b9b2),
  // Batı Almanya'nın F-84F'i ve Sabre Mk.6'sı: çıplak metal; F-84F'in burun üstünde zeytin yeşili parlama önleyici (Sabre'ınki modelde).
  // Süslü boyaları ayrı görünüm (PAINT_LIVERIES; Blender boyasında ayrı doku)
  f84fde: metal({ nose: { color: 0x777053, len: 2.05, top: true, low: true } }),
  cl13: metal(),
  // A-4B: donanmanın 1955 düzeni, üstte açık martı grisi (FS 36440), altta beyaz
  a4: { top: [0xb9b4a5], under: 0xdddacf, finish: 'gloss' },
  // F-104A: çıplak metal (beyaz kanat üstü, gri kuyruk ve siyah burun üstü Blender boyasında; Düşükte modelin parça renkleri)
  f104: metal(),
  f104g: metal(),
  f104j: metal(),
  // T-2: açık gri; turuncu kırmızı burun paneli, kuyruk ve kanat uçları Blender boyasında (Düşükte modelin parça renkleri)
  t2: gloss(0xb7bbb8),
  // F-1: üstte koyu yeşil, yeşil ve kum rengi yumuşak lekeler, altta açık gri
  f1: { top: [0x4d5a40, 0x8f7f5e], under: 0xb9bdba, finish: 'gloss', camo: 'wavy' },
  // Lightning F.6: çıplak metal (kuyruğun siyah tepesi ve rozet çubukları Blender boyasında; Düşükte modelin parça renkleri)
  lightning: metal(),
  // G.91 R/3: üstte dalgalı sarı zeytin ve bazalt gri, altta açık gri (Luftwaffe'nin 1960'lar boyası)
  g91: { top: [0x64614a, 0x6d6e67], under: 0xaeafa9, finish: 'matte', camo: 'wavy' },
  // F-100D: çıplak metal, kırmızı burun kuşağı (Düşük; çizgiler ve yazılar Blender boyasında)
  f100: metal({ nose: { color: 0xb02622, len: 0.65, low: true } }),
  // F8U-2: açık martı grisi üst, beyaz alt
  f8u: { top: [GULL_GRAY], under: NAVY_WHITE, finish: 'gloss' },
  // B-57B: Güneydoğu Asya üç tonu (ten, iki yeşil), gece taarruzu için siyah alt
  b57b: { top: [FS30219, FS34102, FS34079], under: 0x222325, finish: 'matte', camo: 'wavy' },
  // B-25J-1: çıplak metal (parlama önleyiciler Blender boyasında)
  b25: metal(),
  a20: { top: [OLIVE_DRAB], under: NEUTRAL_GREY, finish: 'matte' },
  p40: { top: [OLIVE_DRAB], under: NEUTRAL_GREY, finish: 'matte' },
  sbd: { top: [BLUE_GRAY], under: LIGHT_GRAY, finish: 'matte' },
  // F4F-4: 1942 donanma boyası (mavi gri üst, açık gri alt, yumuşak geçiş)
  f4f: { top: [BLUE_GRAY], under: LIGHT_GRAY, finish: 'matte' },
  sb2c: { top: [SEA_BLUE], sides: INT_BLUE, under: NAVY_WHITE, finish: 'matte' },
  f6f: gloss(GLOSSY_SEA_BLUE),
  f4u: gloss(GLOSSY_SEA_BLUE),
  f8f: gloss(GLOSSY_SEA_BLUE),
  ad4: gloss(GLOSSY_SEA_BLUE),
  // Sovyet: püskürtme iki ton; Il-2 arka gövdesi, Yak-3, La-7 ve I-16 ahşap
  il2: two(AMT4, AMT6, AMT7, { camo: 'soft', aft: { z: -1.2, skin: 'wood' } }),
  il2m3: two(AMT4, AMT6, AMT7, { camo: 'soft', aft: { z: -1.2, skin: 'wood' } }),
  pe2: two(AMT4, AMT6, AMT7, { camo: 'soft' }),
  il10: two(AMT11, AMT12, AMT7, { camo: 'soft' }),
  yak1: two(AMT4, AMT6, AMT7, { camo: 'soft', skin: 'wood' }),
  // 1941: düz AII yeşili üst, açık mavi alt (oyuncunun gönderdiği görüntüdeki gibi)
  mig3: { top: [AII_GREEN], under: AMT7, finish: 'matte', skin: 'wood' },
  // Il-4: AMT-4 yeşil üstünde AMT-6 siyah lekeler, altı AMT-7 açık mavi (1942 yaz boyası)
  il4: two(AMT4, AMT6, AMT7, { camo: 'soft' }),
  pe8: two(AMT4, AMT6, AMT7, { camo: 'soft' }),
  // Tu-2: üç tonlu (yeşil, kızıl kahve, gri), açık mavi alt
  tu2: { top: [AMT4, 0x7e5438, AMT11], under: AMT7, finish: 'matte', camo: 'soft' },
  // 1942 yaz boyası (AMT-4 yeşil, AMT-6 siyah lekeler, altı AMT-7)
  lagg3: two(AMT4, AMT6, AMT7, { camo: 'soft', skin: 'wood' }),
  // Yak-9P: savaş sonrası çıplak metal
  yak9: metal(),
  // Su-9: deneme uçağı, çıplak metal
  su9: metal(),
  mig9: metal(),
  yak3: two(AMT11, AMT12, AMT7, { camo: 'soft', skin: 'wood' }),
  la5fn: two(AMT11, AMT12, AMT7, { camo: 'soft', skin: 'wood', nose: { color: 0xd8ae2e, len: 0.45 } }),
  la7: two(AMT11, AMT12, AMT7, { camo: 'soft', skin: 'wood' }),
  i16: { top: [AII_GREEN], under: AMT7, finish: 'matte', skin: 'wood' },
  mig15: metal(),
  // Doğu Almanya'nın MiG-15bis'i (1956–): çıplak metal
  mig15ddr: metal(),
  // MiG-19S (Doğu Almanya, 1959): boyasız alüminyum
  mig19: metal(),
  mig19ddr: metal(),
  // Sovyetler Birliği'nin 1950'ler jetleri (2026-12-30): baştan sona boyasız alüminyum
  mig17: metal(),
  mig19pt: metal(),
  mig21: metal(),
  su7b: metal(),
  yak23: metal(),
  yak28: metal(),
  tu4: metal(),
  // Hunter F.6: üstü koyu yeşil ve koyu deniz grisi, altı gümüş boya (High Speed Silver)
  hunter: two(DARK_SEA_GREY, DARK_GREEN, 0xb4b7b8, { camo: 'wavy', finish: 'gloss' }),
  // Venom FB.4: üstü koyu yeşil ve koyu deniz grisi, altı PRU mavisi
  venom: two(DARK_SEA_GREY, DARK_GREEN, 0x7f97b4, { camo: 'wavy', finish: 'gloss' }),
  // Javelin FAW.9: üstü koyu yeşil ve koyu deniz grisi, altı gümüş boya
  javelin: two(DARK_SEA_GREY, DARK_GREEN, 0xb0b2b0, { camo: 'wavy', finish: 'gloss' }),
  // Scimitar F.1 (Kraliyet Donanması): üstü çok koyu deniz grisi, altı beyaz
  scimitar: { top: [XD_SEA_GREY], under: 0xd6d8d5, finish: 'gloss' },
  // Buccaneer S.2: üstü koyu deniz grisi, altı beyaz (Kraliyet Donanması)
  buccaneer: two(DARK_SEA_GREY, DARK_SEA_GREY, 0xdcdedb, { finish: 'gloss' }),
  il28: metal(),
  il28ddr: metal(),
  // Tu-14: Deniz Havacılığında çıplak metal
  tu14: metal(),
  b66: metal(),
  // Japon: erken Sıfır açık gri (ameiro), yarı parlak
  a6m: { top: [AMEIRO], under: AMEIRO, finish: 'gloss' },
  // A6M5: donanmanın 1943 boyası, üstte koyu yeşil, altı gri-yeşil; kaporta siyah
  a6m5: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 0.82 } },
  // Ki-43-I: ordunun koyu yeşili, altı gri-yeşil; pervane göbeği kırmızımsı kahve
  d3a: { top: [AMEIRO], under: AMEIRO, finish: 'gloss', nose: { color: 0x1e2228, len: 0.87 } },
  g4m: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte' },
  // Ki-21-I (Çin, 1939–41): her yeri ordunun gri-yeşili (hairyokushoku)
  ki21: { top: [IJA_GREY], under: IJA_GREY, finish: 'matte' },
  // Ki-67-I (1944–45): ordunun koyu yeşili, altı gri-yeşil
  ki67: { top: [IJA_GREEN], under: IJA_GREY, finish: 'matte' },
  // Ki-45 Kai Ko (1942): çıplak metal, burnun üstü yansıma önleyici koyu
  ki45: metal(),
  // Hs 129 B-2 (Doğu Cephesi, 1942–43): RLM 70/71 kırık desen, altı RLM 65; motor kaportalarının altı ve burnun altı sarı
  // Hs 123 A-1: iki renk, üstte RLM 70, altta RLM 65 (kıymık desen yok)
  hs123: { top: [RLM70], under: RLM65, finish: 'matte' },
  // He 112 B: savaş öncesi açık gri (RLM 63) üst ve yanlar, RLM 65 alt (İspanya'daki B serisi gibi; kıymık desen yok)
  he112: { top: [RLM63], under: RLM65, finish: 'matte' },
  hs129: two(RLM70, RLM71, RLM65, { camo: 'splinter', nose: { color: RLM04, len: 0.6 } }),
  // Do 217 E-2: RLM 70/71 kıymık desen, altı RLM 65
  do217: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  he177: two(RLM70, RLM71, RLM65, { camo: 'splinter' }),
  me410: two(RLM74, RLM75, RLM76, { camo: 'soft', mottle: 1 }),
  // B6N2 Tenzan (1944): donanma koyu yeşili, altı gri-yeşil; uzun Kasei kaportası koyu
  b6n: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 2.25 } },
  b5n: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 0.95 } },
  d4y: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 0.75 } },
  ki44: { top: [IJA_GREEN], under: ALUMINIUM, finish: 'matte' },
  ki43: { top: [IJA_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: IJA_RED_BROWN, len: 0.47 } },
  // Ki-51: ordunun koyu yeşili, altı gri-yeşil, kaporta koyu
  ki51: { top: [IJA_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 1.02 } },
  // Ki-61-I: çıplak metal üstüne sık yeşil benek (sahada boyanırdı), altı çıplak metal
  ki61: two(IJA_GREEN, ALUMINIUM, ALUMINIUM, { camo: 'soft', finish: 'metal' }),
  // Ki-84: 1944 fabrika boyası, üst koyu zeytin, alt gri-yeşil
  ki84: { top: [IJA_OLIVE], under: IJA_GREY, finish: 'matte' },
  // Ki-102b: geç dönem ordu boyası, üstü kahverengi (茶褐色), altı gri
  ki102: { top: [IJA_BROWN], under: IJA_GREY, finish: 'matte' },
  // J2M3 Raiden: donanmanın koyu yeşili, altı gri; uzun kaporta mavi-siyah (doku.py cowl 0,68 ile aynı yer)
  j2m: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte', nose: { color: 0x1e2228, len: 2.04 } },
  n1k2: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte' },
  // Kikka: donanmanın standart boyası, üstte koyu yeşil, altı gri-yeşil
  kikka: { top: [IJN_GREEN], under: IJA_GREY, finish: 'matte' },
  // Sonraki aşama: MiG-21 çıplak metal; F-4E Vietnam üç tonu; F-15A Compass Ghost; Rafale ve F-22A iki ton gri
  jetDelta: metal(),
  jetHeavy: { top: [FS30219, FS34102, FS34079], under: FS36622, finish: 'matte', camo: 'wavy' },
  jetTwinTail: two(FS36320, FS36375, FS36375, { camo: 'soft' }),
  jetCanard: two(FR_GREY_DARK, FR_GREY, FR_GREY, { camo: 'soft' }),
  jetStealth: two(FS36170, FS36176, FS36176, { camo: 'soft' }),
};

/** Tanımsız model için yedek (görünmemeli; yeni model eklenince listeye boya da eklenir). */
export const FALLBACK_LIVERY: Livery = { top: [NEUTRAL_GREY], under: LIGHT_GRAY, finish: 'matte' };

// ------------------------------------------------------------------------------------------------ ulusal armalar

export type Nation = 'uk' | 'de' | 'us' | 'su' | 'jp' | 'fr' | 'ddr' | 'ukd' | 'ukn' | 'us42' | 'us47' | 'us47n' | 'ddr59' | 'brd' | 'brd2' | 'brd3' | 'brd4' | 'su50' | 'uks' | 'jp54' | 'jp71';

/** Gölgelendiricideki arma çizim kodu. */
export const NATION_ID: Record<Nation, number> = { uk: 1, de: 2, us: 3, su: 4, jp: 5, fr: 6, ddr: 7, ukd: 8, ukn: 9, us42: 10, us47: 11, us47n: 12, ddr59: 13, brd: 14, brd2: 15, brd3: 16, brd4: 17, su50: 18, uks: 19, jp54: 20, jp71: 21 };

/** Ülkesinden başka arma taşıyan model (Doğu Almanya'nın MiG-15'i Almanya ağacında, arması Balkenkreuz değil). */
// Savaş sonrası RAF (1947'den): D tipi rozet (ukd: sarı halkasız, kanatta da beyazlı). Donanma (ukn): aynı rozet, kuyruk bayrağı
// yok (Fleet Air Arm jetleri, 1950'ler). ABD'nin 1942 ortasına dek arması (us42): mavi disk, beyaz yıldız, kırmızı merkez, yan çubuk yok
// (B-17E, 1941–42). ABD'de kanat yıldızı yalnız sol kanadın üstünde ve sağ kanadın altında (us, us42, us47, us47n; skin.ts).
// 14 Ocak 1947'den sonra (us47) çubukların ortasında kırmızı şerit: ikinci nesil ABD jetleri. Donanmanın parlak
// deniz mavisi boyasında (us47n) armanın mavisi ayrıca boyanmazdı: yalnız beyaz yıldız ve şeritli çubuklar görünür.
export const MODEL_NATION: Record<string, Nation> = { mig15ddr: 'ddr', meteor8: 'ukd', attacker: 'ukn', hornet: 'ukd', b17: 'us42', seafury: 'ukn', f9f: 'us47n', f84f: 'us47', a4: 'us47', f100: 'us47', f8u: 'us47' };

MODEL_NATION.f104 = 'us47';
// Doğu Almanya 1959'dan sonra baklavanın ortasına çelenk içinde çekiç ve pergel koydu (ddr59). Batı Almanya'nın 1956'dan beri arması beyaz
// yanlı, uçları açık siyah haç (brd): kanatta ve gövdede, kuyrukta bayrak (boyada). Sabre'larda haçın kolları daha dar, beyazı kalın (brd2);
// F-104G'de arası (brd3). G.91'in solmuş haçında kollar geniş, kanat üstünde yalnız solda (brd4).
Object.assign(MODEL_NATION, { il28ddr: 'ddr59', mig19ddr: 'ddr59', f84fde: 'brd', cl13: 'brd2', f104g: 'brd3', g91: 'brd4' } satisfies Record<string, Nation>);
/** Boya görünümlerinin (skins.ts 'boya') sade modeldeki boyası, "<model>-<boya>" adıyla. Ayrıntılı modelde Blender dokusu (models.ts paintMaterial). */
export const PAINT_LIVERIES: Readonly<Record<string, Livery>> = {
  'f84fde-kizildis': { ...LIVERIES.f84fde, paint: 1 },
  'cl13-yabanarisi': { ...LIVERIES.cl13, paint: 2 },
  'cl13-ormansisi': { top: [0x868c8d], under: 0xa1a5a5, finish: 'matte', paint: 3 },
  'hunter-karaoklar': { top: [0x232427], under: 0x232427, finish: 'gloss' },
  'scimitar-deneysel': { top: [0xa6b9c8], under: 0xa6b9c8, finish: 'gloss' },
  't2-blueimpulse': { top: [0x445c99], under: 0x68b0c1, finish: 'gloss' },
};
/**
 * Arması da farklı olan boya görünümleri: ülke arması, gövde ve kanat armasının büyüklük çarpanı, kanat armasının kökten uzaklık çarpanı.
 * Hunter'ın siyah gösteri boyasında (uks) rozetin dışında beyaz halka var, kuyruk bayrağı eğik ve boyada.
 */
export const PAINT_MARKS: Readonly<Record<string, { nation: Nation; body: number; wing: number; wingX: number }>> = {
  'hunter-karaoklar': { nation: 'uks', body: 1.1, wing: 0.775, wingX: 0.942 },
  't2-blueimpulse': { nation: 'jp71', body: 0.744, wing: 0.76, wingX: 0.989 },
};
export function nationOf(origin: string | undefined): Nation | null {
  switch (origin) {
    case 'Birleşik Krallık': return 'uk';
    case 'Almanya': return 'de';
    case 'ABD': return 'us';
    case 'Sovyetler Birliği': return 'su';
    case 'Japonya': return 'jp';
    case 'Fransa': return 'fr';
    default: return null;
  }
}

// Savaş sonrası Sovyet jetleri: beyaz kenarın dışında ince kırmızı çizgi (su50; kullanıcının görsellerinden ölçüldü)
Object.assign(MODEL_NATION, { yak23: 'su50', yak28: 'su50', tu4: 'su50', mig17: 'su50', mig19pt: 'su50', mig21: 'su50', su7b: 'su50' } satisfies Record<string, Nation>);
MODEL_NATION.b66 = 'us47';
// JASDF (1954'ten): gövdede ince beyaz kenarlı hinomaru, beyaz kanadın üstünde kenarsız (kullanıcının görsellerinden ölçüldü)
MODEL_NATION.f104j = 'jp54';
// T-2 ve F-1 (1971'den): koyu boyalı kanatta da ince beyaz kenar
MODEL_NATION.t2 = 'jp71';
MODEL_NATION.f1 = 'jp71';
MODEL_NATION.sabre = 'us47';
// İngiliz jetleri (2027-01-01): D tipi rozet
MODEL_NATION.hunter = 'ukd';
MODEL_NATION.venom = 'ukd';
MODEL_NATION.javelin = 'ukd';
MODEL_NATION.scimitar = 'ukn';
MODEL_NATION.buccaneer = 'ukd';
MODEL_NATION.lightning = 'ukd';

/** Armanın yeri: yüzey noktası, normal, yüzeydeki "yatay" yön (kanatta açıklık, gövdede boy), yarıçap. */
export interface MarkSpot {
  p: THREE.Vector3;
  n: THREE.Vector3;
  t: THREE.Vector3;
  r: number;
  fuselage: boolean;
  /** Kanat arması yalnız alt yüzde. */
  low?: boolean;
}
