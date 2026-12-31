// Bot harekâtı: taksili ve taksisiz aynı tohum. node tools/sim/calistir.mjs bot_taksi <dakika> <tohum> <taksi 0/1>
import { World } from '../../src/sim/world';
import { setupCampaign } from '../../src/sim/campaign';
import { SPECS } from '../../src/sim/aircraft/specs';

const MINS = Number(process.argv[2] ?? 240);
const SEED = Number(process.argv[3] ?? 1);
const KIP = process.argv[4] ?? '1';
const TAXI = KIP !== '0';
const w = new World(SEED);
setupCampaign(w, { enemies: 3, playerName: 'Deneme', demo: true });
(w as any).taxi = TAXI;
// s: yalnız saldırı paketleri taksiyle; c: yalnız devriye taksiyle
if (KIP === 's' || KIP === 'c') {
  const asil = w.launchPackage.bind(w);
  (w as any).taxi = KIP === 'c';
  (w as any).launchPackage = (base: any, plan: any, ...r: any[]) => {
    const once = (w as any).taxi;
    (w as any).taxi = KIP === 'c' ? plan.type === 'cap' : plan.type !== 'cap';
    const f = (asil as any)(base, plan, ...r);
    (w as any).taxi = once;
    return f;
  };
}
let taksiEnUzun = 0;
let takili = 0;
let bomba = 0;
let kaza = 0;
let kayip = 0;
let yikik = 0;
const kolBas = new Map<number, number>();
const bekle: number[] = [];
let akin = 0;
const t0 = Date.now();
// Ayrıntı: düşme nedeni (avcı / uçaksavar / kaza), görev türüne göre; türe göre kalkış beklemesi; elenme ve üs yıkılma anı; 30 dk'da bir döküm
const dusme: Record<string, number> = {};
const asilKill = (w as any).kill.bind(w);
(w as any).kill = (target: any, cause: string, attacker: any, sourceName: string, sourceTeam: number, ...r: any[]) => {
  if (target.status !== 'dead') {
    const kim = attacker ? 'avci' : sourceTeam >= 0 ? 'ucaksavar' : 'kaza';
    const g = (target.flight?.plan.type ?? '?') + ':' + kim;
    dusme[g] = (dusme[g] ?? 0) + 1;
  }
  return asilKill(target, cause, attacker, sourceName, sourceTeam, ...r);
};
const bekleTip: Record<string, [number, number]> = {};
const eleme: [number, number][] = [];
const usYik: [number, number][] = [];
const usBas: [number, number][] = [];
const usVar = new Map<number, boolean>();
const seri: number[][] = [];
const acBas = new Map<number, number>();
let sonLog = 0;
const kalkis: Record<string, number> = {};
for (let i = 0; i < MINS * 3600; i++) {
  w.step(1 / 60);
  w.events.length = 0;
  if (i % 60) continue;
  for (; sonLog < w.logs.length; sonLog++) {
    const s = w.logs[sonLog].text;
    if (/takside bombayla/.test(s)) bomba++;
    if (/çakıldı|yere çarptı/.test(s)) kaza++;
    if (/imha edildi|yıkıldı/.test(s)) yikik++;
  }
  if (w.logs.length > 4000) sonLog = Math.min(sonLog, w.logs.length);
  const dk = Math.round(w.time / 6) / 10;
  for (const x of w.teams) if (x.eliminated && !eleme.some((e) => e[1] === x.id)) eleme.push([dk, x.id]);
  if (i % (1800 * 60) === 0 && i) {
    const canli = w.teams.filter((x) => !x.eliminated).length;
    const sag = w.structures.filter((x) => !x.destroyed);
    seri.push([Math.round(i / 3600), canli, sag.reduce((a, x) => a + (x.airbase ? x.airbase.inventory.length : 0), 0), sag.filter((x) => x.kind === 'mine').length, sag.filter((x) => x.kind === 'airbase').length, sag.filter((x) => x.kind === 'aa').length, w.structures.reduce((a, x) => a + (x.airbase ? (x.airbase as any).lostCount : 0), 0)]);
  }
  for (const s of w.structures) {
    const ab = s.airbase;
    if (!ab) continue;
    if (!usVar.has(s.id)) usBas.push([dk, s.team]);
    if (s.destroyed && usVar.get(s.id) !== false && !w.teams[s.team].eliminated) usYik.push([dk, s.team]);
    usVar.set(s.id, !s.destroyed);
    const runs = (ab as any).taxiing ?? [];
    for (const r of runs) {
      const b = acBas.get(r.id) ?? (acBas.set(r.id, w.time), w.time);
      taksiEnUzun = Math.max(taksiEnUzun, w.time - b);
    }
    if ((ab as any).taxiBays && !runs.length && !ab.takeoffQueue.length) takili++;
    // Taksi bitince süre hesabı: listeden çıkanlar
  }
  for (const f of w.flights) {
    if (!kolBas.has(f.id)) {
      kolBas.set(f.id, w.time);
      kalkis[f.plan.type] = (kalkis[f.plan.type] ?? 0) + f.expected;
      if (/Bomb|attack/.test(f.plan.type)) akin++;
    }
    if (f.phase === 'ground') (f as any)._g = w.time;
    else if ((f as any)._g && !(f as any)._gs) {
      (f as any)._gs = 1;
      const sn = w.time - kolBas.get(f.id)!;
      bekle.push(sn);
      const o = (bekleTip[f.plan.type] ??= [0, 0]);
      o[0] += sn;
      o[1]++;
    }
  }
}
const T = w.teams.map((t) => {
  const s = w.structures.filter((x) => x.team === t.id && !x.destroyed);
  const filo = w.structures.filter((x) => x.team === t.id && x.airbase).reduce((a, x) => a + x.airbase!.inventory.length, 0);
  const ts = Object.values(t.typeStats) as number[][];
  return { para: Math.round(t.money), maden: s.filter((x) => x.kind === 'mine').length, us: s.filter((x) => x.kind === 'airbase').length, filo, sorti: ts.reduce((a, x) => a + x[0], 0), dusurme: ts.reduce((a, x) => a + x[1], 0), kayip: w.structures.filter((x) => x.team === t.id && x.airbase).reduce((a, x) => a + (x.airbase as any).lostCount, 0) };
});
const top = (k: keyof (typeof T)[0]) => T.reduce((a, x) => a + (x[k] as number), 0);
bekle.sort((a, b) => a - b);
const tally = [...w.missionTally].reduce((a: any, [k, v]) => { const t = k.split(':')[1]; const o = (a[t] ??= [0, 0, 0]); o[0] += v.success; o[1] += v.fail; o[2] += v.none; return a; }, {});
console.log(JSON.stringify({ tohum: SEED, taksi: TAXI, sure: Math.round((Date.now() - t0) / 1000), filo: top('filo'), sorti: top('sorti'), dusurme: top('dusurme'), kayip: top('kayip'), maden: top('maden'), us: top('us'), para: top('para'), yikik, kaza, bomba, akin, elenen: T.filter((x) => !x.us).length, beklemeOrt: bekle.length ? Math.round(bekle.reduce((a, x) => a + x, 0) / bekle.length) : 0, bekleme95: Math.round(bekle[Math.floor(bekle.length * 0.95)] ?? 0), bekle100: Math.round(bekle[bekle.length - 1] ?? 0), taksiEnUzun: Math.round(taksiEnUzun), takili, kalkis, tally, dusme, bekleTip: Object.fromEntries(Object.entries(bekleTip).map(([k, v]) => [k, [Math.round(v[0] / v[1]), v[1]]])), eleme, usYik, usBas: usBas.length, seri }));
void SPECS;
