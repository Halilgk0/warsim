// Döner tabladaki uçağı elle çevirmek (günlük mağazanın bölmesi ve açılış hangarı ortak): tek parmak ya da fare çevirir ve eğer, iki
// parmak ya da tekerlek yakınlaştırır. Bırakınca biraz daha döner ve durur; kendiliğinden dönmez (kullanıcı kararı, 2026-12-10).

/** Radyan / CSS pikseli. */
const PER_PX = 0.0095;

export interface TurnLimits {
  tilt: readonly [number, number];
  zoom: readonly [number, number];
}

export class Turntable {
  yaw = 0;
  tilt = 0;
  /** Yumuşatılmış yakınlık (çizimde bu kullanılır). */
  zoomNow = 1;
  /** Kapalıyken dokunuş uçağı oynatmaz (açılış sürerken). */
  enabled = true;
  /** Her dokunuşun başında. */
  onGrab: (() => void) | null = null;
  private zoom = 1;
  private spin = 0;
  private pinch = 0;
  private readonly fingers = new Map<number, { x: number; y: number }>();

  constructor(private readonly lim: TurnLimits) {}

  reset(yaw: number): void {
    this.yaw = yaw;
    this.spin = this.tilt = 0;
    this.zoom = this.zoomNow = 1;
  }

  /** Parmaklar bırakılmış sayılır (sahne durunca ya da değişince). */
  release(): void {
    this.fingers.clear();
    this.pinch = 0;
  }

  /** Görüntü hâlâ değişiyor: kare hızı düşürülmez. */
  get moving(): boolean {
    return this.fingers.size > 0 || Math.abs(this.spin) >= 0.02 || Math.abs(this.zoom - this.zoomNow) >= 0.004;
  }

  step(dt: number): void {
    if (!this.fingers.size) {
      this.yaw += this.spin * dt;
      this.spin *= Math.exp(-dt * 4);
    }
    this.zoomNow += (this.zoom - this.zoomNow) * (1 - Math.exp(-dt * 7));
  }

  private setZoom(z: number): void {
    this.zoom = Math.max(this.lim.zoom[0], Math.min(this.lim.zoom[1], z));
  }

  bind(box: HTMLElement): void {
    box.addEventListener('pointerdown', (e) => {
      this.onGrab?.();
      if (!this.enabled) return;
      // Tek parmak: kalkışı bildirilmeyen eski parmak kalmasın (render/camera.ts onDown)
      if (e.isPrimary) this.fingers.clear();
      box.setPointerCapture(e.pointerId);
      this.fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      this.spin = 0;
      this.pinch = 0;
    });
    box.addEventListener('pointermove', (e) => {
      const f = this.fingers.get(e.pointerId);
      if (!f) return;
      const dx = e.clientX - f.x;
      const dy = e.clientY - f.y;
      f.x = e.clientX;
      f.y = e.clientY;
      if (this.fingers.size === 1) {
        this.yaw += dx * PER_PX;
        this.spin = this.spin * 0.6 + dx * PER_PX * 60 * 0.4;
        this.tilt = Math.max(this.lim.tilt[0], Math.min(this.lim.tilt[1], this.tilt + dy * 0.005));
        return;
      }
      const [p, q] = [...this.fingers.values()];
      const d = Math.hypot(p.x - q.x, p.y - q.y);
      if (this.pinch) this.setZoom(this.zoom * (d / this.pinch));
      this.pinch = d;
    });
    const end = (e: PointerEvent) => {
      this.fingers.delete(e.pointerId);
      this.pinch = 0;
    };
    box.addEventListener('pointerup', end);
    box.addEventListener('pointercancel', end);
    box.addEventListener('wheel', (e) => {
      e.preventDefault();
      if (this.enabled) this.setZoom(this.zoom * (e.deltaY > 0 ? 1 / 1.12 : 1.12));
    }, { passive: false });
  }
}
