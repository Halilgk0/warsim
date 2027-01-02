// Jet denemesi (yalnız geliştirme sunucusunda, adreste ?jetler): her şeyi açık, yeni ABD jetleri hangarda hazır bir maç açılır; alttaki
// düğmeler kalkışı, füzeli önlemeyi, tek füze atışını ve ses hızını aşmayı hazır sahnelerle gösterir; ikinci liste jetin gerçekte
// taşıdığı füzelerden birini takar, "Füze sesi" listesi atışın üç çeşidinden birini (ya da karşılaştırmak için eski iki sesten birini;
// eski-ses/, oyuna girmez) sabitler; "Flare sesi" listesi de öyle. "Bize füze at" seçili jetimizin arkasında beliren düşmana füze
// attırır (pilot füzeyi hep görür: karşı tedbir denensin), "Flare" ve "Chaff" elle attırır. Seçili jetin taşımadığı şeyin (füze, roket,
// flare, chaff) düğmesi kapalıdır, listesinde "taşımaz" yazar. Sayfa normal haritada açılır; "Hava" listesi üssün üstüne istenen havayı
// getirir (sonra kendiliğinden değişir) ya da kış haritasına geçer. Oyunun kendisi olduğu gibi oynanır.
import { Vector3 } from 'three';
import { sound, type Sample, type SoundId } from '../audio/sound';
import type { Game } from '../game';
import type { Aircraft } from '../sim/aircraft/aircraft';
import { SPECS } from '../sim/aircraft/specs';
import { MISSILES, STORES } from '../sim/aircraft/stores';
import { releaseDecoy } from '../sim/decoys';
import { plan, sweep } from '../sim/scenarios';
import { newAirframe } from '../sim/structures/airbase';
import { groundLevel } from '../sim/terrain';
import { RICH } from '../platform';
import { settings } from '../ui/settings';
import { forceSeason } from '../ui/xmas';

const JETS = ['f1', 't2', 'f104j', 'scimitar', 'buccaneers2', 'lightningf6', 'javelin9', 'venomfb4', 'hunterf6', 'tu4', 'b29', 'yak28b', 'yak23', 'su7b', 'mig21', 'mig17', 'mig19pt', 'mig19ddr', 'g91r3', 'f104g', 'cl13', 'il28ddr', 'f84fde', 'il28', 'f104a', 'b66b', 'f8u2', 'f100d', 'a4b', 'f84f', 'f9f2'];
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function startJets(game: Game): Promise<void> {
  // Menü sahneden önce açılır: yükleme ekranının kalkması yetmez
  const ready = () => game.ready && document.getElementById('loading')!.classList.contains('hidden');
  while (!ready()) await wait(200);
  const menuWorld = game.world;
  game.modals.close();
  // Ayrıntılı modeller ve tam alev Düşük kalitede yok: bu sayfada en az Yüksek (oyuncunun ayarı kaydedilmez)
  // `&uygulama` ile masaüstü uygulamasının Ultra'sı
  // Yeni tarayıcıda harekât başında cihaza göre kalite seçimi (pickQuality) bunu geri almasın
  settings.graphics.auto = false;
  if (settings.graphics.quality === 'low' || settings.graphics.quality === 'medium' || RICH) {
    settings.graphics.quality = RICH ? 'ultra' : 'high';
    game.renderer.applyGraphics(true);
  }
  game.newCampaign('Deneme', 2, undefined, undefined, undefined, {
    money: 500_000, era: 4, build: true, research: true, produce: true, repair: true, supply: true, noCrew: true, endless: true, season: 'summer',
  }, 'us', ['su', 'de']);
  while (game.world === menuWorld || !ready()) await wait(200);
  const w = game.world;
  const site = w.structures.find((s) => s.airbase && s.team === 0)!;
  const ab = site.airbase!;
  w.run(() => {
    ab.inventory.length = 0;
    // Almanya'nın füze düğümü ABD'nin ağacında yok: Sabre Mk.6 burada da füzeli denensin
    w.teams[0].research.done.add('de_aim9b');
    w.teams[0].research.done.add('su_r3s');
    for (const id of ['uk_aim9b', 'uk_firestreak', 'uk_redtop', 'uk_sraam', 'jp_aim9b', 'jp_aim9e']) w.teams[0].research.done.add(id);
    for (const id of JETS) for (let i = 0; i < 3; i++) ab.addAirframe(newAirframe(id, i));
  });
  /** Üste bu türden en az n hazır uçak olsun: hangar doluysa öbür türlerden biri çıkar. */
  const stock = (id: string, n: number): void => {
    for (let i = 0; i < 60 && ab.inventory.filter((a) => a.specId === id && a.status === 'ready').length < n; i++) {
      if (ab.addAirframe(newAirframe(id, 0))) continue;
      const spare = ab.inventory.find((a) => a.specId !== id && a.status === 'ready');
      if (!spare) return;
      ab.removeAirframe(spare);
    }
  };

  const rig = game.renderer.rig;
  let seen = -1;
  const watch = (a: Aircraft | undefined, distance: number, side = 0.5): void => {
    if (!a) return;
    seen = a.id;
    // Seçilir: füzenin kilit alanı ve panelde uçağın bilgileri görünsün
    game.selectAircraft(a.id);
    game.follow(a.id);
    // Uygulamanın Ultra'sında kamera daha yakına gelebilir: 4K doku görünsün
    rig.distance = RICH ? distance * 0.55 : distance;
    rig.pitch = 0.16;
    const f = a.fwd;
    // Kamera uçağın arkasında, biraz yandan
    rig.yaw = Math.atan2(-f.x, -f.z) + side;
  };
  const above = (x: number, z: number, agl: number) => new Vector3(x, Math.max(groundLevel(x, z), groundLevel(site.pos.x, site.pos.z)) + agl, z);
  const burner = (id: string) => (SPECS[id].engine.abKn ? id : 'f8u2');
  const armed = (id: string) => SPECS[id].loadouts.filter((l) => l.missileCount && !l.tankFuel);
  const missiles = (id: string) => (SPECS[id].loadouts.some((l) => l.missileCount) ? id : 'f8u2');
  const isBomber = (id: string) => SPECS[id].role === 'bomber';
  /** Üssümüze en yakın düşman yapısı (bombardıman hedefi). */
  const target = () => w.structures.filter((s) => s.team > 0 && s.active && s.kind !== 'aa').sort((a, b) => a.pos.distanceTo(site.pos) - b.pos.distanceTo(site.pos))[0];
  let pick = JETS[0];
  // Seçili jetin taşıdığı füzeler (listeden); taşımayanda füze düğmeleri kapalı; roketi, flare'i ya da chaff'ı yoksa onların düğmeleri de
  const loads = document.createElement('select');
  let guided: HTMLButtonElement[] = [];
  let salvo: HTMLButtonElement | null = null;
  let dropFlare: HTMLButtonElement | null = null;
  let dropChaff: HTMLButtonElement | null = null;
  const able = (b: HTMLButtonElement | null, ok: boolean): void => { if (b) Object.assign(b, { disabled: !ok }).style.opacity = ok ? '' : '.4'; };
  const rocketLoad = (id: string) => SPECS[id].loadouts.find((l) => l.rocketCount > 0);
  // Flare sesi: 2026-12-27'de kullanıcının iki kaydına göre yeniden yapılan çeşitler (üçten kullanıcının seçtiği ikisi, 1 ve 3), yanında eskisi
  const flares = document.createElement('select');
  const FLARE_SOUNDS = [['Flare sesi: karışık (1 ve 3)', ''], ['Flare sesi 1', 'flare1'], ['Flare sesi 3', 'flare3'], ['Flare sesi: eski', 'flareEski']];
  let flareSnd = '';
  const fillLoads = () => {
    const none = missiles(pick) !== pick;
    for (const b of guided) able(b, !none);
    // Buccaneer füzesini yalnız savunma için taşır, önlemeye çıkmaz
    if (!SPECS[pick].airDuty) able(guided[0], false);
    able(salvo, !!rocketLoad(pick));
    const box = SPECS[pick].decoys;
    able(dropFlare, !!box?.flares);
    able(dropChaff, !!box?.chaff);
    flares.disabled = !box?.flares;
    flares.replaceChildren(...(box?.flares ? FLARE_SOUNDS.map(([text, id]) => new Option(text, id, false, id === flareSnd))
      : [new Option(box?.chaff ? 'flare taşımaz' : 'flare ve chaff taşımaz', '')]));
    loads.disabled = none;
    if (none) {
      loads.replaceChildren(new Option('füze taşımaz', ''));
      return;
    }
    const spec = SPECS[missiles(pick)];
    loads.replaceChildren(...(armed(spec.id).length ? armed(spec.id) : spec.loadouts.filter((l) => l.missileCount)).map((l) => new Option(l.name, l.id)));
  };

  /** Kalkışta listede seçili yük takılı (yalnız füze taşıyan jette); öbüründe görevin kendi yükü. */
  const chosen = () => (missiles(pick) === pick && loads.value ? { loadoutId: loads.value } : {});

  const box = document.createElement('div');
  // Açık pencerenin (yük, hangar, araştırma) üstünü kapatmasın (CSS :has ile kare başına 2–3 ms stil hesabı ekliyordu)
  setInterval(() => { box.style.visibility = document.querySelector('.pl-pop, .modal:not(.hidden)') ? 'hidden' : ''; }, 250);
  box.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:58px;z-index:900;display:flex;flex-wrap:wrap;gap:6px;align-items:center;'
    + 'justify-content:center;padding:7px 10px;background:rgba(34,38,40,.9);color:#e8ece8;font:13px Nunito,sans-serif;border-radius:4px 14px 4px 14px';
  const css = 'min-height:32px;padding:0 11px;border:0;border-radius:4px 10px 4px 10px;background:#4a5552;color:#fff;font:inherit;cursor:pointer';
  const sel = document.createElement('select');
  sel.style.cssText = css;
  sel.append(...JETS.map((id) => new Option(SPECS[id].abbr, id)));
  sel.onchange = () => { pick = sel.value; fillLoads(); sel.blur(); };
  loads.style.cssText = css;
  loads.onchange = () => { shooter = -1; loads.blur(); };
  fillLoads();
  const button = (text: string, fn: (b: HTMLButtonElement) => void) => {
    const b = document.createElement('button');
    b.style.cssText = css;
    b.textContent = text;
    b.onclick = () => { fn(b); b.blur(); };
    return b;
  };
  // Füzeli önleme sahnesi: dört Il-28'in arkasında (radar güdümlü yükte karşısında, 14 km ötede) iki füzeli jet; ilkini kamera izler
  let shooter = -1;
  const intercept = (): Aircraft => {
    const id = missiles(pick);
    const at = above(site.pos.x, site.pos.z, 5200);
    const h = 90;
    const radar = SPECS[id].loadouts.find((l) => l.id === loads.value)?.place.some((p) => STORES[p.store]?.missile?.seeker === 'sarh') ?? false;
    const made = w.run(() => {
      const far = radar ? 9500 : 1500;
      w.spawnAirborneFlight(1, 'il28', 4, new Vector3(at.x + far, at.y + (radar ? 500 : 0), at.z), radar ? 270 : h, plan('sweep', 'il28', sweep(new Vector3(at.x + (radar ? -60000 : 60000), at.y + (radar ? 500 : 0), at.z), at.y, 9000)), null);
      return w.spawnAirborneFlight(0, id, 2, new Vector3(at.x - 4500, at.y - 100, at.z), h, { ...plan('sweep', id, sweep(at, at.y, 14000)), loadoutId: loads.value }, ab);
    });
    shooter = made.members[0].id;
    watch(made.members[0], 46, 0.3);
    return made.members[0];
  };
  /** Beklemeden tek atış (ses denemesi): en yakın düşmana, kilit aranmaz; raylar boşsa dolar. */
  const fire = async (): Promise<void> => {
    let a = w.aircraft.find((x) => x.id === shooter && x.status === 'flying');
    if (!a) {
      a = intercept();
      await wait(2500);
    }
    const jet = a;
    const foes = w.aircraft.filter((x) => x.team !== 0 && x.status === 'flying').sort((x, y) => x.pos.distanceTo(jet.pos) - y.pos.distanceTo(jet.pos));
    if (!foes.length) return;
    w.run(() => {
      if (!jet.missileCount) for (const s of jet.stores.slots) if (s.store.kind === 'missile') s.n = s.n0;
      (w as unknown as { fireMissile(ac: Aircraft, target: number): void }).fireMissile(jet, foes[0].id);
    });
  };
  /** İzlenen uçağımız, seçili türdense; yoksa bu türden düz uçan yeni bir uçak. */
  const flown = () => w.aircraft.find((x) => x.id === seen && x.status === 'flying' && !x.onGround && x.spec.id === pick);
  const ours = (): Aircraft => {
    const a = flown() ?? fresh();
    // Sayfanın takımı ABD: Buccaneer'ın ve F-104G'nin atıcı araştırması (uk_ale40, de_ale40) burada etkisiz, kutular elle takılır
    if (a.spec.decoys && !a.mods.decoys) {
      (a as { mods: Aircraft['mods'] }).mods = { ...a.mods, decoys: true };
      w.run(() => a.fillDecoys());
    }
    return a;
  };
  const fresh = (): Aircraft => {
    const at = above(site.pos.x, site.pos.z, 4200);
    const made = w.run(() => w.spawnAirborneFlight(0, pick, 1, at, 90, plan('sweep', pick, sweep(new Vector3(at.x + 60000, at.y, at.z), at.y, 9000)), ab));
    // Kamera önden, biraz yandan geriye bakar: atılanlar uçağın arkasında dizilir, panelin altına kaçmaz
    watch(made.members[0], 52, 2.82);
    return made.members[0];
  };
  /** Düşman füzesi: listede radar güdümlü seçiliyse AIM-9C'li Crusader, yoksa AIM-9B'li F-100D tam arkamızda belirir ve hemen atar. */
  const shootUs = async (): Promise<void> => {
    const fresh = !flown();
    const a = ours();
    if (fresh) await wait(1800);
    // Kamera önden geriye bakar: arkadan gelen füze, atılan flare ve füzenin sapışı aynı karede
    rig.yaw = Math.atan2(-a.fwd.x, -a.fwd.z) + 2.92;
    rig.distance = 85;
    rig.pitch = 0.1;
    const radar = SPECS.f8u2.loadouts.find((l) => l.id === loads.value)?.place.some((p) => STORES[p.store]?.missile?.seeker === 'sarh') ?? false;
    const foeId = radar ? 'f8u2' : 'f100d';
    const foe = w.run(() => {
      const f = a.fwd;
      const from = a.pos.clone().addScaledVector(f, -1500);
      from.y = Math.max(from.y + 30, groundLevel(from.x, from.z) + 300);
      const fl = w.spawnAirborneFlight(1, foeId, 1, from, (Math.atan2(f.x, -f.z) * 180) / Math.PI, { ...plan('sweep', foeId, sweep(a.pos.clone(), a.pos.y, 9000)), loadoutId: radar ? 'aim9dc' : 'aim9' }, null);
      const b = fl.members[0];
      b.speed = a.speed + 30;
      if (radar) b.brain.fireWith = MISSILES.aim9c;
      (w as unknown as { fireMissile(ac: Aircraft, target: number): void }).fireMissile(b, a.id);
      const m = w.missiles[w.missiles.length - 1];
      if (m?.targetId === a.id) Object.assign(a.brain.ir, { threat: m.id, seenAt: w.time, react: 0.6 });
      return b;
    });
    // Atan gider: sonraki deneme de temiz başlasın
    setTimeout(() => w.run(() => { if (foe.status === 'flying') foe.status = 'recovered'; }), 9000);
  };
  const drop = async (flare: boolean): Promise<void> => {
    const a = ours();
    // Chaff göğün önünde seçilir: kamera biraz alttan bakar
    if (!flare) rig.pitch = -0.06;
    for (let i = 0; i < 4; i++) {
      w.run(() => releaseDecoy(w, a, flare));
      await wait(450 / slow);
    }
  };
  // Füze sesinin çeşitleri: listeden biri sabitlenir, yoksa oyundaki gibi rastgele
  let shot = '';
  const any = sound.sample.bind(sound);
  const inner = sound as unknown as { samples: Map<string, Sample>; ctx: AudioContext | null; prepare(b: AudioBuffer, m: { len: number; loop: boolean }): Sample };
  const bank = inner.samples;
  // Önceki iki ses, yan yana dinlemek için: seçilince iner
  const OLD: Record<string, string> = {
    eski2: new URL('./eski-ses/fuze-ikinci.mp3', import.meta.url).href,
    eski1: new URL('./eski-ses/fuze-ilk.mp3', import.meta.url).href,
    flareEski: new URL('./eski-ses/flare-eski.mp3', import.meta.url).href,
  };
  const loadOld = async (id: string): Promise<void> => {
    if (!OLD[id] || bank.has(id) || !inner.ctx) return;
    const b = await inner.ctx.decodeAudioData(await (await fetch(OLD[id])).arrayBuffer());
    bank.set(id, inner.prepare(b, { len: b.duration, loop: false }));
  };
  sound.sample = (id: SoundId) => (id === 'missile' && shot && bank.get(shot)) || (id === 'flare' && flareSnd && bank.get(flareSnd)) || any(id);
  const shots = document.createElement('select');
  shots.style.cssText = css;
  shots.append(new Option('Füze sesi: karışık', ''), new Option('Füze sesi 1: dengeli', 'missile1'), new Option('Füze sesi 2: kısa, sert', 'missile2'), new Option('Füze sesi 3: uzun, gürleyen', 'missile3'),
    new Option('Füze sesi: eski, ikinci', 'eski2'), new Option('Füze sesi: eski, ilk', 'eski1'));
  shots.onchange = () => { shot = shots.value; void loadOld(shot); shots.blur(); };
  flares.style.cssText = css;
  flares.onchange = () => { flareSnd = flares.value; void loadOld(flareSnd); flares.blur(); };
  // Hava: değer weather.ts'in hava değeri; kendiliğinden: harekâtın kendi havası
  const sky = document.createElement('select');
  sky.style.cssText = css;
  sky.append(new Option('Hava: kendiliğinden', ''), new Option('Hava: açık', '0.3'), new Option('Hava: parçalı bulutlu', '0.5'), new Option('Hava: kapalı, yağmursuz', '0.57'),
    new Option('Hava: ince yağmur', '0.66'), new Option('Hava: normal yağmur', '0.705'), new Option('Hava: sağanak', '0.8'), new Option('Kış haritası', 'kar'));
  sky.onchange = () => {
    const season = sky.value === 'kar' ? 'winter' : 'summer';
    w.rules = Object.assign(w.rules ?? {}, { season });
    forceSeason(season);
    game.renderer.bringRain(sky.value && sky.value !== 'kar' ? +sky.value : null);
    sky.blur();
  };
  let night = false;
  let slow = 1;
  const strike = (rockets: boolean): void => {
    const load = isBomber(pick) ? undefined : SPECS[pick].loadouts.find((l) => (rockets ? l.rocketCount > 0 && !l.bombCount : l.bombCount > 0 && !l.rocketCount));
    const id = isBomber(pick) || load ? pick : 'b66b';
    const foe = target();
    const home = site.pos.clone().sub(foe.pos).setY(0).normalize();
    const from = foe.pos.clone().addScaledVector(home, 14000);
    from.y = groundLevel(foe.pos.x, foe.pos.z) + (load ? 3000 : 5000);
    const made = w.run(() => {
      const fl = w.spawnAirborneFlight(0, id, 4, from, (Math.atan2(-home.x, home.z) * 180) / Math.PI, { ...plan(load ? 'attack' : 'levelBomb', id, { targetStructureId: foe.id, targetPos: foe.pos.clone(), altitude: from.y }), ...(load ? { loadoutId: load.id } : {}) }, ab);
      fl.routeIndex = fl.route.length;
      fl.setPhase('action', w);
      return fl;
    });
    watch(made.members[0], 58, 0.6);
    rig.pitch = -0.05;
  };
  box.append(
    sel,
    loads,
    button('Kalkış', () => {
      const before = new Set(w.aircraft.map((a) => a.id));
      w.run(() => {
        stock(pick, 2);
        const far = ab.runwayPoint(0, 0).sub(ab.takeoffStart(0)).setY(0).normalize().multiplyScalar(30000).add(site.pos);
        const foe = target();
        const p = isBomber(pick) ? plan('levelBomb', pick, { targetStructureId: foe.id, targetPos: foe.pos.clone(), altitude: 7000 })
          : plan('cap', pick, { targetPos: far, altitude: groundLevel(far.x, far.z) + 5000, patrolRadius: 3000, stationTime: 300 });
        // Kalkışın kendisi: taksisiz, pist başından
        w.taxi = false;
        w.launchPackage(ab, p, [{ specId: pick, count: 2, ...chosen() }]);
        w.taxi = true;
      });
      const look = setInterval(() => {
        const a = w.aircraft.find((x) => !before.has(x.id) && x.team === 0 && x.spec.id === pick);
        if (!a) return;
        clearInterval(look);
        watch(a, 42, 0.35);
      }, 200);
    }),
    // Sekiz uçak apronda motorunu çalıştırır, taksi yolundan piste gelir ve sırayla kalkar; kamera üsse bakar
    button('Park yerinden kalkış', () => {
      w.run(() => {
        stock(pick, 8);
        const far = ab.runwayPoint(0, 0).sub(ab.takeoffStart(0)).setY(0).normalize().multiplyScalar(30000).add(site.pos);
        w.taxi = true;
        w.launchPackage(ab, plan('cap', pick, { targetPos: far, altitude: groundLevel(far.x, far.z) + 5000, patrolRadius: 3000, stationTime: 300 }), [{ specId: pick, count: 8, ...chosen() }]);
      });
      rig.release();
      rig.flyTo(ab.runwayPoint(0, 200), 420);
    }),
    ...(guided = [button('Füzeyle önleme', () => void intercept()), button('Füze ateşle', () => void fire())]),
    shots,
    flares,
    button('Bize füze at', () => void shootUs()),
    (dropFlare = button('Flare', () => void drop(true))),
    (dropChaff = button('Chaff', () => void drop(false))),
    // Dört uçaklık kol hedefe 14 km kala bomba koşusunda: bölme kapakları açılır, bombalar ~20 sn sonra bırakılır. Avcı-bombardıman
    // seçiliyse kendi bombalarıyla dalar; bomba taşımayan jette B-66B
    button('Bombala', () => strike(false)),
    (salvo = button('Roket at', () => strike(true))),
    button('Ses hızını aş', () => {
      const id = burner(pick);
      const at = above(site.pos.x - 6000, site.pos.z, 700);
      const made = w.run(() => w.spawnAirborneFlight(0, id, 1, at, 90, plan('cap', id, {
        targetPos: new Vector3(at.x + 60000, at.y, at.z), altitude: at.y, speed: 'max', patrolRadius: 4000, stationTime: 300,
      }), ab));
      const a = made.members[0];
      a.speed = 300;
      // Yalnız bu denemede: pilotun yakıt kararına bakılmadan yanık tutulur
      Object.defineProperty(a.burner, 'on', { get: () => true, set: () => {}, configurable: true });
      watch(a, 40, 1.1);
    }),
    sky,
    button('Gece', (b) => {
      night = !night;
      w.rules = Object.assign(w.rules ?? {}, { clock: { start: night ? 21.5 : 15, rate: 0 } });
      b.textContent = night ? 'Gündüz' : 'Gece';
    }),
    button('Ağır çekim', (b) => {
      slow = slow === 1 ? 0.25 : 1;
      b.textContent = slow === 1 ? 'Ağır çekim' : 'Normal hız';
    }),
  );
  fillLoads();
  document.body.append(box);
  const auto = game.autoFast.update.bind(game.autoFast);
  // Boş yolda kendiliğinden 2× bu sayfada kapalı: alevler, flare'ler ve sesler gerçek hızında görülsün
  game.autoFast.update = (w, team, chosen, real) => (slow === 1 ? auto(w, team, chosen, real, false) : slow);
}
