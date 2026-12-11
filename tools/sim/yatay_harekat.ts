// Çalıştırma: node tools/sim/calistir.mjs yatay_harekat [dakika] [bot] [tohum]
// Oyuncu bildirimi (2026-12-11): "bombardıman uçaklarım hedefe yaklaşınca savruluyor ya da yeniden konumlanıyor, bazen hiç
// vurmuyor". Gerçek harekât koşulları (bot avcıları, uçaksavar, eskort, paket): bütün taraflar bot (demo). Her yatay
// bombardıman kolu için koşuda (action, bırakmadan önce): liderin hedef yönünden en büyük sapması, 60°'den çok dönme, lider
// değişimi, bırakma, bırakmada yanal hata, bombaların hedefe uzaklığı. Hedefe 20 km'den yakınken 25°'den çok sapma anlarının
// durum satırı yazılır (nedeni görmek için).
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { groundLevel } from '../../src/sim/terrain';
import type { FlightGroup } from '../../src/sim/ai/flightGroup';

const MINS = Number(process.argv[2] ?? 180);
const BOTS = Number(process.argv[3] ?? 3);
const SEED = Number(process.argv[4] ?? 1);
if (SEED) {
  let a = SEED >>> 0;
  Math.random = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const w = new World();
setupCampaign(w, { enemies: BOTS, playerName: 'Deneme', demo: true });

type Rec = {
  fl: FlightGroup; kind: string; tgt: Vector3; dev: number; turns: number; leaders: Set<number>; released: boolean; crossAtRel: number | null;
  bombs: number[]; end: string; samples: string[]; away: boolean; n: number; spec: string;
};
const recs = new Map<FlightGroup, Rec>();
const owner = new Map<unknown, Rec>();
const seen = new Set<unknown>();
for (let i = 0; i < MINS * 3600; i++) {
  w.step(1 / 60);
  w.events.length = 0;
  for (const b of w.bombs) {
    if (!owner.has(b)) {
      let best: Rec | null = null;
      let bd = 400;
      for (const r of recs.values()) for (const m of r.fl.alive) { const d = m.pos.distanceTo(b.pos); if (d < bd) { bd = d; best = r; } }
      owner.set(b, best);
    }
    if (seen.has(b)) continue;
    if (b.pos.y - groundLevel(b.pos.x, b.pos.z) < 15) {
      seen.add(b);
      const r = owner.get(b);
      if (r) r.bombs.push(Math.hypot(b.pos.x - r.tgt.x, b.pos.z - r.tgt.z));
    }
  }
  if (i % 30 !== 0) continue;
  for (const fl of w.flights) {
    if (fl.plan.type !== 'levelBomb') continue;
    let r = recs.get(fl);
    if (!r) {
      if (fl.phase !== 'action') continue;
      const s = fl.plan.targetStructureId !== null ? w.structureById(fl.plan.targetStructureId) : undefined;
      if (!s) continue;
      r = { fl, kind: s.kind, tgt: s.pos.clone(), dev: 0, turns: 0, leaders: new Set(), released: false, crossAtRel: null, bombs: [], end: '', samples: [], away: false, n: fl.alive.length, spec: fl.leader()?.spec.abbr ?? '?' };
      recs.set(fl, r);
    }
    if (r.end) continue;
    if (fl.phase !== 'action') {
      r.end = fl.rtbReason || fl.phase;
      continue;
    }
    const L = fl.leader();
    if (!L) continue;
    r.leaders.add(L.id);
    if (fl.bomb.released) {
      if (!r.released) {
        r.released = true;
        const fx = L.fwd.x, fz = L.fwd.z, l = Math.hypot(fx, fz) || 1;
        r.crossAtRel = Math.abs((-(r.tgt.x - L.pos.x) * fz + (r.tgt.z - L.pos.z) * fx) / l);
      }
      continue;
    }
    const yaw = Math.atan2(L.fwd.x, L.fwd.z);
    const want = Math.atan2(r.tgt.x - L.pos.x, r.tgt.z - L.pos.z);
    let d = Math.abs(yaw - want);
    if (d > Math.PI) d = 2 * Math.PI - d;
    const dist = Math.hypot(r.tgt.x - L.pos.x, r.tgt.z - L.pos.z);
    if (dist > 1500) r.dev = Math.max(r.dev, d * 57.3);
    const away = d > 60 / 57.3 && dist > 1500;
    if (away && !r.away) r.turns++;
    r.away = away;
    if (d > 25 / 57.3 && dist < 20000 && dist > 1500 && r.samples.length < 6 && i % 300 === 0) {
      r.samples.push(`${(dist / 1000).toFixed(1)} km, sapma ${Math.round(d * 57.3)}°, AGL ${Math.round(L.pos.y - groundLevel(L.pos.x, L.pos.z))} m, ${L.brain.status}${L.brain.threat ? ' · tehdit' : ''}`);
    }
  }
}
const list = [...recs.values()];
const fmt = (xs: number[]) => (xs.length ? Math.round(xs.reduce((a, b) => a + b, 0) / xs.length) : '-');
console.log(`${MINS} dk, ${BOTS + 1} taraf, tohum ${SEED}: koşuya başlayan ${list.length} yatay bombardıman kolu`);
for (const r of list) {
  const bs = r.bombs;
  console.log(`  t${r.fl.team} ${r.fl.name} ${r.n}×${r.spec} → ${r.kind}: sapma ${Math.round(r.dev)}°, dönme ${r.turns}, lider ${r.leaders.size}, ` +
    `bıraktı ${r.released ? 'evet' : 'HAYIR'}${r.crossAtRel !== null ? ` (yanal ${Math.round(r.crossAtRel)} m)` : ''}, bitiş ${r.end || 'sürüyor'}, bomba ${bs.length} ort. ${fmt(bs)} m, 100 m içi ${bs.filter((x) => x < 100).length}`);
  for (const s of r.samples) console.log(`      · ${s}`);
}
process.exit(0);
