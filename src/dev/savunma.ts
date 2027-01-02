// Hava savunma denemesi (yalnız geliştirme sunucusunda, adreste ?savunma ya da ?savunma=de): her şeyi açık bir maçta fabrikanın yanındaki dört
// yuvalı bataryaya listeden seçilen araçlar takılır; "Akın gönder" düşman uçaklarını fabrikaya saldırtır. Araçların ve uçakların davranışı oyunun
// kendisidir: arama radarı, hedef seçimi, kısa diziler, tek tek atılan füze, boşalan rampanın dolması, kaçış ve flare. Uçaklar yaklaşana dek zaman
// kendiliğinden 4× akar. Soldaki panelde bataryanın mühimmatı görünür; üretim, araştırma ve hangar da bu maçta açıktır.
import { Vector3 } from 'three';
import type { Game } from '../game';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { SPECS } from '../sim/aircraft/specs';
import type { FlightGroup } from '../sim/ai/flightGroup';
import type { MissionType } from '../sim/ai/missions';
import type { Missile } from '../sim/missiles';
import { plan } from '../sim/scenarios';
import { AASite } from '../sim/structures/airDefense';
import { AA_WEAPONS, type AAWeaponId } from '../sim/structures/aaWeapons';
import type { Structure } from '../sim/structures/structure';
import { groundLevel } from '../sim/terrain';
import { settings } from '../ui/settings';

const SETS: Record<'us' | 'de', [string, AAWeaponId[]][]> = {
  us: [
    ['2 XM246 + 2 Chaparral', ['xm246', 'chaparral', 'xm246', 'chaparral']],
    ['4 XM246', ['xm246', 'xm246', 'xm246', 'xm246']],
    ['2 Chaparral', ['chaparral', 'chaparral']],
    ['Eskiler: 2 M163 + 2 M42A1', ['m163', 'm42', 'm163', 'm42']],
  ],
  de: [
    ['2 Gepard + 2 Strela-10M', ['gepard', 'strela10', 'gepard', 'strela10']],
    ['4 Gepard', ['gepard', 'gepard', 'gepard', 'gepard']],
    ['2 Strela-10M', ['strela10', 'strela10']],
    ['Eskiler: 2 Kugelblitz + 2 Ostwind II', ['kugelblitz', 'ostwind2', 'kugelblitz', 'ostwind2']],
  ],
};
interface Raid { text: string; spec: string; n: number; type: MissionType; alt: number; low?: boolean; km: number }
const RAIDS: Raid[] = [
  { text: '4 A-4B, alçaktan', spec: 'a4b', n: 4, type: 'attack', alt: 150, low: true, km: 21 },
  { text: '4 F-84G, alçaktan', spec: 'f84g', n: 4, type: 'attack', alt: 150, low: true, km: 21 },
  { text: '4 F-104G, flare’li, alçaktan', spec: 'f104g', n: 4, type: 'attack', alt: 150, low: true, km: 24 },
  { text: '8 Il-2, alçaktan', spec: 'il2m3', n: 8, type: 'attack', alt: 110, low: true, km: 12 },
  { text: '4 Ju 87, pike', spec: 'ju87b', n: 4, type: 'diveBomb', alt: 3600, km: 13 },
  { text: '4 Canberra, 8 km yüksekten', spec: 'canberra', n: 4, type: 'levelBomb', alt: 8000, km: 26 },
];
/** Uçaklar bu kadar yaklaşınca zaman gerçek hızına döner (m). */
const NEAR = 7500;
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function startDefence(game: Game): Promise<void> {
  const ready = () => game.ready && document.getElementById('loading')!.classList.contains('hidden');
  while (!ready()) await wait(200);
  const nation = new URLSearchParams(location.search).get('savunma') === 'de' ? 'de' : 'us';
  const menuWorld = game.world;
  game.modals.close();
  // Ayrıntılı modeller Düşük kalitede yok: bu sayfada en az Yüksek (oyuncunun ayarı kaydedilmez)
  settings.graphics.auto = false;
  if (settings.graphics.quality === 'low' || settings.graphics.quality === 'medium') {
    settings.graphics.quality = 'high';
    game.renderer.applyGraphics(true);
  }
  game.newCampaign('Deneme', 1, undefined, undefined, undefined, {
    money: 500_000, era: 4, build: true, research: true, produce: true, repair: true, supply: true, noCrew: true, endless: true, season: 'summer',
  }, nation, ['su']);
  while (game.world === menuWorld || !ready()) await wait(200);
  const w = game.world;
  const team = game.playerTeam;
  const factory = w.structures.find((s) => s.factory && s.team === team) ?? w.structures.find((s) => s.airbase && s.team === team)!;
  const foe = w.structures.find((s) => s.airbase && s.team !== team)!;
  // Akın düşman üssünün yönünden gelir; batarya fabrikanın o yanında durur
  const dir = foe.pos.clone().sub(factory.pos).setY(0).normalize();
  let site: Structure;
  let set = SETS[nation][0][1];

  /** Bataryayı seçili araçlarla, dolu mühimmatla (yeniden) kurar. */
  const build = (): void => w.run(() => {
    const old = w.structures.indexOf(site);
    const at = old >= 0 ? site.pos.clone() : spot();
    if (old >= 0) w.structures.splice(old, 1);
    site = w.addStructure(team, 'aa', 'Deneme bataryası', at.x, at.z, 0);
    const aa = site.aa!;
    aa.level = 3;
    aa.mounts.length = 0;
    set.forEach((id, i) => {
      aa.addMount(id, i);
      aa.mounts[i].install = 0;
    });
  });
  /** Fabrikanın yanında, oyunun kurallarına göre batarya kurulabilen en yakın yer. */
  const spot = (): Vector3 => {
    for (let r = 420; r < 2400; r += 60) {
      for (const turn of [0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.7, -1.7, 2.6]) {
        const p = dir.clone().applyAxisAngle(new Vector3(0, 1, 0), turn).multiplyScalar(r).add(factory.pos);
        if (w.checkPlacement(team, 'aa', p.x, p.z, 0, null, true).ok) return p;
      }
    }
    return dir.clone().multiplyScalar(900).add(factory.pos);
  };

  const rig = game.renderer.rig;
  const from = Math.atan2(-dir.x, -dir.z);
  let at = 0;
  /** Sıradaki araca yakından, akının geldiği yöne doğru bakar. */
  const look = (i = at): void => {
    const aa = site.aa!;
    at = ((i % aa.mounts.length) + aa.mounts.length) % aa.mounts.length;
    const p = AASite.gunPoint(site, aa.mounts[at].pit, new Vector3());
    rig.release();
    rig.target.set(p.x, site.pos.y + 2.5, p.z);
    rig.distance = 24;
    rig.pitch = 0.15;
    rig.yaw = from + 0.55;
  };
  const above = (): void => {
    rig.release();
    rig.target.copy(site.pos);
    rig.distance = 110;
    rig.pitch = 0.5;
    rig.yaw = from + 0.3;
  };

  // Akın: sonuncusu izlenir, öncekilerin uçakları dönüşte kalır
  let raid: Raid | null = null;
  let flight: FlightGroup | null = null;
  const seen = new Set<number>();
  let fired = 0;
  let rounds0 = 0;
  const live = (): Aircraft[] => (flight ? flight.members.filter((a) => a.status === 'flying') : []);
  const nearest = (): Aircraft | undefined => live().sort((a, b) => a.pos.distanceTo(site.pos) - b.pos.distanceTo(site.pos))[0];
  const target = (): Structure => (factory.destroyed ? w.structures.find((s) => s.team === team && !s.destroyed && s.kind !== 'aa') ?? site : factory);
  const send = (r: Raid): void => {
    if (!w.structures.includes(site) || site.destroyed) {
      build();
      look();
    }
    const t = target();
    const start = t.pos.clone().addScaledVector(dir, r.km * 1000);
    const g = groundLevel(t.pos.x, t.pos.z);
    start.y = r.low ? groundLevel(start.x, start.z) + 260 : g + r.alt;
    const edit = r.low ? { targetStructureId: t.id, lowLevel: true, agl: r.alt, passes: 2 } : { targetStructureId: t.id, targetPos: t.pos.clone(), altitude: g + r.alt };
    flight = w.run(() => {
      const fl = w.spawnAirborneFlight(foe.team, r.spec, r.n, start, (Math.atan2(-dir.x, dir.z) * 180) / Math.PI, plan(r.type, r.spec, edit), foe.airbase!);
      // Flare kutusu düşmanın araştırmasına bağlı: bu sayfada dolu gelir
      for (const a of fl.members) {
        if (!a.spec.decoys || a.mods.decoys) continue;
        (a as { mods: Aircraft['mods'] }).mods = { ...a.mods, decoys: true };
        a.fillDecoys();
      }
      return fl;
    });
    raid = r;
    fired = 0;
    rounds0 = site.aa!.shotsFired;
    for (const m of w.missiles) seen.add(m.id);
    game.selectStructure(site.id);
  };

  // Bizim attığımız füzenin peşinden gider, füze bitince araca döner
  let chase = false;
  const ride = (m: Missile): void => {
    const last = m.pos.clone();
    let end = 0;
    rig.release();
    rig.distance = 40;
    rig.pitch = 0.1;
    rig.yaw = Math.atan2(-m.axis.x, -m.axis.z) + 0.3;
    rig.followFn = () => {
      if (w.missiles.includes(m)) last.copy(m.pos);
      else if (!end) end = performance.now() + 1800;
      else if (performance.now() > end) {
        setTimeout(() => look(), 0);
        return null;
      }
      return last;
    };
  };

  const css = 'min-height:32px;padding:0 11px;border:0;border-radius:4px 10px 4px 10px;background:#4a5552;color:#fff;font:inherit;cursor:pointer';
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:58px;z-index:900;display:flex;flex-wrap:wrap;gap:6px;align-items:center;'
    + 'justify-content:center;max-width:min(980px,96vw);padding:7px 10px;background:rgba(34,38,40,.9);color:#e8ece8;font:13px Nunito,sans-serif;border-radius:4px 14px 4px 14px';
  const button = (text: string, fn: (b: HTMLButtonElement) => void) => {
    const b = document.createElement('button');
    b.style.cssText = css;
    b.textContent = text;
    b.onclick = () => { fn(b); b.blur(); };
    return b;
  };
  const list = (options: string[], fn: (i: number) => void) => {
    const s = document.createElement('select');
    s.style.cssText = css;
    s.append(...options.map((t, i) => new Option(t, String(i))));
    s.onchange = () => { fn(+s.value); s.blur(); };
    return s;
  };
  let pick = RAIDS[0];
  let slow = 1;
  let night = false;
  // Güneş kameranın arkasında kalır (akın doğudan geliyorsa öğleden sonra, batıdan geliyorsa sabah) ve gök açıktır
  const day = dir.x > 0 ? 15.5 : 9;
  const hour = (): void => { w.rules = Object.assign(w.rules ?? {}, { clock: { start: night ? 21.5 : day, rate: 0 } }); };
  hour();
  game.renderer.bringRain(0.3);
  const note = document.createElement('div');
  note.style.cssText = 'flex-basis:100%;text-align:center;min-height:17px';
  const go = button('Akın gönder', () => send(pick));
  go.style.background = '#3f7d5c';
  box.append(
    note,
    list(SETS[nation].map(([t]) => t), (i) => {
      set = SETS[nation][i][1];
      build();
      look(0);
      game.selectStructure(site.id);
    }),
    list(RAIDS.map((r) => r.text), (i) => { pick = RAIDS[i]; }),
    go,
    button('Sonraki araç', () => look(at + 1)),
    button('Yukarıdan', above),
    button('Uçakları izle', () => {
      const a = nearest();
      if (!a) return;
      game.follow(a.id);
      rig.distance = 70;
      rig.pitch = 0.14;
    }),
    button('Füzeyi izle: kapalı', (b) => {
      chase = !chase;
      b.textContent = `Füzeyi izle: ${chase ? 'açık' : 'kapalı'}`;
    }),
    button('Mühimmatı doldur', () => w.run(() => {
      for (const m of site.aa!.mounts) AASite.setLoad(m, 0, false);
    })),
    button('Ağır çekim', (b) => {
      slow = slow === 1 ? 0.25 : 1;
      b.textContent = slow === 1 ? 'Ağır çekim' : 'Normal hız';
    }),
    button('Gece', (b) => {
      night = !night;
      hour();
      b.textContent = night ? 'Gündüz' : 'Gece';
    }),
    button(nation === 'us' ? 'Almanya’nın araçları' : 'ABD’nin araçları', () => { location.search = nation === 'us' ? '?savunma=de' : '?savunma'; }),
  );
  // Açık pencerenin (hangar, üretim, araştırma) üstünü kapatmasın
  setInterval(() => { box.style.visibility = document.querySelector('.pl-pop, .modal:not(.hidden)') ? 'hidden' : ''; }, 250);
  setInterval(() => {
    for (const m of w.missiles) {
      if (m.ownerId !== -site.id || seen.has(m.id)) continue;
      seen.add(m.id);
      fired++;
      if (chase) ride(m);
    }
    if (!flight || !raid) {
      note.textContent = 'Araçlar hazır. Akını seçip gönder; soldaki panelde mühimmat görünür.';
      return;
    }
    const near = nearest();
    const guns = site.aa!.mounts.some((m) => !AA_WEAPONS[m.weapon].missile);
    const shots = [fired ? `${fired} füze` : '', guns ? `${Math.max(0, site.aa!.shotsFired - rounds0 - fired)} mermi` : ''].filter(Boolean).join(', ');
    const lost = flight.stats.losses;
    note.textContent = `${raid.n} ${SPECS[raid.spec].abbr}: ${lost} düştü${near ? ` · en yakını ${(near.pos.distanceTo(site.pos) / 1000).toFixed(1).replace('.', ',')} km` : ' · akın bitti'}${shots ? ` · ${shots} atıldı` : ''}`;
  }, 200);

  build();
  look(0);
  game.selectStructure(site!.id);
  document.body.append(box);
  // Hız: oyuncunun seçtiği; akın uzaktayken 4×, ağır çekimde dörtte bir (boş yolda kendiliğinden 2× bu sayfada kapalı)
  game.autoFast.update = (_w, _team, chosen) => {
    if (!chosen) return 0;
    if (slow < 1) return slow;
    const a = nearest();
    return a && a.pos.distanceTo(site.pos) > NEAR && !w.missiles.length && flight!.phase !== 'rtb' ? 4 : chosen;
  };
}
