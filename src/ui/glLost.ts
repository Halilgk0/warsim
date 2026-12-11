// Grafik bağlantısı koptu (2026-12-11, oyuncu bildirimi #83: Chromebook, Intel UHD 600, Düşük kalite; harekâttan çıkıp yeniden
// açınca harita bembeyaz kaldı). Ekran kartı WebGL bağlamını bırakınca (bellek yetmez, sürücü takılır, uygulama arka planda kalır)
// tuval boşalır, sayfanın açık zemini görünür; arayüz çalışmaya devam ettiği için oyun "beyaz harita" gibi durur. three.js
// bağlamın geri getirilmesini ister (contextlost'ta preventDefault) ve gelince her şeyi yeniden yükler; gelmezse sayfa yeniden
// yüklenmeli. Bağlam kopunca oyun durur ve bu ekran açılır; geri gelince kapanır. Görünür sayfada RESTORE_WAIT_MS içinde
// gelmezse kaydedip yeniden yükleme önerilir: yeniden açılınca harekât kaydından sürer (RESUME_KEY).

import type { Game } from '../game';
import { L } from '../i18n';
import { esc } from './dom';

/** Bağlam bu kadar süre (sayfa görünürken) geri gelmezse yeniden yükleme önerilir. */
const RESTORE_WAIT_MS = 5000;
/** Yeniden yüklemeden sonra açılacak kayıt (oturum deposu: yalnız bu sekmede, bir kez). */
const RESUME_KEY = 'warsim.devam';

/** Yeniden yüklemeden önce bırakılan kayıt kimliğini al (bir kez). */
export function takeResumeId(): string | null {
  try {
    const id = sessionStorage.getItem(RESUME_KEY);
    sessionStorage.removeItem(RESUME_KEY);
    return id;
  } catch {
    return null;
  }
}

export class GlLost {
  /** Bağlam kopuk mu (oyun bu sürede durur). */
  active = false;
  /** Bu oturumda kaç kez koptu. */
  count = 0;
  private el: HTMLDivElement | null = null;
  /** Kopuk geçen görünür süre (ms). */
  private waited = 0;
  private timer = 0;
  private stuck = false;
  private busy = false;
  private note = '';

  constructor(private readonly game: Game, canvas: HTMLCanvasElement) {
    // three.js kendi dinleyicisinde preventDefault çağırır (tarayıcı bağlamı geri getirmeyi dener)
    canvas.addEventListener('webglcontextlost', () => this.lost());
    canvas.addEventListener('webglcontextrestored', () => this.restored());
  }

  private lost(): void {
    this.count++;
    this.active = true;
    this.waited = 0;
    this.stuck = false;
    this.note = '';
    clearInterval(this.timer);
    let last = performance.now();
    this.timer = window.setInterval(() => {
      const now = performance.now();
      if (document.visibilityState === 'visible') this.waited += now - last;
      last = now;
      if (!this.stuck && this.waited >= RESTORE_WAIT_MS) {
        this.stuck = true;
        this.render();
      }
    }, 500);
    this.render();
  }

  private restored(): void {
    clearInterval(this.timer);
    this.active = false;
    this.el?.remove();
    this.el = null;
    this.game.glRestored();
  }

  private render(): void {
    if (!this.el) {
      this.el = document.createElement('div');
      this.el.className = 'gl-lost';
      this.el.setAttribute('role', 'alertdialog');
      this.el.addEventListener('click', (e) => {
        const act = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-gl]')?.dataset.gl;
        if (act === 'save') void this.saveAndReload();
        else if (act === 'reload') this.reload();
      });
      document.body.appendChild(this.el);
    }
    const g = this.game;
    const campaign = g.mode === 'play' && g.scenarioId === 'kampanya';
    const canSave = campaign && g.canSave();
    let body: string;
    let buttons = '';
    if (!this.stuck) {
      body = L('Ekran kartı oyunun çizimini bıraktı; çoğu zaman bellek yetmediğinde olur. Oyun duraklatıldı, bağlantı geri getiriliyor…',
        'The graphics card stopped drawing the game, usually because it ran out of memory. The game is paused while the connection comes back…');
    } else {
      const tip = L('Sık oluyorsa Ayarlar → Grafik\'te kaliteyi ya da çözünürlüğü düşürmeyi dene.',
        'If it keeps happening, try a lower quality or resolution in Settings → Graphics.');
      if (canSave) {
        body = `${L('Bağlantı geri gelmedi. Oyunu kaydedip sayfayı yeniden yükle: harekât kaldığı yerden açılır.',
          'The connection did not come back. Save and reload the page: the campaign reopens where you left off.')} ${tip}`;
        buttons = `<button class="primary" data-gl="save" ${this.busy ? 'disabled' : ''}>${L('Kaydet ve yeniden yükle', 'Save and reload')}</button>`
          + `<button data-gl="reload" ${this.busy ? 'disabled' : ''}>${L('Kaydetmeden yeniden yükle', 'Reload without saving')}</button>`;
      } else {
        body = `${campaign
          ? L('Bağlantı geri gelmedi. Sayfayı yeniden yüklemen gerekiyor; hesapsız oynarken harekât kaydedilemediği için bu harekât kaybolur.',
            'The connection did not come back. You need to reload the page; without an account the campaign cannot be saved, so this one is lost.')
          : L('Bağlantı geri gelmedi. Sayfayı yeniden yüklemen gerekiyor.', 'The connection did not come back. You need to reload the page.')} ${tip}`;
        buttons = `<button class="primary" data-gl="reload">${L('Yeniden yükle', 'Reload')}</button>`;
      }
    }
    this.el.innerHTML = `<div class="gl-card">
      <h3>${L('Grafik bağlantısı koptu', 'Graphics connection lost')}</h3>
      <p>${body}</p>
      ${this.note ? `<p class="gl-note">${esc(this.note)}</p>` : ''}
      ${buttons ? `<div class="gl-btns">${buttons}</div>` : '<div class="gl-wait"></div>'}
    </div>`;
  }

  private async saveAndReload(): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    this.note = L('Kaydediliyor…', 'Saving…');
    this.render();
    const id = await this.game.saveForReload();
    this.busy = false;
    if (!id) {
      this.note = L('Kaydedilemedi: boş kayıt yeri yok ya da bağlantı sorunu. Kaydetmeden yeniden yükleyebilir ya da beklemeyi sürdürebilirsin.',
        'Could not save: no free save slot or a connection problem. You can reload without saving or keep waiting.');
      this.render();
      return;
    }
    try {
      sessionStorage.setItem(RESUME_KEY, id);
    } catch {
      /* depolama kapalı: menüden açılır */
    }
    this.reload();
  }

  private reload(): void {
    this.game.reloadPage();
  }
}
