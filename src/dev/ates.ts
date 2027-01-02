// Ateş alanı (yalnız geliştirme sunucusunda, adreste ?ates): bir bataryanın dört topu durmadan ateş eder; seçilen top, gece ya da
// gündüz ve ağır çekim düğmelerle değişir. Namlu alevi, iz mermisi ve geri tepme gerçek yoldan çizilir (yalnız hedef yok).
import { Vector3 } from 'three';
import type { Game } from '../game';
import { settings } from '../ui/settings';
import { AASite } from '../sim/structures/airDefense';
import { AA_WEAPONS, AA_WEAPON_ORDER, flightTime, shellDrag, vehicleFloor, type AAWeaponId } from '../sim/structures/aaWeapons';

const MIX: AAWeaponId[] = ['aa88', 'aa20q', 'aa85', 'aa40'];
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function startRange(game: Game): Promise<void> {
  const ready = () => game.ready && document.getElementById('loading')!.classList.contains('hidden');
  while (!ready()) await wait(200);
  const menuWorld = game.world;
  game.loadScenario('attack_aa');
  while (game.world === menuWorld || !ready()) await wait(200);
  const w = game.world;
  game.modals.close();
  // Hedef ve başka savaş yok: yalnız toplar
  w.aircraft.length = 0;
  w.flights.length = 0;
  document.body.classList.add('hud-off');
  // Ayrıntılı modeller Düşük kalitede yok: bu sayfada en az Yüksek (oyuncunun ayarı kaydedilmez)
  if (settings.graphics.quality === 'low' || settings.graphics.quality === 'medium') {
    settings.graphics.quality = 'high';
    game.renderer.applyGraphics(true);
  }
  const site = w.structures.filter((s) => s.aa && s.team === 1).sort((a, b) => b.aa!.mounts.length - a.aa!.mounts.length)[0];
  const aa = site.aa!;
  const state = { pick: 'mix' as 'mix' | AAWeaponId, slow: 1, el: 32, t: 0 };
  const base = aa.mounts.map((m) => AASite.hullYaw(m.pit) + Math.PI);
  const set = () => aa.mounts.forEach((m, i) => {
    m.weapon = state.pick === 'mix' ? MIX[i % MIX.length] : state.pick;
    m.rounds = AA_WEAPONS[m.weapon].mag;
    m.cooldown = 0.4 + i * 0.5;
    m.install = 0;
  });
  set();

  const gun = new Vector3();
  const dir = new Vector3();
  aa.update = (world, s, dt) => {
    state.t += dt;
    aa.mounts.forEach((m, i) => {
      const d = AA_WEAPONS[m.weapon];
      // Namlu yavaşça gezinir; araçta ölü bölgenin üstünde kalır
      m.yaw = base[i] + Math.sin(state.t * 0.22 + i) * 0.35;
      m.pitch = Math.max((state.el * Math.PI) / 180 + Math.sin(state.t * 0.3 + i * 2) * 0.12, vehicleFloor(m.weapon, AASite.vehicleAz(m.yaw, m.pit)) + 0.05);
      // Füze hedefsiz atılmaz: füzeli araç yalnız gezinir
      if (d.missile) return;
      // Ağır topta gerçek aralık 3–5 sn: burada en çok 2 sn, ağır çekimde 0,6 (yoksa bir atış için yarım dakika beklenir)
      const gap = Math.min(1 / d.rate, state.slow < 1 ? 0.6 : 2);
      m.cooldown = Math.min(m.cooldown - dt, Math.max(gap, 2 * state.slow));
      while (m.cooldown <= 0) {
        m.cooldown += gap;
        if (d.mag && --m.rounds < 0) {
          m.rounds = d.mag;
          m.cooldown = Math.min(d.reload, 2);
          break;
        }
        m.lastFire = world.time;
        m.shots++;
        const cp = Math.cos(m.pitch);
        const [ox, oz] = AASite.mountOffset(m.pit);
        dir.set(Math.sin(m.yaw) * cp, Math.sin(m.pitch), -Math.cos(m.yaw) * cp);
        gun.set(s.pos.x + ox, s.pos.y + 2, s.pos.z + oz);
        if (d.kind === 'flak') {
          const r = Math.min(d.range * 0.6, d.ceiling * 0.8);
          world.scheduleFlak(gun.clone().addScaledVector(dir, r), flightTime(d, r), s.team, 0, d.burstRadius, s.name, s.id);
        } else {
          world.spawnShot({
            pos: gun.clone(), vel: dir.clone().multiplyScalar(d.muzzleVel), life: flightTime(d, d.range), drag: shellDrag(d), team: s.team, ownerId: -s.id,
            damage: 0, caliber: d.caliber, burstRadius: d.burstRadius, proximity: false, tracer: true, sourceName: s.name, mount: i, shot: m.shots, born: world.time,
          });
        }
      }
    });
  };

  // Kamera ilk topun yanında; fareyle serbestçe gezilir (tekerlek oyundaki gibi en yakın 30 m'ye iner)
  let close = true;
  const look = () => {
    const [ox, oz] = AASite.mountOffset(aa.mounts[0].pit);
    const r = game.renderer.rig;
    r.followFn = null;
    r.target.set(site.pos.x + ox, site.pos.y + 2, site.pos.z + oz);
    r.distance = close ? (AA_WEAPONS[aa.mounts[0].weapon].medium ? 15 : 9) : 60;
    r.pitch = close ? 0.16 : 0.4;
    r.yaw = base[0] + Math.PI / 2 + 2;
  };
  look();

  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:9999;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 12px;'
    + 'background:rgba(34,38,40,.9);color:#e8ece8;font:14px Nunito,sans-serif;border-radius:4px 14px 4px 14px';
  const css = 'min-height:34px;padding:0 12px;border:0;border-radius:4px 10px 4px 10px;background:#4a5552;color:#fff;font:inherit;cursor:pointer';
  const sel = document.createElement('select');
  sel.style.cssText = css;
  sel.append(new Option('Karışık (4 top)', 'mix'), ...AA_WEAPON_ORDER.map((id) => new Option(AA_WEAPONS[id].name, id)));
  sel.onchange = () => {
    state.pick = sel.value as AAWeaponId;
    set();
    look();
  };
  const button = (text: string, fn: (b: HTMLButtonElement) => void) => {
    const b = document.createElement('button');
    b.style.cssText = css;
    b.textContent = text;
    b.onclick = () => { fn(b); b.blur(); };
    return b;
  };
  let night = false;
  box.append(
    sel,
    button('Gece', (b) => {
      night = !night;
      w.rules = Object.assign(w.rules ?? {}, { clock: { start: night ? 22.5 : 11, rate: 0 } });
      b.textContent = night ? 'Gündüz' : 'Gece';
    }),
    button('Ağır çekim', (b) => {
      state.slow = state.slow === 1 ? 0.15 : 1;
      b.textContent = state.slow === 1 ? 'Ağır çekim' : 'Normal hız';
    }),
    button('Uzaktan bak', (b) => {
      close = !close;
      b.textContent = close ? 'Uzaktan bak' : 'Yakından bak';
      look();
    }),
    button('Topa dön', look),
  );
  document.body.append(box);
  // Hız yalnız buradan (otomatik 2× burada istenmez); ağır çekim dünyanın adımını küçültür
  game.autoFast.update = () => state.slow;
}
