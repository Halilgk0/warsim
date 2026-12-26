// Çalıştırma: node tools/sim/calistir.mjs us_sutun [harita] [km] [diziliş]
// Rastgele başlangıç yerleri ve kaya sütunları (2026-12-03, Kanyonlar herkese açılmadan önce): havuzun kurulma süresi, kaç
// farklı yer çıktığı; her yerde pistten 30 m yüksek en yakın sütunun kenarına uzaklık ve pistin iki ucundaki koridorda
// (eksenden 900 m, 10 km'ye dek, pist sonundan %4 çizgisinin 120 m altı) sütun olup olmadığı. Kural airbase.ts
// pillarsBlockBase ile aynı ama burada ayrı yazılı: eski kodda da çalışsın.
import { loadMap, footprintStats } from '../../src/sim/terrain';
import { buildStartSitePool, rollStartSites } from '../../src/sim/startSites';
import { pillarList } from '../../src/sim/pillars';
import { PILLAR_HM_TOP } from '../../src/sim/pillarShapes';
import { STRUCTURE_DEFS } from '../../src/sim/structures/structure';

const MAP = process.argv[2] ?? 'kanyon';
const KM = Number(process.argv[3] ?? 200);
const ROLLS = Number(process.argv[4] ?? 60);
let a = 11;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
loadMap(MAP, KM * 1000);
const t0 = performance.now();
buildStartSitePool();
const poolMs = performance.now() - t0;

function check(x: number, z: number, hdg: number): { near: number; corridor: number } {
  const def = STRUCTURE_DEFS.airbase;
  const elev = Math.max(footprintStats(x, z, def.halfW, def.halfL, hdg).mean, 6);
  const fx = Math.sin(hdg);
  const fz = -Math.cos(hdg);
  let near = Infinity;
  let corridor = 0;
  for (const p of pillarList()) {
    const e = p.r * Math.max(p.ax, 1 / p.ax);
    const dx = p.x - x;
    const dz = p.z - z;
    const d = Math.hypot(dx, dz) - e;
    const top = p.base + p.tall * PILLAR_HM_TOP - elev;
    if (top < 30) continue;
    near = Math.min(near, d);
    if (d > 10000 || Math.abs(dx * fz - dz * fx) - e > 900) continue;
    const beyond = Math.max(0, Math.abs(dx * fx + dz * fz) - e - 1100);
    if (top > beyond * 0.04 - 90) corridor++;
  }
  return { near, corridor };
}

const seen = new Map<string, { near: number; corridor: number }>();
let nulls = 0;
for (let r = 0; r < ROLLS; r++) {
  const s = rollStartSites(4, Math.random);
  if (!s) {
    nulls++;
    continue;
  }
  for (const p of s) {
    const k = `${Math.round(p.x)},${Math.round(p.z)}`;
    if (!seen.has(k)) seen.set(k, check(p.x, p.z, (p.heading * Math.PI) / 180));
  }
}
const v = [...seen.values()];
const nears = v.map((q) => q.near).sort((x, y) => x - y);
const q = (f: number) => (nears.length ? Math.round(nears[Math.floor(f * (nears.length - 1))]) : NaN);
console.log(`${MAP} ${KM} km: havuz ${poolMs.toFixed(0)} ms, ${ROLLS} dizilişte ${nulls} başarısız, ${seen.size} farklı yer`);
console.log(`  en yakın yüksek sütun kenarı: <1,5 km ${v.filter((x) => x.near < 1500).length}, <3 km ${v.filter((x) => x.near < 3000).length}; en az ${q(0)} m, ortanca ${q(0.5)} m`);
console.log(`  koridorunda sütun olan yer ${v.filter((x) => x.corridor > 0).length}`);

// Oyuncunun yerleşimi: en yüksek sütunun 700 m yanına üs (pist sütuna doğru ve yana) — sütun kuralı mesajı
if (pillarList().length) {
  const { World } = await import('../../src/sim/world');
  const w = new World();
  w.addTeam('Mavi', '#5b7ec9', []);
  const p = [...pillarList()].sort((x, y) => y.tall - x.tall)[0];
  const e = p.r * Math.max(p.ax, 1 / p.ax);
  for (const hdg of [Math.PI / 2, 0]) {
    const r = w.checkPlacement(0, 'airbase', p.x + e + 700, p.z, hdg, null, true);
    console.log(`  sütun dibine üs (pist ${Math.round((hdg * 180) / Math.PI)}°): ${r.ok ? 'kabul' : r.reason}`);
  }
}
