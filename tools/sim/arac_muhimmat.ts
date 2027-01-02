// Çalıştırma: node tools/sim/calistir.mjs arac_muhimmat
// Mühimmatı sınırlı araçların kuralları (Gepard, XM246, Chaparral, Strela-10M; 2027-01-02):
//  1. Fabrikadan çıkan araç dolu takılır. Boşalan rampa kendi süresinde dolar, dolana dek ateş etmez.
//  2. Söküp takmak rampayı doldurmaz: araç depoya eksiğiyle döner, orada da aynı sürede dolar; depoda dolu varsa önce o takılır.
//  3. Satışta en eksik olan gider; kayıt ve yükleme kalanı korur.
//  4. Füzeli araç sınırı: sağlam hava üssü başına iki (depo ve bant dahil); sandbox'ta yok.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { AASite, AA_WEAPONS } from '../../src/sim/structures/airDefense';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';

let fails = 0;
function check(name: string, ok: boolean, info?: unknown): void {
  if (!ok) fails++;
  console.log(`${ok ? 'TAMAM' : 'HATA '} ${name}${info !== undefined ? ` — ${typeof info === 'string' ? info : JSON.stringify(info)}` : ''}`);
}
const run = (w: World, sec: number): void => {
  for (let i = 0; i < Math.round(sec * 60); i++) w.step(1 / 60);
  w.events.length = 0;
};

const w = new World(5);
setupCampaign(w, { enemies: 1, playerName: 'Deneme', nations: ['us', 'de'] } as Parameters<typeof setupCampaign>[1]);
// Düşman karışmasın: yalnız kurallar deneniyor
w.teams[1].ai = false;
const base = w.structures.find((s) => s.team === 0 && s.airbase)!;
const s = w.addStructure(0, 'aa', 'Deneme bataryası', base.pos.x + 900, base.pos.z + 900, 0);
s.buildLeft = 0;
const aa = s.aa!;
aa.level = 2;
aa.mounts.length = 0;
const t = w.teams[0];
const C = AA_WEAPONS.chaparral;

// 1. Fabrikadan
t.gunStock = { chaparral: 1, m42: 1, xm246: 1 };
check('takıldı', w.installGun(s, 0, 'chaparral'));
run(w, C.installTime + 1);
const m = aa.mountAt(0)!;
check('fabrikadan dolu', m.rounds === C.mag && !m.empty && m.install <= 0, { mermi: m.rounds });
m.rounds = 0;
m.empty = true;
run(w, 60);
const crew = C.reload / (aa.reloadLeft(m) + 60);
check('boşalan rampa doluyor, ateş edemez', m.empty && aa.reloadLeft(m) > C.reload * 0.5, { kalan: +aa.reloadLeft(m).toFixed(0), murettebat: +crew.toFixed(2) });

// 2. Söküp takma
const miss = AASite.refillTime(m);
check('sökülüp yerine başka top', w.installGun(s, 0, 'm42'));
check('depoya eksik döndü', t.gunStock.chaparral === 1 && t.gunLoading.length === 1 && Math.abs(w.gunLoadLeft(0, 'chaparral') - miss) < 0.01, { kalan: +w.gunLoadLeft(0, 'chaparral').toFixed(0) });
run(w, AA_WEAPONS.m42.installTime + 1);
check('yeniden takıldı', w.installGun(s, 0, 'chaparral'));
run(w, C.installTime + 1);
const m2 = aa.mountAt(0)!;
check('söküp takmak doldurmadı', m2.empty && m2.rounds < C.mag && aa.reloadLeft(m2) > C.reload * 0.3, { mermi: m2.rounds, kalan: +aa.reloadLeft(m2).toFixed(0) });
check('kayıt silindi', t.gunLoading.length === 0 && (t.gunStock.chaparral ?? 0) === 0);

// Depoda dolan ve dolu olanın önceliği
w.installGun(s, 0, 'm42');
run(w, C.reload + 5);
check('depoda doldu', w.gunLoadLeft(0, 'chaparral') === 0);
w.installGun(s, 1, 'chaparral');
check('dolmuş araç dolu takıldı', aa.mountAt(1)!.rounds === C.mag && !aa.mountAt(1)!.empty);
aa.mountAt(1)!.rounds = 1;
t.gunStock.m163 = 1;
w.installGun(s, 1, 'm163');
t.gunStock.chaparral = (t.gunStock.chaparral ?? 0) + 1;
check('depoda biri dolu, biri eksik', t.gunStock.chaparral === 2 && t.gunLoading.length === 1 && w.gunLoadLeft(0, 'chaparral') === 0);
w.installGun(s, 2, 'chaparral');
check('önce dolu olan takıldı', aa.mountAt(2)!.rounds === C.mag && t.gunLoading.length === 1 && w.gunLoadLeft(0, 'chaparral') > 0);

// 3. Kayıt ve satış
const d = JSON.parse(JSON.stringify(serializeWorld(w, 'harekat')));
const y = deserializeWorld(d);
check('kayıtta depo kalanı', y.teams[0].gunLoading.length === 1 && Math.abs(y.gunLoadLeft(0, 'chaparral') - w.gunLoadLeft(0, 'chaparral')) < 1);
w.installGun(s, 3, 'chaparral');
check('bir füzeyle döndü, bir füzeyle takıldı', aa.mountAt(3)!.rounds === 1 && !aa.mountAt(3)!.empty);
aa.mountAt(3)!.rounds = 0;
aa.mountAt(3)!.empty = true;
t.gunStock.m42 = (t.gunStock.m42 ?? 0) + 1;
w.installGun(s, 3, 'm42');
t.gunStock.chaparral = (t.gunStock.chaparral ?? 0) + 1;
w.disposeGun(0, 'chaparral');
check('satışta en eksik olan gitti', t.gunStock.chaparral === 1 && t.gunLoading.filter((e) => e.gun === 'chaparral').length === 0 && w.gunLoadLeft(0, 'chaparral') === 0);

// Radarlı top: dörtte biri dolunca ateş edebilir
const X = AA_WEAPONS.xm246;
aa.mounts.length = 0;
w.installGun(s, 0, 'xm246');
run(w, X.installTime + 1);
const x = aa.mountAt(0)!;
x.rounds = 0;
x.empty = true;
const wait = aa.reloadLeft(x);
run(w, wait + 1);
check('radarlı top dörtte birle hazır', !x.empty && x.rounds >= X.mag * X.stock!.ready && x.rounds < X.mag * 0.3, { sure: +wait.toFixed(0), mermi: x.rounds });

// 4. Sınır
aa.mounts.length = 0;
t.gunStock = { chaparral: 2 };
t.gunLoading = [];
const c = w.missileVehicles(0);
check('üs başına iki', c.n === 2 && c.max === 2 * w.structures.filter((q) => q.team === 0 && q.airbase && !q.destroyed).length, c);

console.log(fails ? `${fails} HATA` : 'hepsi tamam');
process.exit(fails ? 1 : 0);
