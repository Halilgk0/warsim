// Çalıştırma: node tools/sim/calistir.mjs bot_sehir [önce dk] [sonra dk]
// Botun yıkılan şehri (2026-12-01, oyuncu bildirimleri: "şehri yıkınca bot yalnız yollarını kuruyor", "yeni binayı yıkıntının
// üstüne kuruyor"). Harekât demo oynar; [önce] dakikada bir botun bütün şehir binaları yıkılır, [sonra] dakika sonra sayılır:
// sağlam konut, kapasite, kalan yıkıntı, yıkıntının üstüne kurulan bina.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';

const BEFORE = Number(process.argv[2] ?? 60);
const AFTER = Number(process.argv[3] ?? 40);
const w = new World();
setupCampaign(w, { enemies: 1, playerName: 'Deneme', demo: true });
const run = (min: number) => {
  for (let i = 0; i < 60 * 60 * min; i++) {
    w.step(1 / 60);
    w.events.length = 0;
  }
};
const report = (tag: string) => {
  const city = w.structures.filter((s) => s.team === 1 && s.def.category === 'city');
  const live = city.filter((s) => !s.destroyed);
  const ruins = city.filter((s) => s.destroyed);
  const onRuin = live.filter((s) => ruins.some((r) => Math.hypot(r.pos.x - s.pos.x, r.pos.z - s.pos.z) < r.def.halfW + s.def.halfW));
  console.log(`${tag}: sağlam şehir binası ${live.length} (yapımda ${live.filter((s) => s.build < 1).length}), kapasite ${w.teams[1].personnel.capacity}, yıkıntı ${ruins.length}, yıkıntı üstünde ${onRuin.length}, yol ${w.roads.filter((r) => r.team === 1).length}, para ${Math.round(w.teams[1].money)}`);
};
run(BEFORE);
report('önce');
for (const s of w.structures) if (s.team === 1 && s.def.category === 'city' && !s.destroyed) w.damageStructure(s, s.hp * 10 + 1e6, 'deneme', 0);
report('yıkıldı');
run(AFTER);
report(`${AFTER} dk sonra`);
process.exit(0);
