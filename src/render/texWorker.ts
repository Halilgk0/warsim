// İşçi: pişirilmiş dokuyu çözer ve yarı boya küçültür (models.ts bakedTexture, telefonda uçak ve top dokuları). Küçültme
// sayfada yapılınca (createImageBitmap resize) ana iş parçacığında kalıyor, kare telefonda ~150 ms takılıyordu (2026-12-13).
// Resim sayfaya aktarılır (kopyalanmaz). Çözülemezse null: sayfa tam boy çözer.

export interface TexJob { id: number; blob: Blob; srgb: boolean }
export interface TexDone { id: number; bmp: ImageBitmap | null }

self.onmessage = async (e: MessageEvent<TexJob>) => {
  const { id, blob, srgb } = e.data;
  let bmp: ImageBitmap | null = null;
  try {
    // Renk dönüşümü ve alfa: TextureLoader yolundaki gibi (renk dokusunda tarayıcının varsayılanı, ötekilerde hiç)
    const opts: ImageBitmapOptions = { premultiplyAlpha: 'none', colorSpaceConversion: srgb ? 'default' : 'none' };
    const size = webpSize(new Uint8Array(await blob.slice(0, 30).arrayBuffer()));
    if (size && Math.min(size[0], size[1]) >= 1024) Object.assign(opts, { resizeWidth: size[0] >> 1, resizeHeight: size[1] >> 1, resizeQuality: 'high' });
    bmp = await createImageBitmap(blob, opts);
  } catch {
    bmp = null;
  }
  const done: TexDone = { id, bmp };
  (self as unknown as Worker).postMessage(done, bmp ? [bmp] : []);
};

/** WebP dosyasının başından boyu (VP8, VP8L, VP8X); okunamazsa null. */
function webpSize(b: Uint8Array): [number, number] | null {
  const tag = (o: number): string => String.fromCharCode(b[o], b[o + 1], b[o + 2], b[o + 3]);
  if (b.length < 30 || tag(0) !== 'RIFF' || tag(8) !== 'WEBP') return null;
  const c = tag(12);
  if (c === 'VP8X') return [1 + (b[24] | (b[25] << 8) | (b[26] << 16)), 1 + (b[27] | (b[28] << 8) | (b[29] << 16))];
  if (c === 'VP8L' && b[20] === 0x2f) return [1 + (b[21] | ((b[22] & 0x3f) << 8)), 1 + ((b[22] >> 6) | (b[23] << 2) | ((b[24] & 0x0f) << 10))];
  if (c === 'VP8 ' && b[23] === 0x9d && b[24] === 0x01 && b[25] === 0x2a) return [(b[26] | (b[27] << 8)) & 0x3fff, (b[28] | (b[29] << 8)) & 0x3fff];
  return null;
}
