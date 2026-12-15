// Çalıştırma: node tools/sim/calistir.mjs sandbox_donem <bölüm> [seçenekler]
// Basic sandbox modunun başlangıç dönemleri, kasa yenileme ve personel anahtarı (erken erişim, 2026-12-15). Bölümler:
//  baslangic               her dönem × ülke: filo, araştırma, para, maden, ev; filonun tamamı personelle kalkabiliyor mu
//  kasa                    yenileme: tutar, kazanç sayılmaması, yenilenemediği hâller, eski kayıt
//  personel                kural açık ve kapalıyken üretim, kalkış, iniş; maç ortasında kapatıp açmak
//  kayit                   kaydet ve yükle: dönem, kasa tutarı, personel anahtarı; alanları olmayan eski sandbox kaydı
//  ucus [dönem] [ülke]     dönem filosu gerçekten kalkar, hedefini vurur ve iner mi (bot barışçıl)
//  botlar <dk> <dönem> <tohum>  beş ülkenin botları birbirine karşı: kazanç, filo, düşürme, elenme (JSON satırı)
//  mac <hazır maç> <dönem> <dk> <tohum>  hazır maç uzun sürünce ne olur (oyuncu hiçbir şey yapmaz): yapı, uçak, hesap yükü, elenme
import { World } from '../../src/sim/world';
import { setupCampaign, type SandboxSetup } from '../../src/sim/campaign';
import { ERA_START, START_ERAS, eraAircraft, eraFleet, fleetPlanes, fleetText, lineDone, type StartEra } from '../../src/sim/eras';
import { NATIONS, inNation, nationOf, type NationId } from '../../src/sim/nations';
import { SLOT_ORDER, TECH, TECH_BY_ID, requiresOf, techVisible } from '../../src/sim/tech';
import { SPECS } from '../../src/sim/aircraft/specs';
import { loadoutAllowed } from '../../src/sim/aircraft/stores';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';
import { plan, sweep } from '../../src/sim/scenarios';
import { defaultLoadout, type MissionType } from '../../src/sim/ai/missions';
import { PRESETS, applyPreset, newConfig, setEra } from '../../src/ui/sandboxMatch';

const PART = process.argv[2] ?? 'baslangic';

function seed(n: number): void {
  let a = n >>> 0;
  Math.random = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

let fails = 0;
function check(name: string, ok: boolean, info?: unknown): void {
  if (!ok) fails++;
  console.log(`${ok ? 'TAMAM' : 'HATA '} ${name}${info !== undefined ? ` — ${typeof info === 'string' ? info : JSON.stringify(info)}` : ''}`);
}

function campaign(sb: SandboxSetup | undefined, enemies = 1, nation?: NationId, bots?: NationId[], demo = false): World {
  const w = new World();
  setupCampaign(w, { enemies, playerName: 'Deneme', sandbox: sb, nation, bots, demo });
  return w;
}

function minutes(w: World, m: number, each?: () => boolean | void): void {
  for (let k = 0; k < m * 60; k++) {
    for (let i = 0; i < 60; i++) w.step(1 / 60);
    w.events.length = 0;
    if (each?.()) return;
  }
}

const IDS = NATIONS.map((n) => n.id);
const homeOf = (w: World, team: number) => w.structures.find((s) => s.team === team && s.kind === 'airbase')!.airbase!;
const factoryOf = (w: World, team: number) => w.structures.find((s) => s.team === team && s.kind === 'factory')!;

// ---------------------------------------------------------------- başlangıç
function starts(): void {
  for (const era of START_ERAS) {
    for (const nation of [...IDS, undefined]) {
      seed(7);
      const bots = IDS.filter((x) => x !== nation).slice(0, 4);
      const w = campaign({ money: ERA_START[era].money, era }, 4, nation, bots);
      const bad: string[] = [];
      for (const t of w.teams) {
        const tag = `${t.name}/${t.nation ?? '-'}`;
        const fleet = eraFleet(era, t.nation, t.id);
        const ab = homeOf(w, t.id);
        const have: Record<string, number> = {};
        for (const af of ab.inventory) have[af.specId] = (have[af.specId] ?? 0) + 1;
        const want = Object.fromEntries(fleetPlanes(fleet));
        if (JSON.stringify(have) !== JSON.stringify(want)) bad.push(`${tag} filo ${JSON.stringify(have)} ≠ ${JSON.stringify(want)}`);
        for (const id of Object.keys(want)) {
          if (!t.research.hasAircraft(id)) bad.push(`${tag} ${id} araştırılmamış`);
          if (!w.canProduce(t.id, id)) bad.push(`${tag} ${id} üretilemez`);
          const sp = SPECS[id];
          const type: MissionType = sp.role === 'fighter' ? 'cap' : sp.role === 'bomber' ? 'levelBomb' : sp.role === 'diveBomber' ? 'diveBomb' : 'attack';
          const lo = defaultLoadout(sp, type, (x) => t.research.has(x), 80000, false);
          const l = sp.loadouts.find((x) => x.id === lo);
          if (!l || !loadoutAllowed(l, (x) => t.research.has(x))) bad.push(`${tag} ${id} yük yok (${lo})`);
          if (sp.role !== 'fighter' && l && !l.bombCount && !l.rocketCount) bad.push(`${tag} ${id} boş yükle kalkar (${lo})`);
        }
        // Araştırma tutarlı mı: önkoşulları açık, ülkede görünür, başka ülkenin uçağı yok
        for (const id of t.research.done) {
          const n = TECH_BY_ID[id];
          if (!n) { bad.push(`${tag} tanımsız ${id}`); continue; }
          if (n.future) bad.push(`${tag} gelecekteki ${id}`);
          if (n.specId && !inNation(t.nation, n.specId)) bad.push(`${tag} yabancı uçak ${id}`);
          if (!techVisible(n, t.nation)) bad.push(`${tag} görünmeyen ${id}`);
          // Ülkenin başlangıç uçakları olağan harekâtta da önkoşulsuz açıktır
          const given = !!n.specId && !!nationOf(t.nation)?.research.includes(n.specId);
          if (era > 1 && !given) for (const q of requiresOf(n, t.nation)) if (!t.research.done.has(q) && techVisible(TECH_BY_ID[q], t.nation)) bad.push(`${tag} ${id} önkoşulu eksik: ${q}`);
        }
        if (t.ai && t.research.done.has('ac_me262u4')) bad.push(`${tag} botta Me 262 A-1a/U4 açık`);
        if (t.money !== ERA_START[era].money) bad.push(`${tag} para ${t.money}`);
        const mines = w.structures.filter((s) => s.team === t.id && s.kind === 'mine').length;
        if (mines !== ERA_START[era].mines) bad.push(`${tag} maden ${mines}`);
        const homes = w.structures.filter((s) => s.team === t.id && (s.def.population ?? 0) > 0 && s.kind !== 'townhall').length;
        if (homes !== 4) bad.push(`${tag} ev ${homes}`);
        if (era === 4 && !SLOT_ORDER.every((k) => lineDone(t.research, k) || (t.ai && k === 'vehicle'))) bad.push(`${tag} 4. dönemde araştırılacak iş kaldı`);
        if (era < 4 && lineDone(t.research, 'vehicle')) bad.push(`${tag} uçak hattı bitmiş görünüyor`);
      }
      if (nation) {
        const a = eraAircraft(era, nation);
        const tree = TECH.filter((t) => t.kind === 'aircraft' && !t.future && t.specId && inNation(nation, t.specId));
        const open = tree.filter((t) => w.teams[0].research.done.has(t.id)).length;
        if (a.open !== open || a.all !== tree.length) bad.push(`penceredeki sayı ${a.open}/${a.all}, gerçek ${open}/${tree.length}`);
      }
      // Evlere personel ilk saniyelerde yerleşir; filonun tamamı kalkabilmeli
      minutes(w, 1);
      for (const t of w.teams) {
        const need = homeOf(w, t.id).inventory.reduce((n, af) => n + (af.status === 'ready' ? SPECS[af.specId].crew : 0), 0);
        const flying = w.teams[t.id].personnel.reserved;
        if (w.crewFree(t.id) < need) bad.push(`${t.name} personel ${w.crewFree(t.id)} < ${need} (uçuşta ${flying})`);
      }
      check(`${era}. dönem, ${nation ?? 'ülkesiz'}: ${fleetText(eraFleet(era, nation, 0))}`, bad.length === 0, bad.length ? bad.slice(0, 8) : undefined);
    }
  }
}

// ---------------------------------------------------------------- kasa yenileme
function refill(): void {
  const run = (sb: SandboxSetup | undefined) => {
    seed(7);
    const w = campaign(sb, 1, 'uk', ['de']);
    minutes(w, 0.2);
    return w;
  };
  let w = run({ money: 100000 });
  const t = w.teams[0];
  check('başta yenilenecek tutar girilen para', w.refillTo(0) === 100000, w.refillTo(0));
  w.teams[0].money = 100000;
  check('kasa doluyken eklemez', w.refillMoney(0) === 0 && t.money === 100000, t.money);
  // Harcayıp yenile
  const spent0 = t.spent;
  w.pay(0, 95000, 'deneme', 'building' as never);
  const before = { money: t.money, earned: t.earned, spent: t.spent, flow: JSON.stringify(t.flow), rate: w.incomeRate(0) };
  const add = w.refillMoney(0);
  check('harcanan kadar ekler', add === 100000 - before.money && t.money === 100000, { önce: before.money, eklenen: add, sonra: t.money });
  check('kazanç, gider, kalemler ve dakikalık gelir değişmez', t.earned === before.earned && t.spent === before.spent && t.spent > spent0 && JSON.stringify(t.flow) === before.flow && w.incomeRate(0) === before.rate,
    { kazanç: t.earned, gider: t.spent, dakikada: w.incomeRate(0) });
  check('hesap hareketlerinde satır var', t.ledger.some((e) => e.amount === add), t.ledger.slice(-1)[0]);
  // Yarım kalan sipariş: para bitince üretim yenilemeden sonra sürer
  t.money = 0;
  const f = factoryOf(w, 0);
  const id = homeOf(w, 0).inventory.find((af) => SPECS[af.specId].role === 'fighter')!.specId;
  check('parasız sipariş alınmaz', !w.orderAircraft(f, id), w.orderBlock(f, id));
  w.refillMoney(0);
  check('yenileyince sipariş alınır', w.orderAircraft(f, id), w.orderBlock(f, id));
  t.money = 250000;
  check('kazançla başlangıç tutarını geçen kasaya dokunmaz', w.refillMoney(0) === 0 && t.money === 250000, t.money);
  check('bot yenileyemez', w.refillTo(1) === null && w.refillMoney(1) === 0);
  t.eliminated = true;
  check('elenen taraf yenileyemez', w.refillTo(0) === null && w.refillMoney(0) === 0);
  w = run({ money: 0 });
  check('0 kr ile başlayan olağan başlangıç parasına çıkar', w.refillTo(0) === 35000 && w.refillMoney(0) > 0 && w.teams[0].money === 35000, w.teams[0].money);
  w = run({ money: 500000, free: true });
  check('her şey bedavayken yenileme yok', w.refillTo(0) === null);
  w = run(undefined);
  check('sandbox dışında yenileme yok', w.refillTo(0) === null && w.refillMoney(0) === 0);
}

// ---------------------------------------------------------------- personel
function crews(): void {
  const start = (noCrew: boolean) => {
    seed(11);
    const w = campaign({ money: 1000000, produce: true, noCrew, behaviors: ['peaceful'] }, 1, 'us', ['de']);
    minutes(w, 1);
    return w;
  };
  const order = (w: World, n: number) => {
    const f = factoryOf(w, 0);
    let k = 0;
    let why: string | null = null;
    for (let i = 0; i < n; i++) {
      why = w.orderBlock(f, 'p40e');
      if (why) break;
      if (w.orderAircraft(f, 'p40e')) k++;
      minutes(w, 0.1);
    }
    return { k, why };
  };
  const on = start(false);
  const a = order(on, 14);
  check('kural açıkken (kontrol) sipariş personelle sınırlı', a.k < 14 && !!a.why, a);
  const off = start(true);
  const b = order(off, 14);
  check('kural kapalıyken 14 sipariş de alınır', b.k === 14, b);
  minutes(off, 1);
  const ab = homeOf(off, 0);
  const ready = ab.readyOf('p40e').length;
  check('siparişler hangara geldi', ready >= 18, { hazır: ready, kapasite: ab.capacity });
  check('boşta kişi sınırsız, bakımcı sayılmaz', off.crewFree(0) === Infinity && off.maintOf(0) === 0);
  check('botun kuralı açık', off.personnelOn(1) && Number.isFinite(off.crewFree(1)));
  // Hepsi birden kalkar, kimse personelden düşmez
  const people = off.teams[0].personnel.people;
  const enemy = homeOf(off, 1).s.pos;
  const p = plan('cap', 'p40e', sweep(ab.s.pos.clone().lerp(enemy, 0.15), 2500, 4000));
  p.duration = 4;
  off.launchPackage(ab, p, [{ specId: 'p40e', count: 12 }]);
  let air = 0;
  minutes(off, 14, () => { air = Math.max(air, off.aircraft.filter((x) => x.team === 0 && x.airborne).length); });
  check('12 avcı birlikte havada', air === 12, air);
  check('uçuşta kişi ayrılmaz, nüfus aynı', off.teams[0].personnel.reserved === 0 && off.teams[0].personnel.people >= people, off.teams[0].personnel);
  // Maç ortasında kuralı açmak: uçaklar havadayken
  off.teams[0].sandbox!.noCrew = false;
  const free = off.crewFree(0);
  check('kural geri açılınca eksi kişi çıkmaz', free === 0, { boşta: free, uçak: ab.inventory.length, nüfus: off.teams[0].personnel.people });
  minutes(off, 45, () => !off.aircraft.some((x) => x.team === 0 && x.airborne));
  minutes(off, 3);
  const home = ab.inventory.filter((x) => x.specId === 'p40e').length;
  check('havadakiler döndü, rezerv sıfır', off.teams[0].personnel.reserved === 0 && home >= ready - 1, { hangarda: home, rezerv: off.teams[0].personnel.reserved, havada: off.aircraft.filter((x) => x.team === 0 && x.airborne).length });
  check('kural açıkken yeni sipariş personel ister', !!off.orderBlock(factoryOf(off, 0), 'p40e'), off.orderBlock(factoryOf(off, 0), 'p40e'));
  // Tersi: kural açıkken kalkan uçakların kişileri, kural kapatılınca da geri döner
  const rev = start(false);
  const rb = homeOf(rev, 0);
  const rp = plan('cap', 'p40e', sweep(rb.s.pos.clone().lerp(homeOf(rev, 1).s.pos, 0.15), 2500, 4000));
  rp.duration = 4;
  rev.launchPackage(rb, rp, [{ specId: 'p40e', count: 4 }]);
  minutes(rev, 6);
  const res = rev.teams[0].personnel.reserved;
  rev.teams[0].sandbox!.noCrew = true;
  minutes(rev, 45, () => !rev.aircraft.some((x) => x.team === 0 && x.airborne));
  // Son inen uçak hangara girince kişisi boşa çıkar
  minutes(rev, 3);
  check('kural kapatılınca da havadakilerin kişileri geri döner', res === 4 && rev.teams[0].personnel.reserved === 0, { uçarken: res, sonra: rev.teams[0].personnel.reserved });
  // İtfaiye: personelsiz kurulur ve yükselir
  const fs = off.teams[0];
  fs.sandbox!.noCrew = true;
  check('itfaiye kadrosu tam sayılır', off.staffRatio(0) === 1);
}

// ---------------------------------------------------------------- kayıt
function saves(): void {
  seed(5);
  const w = campaign({ money: 250000, era: 3, noCrew: true, supply: true, behaviors: ['aggressive', 'peaceful'], maxSpeed: 8 }, 2, 'jp', ['us', 'uk']);
  minutes(w, 12);
  w.teams[0].money = 1234;
  const d = JSON.parse(JSON.stringify(serializeWorld(w, 'campaign')));
  const done = [...w.teams[0].research.done].sort().join();
  const fleet = homeOf(w, 0).inventory.map((a) => a.specId).sort().join();
  const v = deserializeWorld(d);
  const t = v.teams[0];
  check('yüklenince araştırma aynı', [...t.research.done].sort().join() === done, t.research.done.size);
  check('yüklenince filo aynı', homeOf(v, 0).inventory.map((a) => a.specId).sort().join() === fleet, fleet);
  check('yüklenince kasa tutarı ve anahtarlar aynı', t.sandbox?.money === 250000 && !!t.sandbox?.noCrew && !!t.sandbox?.supply && v.refillTo(0) === 250000, t.sandbox);
  check('yükledikten sonra yenilenir', v.refillMoney(0) === 250000 - 1234 && t.money === 250000, t.money);
  check('botların davranışı ve hız aynı', v.behaviorOf(1) === 'aggressive' && v.behaviorOf(2) === 'peaceful' && v.rules?.maxSpeed === 8, [v.behaviorOf(1), v.behaviorOf(2), v.rules]);
  minutes(v, 5);
  check('yüklenen oyun 5 dk sürer', Number.isFinite(t.money) && v.time > w.time);
  // Canlıdaki ilk sandbox kaydı: yalnız üç anahtar vardı, tutar ve personel yok
  const old = JSON.parse(JSON.stringify(d));
  old.teams[0].sandbox = { build: true, research: false, produce: true };
  delete old.rules;
  for (const c of old.commanders) delete c.opts.behavior;
  const o = deserializeWorld(old);
  check('eski sandbox kaydı: personel kuralı açık, kasa 100.000\'e yenilenir', o.personnelOn(0) && o.refillTo(0) === 100000 && o.refillMoney(0) === 100000 - 1234, o.teams[0].sandbox);
  minutes(o, 3);
  check('eski sandbox kaydı 3 dk sürer', Number.isFinite(o.teams[0].money));
  // Sandbox olmayan kayıt
  seed(5);
  const n = campaign(undefined, 1, 'uk', ['de']);
  minutes(n, 1);
  const n2 = deserializeWorld(JSON.parse(JSON.stringify(serializeWorld(n, 'campaign'))));
  check('olağan kayıtta sandbox yok', !n2.teams[0].sandbox && n2.refillTo(0) === null && n2.personnelOn(0) && !n2.rules);
}

// ---------------------------------------------------------------- uçuş
function flights(): void {
  const eras = process.argv[3] && process.argv[3] !== '-' ? [Number(process.argv[3]) as StartEra] : ([2, 3, 4] as StartEra[]);
  const nats = process.argv[4] ? [process.argv[4] as NationId] : IDS;
  for (const era of eras) {
    for (const nation of nats) {
      seed(100 + era * 10 + IDS.indexOf(nation));
      const foe = IDS[(IDS.indexOf(nation) + 1) % IDS.length];
      const w = campaign({ money: ERA_START[era].money, era, behaviors: ['peaceful'] }, 1, nation, [foe]);
      // Bot yalnız hedef: bataryası yok, vurulan kendi kazasını gizlemesin
      for (const s of w.structures) if (s.team === 1 && s.aa) s.hp = 0;
      minutes(w, 1);
      const ab = homeOf(w, 0);
      const total = ab.inventory.length;
      const target = w.structures.filter((s) => s.team === 1 && s.kind === 'mine').sort((x, y) => x.pos.distanceTo(ab.s.pos) - y.pos.distanceTo(ab.s.pos))[0];
      const km = Math.round(Math.hypot(target.pos.x - ab.s.pos.x, target.pos.z - ab.s.pos.z) / 1000);
      const hp0 = target.hp;
      const fleet = fleetPlanes(eraFleet(era, nation, 0));
      let want = 0;
      for (const [id, n] of fleet) {
        const sp = SPECS[id];
        want += n;
        if (sp.role === 'fighter') {
          const p = plan('cap', id, sweep(ab.s.pos.clone().lerp(target.pos, 0.25), sp.cruiseAlt, 6000));
          p.duration = 6;
          w.launchPackage(ab, p, [{ specId: id, count: n }]);
        } else {
          const type: MissionType = sp.role === 'bomber' ? 'levelBomb' : sp.role === 'diveBomber' ? 'diveBomb' : 'attack';
          const p = plan(type, id, { targetStructureId: target.id, altitude: type === 'attack' ? 1500 : 4500 });
          w.launchPackage(ab, p, [{ specId: id, count: n }]);
        }
      }
      let air = 0;
      let mins = 0;
      minutes(w, 120, () => {
        const n = w.aircraft.filter((x) => x.team === 0 && x.airborne).length;
        air = Math.max(air, n);
        mins = w.time / 60;
        return w.time > 600 && n === 0 && !w.flights.some((f) => f.team === 0 && f.phase !== 'done');
      });
      const left = ab.inventory.length;
      const lost = w.logs.filter((l) => l.cat === 'kill').map((l) => l.text);
      const hit = Math.round(((hp0 - Math.max(0, target.hp)) / hp0) * 100);
      const ok = air >= want - 1 && left >= total - 1 && hit > 0;
      check(`${era}. dönem ${nation}: ${fleetText(eraFleet(era, nation, 0))}`, ok, { hedef: `${km} km`, havada: `${air}/${want}`, dönen: `${left}/${total}`, hedefHasarı: `%${hit}`, dk: Math.round(mins), ...(lost.length ? { kayıp: lost } : {}) });
    }
  }
}

// ---------------------------------------------------------------- beş ülkenin botları
function bots(): void {
  const mins = Number(process.argv[3] ?? 240);
  const era = Number(process.argv[4] ?? 2) as StartEra;
  const s = Number(process.argv[5] ?? 1);
  seed(s);
  // Yerler sabit: ülkeler tohumla kayar, hiçbir ülke hep aynı yerde olmasın
  const order = IDS.map((_, i) => IDS[(i * (1 + (s % 4)) + s) % 5]);
  const w = campaign({ money: ERA_START[era].money, era }, 4, order[0], order.slice(1), true);
  const lost: number[] = w.teams.map(() => 0);
  const rc = (w as unknown as { releaseCrew(ac: { team: number }, l: boolean): void }).releaseCrew.bind(w);
  (w as unknown as { releaseCrew(ac: { team: number }, l: boolean): void }).releaseCrew = (ac, l) => {
    if (l) lost[ac.team]++;
    rc(ac, l);
  };
  const made: Record<string, number>[] = w.teams.map(() => ({}));
  const oa = w.orderAircraft.bind(w);
  w.orderAircraft = (st, id) => {
    const ok = oa(st, id);
    if (ok) made[st.team][id] = (made[st.team][id] ?? 0) + 1;
    return ok;
  };
  const out: (number | null)[] = w.teams.map(() => null);
  const t0 = Date.now();
  const snap: Record<string, unknown>[] = [];
  minutes(w, mins, () => {
    for (const t of w.teams) if (t.eliminated && out[t.id] === null) out[t.id] = Math.round(w.time / 60);
    if (w.winner !== null) return true;
  });
  for (const t of w.teams) {
    const planes: Record<string, number> = {};
    for (const b of w.airbasesOf(t.id)) for (const af of b.inventory) planes[af.specId] = (planes[af.specId] ?? 0) + 1;
    snap.push({
      ulke: t.nation, kazanc: Math.round(t.earned), para: Math.round(t.money), dusurme: t.kills, kayip: lost[t.id], filo: Object.values(planes).reduce((a, b) => a + b, 0), elendi: out[t.id],
      us: w.airbasesOf(t.id).length, maden: w.structures.filter((x) => x.team === t.id && x.kind === 'mine' && !x.destroyed).length,
      ucaklar: planes, uretim: made[t.id], arastirma: t.research.done.size, bitti: SLOT_ORDER.filter((k) => lineDone(t.research, k)),
    });
  }
  console.log(JSON.stringify({ donem: era, tohum: s, dk: Math.round(w.time / 60), kazanan: w.winner === null ? null : w.teams[w.winner].nation, sn: Math.round((Date.now() - t0) / 1000), taraflar: snap }));
  process.exit(0);
}

// ---------------------------------------------------------------- hazır maç uzun sürünce
function match(): void {
  const preset = PRESETS.find((p) => p.id === process.argv[3]) ?? PRESETS[0];
  const era = Number(process.argv[4] ?? 1) as StartEra;
  const mins = Number(process.argv[5] ?? 240);
  seed(Number(process.argv[6] ?? 1));
  // Kurulum penceredeki gibi (mainMenu.ts sandboxSetup)
  const c = newConfig();
  const n = applyPreset(c, preset);
  setEra(c, n, era);
  const w = campaign({ money: c.money, era: c.era, ...c.fast, free: c.free, endless: c.endless, maxSpeed: 8, behaviors: c.behaviors.slice(0, n) }, n, 'us');
  console.log(`${preset.id}, ${era}. dönem: ${n} bot, ${c.money} kr, ${JSON.stringify(w.rules)}`);
  let t0 = Date.now();
  let air = 0;
  for (let h = 30; h <= mins; h += 30) {
    minutes(w, 30, () => { air = Math.max(air, w.aircraft.filter((a) => a.airborne).length); });
    const live = w.structures.filter((s) => !s.destroyed);
    const kinds: Record<string, number> = {};
    for (const s of live) if (s.team > 0) kinds[s.kind] = (kinds[s.kind] ?? 0) + 1;
    const fleet = w.teams.map((t) => w.airbasesOf(t.id).reduce((a, b) => a + b.inventory.length, 0) + w.aircraft.filter((a) => a.team === t.id && a.status !== 'dead').length);
    console.log(`  ${String(h).padStart(3)}. dk: yapı ${w.structures.length} (ayakta ${live.length}), filo ${fleet.join('/')}, en çok havada ${air}, dakikası ${((Date.now() - t0) / 30).toFixed(0)} ms, elenen ${w.teams.filter((t) => t.eliminated).map((t) => t.id).join() || '-'}, kazanan ${w.winner ?? '-'}; botlar ${Object.entries(kinds).map(([k, v]) => `${k} ${v}`).join(' ')}`);
    t0 = Date.now();
    air = 0;
    if (w.winner !== null) break;
  }
  check('kimse NaN ya da eksi para görmedi', w.teams.every((t) => Number.isFinite(t.money) && t.money >= -1), w.teams.map((t) => Math.round(t.money)));
  check('uçaklar ve yapılar sayılabilir yerlerde', w.aircraft.every((a) => Number.isFinite(a.pos.x + a.pos.y + a.pos.z)) && w.structures.every((s) => Number.isFinite(s.pos.x + s.hp)));
}

if (PART === 'botlar') bots();
else if (PART === 'mac') match();
else if (PART === 'kasa') refill();
else if (PART === 'personel') crews();
else if (PART === 'kayit') saves();
else if (PART === 'ucus') flights();
else starts();
console.log(fails ? `${fails} HATA` : 'HEPSİ TAMAM');
process.exit(fails ? 1 : 0);
