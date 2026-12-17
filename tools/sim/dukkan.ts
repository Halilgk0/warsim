// Çalıştırma: node tools/sim/calistir.mjs dukkan
// Dükkân kuralları (2026-12-17): kuruluş, inşaat, gelir, müşteri payı, paylaşım, hasar, yıkım, taşıma, kayıt, itfaiye, sandbox.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { SHOPS, SHOP_CAP, STRUCTURE_COST, passiveIncomeName } from '../../src/sim/economy';
import { STRUCTURE_DEFS, shopRuleText } from '../../src/sim/structures/structure';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';
import { groundLevel } from '../../src/sim/terrain';
import type { StructureKind } from '../../src/sim/structures/structure';

let a = 7;
Math.random = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
let hata = 0;
const check = (n: string, ok: boolean, i?: unknown): void => { if (!ok) hata++; console.log(`${ok ? 'TAMAM' : 'HATA '} ${n}${i !== undefined ? ' — ' + (typeof i === 'string' ? i : JSON.stringify(i)) : ''}`); };
const near = (x: number, y: number, e = 0.02): boolean => Math.abs(x - y) <= Math.max(1e-6, Math.abs(y) * e);

const yeni = (sandbox?: object): World => {
  const w = new World();
  setupCampaign(w, { enemies: 1, playerName: 'Deneme', ...(sandbox ? { sandbox: sandbox as never } : {}) });
  w.teams[0].money = 1e6;
  // Bot karışmasın
  w.structures.filter((s) => s.team === 1 && s.kind !== 'airbase').forEach((s) => (s.hp = s.maxHp));
  return w;
};
const adim = (w: World, sn: number): void => { for (let i = 0; i < sn * 60; i++) { w.step(1 / 60); w.events.length = 0; } };
/** Oyuncunun kasabasından uzakta düz bir yerde deneme kasabası: yol ve belediyesiz (yalnız addStructure). */
const yer = (w: World): [number, number] => {
  const b = w.structures.find((s) => s.team === 0 && s.kind === 'airbase')!;
  let best = 1e9, X = 0, Z = 0;
  for (let i = 0; i < 3000; i++) {
    const q = Math.random() * 6.283, d = 4000 + Math.random() * 9000;
    const x = b.pos.x + Math.cos(q) * d, z = b.pos.z + Math.sin(q) * d;
    let lo = 1e9, hi = -1e9;
    for (let u = -400; u <= 400; u += 100) for (let v = -400; v <= 400; v += 100) { const h = groundLevel(x + u, z + v); lo = Math.min(lo, h); hi = Math.max(hi, h); }
    if (lo > 8 && hi - lo < best && !w.structures.some((s) => Math.hypot(s.pos.x - x, s.pos.z - z) < 2500)) { best = hi - lo; X = x; Z = z; }
  }
  return [X, Z];
};
const koy = (w: World, k: StructureKind, x: number, z: number, built = true, team = 0) => w.addStructure(team, k, k, x, z, 0, built);
const dk = (w: World, s: { earned: number }, sn = 60): number => { const e = s.earned; adim(w, sn); return ((s.earned - e) * 60) / sn; };

// 1) Yerleştirme: yol ister, bedel düşer, inşaat süresi, sonra gelir
{
  const w = yeni();
  const [X, Z] = yer(w);
  const yolsuz = w.checkPlacement(0, 'cornershop', X, Z, 0);
  check('yolsuz yere kurulmaz', !yolsuz.ok, yolsuz.reason);
  for (const [k, cost, t] of [['cornershop', 1200, 18], ['store', 4200, 45]] as const) {
    const lot = w.findLot(0, k);
    check(`${k}: belediyenin yolunda arsa var`, !!lot);
    if (!lot) continue;
    const m = w.teams[0].money;
    const build0 = w.teams[0].flow.build ?? 0;
    const s = w.placeStructure(0, k, lot.x, lot.z, lot.heading);
    check(`${k}: kuruldu, bedel ${cost}`, !!s && Math.abs(m - w.teams[0].money - cost) < 1, m - w.teams[0].money);
    check(`${k}: gider kalemi inşaat`, near((w.teams[0].flow.build ?? 0) - build0, cost));
    if (!s) continue;
    check(`${k}: adı`, s.name.length > 4, s.name);
    const e = s.earned;
    adim(w, t - 3);
    check(`${k}: inşaatta gelir yok`, !s.active && s.earned === e, s.build.toFixed(2));
    adim(w, 5);
    check(`${k}: ${t} sn'de bitti`, s.active, s.build);
    const r = dk(w, s, 30);
    const tr = w.shopTrade(0, k, s.pos.x, s.pos.z, s);
    check(`${k}: gelir = taban × (1 + pay)`, near(r, SHOPS[k]!.income * (1 + tr.bonus)), { kr_dk: +r.toFixed(2), ...tr });
    check(`${k}: taban ızgarası en çok 25 m`, STRUCTURE_DEFS[k].halfW * 2 <= 25 && STRUCTURE_DEFS[k].halfL * 2 <= 25);
  }
  check('gelir kalemi dükkân', (w.teams[0].flow.shop ?? 0) > 0, w.teams[0].flow.shop);
  check('shopRate toplamı', near(w.shopRate(0), w.structures.filter((s) => s.team === 0 && SHOPS[s.kind]).reduce((n, s) => n + w.shopOutput(s) * 60, 0)));
  adim(w, 31);
  const son = w.teams[0].ledger.map((e) => e.reason).filter((r) => /geliri/.test(r));
  check('defter satırı', son.some((r) => /dükkân/i.test(r)), son.slice(-1)[0]);
  check('satır adları', passiveIncomeName(true, true, true) === 'Maden, ev ve dükkân geliri' && passiveIncomeName(false, false, true) === 'Dükkân geliri' && passiveIncomeName(true, true, false) === 'Maden ve ev geliri' && passiveIncomeName(false, false, false).length > 3);
}
// 2) Müşteri payı: ev sayısı, menzil, sınır, apartman, başka taraf, yarım ev, yıkık ev
{
  const w = yeni();
  const [X, Z] = yer(w);
  const s = koy(w, 'cornershop', X, Z);
  const b = () => w.shopTrade(0, 'cornershop', X, Z, s);
  check('evsiz pay 0', b().bonus === 0 && near(dk(w, s), 20), b());
  const evler = [0, 1, 2, 3].map((i) => koy(w, 'house', X + 60 + i * 5, Z + 60));
  check('4 ev %20', near(b().bonus, 0.2) && b().homes === 4 && near(dk(w, s), 24), b());
  koy(w, 'house', X + 160, Z);
  check('150 m dışındaki ev sayılmaz', b().homes === 4);
  koy(w, 'house', X + 70, Z, false);
  check('biten ev sayılır, inşaattaki sayılmaz', b().homes === 4);
  adim(w, 0.1);
  koy(w, 'house', X - 70, Z, true, 1);
  check('düşman evi sayılmaz', b().homes === 4);
  w.damageStructure(evler[0], 1e9, 'deneme', 1);
  check('yıkık ev sayılmaz', b().homes === 3 && evler[0].destroyed);
  koy(w, 'apartment', X, Z + 90);
  check('apartman 3 ev', near(b().bonus, 0.05 * 6), b());
  for (let i = 0; i < 12; i++) koy(w, 'smallhouse', X - 60, Z - 60 + i * 3);
  check('pay sınırı %50', b().bonus === SHOP_CAP && near(dk(w, s), 30), b());
  koy(w, 'park', X + 20, Z + 20); koy(w, 'firestation', X - 20, Z + 20); koy(w, 'townhall', X + 40, Z - 90);
  check('park, itfaiye ve belediye müşteri değil', b().homes === 3 + 1 + 12 + 1, b());
  const m = koy(w, 'store', X + 30, Z - 30);
  const tm = w.shopTrade(0, 'store', m.pos.x, m.pos.z, m);
  check('mağaza bakkalın müşterilerini de sayar (ayrı tür)', tm.homes >= b().homes, { magaza: tm, bakkal: b() });
  check('mağaza geliri', near(dk(w, m), 60 * (1 + tm.bonus)), (60 * (1 + tm.bonus)).toFixed(1));
}
// 3) Paylaşım: iki bakkal arasında her ev bir kez
{
  const w = yeni();
  const [X, Z] = yer(w);
  const s1 = koy(w, 'cornershop', X, Z);
  for (let i = 0; i < 8; i++) koy(w, 'house', X - 100 + i * 30, Z + 40);
  const tek = w.shopTrade(0, 'cornershop', X, Z, s1);
  const s2 = koy(w, 'cornershop', X + 30, Z);
  const t1 = w.shopTrade(0, 'cornershop', s1.pos.x, s1.pos.z, s1);
  const t2 = w.shopTrade(0, 'cornershop', s2.pos.x, s2.pos.z, s2);
  check('iki bakkal evleri paylaşır', t1.homes + t2.homes === 8 && t1.taken === t2.homes && t2.taken === t1.homes, { tek: tek.homes, t1, t2 });
  check('iki bakkal birlikte tek bakkaldan çok ama iki katından az kazanır', 20 * (2 + t1.bonus + t2.bonus) > 20 * (1 + tek.bonus) && 20 * (2 + t1.bonus + t2.bonus) < 40 * (1 + tek.bonus));
  const onizleme = w.shopTrade(0, 'cornershop', X - 60, Z);
  check('önizleme var olan dükkânları sayar', onizleme.homes + onizleme.taken === w.structures.filter((h) => h.kind === 'house' && h.team === 0 && Math.hypot(h.pos.x - X + 60, h.pos.z - Z) <= 150).length, onizleme);
  w.damageStructure(s2, 1e9, 'deneme', 1);
  check('rakip dükkân yıkılınca müşteriler döner', w.shopTrade(0, 'cornershop', X, Z, s1).homes === 8);
  const g = s2.earned;
  adim(w, 10);
  check('yıkık dükkân kazanmaz', s2.earned === g && s2.destroyed);
  // Aynı uzaklıktaki ev: yalnız birine
  const s3 = koy(w, 'cornershop', X - 200, Z - 300), s4 = koy(w, 'cornershop', X - 100, Z - 300);
  koy(w, 'house', X - 150, Z - 300);
  const q = [w.shopTrade(0, 'cornershop', s3.pos.x, s3.pos.z, s3), w.shopTrade(0, 'cornershop', s4.pos.x, s4.pos.z, s4)];
  check('eşit uzaklıktaki ev bir kez sayılır', q[0].homes + q[1].homes === 1, q);
}
// 4) Hasar, itfaiye, taşıma, yıkım
{
  const w = yeni();
  const [X, Z] = yer(w);
  const s = koy(w, 'cornershop', X, Z);
  s.hp = s.maxHp * 0.5;
  check('yarı hasarlı dükkân %65 kazanır', near(w.shopOutput(s, 0) * 60, 20 * 0.65), (w.shopOutput(s, 0) * 60).toFixed(2));
  s.hp = s.maxHp;
  const lot = w.findLot(0, 'cornershop')!;
  const para = w.teams[0].money;
  const ok = w.moveStructure(s, lot.x, lot.z, lot.heading);
  check('taşınır, bedeli beşte biri', ok && near(para - w.teams[0].money, 240), para - w.teams[0].money);
  const evler = w.shopTrade(0, 'cornershop', s.pos.x, s.pos.z, s);
  check('taşınınca yeni yerin evleri sayılır', evler.homes > 0, evler);
  const p2 = w.teams[0].money;
  check('yıkılınca dörtte biri döner', w.demolishStructure(s) && near(w.teams[0].money - p2, 300), w.teams[0].money - p2);
  // İtfaiye: dükkâna ekip gider
  const lot2 = w.findLot(0, 'store')!;
  const m = w.placeStructure(0, 'store', lot2.x, lot2.z, lot2.heading)!;
  for (let i = 0; i < 3; i++) w.growRoads(0, true);
  const lf = w.findLot(0, 'firestation', true);
  adim(w, 46);
  if (lf) {
    for (let i = 0; i < 3; i++) koy(w, 'apartment', X + i * 70, Z + 300);
    adim(w, 5);
    const f = w.addStructure(0, 'firestation', 'itfaiye', lf.x, lf.z, (lf.heading * 180) / Math.PI);
    f.build = 1;
    adim(w, 2);
    check('itfaiye mağazayı üstlenir', w.fireCovers(m), w.fireCovers(m));
    m.hp = m.maxHp * 0.6;
    adim(w, 240);
    check('itfaiye mağazayı onarır', m.hp > m.maxHp * 0.95, (m.hp / m.maxHp).toFixed(2));
  } else check('itfaiye arsası', false);
}
// 5) Kayıt ve yükleme: tür, kazanç, gelir sürer; gelir kalemi korunur
{
  const w = yeni();
  const lot = w.findLot(0, 'cornershop')!;
  const s = w.placeStructure(0, 'cornershop', lot.x, lot.z, lot.heading)!;
  const l2 = w.findLot(0, 'store')!;
  const m = w.placeStructure(0, 'store', l2.x, l2.z, l2.heading)!;
  adim(w, 30);
  const d = JSON.parse(JSON.stringify(serializeWorld(w, 'campaign')));
  const v = deserializeWorld(d);
  const s2 = v.structures.find((q) => q.id === s.id)!, m2 = v.structures.find((q) => q.id === m.id)!;
  check('kayıttan döndü', s2?.kind === 'cornershop' && m2?.kind === 'store' && near(s2.earned, s.earned) && near(m2.build, m.build), { kazanç: s2?.earned, mağazaİnşaat: m2?.build });
  check('gelir kalemi kayıtta', near(v.teams[0].flow.shop ?? 0, w.teams[0].flow.shop ?? 0));
  const e = s2.earned;
  adim(v, 30);
  check('yüklenen oyunda gelir sürer', s2.earned > e && m2.build > m.build, s2.earned - e);
  check('kayıtta geçici alan yok', !/"trade/.test(JSON.stringify(d)));
}
// 6) Sandbox "her şey bedava": para kuralı yokken dükkân sorunsuz
{
  const w = yeni({ money: 0, free: true });
  const lot = w.findLot(0, 'cornershop')!;
  const s = w.placeStructure(0, 'cornershop', lot.x, lot.z, lot.heading);
  check('bedava maçta kurulur', !!s);
  adim(w, 30);
  check('bedava maçta para akmaz, hata yok', !!s && s.earned === 0 && s.active);
}
// 7) Geri ödeme süreleri (denge)
for (const [k, r] of Object.entries(SHOPS)) {
  const c = STRUCTURE_COST[k as StructureKind];
  console.log(`BİLGİ ${k}: ${c} kr · evsiz ${(c / r!.income).toFixed(0)} dk · dolu ${(c / (r!.income * (1 + SHOP_CAP))).toFixed(0)} dk · sınıra ${Math.ceil(SHOP_CAP / r!.perHome - 1e-9)} ev · ${shopRuleText(k as StructureKind)}`);
}
console.log(hata ? `${hata} HATA` : 'HEPSİ TAMAM');
process.exit(hata ? 1 : 0);
