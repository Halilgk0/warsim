// Uçak görünümlerinin listesi (sunucu ve oyun ortak; saf veri: DOM'a, çeviriye, uçak katalogına bağlanmaz): hangi uçakta hangi görünüm
// var, basamağı ne. Görünümler günlük mağazadan hangar anahtarıyla alınır (net/shop.ts) ve hesapta durur; rastgele kutu yok (yılbaşı
// ikmal sandığı 2026-12-18'de yayınlanmadan kalktı).

export type Rarity = 'yaygin' | 'siradisi' | 'nadir' | 'destansi' | 'efsanevi';
/** Basamaklar, sıktan seyreğe. */
export const RARITIES: readonly Rarity[] = ['yaygin', 'siradisi', 'nadir', 'destansi', 'efsanevi'];

/** Görünümün basamağı. */
export const LOOK_RARITY: Readonly<Record<string, Rarity>> = {
  kiragi: 'yaygin',
  'kurdele-kirmizi': 'siradisi',
  'kurdele-altin': 'siradisi',
  'kurdele-yesil': 'siradisi',
  kar: 'siradisi',
  'boya-kizildis': 'siradisi',
  'boya-yabanarisi': 'siradisi',
  'boya-ormansisi': 'siradisi',
  'boya-karaoklar': 'siradisi',
  'boya-deneysel': 'siradisi',
  'boya-blueimpulse': 'siradisi',
  'isik-renkli': 'nadir',
  'isik-sicak': 'nadir',
  'isik-kirmizi': 'nadir',
  'sus-altin': 'destansi',
  'sus-gumus': 'destansi',
  geyik: 'destansi',
  gece: 'efsanevi',
  kizak: 'efsanevi',
};

/**
 * Bütün görünümler: uçak → [ülke, görünümler (basitten ayrıntılıya)]. Satırlar sabittir: satılan görünüm sonradan değişmez. Yeni uçağa
 * yılbaşı görünümü eklenmez (2027-01-01 kullanıcı kararı); satırı yalnız görselle verilen bir boyası varsa yazılır, yoksa uçak tabloya
 * girmez. Denetimi `node tools/sim/calistir.mjs gorunum_tablosu`. Tablo değişince mağazanın sırası da değişir: yayındaki siteye eklenen
 * satır LOOK_FROM'a da yazılır (net/shop.ts).
 */
export const LOOK_TABLE: Readonly<Record<string, readonly [string, ...string[]]>> = {
  hurricane1: ['uk', 'kiragi', 'isik-renkli', 'geyik'],
  seahurricane1c: ['uk', 'kurdele-kirmizi', 'sus-gumus'],
  spitfire1: ['uk', 'kiragi', 'sus-gumus'],
  spitfire5: ['uk', 'kurdele-altin', 'gece'],
  spitfire9: ['uk', 'kurdele-yesil', 'sus-altin'],
  spitfire14: ['uk', 'kiragi', 'gece'],
  meteor3: ['uk', 'kiragi', 'isik-kirmizi', 'geyik'],
  meteor8: ['uk', 'kar', 'isik-kirmizi', 'geyik'],
  attacker: ['uk', 'kar', 'isik-sicak', 'geyik'],
  f86f: ['us', 'kurdele-yesil', 'isik-sicak', 'geyik'],
  f86f40: ['jp', 'kar', 'isik-kirmizi', 'geyik'],
  bf109e: ['de', 'kurdele-altin', 'isik-renkli', 'geyik'],
  bf109f: ['de', 'kurdele-yesil', 'gece'],
  bf109g: ['de', 'kar', 'sus-gumus'],
  p51d: ['us', 'kar', 'isik-kirmizi', 'geyik'],
  me262: ['de', 'kar', 'isik-kirmizi', 'geyik'],
  mig15: ['su', 'kar', 'isik-sicak', 'geyik'],
  mig15ddr: ['de', 'kiragi', 'isik-renkli'],
  bf110c: ['de', 'kurdele-altin', 'sus-altin'],
  whirlwind1: ['uk', 'kurdele-altin', 'sus-gumus'],
  beaufighter6c: ['uk', 'kiragi', 'isik-renkli'],
  ki45: ['jp', 'kurdele-altin', 'sus-altin'],
  kikka: ['jp', 'kar', 'isik-sicak', 'geyik'],
  fw190a5: ['de', 'kar', 'isik-sicak', 'geyik'],
  p47d: ['us', 'kar', 'sus-gumus'],
  f84g: ['us', 'kar', 'isik-sicak'],
  il2: ['su', 'kiragi', 'sus-gumus'],
  il2m3: ['su', 'kar', 'sus-altin'],
  hurricane4: ['uk', 'kar', 'sus-gumus'],
  typhoon: ['uk', 'kurdele-yesil', 'sus-gumus'],
  tempest5: ['uk', 'kiragi', 'sus-gumus'],
  il10: ['su', 'kar', 'sus-altin'],
  ki51: ['jp', 'kurdele-altin', 'gece'],
  ki102: ['jp', 'kurdele-altin', 'sus-gumus'],
  ju87b: ['de', 'kurdele-kirmizi', 'gece'],
  d3a1: ['jp', 'kar', 'sus-altin'],
  sbd3: ['us', 'kiragi', 'isik-sicak'],
  ju87d: ['de', 'kar', 'gece'],
  d4y3: ['jp', 'kiragi', 'isik-sicak'],
  sb2c: ['us', 'kiragi', 'gece'],
  he111: ['de', 'kar', 'isik-kirmizi'],
  ju88a4: ['de', 'kiragi', 'gece'],
  b25j: ['us', 'kiragi', 'sus-gumus'],
  g4m2: ['jp', 'kar', 'sus-altin', 'kizak'],
  ki67: ['jp', 'kurdele-kirmizi', 'sus-gumus'],
  b5n2: ['jp', 'kiragi', 'sus-gumus'],
  b6n2: ['jp', 'kurdele-yesil', 'gece'],
  hs129b2: ['de', 'kar', 'sus-gumus'],
  me410a1: ['de', 'kar', 'gece'],
  hs123a1: ['de', 'kiragi', 'sus-gumus'],
  do217e2: ['de', 'kurdele-altin', 'gece'],
  he177a5: ['de', 'kar', 'sus-gumus', 'kizak'],
  ki21: ['jp', 'kurdele-yesil', 'gece'],
  b17g: ['us', 'kar', 'sus-altin', 'kizak'],
  canberra: ['uk', 'kar', 'isik-kirmizi'],
  i16: ['su', 'kar', 'sus-gumus'],
  a6m2: ['jp', 'kar', 'gece'],
  a6m5: ['jp', 'kar', 'isik-kirmizi', 'geyik'],
  ki44: ['jp', 'kurdele-yesil', 'sus-gumus'],
  ki43: ['jp', 'kurdele-altin', 'sus-altin'],
  ki61: ['jp', 'kurdele-kirmizi', 'gece'],
  ki84: ['jp', 'kiragi', 'sus-altin'],
  n1k2: ['jp', 'kiragi', 'sus-gumus'],
  j2m3: ['jp', 'kiragi', 'sus-gumus'],
  blenheim: ['uk', 'kar', 'sus-gumus'],
  p40e: ['us', 'kar', 'gece'],
  pe2: ['su', 'kar', 'gece'],
  he112b1: ['de', 'kurdele-yesil', 'sus-altin'],
  fw190d9: ['de', 'kiragi', 'sus-altin'],
  il4: ['su', 'kiragi', 'sus-altin'],
  pe8: ['su', 'kiragi', 'gece', 'kizak'],
  tu2: ['su', 'kiragi', 'sus-gumus'],
  yak1: ['su', 'kiragi', 'gece'],
  mig3: ['su', 'kurdele-altin', 'isik-kirmizi', 'geyik'],
  lagg3: ['su', 'kar', 'gece'],
  la5fn: ['su', 'kiragi', 'isik-sicak', 'geyik'],
  yak9p: ['su', 'kar', 'sus-altin'],
  su9: ['su', 'kurdele-kirmizi', 'isik-sicak', 'geyik'],
  mig9: ['su', 'kiragi', 'isik-renkli'],
  yak3: ['su', 'kiragi', 'isik-sicak', 'geyik'],
  la7: ['su', 'kar', 'gece'],
  p38j: ['us', 'kurdele-kirmizi', 'sus-altin'],
  f4f4: ['us', 'kiragi', 'gece'],
  f6f5: ['us', 'kiragi', 'isik-renkli', 'geyik'],
  lancaster: ['uk', 'kurdele-yesil', 'sus-gumus', 'kizak'],
  mosquito: ['uk', 'kurdele-yesil', 'gece'],
  hornet3: ['uk', 'kiragi', 'sus-altin'],
  halifax3: ['uk', 'kurdele-kirmizi', 'sus-altin', 'kizak'],
  seafury: ['uk', 'kar', 'gece'],
  f8f: ['us', 'kar', 'isik-kirmizi', 'geyik'],
  f4u4: ['us', 'kar', 'isik-sicak', 'geyik'],
  ad4: ['us', 'kurdele-kirmizi', 'sus-altin'],
  a20g: ['us', 'kurdele-altin', 'gece'],
  a26b: ['us', 'kiragi', 'isik-kirmizi'],
  b29: ['us', 'kar', 'sus-altin', 'kizak'],
  me262u4: ['de', 'kiragi', 'isik-kirmizi', 'geyik'],
  he162: ['de', 'kurdele-yesil', 'isik-kirmizi', 'geyik'],
  f80c: ['us', 'kar', 'isik-sicak', 'geyik'],
  vampire: ['uk', 'kurdele-yesil', 'isik-kirmizi', 'geyik'],
  ar234: ['de', 'kar', 'isik-kirmizi'],
  il28: ['su', 'kar', 'isik-sicak'],
  ar234c3: ['de', 'kiragi', 'isik-sicak'],
  b57b: ['us', 'kiragi', 'isik-sicak'],
  tu14: ['su', 'kiragi', 'isik-renkli'],
  f9f2: ['us', 'kar', 'isik-kirmizi'],
  f84f: ['us', 'kar', 'isik-renkli'],
  a4b: ['us', 'kar', 'isik-sicak'],
  f104a: ['us', 'kurdele-altin', 'isik-sicak'],
  f100d: ['us', 'kar', 'isik-kirmizi'],
  f8u2: ['us', 'kurdele-altin', 'isik-sicak'],
  b66b: ['us', 'kurdele-altin', 'isik-kirmizi'],
  f84fde: ['de', 'kar', 'boya-kizildis', 'isik-sicak'],
  cl13: ['de', 'kurdele-altin', 'boya-yabanarisi', 'boya-ormansisi', 'isik-renkli'],
  il28ddr: ['de', 'kiragi', 'isik-renkli'],
  f104g: ['de', 'kar', 'isik-renkli'],
  g91r3: ['de', 'kar', 'isik-sicak'],
  mig19ddr: ['de', 'kiragi', 'isik-kirmizi'],
  yak23: ['su', 'kar', 'isik-sicak'],
  mig17: ['su', 'kiragi', 'isik-kirmizi'],
  mig19pt: ['su', 'kar', 'isik-renkli'],
  mig21: ['su', 'kar', 'isik-sicak'],
  su7b: ['su', 'kiragi', 'isik-renkli'],
  yak28b: ['su', 'kurdele-altin', 'isik-kirmizi'],
  tu4: ['su', 'kiragi', 'sus-altin', 'kizak'],
  hunterf6: ['uk', 'kar', 'boya-karaoklar', 'isik-renkli'],
  venomfb4: ['uk', 'kurdele-kirmizi', 'isik-sicak'],
  javelin9: ['uk', 'kiragi', 'isik-kirmizi'],
  scimitar: ['uk', 'boya-deneysel'],
  t2: ['jp', 'boya-blueimpulse'],
};

/**
 * Yayından sonra eklenen uçakların görünümleri mağazaya hangi gün katılır (Türkiye günü, YYYY-AA-GG): önceki günlerin ve bugünün
 * dörtlüleri değişmesin. Gün ileri bir tarih olmalı; bir kez yayınlandıktan sonra değiştirilmez. Tabloda duran uçağa sonradan eklenen
 * tek görünüm "uçak:görünüm" anahtarıyla yazılır (uçağın öteki görünümleri yerinde kalır).
 */
export const LOOK_FROM: Readonly<Record<string, string>> = {
  f9f2: '2026-12-28', f84f: '2026-12-28', a4b: '2026-12-28', f104a: '2026-12-28', f100d: '2026-12-28', f8u2: '2026-12-28', b66b: '2026-12-28',
  f84fde: '2026-12-29', cl13: '2026-12-29', il28ddr: '2026-12-29',
  'cl13:boya-ormansisi': '2026-12-30',
  f104g: '2027-01-02', g91r3: '2027-01-02', mig19ddr: '2027-01-02',
  yak23: '2027-01-06', mig17: '2027-01-06', mig19pt: '2027-01-06', mig21: '2027-01-06', su7b: '2027-01-06',
  yak28b: '2027-01-08', tu4: '2027-01-08',
  hunterf6: '2027-01-12', venomfb4: '2027-01-12', javelin9: '2027-01-12', scimitar: '2027-01-12',
  t2: '2027-01-14',
};

/** Bütün görünümlerin sayısı. */
export const LOOK_TOTAL = Object.values(LOOK_TABLE).reduce((a, r) => a + r.length - 1, 0);

/** Sahiplik anahtarı. */
export const lookKey = (plane: string, look: string): string => `${plane}:${look}`;
/** Bu uçakta bu görünüm var mı (tabloya göre). */
export const isLook = (plane: string, look: string): boolean => {
  const row = Object.prototype.hasOwnProperty.call(LOOK_TABLE, plane) ? LOOK_TABLE[plane] : null;
  return !!row && row.indexOf(look, 1) > 0;
};
