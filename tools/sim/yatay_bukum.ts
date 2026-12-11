// Çalıştırma: node tools/sim/calistir.mjs yatay_bukum [uçak] [adet] [irtifa m] [kırık açısı °] [kırık uzaklığı km] [koşu] [uçaksavar: yok|halka]
// Oyuncu bildirimi (2026-12-11): "bombardıman uçaklarım hedefe yaklaşınca savruluyor ya da yeniden konumlanıyor, bazen hiç
// vurmuyor". Oyuncuya özgü planlar: planlayıcının yaklaşma yönü kırığı (plan.waypoints[0], hedefe en az 24 km), alçak irtifa,
// hedefin çevresinde uçaksavar halkası. Kol hedefe 70 km'den havada başlar. Ölçülen: IP'ye gelirken liderin rota yönünden
// sapması, koşuda hedef yönünden sapması ve 60°'den çok dönmesi, bırakmada liderin burnunun hedeften açısı ve yanal hata,
// bombaların hedefe uzaklığı.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';

const SPEC = process.argv[2] ?? 'b17g';
const N = Number(process.argv[3] ?? 6);
const ALT = Number(process.argv[4] ?? 6000);
const BEND = Number(process.argv[5] ?? 0);
const BEND_KM = Number(process.argv[6] ?? 26);
const RUNS = Number(process.argv[7] ?? 3);
const AA = process.argv[8] ?? 'yok';
const SEED = Number(process.env.TOHUM ?? 7);
if (SEED) {
  // Tohumlu rastgele: eski ve yeni kod aynı koşuları uçsun
  let a = SEED >>> 0;
  Math.random = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const out = { enrDev: 0, runDev: 0, turns: 0, noRel: 0, angRel: [] as number[], crossRel: [] as number[], bombs: [] as number[], dmg: 0, lost: 0 };
for (let r = 0; r < RUNS; r++) {
  const w = new World();
  const t = theater(w, { forward: false });
  const tgt = t.redFactory;
  const g = groundLevel(tgt.pos.x, tgt.pos.z);
  if (AA === 'halka') {
    for (let k = 0; k < 10; k++) {
      const a = (k / 10) * Math.PI * 2 + r;
      const rad = k % 2 ? 7000 : 13000;
      const s = w.addStructure(1, 'aa', w.structureName(1, 'aa'), tgt.pos.x + Math.cos(a) * rad, tgt.pos.z + Math.sin(a) * rad, 0, true);
      s.aa!.mounts.length = 0;
      for (const id of ['aa88', 'aa88', 'aa20'] as const) s.aa!.addMount(id);
    }
  }
  // Başlangıç: hedeften mavi ana üsse doğru 70 km
  const home = t.blueMain.s.pos;
  const dx = home.x - tgt.pos.x, dz = home.z - tgt.pos.z, dl = Math.hypot(dx, dz);
  const ux = dx / dl, uz = dz / dl;
  const start = new Vector3(tgt.pos.x + ux * 70000, g + ALT, tgt.pos.z + uz * 70000);
  const wps: Vector3[] = [];
  if (BEND) {
    const a = (BEND * Math.PI) / 180;
    const bx = ux * Math.cos(a) - uz * Math.sin(a), bz = ux * Math.sin(a) + uz * Math.cos(a);
    wps.push(new Vector3(tgt.pos.x + bx * BEND_KM * 1000, 0, tgt.pos.z + bz * BEND_KM * 1000));
  }
  const heading = (Math.atan2(-(wps[0] ?? tgt.pos).x + start.x, (wps[0] ?? tgt.pos).z - start.z) * 180) / Math.PI;
  const hdg = (Math.atan2((wps[0] ?? tgt.pos).x - start.x, -((wps[0] ?? tgt.pos).z - start.z)) * 180) / Math.PI;
  void heading;
  const fl = w.spawnAirborneFlight(0, SPEC, N, start, hdg, plan('levelBomb', SPEC, { targetStructureId: tgt.id, altitude: g + ALT, waypoints: wps }), t.blueMain);
  const hp0 = tgt.hp;
  const seen = new Set<unknown>();
  let away = false;
  let relDone = false;
  for (let i = 0; i < 60 * 60 * 30; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    for (const b of w.bombs) {
      if (seen.has(b)) continue;
      if (b.pos.y - groundLevel(b.pos.x, b.pos.z) < 15) {
        seen.add(b);
        out.bombs.push(Math.hypot(b.pos.x - tgt.pos.x, b.pos.z - tgt.pos.z));
      }
    }
    if (i % 30 === 0) {
      const L = fl.leader();
      if (L) {
        const yaw = Math.atan2(L.fwd.x, L.fwd.z);
        const ang = (x: number, z: number) => { let d = Math.abs(yaw - Math.atan2(x - L.pos.x, z - L.pos.z)); if (d > Math.PI) d = 2 * Math.PI - d; return d * 57.3; };
        const dist = Math.hypot(tgt.pos.x - L.pos.x, tgt.pos.z - L.pos.z);
        if (fl.phase === 'enroute' && dist < 40000) {
          const wp = fl.route[fl.routeIndex];
          // Kırığın yayı (filletPath) dönerken rota noktası yanda kalır; yalnız son bacakta (IP'ye) say
          if (wp && fl.routeIndex === fl.route.length - 1) {
            const d = ang(wp.x, wp.z);
            if (d > out.enrDev) out.enrDev = d;
            if (process.env.IZ && d > 25 && i % 300 === 0) console.log(`  IP'ye gelirken ${(dist / 1000).toFixed(1)} km: rotadan ${Math.round(d)}° | ${L.brain.status}`);
          }
        }
        if (fl.phase === 'action' && fl.bomb.started) {
          if (!fl.bomb.released) {
            const d = ang(tgt.pos.x, tgt.pos.z);
            if (dist > 1500) out.runDev = Math.max(out.runDev, d);
            const a = d > 60 && dist > 1500;
            if (a && !away) out.turns++;
            away = a;
            if (process.env.IZ && i % 300 === 0) console.log(`  koşu ${(dist / 1000).toFixed(1)} km: hedeften ${Math.round(d)}° | ${L.brain.status}`);
          } else if (!relDone) {
            relDone = true;
            out.angRel.push(ang(tgt.pos.x, tgt.pos.z));
            const l = Math.hypot(L.fwd.x, L.fwd.z) || 1;
            out.crossRel.push(Math.abs((-(tgt.pos.x - L.pos.x) * L.fwd.z + (tgt.pos.z - L.pos.z) * L.fwd.x) / l));
          }
        }
      }
    }
    const LL = fl.leader();
    const far = !LL || Math.hypot(tgt.pos.x - LL.pos.x, tgt.pos.z - LL.pos.z) > 25000;
    if (((fl.phase === 'rtb' || fl.phase === 'landing') && far) || fl.alive.length === 0) {
      if (w.bombs.length === 0) break;
    }
  }
  if (!relDone) out.noRel++;
  out.lost += fl.members.filter((m) => m.status !== 'flying').length;
  out.dmg += (hp0 - Math.max(0, tgt.hp)) / tgt.maxHp;
  if (process.env.IZ) for (const l of w.logs) if (l.team === 0) console.log(`    [${Math.round(l.time)}] ${l.text}`);
}
const avg = (xs: number[]) => (xs.length ? Math.round(xs.reduce((a, b) => a + b, 0) / xs.length) : '-');
const b = out.bombs;
console.log(`${SPEC} ×${N} ${ALT} m, kırık ${BEND}° / ${BEND_KM} km, uçaksavar ${AA}, ${RUNS} koşu: IP'ye gelirken en büyük sapma ${Math.round(out.enrDev)}°, ` +
  `koşuda en büyük sapma ${Math.round(out.runDev)}°, 60° dönme ${out.turns}, bırakmayan ${out.noRel}, bırakmada burun-hedef açısı ort. ${avg(out.angRel)}° ` +
  `(en çok ${out.angRel.length ? Math.round(Math.max(...out.angRel)) : '-'}°), yanal ${avg(out.crossRel)} m, bomba ${b.length}: ort. ${avg(b)} m, 150 m içi %${b.length ? Math.round((100 * b.filter((x) => x < 150).length) / b.length) : '-'}, hasar %${Math.round((100 * out.dmg) / RUNS)}, düşen uçak ${out.lost}/${N * RUNS}`);
process.exit(0);
