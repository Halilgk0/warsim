// Kare hızı göstergesi (Ayarlar → Grafik → Kare hızını göster; 2026-12-13): oyunda sol altta, dokunulmaz. Yarım saniyede bir
// yenilenir; otomatik çözünürlük görüntüyü yumuşattıysa oranını da yazar.

import { L } from '../i18n';
import { settings } from './settings';

const SPAN = 0.5;

export class FpsMeter {
  private readonly el = document.createElement('div');
  private t = 0;
  private n = 0;

  /** share: sahnenin çizildiği çözünürlük (1: tam). */
  constructor(private readonly share: () => number) {
    this.el.id = 'fps';
    this.el.hidden = true;
    document.getElementById('app')!.append(this.el);
  }

  /** Her kare; dt: gerçek kare aralığı (sn). */
  update(dt: number): void {
    const on = settings.graphics.showFps;
    if (this.el.hidden === on) this.el.hidden = !on;
    // Sekmeye dönüşün uzun karesi sayılmaz
    if (!on || dt > 0.5) return;
    this.t += dt;
    this.n++;
    if (this.t < SPAN) return;
    const fps = Math.round(this.n / this.t);
    const p = Math.round(this.share() * 100);
    this.t = 0;
    this.n = 0;
    this.el.textContent = `${fps} ${L('kare/sn', 'fps')}${p < 100 ? ` · ${L(`%${p}`, `${p}%`)}` : ''}`;
  }
}
