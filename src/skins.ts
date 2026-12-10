// Yılbaşı görünümleri (erken erişim, 2026-12-10; kullanıcı isteği: ana menüde özelleştirme yeri, her uçağa yılbaşı görünümü,
// 2–3 tür, nadirlik değeri, uçak başına en çok 2 görünüm, "bol bol oluştur"; ardından "sadece boya yapma": ışıklı ve ayrıntılı
// 3B süsler). Üç tür, hepsi gerçek geometri taşır:
//   - Karlı sabah (yaygın): üst yüzeylerde kar, kanat ve kuyruk firar kenarlarından buz sarkıtları.
//   - Işık zinciri (nadir): kanatların, kuyruğun ve gövde sırtının boyunca yanıp sönen ampuller; gece uzaktan parlar.
//   - Yılbaşı süsleri (efsanevi): gövdeye sarılmış sim, kanat altında toplar, dikey kuyrukta yıldız, burunda çelenk, hücum
//     kenarında sıcak ışıklar.
// Her uçağa kendine uyan iki görünüm (`skinsFor`): küçük avcıya ve jete kar ve ışık, büyük uçağa ışık ve süs, taarruz ve pike
// uçağına kar ve süs; avcıların üçte birine ışık ve süs. Renkler uçağın kimliğinden. Seçilen görünüm cihazda saklanır
// (`warsim.gorunum`); oyunda oyuncunun kendi uçaklarına uygulanır (render/festive.ts). Etkinlik hazırlığı: erken erişimde
// bütün görünümler açık; nasıl kazanılacağı sonra.

import { SPEC_LIST, type AircraftSpec } from './sim/aircraft/specs';
import { L } from './i18n';

export type SkinType = 'kar' | 'isik' | 'sus';
export type Rarity = 'yaygin' | 'nadir' | 'efsanevi';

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
  /** Süs topları ve sim (yalnız süslü türde). */
  balls: number[];
  tinsel: number;
}

export const RARITY: Record<Rarity, { name: string; rank: number }> = {
  yaygin: { name: L('Yaygın', 'Common'), rank: 1 },
  nadir: { name: L('Nadir', 'Rare'), rank: 2 },
  efsanevi: { name: L('Efsanevi', 'Legendary'), rank: 3 },
};

const MULTI = [0xff3b30, 0x2fd35c, 0x3d7bff, 0xffb020, 0xff4fc8];
const WARM = [0xffd08a];
const RED_GREEN = [0xff3326, 0x28d050];

const KAR_DESC = L('Gece kar yağmış: kanatların, gövdenin ve kuyruğun üstü bembeyaz, firar kenarlarından buz sarkıtları sarkıyor.',
  'It snowed overnight: the tops of the wings, fuselage and tail are white, and icicles hang from the trailing edges.');
const ISIK_DESC = L('Kanatların ve kuyruğun hücum kenarı, dikey kuyruk ve gövde sırtı boyunca ampuller. Yanıp söner, gece uzaktan parlar.',
  'Bulbs along the leading edges of the wings and tail, up the fin and along the spine. They twinkle and glow from afar at night.');
const SUS_DESC = L('Gövdeye sarılmış sim, kanat altında asılı toplar, dikey kuyrukta parlayan yıldız, burnun iki yanında çelenk ve hücum kenarında sıcak ışıklar.',
  'Tinsel wound round the fuselage, baubles hanging under the wings, a shining star on the fin, a wreath either side of the nose and warm lights along the leading edges.');

export const SKINS: Record<string, SkinDef> = {
  kar: {
    id: 'kar', type: 'kar', rarity: 'yaygin', name: L('Karlı sabah', 'Snowy morning'), variant: L('Kar ve buz', 'Snow and ice'),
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
    id: 'sus-altin', type: 'sus', rarity: 'efsanevi', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Kırmızı ve altın', 'Red and gold'),
    desc: SUS_DESC, bulbs: WARM, balls: [0xc8141e, 0xe0a82a, 0xc8141e, 0x1f7a3a], tinsel: 0xe2b23a,
  },
  'sus-gumus': {
    id: 'sus-gumus', type: 'sus', rarity: 'efsanevi', name: L('Yılbaşı süsleri', 'Christmas ornaments'), variant: L('Gümüş ve mavi', 'Silver and blue'),
    desc: SUS_DESC, bulbs: WARM, balls: [0x2a5bd7, 0xd6dbe4, 0x6a3fd0, 0xd6dbe4], tinsel: 0xd9dee6,
  },
};

/** Kimlikten kararlı sayı (FNV-1a). */
function hash(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h;
}

const ISIK = ['isik-renkli', 'isik-sicak', 'isik-kirmizi'];
const SUS = ['sus-altin', 'sus-gumus'];

/** Uçağa uyan iki görünüm (yaygından efsaneviye). */
export function skinsFor(spec: AircraftSpec): SkinDef[] {
  const h = hash(spec.id);
  const isik = SKINS[ISIK[h % ISIK.length]];
  const sus = SKINS[SUS[(h >>> 4) % SUS.length]];
  const kar = SKINS.kar;
  if (spec.engine.kind === 'jet') return [kar, isik];
  if (spec.role === 'bomber' || spec.engine.count >= 2) return [isik, sus];
  if (spec.role === 'attacker' || spec.role === 'diveBomber') return [kar, sus];
  return (h >>> 8) % 3 === 0 ? [isik, sus] : [kar, isik];
}

/** Görünümün kaç uçakta bulunduğu (türüne göre; nadirlik değeri olarak kartta). */
export function skinCount(type: SkinType): number {
  return SPEC_LIST.filter((s) => s.playable && skinsFor(s).some((k) => k.type === type)).length;
}

const KEY = 'warsim.gorunum';
let equipped: Record<string, string> = load();
let version = 0;

function load(): Record<string, string> {
  try {
    const raw = typeof localStorage !== 'undefined' ? localStorage.getItem(KEY) : null;
    const o = raw ? (JSON.parse(raw) as Record<string, string>) : {};
    return o && typeof o === 'object' ? o : {};
  } catch {
    return {};
  }
}

/** Uçağın seçili görünümü (yoksa ya da artık o uçağa ait değilse null). */
export function equippedSkin(spec: AircraftSpec): SkinDef | null {
  const id = equipped[spec.id];
  if (!id) return null;
  return skinsFor(spec).find((s) => s.id === id) ?? null;
}

export function equipSkin(specId: string, skinId: string | null): void {
  if (skinId) equipped[specId] = skinId;
  else delete equipped[specId];
  version++;
  try {
    localStorage.setItem(KEY, JSON.stringify(equipped));
  } catch {
    /* gizli sekme: oturum boyunca bellekte kalır */
  }
}

/** Seçimler her değiştiğinde artar (görünümler yeniden kurulur). */
export function skinVersion(): number {
  return version;
}

/** Görünümü seçili uçak sayısı. */
export function equippedCount(): number {
  return Object.keys(equipped).length;
}

/** Başka sekmede değişen seçimler (aynı tarayıcıda iki sekme). */
export function reloadSkins(): void {
  equipped = load();
  version++;
}
