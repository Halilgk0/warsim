// Çalıştırma: npm run sim:flak -- [koşu] [durumlar] [top sayısı]   (ör. npm run sim:flak -- 8 agir88,pike40 8)
// Uçaksavar karnesi: avcısız hedefe karşı atılan mermi, düşürme ve düşürme başına mermi. Silah verisi değişince öncesini ve
// sonrasını karşılaştır. Oyunun gerçek görev yapay zekâsı uçar (rota kaçınma, flak altında zikzak, bombalama koşusu).
import { Vector3 } from 'three';
import { World } from '../../src/sim/world';
import { plan, theater } from '../../src/sim/scenarios';
import { groundLevel } from '../../src/sim/terrain';
import type { AASensorId, AAWeaponId } from '../../src/sim/structures/airDefense';
import type { MissionType } from '../../src/sim/ai/missions';

interface Case {
  id: string;
  guns: AAWeaponId;
  sensors: AASensorId[];
  spec: string;
  n: number;
  type: MissionType;
  /** Hedefin üstünde görev irtifası (m). */
  alt: number;
  secs: number;
  low?: boolean;
}

const COUNT = Number(process.argv[4] ?? 6);
const CASES: Case[] = [
  { id: 'agir88', guns: 'aa88', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir88r', guns: 'aa88', sensors: ['rangefinder', 'predictor', 'gunRadar', 'proximity'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir90', guns: 'aa90', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir41', guns: 'aa41', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he90', guns: 'aa90', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'he41', guns: 'aa41', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'taarruzO', guns: 'oerlikon', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'agir128', guns: 'aa128', sensors: ['rangefinder', 'predictor', 'gunRadar'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he88', guns: 'aa88', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'pike37', guns: 'aa37', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pike40', guns: 'aa40', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'taarruz20', guns: 'aa20', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruz4x', guns: 'aa20q', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruz127', guns: 'mg', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzM45', guns: 'mg4', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'pike61k', guns: 'aa61k', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'agir85', guns: 'aa85', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir94', guns: 'aa94', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir105', guns: 'aa105', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he85', guns: 'aa85', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'he94', guns: 'aa94', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  // 2026-12-19'da eklenen on top (karşılaştırma: hafifler taarruz127/taarruz20, ortalar pike37/pike61k/pike40, ağırlar agir85/agir88/agir128)
  { id: 'taarruzDSK', guns: 'dshk', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruz25', guns: 'aa25j', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruz20j', guns: 'aa20j', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'pike37m', guns: 'aa37m', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pike57', guns: 'aa57', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'agir75', guns: 'aa75j', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he75', guns: 'aa75j', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'agir88j', guns: 'aa88j', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he88j', guns: 'aa88j', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'agir76', guns: 'aa76', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'he76', guns: 'aa76', sensors: ['rangefinder'], spec: 'he111', n: 8, type: 'levelBomb', alt: 4000, secs: 420 },
  { id: 'agir100', guns: 'aa100', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir113', guns: 'aa113', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir120', guns: 'aa120', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  { id: 'agir120j', guns: 'aa120j', sensors: ['rangefinder', 'predictor'], spec: 'b17g', n: 12, type: 'levelBomb', alt: 6500, secs: 420 },
  // 2026-12-23 araçlı uçaksavarlar (sıra güce göre; karşılaştırma: hafifler taarruz127/taarruz20/taarruz4x, ortalar pike37/pike40/pike57)
  { id: 'taarruzM13', guns: 'm13', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzFPz1', guns: 'flakpz1', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzGAZ', guns: 'gazmm', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzB152A', guns: 'btr152a', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzM16', guns: 'm16', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruz251', guns: 'sdkfz251', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzB152D', guns: 'btr152d', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzWW', guns: 'wirbelwind', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzKB', guns: 'kugelblitz', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzBZD', guns: 'btrzd', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzM163', guns: 'm163', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'taarruzZ234', guns: 'zsu234', sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
  { id: 'pike62', guns: 'sdkfz62', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pikeM19', guns: 'm19a1', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pikeM42', guns: 'm42', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pikeOW2', guns: 'ostwind2', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  { id: 'pikeZ57', guns: 'zsu57', sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 },
  // 2026-12-25 İngiltere ve Japonya
  ...(['lightaa1', 'staghound', 'crusaderaa2', 'skink', 'falcon', 'type94', 'soki', 'subi2', 'm16j'] as const).map((g): Case => (
    { id: 'taarruz_' + g, guns: g, sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true })),
  ...(['crusaderaa1', 'm19a1j', 'm42j'] as const).map((g): Case => (
    { id: 'pike_' + g, guns: g, sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 })),
  // 2027-01-02 radarlı 35 mm'likler; jet_*: aynı silahlar alçaktan gelen A-4B'ye karşı (eskilerin en güçlüleriyle karşılaştırma)
  ...(['gepard', 'xm246'] as const).flatMap((g): Case[] => [
    { id: 'taarruz_' + g, guns: g, sensors: [], spec: 'il2m3', n: 8, type: 'attack', alt: 110, secs: 300, low: true },
    { id: 'pike_' + g, guns: g, sensors: ['rangefinder'], spec: 'ju87b', n: 8, type: 'diveBomb', alt: 3600, secs: 480 }]),
  ...(['m163', 'zsu234', 'm42', 'zsu57', 'gepard', 'xm246'] as const).map((g): Case => (
    { id: 'jet_' + g, guns: g, sensors: ['rangefinder'], spec: 'a4b', n: 8, type: 'attack', alt: 110, secs: 240, low: true })),
];

const runs = Number(process.argv[2] ?? 6);
const only = process.argv[3]?.split(',');
const TECH = ['hd_m45', 'hd_61k', 'hd_52k', 'hd_37in', 'hd_105', 'hd_oerlikon', 'hd_90', 'hd_flak41', 'hd_20', 'hd_20q', 'hd_37', 'hd_40', 'hd_88', 'hd_128', 'hd_rangefinder', 'hd_predictor', 'hd_gunradar', 'hd_vt', 'hd_fort1', 'hd_fort2', 'hd_fort3', 'radar_ew1',
  'hd_dshk', 'hd_20j', 'hd_88j', 'hd_25j', 'hd_37m', 'hd_57', 'hd_75j', 'hd_76', 'hd_100', 'hd_113', 'hd_120', 'hd_120j',
  'av_m13', 'av_flakpz1', 'av_gazmm', 'av_btr152a', 'av_m16', 'av_sdkfz251', 'av_btr152d', 'av_wirbelwind', 'av_kugelblitz', 'av_btrzd', 'av_m163', 'av_zsu234', 'av_sdkfz62', 'av_m19a1', 'av_m42', 'av_ostwind2', 'av_zsu57',
  'av_lightaa1', 'av_staghound', 'av_crusaderaa2', 'av_skink', 'av_falcon', 'av_crusaderaa1', 'av_type94', 'av_soki', 'av_subi2', 'av_m16j', 'av_m19a1j', 'av_m42j', 'av_gepard', 'av_xm246'];

console.log(`durum        silah    hedef      koşu  mermi/koşu  isabet/koşu  hasarlı/koşu  düşen/koşu  mermi/düşürme  bomba bırakan`);
for (const c of CASES) {
  if (only && !only.includes(c.id)) continue;
  let rounds = 0;
  let lost = 0;
  let struck = 0;
  let hits = 0;
  let damaged = 0;
  for (let r = 0; r < runs; r++) {
    const w = new World();
    const t = theater(w, { forward: false, redTech: TECH, redFactoryAA: Array<AAWeaponId>(COUNT).fill(c.guns), redFactorySensors: c.sensors, redFactoryLevel: 3 });
    const f = t.redFactory.pos;
    const g = groundLevel(f.x, f.z);
    const start = f.clone().add(new Vector3(-24000, 0, -2000));
    start.y = c.low ? groundLevel(start.x, start.z) + 150 : g + c.alt;
    const edit = c.low
      ? { targetStructureId: t.redFactory.id, lowLevel: true, agl: c.alt, passes: 2, ...(c.spec === 'il2m3' ? { loadoutId: 'mix' } : {}) }
      : { targetStructureId: t.redFactory.id, altitude: g + c.alt };
    const fl = w.spawnAirborneFlight(0, c.spec, c.n, start, 85, plan(c.type, c.spec, edit), t.blueMain);
    // Düşürme çok seyrek: isabet ve hasar gören uçak sayısı küçük değişikliği de gösterir
    const hurt = new Set<number>();
    const raw = w as unknown as { hitAircraft: (ac: { id: number }, ...rest: unknown[]) => unknown };
    const orig = raw.hitAircraft.bind(w);
    raw.hitAircraft = (ac, ...rest) => {
      hits++;
      hurt.add(ac.id);
      return orig(ac, ...rest);
    };
    for (let i = 0; i < c.secs * 60; i++) {
      w.step(1 / 60);
      w.events.length = 0;
    }
    for (const s of w.structures) if (s.team === 1 && s.aa) rounds += s.aa.shotsFired;
    lost += fl.stats.losses;
    damaged += hurt.size;
    if (fl.stats.struck) struck++;
  }
  const per = lost ? Math.round(rounds / lost) : Infinity;
  console.log(`${c.id.padEnd(12)} ${c.guns.padEnd(8)} ${`${c.n} ${c.spec}`.padEnd(10)} ${String(runs).padEnd(5)} ${(rounds / runs).toFixed(0).padStart(10)}  ${(hits / runs).toFixed(1).padStart(11)}  ${(damaged / runs).toFixed(1).padStart(12)}  ${(lost / runs).toFixed(2).padStart(10)}  ${String(per).padStart(13)}  ${struck}/${runs}`);
}
process.exit(0);
