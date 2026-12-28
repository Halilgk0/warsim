// Görünümlerin sabit tablosunu (src/net/looks.ts LOOK_TABLE) uçak katalogu ile karşılaştırır, günlük mağazanın dörtlülerini denetler.
//   node tools/sim/calistir.mjs gorunum_tablosu [gün sayısı (730)]
// Ağaca yeni uçak eklenince çalıştır: eksik satırı yazar, LOOK_TABLE'a yapıştırılır. Hata varsa çıkış kodu 1.
import { existsSync } from 'node:fs';
import { NATIONS } from '../../src/sim/nations';
import { SKINS, ruleLooks, skinPlanes } from '../../src/skins';
import { LOOK_FROM, LOOK_RARITY, LOOK_TABLE, LOOK_TOTAL, RARITIES, isLook, lookKey } from '../../src/net/looks';
import { KEY_COST, SHOP_ROLLS, SHOP_SLOTS, dailyOffers, offerNation, shopDay, shopDayEnd } from '../../src/net/shop';

let bad = 0;
const fail = (s: string) => {
  bad++;
  console.log(`HATA  ${s}`);
};
const check = (ok: boolean, s: string) => (ok ? console.log(`tamam ${s}`) : fail(s));

// ---- tablo
const planes = skinPlanes();
const ids = new Set(planes.map((p) => p.id));
for (const p of planes) {
  const nation = NATIONS.find((n) => n.origin === p.origin)?.id;
  const rule = ruleLooks(p);
  const row = LOOK_TABLE[p.id];
  if (!row) fail(`tabloda yok, ekle:  ${p.id}: [${[nation, ...rule].map((x) => `'${x}'`).join(', ')}],`);
  else {
    if (row[0] !== nation) fail(`${p.id}: tabloda ülke ${row[0]}, katalogda ${nation}`);
    if (row.slice(1).join() !== rule.join()) console.log(`not   ${p.id}: tablo ${row.slice(1).join()}, kural ${rule.join()} (satıştan sonra tablo geçerli)`);
  }
}
for (const id of Object.keys(LOOK_TABLE)) if (!ids.has(id)) fail(`${id}: tabloda var, ağaçta yok (oyuncularda olabilir: satırı silme)`);
for (const [id, row] of Object.entries(LOOK_TABLE)) for (const l of row.slice(1)) if (!SKINS[l]) fail(`${id}: tanımsız görünüm ${l}`);
check(Object.keys(SKINS).every((l) => LOOK_RARITY[l]) && Object.keys(LOOK_RARITY).every((l) => SKINS[l]), 'her görünümün basamağı var');
check(isLook('f80c', 'geyik') && !isLook('f80c', 'us') && !isLook('f80c', 'gece') && !isLook('toString', 'kar') && !isLook('yok', 'kar'), 'isLook yalnız tablodakini tanır');
const count: Record<string, number> = {};
for (const row of Object.values(LOOK_TABLE)) for (const l of row.slice(1)) count[LOOK_RARITY[l]] = (count[LOOK_RARITY[l]] ?? 0) + 1;
console.log(`      ${Object.keys(LOOK_TABLE).length} uçak, ${LOOK_TOTAL} görünüm: ${RARITIES.map((r) => `${r} ${count[r]}`).join(', ')}`);

// Mağazadaki her görünümün hazır resmi olmalı, yoksa bölmesi boş kalır
const noImg = Object.entries(LOOK_TABLE).flatMap(([id, row]) => row.slice(1).map((l) => `${id}-${l}`)).filter((n) => !existsSync(`public/magaza/${n}.webp`));
check(!noImg.length, `her görünümün mağaza resmi var${noImg.length ? `; eksik, tools/uretim/magaza.mjs ile üret: ${noImg.join(', ')}` : ''}`);

// ---- günlük mağaza: her gün dört ayrı uçak, ikisi üst basamaktan, yenileme başka dörtlü; bütün görünümler sırayla gelir
check(KEY_COST.yaygin === 1 && KEY_COST.siradisi === 2 && KEY_COST.nadir === 3 && KEY_COST.destansi === 3 && KEY_COST.efsanevi === 4, 'fiyatlar 1 / 2 / 3 / 3 / 4 anahtar');
const HIGH = new Set(['nadir', 'destansi', 'efsanevi']);
// Yayından sonra eklenen uçak ya da görünüm kendi gününden önce gelmez (LOOK_FROM)
for (const [id, from] of Object.entries(LOOK_FROM)) {
  const d1 = shopDay(Date.parse(`${from}T09:00:00Z`));
  let early = 0;
  for (let d = shopDay(Date.UTC(2026, 11, 17, 12)); d < d1; d++) for (let k = 0; k <= SHOP_ROLLS; k++) if (dailyOffers(d, k).some((o) => o.spec === id || lookKey(o.spec, o.skin) === id)) early++;
  const [spec, look] = id.split(':');
  if (early || !LOOK_TABLE[spec] || (look && !isLook(spec, look))) fail(`${id}: ${from} gününden önce mağazada (${early}) ya da tabloda yok`);
}
const DAYS = Number(process.argv[2]) || 730;
const day0 = shopDay(Date.UTC(2026, 11, 17, 12));
check(shopDayEnd(day0) === Date.UTC(2026, 11, 17, 21), 'gün Türkiye saatiyle gece yarısı döner (UTC 21:00)');
let wrongSize = 0;
let samePlane = 0;
let wrongMix = 0;
let unsorted = 0;
let invalid = 0;
let sameNation = 0;
const seenAt = new Map<string, number>();
const gaps: number[] = [];
let fullAt = -1;
const tierSeen: Record<string, number> = {};
const nationSeen: Record<string, number> = {};
for (let d = 0; d < DAYS; d++) {
  const today: string[] = [];
  for (let roll = 0; roll <= SHOP_ROLLS; roll++) {
    const set = dailyOffers(day0 + d, roll);
    if (set.length !== SHOP_SLOTS) wrongSize++;
    if (set.filter((o) => HIGH.has(o.rarity)).length !== 2) wrongMix++;
    for (let i = 1; i < set.length; i++) if (RARITIES.indexOf(set[i - 1].rarity) < RARITIES.indexOf(set[i].rarity)) unsorted++;
    if (new Set(set.map(offerNation)).size < set.length) sameNation++;
    for (const o of set) {
      if (!isLook(o.spec, o.skin) || LOOK_RARITY[o.skin] !== o.rarity) invalid++;
      if (today.includes(o.spec)) samePlane++;
      today.push(o.spec);
      const k = lookKey(o.spec, o.skin);
      const last = seenAt.get(k);
      if (last !== undefined && last !== d) gaps.push(d - last);
      seenAt.set(k, d);
      tierSeen[o.rarity] = (tierSeen[o.rarity] ?? 0) + 1;
      nationSeen[offerNation(o)] = (nationSeen[offerNation(o)] ?? 0) + 1;
    }
  }
  if (fullAt < 0 && seenAt.size === LOOK_TOTAL) fullAt = d + 1;
}
check(wrongSize === 0, `${DAYS} günde her dörtlü ${SHOP_SLOTS} görünüm`);
check(invalid === 0, 'her görünüm tabloda ve basamağı doğru');
check(samePlane === 0, 'aynı gün bir uçak iki kez gelmedi (yenileme dahil)');
check(wrongMix === 0, 'her dörtlüde ikisi üst basamaktan (nadir, destansı, efsanevi), ikisi alttan');
check(unsorted === 0, 'dörtlü en nadirden en yaygına sıralı (en nadiri geniş bölmede)');
check(fullAt > 0, `bütün ${LOOK_TOTAL} görünüm ${fullAt > 0 ? `${fullAt}. günde` : 'hiç'} en az bir kez geldi`);
gaps.sort((a, b) => a - b);
console.log(`      aynı dörtlüde aynı ülke: ${sameNation} dörtlü (başka seçenek yoksa olur); bir görünümün yeniden gelişi en erken ${gaps[0] ?? '-'} gün, ortanca ${gaps[gaps.length >> 1] ?? '-'} gün`);
console.log(`      basamaklar: ${RARITIES.map((r) => `${r} ${tierSeen[r] ?? 0}`).join(', ')}`);
console.log(`      ülkeler: ${Object.entries(nationSeen).sort((a, b) => b[1] - a[1]).map(([n, c]) => `${n} ${c}`).join(', ')}`);
console.log(bad ? `${bad} hata` : 'hepsi tamam');
process.exit(bad ? 1 : 0);
