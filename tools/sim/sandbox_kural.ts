// Çalıştırma: node tools/sim/calistir.mjs sandbox_kural [dakika (90)] [tohum (7)]
// Basic sandbox modunun maç kuralları (erken erişim, 2026-12-14). Her denemenin yanında kuralı kapalı kontrol koşusu:
//  1. Botların davranışı: barışçıl, savunmacı, saldırgan üç bot ve normal üç bot (oyuncu hiçbir şey yapmaz). Kalkışlar takım ve
//     görev türüne göre sayılır (bütün kalkışlar launchPackage'dan geçer); ilk baskının ve ilk büyük akının zamanı.
//  2. Sınırsız yakıt ve mermi: oyuncunun dört avcısı en yakın düşman üssünün üstüne devriyeye; yakıt ve mermi azalıyor mu.
//  3. Anında onarım: yarı hasarlı maden, onarım açılınca bir karede tam mı, bedel ödendi mi.
//  4. Her şey bedava: oyuncunun siparişi para düşürmez; 30 dk sonra botların kasası aynı.
//  5. Sonsuz: botun bütün yapıları yıkılınca elenmez, kazanan çıkmaz.
import { World } from '../../src/sim/world';
import { setupCampaign, type SandboxSetup } from '../../src/sim/campaign';
import type { Behavior } from '../../src/sim/commander';
import { plan, sweep } from '../../src/sim/scenarios';
import { SPECS } from '../../src/sim/aircraft/specs';

const MINS = Number(process.argv[2] ?? 90);
const SEED = Number(process.argv[3] ?? 7);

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

function campaign(sb: SandboxSetup | undefined, enemies: number): World {
  const w = new World();
  setupCampaign(w, { enemies, playerName: 'Deneme', sandbox: sb });
  return w;
}

function minutes(w: World, m: number, each?: () => void): void {
  for (let k = 0; k < m * 60; k++) {
    for (let i = 0; i < 60; i++) w.step(1 / 60);
    w.events.length = 0;
    each?.();
  }
}

// Kalkış sayacı (prototipte, bütün dünyalar için)
interface Launch { world: World; t: number; team: number; type: string; n: number }
const launches: Launch[] = [];
const proto = World.prototype;
const launch = proto.launchPackage;
proto.launchPackage = function (this: World, base, p, groups, escorts) {
  launches.push({ world: this, t: this.time, team: base.s.team, type: p.type, n: groups.reduce((a, g) => a + g.count, 0) });
  return launch.call(this, base, p, groups, escorts);
};
const RAID = new Set(['levelBomb', 'diveBomb', 'attack']);
// Oyuncunun uçaklarının attığı mermi (sınırsız mermi denetiminde ateş edildi mi)
let rounds = 0;
const spawn = proto.spawnGunRound;
proto.spawnGunRound = function (this: World, ac, ...rest) {
  if (ac.team === 0) rounds++;
  return spawn.call(this, ac, ...rest);
};

// Uçak siparişleri (takım ve role göre)
const orders: { world: World; team: number; role: string }[] = [];
const order = proto.orderAircraft;
proto.orderAircraft = function (this: World, s, id) {
  const ok = order.call(this, s, id);
  if (ok) orders.push({ world: this, team: s.team, role: SPECS[id].role });
  return ok;
};

// 1. Davranışlar. Not: bu ölçekte (200 km) pike kolunun gidiş-dönüşü ~1 saat sürer; başlangıçta iki saldırı uçağıyla ilk saatte
// bot başına bir baskın olur. Saldırganın farkı: ilk baskın erken ve büyük, saldırı uçağı payı yüksek.
interface BotRun { all: number; raids: number; raidPlanes: number; firstRaid: number | null; firstSize: number; types: Record<string, number>; built: Record<string, number> }
function behaviorRun(bs: Behavior[]): Map<number, BotRun> {
  seed(SEED);
  const w = campaign({ money: 35000, behaviors: bs }, bs.length);
  minutes(w, MINS);
  const out = new Map<number, BotRun>();
  for (let team = 1; team <= bs.length; team++) {
    const ls = launches.filter((l) => l.world === w && l.team === team);
    const types: Record<string, number> = {};
    for (const l of ls) types[l.type] = (types[l.type] ?? 0) + 1;
    const built: Record<string, number> = {};
    for (const o of orders) if (o.world === w && o.team === team) built[o.role] = (built[o.role] ?? 0) + 1;
    const raids = ls.filter((l) => RAID.has(l.type));
    out.set(team, {
      all: ls.length, raids: raids.length, raidPlanes: raids.reduce((a, r) => a + r.n, 0), firstRaid: raids.length ? Math.round(raids[0].t / 60) : null,
      firstSize: raids[0]?.n ?? 0, types, built,
    });
  }
  return out;
}
console.log(`— Davranışlar (${MINS} dk, tohum ${SEED})`);
const sb = behaviorRun(['peaceful', 'defensive', 'aggressive']);
const base = behaviorRun(['normal', 'normal', 'normal']);
const line = (r: BotRun) => `kalkış ${r.all}, baskın ${r.raids} (${r.raidPlanes} uçak), ilk baskın ${r.firstRaid ?? '-'} dk ${r.firstSize} uçak, görev ${JSON.stringify(r.types)}, üretim ${JSON.stringify(r.built)}`;
for (const [team, r] of sb) console.log(`  sandbox bot ${team} (${['', 'barışçıl', 'savunmacı', 'saldırgan'][team]}): ${line(r)}`);
for (const [team, r] of base) console.log(`  kontrol bot ${team} (normal): ${line(r)}`);
const calm = sb.get(1)!;
const def = sb.get(2)!;
check('barışçıl bot hiç kalkmaz', calm.all === 0, calm.types);
check('barışçıl bot uçak üretmez', Object.keys(calm.built).length === 0, calm.built);
check('savunmacı bot baskın yapmaz', def.raids === 0, def.types);
check('savunmacı bot saldırı uçağı üretmez', Object.keys(def.built).every((r) => r === 'fighter'), def.built);
const agg = sb.get(3)!;
const norm = base.get(3)!;
check('saldırgan bot ilk baskına normalden erken', agg.firstRaid !== null && (norm.firstRaid === null || agg.firstRaid < norm.firstRaid), { saldırgan: agg.firstRaid, normal: norm.firstRaid });
check('saldırgan botun baskınlarında normalden çok uçak', agg.raidPlanes > norm.raidPlanes, { saldırgan: agg.raidPlanes, normal: norm.raidPlanes });

// 2. Sınırsız yakıt ve mermi
function supplyRun(on: boolean): { fuelDrop: number; ammoDrop: number; fired: boolean; airborneMin: number } {
  seed(SEED);
  const w = campaign({ money: 35000, supply: on }, 1);
  const home = w.structures.find((s) => s.team === 0 && s.kind === 'airbase')!.airbase!;
  const enemy = w.structures.find((s) => s.team === 1 && s.kind === 'airbase')!;
  const fighter = home.inventory.find((af) => SPECS[af.specId].role === 'fighter')!.specId;
  // Evlere personel ilk dakikada yerleşir: kalkış ondan sonra
  minutes(w, 1);
  const p = plan('cap', fighter, sweep(home.s.pos.clone().lerp(enemy.pos, 0.85), 3500, 5000));
  const f = w.launchPackage(home, p, [{ specId: fighter, count: 4 }])[0];
  const start = new Map<number, { fuel: number; ammo: number }>();
  let fuelDrop = 0;
  let ammoDrop = 0;
  let airborneSec = 0;
  rounds = 0;
  minutes(w, 25, () => {
    for (const m of f?.members ?? []) {
      if (!m.airborne) continue;
      const ammo = m.gunAmmo.reduce((a, b) => a + b, 0);
      const s0 = start.get(m.id);
      if (!s0) {
        start.set(m.id, { fuel: m.fuel + m.tankFuel, ammo });
        continue;
      }
      airborneSec++;
      fuelDrop = Math.max(fuelDrop, s0.fuel - (m.fuel + m.tankFuel));
      ammoDrop = Math.max(ammoDrop, s0.ammo - ammo);
    }
  });
  return { fuelDrop: Math.round(fuelDrop), ammoDrop, fired: rounds > 0, airborneMin: Math.round(airborneSec / 60) };
}
console.log('— Sınırsız yakıt ve mermi');
const sup = supplyRun(true);
const sup0 = supplyRun(false);
console.log(`  açık: ${JSON.stringify(sup)}\n  kapalı: ${JSON.stringify(sup0)}`);
check('açıkken yakıt azalmaz', sup.fuelDrop === 0 && sup.airborneMin > 0, sup);
check('açıkken mermi azalmaz (ateş etti)', sup.ammoDrop === 0, sup);
check('kapalıyken yakıt azalır (kontrol)', sup0.fuelDrop > 0, sup0);
if (!sup.fired) console.log('  not: açık koşuda avcılar ateş etmedi; mermi denetimi bu koşuda boş');

// 3. Anında onarım
function repairRun(on: boolean): { hp: number; max: number; paid: number; frames: number } {
  seed(SEED);
  const w = campaign({ money: 35000, repair: on }, 1);
  minutes(w, 1);
  const mine = w.structures.find((s) => s.team === 0 && s.kind === 'mine' && s.active)!;
  mine.hp = mine.maxHp * 0.5;
  mine.lastHit = w.time;
  const money = w.teams[0].money;
  w.setRepair(mine, true);
  let frames = 0;
  for (; frames < 120 && mine.hp < mine.maxHp; frames++) w.step(1 / 60);
  w.events.length = 0;
  return { hp: Math.round(mine.hp), max: Math.round(mine.maxHp), paid: Math.round(money - w.teams[0].money), frames };
}
console.log('— Anında onarım');
const rep = repairRun(true);
const rep0 = repairRun(false);
console.log(`  açık: ${JSON.stringify(rep)}\n  kapalı: ${JSON.stringify(rep0)}`);
check('açıkken yarı hasarlı maden birkaç karede tam', rep.hp === rep.max && rep.frames <= 3, rep);
check('açıkken bedel ödenir', rep.paid > 0, rep);
check('kapalıyken 2 sn içinde bitmez (kontrol)', rep0.hp < rep0.max, rep0);

// 4. Her şey bedava
function freeRun(on: boolean): { player: number; bots: number[] } {
  seed(SEED);
  const w = campaign({ money: 35000, free: on }, 2);
  const factory = w.structures.find((s) => s.team === 0 && s.kind === 'factory')!;
  minutes(w, 1);
  const before = w.teams[0].money;
  const id = Object.keys(SPECS).find((k) => w.orderAircraft(factory, k));
  const player = Math.round(before - w.teams[0].money);
  const bots0 = w.teams.slice(1).map((t) => t.money);
  minutes(w, 30);
  return { player: id ? player : -1, bots: w.teams.slice(1).map((t, i) => Math.round(t.money - bots0[i])) };
}
console.log('— Her şey bedava');
const fr = freeRun(true);
const fr0 = freeRun(false);
console.log(`  açık: ${JSON.stringify(fr)}\n  kapalı: ${JSON.stringify(fr0)}`);
check('açıkken oyuncunun siparişi para düşürmez', fr.player === 0, fr);
check('açıkken botların kasası 30 dk aynı', fr.bots.every((d) => d === 0), fr.bots);
check('kapalıyken sipariş para düşürür (kontrol)', fr0.player > 0, fr0);

// 5. Sonsuz
function endlessRun(on: boolean): { eliminated: boolean; winner: number | null } {
  seed(SEED);
  const w = campaign({ money: 35000, endless: on }, 1);
  minutes(w, 1);
  for (const s of w.structures) {
    if (s.team !== 1) continue;
    s.hp = 0;
  }
  minutes(w, 1);
  return { eliminated: !!w.teams[1].eliminated, winner: w.winner };
}
console.log('— Sonsuz');
const en = endlessRun(true);
const en0 = endlessRun(false);
console.log(`  açık: ${JSON.stringify(en)}\n  kapalı: ${JSON.stringify(en0)}`);
check('açıkken yapısı kalmayan bot elenmez, kazanan yok', !en.eliminated && en.winner === null, en);
check('kapalıyken elenir ve oyuncu kazanır (kontrol)', en0.eliminated && en0.winner === 0, en0);

console.log(fails ? `${fails} HATA` : 'HEPSİ TAMAM');
process.exit(fails ? 1 : 0);
