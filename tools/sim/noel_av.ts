// Çalıştırma: node tools/sim/calistir.mjs noel_av [koşu] [uçak] [sayı] [dakika]
// Yılbaşı sürprizi (santa.ts): Noel Baba'yı düşürmek ne kadar zor? Mavi takımın [sayı] avcısı havada, 8 km öteden Noel Baba'yı
// önlemeye gönderilir (game.ts'teki "Hedef ver" ve planlayıcının önlemesi gibi). [dakika] boyunca: düşürüldü mü, ne zaman, kaç isabet,
// avcıların 600 m içinde geçirdiği süre, kaybedilen avcı (çarpma, düşüş).
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, stock, theater } from '../../src/sim/scenarios';
import { huntSanta } from '../../src/sim/commander';
import type { FlightGroup } from '../../src/sim/ai/flightGroup';
import { groundLevel } from '../../src/sim/terrain';
import { SANTA } from '../../src/sim/santa';

const RUNS = Number(process.argv[2] ?? 8);
const TYPES = (process.argv[3] ?? 'spitfire9,p51d,bf109g,yak3,me262,mig15,f86f').split(',');
const COUNT = Number(process.argv[4] ?? 4);
const MINUTES = Number(process.argv[5] ?? 8);

for (const type of TYPES) {
  let downs = 0;
  let sumT = 0;
  let sumHits = 0;
  let sumClose = 0;
  let sumLost = 0;
  const times: string[] = [];
  for (let r = 0; r < RUNS; r++) {
    const w = new World();
    const t = theater(w, { forward: false });
    w.santa.forceNight = true;
    const santa = w.santa.summon(w);
    // Noel Baba Mavi ana üssün 20 km yakınından geçer (avcıların yakıtı dönüşe yetsin)
    const mid = t.blueMain.s.pos.clone().lerp(t.redMain.s.pos, 20000 / t.blueMain.s.pos.distanceTo(t.redMain.s.pos));
    const g = groundLevel(mid.x, mid.z);
    santa.pos.set(mid.x, Math.max(g + 2500, 7500), mid.z);
    santa.santa!.wp.set(mid.x + 60000, 0, mid.z + 20000);
    santa.santa!.gift = false;
    santa.fwd.set(1, 0, 0.33).normalize();
    // HEDIYE=1: Noel Baba 22 km ötedeki kasabaya (Mavi ana üssün yanı) hediye bırakmaya alçalıyor; avcılar kasabanın üstünde
    // 3 km'de (kasabayı koruyan devriye gibi) ve Noel Baba 8 km'ye gelince ona yönelir
    const gift = !!process.env.HEDIYE;
    if (gift) {
      const town = t.blueMain.s.pos.clone().add(new Vector3(3000, 0, 3000));
      const dir = mid.clone().sub(town).setY(0).normalize();
      santa.pos.copy(town).addScaledVector(dir, 22000).setY(Math.max(groundLevel(town.x, town.z) + 2500, 7000));
      santa.santa!.wp.set(town.x, 0, town.z);
      santa.santa!.gift = true;
      santa.fwd.copy(dir).negate();
    }
    santa.santa!.vel.copy(santa.fwd).multiplyScalar(santa.speed);
    // Avcılar Noel Baba'nın çevresinde rastgele bir yönde (ASPECT: on, yan, arka ya da rastgele), 8 km öteden ona doğru
    const aspect = process.env.ASPECT ?? '';
    const base = Math.atan2(santa.fwd.x, santa.fwd.z);
    const rel = aspect === 'on' ? (Math.random() - 0.5) * 0.8 : aspect === 'yan' ? (Math.random() < 0.5 ? -1 : 1) * (Math.PI / 2 + (Math.random() - 0.5) * 0.6) : aspect === 'arka' ? Math.PI + (Math.random() - 0.5) * 0.8 : Math.random() * Math.PI * 2;
    const off = new Vector3(Math.sin(base + rel), 0, Math.cos(base + rel)).multiplyScalar(8000);
    let origin = santa.pos.clone().add(off).setY(Math.max(g + 2000, santa.pos.y - 1000));
    if (gift) {
      const wp = santa.santa!.wp;
      origin = new Vector3(wp.x, 0, wp.z).add(new Vector3(Math.sin(base + rel), 0, Math.cos(base + rel)).multiplyScalar(2500));
      origin.setY(groundLevel(origin.x, origin.z) + 2500);
      off.subVectors(origin, santa.pos).setY(0);
    }
    const hdg = (Math.atan2(-off.x, off.z) * 180) / Math.PI;
    // BOT=1: botların av kolu (commander.ts huntSanta) Mavi ana üsten kalkar: kalkış, tırmanış ve kovalama birlikte
    let fl: FlightGroup;
    if (process.env.BOT) {
      stock(t.blueMain, type, 6);
      const gs = santa.santa!;
      const mx = gs.gift ? gs.wp.x : santa.pos.x;
      const mz = gs.gift ? gs.wp.z : santa.pos.z;
      const alt = gs.gift ? groundLevel(mx, mz) + SANTA.giftAgl + 400 : Math.min(Math.max(santa.pos.y - 300, 3000), 7500);
      if (!huntSanta(w, 0, santa, mx, mz, alt, 70000)) throw new Error('av kolu kalkmadı');
      fl = w.flights[w.flights.length - 1];
    } else {
      fl = w.spawnAirborneFlight(0, type, COUNT, origin, hdg, plan('intercept', type, { targetAircraftId: santa.id, altitude: 7000, speed: 'max' }), t.blueMain);
      fl.initTrack(w);
    }
    let close = 0;
    let hits = 0;
    let lastHp = santa.hp;
    let downAt = -1;
    for (let i = 0; i < 60 * 60 * MINUTES; i++) {
      w.step(1 / 60);
      w.events.length = 0;
      if (santa.hp < lastHp) {
        if (process.env.IZ3) console.log(`    isabet ${w.time.toFixed(1)} sn: −${(lastHp - santa.hp).toFixed(1)} (kalan ${santa.hp.toFixed(1)}), uzaklık ${Math.min(...fl.members.map((m) => m.pos.distanceTo(santa.pos))).toFixed(0)} m, kaçış ${w.time < santa.santa!.evadeUntil}, tur ${santa.santa!.orbitUntil >= 0}`);
        hits++;
        lastHp = santa.hp;
      }
      if (santa.status !== 'flying') {
        if (w.santa.down) downAt = w.time;
        break;
      }
      if (i % 15 === 0 && fl.members.some((m) => m.status === 'flying' && m.pos.distanceTo(santa.pos) < 600)) close += 0.25;
      if (process.env.IZ2 && i === 120) for (const l of w.logs) console.log('    günlük:', l.text);
      if (process.env.IZ2 && i % 1800 === 0) {
        const ms = fl.members.filter((m) => m.status === 'flying');
        const dmin = Math.min(...ms.map((m) => m.pos.distanceTo(santa.pos)));
        console.log(`    ${(w.time).toFixed(0)} sn: evre ${fl.phase} engaged ${fl.engaged}, en yakın ${(dmin / 1000).toFixed(1)} km, hedefli ${ms.filter((m) => m.brain.target === santa).length}/${ms.length}, avcı irt ${ms.map((m) => (m.pos.y / 1000).toFixed(1)).join(',')} hız ${ms.map((m) => m.speed.toFixed(0)).join(',')}; Noel ${(santa.pos.y / 1000).toFixed(1)} km ${santa.speed.toFixed(0)} m/s kaçış ${w.time < santa.santa!.evadeUntil}, temas ${fl.contacts.has(santa.id)}`);
      }
    }
    const lost = fl.members.filter((m) => m.status !== 'flying').length;
    if (process.env.IZ && lost) {
      for (const m of fl.members) if (m.status !== 'flying') console.log(`    kayıp ${m.callsign}: ${m.status}, irt ${m.pos.y.toFixed(0)} yer ${groundLevel(m.pos.x, m.pos.z).toFixed(0)}, hp ${m.hp.toFixed(0)}, yakıt ${m.fuelFrac?.toFixed?.(2)}, son isabet ${m.lastHitFrom}`);
      for (const l of w.logs.slice(-12)) console.log('    günlük:', l.text);
    }
    sumLost += lost;
    sumHits += hits;
    sumClose += close;
    if (downAt >= 0) {
      downs++;
      sumT += downAt;
      times.push(`${(downAt / 60).toFixed(1)} dk`);
    } else times.push('-');
    if (process.env.IZ) console.log(`  ${type} koşu ${r + 1} (yön ${((rel * 180) / Math.PI).toFixed(0)}°): ${downAt >= 0 ? `düştü ${(downAt / 60).toFixed(1)} dk` : 'kaçtı'}, isabet ${hits}, 600 m içinde ${close.toFixed(0)} sn, kalan büyü ${santa.hp.toFixed(0)}/${SANTA.hp}, kayıp ${lost}`);
  }
  console.log(`${type.padEnd(10)} ${COUNT} uçak: düşürme ${downs}/${RUNS}${downs ? `, ortalama ${(sumT / downs / 60).toFixed(1)} dk` : ''}; isabet ort ${(sumHits / RUNS).toFixed(1)}, 600 m içinde ort ${(sumClose / RUNS).toFixed(0)} sn, kayıp ort ${(sumLost / RUNS).toFixed(2)}  [${times.join(' ')}]`);
}
