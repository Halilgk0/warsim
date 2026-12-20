// Çok oyunculu oyunda bağlantı satırı (2026-12-20): üst çubuğun altında, yalnız bir şey beklenirken görünür ("Bağlantı koptu,
// yeniden bağlanılıyor…", "Öbür oyuncular bekleniyor…", "Oyun eşitleniyor…"). Metni mp/session.ts verir.

export class RoomBar {
  private readonly el: HTMLElement;
  private text = '';

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'roombar';
    this.el.className = 'hidden';
    this.el.setAttribute('role', 'status');
    (document.getElementById('app') ?? document.body).appendChild(this.el);
  }

  set(text: string): void {
    if (text === this.text) return;
    this.text = text;
    this.el.textContent = text;
    this.el.classList.toggle('hidden', !text);
  }
}
