// Yılbaşı görünümleri (2026-12-10; kullanıcı isteği: ana menüde özelleştirme yeri, her uçağa yılbaşı görünümü, nadirlik değeri, uçak
// başına en çok 2 görünüm, "bol bol oluştur"; ardından "sadece boya yapma": ışıklı ve ayrıntılı 3B süsler). Günlük mağazadan hangar
// anahtarıyla alınır (net/shop.ts, ui/shop.ts). Beş nadirlik basamağı, basit olan ucuz, ayrıntılı 3B olan pahalı:
//   - Kırağı (yaygın): üst yüzeyler ve kenarlar ince buz kristalleriyle kaplı (yalnız kaplama, süs yok).
//   - Hediye kurdelesi (sıradışı): gövdeye sarılmış saten kurdele, sırtta fiyonk, rüzgârda uçuşan iki uç.
//   - Karlı sabah (sıradışı): üst yüzeylerde kar, kanat ve kuyruk firar kenarlarından buz sarkıtları.
//   - Işık zinciri (nadir): kanatların, kuyruğun ve gövde sırtının boyunca yanıp sönen ampuller; gece uzaktan parlar.
//   - Yılbaşı süsleri (destansı): gövdeye sarılmış sim, kanat altında toplar, kuyrukta yıldız, burunda çelenk, hücum kenarında ışık.
//   - Yılbaşı gecesi (efsanevi): hepsi bir arada: kar ve buz sarkıtları, her kenarda renkli ışıklar, sim, toplar, çelenk, yıldız.
//     Bu görünümdeki uçak düşerken patlamasına havai fişekler karışır (render/festiveFx.ts).
// Her uçağa iki görünüm (`ruleLooks`): biri alt basamaklardan (kırağı, kurdele ya da kar), biri üst basamaklardan (ışık, süs ya da
// gece; jetlere yalnız ışık). Hangi uçakta hangisinin olduğu net/looks.ts'teki tablodadır (`LOOK_TABLE`), bu kural yalnız yeni uçağın
// satırını üretir. Sahip olunanlar ve seçimler hesaptadır (looksSync.ts verir); oyunda oyuncunun kendi uçaklarına uygulanır
// (render/festive.ts).
// Kimi uçağa üçüncü görünüm (2026-12-11, kullanıcı isteği):
//   - Ren geyiği (destansı): burnun üstünde dallı boynuzlar, boynuzlarda küçük altın çanlar, yanıp sönen kırmızı burun (gece
//     uzaktan parlar). Destansı ya da efsanevi görünümü hiç olmayan 24 avcı ve jet (`REINDEER`; deri koşum yok, kullanıcı kararı).
//   - Noel Baba'nın kızağı (efsanevi): yalnız büyük bombardıman uçaklarında (kanat açıklığı 24 m ve üstü); sırtta kızıl-altın
//     kızak, hediye çuvalı, fenerler, çanlar; hücum kenarında sıcak ışıklar. Uçağın altına bir şey konmaz (park, kalkış, bomba
//     bölmesi, taretler serbest). Düşerken patlamasından hediyeler ve altın yıldız tozu saçılır.
// Boya görünümleri (2026-12-27, kullanıcı isteği: "bunlar birer skin olsunlar"; sıradışı): uçağın kendi boyası süssüz, süslü boyası ayrı bir
// görünüm. Süs, ışık ve kar yok; yalnız kaplamanın dokusu değişir (models.ts paintMaterial, dosyası <tür>-<paint>), yılbaşıyla ilgisi yok:
//   - Kızıl diş (Batı Alman F-84F'i): köpekbalığı ağzı ve göz, kırmızı halkalar, uçlar ve kuyruk çizgileri.
//   - Yaban arısı (CL-13 Sabre): sarı burun ve kuyruk önü, beyaz kenarlı kara dişler.
// Yalnız kendi uçağında bulunur (`PAINT`).

import { SPEC_LIST, type AircraftSpec } from './sim/aircraft/specs';
import { aircraftNode } from './sim/tech';
import { L } from './i18n';
import { LOOK_RARITY, LOOK_TABLE, RARITIES, lookKey, type Rarity } from './net/looks';

export { RARITIES, type Rarity };
export type SkinType = 'kiragi' | 'kurdele' | 'kar' | 'isik' | 'sus' | 'gece' | 'geyik' | 'kizak' | 'boya';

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
  /** Boya görünümünde boyanın dosya eki (models.ts paintMaterial); öbürlerinde yok. */
  paint?: string;
}

/** Basamakların adı, sırası ve rengi (kartta ve künyede). */
export const RARITY: Record<Rarity, { name: string; rank: number; color: string }> = {
  yaygin: { name: L('Yaygın', 'Common'), rank: 1, color: '#cfe0f2' },
  siradisi: { name: L('Sıradışı', 'Uncommon'), rank: 2, color: '#63d68a' },
  nadir: { name: L('Nadir', 'Rare'), rank: 3, color: '#4f8dff' },
  destansi: { name: L('Destansı', 'Epic'), rank: 4, color: '#b46cff' },
  efsanevi: { name: L('Efsanevi', 'Legendary'), rank: 5, color: '#ffc43d' },
};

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

const DEFS: Record<string, Omit<SkinDef, 'rarity'>> = {
  kiragi: {
    id: 'kiragi', type: 'kiragi', name: L('Kırağı', 'Hoarfrost'), variant: L('Buz kristalleri', 'Ice crystals'),
    desc: KIRAGI_DESC, bulbs: [], balls: [], tinsel: 0,
  },
  'kurdele-kirmizi': {
    id: 'kurdele-kirmizi', type: 'kurdele', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Kırmızı', 'Red'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0xc8182a, 0xf2c94c],
  },
  'kurdele-altin': {
    id: 'kurdele-altin', type: 'kurdele', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Altın', 'Gold'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0xe0a82a, 0xfff1b8],
  },
  'kurdele-yesil': {
    id: 'kurdele-yesil', type: 'kurdele', name: L('Hediye kurdelesi', 'Gift ribbon'), variant: L('Yeşil ve kırmızı', 'Green and red'),
    desc: KURDELE_DESC, bulbs: [], balls: [], tinsel: 0, ribbon: [0x1f7a3a, 0xd42a2a],
  },
  kar: {
    id: 'kar', type: 'kar', name: L('Karlı sabah', 'Snowy morning'), variant: L('Kar ve buz', 'Snow and ice'),
    desc: KAR_DESC, bulbs: [], balls: [], tinsel: 0,
  },
  'boya-kizildis': {
    id: 'boya-kizildis', type: 'boya', paint: 'kizildis', name: L('Kızıl diş', 'Red fang'), variant: L('Köpekbalığı ağzı', 'Shark mouth'),
    desc: L('Burnunda iri dişli kırmızı bir köpekbalığı ağzı ve mavi gözler; gövdesinde iki kırmızı halka, kanat ve kuyruk uçları kırmızı, dikey kuyruğunda yıldızlar, bir kuş ve çizgiler.',
      'A red shark mouth full of teeth and blue eyes on the nose; two red bands round the fuselage, red wing and tail tips, and stars, a bird and stripes on the fin.'),
    bulbs: [], balls: [], tinsel: 0,
  },
  'boya-yabanarisi': {
    id: 'boya-yabanarisi', type: 'boya', paint: 'yabanarisi', name: L('Yaban arısı', 'Wasp'), variant: L('Sarı ve siyah', 'Yellow and black'),
    desc: L('Hava girişinin çevresinde sarı halka, arkasına uzanan beyaz kenarlı kara dişler; dikey kuyruğun önü sarı, ardında aynı dişler sıralanıyor.',
      'A yellow ring round the intake with white-edged black teeth sweeping back from it; the fin has a yellow leading edge with the same teeth lined up behind it.'),
    bulbs: [], balls: [], tinsel: 0,
  },
  'boya-ormansisi': {
    id: 'boya-ormansisi', type: 'boya', paint: 'ormansisi', name: L('Orman sisi', 'Forest mist'), variant: L('Yeşil ve gri', 'Green and grey'),
    desc: L('Üstü zeytin yeşili ve gri iri lekeli, altı açık gri örtme boyası; burnun üstü koyu, dikey kuyruğunda bayrak ve sarı yıldırımlı mavi haç arması.',
      'Camouflage in large olive green and grey patches above and light grey below; the top of the nose is dark, and the fin carries the flag and a blue cross badge with a yellow lightning bolt.'),
    bulbs: [], balls: [], tinsel: 0,
  },
  'boya-karaoklar': {
    id: 'boya-karaoklar', type: 'boya', paint: 'karaoklar', name: L('Kara oklar', 'Black arrows'), variant: L('Parlak siyah', 'Gloss black'),
    desc: L('Gösteri ekibi boyası: baştan sona parlak siyah; beyaz halkalı rozetler, dikey kuyruğunda eğik mavi, beyaz ve kırmızı bayrak.',
      'A display team scheme: gloss black from nose to tail, with white-ringed roundels and a slanted blue, white and red flash on the fin.'),
    bulbs: [], balls: [], tinsel: 0,
  },
  'boya-deneysel': {
    id: 'boya-deneysel', type: 'boya', paint: 'deneysel', name: L('Deneysel', 'Experimental'), variant: L('Açık mavi ve beyaz', 'Light blue and white'),
    desc: L('Deneme uçağı boyası: baştan sona açık mavi; sırt çıkıntısı ve dikey kuyruk kırık beyaz, burnun üstü ve hücum kenarları koyu gri.',
      'A trials aircraft scheme: light blue all over, with an off-white spine and fin and dark grey on top of the nose and along the leading edges.'),
    bulbs: [], balls: [], tinsel: 0,
  },
  'isik-renkli': {
    id: 'isik-renkli', type: 'isik', name: L('Işık zinciri', 'String lights'), variant: L('Renkli', 'Multicolour'),
    desc: ISIK_DESC, bulbs: MULTI, balls: [], tinsel: 0,
  },
  'isik-sicak': {
    id: 'isik-sicak', type: 'isik', name: L('Işık zinciri', 'String lights'), variant: L('Sıcak beyaz', 'Warm white'),
    desc: ISIK_DESC, bulbs: WARM, balls: [], tinsel: 0,
  },
  'isik-kirmizi': {
    id: 'isik-kirmizi', type: 'isik', name: L('Işık zinciri', 'String lights'), variant: L('Kırmızı ve yeşil', 'Red and green'),
    desc: ISIK_DESC, bulbs: RED_GREEN, balls: [], tinsel: 0,
  },
  'sus-altin': {
    id: 'sus-altin', type: 'sus', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Kırmızı ve altın', 'Red and gold'),
    desc: SUS_DESC, bulbs: WARM, balls: [0xc8141e, 0xe0a82a, 0xc8141e, 0x1f7a3a], tinsel: 0xe2b23a,
  },
  'sus-gumus': {
    id: 'sus-gumus', type: 'sus', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Gümüş ve mavi', 'Silver and blue'),
    desc: SUS_DESC, bulbs: WARM, balls: [0x2a5bd7, 0xd6dbe4, 0x6a3fd0, 0xd6dbe4], tinsel: 0xd9dee6,
  },
  gece: {
    id: 'gece', type: 'gece', name: L('Yılbaşı gecesi', 'New Year’s Eve'), variant: L('Yıldız tozu', 'Stardust'),
    desc: GECE_DESC, bulbs: MULTI, balls: [0xc8141e, 0xe0a82a, 0x2a5bd7, 0xe0a82a, 0x1f7a3a], tinsel: 0xe2b23a,
  },
  geyik: {
    id: 'geyik', type: 'geyik', name: L('Ren geyiği', 'Reindeer'), variant: L('Kırmızı burun', 'Red nose'),
    desc: GEYIK_DESC, bulbs: [0xff2a1c], balls: [], tinsel: 0xe8b53c,
  },
  kizak: {
    id: 'kizak', type: 'kizak', name: L('Noel Baba’nın kızağı', 'Santa’s sleigh'), variant: L('Hediye çuvalı', 'Sack of presents'),
    desc: KIZAK_DESC, bulbs: WARM, balls: [0xc8141e, 0x1f7a3a, 0xe0a82a, 0x2a5bd7, 0xf4f1ea], tinsel: 0xe2b23a,
  },
};

export const SKINS: Record<string, SkinDef> = Object.fromEntries(
  Object.entries(DEFS).map(([id, d]) => [id, { ...d, rarity: LOOK_RARITY[id] }]),
);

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

/** Boya görünümü olan uçaklar: kendi boyası süssüz, süslüsü burada (dokusu yalnız o uçak için pişmiş). */
const PAINT: Readonly<Record<string, readonly string[]>> = { f84fde: ['boya-kizildis'], cl13: ['boya-yabanarisi', 'boya-ormansisi'], hunterf6: ['boya-karaoklar'], scimitar: ['boya-deneysel'] };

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

/** Uçağın görünümleri, basitten ayrıntılıya. Tablodaki uçakta sabit; tabloya henüz girmemiş uçakta kuraldan. */
export function skinsFor(spec: AircraftSpec): SkinDef[] {
  const row = LOOK_TABLE[spec.id];
  return (row ? row.slice(1) : ruleLooks(spec)).map((id) => SKINS[id]);
}

/**
 * Yeni uçağa görünüm seçme kuralı (tablonun satırını bu üretir; tools/sim/gorunum_tablosu.ts): biri alt basamaklardan, biri üst
 * basamaklardan. Jete yalnız ışık (süs topları ve yıldız ok kanatta ve ince kuyrukta yakışmıyor); büyük uçağa ve taarruz uçağına
 * daha çok süs, avcıya daha çok ışık. Kimine üçüncüsü: ren geyiği (`REINDEER`) ya da Noel Baba'nın kızağı (`sleighFits`).
 */
export function ruleLooks(spec: AircraftSpec): string[] {
  const h = hash(spec.id);
  const low = ['kiragi', KURDELE[(h >>> 6) % KURDELE.length], 'kar'][(h >>> 2) % 3];
  const isik = ISIK[h % ISIK.length];
  const sus = SUS[(h >>> 4) % SUS.length];
  const r = ((h >>> 10) % 100) / 100;
  let high: string;
  if (spec.engine.kind === 'jet') high = isik;
  else if (spec.role === 'bomber' || spec.engine.count >= 2) high = r < 0.25 ? 'gece' : r < 0.75 ? sus : isik;
  else if (spec.role === 'attacker' || spec.role === 'diveBomber') high = r < 0.22 ? 'gece' : r < 0.72 ? sus : isik;
  else high = r < 0.2 ? 'gece' : r < 0.48 ? sus : isik;
  return [low, ...(PAINT[spec.id] ?? []), high, ...(REINDEER.has(spec.id) ? ['geyik'] : []), ...(sleighFits(spec) ? ['kizak'] : [])];
}

/** Araştırma ağacındaki uçurulabilen uçaklar (görünümü olanlar). */
export function skinPlanes(): AircraftSpec[] {
  return SPEC_LIST.filter((s) => {
    const node = aircraftNode(s.id);
    return !!node && !node.future && s.playable;
  });
}

/** Görünümün kaç uçakta bulunduğu (türüne göre, boya görünümünde kendisi; nadirlik değeri olarak kartta). */
export function skinCount(skin: SkinDef): number {
  return SPEC_LIST.filter((s) => s.playable && skinsFor(s).some((k) => (skin.paint ? k.id === skin.id : k.type === skin.type))).length;
}

// ------------------------------------------------------------------ sahiplik ve seçimler

// Hesap açılınca gelir (adoptLooks); misafirde boş
let equipped: Record<string, string> = {};
let owned = new Set<string>();
let version = 0;

/** Hesabın görünümleri ve seçimleri geldi (looksSync.ts). */
export function adoptLooks(list: Iterable<string>, worn: Readonly<Record<string, string>>): void {
  owned = new Set(list);
  equipped = { ...worn };
  version++;
}

/** Seçim değişince haber verilir (looksSync.ts hesaba yazar); görünüm boşsa çıkarıldı. */
let onEquip: ((plane: string, look: string) => void) | null = null;
export function watchEquip(fn: (plane: string, look: string) => void): void {
  onEquip = fn;
}

export function ownsSkin(specId: string, skinId: string): boolean {
  return owned.has(lookKey(specId, skinId));
}

/** Sahip olunan görünüm sayısı ve bütün görünümlerin sayısı (uçak başına iki ya da üç). */
export function collection(): { have: number; total: number } {
  const planes = skinPlanes();
  let have = 0;
  let total = 0;
  for (const s of planes) {
    for (const k of skinsFor(s)) {
      total++;
      if (ownsSkin(s.id, k.id)) have++;
    }
  }
  return { have, total };
}

/** Uçağın seçili görünümü (yoksa, artık o uçağa ait değilse ya da sahip olunmuyorsa null). */
export function equippedSkin(spec: AircraftSpec): SkinDef | null {
  const id = equipped[spec.id];
  if (!id || !ownsSkin(spec.id, id)) return null;
  return skinsFor(spec).find((s) => s.id === id) ?? null;
}

export function equipSkin(specId: string, skinId: string | null): void {
  if (skinId && !ownsSkin(specId, skinId)) return;
  if (skinId) equipped[specId] = skinId;
  else delete equipped[specId];
  version++;
  onEquip?.(specId, skinId ?? '');
}

/** Seçimler her değiştiğinde artar (görünümler yeniden kurulur). */
export function skinVersion(): number {
  return version;
}

/** Görünümü seçili uçak sayısı (sahip olunanlar). */
export function equippedCount(): number {
  return Object.entries(equipped).filter(([s, k]) => ownsSkin(s, k)).length;
}
