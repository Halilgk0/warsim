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

export const AA_VEHICLE_GEO: Partial<Record<AAWeaponId, AAVehicleGeo>> = {
  m13: {
    step: 5, elev: [-10, 90],
    dead: [-2.5, -2.5, -2.5, -3, -2.5, -2.5, -2.5, -7.2, -7.9, -8.3, -5, -5.5, -6, -5.6, -6, -6.4, -6.8, -7.2, -7.5, -7.2, -6.8, -6.4, -6, -5.6, -6, -5.5, -6, -5.6, -5.6, -6, -6, -5.6, -5.5, -6, -6, -5.6, -5.6, -5.6, -6, -6, -5.5, -5.6, -6, -6, -5.6, -5.6, -6, -5.5, -6, -5.6, -6, -6.4, -6.8, -7.2, -7.5, -7.2, -6.8, -6.4, -6, -5.6, -6, -5.5, -5, -8.3, -7.9, -7.2, -2.5, -2.5, -2.5, -3, -2.5, -2.5],
    box: [-1.158, -0.002, -1.568, 1.165, 2.17, 4.935], pitch: [0, 2.05, 0],
    tips: [[0.49, 0.06, 1.3], [-0.49, 0.06, 1.3]], recoil: [0.029, 0.029],
  },
  m16: {
    step: 5, elev: [-10, 90],
    dead: [-1, -1, -1, -1, -1, -1, -1, -8.5, -9.5, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -9.5, -8.5, -1, -1, -1, -1, -1, -1],
    box: [-1.158, -0.002, -1.568, 1.165, 2.17, 5.185], pitch: [0, 2.18, 0],
    tips: [[0.47, 0.13, 1.25], [-0.47, 0.13, 1.25], [0.62, -0.15, 1.12], [-0.62, -0.15, 1.12]], recoil: [0.029, 0.029],
  },
};
