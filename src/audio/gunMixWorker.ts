// İşçi: silah serisi döngüsünü ana iş parçacığının dışında kurar (guns.ts). Hesap gunMix.ts'te; sonuç ana yolla birebir aynı.

import { runMix, type MixJob } from './gunMix';

self.onmessage = (e: MessageEvent<MixJob>) => {
  const r = runMix(e.data);
  const moved: Transferable[] = [r.near.buffer];
  if (r.far) moved.push(r.far.buffer);
  (self as unknown as Worker).postMessage(r, moved);
};
