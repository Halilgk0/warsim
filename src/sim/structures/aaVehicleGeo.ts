// Araçlı uçaksavarların Blender modelinden ölçülen biçim verisi. Elle değiştirme: tools/blender/arac_veri.mjs üretir (modelin
// _bilgi.json'u ve arac_olu.py ölçümünden). Saf veri: sim (ölü bölge, beşik sınırları) ve çizim (kodla kurulan model, siper) okur.
import type { AAWeaponId } from './aaWeapons';

export interface AAVehicleGeo {
  /**
   * Ölü bölge: aracın gövdesine göre az = i·step yönünde (°; 0 ileri, artı aracın soluna) namlunun gövdeye çarpmadan inebileceği en
   * düşük yükseliş (°). 90'ın üstü: o yöne hiç ateş edemez.
   */
  step: number;
  dead: number[];
  /** Beşiğin alçalma ve yükselme sınırı (°). */
  elev: [number, number];
  /** Aracın gövdesinin kutusu (m; +x sol, +z ileri, y yerden): en küçük x, y, z, en büyük x, y, z. */
  box: [number, number, number, number, number, number];
  /** Beşik ekseni (aracın ekseninde) ve namlu uçları (beşik eksenine göre, m). */
  pitch: [number, number, number];
  tips: [number, number, number][];
  /** Geri tepme boyu (m): beşik yatayken ve en dikken. */
  recoil: [number, number];
}

export const AA_VEHICLE_GEO: Partial<Record<AAWeaponId, AAVehicleGeo>> = {};
