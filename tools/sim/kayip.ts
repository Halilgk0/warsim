// Çalıştırma: node tools/sim/calistir.mjs kayip [dakika] [bot]
// Kaybolan uçaklar (2026-12-01, oyuncu bildirimi: "kayıt yükleyince hangardaki bir türün uçakları kayboluyor"): harekât
// demo olarak oynar, her 5 dakikada kaydedilip yüklenir; her takımın tür başına uçak sayısı (hangar + havada) karşılaştırılır.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { serializeWorld, deserializeWorld } from '../../src/sim/save';

const MINS = Number(process.argv[2] ?? 120);
const BOTS = Number(process.argv[3] ?? 3);

function census(w: World): Map<string, number> {
  const m = new Map<string, number>();
  for (const s of w.structures) {
    if (!s.airbase) continue;
    for (const af of s.airbase.inventory) {
      const k = `${s.team}:${af.specId}`;
      m.set(k, (m.get(k) ?? 0) + 1);
    }
  }
  return m;
}

let w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true });
let bad = 0;
for (let m = 1; m <= MINS; m++) {
  for (let i = 0; i < 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
  if (m % 5) continue;
  const before = census(w);
  const data = JSON.parse(JSON.stringify(serializeWorld(w, 'kampanya')));
  const w2 = deserializeWorld(data);
  const after = census(w2);
  const keys = new Set([...before.keys(), ...after.keys()]);
  const diff: string[] = [];
  for (const k of keys) if ((before.get(k) ?? 0) !== (after.get(k) ?? 0)) diff.push(`${k} ${before.get(k) ?? 0}→${after.get(k) ?? 0}`);
  // Yüklenen dünyada 30 sn oynat: yükleme sonrası ilk adımlarda kaybolan var mı
  const c0 = census(w2);
  for (let i = 0; i < 1800; i++) {
    w2.step(1 / 60);
    w2.events.length = 0;
  }
  const c1 = census(w2);
  const lost: string[] = [];
  for (const [k, n] of c0) {
    const flying = w2.aircraft.filter((a) => `${a.team}:${a.spec.id}` === k && a.status !== 'dead').length;
    if ((c1.get(k) ?? 0) + 0 < n - flying - 0) lost.push(`${k} ${n}→${c1.get(k) ?? 0} (havada ${flying})`);
  }
  if (diff.length || lost.length) bad++;
  console.log(`${m} dk: kayıt farkı [${diff.join(', ')}] yükleme sonrası 30 sn [${lost.join(', ')}]`);
  w = w2;
}
console.log('sorunlu', bad);
process.exit(0);
