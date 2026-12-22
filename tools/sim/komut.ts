// Çalıştırma: node tools/sim/calistir.mjs komut
// Oyuncu komutları (src/sim/commands.ts, 2026-12-20; çok oyunculu kilit adımın ilk basamağı). Her komut JSON'a yazılıp geri okunarak
// çalışır (ağdan gelmiş gibi). Geçerli komut işini yapar; bozuk, bayat ya da başkasının nesnesine dokunan komut reddedilir ve dünyaya
// dokunmaz (kaydın tam özeti, avcı emirleri ve günlük aynı kalır). Taraf açıkça verilir: aynı komut başka takım adına başka sonuç verir.
// Üç dünya: harekât, sandbox harekâtı, it dalaşı (hava emirleri). Kalan denetim varsa çıkış 1.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { serializeWorld } from '../../src/sim/save';
import { dogfight } from '../../src/sim/scenarios';
import { runCommand, planData, type Command, type CommandResult, type GroupData } from '../../src/sim/commands';
import { defaultPlan, type MissionPlan, type MissionType } from '../../src/sim/ai/missions';
import { SPECS } from '../../src/sim/aircraft/specs';
import { TECH } from '../../src/sim/tech';
import { BASE_UPGRADES, type BaseUpgrade } from '../../src/sim/structures/airbase';
import type { AAWeaponId } from '../../src/sim/structures/airDefense';
import type { HistPick } from '../../src/sim/standing';
import type { Structure } from '../../src/sim/structures/structure';

let a = 4242;
Math.random = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
let hata = 0;
const check = (n: string, ok: boolean, i?: unknown): void => { if (!ok) hata++; console.log(`${ok ? 'TAMAM' : 'HATA '} ${n}${i !== undefined ? ' — ' + (typeof i === 'string' ? i : JSON.stringify(i)) : ''}`); };

function canon(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(canon);
  if (v && typeof v === 'object') {
    const o: Record<string, unknown> = {};
    for (const k of Object.keys(v as object).sort()) o[k] = canon((v as Record<string, unknown>)[k]);
    return o;
  }
  return v;
}
const h32 = (s: string): string => {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0;
  return h.toString(16).padStart(8, '0');
};
/** Dünyanın parmak izi: tam kayıt (anahtarlar sıralı) + kayda girmeyen avcı emirleri ve günlük. */
const fp = (w: World): string => h32(JSON.stringify(canon(serializeWorld(w, 'kampanya'))))
  + h32(w.aircraft.map((x) => `${x.id}:${x.brain.order}`).join(',') + '|' + w.logs.map((l) => `${l.time}:${l.team}:${l.text}`).join('\n'));
const step = (w: World, sec: number): void => { for (let i = 0; i < Math.round(sec * 60); i++) { w.step(1 / 60); w.events.length = 0; } };
/** Komut ağdan gelmiş gibi: JSON'a yazılıp geri okunur. */
const run = (w: World, team: number, cmd: unknown): CommandResult => runCommand(w, team, JSON.parse(JSON.stringify(cmd ?? null)) as Command);
const said = (r: CommandResult): string => (r.ok ? JSON.stringify(r) : `${r.error}${r.reason ? ': ' + r.reason : ''}`);
/** Geçerli komut: ok dönmeli ve beklenen iş olmalı. */
function ok(w: World, name: string, cmd: unknown, effect?: (r: CommandResult) => boolean, team = 0): CommandResult {
  const r = run(w, team, cmd);
  check(name, r.ok && (!effect || effect(r)), said(r));
  return r;
}
/** Reddedilmesi gereken komut: ok dönmemeli, dünya hiç değişmemeli. */
function red(w: World, name: string, cmd: unknown, team = 0): void {
  const before = fp(w);
  const r = run(w, team, cmd);
  const same = fp(w) === before;
  check(`red: ${name}`, !r.ok && same, same ? said(r) : `DÜNYA DEĞİŞTİ (${said(r)})`);
}
const pick = (specId: string, count: number, plan: MissionPlan): HistPick => ({
  specId, count, loadoutId: SPECS[specId].loadouts[0].id, belt: plan.belt, formation: plan.formation, manual: false, custom: null, kit: null, split: null, fuel: 1, fuelAuto: true,
});
/** Planlayıcının kalkış komutu (ui/planner.ts). */
function launchCmd(base: number, plan: MissionPlan, g: GroupData, repeat: boolean): Command {
  return { op: 'launch', base, plan: planData(plan), groups: [g], escorts: [], repeat, history: { force: [pick(g.specId, g.count, plan)], escort: [], laps: plan.laps ?? 0, target: 'hedef' } };
}

// ---------------------------------------------------------------- harekât
function campaign(sandbox: boolean): void {
  console.log(`\n== ${sandbox ? 'sandbox harekâtı' : 'harekât'}`);
  const w = new World();
  setupCampaign(w, sandbox
    ? { enemies: 2, playerName: 'Deneme', sandbox: { money: 300000, build: true, research: true, produce: true, repair: true } }
    : { enemies: 2, playerName: 'Deneme' });
  w.teams[0].money = 1e6;
  step(w, 30);
  const me = w.teams[0];
  const base = w.airbasesOf(0)[0];
  const fac = w.structures.find((s) => s.team === 0 && s.factory)!;
  const enemyBase = w.airbasesOf(1)[0];
  const enemyFac = w.structures.find((s) => s.team === 1 && s.factory)!;
  const p0spec = base.inventory[0]?.specId ?? 'hurricane1';
  const p0 = defaultPlan('levelBomb', SPECS[p0spec]);
  const g0 = { specId: p0spec, count: 1 };

  // Bozuk ve başkasının: hiçbiri dünyaya dokunmamalı
  red(w, 'taraf yok', { op: 'refill' }, 9);
  red(w, 'komut değil', null);
  red(w, 'op sayı', { op: 5 });
  red(w, 'op bilinmez', { op: 'explode' });
  red(w, 'kur: raftan kalkmış tür', { op: 'build', kind: 'shops', x: base.s.pos.x + 2000, z: base.s.pos.z, heading: 0 });
  red(w, 'kur: miras ad', { op: 'build', kind: 'constructor', x: 0, z: 0, heading: 0 });
  red(w, 'kur: NaN (JSON\'da null)', { op: 'build', kind: 'aa', x: NaN, z: 0, heading: 0 });
  red(w, 'kur: metin konum', { op: 'build', kind: 'aa', x: '100', z: 0, heading: 0 });
  red(w, 'taşı: düşman yapısı', { op: 'move', id: enemyFac.id, x: 0, z: 0, heading: 0 });
  red(w, 'taşı: yok', { op: 'move', id: 987654, x: 0, z: 0, heading: 0 });
  red(w, 'taşı: metin kimlik', { op: 'move', id: String(fac.id), x: 0, z: 0, heading: 0 });
  red(w, 'yık: düşman yapısı', { op: 'demolish', id: enemyFac.id });
  red(w, 'yık: hava üssü', { op: 'demolish', id: base.s.id });
  red(w, 'sipariş: düşman fabrikası', { op: 'orderAircraft', factory: enemyFac.id, spec: p0spec, n: 1 });
  red(w, 'sipariş: başka takım adına bizim fabrikamız', { op: 'orderAircraft', factory: fac.id, spec: p0spec, n: 1 }, 1);
  red(w, 'sipariş: üs fabrika değil', { op: 'orderAircraft', factory: base.s.id, spec: p0spec, n: 1 });
  red(w, 'sipariş: miras tür', { op: 'orderAircraft', factory: fac.id, spec: '__proto__', n: 1 });
  red(w, 'sipariş: 0 adet', { op: 'orderAircraft', factory: fac.id, spec: p0spec, n: 0 });
  red(w, 'sipariş: 31 adet', { op: 'orderAircraft', factory: fac.id, spec: p0spec, n: 31 });
  red(w, 'sipariş: kesirli', { op: 'orderAircraft', factory: fac.id, spec: p0spec, n: 1.5 });
  const locked = Object.keys(SPECS).find((id) => SPECS[id].playable && !me.research.hasAircraft(id) && w.canProduce(0, id));
  if (locked) red(w, `sipariş: araştırılmamış (${locked})`, { op: 'orderAircraft', factory: fac.id, spec: locked, n: 1 });
  red(w, 'top: bilinmez', { op: 'orderGun', factory: fac.id, gun: 'laser', n: 1 });
  red(w, 'iptal: kuyruk boş', { op: 'cancelOrder', factory: fac.id, spec: p0spec });
  red(w, 'iptal: top yok', { op: 'cancelGun', factory: fac.id, gun: 'mg' });
  red(w, 'teslim: düşman üssü', { op: 'deliverTo', factory: fac.id, base: enemyBase.s.id });
  red(w, 'teslim: üs değil', { op: 'deliverTo', factory: fac.id, base: fac.id });
  red(w, 'sürekli üretim: metin', { op: 'factoryRepeat', factory: fac.id, on: 'yes' });
  red(w, 'araştırma: miras', { op: 'research', id: 'constructor' });
  red(w, 'araştırma: yok', { op: 'research', id: 'ac_xyz' });
  red(w, 'araştırma iptal: sırada değil', { op: 'researchCancel', id: TECH[0].id });
  red(w, 'üs tesisi: bilinmez', { op: 'baseUpgrade', base: base.s.id, key: 'spa' });
  red(w, 'üs tesisi: düşman üssü', { op: 'baseUpgrade', base: enemyBase.s.id, key: Object.keys(BASE_UPGRADES)[0] });
  red(w, 'alarm: bombardıman tipi', { op: 'alert', base: base.s.id, spec: 'he111' });
  red(w, 'alarm: 7 uçak', { op: 'alert', base: base.s.id, count: 7 });
  red(w, 'alarm: düşman üssü', { op: 'alert', base: enemyBase.s.id, enabled: true });
  red(w, 'elden çıkar: 0', { op: 'disposeAircraft', spec: p0spec, n: 0 });
  red(w, 'elden çıkar: yok tür', { op: 'disposeAircraft', spec: 'xyz', n: 1 });
  red(w, 'gövde sat: yok', { op: 'sellAirframe', base: base.s.id, airframe: 999999 });
  red(w, 'pazar: 0 adet', { op: 'buyOffer', offer: 1, base: base.s.id, n: 0 });
  red(w, 'tekrarı durdur: yok', { op: 'stopRepeat', id: 77 });
  red(w, 'geri çağır: yok', { op: 'recall', flight: 31337 });
  red(w, 'ülke: bilinmez', { op: 'nation', nation: 'xx' });
  red(w, 'ülke: miras', { op: 'nation', nation: 'toString' });
  if (!sandbox) red(w, 'sandbox: sandbox değil', { op: 'sandbox', key: 'build', on: true });
  red(w, 'sandbox: bilinmez anahtar', { op: 'sandbox', key: 'money', on: true });
  const strike = (extra: Partial<MissionPlan>) => ({ op: 'launch', base: base.s.id, plan: planData({ ...p0, ...extra }), groups: [g0], escorts: [] });
  red(w, 'kalkış: düşman üssünden', { ...strike({ targetStructureId: enemyFac.id }), base: enemyBase.s.id });
  red(w, 'kalkış: kendi yapısına', strike({ targetStructureId: fac.id }));
  red(w, 'kalkış: hedef yok', strike({ targetStructureId: 4444 }));
  red(w, 'kalkış: görev türü bilinmez', { ...strike({ targetStructureId: enemyFac.id }), plan: { ...planData(p0), type: 'nuke', targetStructureId: enemyFac.id } });
  red(w, 'kalkış: tip yok', { ...strike({ targetStructureId: enemyFac.id }), groups: [] });
  red(w, 'kalkış: 0 uçak', { ...strike({ targetStructureId: enemyFac.id }), groups: [{ specId: p0spec, count: 0 }] });
  red(w, 'kalkış: irtifa', { ...strike({ targetStructureId: enemyFac.id }), plan: { ...planData({ ...p0, targetStructureId: enemyFac.id }), altitude: 1e9 } });
  red(w, 'kalkış: devriye konumsuz', { op: 'launch', base: base.s.id, plan: planData(defaultPlan('cap', SPECS[p0spec])), groups: [g0], escorts: [] });
  red(w, 'kalkış: bozuk serbest yük', { ...strike({ targetStructureId: enemyFac.id }), groups: [{ ...g0, custom: { place: [{ hp: 'yok', store: 'yok', n: 99 }], kit: null } }] });
  red(w, 'kalkış: eksik plan', { op: 'launch', base: base.s.id, plan: { type: 'levelBomb' }, groups: [g0], escorts: [] });

  // Geçerli işler
  let spot: { x: number; z: number } | null = null;
  for (let d = 1400; d <= 5000 && !spot; d += 200) {
    for (let k = 0; k < 18 && !spot; k++) {
      const x = base.s.pos.x + Math.cos((k * Math.PI) / 9) * d;
      const z = base.s.pos.z + Math.sin((k * Math.PI) / 9) * d;
      if (w.checkPlacement(0, 'aa', x, z, 0).ok) spot = { x, z };
    }
  }
  let aaSite: Structure | undefined;
  if (spot) {
    const r = ok(w, 'batarya kur', { op: 'build', kind: 'aa', x: spot.x, z: spot.z, heading: 0 }, (r) => w.structureById(r.id!)?.kind === 'aa');
    aaSite = r.id !== undefined ? w.structureById(r.id) : undefined;
  } else check('batarya için yer', false);
  let road: { ax: number; az: number; bx: number; bz: number } | null = null;
  for (const r of w.roads.filter((x) => x.team === 0)) {
    const len = Math.hypot(r.bx - r.ax, r.bz - r.az);
    for (const [px, pz, dx, dz] of [[r.bx, r.bz, (r.bx - r.ax) / len, (r.bz - r.az) / len], [r.ax, r.az, (r.ax - r.bx) / len, (r.az - r.bz) / len]]) {
      for (const turn of [0, Math.PI / 2, -Math.PI / 2]) {
        const ex = px + (dx * Math.cos(turn) - dz * Math.sin(turn)) * 80;
        const ez = pz + (dx * Math.sin(turn) + dz * Math.cos(turn)) * 80;
        if (!road && w.checkRoad(0, px, pz, ex, ez).ok) road = { ax: px, az: pz, bx: ex, bz: ez };
      }
    }
  }
  const roadId = road ? ok(w, 'yol kur', { op: 'road', ...road }, (r) => w.roads.some((x) => x.id === r.id)).id : undefined;
  const lot = w.findLot(0, 'house');
  const houseId = lot ? ok(w, 'ev kur', { op: 'build', kind: 'house', x: lot.x, z: lot.z, heading: lot.heading }, (r) => w.structureById(r.id!)?.kind === 'house').id : undefined;
  const fighter = Object.keys(SPECS).find((id) => SPECS[id].role === 'fighter' && me.research.hasAircraft(id) && w.orderBlock(fac, id) === null)!;
  const queued = () => fac.factory!.queue.filter((q) => q.specId === fighter).length;
  ok(w, `uçak siparişi ×3 (${fighter})`, { op: 'orderAircraft', factory: fac.id, spec: fighter, n: 3 }, (r) => r.n === 3 && queued() >= 3);
  let q = queued();
  ok(w, 'siparişi iptal (en sondaki)', { op: 'cancelOrder', factory: fac.id, spec: fighter }, () => queued() === q - 1);
  q = fac.factory!.queue.length;
  ok(w, 'siparişi iptal (sırası verilen)', { op: 'cancelOrder', factory: fac.id, spec: fac.factory!.queue[0].specId, index: 0 }, () => fac.factory!.queue.length === q - 1);
  ok(w, 'top siparişi ×2', { op: 'orderGun', factory: fac.id, gun: 'mg', n: 2 }, (r) => r.n === 2);
  q = fac.factory!.gunQueue.length;
  ok(w, 'top siparişini iptal', { op: 'cancelGun', factory: fac.id, gun: 'mg' }, () => fac.factory!.gunQueue.length === q - 1);
  ok(w, 'teslim üssü', { op: 'deliverTo', factory: fac.id, base: base.s.id }, () => fac.factory!.deliverTo === base.s.id);
  ok(w, 'teslim kendiliğinden', { op: 'deliverTo', factory: fac.id, base: null }, () => fac.factory!.deliverTo === null);
  ok(w, 'sürekli üretim', { op: 'factoryRepeat', factory: fac.id, on: true }, () => fac.factory!.repeat === true);
  ok(w, 'sürekli üretim kapalı', { op: 'factoryRepeat', factory: fac.id, on: false }, () => fac.factory!.repeat === false);
  ok(w, 'botun kendi fabrikası, takım 1 adına', { op: 'factoryRepeat', factory: enemyFac.id, on: !enemyFac.factory!.repeat }, () => true, 1);
  const tech = TECH.find((t) => me.research.available(t) && !me.research.isActive(t.id) && !me.research.isQueued(t.id));
  if (tech) {
    ok(w, `araştır (${tech.id})`, { op: 'research', id: tech.id }, () => me.research.isActive(tech.id) || me.research.isQueued(tech.id));
    ok(w, 'araştırmayı iptal', { op: 'researchCancel', id: tech.id }, () => !me.research.isActive(tech.id) && !me.research.isQueued(tech.id));
  }
  const upKey = (Object.keys(BASE_UPGRADES) as BaseUpgrade[]).find((k) => !base.upgrades.has(k))!;
  ok(w, `üs tesisi (${upKey})`, { op: 'baseUpgrade', base: base.s.id, key: upKey }, () => base.job?.key === upKey || base.upgrades.has(upKey));
  red(w, 'üs tesisi: inşaat sürerken ikincisi', { op: 'baseUpgrade', base: base.s.id, key: (Object.keys(BASE_UPGRADES) as BaseUpgrade[]).find((k) => k !== upKey && !base.upgrades.has(k)) });
  ok(w, 'alarm açık', { op: 'alert', base: base.s.id, enabled: true }, () => base.alert.enabled);
  ok(w, 'alarm 3 uçak', { op: 'alert', base: base.s.id, count: 3 }, () => base.alert.count === 3);
  ok(w, 'alarm tipi', { op: 'alert', base: base.s.id, spec: fighter }, () => base.alert.specId === fighter);
  const hurt = w.structures.find((s) => s.team === 0 && s.active && !s.destroyed && !s.airbase && !s.factory && !w.fireCovers(s));
  if (hurt) {
    hurt.hp = hurt.maxHp * 0.5;
    ok(w, `onarım (${hurt.kind})`, { op: 'repair', id: hurt.id, on: true }, () => hurt.repairing);
    ok(w, 'onarımı durdur', { op: 'repair', id: hurt.id, on: false }, () => !hurt.repairing);
  }
  if (w.checkBaseFactory(base).ok) ok(w, 'üs fabrikası', { op: 'baseFactory', base: base.s.id }, (r) => !!w.structureById(r.id!)?.factory);
  else red(w, 'üs fabrikası: kural izin vermiyor', { op: 'baseFactory', base: base.s.id });
  if (sandbox) {
    ok(w, 'sandbox anahtarı', { op: 'sandbox', key: 'supply', on: !me.sandbox!.supply }, () => true);
    me.money = 0;
    ok(w, 'kasayı yenile', { op: 'refill' }, (r) => (r.n ?? 0) > 0 && me.money > 0);
    ok(w, 'top araştır (anında)', { op: 'research', id: 'hd_20' });
    step(w, 5);
    ok(w, 'top siparişi aa20 (anında)', { op: 'orderGun', factory: fac.id, gun: 'aa20', n: 1 });
    step(w, 5);
  }
  const gun: AAWeaponId = (me.gunStock.aa20 ?? 0) > 0 ? 'aa20' : 'mg';
  if (aaSite?.aa && aaSite.active && (me.gunStock[gun] ?? 0) > 0) {
    const slot = aaSite.aa.mounts.length < aaSite.aa.maxMounts ? aaSite.aa.mounts.length : 0;
    ok(w, `top tak (${gun})`, { op: 'installGun', id: aaSite.id, slot, gun }, () => aaSite!.aa!.mountAt(slot)?.weapon === gun);
    red(w, 'top tak: yuva dışı', { op: 'installGun', id: aaSite.id, slot: 99, gun });
    red(w, 'top tak: miras top', { op: 'installGun', id: aaSite.id, slot: 0, gun: 'valueOf' });
    const opt = aaSite.aa.options(me.research).find((o) => o.enabled);
    if (opt) ok(w, `batarya işi (${opt.key})`, { op: 'aaJob', id: aaSite.id, key: opt.key });
  } else console.log(`  (batarya hazır değil ya da top yok: top takma denenmedi)`);

  // Görevler: devriye (tekrarlı, geçmişe yazılır) ve serbest yüklü saldırı
  const fSpec = base.inventory.find((x) => SPECS[x.specId].role === 'fighter' && x.status === 'ready')?.specId;
  const sSpec = base.inventory.find((x) => SPECS[x.specId].role !== 'fighter' && x.status === 'ready')?.specId;
  if (fSpec) {
    const plan = defaultPlan('cap', SPECS[fSpec]);
    plan.targetPos = new Vector3(base.s.pos.x + 6000, 0, base.s.pos.z + 4000);
    plan.patrolRadius = 4000;
    plan.laps = 2;
    plan.stationTime = 900;
    const g: GroupData = { specId: fSpec, count: 2, loadoutId: SPECS[fSpec].loadouts[0].id, belt: plan.belt, formation: plan.formation, fuelFrac: 1, split: null };
    const hist = w.missionHistory.length;
    ok(w, `devriye kalkışı (${fSpec}, tekrarlı)`, launchCmd(base.s.id, plan, g, true), (r) => !!r.flights?.length && w.standing.some((o) => o.team === 0) && w.missionHistory.length === hist + 1);
  }
  const target = w.structures.filter((s) => s.team !== 0 && !s.destroyed && !s.airbase).sort((x, y) => x.pos.distanceTo(base.s.pos) - y.pos.distanceTo(base.s.pos))[0];
  if (sSpec && target) {
    const role = SPECS[sSpec].role;
    const type: MissionType = role === 'bomber' ? 'levelBomb' : role === 'dive' ? 'diveBomb' : 'attack';
    const plan = defaultPlan(type, SPECS[sSpec]);
    plan.targetStructureId = target.id;
    const lo = SPECS[sSpec].loadouts.find((l) => !l.reqs.length && l.place.length) ?? SPECS[sSpec].loadouts[0];
    const g: GroupData = { specId: sSpec, count: 2, loadoutId: lo.id, belt: plan.belt, formation: plan.formation, fuelFrac: 1, split: null, custom: { place: lo.place.map((x) => ({ ...x })), kit: lo.id } };
    ok(w, `${type} kalkışı (${sSpec}, serbest yük)`, launchCmd(base.s.id, plan, g, false), (r) => !!r.flights?.length);
  }
  step(w, 90);
  if (sSpec) check('serbest yük uçakta', w.aircraft.some((x) => x.team === 0 && x.stores.loadout.id === `custom:${sSpec}`));
  const strikeFl = w.flights.find((f) => f.team === 0 && f.plan.type !== 'cap');
  const other = w.structures.find((s) => s.team !== 0 && !s.destroyed && !s.airbase && s.id !== target?.id);
  if (strikeFl && other) {
    red(w, 'yeni hedef: kendi yapımız', { op: 'retarget', flight: strikeFl.id, target: fac.id });
    if (w.canRetargetStrike(strikeFl)) ok(w, 'yeni hedef', { op: 'retarget', flight: strikeFl.id, target: other.id });
  }
  const capFl = w.flights.find((f) => f.team === 0 && f.plan.type === 'cap');
  if (capFl) {
    red(w, 'geri çağır: başka takım adına', { op: 'recall', flight: capFl.id }, 1);
    ok(w, 'geri çağır', { op: 'recall', flight: capFl.id }, () => capFl.stats.recalled);
  }
  const so = w.standing.find((x) => x.team === 0);
  if (so) {
    ok(w, 'tekrarı durdur', { op: 'stopRepeat', id: so.id }, () => !w.standing.includes(so));
    red(w, 'bayat: durmuş tekrar', { op: 'stopRepeat', id: so.id });
  }
  const sellSpec = base.inventory.find((x) => x.status === 'ready')?.specId;
  if (sellSpec) ok(w, `uçak sat (${sellSpec})`, { op: 'disposeAircraft', spec: sellSpec, n: 1 }, (r) => r.n === 1);
  if (sandbox && (me.gunStock.mg ?? 0) > 0) ok(w, 'top elden çıkar', { op: 'disposeGun', gun: 'mg', n: 1 }, (r) => r.n === 1);
  const house = houseId !== undefined ? w.structureById(houseId) : undefined;
  const lot2 = house ? w.findLot(0, 'house') : null;
  if (house && lot2) ok(w, 'ev taşı', { op: 'move', id: house.id, x: lot2.x, z: lot2.z, heading: lot2.heading }, () => Math.hypot(house.pos.x - lot2.x, house.pos.z - lot2.z) < 1);
  if (aaSite) {
    const id = aaSite.id;
    ok(w, 'batarya yık', { op: 'demolish', id }, () => !w.structureById(id) || !!w.structureById(id)?.destroyed);
    red(w, 'bayat: yıkılan bataryaya top tak', { op: 'installGun', id, slot: 0, gun: 'mg' });
  }
  if (roadId !== undefined) {
    ok(w, 'yol kaldır', { op: 'roadRemove', id: roadId }, () => !w.roads.some((x) => x.id === roadId));
    red(w, 'bayat: kaldırılan yol', { op: 'roadRemove', id: roadId });
  }
  if (!sandbox) {
    ok(w, 'karışık ağaçla devam', { op: 'nationMixed' }, () => !!w.setup?.mixed);
    ok(w, 'ülkeye geç (de)', { op: 'nation', nation: 'de' }, () => me.nation === 'de');
    red(w, 'ülke: ikinci kez', { op: 'nation', nation: 'uk' });
  }
  step(w, 60);
  check('bir dakika sonra dünya yürüyor', w.time > 180, Math.round(w.time));
}

// ---------------------------------------------------------------- hava emirleri (it dalaşı)
function airOrders(): void {
  console.log('\n== it dalaşı: hava emirleri');
  const w = new World();
  dogfight(w, ['spitfire1', 4], ['bf109e', 4], { sep: 3000 });
  step(w, 15);
  const own = w.aircraft.filter((x) => x.team === 0 && w.canOrder(x));
  const foes = w.aircraft.filter((x) => x.team !== 0 && x.airborne);
  if (!own.length || !foes.length) {
    check('emir alabilen avcı ve düşman', false, { own: own.length, foes: foes.length });
    return;
  }
  const ac = own[0];
  const e = foes[foes.length - 1];
  red(w, 'emir: kendi uçağına', { op: 'airOrder', ac: ac.id, target: own[1]?.id ?? ac.id });
  red(w, 'emir: düşmanın uçağıyla', { op: 'airOrder', ac: e.id, target: ac.id });
  red(w, 'emir: yok uçak', { op: 'airOrder', ac: ac.id, target: 999999 });
  red(w, 'emri kaldır: emir yok', { op: 'clearOrder', ac: ac.id });
  ok(w, 'hava hedefi ver', { op: 'airOrder', ac: ac.id, target: e.id }, (r) => ac.brain.order === e.id && !!r.text);
  step(w, 20);
  if (ac.brain.order !== null) ok(w, 'emri kaldır', { op: 'clearOrder', ac: ac.id }, () => ac.brain.order === null);
  step(w, 10);
  const fl = w.flights.find((f) => f.team === 0)!;
  red(w, 'geri çağır: düşman kolu', { op: 'recall', flight: w.flights.find((f) => f.team !== 0)!.id });
  ok(w, 'geri çağır', { op: 'recall', flight: fl.id }, () => fl.stats.recalled);
  step(w, 25);
  const e2 = w.aircraft.find((x) => x.team !== 0 && x.airborne);
  if (e2 && fl.alive.length) {
    red(w, 'dönüşten çevir: kendi uçağına', { op: 'redirect', flight: fl.id, target: fl.alive[0].id });
    const r = run(w, 0, { op: 'redirect', flight: fl.id, target: e2.id });
    check('dönüşten çevir (olduysa uçak sayısı, olmadıysa neden)', r.ok ? (r.n ?? 0) > 0 : r.error === 'refused', said(r));
  }
}

campaign(false);
campaign(true);
airOrders();
console.log(hata ? `\n${hata} denetim tutmadı` : '\nhepsi tamam');
process.exit(hata ? 1 : 0);
