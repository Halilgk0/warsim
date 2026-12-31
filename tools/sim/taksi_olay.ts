// Olay denemeleri: kalabalık dalgalar, siperler, acil kalkış, iniş trafiği, geri çağırma, yıkılan üs, bomba. node tools/sim/calistir.mjs taksi_olay <deneme>
import { World } from '../../src/sim/world';
import { plan, sweep, theater } from '../../src/sim/scenarios';
import { newAirframe } from '../../src/sim/structures/airbase';
import { SPECS } from '../../src/sim/aircraft/specs';
import { phaseName } from '../../src/sim/ai/flightGroup';
import { addStanding } from '../../src/sim/standing';

const ne = process.argv[2] ?? 'hepsi';
const kur = (seed = 7) => {
  const w = new World(seed);
  const t = theater(w, { forward: false, radar: true, redFactoryAA: [] });
  (w as any).taxi = true;
  // Personel kuralı da işlesin (mürettebat ayrımı)
  w.personnelEnabled = true;
  w.teams[0].personnel.people = 400;
  w.teams[1].personnel.people = 400;
  return { w, t, base: t.blueMain, target: t.redRadar! };
};
const cap = (id: string, base: any, target: any, km = 0.1) => plan('cap', id, sweep(base.s.pos.clone().lerp(target.pos, km), 3000));
type K = ReturnType<typeof kur>;
const adim = (k: K, sn: number, her?: (t: number) => void) => {
  const n = Math.round(sn * 60);
  for (let i = 0; i < n; i++) {
    k.w.step(1 / 60);
    k.w.events.length = 0;
    if (her && i % 60 === 0) her(k.w.time);
  }
};
const log = (k: K, re: RegExp) => k.w.logs.filter((l) => re.test(l.text)).map((l) => `${Math.round(l.time)}: ${l.text}`);
const durum = (k: K) => {
  const p = k.w.teams[0].personnel;
  const ab = k.base;
  return `sıra ${ab.takeoffQueue.length} taksi ${ab.taxiing.length} yer ${ab.taxiBays.toString(2)} · ayrılmış mürettebat ${p.reserved} · hazır ${ab.inventory.filter((a) => a.status === 'ready').length} havada ${ab.inventory.filter((a) => a.status === 'airborne').length}`;
};
type P = [number, number];
const segD = (p1: P, p2: P, q1: P, q2: P): number => {
  const cross = (a: P, b: P, c: P) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  if (cross(p1, p2, q1) * cross(p1, p2, q2) < 0 && cross(q1, q2, p1) * cross(q1, q2, p2) < 0) return 0;
  const pd = (p: P, a: P, b: P) => {
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)));
    return Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t);
  };
  return Math.min(pd(p1, q1, q2), pd(p2, q1, q2), pd(q1, p1, p2), pd(q2, p1, p2));
};
/** Yerdeki uçaklar arasında en küçük pay (biri taksideyse) ve o ikili. */
const pay = { d: Infinity, kim: '' };
const payOlc = (k: K) => {
  const g = k.w.aircraft.filter((m) => m.status === 'flying' && m.onGround);
  const seg = g.map((m) => {
    const r = k.base.toRunway(m.pos.x, m.pos.z);
    const h = m.groundHeading - k.base.s.heading;
    const c = Math.cos(h), q = Math.sin(h), L = m.spec.length, half = m.spec.span / 2;
    return { m, r, f1: [r.u + c * L / 2, r.v + q * L / 2] as P, f2: [r.u - c * L / 2, r.v - q * L / 2] as P, w1: [r.u - q * half, r.v + c * half] as P, w2: [r.u + q * half, r.v - c * half] as P };
  });
  for (let a = 0; a < seg.length; a++) for (let b = a + 1; b < seg.length; b++) {
    const A = seg[a], B = seg[b];
    if (A.m.brain.ops.mode !== 'taxi' && B.m.brain.ops.mode !== 'taxi') continue;
    if (Math.hypot(A.r.u - B.r.u, A.r.v - B.r.v) > 90) continue;
    const d = Math.min(segD(A.f1, A.f2, B.f1, B.f2), segD(A.f1, A.f2, B.w1, B.w2), segD(A.w1, A.w2, B.f1, B.f2), segD(A.w1, A.w2, B.w1, B.w2));
    if (d < pay.d) { pay.d = d; pay.kim = `${A.m.spec.id} (u ${A.r.u.toFixed(0)} v ${A.r.v.toFixed(0)}) – ${B.m.spec.id} (u ${B.r.u.toFixed(0)} v ${B.r.v.toFixed(0)}) ${Math.round(k.w.time)}. sn`; }
  }
};
const D: Record<string, () => void> = {
  // 36 uçak, karışık boy: dört emir üst üste
  kalabalik() {
    for (const siper of [false, true]) {
      const k = kur();
      const cins = ['p51d', 'b17g', 'f86f', 'b29', 'p38j', 'b25j'];
      if (siper) k.base.upgrades.add('revetments');
      (k.base as any).capacity ?? 0;
      for (const id of cins) for (let i = 0; i < 6; i++) k.base.inventory.push(newAirframe(id, 0, 1));
      const fl = cins.flatMap((id) => k.w.launchPackage(k.base, id === 'p51d' || id === 'f86f' || id === 'p38j' ? cap(id, k.base, k.target) : plan('levelBomb', id, { targetStructureId: k.target.id }), [{ specId: id, count: 6 }]));
      const kalk: number[] = [];
      const seen = new Set<number>();
      let enCokTaksi = 0;
      let bays = 0;
      adim(k, 900, () => {
        payOlc(k);
        enCokTaksi = Math.max(enCokTaksi, k.base.taxiing.length);
        bays |= k.base.taxiBays;
        for (const m of fl.flatMap((f) => f.members)) if (m.airborne && !seen.has(m.id)) { seen.add(m.id); kalk.push(Math.round(k.w.time)); }
      });
      const m = fl.flatMap((f) => f.members);
      console.log(`kalabalık siper=${siper}: ${m.length} uçak, havalanan ${seen.size}, ilk ${kalk[0]} son ${kalk[kalk.length - 1]} sn, aynı anda takside en çok ${enCokTaksi}, yerler ${bays.toString(2)}, düşen ${m.filter((x) => x.status === 'dead').length}; ${durum(k)}`);
      console.log('   aralar', kalk.slice(1).map((x, i) => x - kalk[i]).join(' '), '· en az pay', pay.d.toFixed(1), pay.kim);
      pay.d = Infinity;
    }
  },
  dalga() {
    for (const yon of [1, -1]) {
      const k = kur();
      k.w.personnelEnabled = false;
      (k.base as any).departureSign = () => yon;
      const cins = ['b29', 'p51d', 'f104g', 'pe8', 'yak28b', 'i16', 'b17g', 'tu4', 'mig15', 'he111'];
      for (const id of cins) for (let i = 0; i < 6; i++) k.base.inventory.push(newAirframe(id, 0, 1));
      const fl: any[] = [];
      let n = 0;
      const seen = new Set<number>();
      let son = 0;
      adim(k, 1100, () => {
        payOlc(k);
        if (n < cins.length && k.w.time > n * 40) {
          const id = cins[n++];
          fl.push(...k.w.launchPackage(k.base, SPECS[id].role === 'bomber' ? plan('levelBomb', id, { targetStructureId: k.target.id }) : cap(id, k.base, k.target), [{ specId: id, count: 6 }]));
        }
        for (const m of fl.flatMap((f: any) => f.members)) if (m.airborne && !seen.has(m.id)) { seen.add(m.id); son = Math.round(k.w.time); }
      });
      const m = fl.flatMap((f: any) => f.members);
      console.log(`dalga yön ${yon}: ${m.length} uçak, havalanan ${seen.size}, son ${son} sn, düşen ${m.filter((x: any) => x.status === 'dead').length}, en az pay ${pay.d.toFixed(1)} ${pay.kim}; ${durum(k)}`);
      pay.d = Infinity;
    }
  },
  // Taksi sürerken önleme emri
  acil() {
    const k = kur();
    k.w.personnelEnabled = false;
    for (let i = 0; i < 8; i++) k.base.addAirframe(newAirframe('b17g', 0, 1));
    for (let i = 0; i < 4; i++) k.base.addAirframe(newAirframe('p51d', 0, 1));
    const b = k.w.launchPackage(k.base, plan('levelBomb', 'b17g', { targetStructureId: k.target.id }), [{ specId: 'b17g', count: 8 }]);
    const dusman = k.w.spawnAirborneFlight(1, 'he111', 2, k.base.s.pos.clone().setY(k.base.s.pos.y + 3000).add({ x: 30000, y: 0, z: 0 } as any), 270, plan('levelBomb', 'he111', { targetStructureId: k.base.s.id }), k.t.redMain);
    adim(k, 100);
    const p = plan('intercept', 'p51d', { targetAircraftId: dusman.members[0].id });
    const f = k.w.launchPackage(k.base, p, [{ specId: 'p51d', count: 4 }]);
    const t0 = k.w.time;
    const ilk = new Map<number, number>();
    adim(k, 200, () => { for (const m of [...f, ...b].flatMap((x) => x.members)) if (m.airborne && !ilk.has(m.id)) ilk.set(m.id, Math.round(k.w.time - t0)); });
    console.log(`acil: önleme kolu ${f.flatMap((x) => x.members).map((m) => ilk.get(m.id)).join('/')} sn'de havada; bombardıman ${b.flatMap((x) => x.members).map((m) => ilk.get(m.id)).join('/')}; ${durum(k)}`);
  },
  // İniş trafiği sürerken kalkış
  inis() {
    for (const taksi of [true, false]) {
    const k = kur();
    (k.w as any).taxi = taksi;
    for (let i = 0; i < 24; i++) k.base.inventory.push(newAirframe('p51d', 0, 1));
    // 12 uçak üssün yakınında dönüşte
    const g = [0, 1, 2].map((i) => k.w.spawnAirborneFlight(0, 'b25j', 4, k.base.s.pos.clone().setY(k.base.s.pos.y + 1500).add({ x: 12000 + i * 2500, y: 0, z: 0 } as any), 270, cap('b25j', k.base, k.target), k.base));
    for (const f of g) k.w.recallFlight(f);
    const seen = new Map<number, number>();
    const ind = new Map<number, number>();
    const fl = k.w.launchPackage(k.base, cap('p51d', k.base, k.target), [{ specId: 'p51d', count: 8 }]);
    adim(k, 900, () => {
      for (const m of fl.flatMap((x) => x.members)) if (m.airborne && !seen.has(m.id)) seen.set(m.id, Math.round(k.w.time));
      for (const m of g.flatMap((x) => x.members)) if (m.status === 'recovered' && !ind.has(m.id)) ind.set(m.id, Math.round(k.w.time));
    });
    const olu = [...g, ...fl].flatMap((x) => x.members).filter((m) => m.status === 'dead').length;
    console.log(`iniş trafiği (taksi ${taksi}): 8 kalkış ${[...seen.values()].join('/')} · 12 iniş ${[...ind.values()].join('/')} · düşen ${olu} · pas ${log(k, /pas geçti/).length}`);
    }
  },
  // İnişler sürerken kalkış emri: ne kadar bekler
  sira() {
    for (const n of [12, 20]) for (const bas of [200, 300]) for (const taksi of [true, false]) {
      const k = kur();
      (k.w as any).taxi = taksi;
      for (let i = 0; i < 24; i++) k.base.inventory.push(newAirframe('p51d', 0, 1));
      k.w.personnelEnabled = false;
      const tur = n === 12 ? 'b25j' : 'p47d';
      const g = Array.from({ length: n / 4 }, (_, i) => k.w.spawnAirborneFlight(0, tur, 4, k.base.s.pos.clone().setY(k.base.s.pos.y + 1500).add({ x: 12000 + i * 2500, y: 0, z: 0 } as any), 270, cap(tur, k.base, k.target), k.base));
      for (const f of g) k.w.recallFlight(f);
      const ind = new Map<number, number>();
      const say = () => { for (const m of g.flatMap((x) => x.members)) if (m.status === 'recovered' && !ind.has(m.id)) ind.set(m.id, Math.round(k.w.time)); };
      adim(k, bas, say);
      const seen = new Map<number, number>();
      const t0 = k.w.time;
      const fl = k.w.launchPackage(k.base, cap('p51d', k.base, k.target), [{ specId: 'p51d', count: 4 }]);
      adim(k, 1100, () => {
        say();
        for (const m of fl.flatMap((x) => x.members)) if (m.airborne && !seen.has(m.id)) seen.set(m.id, Math.round(k.w.time - t0));
      });
      const olu = [...g, ...fl].flatMap((x) => x.members).filter((m) => m.status === 'dead').length;
      console.log(`${n} ${tur} inerken ${bas}. sn'de emir (taksi ${taksi}): kalkış ${[...seen.values()].join('/')} · iniş ${[...ind.values()].join('/')} · düşen ${olu} · pas ${log(k, /pas geçti/).length}`);
    }
  },
  // Geri çağırma: hepsi park yerinde, bir kısmı koşuda, kol toplanırken
  geri() {
    for (const sn of [3, 60, 99, 112, 125]) {
      const k = kur();
      for (let i = 0; i < 6; i++) k.base.addAirframe(newAirframe('p51d', 0, 1));
      const [f] = k.w.launchPackage(k.base, cap('p51d', k.base, k.target), [{ specId: 'p51d', count: 4 }]);
      const once = durum(k);
      adim(k, sn);
      const a = `${phaseName(f)} (${f.members.map((m) => m.brain.ops.mode).join(',')})`;
      const tipler = JSON.stringify(k.w.teams[0].typeStats['p51d']);
      k.w.recallFlight(f);
      adim(k, 1);
      const b = durum(k);
      adim(k, 620);
      console.log(`geri ${sn} sn: ${a} → 1 sn sonra ${b}; 7 dk sonra ${f.phase}, inen ${f.landed}/${f.expected}, sayaç ${tipler}→${JSON.stringify(k.w.teams[0].typeStats['p51d'])}; ${durum(k)}; ${log(k, /kol/).slice(-2).join(' | ')} · rapor ${k.w.missionReports.length}`);
      void once;
    }
  },
  // Tekrarlanan görev takside geri çağrılırsa: bütün kollar → tekrar da biter; tek kol → öteki uçar, tekrar sürer; koruma → bekler;
  // havalandıktan sonra → iner, tekrar sürer
  tekrar() {
    for (const [ad, sn, hangisi, kalkan] of [['hepsi', 30, 9, false], ['tek kol', 30, 1, false], ['koruma', 30, 9, true], ['havada', 200, 9, false]] as [string, number, number, boolean][]) {
      const k = kur();
      k.w.personnelEnabled = false;
      for (let i = 0; i < 12; i++) k.base.addAirframe(newAirframe('p51d', 0, 1));
      const p = cap('p51d', k.base, k.target);
      const g = [{ specId: 'p51d', count: 8 }];
      const fl = k.w.launchPackage(k.base, p, g);
      addStanding(k.w, k.base.s.id, p, g, [], fl.map((f) => f.id), 0);
      adim(k, sn);
      if (kalkan) k.w.teams[0].shield = true;
      for (const f of fl.slice(0, hangisi)) k.w.recallFlight(f);
      adim(k, 60);
      const o = k.w.standing[0];
      console.log(`tekrar ${ad}: ${fl.length} kol, 60 sn sonra tekrar ${o ? `sürüyor (${o.runs}. tur, ${o.waitSince === null ? 'havada' : 'bekliyor'})` : 'bitti'}, kollar ${k.w.flights.filter((f) => f.team === 0).map((f) => f.phase).join(',') || 'yok'}; ${durum(k)}; ${log(k, /geri alındı|[Tt]ekrarlanan/).join(' | ')}`);
    }
  },
  // Üs yıkılırsa
  yikim() {
    for (const sn of [2, 50, 104]) {
      const k = kur();
      for (let i = 0; i < 10; i++) k.base.addAirframe(newAirframe('p51d', 0, 1));
      const fl = k.w.launchPackage(k.base, cap('p51d', k.base, k.target), [{ specId: 'p51d', count: 8 }]);
      adim(k, sn);
      (k.w as any).damageStructure(k.base.s, 1e9, 'deneme', 1, 0);
      adim(k, 2);
      const a = durum(k);
      adim(k, 300);
      console.log(`yıkım ${sn} sn: ${a}; 5 dk sonra ${fl.map((f) => `${f.phase} ${f.landed}/${f.expected}`).join(', ')}; ${durum(k)}; ${log(k, /kol/).slice(-3).join(' | ')}`);
    }
  },
  // Taksi yoluna düşen bomba
  bomba() {
    const k = kur();
    for (let i = 0; i < 4; i++) k.base.addAirframe(newAirframe('p51d', 0, 1));
    const [f] = k.w.launchPackage(k.base, cap('p51d', k.base, k.target), [{ specId: 'p51d', count: 4 }]);
    adim(k, 45);
    const m = f.members[1];
    const pos = m.pos.clone();
    pos.x += 8;
    (k.w as any).explodeGround(pos, 40, 600, 1, 'deneme', 0);
    adim(k, 1);
    const a = f.members.map((x) => x.status).join(',');
    adim(k, 200);
    console.log(`bomba: ${a}; 200 sn sonra ${f.phase} ${f.members.map((x) => (x.airborne ? 'havada' : x.status)).join(',')}; kayıp ${f.stats.losses}; ${log(k, /takside|taksi/).join(' | ')}; ${durum(k)}`);
  },
};
for (const [ad, fn] of Object.entries(D)) if (ne === 'hepsi' || ne.split(',').includes(ad)) fn();
