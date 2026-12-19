// Dinleme modeli (2026-12-19): savaş sesleri kameranın baktığı yerin çevresinden duyulur.
// Eskiden uzaklık kameranın bakış uzaklığına göre sıkıştırılıyordu: normal görünümde (kamera 9 km) 30 km ötedeki uçak bile
// yakındaki gibi duyuluyordu (kullanıcı: "havada olan tüm uçakların sesi geliyor"). Şimdi:
// - Kulak, kameranın baktığı yerdedir (takipte izlenen uçak). Bu noktanın çevresindeki çember (radius) tam duyulur, dışına doğru
//   söner; normal görünümde ekranın ortası duyulur, kenarı ve ötesi susar. Patlamalar daha uzaktan duyulur (reach).
// - Kamera uzaklaştıkça bütün savaş kısılır (zoomGain); strateji görünümünde susar.
// - Kameraya yakın geçen kaynak daha gür (prox), uzaktaki boğuk (havanın tizi yutması), kameranın arkasındaki biraz boğuk.
// - Ses kulağa ses hızıyla gelir (delay): takipte tam, uzak görünümde kısaltılmış.

import * as THREE from 'three';

/** Ses hızı (m/s). */
export const C_SOUND = 343;
/** Yakın görünümde bakılan yerdeki kaynağın düzeyi. */
const LEVEL_MAX = 0.55;

export interface Hearing {
  gain: number;
  lowpass: number;
  pan: number;
  reverb: number;
  /** Sesin gecikmesi (s). */
  delay: number;
  /** Kameraya gerçek uzaklık (m): yakın/uzak katman seçimi. */
  dist: number;
}
export const h0 = (): Hearing => ({ gain: 0, lowpass: 0, pan: 0, reverb: 0, delay: 0, dist: 0 });

const _v = new THREE.Vector3();
const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export class Ear {
  readonly camPos = new THREE.Vector3();
  /** Kulak: kameranın baktığı yer ya da izlenen uçak. */
  readonly pos = new THREE.Vector3();
  /** Kulağın hızı (takipte uçağın; Doppler). */
  readonly vel = new THREE.Vector3();
  camDist = 30000;
  following = false;
  /** Bakış uzaklığına göre yakınlık (0 = susar): boğukluk ve yankı bundan. */
  zoomGain = 0;
  /** Savaş seslerinin genel düzeyi: yakın görünümde LEVEL_MAX, ~2,8 km'den sonra zoomGain. */
  level = 0;
  /** Tam duyulan çemberin yarıçapı (m). */
  radius = 1000;
  /** Ses gecikmesinin üst sınırı (s). */
  maxDelay = 1;
  private camera: THREE.Camera | null = null;

  update(camera: THREE.Camera, camDist: number, focus: THREE.Vector3 | null, listener: { pos: THREE.Vector3 } | null, vel: THREE.Vector3): void {
    this.camera = camera;
    this.camPos.copy(camera.position);
    this.camDist = camDist;
    this.following = !!listener;
    if (listener) this.pos.copy(listener.pos);
    else if (focus) this.pos.copy(focus);
    else this.pos.copy(camera.position).addScaledVector(camera.getWorldDirection(_v), camDist);
    this.vel.copy(vel);
    // Kamera 1,2 km'ye dek tam düzey; ötesinde yavaşça kısılır (9 km'de ~%24), 12 km'den sonra hızla (20 km'de ~%8), 30 km'de susar
    const z = camDist <= 1200 ? 1 : Math.pow(1200 / camDist, 0.7);
    this.zoomGain = z * (1 - smooth(12000, 30000, camDist));
    // Yakın görünümde düzey eski formülün bakılan yerdeki düzeyinde kalır (eskiden kaynak bakılan yerde 0,5 idi; 1 ile yakın
    // görünüm ve takip 5-8 dB gür çıkıyordu, ana kanal sıkışıyordu). Kameraya yakın geçen kaynak prox ile yine öne çıkar.
    this.level = Math.min(LEVEL_MAX, this.zoomGain);
    // Normal görünümde ekranın orta üçte biri tam duyulur; takipte izlenen uçağın 1,5 km çevresi
    this.radius = listener ? Math.max(1500, 0.3 * camDist) : Math.max(700, 0.3 * camDist + 300);
    this.maxDelay = listener ? 2.5 : Math.min(2.5, Math.max(0.4, 2.5 - camDist / 6000));
  }

  /**
   * Kaynağın duyulma düzeyi, boğukluğu, yönü, gecikmesi; duyulmuyorsa null.
   * reach: çemberin dışına ne kadar taşar (1 motor ve silah: 2,2 katında susar; patlamalar 2,5: 4 katında); 0: çember yok
   * (kameranın hemen yanından geçen uçak, ekranın neresinde olursa olsun duyulur).
   */
  hear(p: THREE.Vector3, out: Hearing, reach = 1): Hearing | null {
    if (!this.camera || this.zoomGain <= 0) return null;
    const dh = Math.hypot(p.x - this.pos.x, p.z - this.pos.z);
    const r = this.radius;
    const att = reach > 0 ? 1 - smooth(r, r * (1 + 1.2 * reach), dh) : 1;
    if (att <= 0) return null;
    const dc = p.distanceTo(this.camPos);
    // Kameraya bakış uzaklığından yakın kaynak daha gür (irtifadaki bombardıman kolu yerdeki noktadan yakındır), uzak olan kısık
    const prox = Math.min(2.5, Math.max(0.35, Math.pow((this.camDist + 250) / (dc + 250), 0.7)));
    const g = this.level * att * prox;
    if (g < 0.004) return null;
    out.gain = g;
    out.dist = dc;
    _v.copy(p).applyMatrix4(this.camera.matrixWorldInverse);
    const lateral = Math.hypot(_v.x, _v.z) + 30;
    out.pan = (_v.x / lateral) * 0.85;
    // Hava tizi yutar: kameradan uzaklaştıkça boğuklaşır; kameranın arkasındaki ses biraz daha boğuk
    const far = Math.max(0, dc - 300) / (2500 + 0.5 * this.camDist);
    const behind = _v.z > 0 ? 1 - 0.3 * Math.min(1, _v.z / lateral) : 1;
    out.lowpass = Math.max(400, 20000 * Math.exp(-far) * (0.45 + 0.55 * this.zoomGain) * behind);
    out.reverb = 0.08 + 0.35 * Math.min(1, dc / 3000) + 0.25 * (1 - this.zoomGain) + 0.15 * smooth(r * 0.5, r * 2, dh);
    out.delay = Math.min(this.maxDelay, p.distanceTo(this.pos) / C_SOUND);
    return out;
  }

    /**
   * Kaynak kameraya göre önde mi (1), yanda mı (0), arkada mı (−1): fwd kaynağın burun doğrultusu. Kameradan ölçülür (kulak
   * bakılan yerde, çoğu kez uçağın kendisi ya da önü: arkadan izlenen jet önden duyuluyor, kısık ve tiz çıkıyordu).
   */
  facing(p: THREE.Vector3, fwd: THREE.Vector3): number {
    _v.subVectors(this.camPos, p);
    const d = _v.length();
    return d < 1 ? 0 : _v.dot(fwd) / d;
  }

  /**
   * Doppler: kaynak ve kulağın aradaki doğrultudaki hızları. Döngüler durağan kayıtlar: tam kayma onları hızlandırılmış bant
   * gibi inceltir, yarısı uygulanır (yakın geçişte gerçek geçiş kaydı kendi Doppler'iyle çalar).
   */
  doppler(p: THREE.Vector3, vel: THREE.Vector3): number {
    _v.subVectors(p, this.pos);
    const d = _v.length();
    if (d < 1) return 1;
    _v.multiplyScalar(1 / d);
    const vs = vel.dot(_v);
    const vl = this.vel.dot(_v);
    const full = (C_SOUND + vl) / (C_SOUND + vs);
    return Math.min(1.16, Math.max(0.87, 1 + (full - 1) * 0.5));
  }
}
