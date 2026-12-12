// Yılbaşı görünümleri (erken erişim, 2026-12-10; kullanıcı isteği: ana menüde özelleştirme yeri, her uçağa yılbaşı görünümü,
// nadirlik değeri, uçak başına en çok 2 görünüm, "bol bol oluştur"; ardından "sadece boya yapma": ışıklı ve ayrıntılı 3B süsler).
// Aynı gün yılbaşı ikmal sandığı geldi (ui/giftBox.ts): görünümler sandıktan çıkar, beş nadirlik basamağı ("2 olasılık olmasın"),
// basit olan sık, ayrıntılı 3B olan seyrek:
//   - Kırağı (yaygın): üst yüzeyler ve kenarlar ince buz kristalleriyle kaplı (yalnız kaplama, süs yok).
//   - Hediye kurdelesi (sıradışı): gövdeye sarılmış saten kurdele, sırtta fiyonk, rüzgârda uçuşan iki uç.
//   - Karlı sabah (sıradışı): üst yüzeylerde kar, kanat ve kuyruk firar kenarlarından buz sarkıtları.
//   - Işık zinciri (nadir): kanatların, kuyruğun ve gövde sırtının boyunca yanıp sönen ampuller; gece uzaktan parlar.
//   - Yılbaşı süsleri (destansı): gövdeye sarılmış sim, kanat altında toplar, kuyrukta yıldız, burunda çelenk, hücum kenarında ışık.
//   - Yılbaşı gecesi (efsanevi): hepsi bir arada: kar ve buz sarkıtları, her kenarda renkli ışıklar, sim, toplar, çelenk, yıldız.
//     Bu görünümdeki uçak düşerken patlamasına havai fişekler karışır (render/festiveFx.ts).
// Her uçağa iki görünüm (`skinsFor`): biri alt basamaklardan (kırağı, kurdele ya da kar), biri üst basamaklardan (ışık, süs ya da
// gece; jetlere yalnız ışık). Renkler uçağın kimliğinden. Seçilen görünüm cihazda saklanır (`warsim.gorunum`), sandıktan çıkanlar
// (`warsim.gorunum.sahip`) ve sandık sayaçları (`warsim.kutu`) da; oyunda oyuncunun kendi uçaklarına uygulanır (render/festive.ts).
// Kimi uçağa üçüncü görünüm (2026-12-11, kullanıcı isteği):
//   - Ren geyiği (destansı): burnun üstünde dallı boynuzlar, boynuzlarda küçük altın çanlar, yanıp sönen kırmızı burun (gece
//     uzaktan parlar). Destansı ya da efsanevi görünümü hiç olmayan 24 avcı ve jet (`REINDEER`; deri koşum yok, kullanıcı kararı).
//   - Noel Baba'nın kızağı (efsanevi): yalnız büyük bombardıman uçaklarında (kanat açıklığı 24 m ve üstü); sırtta kızıl-altın
//     kızak, hediye çuvalı, fenerler, çanlar; hücum kenarında sıcak ışıklar. Uçağın altına bir şey konmaz (park, kalkış, bomba
//     bölmesi, taretler serbest). Düşerken patlamasından hediyeler ve altın yıldız tozu saçılır.

import { SPEC_LIST, SPECS, type AircraftSpec } from './sim/aircraft/specs';
import { aircraftNode } from './sim/tech';
import { nationOf, type NationId } from './sim/nations';
import { L } from './i18n';

export type SkinType = 'kiragi' | 'kurdele' | 'kar' | 'isik' | 'sus' | 'gece' | 'geyik' | 'kizak';
export type Rarity = 'yaygin' | 'siradisi' | 'nadir' | 'destansi' | 'efsanevi';

export interface SkinDef {
  id: string;
  type: SkinType;
  rarity: Rarity;
  /** Tür adı ve renk adı ayrı (kartta alt alta). */
  name: string;
  variant: string;
  desc: string;
  /** Ampul renkleri (sırayla dizilir). */
  bulbs: number[];
  /** Süs topları ve sim (yalnız süslü türlerde). */
  balls: number[];
  tinsel: number;
  /** Kurdele rengi ve kenar şeridi (yalnız kurdelede). */
  ribbon?: [number, number];
}

/** Basamaklar (sırayla); `odds` sandıkta o basamağın çıkma olasılığı, `color` sandığın işaret dumanı ve kartın rengi. */
export const RARITY: Record<Rarity, { name: string; rank: number; odds: number; color: string }> = {
  yaygin: { name: L('Yaygın', 'Common'), rank: 1, odds: 0.46, color: '#cfe0f2' },
  siradisi: { name: L('Sıradışı', 'Uncommon'), rank: 2, odds: 0.28, color: '#63d68a' },
  nadir: { name: L('Nadir', 'Rare'), rank: 3, odds: 0.16, color: '#4f8dff' },
  destansi: { name: L('Destansı', 'Epic'), rank: 4, odds: 0.075, color: '#b46cff' },
  efsanevi: { name: L('Efsanevi', 'Legendary'), rank: 5, odds: 0.025, color: '#ffc43d' },
};
export const RARITIES: readonly Rarity[] = ['yaygin', 'siradisi', 'nadir', 'destansi', 'efsanevi'];

const MULTI = [0xff3b30, 0x2fd35c, 0x3d7bff, 0xffb020, 0xff4fc8];
const WARM = [0xffd08a];
const RED_GREEN = [0xff3326, 0x28d050];

const KIRAGI_DESC = L('Ayazlı bir gecenin kırağısı: kanatların, gövdenin ve kuyruğun üstü ince buz kristalleriyle kaplı, ışıkta pırıl pırıl.',
  'Hoarfrost after a bitter night: the tops of the wings, fuselage and tail are coated in fine ice crystals that sparkle in the light.');
const KURDELE_DESC = L('Uçak hediye paketi gibi: gövdeye saten kurdele sarılmış, sırtında kocaman fiyonk, iki ucu rüzgârda uçuşuyor.',
  'Wrapped like a present: a satin ribbon round the fuselage, a big bow on the spine and two loose ends fluttering in the wind.');
const KAR_DESC = L('Gece kar yağmış: kanatların, gövdenin ve kuyruğun üstü bembeyaz, firar kenarlarından buz sarkıtları sarkıyor.',
  'It snowed overnight: the tops of the wings, fuselage and tail are white, and icicles hang from the trailing edges.');
const ISIK_DESC = L('Kanatların ve kuyruğun hücum kenarı, dikey kuyruk ve gövde sırtı boyunca ampuller. Yanıp söner, gece uzaktan parlar.',
  'Bulbs along the leading edges of the wings and tail, up the fin and along the spine. They twinkle and glow from afar at night.');
const SUS_DESC = L('Gövdeye sarılmış sim, kanat altında asılı toplar, dikey kuyrukta parlayan yıldız, burnun iki yanında çelenk ve hücum kenarında sıcak ışıklar.',
  'Tinsel wound round the fuselage, baubles hanging under the wings, a shining star on the fin, a wreath either side of the nose and warm lights along the leading edges.');
const GECE_DESC = L('Hepsi bir arada: karla örtülü üst yüzeyler ve buz sarkıtları, her kenarda renkli ışık zinciri, sim, kanat altında toplar, burunda çelenk ve kuyrukta parlayan altın yıldız. Düşürülürse patlamasında havai fişekler açılır.',
  'Everything at once: snow on every upper surface and icicles, coloured lights along every edge, tinsel, baubles under the wings, wreaths on the nose and a shining gold star on the fin. If it is shot down, fireworks burst out of the explosion.');
const GEYIK_DESC = L('Uçak ren geyiğine dönmüş: burnunun üstünde dallı boynuzlar, boynuzlarda küçük altın çanlar ve yavaşça yanıp sönen kırmızı burun. Gece kırmızı burun uzaktan seçilir.',
  'The aircraft turns reindeer: branching antlers on its nose with little gold bells hanging from them, and a softly pulsing red nose. At night the red nose can be seen from afar.');
const KIZAK_DESC = L('Bombardıman uçağı Noel Baba\'nın kızağını taşıyor: sırtında kızıl-altın kızak, içinde ağzına kadar dolu hediye çuvalı, köşelerinde fenerler, kenarlarında çanlar, hücum kenarlarında sıcak ışıklar. Düşürülürse patlamasında altın bir Noel yıldızı açılır, hediyeler paraşütle süzülür.',
  'The bomber carries Santa\'s sleigh on its back: a red and gold sleigh with a sack full of presents, lanterns at the corners, bells along the sides and warm lights on the leading edges. If it is shot down, a golden Christmas star bursts out of the explosion and presents float down on parachutes.');

export const SKINS: Record<string, SkinDef> = {
  kiragi: {
    id: 'kiragi', type: 'kiragi', rarity: 'yaygin', name: L('Kırağı', 'Hoarfrost'), variant: L('Buz kristalleri', 'Ice crystals'),
    desc: KIRAGI_DESC, bulbs: [], balls: [], tinsel: 0,
  },
  'kurdele-kirmizi': {
    id: 'kurdele-kirmizi', type: 'kurdele', rarity: 'siradisi', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Kırmızı', 'Red'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0xc8182a, 0xf2c94c],
  },
  'kurdele-altin': {
    id: 'kurdele-altin', type: 'kurdele', rarity: 'siradisi', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Altın', 'Gold'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0xe0a82a, 0xfff1b8],
  },
  'kurdele-yesil': {
    id: 'kurdele-yesil', type: 'kurdele', rarity: 'siradisi', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Yeşil ve kırmızı', 'Green and red'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0x1f7a3a, 0xd42a2a],
  },
  kar: {
    id: 'kar', type: 'kar', rarity: 'siradisi', name: L('Karlı sabah', 'Snowy morning'), variant: L('Kar ve buz', 'Snow and ice'),
    desc: KAR_DESC, bulbs: [], balls: [], tinsel: 0,
  },
  'isik-renkli': {
    id: 'isik-renkli', type: 'isik', rarity: 'nadir', name: L('Işık zinciri', 'String lights'), variant: L('Renkli', 'Multicolour'),
    desc: ISIK_DESC, bulbs: MULTI, balls: [], tinsel: 0,
  },
  'isik-sicak': {
    id: 'isik-sicak', type: 'isik', rarity: 'nadir', name: L('Işık zinciri', 'String lights'), variant: L('Sıcak beyaz', 'Warm white'),
    desc: ISIK_DESC, bulbs: WARM, balls: [], tinsel: 0,
  },
  'isik-kirmizi': {
    id: 'isik-kirmizi', type: 'isik', rarity: 'nadir', name: L('Işık zinciri', 'String lights'), variant: L('Kırmızı ve yeşil', 'Red and green'),
    desc: ISIK_DESC, bulbs: RED_GREEN, balls: [], tinsel: 0,
  },
  'sus-altin': {
    id: 'sus-altin', type: 'sus', rarity: 'destansi', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Kırmızı ve altın', 'Red and gold'),
    desc: SUS_DESC, bulbs: WARM, balls: [0xc8141e, 0xe0a82a, 0xc8141e, 0x1f7a3a], tinsel: 0xe2b23a,
  },
  'sus-gumus': {
    id: 'sus-gumus', type: 'sus', rarity: 'destansi', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Gümüş ve mavi', 'Silver and blue'),
    desc: SUS_DESC, bulbs: WARM, balls: [0x2a5bd7, 0xd6dbe4, 0x6a3fd0, 0xd6dbe4], tinsel: 0xd9dee6,
  },
  gece: {
    id: 'gece', type: 'gece', rarity: 'efsanevi', name: L('Yılbaşı gecesi', 'New Year’s Eve'), variant: L('Yıldız tozu', 'Stardust'),
    desc: GECE_DESC, bulbs: MULTI, balls: [0xc8141e, 0xe0a82a, 0x2a5bd7, 0xe0a82a, 0x1f7a3a], tinsel: 0xe2b23a,
  },
  geyik: {
    id: 'geyik', type: 'geyik', rarity: 'destansi', name: L('Ren geyiği', 'Reindeer'), variant: L('Kırmızı burun', 'Red nose'),
    desc: GEYIK_DESC, bulbs: [0xff2a1c], balls: [], tinsel: 0xe8b53c,
  },
  kizak: {
    id: 'kizak', type: 'kizak', rarity: 'efsanevi', name: L('Noel Baba’nın kızağı', 'Santa’s sleigh'), variant: L('Hediye çuvalı', 'Sack of presents'),
    desc: KIZAK_DESC, bulbs: WARM, balls: [0xc8141e, 0x1f7a3a, 0xe0a82a, 0x2a5bd7, 0xf4f1ea], tinsel: 0xe2b23a,
  },
};

/**
 * Ren geyiği görünümü verilen 24 avcı ve jet: destansı ya da efsanevi görünümü olmayanlar (üst görünümü ışık zinciri). Beaufighter
 * (kokpitin önünde boynuza yer yok), DDR MiG-15, F-84G ve MiG-9 dışarıda; her ülkeden 3–6 uçak.
 */
const REINDEER = new Set([
  'hurricane1', 'meteor3', 'meteor8', 'attacker', 'vampire',
  'bf109e', 'fw190a5', 'me262', 'me262u4', 'he162',
  'p51d', 'f6f5', 'f8f', 'f4u4', 'f80c', 'f86f',
  'mig3', 'la5fn', 'yak3', 'su9', 'mig15',
  'a6m5', 'f86f40', 'kikka',
]);

/** Noel Baba'nın kızağını taşıyabilecek büyük bombardıman uçağı (kanat açıklığı 24 m ve üstü). */
export function sleighFits(spec: AircraftSpec): boolean {
  return spec.role === 'bomber' && spec.span >= 24;
}

/** Kimlikten kararlı sayı (FNV-1a). */
function hash(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h;
}

const KURDELE = ['kurdele-kirmizi', 'kurdele-altin', 'kurdele-yesil'];
const ISIK = ['isik-renkli', 'isik-sicak', 'isik-kirmizi'];
const SUS = ['sus-altin', 'sus-gumus'];

/**
 * Uçağa uyan görünümler (basitten ayrıntılıya): biri alt basamaklardan, biri üst basamaklardan. Jete yalnız ışık (süs topları ve
 * yıldız ok kanatta ve ince kuyrukta yakışmıyor); büyük uçağa ve taarruz uçağına daha çok süs, avcıya daha çok ışık. Kimine
 * üçüncüsü: ren geyiği (`REINDEER`) ya da Noel Baba'nın kızağı (`sleighFits`).
 */
export function skinsFor(spec: AircraftSpec): SkinDef[] {
  const two = baseSkins(spec);
  if (REINDEER.has(spec.id)) two.push(SKINS.geyik);
  if (sleighFits(spec)) two.push(SKINS.kizak);
  return two;
}

function baseSkins(spec: AircraftSpec): SkinDef[] {
  const h = hash(spec.id);
  const low = [SKINS.kiragi, SKINS[KURDELE[(h >>> 6) % KURDELE.length]], SKINS.kar][(h >>> 2) % 3];
  const isik = SKINS[ISIK[h % ISIK.length]];
  const sus = SKINS[SUS[(h >>> 4) % SUS.length]];
  const r = ((h >>> 10) % 100) / 100;
  let high: SkinDef;
  if (spec.engine.kind === 'jet') high = isik;
  else if (spec.role === 'bomber' || spec.engine.count >= 2) high = r < 0.25 ? SKINS.gece : r < 0.75 ? sus : isik;
  else if (spec.role === 'attacker' || spec.role === 'diveBomber') high = r < 0.22 ? SKINS.gece : r < 0.72 ? sus : isik;
  else high = r < 0.2 ? SKINS.gece : r < 0.48 ? sus : isik;
  return [low, high];
}

/** Araştırma ağacındaki uçurulabilen uçaklar (görünümlerin ve sandığın evreni). */
export function skinPlanes(): AircraftSpec[] {
  return SPEC_LIST.filter((s) => {
    const node = aircraftNode(s.id);
    return !!node && !node.future && s.playable;
  });
}

/** Görünümün kaç uçakta bulunduğu (türüne göre; nadirlik değeri olarak kartta). */
export function skinCount(type: SkinType): number {
  return SPEC_LIST.filter((s) => s.playable && skinsFor(s).some((k) => k.type === type)).length;
}

// ------------------------------------------------------------------ kayıt (cihazda)

const KEY = 'warsim.gorunum';
const OWN_KEY = 'warsim.gorunum.sahip';
const BOX_KEY = 'warsim.kutu';

function read<T>(key: string, fallback: T): T {
  try {
    const raw = typeof localStorage !== 'undefined' ? localStorage.getItem(key) : null;
    const o = raw ? (JSON.parse(raw) as T) : null;
    return o && typeof o === 'object' ? o : fallback;
  } catch {
    return fallback;
  }
}

function write(key: string, v: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(v));
  } catch {
    /* gizli sekme: oturum boyunca bellekte kalır */
  }
}

let equipped: Record<string, string> = read(KEY, {});
let owned = loadOwned();
let version = 0;

/**
 * Sahip olunan görünümler ("uçak:görünüm"). Sandıktan önce erken erişimde bütün görünümler açıktı: ilk açılışta o sırada
 * kuşanılmış olanlar sahiplenilir (oyuncunun seçtiği görünüm kaybolmasın).
 */
function loadOwned(): Set<string> {
  const list = read<string[] | null>(OWN_KEY, null);
  if (Array.isArray(list)) return new Set(list.filter((x) => typeof x === 'string'));
  const s = new Set<string>();
  for (const [spec, skin] of Object.entries(equipped)) {
    const sp = SPECS[spec];
    if (sp && skinsFor(sp).some((k) => k.id === skin)) s.add(`${spec}:${skin}`);
  }
  if (typeof localStorage !== 'undefined') write(OWN_KEY, [...s]);
  return s;
}

function saveOwned(): void {
  write(OWN_KEY, [...owned]);
}

export function ownsSkin(specId: string, skinId: string): boolean {
  return owned.has(`${specId}:${skinId}`);
}

/** Sahip olunan görünüm sayısı ve bütün görünümlerin sayısı (uçak başına iki, kiminde üç). */
export function collection(): { have: number; total: number } {
  const planes = skinPlanes();
  let have = 0;
  let total = 0;
  for (const s of planes) {
    for (const k of skinsFor(s)) {
      total++;
      if (owned.has(`${s.id}:${k.id}`)) have++;
    }
  }
  return { have, total };
}

/** Uçağın seçili görünümü (yoksa, artık o uçağa ait değilse ya da sahip olunmuyorsa null). */
export function equippedSkin(spec: AircraftSpec): SkinDef | null {
  const id = equipped[spec.id];
  if (!id || !owned.has(`${spec.id}:${id}`)) return null;
  return skinsFor(spec).find((s) => s.id === id) ?? null;
}

export function equipSkin(specId: string, skinId: string | null): void {
  if (skinId && !owned.has(`${specId}:${skinId}`)) return;
  if (skinId) equipped[specId] = skinId;
  else delete equipped[specId];
  version++;
  write(KEY, equipped);
}

/** Seçimler her değiştiğinde artar (görünümler yeniden kurulur). */
export function skinVersion(): number {
  return version;
}

/** Görünümü seçili uçak sayısı (sahip olunanlar). */
export function equippedCount(): number {
  return Object.entries(equipped).filter(([s, k]) => owned.has(`${s}:${k}`)).length;
}

/** Başka sekmede değişen seçimler (aynı tarayıcıda iki sekme). */
export function reloadSkins(): void {
  equipped = read(KEY, {});
  owned = loadOwned();
  version++;
}

// ------------------------------------------------------------------ yılbaşı ikmal sandığı

/**
 * Sandık sayaçları: açılan sandık ve her güvencenin son karşılanışından beri açılan. Kurallar ("tamamen rastgele değil"):
 *  - Basamak olasılıkla seçilir (`RARITY.odds`); ama `PITY` kadar sandıkta en az bir kez nadir, destansı ve efsanevi garanti.
 *  - Sahip olunan görünüm bir daha çıkmaz; basamakta sahip olunmayan kalmadıysa önce bir alt, sonra bir üst basamak.
 *  - Uçak seçiminde oyuncunun ülkesinin uçakları üç kat ağır (ana menüde seçili ülke).
 * Sandık mağazadan alınır (`buyCrates`), açılınca biri harcanır. Erken erişim denemesinde ücretsiz ve cihazda tutulur; ödeme sistemine
 * (Polar) bağlı değil (kullanıcı kararı 2026-12-10: fiyat herkese açılırken belirlenecek).
 */
export interface BoxState {
  opened: number;
  /** Basamağa göre son garantiden beri açılan sandık (nadir, destansı, efsanevi). */
  since: { nadir: number; destansi: number; efsanevi: number };
  /** Alınmış, henüz açılmamış sandık. */
  stock: number;
}

/** Mağazadaki teklifler (adet). Fiyat yok: deneme süresince ücretsiz. */
export const CRATE_OFFERS = [1, 5] as const;

export const PITY = { nadir: 6, destansi: 15, efsanevi: 50 } as const;

let box: BoxState = loadBox();

function loadBox(): BoxState {
  const b = read<Partial<BoxState>>(BOX_KEY, {});
  const s = b.since ?? { nadir: 0, destansi: 0, efsanevi: 0 };
  return {
    opened: Number(b.opened) || 0,
    since: { nadir: Number(s.nadir) || 0, destansi: Number(s.destansi) || 0, efsanevi: Number(s.efsanevi) || 0 },
    stock: Math.max(0, Math.floor(Number(b.stock) || 0)),
  };
}

/** Mağaza: sandık al (deneme: ücretsiz). */
export function buyCrates(n: number): void {
  box.stock += Math.max(0, Math.floor(n));
  write(BOX_KEY, box);
  version++;
}

export function boxState(): BoxState {
  return box;
}

export interface BoxDrop {
  spec: AircraftSpec;
  skin: SkinDef;
  /** Garanti mi yaptı (kartta "garanti" yazar). */
  pity: boolean;
}

/** Bir sandık aç: bir sandık harcanır, sonuç sahiplenilir, sayaçlar ilerler. Sandık yoksa ya da her şey sendeyse null (hiçbiri değişmez). */
export function openBox(nation?: NationId, rnd: () => number = Math.random): BoxDrop | null {
  if (box.stock <= 0) return null;
  const planes = skinPlanes();
  const pool = new Map<Rarity, { spec: AircraftSpec; skin: SkinDef }[]>(RARITIES.map((r) => [r, []]));
  for (const spec of planes) for (const skin of skinsFor(spec)) if (!owned.has(`${spec.id}:${skin.id}`)) pool.get(skin.rarity)!.push({ spec, skin });
  if (![...pool.values()].some((l) => l.length)) return null;
  // Basamak: garanti önce (en yükseği), yoksa olasılık
  let tier: Rarity | null = null;
  let pity = false;
  for (const r of ['efsanevi', 'destansi', 'nadir'] as const) {
    // Garanti en az o basamak: o ve üstünde çıkmamış görünümü kalanlar arasında olasılıkla (altına inilmez; hiç kalmadıysa sıradaki garanti)
    const up = RARITIES.slice(RARITIES.indexOf(r)).filter((x) => pool.get(x)!.length);
    if (box.since[r] + 1 >= PITY[r] && up.length) {
      const sum = up.reduce((a, x) => a + RARITY[x].odds, 0);
      let k = rnd() * sum;
      tier = up.find((x) => (k -= RARITY[x].odds) < 0) ?? up[up.length - 1];
      pity = true;
      break;
    }
  }
  if (!tier) {
    let k = rnd();
    tier = RARITIES.find((x) => (k -= RARITY[x].odds) < 0) ?? 'yaygin';
  }
  // Basamakta sahip olunmayan kalmadıysa en yakın basamak (önce aşağı)
  const i0 = RARITIES.indexOf(tier);
  const order = [i0, ...[1, 2, 3, 4].flatMap((d) => [i0 - d, i0 + d])].filter((i) => i >= 0 && i < RARITIES.length);
  const at = order.map((i) => RARITIES[i]).find((r) => pool.get(r)!.length)!;
  const list = pool.get(at)!;
  const origin = nationOf(nation)?.origin;
  const weight = (x: { spec: AircraftSpec }) => (origin && x.spec.origin === origin ? 3 : 1);
  let k = rnd() * list.reduce((a, x) => a + weight(x), 0);
  const pick = list.find((x) => (k -= weight(x)) < 0) ?? list[list.length - 1];
  // Sayaçlar: çıkan basamak ve altındaki garantiler sıfırlanır
  const rank = RARITY[at].rank;
  box.opened++;
  box.stock--;
  for (const r of ['nadir', 'destansi', 'efsanevi'] as const) box.since[r] = rank >= RARITY[r].rank ? 0 : box.since[r] + 1;
  write(BOX_KEY, box);
  owned.add(`${pick.spec.id}:${pick.skin.id}`);
  saveOwned();
  version++;
  return { spec: pick.spec, skin: pick.skin, pity };
}

/** Deneme (erken erişim): bütün görünümler, sayaçlar ve alınmış sandıklar sıfırlanır, kuşanılanlar çıkarılır. */
export function resetBoxes(): void {
  owned = new Set();
  equipped = {};
  box = { opened: 0, since: { nadir: 0, destansi: 0, efsanevi: 0 }, stock: 0 };
  write(OWN_KEY, []);
  write(KEY, equipped);
  write(BOX_KEY, box);
  version++;
}

/** Deneme (erken erişim): bütün görünümler sahiplenilir. */
export function unlockAllSkins(): void {
  for (const s of skinPlanes()) for (const k of skinsFor(s)) owned.add(`${s.id}:${k.id}`);
  saveOwned();
  version++;
}
