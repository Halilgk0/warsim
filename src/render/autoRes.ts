// Otomatik çözünürlük (Ayarlar → Grafik → Çözünürlük: Otomatik; 2026-12-13 yeniden yazıldı): kare süresine göre sahnenin kaç
// pikselle çizileceği. Yalnız karar burada, uygulayan gameRenderer.ts.
//
// - Kareler bir saniyelik dilimlerde ortalanır. İki dilim üst üste yavaşsa (hedefin %20 üstü) çözünürlük bir basamak, çok yavaşsa
//   iki basamak iner.
// - Ekranın tazeleme hızına kilitli oyunda boş pay kare süresinden görünmez (60 Hz'te kare hiç 16,7 ms'nin altına inmez): bir süre
//   rahat gidince bir basamak yükseltip denenir. Tutmazsa geri iner, sonraki deneme iki kat geç gelir. Eskiden 60 Hz ekranda
//   düşen çözünürlük bir daha çıkmıyordu.
// - Düşürmek kareyi hızlandırmıyorsa yavaşlık ekran kartından değildir (kalabalık savaş, 4× hız, kareyi 30'a kilitleyen tarayıcı):
//   çözünürlük geri verilir ve bir süre dokunulmaz. Eskiden görüntü boşuna bulanıklaşıyordu.

/** Ölçüm dilimi (sn). */
const SPAN = 1;
const DOWN = 0.15;
const UP = 0.1;
/** Yükseltme denemesinden önce rahat geçecek süre (sn); deneme tutmazsa iki katına çıkar. */
const WAIT = 12;
const WAIT_MAX = 240;
/** Yükseltmenin denendiği süre (sn): bu arada yavaşlarsa tutmamış sayılır. */
const TRIAL = 30;
/** Düşürmenin işe yaramadığı anlaşılınca beklenecek süre (sn); tekrarında iki katına çıkar. */
const HOLD = 60;
const HOLD_MAX = 600;

export class AutoResolution {
  /** Geçerli çarpan (taban piksel oranının katı). */
  scale = 1;
  private t = 0;
  private n = 0;
  /** Üst üste yavaş dilim sayısı, rahat geçen süre (sn), son yükseltmeden beri geçen süre (sn). */
  private slow = 0;
  private calm = 0;
  private since = Infinity;
  private wait = WAIT;
  private hold = 0;
  private holdFor = HOLD;
  /** Düşürme dizisinin başı: oradaki çarpan ve kare süresi. */
  private from: { scale: number; ms: number } | null = null;

  /** Her çizilen kare. dt: kare süresi (sn); goal: hedef kare süresi (ms); min: en düşük çarpan. Dönüş: çarpan değişti mi. */
  update(dt: number, goal: number, min: number): boolean {
    this.t += dt;
    this.n++;
    if (this.t < SPAN) return false;
    const ms = (this.t * 1000) / this.n;
    const span = this.t;
    this.t = 0;
    this.n = 0;
    this.since += span;
    this.hold = Math.max(0, this.hold - span);
    const next = ms > goal * 1.2 ? this.down(ms, goal, min) : this.up(ms, goal, span);
    const to = Math.min(1, Math.max(min, next));
    if (Math.abs(to - this.scale) < 1e-3) return false;
    this.scale = to;
    this.slow = 0;
    this.calm = 0;
    return true;
  }

  private down(ms: number, goal: number, min: number): number {
    this.calm = 0;
    if (++this.slow < 2 || this.hold > 0) return this.scale;
    const f = this.from;
    // Pikseller yarıya yakın indi, kare hızlanmadı: yavaşlık çözünürlükten değil
    if (f && f.scale - this.scale > 0.2 && ms > f.ms * 0.94) {
      this.from = null;
      this.hold = this.holdFor;
      this.holdFor = Math.min(HOLD_MAX, this.holdFor * 2);
      return f.scale;
    }
    if (this.scale <= min + 1e-3) return this.scale;
    // Az önceki yükseltme tutmadı: önceki basamağa dön, sonraki deneme daha geç
    if (this.since < TRIAL) {
      this.since = Infinity;
      this.wait = Math.min(WAIT_MAX, this.wait * 2);
      return this.scale - UP;
    }
    this.from ??= { scale: this.scale, ms };
    return this.scale - (ms > goal * 1.7 ? DOWN * 2 : DOWN);
  }

  private up(ms: number, goal: number, span: number): number {
    this.slow = 0;
    this.from = null;
    if (ms > goal * 1.08) {
      this.calm = 0;
      return this.scale;
    }
    this.calm += span;
    if (this.hold <= 0) this.holdFor = HOLD;
    if (this.since !== Infinity && this.since > TRIAL * 2) this.wait = WAIT;
    if (this.scale >= 1 || this.calm < this.wait) return this.scale;
    this.since = 0;
    return this.scale + UP;
  }
}
