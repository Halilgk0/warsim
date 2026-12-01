// Çalıştırma: node tools/sim/calistir.mjs yatay_kosu [uçak] [adet] [irtifa m] [koşu]
// Yatay bombardıman koşusunda salınım (2026-12-01, oyuncu bildirimi: "B-29'lar koşuda sağa sola savruluyor, bombalar ıskalıyor").
// Kol hedefe 40 km'den, savunmasız bir yapıya yatay bombardıman yapar. Ölçülen: koşu boyunca liderin yön değişimi (yön
// hızının işaret değiştirme sayısı ve en büyük yatış), bombaların hedefe ortalama uzaklığı, yapının hasarı.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';

const SPEC = process.argv[2] ?? 'b29';
const N = Number(process.argv[3] ?? 6);
const ALT = Number(process.argv[4] ?? 9000);
const RUNS = Number(process.argv[5] ?? 3);
let swings = 0;
let maxBank = 0;
let dSum = 0;
let along = 0;
let cross = 0;
let dN = 0;
let dmg = 0;
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  const t = theater(w, { forward: false });
  const base = t.blueMain.s.pos;
  const red = t.redMain.s.pos;
  const dir = new Vector3(red.x - base.x, 0, red.z - base.z).normalize();
  const spot = w.findSpot(0, 'mine', base.x + dir.x * 9000, base.z + dir.z * 9000, 0, 6000, 3, 0, true)!;
  const s = w.addStructure(0, 'mine', w.structureName(0, 'mine'), spot.x, spot.z, 0, true);
  const g = groundLevel(s.pos.x, s.pos.z);
  const ang = 0.6;
  const off = new Vector3(dir.x * Math.cos(ang) - dir.z * Math.sin(ang), 0, dir.x * Math.sin(ang) + dir.z * Math.cos(ang));
  const start = s.pos.clone().addScaledVector(off, 40000).setY(g + ALT);
  const fl = w.spawnAirborneFlight(1, SPEC, N, start, 0, plan('levelBomb', SPEC, { targetStructureId: s.id, altitude: g + ALT }), t.redMain);
  const hp0 = s.hp;
  let prevYaw: number | null = null;
  let prevRate = 0;
  const seen = new Set<unknown>();
  let iz = false;
  const born = new Map<unknown, Vector3>();
  for (let i = 0; i < 60 * 60 * 15; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    const L = fl.leader();
    if (L && fl.bomb.started && !fl.bomb.released && i % 30 === 0) {
      const yaw = Math.atan2(L.fwd.x, L.fwd.z);
      if (prevYaw !== null) {
        let d = yaw - prevYaw;
        if (d > Math.PI) d -= 2 * Math.PI;
        if (d < -Math.PI) d += 2 * Math.PI;
        if (Math.abs(d) > 0.002 && Math.sign(d) !== Math.sign(prevRate) && prevRate !== 0) swings++;
        if (Math.abs(d) > 0.002) prevRate = d;
      }
      prevYaw = yaw;
      maxBank = Math.max(maxBank, Math.abs(Math.atan2(L.upv.x * L.fwd.z - L.upv.z * L.fwd.x, L.upv.y)) * 57.3);
    }
    if (process.env.IZ && L && fl.bomb.started && !fl.bomb.released && i % 120 === 0) {
      const v = L.velocity(new Vector3());
      console.log(`  koşu: irtifa ${Math.round(L.pos.y - g)} m, hız ${Math.round(L.speed)} m/sn, burun y ${L.fwd.y.toFixed(3)}, dikey hız ${v.y.toFixed(1)}, hedefe ${Math.round(Math.hypot(s.pos.x - L.pos.x, s.pos.z - L.pos.z))} m | ${L.brain.status}`);
    }
    if (process.env.IZ && L && fl.bomb.released && !iz) {
      iz = true;
      const v = L.velocity(new Vector3());
      console.log(`  BIRAKMA: irtifa ${Math.round(L.pos.y - g)} m, hız ${Math.round(L.speed)} m/sn, burun y ${L.fwd.y.toFixed(3)}, dikey hız ${v.y.toFixed(1)}, hedefe ${Math.round(Math.hypot(s.pos.x - L.pos.x, s.pos.z - L.pos.z))} m`);
    }
    for (const b of w.bombs) {
      if (process.env.IZ && !born.has(b)) {
        born.set(b, b.pos.clone());
        if (born.size <= 3) console.log(`  bomba doğdu: t ${w.time.toFixed(1)} irtifa ${Math.round(b.pos.y - g)} hız (${b.vel.x.toFixed(1)}, ${b.vel.y.toFixed(1)}, ${b.vel.z.toFixed(1)}) hedefe ${Math.round(Math.hypot(s.pos.x - b.pos.x, s.pos.z - b.pos.z))} m`);
      }
      if (seen.has(b)) continue;
      if (b.pos.y - groundLevel(b.pos.x, b.pos.z) < 15) {
        if (process.env.IZ && seen.size < 3) { const o = born.get(b); console.log(`  bomba düştü: t ${w.time.toFixed(1)} yatay yol ${o ? Math.round(Math.hypot(b.pos.x - o.x, b.pos.z - o.z)) : '?'} m, hız (${b.vel.x.toFixed(1)}, ${b.vel.y.toFixed(1)}, ${b.vel.z.toFixed(1)}), hedefe ${Math.round(Math.hypot(s.pos.x - b.pos.x, s.pos.z - b.pos.z))} m`); }
        seen.add(b);
        dSum += Math.hypot(b.pos.x - s.pos.x, b.pos.z - s.pos.z);
        dN++;
        // + hedefin ötesi (uçuş yönünde), yanal sapma mutlak
        along += (b.pos.x - s.pos.x) * -off.x + (b.pos.z - s.pos.z) * -off.z;
        cross += Math.abs((b.pos.x - s.pos.x) * off.z - (b.pos.z - s.pos.z) * off.x);
      }
    }
    if (fl.bomb.released && i % 600 === 0 && w.bombs.length === 0 && seen.size > 0) break;
  }
  dmg += (hp0 - Math.max(0, s.hp)) / s.maxHp;
}
console.log(`${SPEC} ×${N} ${ALT} m: koşuda yön salınımı ${(swings / RUNS).toFixed(1)}/koşu, en büyük yatış ${Math.round(maxBank)}°, bomba hedefe ort. ${dN ? Math.round(dSum / dN) : '-'} m (ileri ${dN ? Math.round(along / dN) : '-'}, yanal ${dN ? Math.round(cross / dN) : '-'}), hasar %${Math.round((100 * dmg) / RUNS)}`);
process.exit(0);
