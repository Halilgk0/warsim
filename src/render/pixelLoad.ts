// Üretilen dokular (pixels.ts) açılışta iki işçide hesaplanır; oyunun sahnesi kurulurken hazırdırlar. İşçi açılamazsa ya da doku daha
// önce gerekirse aynı işlev o an çalışır: sonuç aynı.

import * as THREE from 'three';
import { PIXELS, type PixelName } from './pixels';
import type { PixelReply } from './pixelWorker';

/** İşçi başına dokular, gereken sırayla; iki listenin süresi yaklaşık eşit. */
const LISTS: PixelName[][] = [['puff', 'grass', 'relief', 'snow'], ['scorch', 'nearGrass', 'wave', 'gap', 'snowRelief']];

const made = new Map<PixelName, PixelReply['data']>();
let all: Promise<unknown> = Promise.resolve();

/** Hesabı başlat (main.ts, açılışın başında). */
export function startPixels(): void {
  if (typeof Worker === 'undefined') return;
  all = Promise.all(LISTS.map((list) => new Promise<void>((done) => {
    let w: Worker;
    try {
      w = new Worker(new URL('./pixelWorker.ts', import.meta.url), { type: 'module' });
    } catch {
      done();
      return;
    }
    let left = list.length;
    const end = (): void => {
      w.terminate();
      done();
    };
    w.onmessage = (e: MessageEvent<PixelReply>) => {
      made.set(e.data.name, e.data.data);
      if (!--left) end();
    };
    w.onerror = end;
    w.postMessage(list);
  })));
}

/** Başlatılan hesap bitti (açılamayan işçi beklenmez). */
export const pixelsReady = (): Promise<unknown> => all;

/** Dokunun pikselleri: işçiden geldiyse onunki, yoksa şimdi hesaplanır. */
export function pixels(name: PixelName): PixelReply['data'] {
  const d = made.get(name);
  if (!d) return PIXELS[name]();
  made.delete(name);
  return d;
}

/** Döşenen doku; pikselleri ekran kartına ilk yüklendiğinde alınır (o zamana dek işçi bitirmiş olur). */
export function pixelTexture(name: PixelName, size: number, format: THREE.PixelFormat = THREE.RGBAFormat): THREE.DataTexture {
  const t = new THREE.DataTexture(null, size, size, format);
  let data: PixelReply['data'] | null = null;
  Object.defineProperty(t.image, 'data', { enumerable: true, get: () => (data ??= pixels(name)) });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.colorSpace = THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}

/** 2×2 hücreli, renkli ve saydam atlas (duman, krater). */
export function pixelAtlas(name: 'puff' | 'scorch', size: number): THREE.CanvasTexture {
  const cv = document.createElement('canvas');
  cv.width = size;
  cv.height = size;
  cv.getContext('2d')!.putImageData(new ImageData(pixels(name) as Uint8ClampedArray, size, size), 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
