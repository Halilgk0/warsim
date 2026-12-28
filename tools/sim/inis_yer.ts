// Çalıştırma: node tools/sim/calistir.mjs inis_yer [harita] [uçak,uçak] [km] [tuz] [dilim/adet] [yakıt oranı]
// Başlangıç yeri havuzundaki her yere üs kurar, dörtlü bir kol 25 km öteden görevden döner: 25 dakikada inemeyen, kaza yapan ya da
// yakıtı biten uçak. Oyuncu bildirimi #117 (2026-12-28): ilk üs tepenin yanındaysa P-40 ve P-51 tepenin çevresinde dönüp inemiyordu.
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, sweep } from '../../src/sim/scenarios';
import { SPECS } from '../../src/sim/aircraft/specs';
import { loadMap, groundLevel } from '../../src/sim/terrain';
import { buildStartSitePool, setStartSiteSalt, startSitePool } from '../../src/sim/startSites';

const MAP = process.argv[2] ?? 'anakara';
const IDS = (process.argv[3] ?? 'p51d,p40e').split(',');
const KM = Number(process.argv[4] ?? 200);
const SALT = Number(process.argv[5] ?? 0);
const [PART, PARTS] = (process.argv[6] ?? '0/1').split('/').map(Number);
const FUEL = Number(process.argv[7] ?? 0.4);
loadMap(MAP, KM * 1000);
setStartSiteSalt(SALT);
buildStartSitePool();
const all = startSitePool();
let places = 0, bad = 0, total = 0, landed = 0, crash = 0, stuck = 0, around = 0;
const times: number[] = [];
/** Uçak başına ilk yaklaşma evresinde geçen toplam süre (sn). */
const approachSec: number[] = [];
for (const [k, s] of all.entries()) {
  if (process.env.YER ? k !== Number(process.env.YER) : k % PARTS !== PART) continue;
  places++;
  loadMap(MAP, KM * 1000);
  const w = new World(1000 + k);
  w.addTeam('Mavi', '#5b7ec9', []);
  w.addTeam('Kırmızı', '#d9725f', []);
  const base = w.addStructure(0, 'airbase', 'Üs', s.x, s.z, (s.heading * 180) / Math.PI).airbase!;
  const c = base.s.pos;
  const id = IDS[k % IDS.length];
  const ang = k * 2.4;
  const p = new Vector3(c.x + Math.cos(ang) * 25000, 0, c.z + Math.sin(ang) * 25000);
  p.y = Math.max(groundLevel(p.x, p.z), c.y) + 2500;
  const hdg = (Math.atan2(c.x - p.x, -(c.z - p.z)) * 180) / Math.PI;
  const fl = w.spawnAirborneFlight(0, id, 4, p, hdg, SPECS[id].role === 'bomber' ? plan('levelBomb', id, { targetPos: c.clone().setY(0) }) : plan('sweep', id, sweep(c.clone(), p.y, 9000)), base);
  for (const m of fl.members) { m.fuel *= FUEL; m.jettisonOrdnance(); }
  fl.setPhase('rtb', w, 'deneme');
  let end = 0;
  const seen = new Map<string, number>();
  const iaf = new Map<number, number>();
  for (let i = 0; i < 60 * 1500; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    if (i % 60) continue;
    if (fl.members.every((m) => m.status !== 'flying')) break;
    for (const m of fl.members) if (m.status === 'flying' && m.brain.ops.mode === 'landing' && m.brain.ops.stage === 'toIaf') iaf.set(m.id, (iaf.get(m.id) ?? 0) + 1);
    if (process.env.IZ && w.time > Number(process.env.IZ) && i % 600 === 0) {
      const pl = base.approach();
      for (const m of fl.members) if (m.status === 'flying') {
        const g = groundLevel(m.pos.x, m.pos.z);
        console.log(`    ${Math.round(w.time)} sn ${m.callsign} ${m.brain.ops.stage} sıra ${m.brain.ops.queue} | y +${Math.round(m.pos.y - c.y)} (nokta +${Math.round(pl.finalDist * pl.glideTan)}) yerden ${Math.round(m.pos.y - g)} | eksende ${Math.round(base.alongApproach(m.pos.x, m.pos.z))} yanda ${Math.round(base.toRunway(m.pos.x, m.pos.z).v)} | ${Math.round(m.speed * 3.6)} km/sa ${m.groundAvoid ? 'YERDEN KAÇIYOR' : ''} | ${m.brain.status}`);
      }
    }
    if (w.time > 900) for (const m of fl.members) if (m.status === 'flying') { const x = `${m.brain.ops.stage} ${m.brain.status.replace(/-?\d+([.,]\d+)?/g, '#')}`; seen.set(x, (seen.get(x) ?? 0) + 1); }
    end = w.time;
  }
  times.push(end / 60);
  approachSec.push(...iaf.values());
  const ap = base.approach();
  const n = { in: 0, out: 0, up: 0 };
  for (const m of fl.members) { total++; if (m.status === 'recovered') n.in++; else if (m.status === 'flying') n.up++; else n.out++; }
  landed += n.in; crash += n.out; stuck += n.up;
  around += w.logs.filter((l) => l.text.includes('pas geçti')).length;
  if (n.up || n.out || end > 900) {
    bad++;
    const g = (d: number) => { let m = -1e9; for (let a = 0; a < 32; a++) for (let r = 400; r <= d; r += 200) m = Math.max(m, groundLevel(c.x + Math.cos(a / 5.093) * r, c.z + Math.sin(a / 5.093) * r)); return Math.round(m - c.y); };
    const nokta = c.y + ap.finalDist * ap.glideTan;
    console.log(`  ${MAP} t${SALT} yer ${k} (${Math.round(s.x)}, ${Math.round(s.z)}) ${id}: indi ${n.in}, kaza ${n.out}, inemedi ${n.up}, ${(end / 60).toFixed(0)} dk | üs ${Math.round(c.y)} m, çevre tepe 4 km +${g(4000)}, 8 km +${g(8000)} | süzülüş ${Math.round((Math.atan(ap.glideTan) * 180) / Math.PI * 10) / 10}° ${ap.finalDist} pay ${Math.round(ap.margin)} | nokta +${Math.round(nokta - c.y)} bekleme +${Math.round(base.holdAltitude(0) - c.y)} | ${[...seen].sort((a, b) => b[1] - a[1]).slice(0, 2).map(([x, v]) => `${x} ${v}`).join(' / ')}`);
    for (const m of fl.members) if (m.status !== 'recovered' && m.status !== 'flying') console.log(`      ${w.logs.filter((l) => l.text.includes(m.callsign)).slice(-1).map((l) => l.text).join('')}`);
  }
}
times.sort((a, b) => a - b);
approachSec.sort((a, b) => a - b);
const pc = (p: number) => approachSec[Math.min(approachSec.length - 1, Math.floor(approachSec.length * p))];
console.log(`SON ${MAP} t${SALT} ${PART}/${PARTS}: ${places} yer, sorunlu ${bad} | ${total} uçak: indi ${landed}, kaza ${crash}, inemedi ${stuck}, pas ${around} | son iniş ortanca ${times[times.length >> 1]?.toFixed(1)} dk, en uzun ${times.at(-1)?.toFixed(1)} | ilk yaklaşma sn: %50 ${pc(0.5)}, %90 ${pc(0.9)}, %97 ${pc(0.97)}, %99 ${pc(0.99)}, en çok ${pc(1)}`);
process.exit(0);
