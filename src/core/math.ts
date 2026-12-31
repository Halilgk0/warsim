import { Quaternion, Vector3 } from 'three';
import * as dm from '../sim/dmath';
import { clamp } from './pure';

export { clamp, lerp, mulberry32, smoothstep } from './pure';

export const G = 9.81;
export const DEG = Math.PI / 180;
/** Dünya yukarı ekseni. Değiştirme! */
export const UP = new Vector3(0, 1, 0);

export function moveToward(cur: number, target: number, maxDelta: number): number {
  if (Math.abs(target - cur) <= maxDelta) return target;
  return cur + Math.sign(target - cur) * maxDelta;
}

/** İki birim vektör arasındaki açı (radyan). */
export function angleBetween(a: Vector3, b: Vector3): number {
  return dm.acos(clamp(a.dot(b), -1, 1));
}

export function rand(a: number, b: number): number {
  return a + Math.random() * (b - a);
}

/** Yaklaşık normal dağılımlı rastgele sayı (ortalama 0, sapma ~1). */
export function gauss(): number {
  return (Math.random() + Math.random() + Math.random() - 1.5) * 2;
}

const _axis = new Vector3();
const _dq = new Quaternion();

/** Yönelimi dünya eksenlerinde verilen açısal hızla (rad/s) döndürür. */
export function rotateByAngularVelocity(q: Quaternion, w: Vector3, dt: number): void {
  const rate = w.length();
  if (rate < 1e-9) return;
  _axis.copy(w).divideScalar(rate);
  dm.quatFromAxisAngle(_dq, _axis.x, _axis.y, _axis.z, rate * dt);
  q.premultiply(_dq).normalize();
}

