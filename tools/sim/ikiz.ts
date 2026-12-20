// İkiz denemesi (determinizm, çok oyunculu kilit adım): aynı tohum ve kurulumla iki bot harekâtı aynı süreçte sırayla ilerler;
// dünya özetleri (sim/stateHash.ts) her 60 oyun saniyesinde karşılaştırılır, hep aynı olmalı.
// Kayıt değişkesi: KAYIT. dakikada B = yükle(kaydet(A)) ve C = yükle(kaydet(A)) (JSON'dan, oyundaki gibi); üçü sürer. B ile C hep
// aynı olmalı (çok oyunculuda yeniden eşitleme: herkes aynı kaydı yükler). A ile B'nin ayrışması kaydın neyi taşımadığını gösterir
// (yükleme anında bölüm bölüm yazılır).
// Arazi süreçte tek (terrain.ts): her dünya adımından önce kendi düzleştirmelerini yükler (captureTerrainEdits / applyTerrainEdits).
// Simülasyon bağlamı dışında rastgele sayı ya da kimlik çekilirse deneme durur (setSimGuard('throw')).
//
// Çalıştırma: node tools/sim/calistir.mjs ikiz [dakika=60] [bot=4] [tohum=1] [kayıt dakikası=30; 0 = yok] [dilim=1 adım] [harita=anakara]
//   ör. node tools/sim/calistir.mjs ikiz 90 4 7 45 10

import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { applyTerrainEdits, captureTerrainEdits, loadMap, terrainEdits, type TerrainEditState } from '../../src/sim/terrain';
import { rollStartSites } from '../../src/sim/startSites';
import { deserializeWorld, serializeWorld } from '../../src/sim/save';
import { setSimGuard, simGuardCount } from '../../src/sim/rng';
import { stateHash, stateHashParts } from '../../src/sim/stateHash';
import { mulberry32 } from '../../src/core/math';

const MINS = Number(process.argv[2] ?? 60);
const BOTS = Number(process.argv[3] ?? 4);
const SEED = Number(process.argv[4] ?? 1) >>> 0;
const SAVE_AT = Number(process.argv[5] ?? 30);
const CHUNK = Math.max(1, Number(process.argv[6] ?? 1));
const MAP = process.argv[7] ?? 'anakara';
const STEP = 1 / 60;

setSimGuard('throw');

interface Slot {
  name: string;
  w: World;
  terrain: TerrainEditState;
  ms: number;
}

let installed: Slot | null = null;

function make(name: string, w: World): Slot {
  // Kurulum kendi arazisini düzleştirdi: görüntüsü
  const s: Slot = { name, w, terrain: captureTerrainEdits(), ms: 0 };
  installed = s;
  w.santa.enabled = true;
  return s;
}

function advance(s: Slot, steps: number): void {
  if (installed !== s) {
    applyTerrainEdits(s.terrain);
    installed = s;
  }
  const v = terrainEdits.version;
  const t0 = performance.now();
  for (let i = 0; i < steps; i++) {
    s.w.step(STEP);
    s.w.events.length = 0;
  }
  s.ms += performance.now() - t0;
  if (terrainEdits.version !== v) s.terrain = captureTerrainEdits();
}

function partsDiff(a: World, b: World): string {
  const pa = stateHashParts(a);
  const pb = stateHashParts(b);
  return Object.keys(pa).filter((k) => pa[k] !== pb[k]).join(', ') || '-';
}

function summary(w: World): string {
  const air = w.aircraft.filter((a) => a.status === 'flying' && !a.onGround).length;
  return `uçak ${w.aircraft.length} (havada ${air}), kol ${w.flights.length}, yapı ${w.structures.length}, mermi ${w.bullets.length}, bomba ${w.bombs.length}`;
}

const tm = performance.now();
loadMap(MAP, 200_000);
console.log(`harita ${MAP}@200 km ${(performance.now() - tm).toFixed(0)} ms; ${BOTS + 1} bot taraf, tohum ${SEED}, ${MINS} dk, kayıt ${SAVE_AT || 'yok'}, dilim ${CHUNK} adım`);
const sites = rollStartSites(BOTS + 1, mulberry32(SEED)) ?? undefined;

function campaign(): World {
  const w = new World(SEED);
  setupCampaign(w, { enemies: BOTS, playerName: '', demo: true, sites });
  return w;
}

const slots: Slot[] = [make('A', campaign()), make('B', campaign())];
const h0 = slots.map((s) => stateHash(s.w));
console.log(`0. dk: A ${h0[0]}  B ${h0[1]}  ${h0[0] === h0[1] ? 'aynı' : 'FARKLI'}`);

let firstAB: number | null = null;
let firstBC: number | null = null;
let hashMs = 0;
let hashes = 0;
const PER_MIN = 3600;
for (let m = 1; m <= MINS; m++) {
  for (let done = 0; done < PER_MIN; done += CHUNK) {
    const n = Math.min(CHUNK, PER_MIN - done);
    for (const s of slots) advance(s, n);
  }
  const t0 = performance.now();
  const hs = slots.map((s) => stateHash(s.w));
  hashMs += performance.now() - t0;
  hashes += slots.length;
  const ab = hs[0] === hs[1];
  if (!ab && firstAB === null) firstAB = m;
  let line = `${m}. dk: ${slots.map((s, i) => `${s.name} ${hs[i]}`).join('  ')}  A=B ${ab ? 'aynı' : `FARKLI (${partsDiff(slots[0].w, slots[1].w)})`}`;
  if (slots.length > 2) {
    const bc = hs[1] === hs[2];
    if (!bc && firstBC === null) firstBC = m;
    line += `  B=C ${bc ? 'aynı' : `FARKLI (${partsDiff(slots[1].w, slots[2].w)})`}`;
  }
  if (m % 10 === 0 || !ab) line += `  | A: ${summary(slots[0].w)}`;
  console.log(line);
  if (m === SAVE_AT) {
    // Kayıt: oyundaki gibi JSON'a çevrilir; iki ayrı yükleme
    const json = JSON.stringify(serializeWorld(slots[0].w, 'kampanya'));
    const b = make('B', deserializeWorld(JSON.parse(json)));
    const c = make('C', deserializeWorld(JSON.parse(json)));
    slots[1] = b;
    slots[2] = c;
    console.log(`  kayıt (${(json.length / 1024).toFixed(0)} KB) yüklendi: B ${stateHash(b.w)}  C ${stateHash(c.w)}; A ile B'nin farklı bölümleri: ${partsDiff(slots[0].w, b.w)}`);
    console.log(`  A: ${summary(slots[0].w)}`);
    console.log(`  B: ${summary(b.w)}`);
  }
}
const per = slots.map((s) => `${s.name} ${(s.ms / MINS).toFixed(0)}`).join(', ');
console.log(`süre (ms / oyun dk): ${per}; özet ${(hashMs / hashes).toFixed(2)} ms`);
console.log(`bağlam dışı çağrı: ${simGuardCount()}`);
const twinOk = SAVE_AT > 0 && SAVE_AT < MINS ? firstAB === null || firstAB > SAVE_AT : firstAB === null;
console.log(`SONUÇ: ikiz (A=B, kayıttan önce) ${twinOk ? 'AYNI' : `FARKLI (${firstAB}. dk)`}` +
  (slots.length > 2 ? `; kayıttan sonra A=B ${firstAB === null ? 'aynı' : `${firstAB}. dk'dan beri farklı`}; B=C ${firstBC === null ? 'AYNI' : `FARKLI (${firstBC}. dk)`}` : ''));
process.exit(twinOk && firstBC === null ? 0 : 1);
