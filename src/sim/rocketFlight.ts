// Güdümsüz roketin uçuşu (2026-12-31): kendi motoru (belgelenen son hızı ve yanma süresi), sonra havanın yavaşlattığı serbest uçuş.
// Eskiden hepsi aynı 0,7 sn'lik motorla uçuyordu; pilot da düşüş payı vermediği için roketler hedefin 160–240 m gerisine düşüyordu.

import { Vector3 } from 'three';
import type { Aircraft } from './aircraft/aircraft';
import type { RocketDef } from './aircraft/specs';
import { G } from '../core/math';

/** Raydan ya da borudan ayrılırken uçağa göre hızı (m/s). */
export const ROCKET_KICK = 10;

const _d = new Vector3();
/** Hızın bir adımı: motor yandıkça uçuş yönünde hızlanır, hava hızın karesiyle yavaşlatır. */
export function rocketStep(vel: Vector3, burning: boolean, def: RocketDef, dt: number): void {
  const v = vel.length();
  _d.copy(vel).multiplyScalar(1 / Math.max(v, 1));
  vel.addScaledVector(_d, ((burning ? def.speed / def.burn : 0) - def.dragK * v * v) * dt);
  vel.y -= G * dt;
}

const _v = new Vector3();
const STEP = 0.1;
/** Şimdi atılsa roketin düşeceği yer (hedefin yüksekliğinde); 6 sn içinde varmıyorsa null. */
export function predictRocket(ac: Aircraft, def: RocketDef, groundY: number, out: Vector3): Vector3 | null {
  ac.velocity(_v).addScaledVector(ac.fwd, ROCKET_KICK);
  out.copy(ac.pos);
  for (let t = 0; t < 6; t += STEP) {
    rocketStep(_v, t < def.burn, def, STEP);
    const y = out.y;
    out.addScaledVector(_v, STEP);
    if (out.y <= groundY) {
      // Son adımın içinde yere değdiği yer
      const k = y - out.y > 1e-3 ? (groundY - out.y) / (y - out.y) : 0;
      return out.addScaledVector(_v, -STEP * k);
    }
  }
  return null;
}
