// Çalıştırma: node tools/sim/calistir.mjs kar_yukseklik [km]
// Kış görünümü (2026-12-11) için: her haritada kara yüksekliklerinin dağılımı (bütün harita ve güneyden kuzeye üç şerit) ve
// rastgele başlangıç yerlerinin yüksekliği. Kar çizgisi (render/snow.ts SNOW_MAPS) buna göre seçildi.
import { loadMap, terrainHeight } from '../../src/sim/terrain';
import { MAP_HALF } from '../../src/sim/mapData';
import { buildStartSitePool, rollStartSites } from '../../src/sim/startSites';

const KM = Number(process.argv[2] ?? 200);
let a = 7;
Math.random = () => {
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const pct = (v: number[], p: number) => (v.length ? v[Math.min(v.length - 1, Math.floor((v.length * p) / 100))] : NaN);
const row = (name: string, v: number[]) => {
  v.sort((x, y) => x - y);
  console.log(`  ${name.padEnd(10)} n=${String(v.length).padStart(6)}  p10 ${pct(v, 10).toFixed(0).padStart(5)}  p50 ${pct(v, 50).toFixed(0).padStart(5)}  p75 ${pct(v, 75).toFixed(0).padStart(5)}  p90 ${pct(v, 90).toFixed(0).padStart(5)}  p98 ${pct(v, 98).toFixed(0).padStart(5)}  max ${(v[v.length - 1] ?? NaN).toFixed(0).padStart(5)}`);
};
for (const map of ['anakara', 'takimada', 'kanyon']) {
  loadMap(map, KM * 1000);
  const H = MAP_HALF;
  const all: number[] = [];
  const band: number[][] = [[], [], []];
  const step = 400;
  for (let z = -H + step / 2; z < H; z += step) {
    for (let x = -H + step / 2; x < H; x += step) {
      const h = terrainHeight(x, z);
      if (h <= 0) continue;
      all.push(h);
      // Kuzey -z: 0 kuzey, 1 orta, 2 güney
      band[Math.min(2, Math.floor(((z + H) / (2 * H)) * 3))].push(h);
    }
  }
  console.log(`${map} (${KM} km), kara yüksekliği (m):`);
  row('hepsi', all);
  row('kuzey', band[0]);
  row('orta', band[1]);
  row('güney', band[2]);
  buildStartSitePool();
  const sites: number[] = [];
  const sitesZ: string[] = [];
  for (let r = 0; r < 20; r++) {
    for (const s of rollStartSites(4, Math.random)) {
      sites.push(terrainHeight(s.x, s.z));
      sitesZ.push(((s.z / H) * 100).toFixed(0));
    }
  }
  row('üs yerleri', sites);
}
