// Çalıştırma: node tools/sim/calistir.mjs yuva
// Uçaksavar yuvaları (2026-12-01, oyuncu bildirimi: "4 yuvalı bataryada 3. yuva boşken 4.'ye top koyamıyorum"): topu boş
// 4. çukura tak, kaydet ve yükle; çukur numaraları korunuyor mu, top ateş ediyor mu.
import { World } from '../../src/sim/world';
import { theater } from '../../src/sim/scenarios';
import { serializeWorld, deserializeWorld } from '../../src/sim/save';

const w = new World();
theater(w, {});
const s = w.structures.find((x) => x.aa)!;
const aa = s.aa!;
aa.level = 2;
w.teams[s.team].gunStock.mg = 2;
console.log('önce', aa.mounts.map((m) => `${m.pit}:${m.weapon}`).join(' '), 'yuva', aa.maxMounts);
console.log('4. yuvaya tak:', w.installGun(s, 3, 'mg'));
console.log('sonra', aa.mounts.map((m) => `${m.pit}:${m.weapon}`).join(' '), '3. yuva boş:', !aa.mountAt(2));
const w2 = deserializeWorld(JSON.parse(JSON.stringify(serializeWorld(w, 'kampanya'))));
const aa2 = w2.structures.find((x) => x.id === s.id)!.aa!;
console.log('yüklenince', aa2.mounts.map((m) => `${m.pit}:${m.weapon}`).join(' '));
console.log('3. yuvaya tak:', w2.installGun(w2.structures.find((x) => x.id === s.id)!, 2, 'mg'), aa2.mounts.map((m) => m.pit).join(','));
process.exit(0);
