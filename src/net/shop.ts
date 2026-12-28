// Günlük mağaza (2026-12-17, kullanıcı): her gün dört görünüm, hangar anahtarıyla alınır. Sunucu ve oyun ortak; saf veri ve hesap:
// DOM'a, çeviriye, uçak katalogına bağlanmaz.
//
// Kurallar:
//  - Dördü rastgele ülkelerin rastgele uçaklarına (2026-12-17 gece; önce yalnız oyuncunun ülkesindendi). Aynı gün herkes aynı dördünü
//    görür, satın alınan şey baştan bellidir (rastgele sandık yok).
//  - Günde bir kez bedava yenileme: ikinci dörtlü (`roll` 1) de herkes için aynı. Parayla yenileme yok.
//  - İkisi üst basamaklardan (nadir, destansı, efsanevi), ikisi alttan (yaygın, sıradışı). Aynı gün bir uçak iki kez gelmez; dörtlünün
//    içinde aynı ülke ve aynı türden iki görünüm (ör. iki kurdele) başka seçenek varken gelmez.
//  - Bütün görünümler bir kez gelmeden hiçbiri yeniden gelmez (üst ve alt basamaklar ayrı döner).
//  - Gün Türkiye saatiyle döner (günlük görevlerle aynı an).
//
// Sıra ilk günden (EPOCH) başlayarak tek tek yürütülür. Yayından sonra tabloya (looks.ts LOOK_TABLE) eklenen uçak, LOOK_FROM'daki günü
// gelince desteye karışır; önceki günlerin dörtlüleri aynı kalır.

import { LOOK_FROM, LOOK_RARITY, LOOK_TABLE, RARITIES, lookKey, type Rarity } from './looks';

export const SHOP_SLOTS = 4;
/** Günde bedava yenileme sayısı. */
export const SHOP_ROLLS = 1;
/** Görünümün fiyatı, hangar anahtarıyla (2026-12-17, kullanıcı). */
export const KEY_COST: Readonly<Record<Rarity, number>> = { yaygin: 1, siradisi: 2, nadir: 3, destansi: 3, efsanevi: 4 };
/**
 * Hoş geldin hediyesi (2026-12-21, kullanıcı: "oyuna giren herkese 5 anahtar"): ana oyunda her hesaba bir kez, görevler sunucudan ilk
 * istendiğinde (worker/index.ts welcomeGift). Erken erişimin ayrı cüzdanına verilmez (orada her hesaba 30).
 */
export const WELCOME_KEYS = 5;

const DAY = 86_400_000;
/** Türkiye saati: UTC+3, yaz saati yok. */
const ZONE = 3 * 3_600_000;
/** Sıranın başladığı gün: 17 Aralık 2026. */
const EPOCH = Math.floor((Date.UTC(2026, 11, 17) + ZONE) / DAY);

export const shopDay = (now = Date.now()): number => Math.floor((now + ZONE) / DAY);
/** Sıradaki dörtlünün geleceği an (ms). */
export const shopDayEnd = (day: number): number => (day + 1) * DAY - ZONE;

export interface ShopOffer {
  /** Uçağın kimliği (specs.ts). */
  spec: string;
  /** Görünümün kimliği (skins.ts). */
  skin: string;
  rarity: Rarity;
}

/** Uçağın ülkesi (nations.ts kimliği). */
export const offerNation = (o: ShopOffer): string => LOOK_TABLE[o.spec][0];
/** Görünümün türü ("kurdele-kirmizi" → "kurdele"). */
const typeOf = (skin: string): string => skin.split('-')[0];

/** Tohumlu rastgele (mulberry32). */
function seeded(a: number): () => number {
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Karılmış deste: sırayla verilir, biri günün kurallarına uymazsa öne bekletilir; bitince yeniden karılır. */
class Deck {
  private queue: ShopOffer[] = [];
  private last: ShopOffer[] = [];

  constructor(private readonly all: ShopOffer[], private readonly rnd: () => number) {}

  /** Dörtlüye (set) ve o gün çıkanlara (today) uyan ilk görünüm: önce başka ülke ve başka tür, yoksa yalnız biri, yoksa başka uçak. */
  draw(set: ShopOffer[], today: ShopOffer[]): ShopOffer | null {
    const plane = (o: ShopOffer) => ![...set, ...today].some((x) => x.spec === o.spec);
    const nation = (o: ShopOffer) => !set.some((x) => offerNation(x) === offerNation(o));
    const type = (o: ShopOffer) => !set.some((x) => typeOf(x.skin) === typeOf(o.skin));
    const tests = [(o: ShopOffer) => plane(o) && nation(o) && type(o), (o: ShopOffer) => plane(o) && nation(o), (o: ShopOffer) => plane(o) && type(o), plane];
    const find = (from: typeof tests) => {
      for (const t of from) {
        const i = this.queue.findIndex(t);
        if (i >= 0) return i;
      }
      return -1;
    };
    // Destenin sonuna gelince kalan bir iki kart kurala uymuyorsa yeni tur karılır
    let i = find(tests.slice(0, this.queue.length > SHOP_SLOTS * 2 ? 4 : 1));
    if (i < 0) {
      this.refill();
      i = find(tests);
    }
    if (i < 0) return null;
    const [o] = this.queue.splice(i, 1);
    this.last = [...this.last, o].slice(-Math.floor(this.all.length / 3));
    return o;
  }

  /** Yeni görünümleri desteye kat: bu turda sırası gelmemişlerin arasına dağılır. */
  add(cards: ShopOffer[], rnd: () => number): void {
    this.all.push(...cards);
    if (this.queue.length) for (const c of cards) this.queue.splice(Math.floor(rnd() * (this.queue.length + 1)), 0, c);
  }

  /** Yeni tur: son günlerde görünenler ve sırası henüz gelmeyen bekleyenler destenin sonuna gider (kısa arayla yeniden gelmesin). */
  private refill(): void {
    const deck = [...this.all];
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(this.rnd() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }
    const seen = new Set([...this.last, ...this.queue]);
    this.queue.push(...deck.filter((o) => !seen.has(o)), ...deck.filter((o) => seen.has(o)));
  }
}

const HIGH: readonly Rarity[] = ['nadir', 'destansi', 'efsanevi'];

/** Deste gün gün yürütülür ve sonuç saklanır: aynı oturumda sonraki günler kaldığı yerden sürer. */
const days: ShopOffer[][][] = [];
let decks: { high: Deck; low: Deck } | null = null;
/** Uçağın görünümleri; kendi günü olan görünüm (LOOK_FROM "uçak:görünüm") bunlara girmez, o anahtarla tek başına gelir. */
const cardsOf = (id: string): ShopOffer[] => {
  const [spec, only] = id.split(':');
  return LOOK_TABLE[spec].slice(1).filter((skin) => (only ? skin === only : !LOOK_FROM[lookKey(spec, skin)])).map((skin): ShopOffer => ({ spec, skin, rarity: LOOK_RARITY[skin] }));
};
const isHigh = (o: ShopOffer): boolean => HIGH.includes(o.rarity);
/** YYYY-AA-GG → gün sayısı (shopDay ile aynı). */
const dayOf = (s: string): number => Date.parse(`${s}T00:00:00Z`) / DAY;

/** O günün dörtlüsü, en nadirden en yaygına. roll: 0 günün ilk dörtlüsü, 1 yenilenince gelen. */
export function dailyOffers(day = shopDay(), roll = 0): ShopOffer[] {
  if (!decks) {
    const all = Object.keys(LOOK_TABLE).filter((spec) => !LOOK_FROM[spec]).flatMap(cardsOf);
    const rnd = seeded(0x57a7e);
    decks = { high: new Deck(all.filter(isHigh), rnd), low: new Deck(all.filter((o) => !isHigh(o)), rnd) };
  }
  const n = Math.max(0, day - EPOCH);
  while (days.length <= n) {
    const d = EPOCH + days.length;
    const fresh = Object.keys(LOOK_FROM).filter((id) => LOOK_TABLE[id.split(':')[0]] && Math.max(dayOf(LOOK_FROM[id]), EPOCH) === d).flatMap(cardsOf);
    if (fresh.length) {
      const mix = seeded(d);
      decks.high.add(fresh.filter(isHigh), mix);
      decks.low.add(fresh.filter((o) => !isHigh(o)), mix);
    }
    const today: ShopOffer[] = [];
    const sets: ShopOffer[][] = [];
    for (let r = 0; r <= SHOP_ROLLS; r++) {
      const set: ShopOffer[] = [];
      for (const deck of [decks.high, decks.high, decks.low, decks.low]) {
        const o = deck.draw(set, today);
        if (o) set.push(o);
      }
      today.push(...set);
      sets.push(set.sort((a, b) => RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity)));
    }
    days.push(sets);
  }
  return days[n][Math.min(roll, SHOP_ROLLS)];
}
