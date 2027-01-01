// Günlük mağazanın dörtlüleri (src/net/shop.ts): kurallar tutuyor mu ve ilk günlerde ne geliyor.
//   node tools/sim/calistir.mjs magaza_gunleri [gün sayısı]
import { LOOK_TABLE, LOOK_RARITY } from '../../src/net/looks';
import { KEY_COST, SHOP_ROLLS, dailyOffers, offerNation, shopDay, type ShopOffer } from '../../src/net/shop';
import { SPECS } from '../../src/sim/aircraft/specs';
import { SKINS, skinPlanes, skinsFor } from '../../src/skins';
import { NATIONS } from '../../src/sim/nations';

const days = Number(process.argv[2]) || 120;
const t0 = Date.now();
const day0 = shopDay(Date.UTC(2026, 11, 17));
let bad = 0;
const hata = (...x: unknown[]) => {
  bad++;
  if (bad < 12) console.log('HATA', ...x);
};
// Görünüm tablosu katalogla aynı mı (görünümü olmayan uçağın satırı yoktur)
for (const p of skinPlanes()) {
  if (!LOOK_TABLE[p.id]) continue;
  const row = [NATIONS.find((n) => n.origin === p.origin)?.id, ...skinsFor(p).map((k) => k.id)].join();
  if (LOOK_TABLE[p.id].join() !== row) hata('tablo', p.id, LOOK_TABLE[p.id], row);
}
for (const id of Object.keys(LOOK_TABLE)) if (!skinPlanes().some((p) => p.id === id)) hata('tabloda fazla', id);

const keyOf = (o: ShopOffer) => `${o.spec}:${o.skin}`;
const seen = new Map<string, number[]>();
const ulke: Record<string, number> = {};
let total = 0, sameNation = 0, sameType = 0, anahtar = 0, n = 0;
for (const [, row] of Object.entries(LOOK_TABLE)) total += row.length - 1;
for (let d = 0; d < days; d++) {
  const gun: string[] = [];
  for (let r = 0; r <= SHOP_ROLLS; r++) {
    const list = dailyOffers(day0 + d, r);
    n++;
    if (list.length !== 4) hata(d, r, 'dört değil', list.length);
    if (new Set(list.map(offerNation)).size !== 4) sameNation++;
    if (new Set(list.map((o) => o.skin.split('-')[0])).size !== 4) sameType++;
    if (list.filter((o) => ['nadir', 'destansi', 'efsanevi'].includes(o.rarity)).length !== 2) hata(d, r, 'üst basamak iki değil');
    for (const o of list) {
      if (!LOOK_RARITY[o.skin] || !SPECS[o.spec]) hata('bilinmeyen', o);
      anahtar += KEY_COST[o.rarity];
      ulke[offerNation(o)] = (ulke[offerNation(o)] ?? 0) + 1;
      gun.push(o.spec);
      seen.set(keyOf(o), [...(seen.get(keyOf(o)) ?? []), d]);
    }
  }
  if (new Set(gun).size !== gun.length) hata(d, 'aynı gün aynı uçak', gun);
}
// Sırayı baştan değil ortadan istemek de aynı günü vermeli
if (JSON.stringify(dailyOffers(day0 + 5, 1)) !== JSON.stringify(dailyOffers(day0 + 5, 1))) hata('kararsız');
const gaps = [...seen.values()].flatMap((l) => l.slice(1).map((x, i) => x - l[i]));
const first = Math.max(...[...seen.values()].map((l) => l[0]));
console.log(`${total} görünüm, ${days} günde görünen ${seen.size}; hepsi ${first + 1}. günde tamam, en kısa tekrar ${gaps.length ? Math.min(...gaps) : '—'} gün`);
console.log(`dörtlü başına ortalama ${(anahtar / n).toFixed(1)} anahtar; aynı ülkeden ikisi olan dörtlü ${sameNation}/${n}, aynı türden ikisi olan ${sameType}/${n}; ülkeler`, ulke);
console.log('hata:', bad, `(${Date.now() - t0} ms)`);
for (let d = 0; d < 4; d++) {
  for (let r = 0; r <= SHOP_ROLLS; r++) {
    console.log(`${d}. gün${r ? ' (yenilenince)' : ''}:`, dailyOffers(day0 + d, r).map((o) => `${SPECS[o.spec].abbr} [${offerNation(o)}] ${SKINS[o.skin].name} (${KEY_COST[o.rarity]})`).join(', '));
  }
}
