// Çalıştırma: node tools/sim/calistir.mjs kayip2
// Oyuncu bildirimi (2026-12-01, telefon): "taarruz planladım, yolda izledim, kaydedip çıktım; açınca bütün uçaklar yok, görev
// planlayamıyorum". Oyuncu tarafı bütün hazır uçaklarla düşman üssüne kalkar, 4 dk sonra kaydedilip yüklenir.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { serializeWorld, deserializeWorld } from '../../src/sim/save';
import { plan } from '../../src/sim/scenarios';

const w = new World();
setupCampaign(w, { enemies: 2, playerName: 'Deneme' });
const base = w.airbasesOf(0)[0];
const enemy = w.structures.find((s) => s.team !== 0 && s.airbase)!;
const show = (tag: string, ww: World) => {
  const b = ww.airbasesOf(0)[0];
  const st = b.inventory.map((a) => `${a.specId}:${a.status}`).join(' ');
  console.log(tag, `t=${Math.round(ww.time)}`, 'hangar', b.inventory.length, '|', st, '| havada', ww.aircraft.filter((a) => a.team === 0 && a.status === 'flying').length, '| boş personel', ww.crewFree(0));
};
for (let i = 0; i < 60 * 30; i++) w.step(1 / 60);
show('başta', w);
const ready = [...new Set(base.inventory.filter((a) => a.status === 'ready').map((a) => a.specId))];
for (const id of ready) {
  const n = base.inventory.filter((a) => a.status === 'ready' && a.specId === id).length;
  const fl = w.launchPackage(base, plan('attack', id, { targetStructureId: enemy.id }), [{ specId: id, count: n }]);
  console.log('kalkış', id, n, '→ kol', fl.length);
}
for (let i = 0; i < 60 * 240; i++) w.step(1 / 60);
show('yolda', w);
const w2 = deserializeWorld(JSON.parse(JSON.stringify(serializeWorld(w, 'kampanya'))));
show('yüklenince', w2);
for (let i = 0; i < 60 * 180; i++) w2.step(1 / 60);
show('3 dk sonra', w2);
process.exit(0);
