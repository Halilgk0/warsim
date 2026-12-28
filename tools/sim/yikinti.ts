// Çalıştırma: node tools/sim/calistir.mjs yikinti
// Yıkık üs, fabrika ve belediyenin yıkıntısını kaldırma (2026-12-28, oyuncu bildirimi #112). Üs kalkarken bir kolu havada, bir kolu
// pistte, bir kolu iniş sırasında; tekrar eden görevi ve ona giden düşman kolu var. Hiçbir şey çökmemeli, uçaklar öteki üsse inmeli,
// kayıt açılıp sürmeli. Sağlam üs kaldırılamamalı.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { deserializeWorld, serializeWorld, type SaveData } from '../../src/sim/save';
import { plan } from '../../src/sim/scenarios';
import { SPECS } from '../../src/sim/aircraft/specs';
import { groundLevel } from '../../src/sim/terrain';
import { runCommand } from '../../src/sim/commands';
import { addStanding } from '../../src/sim/standing';

let hata = 0;
const check = (n: string, ok: boolean, i: unknown = ''): void => { if (!ok) hata++; console.log(`${ok ? 'TAMAM' : 'HATA '} ${n} ${typeof i === 'string' ? i : JSON.stringify(i)}`); };
const step = (w: World, sec: number): void => { for (let i = 0; i < Math.round(sec * 60); i++) { w.step(1 / 60); w.events.length = 0; } };

const w = new World();
setupCampaign(w, { playerName: 'Deneme', enemies: 1, nation: 'ABD' } as Parameters<typeof setupCampaign>[1]);
// Botlar karışmasın: ölçülen yalnız yıkıntı
w.commanders.length = 0;
const main = w.airbasesOf(0)[0];
let hdg2 = 0;
let spot: { x: number; z: number } | null = null;
for (let k = 0; k < 9 && !spot; k++) spot = w.findSpot(0, 'airbase', main.s.pos.x, main.s.pos.z, 9000, 30000, k, (hdg2 = (k * Math.PI) / 9), true);
if (!spot) throw new Error('ikinci üsse yer yok');
const other = w.addStructure(0, 'airbase', 'Yedek üs', spot.x, spot.z, (hdg2 * 180) / Math.PI);
const red = w.airbasesOf(1)[0];
const c = main.s.pos;
const fly = (team: number, n: number, km: number, ang: number, type: 'cap' | 'levelBomb', spec: string, target?: number) => {
  const p = new Vector3(c.x + Math.cos(ang) * km * 1000, 0, c.z + Math.sin(ang) * km * 1000);
  p.y = groundLevel(p.x, p.z) + 2500;
  const hdg = (Math.atan2(c.x - p.x, -(c.z - p.z)) * 180) / Math.PI;
  return w.spawnAirborneFlight(team, spec, n, p, hdg, plan(type, spec, { targetPos: c.clone().setY(0), altitude: 2500, ...(target !== undefined ? { targetStructureId: target } : {}) }), team === 0 ? main : red);
};
// Nüfus ilk adımda sayılır
step(w, 2);
const first = main.inventory.find((a) => a.status === 'ready' && SPECS[a.specId].role === 'fighter');
const ready = main.inventory.filter((a) => a.status === 'ready' && a.specId === first?.specId).slice(0, 2);
const lp = plan('cap', ready[0]?.specId ?? 'p40e', { targetPos: new Vector3(c.x + 9000, 0, c.z), altitude: 2500 });
let out: ReturnType<World['launchPackage']> = [];
if (ready.length) out = w.launchPackage(main, lp, [{ specId: ready[0].specId, count: ready.length, loadoutId: lp.loadoutId, belt: lp.belt }]);
step(w, 60);
const near = fly(0, 4, 5, 0.3, 'cap', 'p51d');
near.setPhase('rtb', w, 'deneme');
const away = fly(0, 2, 24, 2.1, 'cap', 'p40e');
const foe = fly(1, 2, 18, 4.2, 'levelBomb', 'he111', main.s.id);
addStanding(w, main.s.id, lp, [{ specId: lp.specId ?? 'p40e', count: 1, loadoutId: lp.loadoutId, belt: lp.belt }] as Parameters<typeof addStanding>[3], [], out.map((f) => f.id), 0);
step(w, 240);
const busy = [...near.members, ...away.members, ...out.flatMap((f) => f.members)];
check('sağlam üs kaldırılamaz', !w.canDemolish(main.s) && !runCommand(w, 0, { op: 'demolish', id: main.s.id }).ok);
console.log('  üs kalkarken:', busy.map((m) => `${m.spec.id} ${m.status} ${m.brain.ops.mode}/${m.brain.ops.stage}${m.onGround ? ' yerde' : ''}`).join(' · '));
main.s.hp = 0;
step(w, 1);
const lost = w.ruinLosses(main.s);
const before = main.inventory.length;
check('düşman yıkıntıyı kaldıramaz', !runCommand(w, 1, { op: 'demolish', id: main.s.id }).ok);
const r = runCommand(w, 0, { op: 'demolish', id: main.s.id });
check('yıkık üs kalkar', r.ok && !w.structureById(main.s.id), r);
console.log(`  hangarda kalan ${lost} / ${before} uçak yıkıntıyla gitti; para iadesi yok: ${w.logs.slice(-3).map((l) => l.text).join(' | ')}`);
// Kayıt: üs kalktıktan sonra yazılıp açılan dünya da sürer
const sv = JSON.parse(JSON.stringify(serializeWorld(w, 'kampanya'))) as SaveData;
const w2 = deserializeWorld(sv);
w2.commanders.length = 0;
check('kayıtta üs yok', !w2.structureById(main.s.id) && w2.airbasesOf(0).length === w.airbasesOf(0).length);
for (const [ad, x] of [['asıl dünya', w], ['kayıttan açılan', w2]] as const) {
  const mine = x.aircraft.filter((a) => a.team === 0 && a.status === 'flying').map((a) => a.id);
  step(x, 2400);
  const st = mine.map((id) => x.aircraftById(id)).map((a) => (a ? a.status : 'listede yok'));
  check(`${ad}: uçaklar 40 dk içinde yere indi`, st.every((v) => v !== 'flying'), st.join(' '));
  check(`${ad}: öteki üsse indi`, (x.structureById(other.id)?.airbase?.inventory.length ?? 0) > 0, `Yedek üste ${x.structureById(other.id)?.airbase?.inventory.length} uçak, düşen ${st.filter((v) => v !== 'recovered' && v !== 'listede yok').length}`);
  check(`${ad}: tekrar eden görev bitti`, !x.standing.some((o) => o.baseId === main.s.id));
}
check('düşman kolu görevini bitirdi ya da dönüyor', foe.phase !== 'enroute', foe.phase);
// Fabrika ve belediye yıkıntısı
for (const kind of ['factory', 'townhall'] as const) {
  const s = w.structures.find((x) => x.team === 0 && x.kind === kind);
  if (!s) { console.log('  yok:', kind); continue; }
  check(`${kind}: sağlamken kalkmaz`, !w.canDemolish(s));
  s.hp = 0;
  step(w, 1);
  check(`${kind}: yıkıntısı kalkar`, runCommand(w, 0, { op: 'demolish', id: s.id }).ok && !w.structureById(s.id));
}
step(w, 120);
const w3 = deserializeWorld(JSON.parse(JSON.stringify(serializeWorld(w, 'kampanya'))) as SaveData);
step(w3, 60);
check('belediye kaldırıldıktan sonra kayıt açılınca bedava belediye gelmez', !w3.structures.some((x) => x.team === 0 && x.kind === 'townhall'));
console.log(hata ? `${hata} HATA` : 'HEPSİ TAMAM');
process.exit(hata ? 1 : 0);
