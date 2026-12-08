// Çalıştırma: node tools/sim/calistir.mjs alarm_kolu
// Oyuncunun alarm kolu (2026-12-08, oyuncu bildirimi #71: "otomatik kalkış avcıları düşman üssüne yolluyor"). İki sınav:
//  A) Oyuncunun düşman üssünden 30 km uzakta bir radarı var; düşman kendi üssünün üstünde bombardıman ve avcı devriyesi uçurur.
//     Oyuncunun ana üssündeki alarm kalkmamalı (eskiden en yakın yapı radardı: kalkıp düşman üssüne kadar kovalıyordu).
//  B) Düşman bombardıman kolu oyuncunun ana üssüne 15 km yakında devriye uçar: alarm kalkmalı.
// Her kalkışta hedefin üsse ve düşman üssüne uzaklığı; kolların üsten en çok uzaklaştığı ve düşman üssüne en çok yaklaştığı yer.
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { newAirframe } from '../../src/sim/structures/airbase';
import { defaultPlan } from '../../src/sim/ai/missions';
import { SPECS } from '../../src/sim/aircraft/specs';
import { Vector3 } from 'three';

function run(kind: 'A' | 'B'): void {
  const w = new World();
  setupCampaign(w, { enemies: 1, playerName: 'Deneme' });
  const me = w.playerTeam;
  const P = w.airbasesOf(me)[0];
  const foe = w.teams.find((t) => t.id !== me)!.id;
  const E = w.airbasesOf(foe)[0];
  w.teams[foe].ai = false; // bot kendi görevlerini açmasın: yalnız bizim kurduğumuz kollar
  P.alert.enabled = true;
  P.alert.count = 2;
  P.alert.specId = P.inventory.find((a) => SPECS[a.specId].role === 'fighter')?.specId ?? 'hurricane1';
  const dx = P.s.pos.x - E.s.pos.x, dz = P.s.pos.z - E.s.pos.z, L0 = Math.hypot(dx, dz);
  w.addStructure(me, 'radar', 'Cephe radarı', E.s.pos.x + (dx / L0) * 30000, E.s.pos.z + (dz / L0) * 30000);
  for (let i = 0; i < 4; i++) E.addAirframe(newAirframe('he111', foe));
  for (let i = 0; i < 2; i++) E.addAirframe(newAirframe('bf109e', foe));
  const bomb = defaultPlan('cap', SPECS.he111);
  bomb.targetPos = kind === 'A' ? E.s.pos.clone() : new Vector3(P.s.pos.x - (dx / L0) * 15000, 0, P.s.pos.z - (dz / L0) * 15000);
  bomb.stationTime = 3600;
  w.launch(E, 'he111', 3, bomb);
  if (kind === 'A') {
    const cap = defaultPlan('cap', SPECS.bf109e);
    cap.targetPos = E.s.pos.clone();
    cap.stationTime = 3600;
    w.launch(E, 'bf109e', 2, cap);
  }
  const dP = (x: number, z: number) => Math.hypot(P.s.pos.x - x, P.s.pos.z - z);
  const dE = (x: number, z: number) => Math.hypot(E.s.pos.x - x, E.s.pos.z - z);
  console.log(`\n== ${kind}: üsler arası ${(L0 / 1000).toFixed(0)} km, alarm ${P.alert.specId} ×2`);
  const seen = new Map<number, { max: number; minE: number; reason: string }>();
  let logAt = w.logs.length, scr = 0;
  const MIN = kind === 'A' ? 30 : 100;
  for (let i = 0; i < MIN * 3600; i++) {
    w.step(1 / 60);
    w.events.length = 0;
    if (i % 60) continue;
    if (w.logs.length < logAt) logAt = 0;
    for (; logAt < w.logs.length; logAt++) {
      const l = w.logs[logAt];
      if (l.team !== me || !/alarm!/.test(l.text)) continue;
      const cs = /\(([^)]+)\)$/.exec(l.text)?.[1];
      const t = w.aircraft.find((a) => a.callsign === cs);
      scr++;
      if (t) console.log(`  ${(w.time / 60).toFixed(1)} dk alarm: ${t.spec.abbr} üsse ${(dP(t.pos.x, t.pos.z) / 1000).toFixed(1)} km, düşman üssüne ${(dE(t.pos.x, t.pos.z) / 1000).toFixed(1)} km`);
    }
    if (i % (3600 * 10) === 0) {
      const ef = w.flights.filter((f) => f.team === foe);
      console.log(`  [${(w.time / 60).toFixed(0)} dk] düşman kol ${ef.length} (${ef.map((f) => f.phase + ':' + f.alive.length + '@' + ((f.leader() ? dP(f.leader()!.pos.x, f.leader()!.pos.z) : 0) / 1000).toFixed(0)).join(' ')}), temas ${w.teams[me].intel.contacts.size}, alarm ${P.alert.enabled} hazır ${P.readyOf(P.alert.specId).length}`);
    }
    for (const f of w.flights) {
      if (f.team !== me) continue;
      const lead = f.leader();
      if (!lead) continue;
      const r = seen.get(f.id) ?? { max: 0, minE: Infinity, reason: '' };
      r.max = Math.max(r.max, dP(lead.pos.x, lead.pos.z));
      r.minE = Math.min(r.minE, dE(lead.pos.x, lead.pos.z));
      if (f.rtbReason) r.reason = f.rtbReason;
      seen.set(f.id, r);
    }
  }
  for (const [id, r] of seen) console.log(`  kol ${id}: üsten en çok ${(r.max / 1000).toFixed(1)} km, düşman üssüne en yakın ${(r.minE / 1000).toFixed(1)} km${r.reason ? ` [${r.reason}]` : ''}`);
  const kills = w.aircraft.filter((a) => a.team === foe && !a.alive).length;
  console.log(`ÖZET ${kind}: alarm ${scr}, kol ${seen.size}, düşen düşman ${kills}`);
}
run('A');
run('B');
