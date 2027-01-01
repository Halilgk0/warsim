// Kurulmuş uçak modelinin işçiden sayfaya taşınması (modelLoad.ts): three.js nesneleri (geometri, vektör, kutu) etiketli düz veriye
// çevrilir, sayı dizileri kopyalanmadan aktarılır, öbür yanda yeniden kurulur. İki yerde kullanılan nesne öbür yanda da tek nesnedir.

import * as THREE from 'three';

/** Etiketli nesnenin türü bu alanda. */
const T = '$3';
type Obj = Record<string, unknown>;

/** v'nin iletiye konabilir hâli; aktarılacak tamponlar move'a yazılır. Tanınmayan türde (işlev, malzeme) hata verir. */
export function pack(v: unknown, move: Set<ArrayBuffer>, seen = new Map<object, unknown>()): unknown {
  if (typeof v === 'function') throw new Error('model verisinde işlev var');
  if (v === null || typeof v !== 'object') return v;
  const was = seen.get(v);
  if (was) return was;
  const go = (x: unknown) => pack(x, move, seen);
  const keep = <X extends object>(x: X): X => {
    seen.set(v, x);
    return x;
  };
  if (ArrayBuffer.isView(v)) {
    const a = v as Float32Array;
    const own = a.byteLength === a.buffer.byteLength ? a : a.slice();
    move.add(own.buffer as ArrayBuffer);
    return keep(own);
  }
  if (Array.isArray(v)) {
    const a = keep([] as unknown[]);
    for (const x of v) a.push(go(x));
    return a;
  }
  if (v instanceof THREE.BufferAttribute) return keep({ [T]: 'dizi', a: go(v.array), n: v.itemSize, u: v.normalized });
  if (v instanceof THREE.BufferGeometry) {
    const o = keep<Obj>({ [T]: 'ağ' });
    o.attr = Object.fromEntries(Object.entries(v.attributes).map(([n, a]) => [n, go(a)]));
    o.index = go(v.index);
    o.data = go(v.userData);
    o.box = go(v.boundingBox);
    o.ball = go(v.boundingSphere);
    return o;
  }
  if (v instanceof THREE.Vector3) return keep({ [T]: 'v3', a: [v.x, v.y, v.z] });
  if (v instanceof THREE.Vector4) return keep({ [T]: 'v4', a: [v.x, v.y, v.z, v.w] });
  if (v instanceof THREE.Color) return keep({ [T]: 'renk', a: [v.r, v.g, v.b] });
  if (v instanceof THREE.Box3) return keep({ [T]: 'kutu', a: [go(v.min), go(v.max)] });
  if (v instanceof THREE.Sphere) return keep({ [T]: 'küre', a: [go(v.center), v.radius] });
  if (v instanceof Map) return keep({ [T]: 'eşlem', a: [...v].map(([k, x]) => [go(k), go(x)]) });
  const proto = Object.getPrototypeOf(v) as object | null;
  if (proto !== Object.prototype && proto !== null) throw new Error(`model verisinde tanınmayan tür: ${v.constructor?.name}`);
  const o = keep<Obj>({});
  for (const k of Object.keys(v)) o[k] = go((v as Obj)[k]);
  return o;
}

/** pack'in tersi. */
export function unpack(v: unknown, seen = new Map<object, unknown>()): unknown {
  if (v === null || typeof v !== 'object' || ArrayBuffer.isView(v)) return v;
  const was = seen.get(v);
  if (was) return was;
  const go = (x: unknown) => unpack(x, seen);
  const keep = <X extends object>(x: X): X => {
    seen.set(v, x);
    return x;
  };
  if (Array.isArray(v)) {
    const a = keep([] as unknown[]);
    for (const x of v) a.push(go(x));
    return a;
  }
  const o = v as Obj;
  const a = o.a as number[];
  switch (o[T]) {
    case undefined: {
      const p = keep<Obj>({});
      for (const k of Object.keys(o)) p[k] = go(o[k]);
      return p;
    }
    case 'dizi': return keep(new THREE.BufferAttribute(o.a as Float32Array, o.n as number, o.u as boolean));
    case 'ağ': {
      const g = keep(new THREE.BufferGeometry());
      for (const [n, x] of Object.entries(o.attr as Obj)) g.setAttribute(n, go(x) as THREE.BufferAttribute);
      g.setIndex(go(o.index) as THREE.BufferAttribute | null);
      g.userData = go(o.data) as Obj;
      g.boundingBox = go(o.box) as THREE.Box3 | null;
      g.boundingSphere = go(o.ball) as THREE.Sphere | null;
      return g;
    }
    case 'v3': return keep(new THREE.Vector3(a[0], a[1], a[2]));
    case 'v4': return keep(new THREE.Vector4(a[0], a[1], a[2], a[3]));
    case 'renk': return keep(new THREE.Color(a[0], a[1], a[2]));
    case 'kutu': {
      const [min, max] = o.a as unknown[];
      return keep(new THREE.Box3(go(min) as THREE.Vector3, go(max) as THREE.Vector3));
    }
    case 'küre': {
      const [c, r] = o.a as unknown[];
      return keep(new THREE.Sphere(go(c) as THREE.Vector3, r as number));
    }
    case 'eşlem': return keep(new Map((o.a as [unknown, unknown][]).map(([k, x]) => [go(k), go(x)])));
    default: throw new Error(`model verisinde bilinmeyen etiket: ${String(o[T])}`);
  }
}
