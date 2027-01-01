// Flare ve chaff kuralının denetimi (sim/decoys.ts): node tools/sim/calistir.mjs aldatici
// - Araştırma: AN/ALE-29 bilinmeyen takımın F8U-2'si boş kalkar, bilende 30 flare + 30 chaff; atıcısı olmayan uçak hiç atamaz.
// - Zar: her aldatıcı yalnız kendi türündeki füzeye bir kez zar atar; tutma payı MissileDef.lure'e uyar.
// - İkiz: aynı tohumla iki dünya, özetleri (stateHash) eşit; aldatıcılar ömrünün sonunda silinir.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { landCenter, plan, sweep, theater } from '../../src/sim/scenarios';
import { MISSILES } from '../../src/sim/aircraft/stores';
import { releaseDecoy, stepDecoys } from '../../src/sim/decoys';
import type { Missile } from '../../src/sim/missiles';
import { SPECS } from '../../src/sim/aircraft/specs';
import type { NationId } from '../../src/sim/nations';
import { stateHash } from '../../src/sim/stateHash';
import { groundLevel } from '../../src/sim/terrain';

let bad = 0;
const check = (name: string, ok: boolean, info = ''): void => {
  if (!ok) bad++;
  console.log(`${ok ? 'tamam' : 'HATA '} ${name}${info ? ' · ' + info : ''}`);
};
const at = (x: number, z: number, agl: number) => new Vector3(x, Math.max(groundLevel(x, z), 0) + agl, z);

const C = landCenter();
const spawn = (w: World, id: string, x: number, z: number) => {
  const p = at(C.x + x, C.z + z, 5000);
  return w.run(() => w.spawnAirborneFlight(0, id, 1, p, 90, plan('sweep', id, sweep(new Vector3(C.x + 60000, 0, C.z), p.y, 9000)), null)).members[0];
};

function world(known: boolean) {
  const w = new World(7);
  w.run(() => theater(w, { forward: false, blueTech: known ? ['us_ale29'] : [] }));
  w.teams[0].research.setNation('us');
  return { w, ac: spawn(w, 'f8u2', 0, 0) };
}

/** AN/ALE-40 (2027-01-01): Buccaneer'da iki yandan sırayla, F-104G'de yana doğru; yalnız kendi ülkesinin araştırmasıyla. */
{
  const load = (nation: NationId, tech: string, id: string) => {
    const w = new World(7);
    w.run(() => theater(w, { forward: false, blueTech: [tech] }));
    w.teams[0].research.setNation(nation);
    return { w, ac: spawn(w, id, 0, 0) };
  };
  const local = (ac: ReturnType<typeof spawn>, v: Vector3) => {
    const rt = new Vector3().crossVectors(ac.fwd, ac.upv);
    return { left: -v.dot(rt), up: v.dot(ac.upv), ahead: v.dot(ac.fwd) };
  };
  for (const [nation, tech, id, flares, chaff] of [['uk', 'uk_ale40', 'buccaneers2', 30, 60], ['de', 'de_ale40', 'f104g', 15, 30]] as [NationId, string, string, number, number][]) {
    const { w, ac } = load(nation, tech, id);
    check(`${id}: dolu`, ac.decoy.flares === flares && ac.decoy.chaff === chaff, `${ac.decoy.flares} + ${ac.decoy.chaff}`);
    const none = load(nation, 'us_ale29', id);
    check(`${id}: başka uçağın atıcısı takılmaz`, none.ac.decoy.flares === 0 && none.ac.decoy.chaff === 0);
    const box = SPECS[id].decoys!;
    let sides = '', dist = 0;
    for (const flare of [true, false]) {
      while (w.run(() => releaseDecoy(w, ac, flare))) {
        const d = w.decoys[w.decoys.length - 1];
        const p = local(ac, d.pos.clone().sub(ac.pos)), v = local(ac, d.vel.clone().sub(ac.velocity(new Vector3())));
        const [x, y, z] = flare ? box.at.flare : box.at.chaff;
        sides += p.left > 0 ? 'L' : 'R';
        dist = Math.max(dist, Math.abs(Math.abs(p.left) - Math.abs(x)), Math.abs(p.up - y), Math.abs(p.ahead - z));
        if (box.side ? Math.sign(v.left) !== Math.sign(p.left) || v.up > -8 : v.up > -24) bad++, console.log('HATA  atış yönü', id, v);
      }
    }
    check(`${id}: fişekler kutusundan çıkar`, dist < 1e-6, sides.slice(0, 6) + ' … ' + sides.slice(-6));
    check(`${id}: ${box.both ? 'iki yandan sırayla' : 'flare solda, chaff sağda'}`, box.both ? /^(RL|LR)+$/.test(sides) : sides === 'L'.repeat(flares) + 'R'.repeat(chaff));
    check(`${id}: kimlikler ayrı`, new Set(w.decoys.map((d) => d.id)).size === flares + chaff);
  }
}

{
  const a = world(false), b = world(true);
  check('araştırılmadan boş', a.ac.decoy.flares === 0 && a.ac.decoy.chaff === 0 && !a.w.run(() => releaseDecoy(a.w, a.ac, true)));
  check('araştırınca dolu', b.ac.decoy.flares === 30 && b.ac.decoy.chaff === 30);
  const other = spawn(b.w, 'f100d', 3000, 3000);
  check('atıcısı olmayan uçak atamaz', !b.w.run(() => releaseDecoy(b.w, other, true)));
  for (let i = 0; i < 32; i++) b.w.run(() => releaseDecoy(b.w, b.ac, true));
  check('30 fişekten sonra biter', b.ac.decoy.flares === 0 && b.w.decoys.length === 30);
  for (let i = 0; i < 60 * 12; i++) { b.w.step(1 / 60); b.w.events.length = 0; }
  check('ömrü dolan silinir', b.w.decoys.length === 0);
}
{
  // Yalnız zar: uçmayan bir füze kaydı, hedefi bizim uçağımız
  const N = 1500;
  const { w, ac } = world(true);
  const ghost = (def: Missile['def']) => ({ def, targetId: ac.id, loss: null, pos: new Vector3(), team: 1 }) as unknown as Missile;
  for (const [id, flare] of [['aim9b', true], ['aim9b', false], ['aim9d', true], ['aim9c', false], ['aim9c', true]] as const) {
    const def = MISSILES[id];
    let hit = 0;
    for (let i = 0; i < N; i++) {
      const m = ghost(def);
      w.missiles.push(m);
      ac.decoy.flares = ac.decoy.chaff = 30;
      w.run(() => releaseDecoy(w, ac, flare));
      w.decoys[0].t = 0.349;
      w.run(() => stepDecoys(w, 1 / 60));
      if (m.targetId < 0) hit++;
      w.missiles.length = w.decoys.length = 0;
      w.events.length = 0;
    }
    const want = (def.seeker === 'ir') === flare ? def.lure : 0;
    check(`${def.short} · ${flare ? 'flare' : 'chaff'}`, Math.abs(hit / N - want) < 0.04, `${((hit / N) * 100).toFixed(1)}% (beklenen ${want * 100}%)`);
  }
}
{
  const run = (): string => {
    const { w, ac } = world(true);
    for (let i = 0; i < 60 * 15; i++) {
      if (i % 40 === 0) w.run(() => releaseDecoy(w, ac, i % 80 === 0));
      w.step(1 / 60);
      w.events.length = 0;
    }
    return String(stateHash(w));
  };
  const a = run(), b = run();
  check('ikiz dünyalar', a === b, `${a} ${b}`);
}
{
  // Kendi hâline bırakılan dalaşta pilot füzeyi görünce atıyor mu (oran ölçülmez)
  let fired = 0, flares = 0, chaff = 0;
  for (let r = 0; r < 6; r++) {
    const w = new World(40 + r);
    w.run(() => theater(w, { forward: false, blueTech: ['us_ale29', 'j2_ir'], redTech: ['hd_20', 'j2_ir'] }));
    for (const t of w.teams) t.research.setNation('us');
    w.run(() => {
      for (const [team, id, x, h] of [[0, 'f8u2', -2500, 90], [1, 'f100d', 2500, 270]] as const) {
        const p = at(C.x + x, C.z, 6000);
        w.spawnAirborneFlight(team, id, 4, p, h, { ...plan('sweep', id, sweep(C, p.y, 9000)), loadoutId: 'aim9' }, null);
      }
    });
    for (let i = 0; i < 60 * 240; i++) {
      w.step(1 / 60);
      for (const e of w.events) {
        if (e.kind === 'missileLaunch') fired++;
        if (e.kind === 'decoy') { if (e.flare) flares++; else chaff++; }
      }
      w.events.length = 0;
    }
    if (w.aircraft.some((a) => !Number.isFinite(a.pos.x + a.pos.y + a.pos.z + a.speed))) check('dalaşta sayılar sonlu', false);
  }
  check('dalaşta pilot flare atıyor', flares > 0 && chaff === 0, `6 dalaş: ${fired} füze, ${flares} flare, ${chaff} chaff (radar güdümlü yok)`);
}
console.log(bad ? `${bad} hata` : 'hepsi tamam');
process.exit(bad ? 1 : 0);
