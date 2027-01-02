// Dünya durumunun kanonik özeti (çok oyunculu kilit adım: istemciler birkaç saniyede bir karşılaştırır; tools/sim/ikiz.ts).
// FNV-1a, iki 32 bitlik kol (16 onaltılık hane). Sayılar tam bitleriyle (Float64; NaN tek biçime), sıra dizilerin kendi sırası
// (her istemcide aynı). Metin girmez: adlar, günlük, durum yazıları ve defter dile ve cihaza göre değişir, simülasyon onlara
// bakmaz. Girmeyenler: görsel olaylar (çizim tüketir), oynanma süresi, harekât kimliği, oyuncunun tarafı, Noel Babanın açık
// olup olmadığı (oyun yazar). Telefonda birkaç ms; her 2 sn'de bir çağrılabilir.

import type { World } from './world';
import type { Aircraft } from './aircraft/aircraft';
import type { Structure } from './structures/structure';
import { AA_WEAPONS } from './structures/aaWeapons';
import type { FlightGroup } from './ai/flightGroup';

const F64 = new Float64Array(1);
const U32 = new Uint32Array(F64.buffer);
/** Düşük ve yüksek sözcüğün yeri (küçük/büyük uçlu bellek). */
const LO = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1 ? 0 : 1;
const HI = 1 - LO;

const PA = 0x01000193;
/** İkinci kol: başka başlangıç ve çarpan (iki kolun birlikte çakışması pratikte olmaz). */
const PB = 0x2127599b;

let ha = 0;
let hb = 0;

function word(v: number): void {
  const b0 = v & 0xff;
  const b1 = (v >>> 8) & 0xff;
  const b2 = (v >>> 16) & 0xff;
  const b3 = v >>> 24;
  ha = Math.imul(Math.imul(Math.imul(Math.imul(ha ^ b0, PA) ^ b1, PA) ^ b2, PA) ^ b3, PA);
  hb = Math.imul(Math.imul(Math.imul(Math.imul(hb ^ b0, PB) ^ b1, PB) ^ b2, PB) ^ b3, PB);
}

function num(x: number): void {
  if (x !== x) {
    word(0x7ff80000);
    word(0);
    return;
  }
  F64[0] = x;
  word(U32[LO]);
  word(U32[HI]);
}

/** Küçük tamsayı (kimlik, sayaç, bayrak); tamsayı değilse tam sayı olarak. */
function int(x: number): void {
  if ((x | 0) === x) word(x >>> 0);
  else num(x);
}

const bool = (b: boolean): void => word(b ? 1 : 0);

/** Yalnız koddaki sabit adlar (evre, tür, durum): çevrilen metin değil. */
function code(s: string | null | undefined): void {
  if (s == null) {
    word(0xffffffff);
    return;
  }
  word(s.length);
  for (let i = 0; i < s.length; i++) word(s.charCodeAt(i));
}

function vec(v: { x: number; y: number; z: number }): void {
  num(v.x);
  num(v.y);
  num(v.z);
}

function aircraft(a: Aircraft): void {
  int(a.id);
  int(a.team);
  code(a.spec.id);
  code(a.status);
  code(a.fallMode);
  bool(a.onGround);
  bool(a.bailed);
  vec(a.pos);
  num(a.quat.x);
  num(a.quat.y);
  num(a.quat.z);
  num(a.quat.w);
  num(a.speed);
  num(a.n);
  num(a.hp);
  num(a.fuel);
  num(a.tankFuel);
  num(a.engine.flame ?? 0);
  for (const n of a.gunAmmo) int(n);
  int(a.stores.slots.length);
  for (const t of a.turrets) {
    int(t.ammo);
    int(t.targetId ?? -1);
  }
  const d = a.damage;
  for (const e of d.engines) num(e);
  num(d.controls);
  num(d.wings);
  num(d.fuelLeak);
  num(d.fire);
  num(d.coolant);
  num(d.heat);
  int(d.pilot);
  num(a.fatigue);
  num(a.departure);
  num(a.spin);
  num(a.skill);
  if (a.spec.decoys) {
    int(a.decoy.flares);
    int(a.decoy.chaff);
  }
  int(a.kills);
  int(a.flight?.id ?? -1);
  int(a.slot);
  const b = a.brain;
  int(b.target?.id ?? -1);
  int(b.threat?.id ?? -1);
  int(b.order ?? -1);
  num(b.bailAt);
  bool(b.detached);
}

function flight(f: FlightGroup): void {
  int(f.id);
  int(f.team);
  code(f.phase);
  code(f.plan.type);
  int(f.members.length);
  for (const m of f.members) int(m.id);
  int(f.routeIndex);
  int(f.landed);
  int(f.expected);
  int(f.plan.targetStructureId ?? -1);
  int(f.interceptFlightId ?? -1);
  int(f.packageId);
  bool(f.engaged);
  bool(f.formedUp);
  int(f.assigned.size);
  for (const [k, v] of f.assigned) {
    int(k);
    int(v);
  }
  int(f.contacts.size);
}

function structure(s: Structure): void {
  int(s.id);
  int(s.team);
  code(s.kind);
  num(s.hp);
  num(s.build);
  bool(s.repairing);
  num(s.richness);
  num(s.earned);
  if (s.deepen) num(s.deepen.left);
  vec(s.pos);
  num(s.heading);
  const ab = s.airbase;
  if (ab) {
    int(ab.inventory.length);
    for (const af of ab.inventory) {
      int(af.id);
      code(af.specId);
      code(af.status);
      num(af.readyAt);
      num(af.wear);
      int(af.aircraftId ?? -1);
    }
    num(ab.runwayDamage);
    int(ab.craters.length);
    int(ab.takeoffQueue.length);
    if (ab.taxiing.length || ab.taxiBays) {
      int(ab.taxiBays);
      for (const r of ab.taxiing) {
        int(r.id);
        num(r.s);
        num(r.v);
        bool(r.cleared);
      }
    }
    int(ab.landingQueue.length);
    bool(ab.alert.enabled);
    num(ab.alert.cooldown);
    num(ab.job?.left ?? -1);
  }
  const f = s.factory;
  if (f) {
    int(f.queue.length);
    for (const q of f.queue) {
      code(q.specId);
      num(q.progress);
    }
    int(f.gunQueue.length);
    for (const q of f.gunQueue) num(q.progress);
    int(f.deliverTo ?? -1);
  }
  const aa = s.aa;
  if (aa) {
    int(aa.level);
    for (const m of aa.mounts) {
      code(m.weapon);
      int(m.rounds);
      num(m.cooldown);
      int(m.targetId ?? -1);
      num(m.yaw);
      num(m.pitch);
      num(m.install);
      if (AA_WEAPONS[m.weapon].stock) {
        num(m.fill);
        num(m.idle);
        int(m.empty ? 1 : 0);
        int(m.series);
        int(m.shotId);
      }
    }
    int(aa.shotsFired);
    num(aa.crew);
    num(aa.job?.left ?? -1);
  }
  const r = s.radar;
  if (r) {
    int(r.level);
    num(r.angle);
  }
  const fs = s.fire;
  if (fs) {
    int(fs.level);
    int(fs.crews.length);
    for (const c of fs.crews) {
      int(c.id);
      int(c.targetId);
      num(c.x);
      num(c.z);
    }
    num(fs.job?.left ?? -1);
  }
}

function core(w: World): void {
  num(w.time);
  word(w.seed);
  for (const v of w.rng.getState()) word(v >>> 0);
  const ids = w.ids;
  int(ids.aircraft);
  int(ids.flight);
  int(ids.structure);
  int(ids.airframe);
  int(ids.crew);
  int(w.winner ?? -1);
  // Dönemli işlerin sayaçları ve mermi kimlikleri (kayda yazılır: yeniden eşlemede kaçarsa hemen görünsün)
  for (const v of w.timerState()) num(v);
}

function teams(w: World): void {
  for (const t of w.teams) {
    int(t.id);
    num(t.money);
    num(t.earned);
    num(t.spent);
    num(t.reserve);
    num(t.incomeAcc);
    num(t.mineAcc);
    num(t.houseAcc);
    num(t.shopAcc);
    num(t.repairAcc);
    int(t.kills);
    int(t.flightCounter);
    bool(t.eliminated);
    num(t.lastStand ?? -1);
    bool(t.ai);
    bool(!!t.shield);
    const p = t.personnel;
    num(p.people);
    num(p.reserved);
    num(p.capacity);
    num(p.recruit);
    num(p.staff);
    const r = t.research;
    num(r.points);
    num(r.totalPoints);
    int(r.done.size);
    for (const id of r.done) code(id);
    for (const k of ['tech', 'vehicle', 'defense'] as const) {
      const sl = r.slots[k];
      code(sl.current?.id);
      num(sl.current?.progress ?? -1);
      int(sl.queue.length);
    }
    for (const [k, v] of Object.entries(t.gunStock)) {
      code(k);
      int(v ?? 0);
    }
    for (const e of t.gunLoading) {
      code(e.gun);
      num(e.full);
      int(e.empty ? 1 : 0);
    }
    int(t.intel.contacts.size);
    for (const c of t.intel.contacts.values()) {
      int(c.id);
      num(c.lastSeen);
    }
  }
}

function shots(w: World): void {
  int(w.bullets.length);
  for (const b of w.bullets) {
    vec(b.pos);
    vec(b.vel);
    num(b.life);
  }
  int(w.rockets.length);
  for (const r of w.rockets) {
    vec(r.pos);
    vec(r.vel);
  }
  int(w.missiles.length);
  for (const m of w.missiles) {
    int(m.id);
    vec(m.pos);
    vec(m.vel);
    int(m.targetId);
    num(m.burn);
  }
  for (const d of w.decoys) {
    int(d.id);
    vec(d.pos);
  }
  int(w.bombs.length);
  for (const b of w.bombs) {
    int(b.id);
    vec(b.pos);
    vec(b.vel);
  }
  const flak = w.flakShells;
  int(flak.length);
  for (const f of flak) {
    vec(f.pos);
    num(f.t);
  }
  int(w.parachutes.length);
  for (const p of w.parachutes) {
    int(p.id);
    vec(p.pos);
  }
}

function other(w: World): void {
  int(w.roads.length);
  for (const c of w.commanders) {
    const st = c.saveState();
    int(c.team);
    num(st.timer);
    num(st.raidTimer);
    num(st.capCooldown);
    num(st.defenseFund ?? 0);
    num(st.investFund ?? 0);
    num(st.forceFund ?? 0);
    num(st.ferryTimer ?? 0);
    int(st.foe ?? -1);
    code(st.stage);
    int(st.focusId ?? -1);
    num(st.massAt ?? 0);
    num(st.massStart ?? -1);
  }
  const m = w.market;
  int(m.offers.length);
  for (const o of m.offers) {
    int(o.id);
    code(o.specId);
    int(o.count);
    num(o.unitPrice);
    num(o.expires);
  }
  num(m.nextRefresh);
  int(m.nextId);
  int(w.standing.length);
  int(w.missionReports.length);
  int(w.santa.current?.id ?? -1);
  bool(w.santa.night);
}

/** Bölümler (sırası özetin parçası). */
const SECTIONS: Record<string, (w: World) => void> = {
  core,
  teams,
  aircraft: (w) => {
    int(w.aircraft.length);
    for (const a of w.aircraft) aircraft(a);
  },
  flights: (w) => {
    int(w.flights.length);
    for (const f of w.flights) flight(f);
  },
  structures: (w) => {
    int(w.structures.length);
    for (const s of w.structures) structure(s);
  },
  shots,
  other,
};

const out = (): string => (ha >>> 0).toString(16).padStart(8, '0') + (hb >>> 0).toString(16).padStart(8, '0');

function reset(): void {
  ha = 0x811c9dc5;
  hb = 0x9747b28c;
}

/** Dünyanın özeti: 16 onaltılık hane. İki istemcide aynı adımda farklıysa dünyalar ayrışmıştır. */
export function stateHash(w: World): string {
  reset();
  for (const k in SECTIONS) SECTIONS[k](w);
  return out();
}

/** Bölüm bölüm özet (ayrışma çıkınca hangi bölümde olduğunu görmek için). */
export function stateHashParts(w: World): Record<string, string> {
  const o: Record<string, string> = {};
  for (const k in SECTIONS) {
    reset();
    SECTIONS[k](w);
    o[k] = out();
  }
  return o;
}
