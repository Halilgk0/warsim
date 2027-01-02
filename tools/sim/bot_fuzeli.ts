// Çalıştırma: node tools/sim/calistir.mjs bot_fuzeli [dakika] [bot] [tohum] [yok|var|abd] [başlangıç dk] [jet]
// 'jet': her şey araştırılmış dönemde başlar (4. dönem), botlar jet üretir; verilmezse olağan harekât (akınlar çoğunlukla pervaneli).
// İkinci nesil hava savunma araçlarının harekâttaki etkisi (2027-01-02): bütün taraflar bot oynar (demo). Botlar bu araçları kurmaz; 'var'da ilk
// tarafın bataryalarına başlangıç dakikasından sonra elle takılır (her üs için iki füzeli ve iki radarlı araç, oyuncunun yapabileceği kadar). Aynı tohumun
// 'yok' koşusuyla karşılaştırılır: öteki tarafların bu tarafa karşı kaybettiği uçak (yerden ve havadan), bu tarafın yıkılan yapısı, elenen taraflar.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { loadMap } from '../../src/sim/terrain';
import { rollStartSites } from '../../src/sim/startSites';
import { inSim } from '../../src/sim/rng';
import { mulberry32 } from '../../src/core/math';
import { SPECS } from '../../src/sim/aircraft/specs';
import { AA_WEAPONS, type AAWeaponId } from '../../src/sim/structures/airDefense';

const MINS = Number(process.argv[2] ?? 240);
const BOTS = Number(process.argv[3] ?? 3);
const SEED = Number(process.argv[4] ?? 1);
const MODE = process.argv[5] ?? 'var';
const FROM = Number(process.argv[6] ?? 120);
const JET = process.argv[7] === 'jet';
loadMap('anakara', 200000);
const sites = rollStartSites(BOTS + 1, mulberry32(SEED)) ?? undefined;
const w = new World(SEED);
setupCampaign(w, {
  enemies: BOTS, playerName: 'Deneme', demo: true, sites, nation: MODE === 'abd' ? 'us' : 'de', bots: (['us', 'su', 'uk', 'de'] as const).slice(0, BOTS) as never,
  ...(JET ? { sandbox: { money: 60000, era: 4 } } : {}),
});

const [MISSILE, RADAR]: [AAWeaponId, AAWeaponId] = MODE === 'abd' ? ['chaparral', 'xm246'] : ['strela10', 'gepard'];
/** Üs başına iki füzeli, iki radarlı araç: üsse en yakın bataryanın en zayıf yuvalarına. */
function equip(): void {
  const bases = w.structures.filter((s) => s.team === 0 && s.airbase && !s.destroyed);
  const sites = w.structures.filter((s) => s.team === 0 && s.aa && s.active);
  const have = (id: AAWeaponId) => sites.reduce((n, s) => n + s.aa!.mounts.filter((m) => m.weapon === id).length, 0);
  for (const id of [MISSILE, RADAR]) {
    let left = bases.length * 2 - have(id);
    for (const b of bases) {
      for (const s of [...sites].sort((p, q) => p.pos.distanceTo(b.pos) - q.pos.distanceTo(b.pos))) {
        if (left <= 0 || s.pos.distanceTo(b.pos) > 9000) break;
        const aa = s.aa!;
        for (let pit = 0; pit < aa.maxMounts && left > 0; pit++) {
          const m = aa.mountAt(pit);
          if (m && (AA_WEAPONS[m.weapon].missile || AA_WEAPONS[m.weapon].fcs || AA_WEAPONS[m.weapon].kind === 'flak')) continue;
          aa.placeGun(pit, id);
          left--;
        }
      }
    }
  }
}

/** Yerden ve havadan düşen düşman uçağı (ilk tarafın düşürdükleri), rolüne göre. */
const ground = { n: 0, jet: 0, worth: 0 };
const air = { n: 0 };
const byGun = new Map<string, number>();
const proto = Object.getPrototypeOf(w) as Record<string, (...x: never[]) => unknown>;
const kill = proto.kill as (...x: unknown[]) => unknown;
proto.kill = function (this: World, ...x: unknown[]) {
  const [target, , attacker, source, team, , weapon] = x as [{ team: number; spec: { id: string; generation: string }; alive?: boolean }, string, unknown, string, number, boolean, string];
  if (w.time >= FROM * 60 && team === 0 && target.team !== 0) {
    if (attacker) air.n++;
    else {
      ground.n++;
      if (target.spec.generation.startsWith('J')) ground.jet++;
      const key = weapon || source;
      byGun.set(key, (byGun.get(key) ?? 0) + 1);
    }
  }
  return kill.apply(this, x);
} as never;
/** İlk tarafa gönderilen saldırı uçakları. */
let strike = 0;
let strikeJet = 0;
const launch = proto.launchPackage as (...x: unknown[]) => unknown;
proto.launchPackage = function (this: World, ...x: unknown[]) {
  const [base, plan, groups] = x as [{ s: { team: number } }, { type: string; targetStructureId?: number }, { specId: string; count: number }[]];
  const tgt = plan.targetStructureId !== undefined ? w.structures.find((s) => s.id === plan.targetStructureId) : undefined;
  if (w.time >= FROM * 60 && base.s.team !== 0 && tgt?.team === 0) {
    for (const g of groups) {
      strike += g.count;
      if (SPECS[g.specId].generation.startsWith('J')) strikeJet += g.count;
    }
  }
  return launch.apply(this, x);
} as never;

const dead = new Set<number>();
let razed = 0;
for (let m = 1; m <= MINS; m++) {
  if (MODE !== 'yok' && m >= FROM && (m - FROM) % 10 === 0) inSim(w, equip);
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  for (const s of w.structures) {
    if (!s.destroyed || dead.has(s.id)) continue;
    dead.add(s.id);
    if (s.team === 0 && m >= FROM) razed++;
  }
}
const t0 = w.teams[0];
console.log(`FUZELI tohum ${SEED} ${MODE.padEnd(4)} | gelen saldırı uçağı ${strike} (jet ${strikeJet}) | yerden düşen ${ground.n} (jet ${ground.jet}) | havadan ${air.n} | yıkılan yapı ${razed} | ilk taraf ${t0.eliminated ? 'elendi' : 'ayakta'}, elenen ${w.teams.filter((t) => t.eliminated).length} | ${[...byGun].sort((p, q) => q[1] - p[1]).slice(0, 6).map(([k, n]) => `${k} ${n}`).join(', ')}`);
process.exit(0);
