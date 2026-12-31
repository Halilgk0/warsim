// İşçi: istenen dokuların piksellerini sırayla üretir (pixels.ts), her birini biter bitmez gönderir (pixelLoad.ts).

import { PIXELS, type PixelName } from './pixels';

export interface PixelReply { name: PixelName; data: Uint8Array | Uint8ClampedArray }

self.onmessage = (e: MessageEvent<PixelName[]>) => {
  for (const name of e.data) {
    const data = PIXELS[name]();
    (self as unknown as Worker).postMessage({ name, data } satisfies PixelReply, [data.buffer]);
  }
};
