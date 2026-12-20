// Çok oyunculu oyunda kurucuya gelen izin istekleri (2026-12-20, kullanıcı: "oyun kurucusuna gelen istekler oyun içinde de
// görülebilip kabul veya red edilebilmeli"): üst çubuğun altında tek satır; ilk istek, kalanların sayısı, İzin ver / Reddet (yanıt
// odaya gider, mp/session.ts answer). Oyun dolu olduğu için izin verilen izleyici olarak girer: lobiye, arkada süren oyunu görür.
// Lobideyken istekler lobinin listesinde (ui/lobby.ts asksHtml).

import type { RoomAsk } from '../net/roomProto';
import { esc } from './dom';
import { L } from '../i18n';
import { tagText } from './friends';

/** Yanıtlanan istek, sunucunun yeni listesi gelene dek gizli kalır (çift dokunuş, eski liste geri getirmesin). */
const ANSWERED_MS = 8000;

export class RoomAsks {
  private readonly el: HTMLElement;
  private list: RoomAsk[] = [];
  private answer: ((id: number, allow: boolean) => boolean) | null = null;
  private readonly answered = new Map<number, number>();
  private drawn = '';

  constructor() {
    this.el = document.createElement('div');
    this.el.id = 'roomasks';
    this.el.className = 'hidden';
    this.el.setAttribute('role', 'region');
    this.el.setAttribute('aria-label', L('Odaya girmek isteyenler', 'Asking to join the room'));
    (document.getElementById('app') ?? document.body).appendChild(this.el);
    this.el.addEventListener('click', (e) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-ask]');
      if (!b || b.disabled || !this.answer) return;
      const id = Number(b.dataset.id);
      if (!this.answer(id, b.dataset.ask === 'allow')) return;
      this.answered.set(id, performance.now());
      this.draw();
    });
    // Oyunun tuşları (kısayollar) bu satırda çalışmasın: düğmeye odaklıyken Enter ve boşluk düğmenindir
    this.el.addEventListener('keydown', (e) => e.stopPropagation());
  }

  /** Kurucuya gelen istekler (boş: gizle) ve yanıtı yollayan. */
  set(list: RoomAsk[], answer: ((id: number, allow: boolean) => boolean) | null): void {
    this.list = list;
    this.answer = answer;
    this.draw();
  }

  private draw(): void {
    const now = performance.now();
    for (const [id, at] of this.answered) if (now - at > ANSWERED_MS) this.answered.delete(id);
    const open = this.list.filter((a) => !this.answered.has(a.id));
    const a = open[0];
    const html = a ? `<span class="ra-text"><b>${esc(a.name)}</b><small>${tagText(a.tag)}</small> ${L('odaya girmek istiyor; izleyici olarak girer.', 'wants to join the room as a watcher.')}</span>${
      open.length > 1 ? `<span class="ra-more">+${open.length - 1}</span>` : ''}<span class="ra-act">
      <button class="primary" data-ask="allow" data-id="${a.id}">${L('İzin ver', 'Allow')}</button>
      <button data-ask="deny" data-id="${a.id}">${L('Reddet', 'Decline')}</button></span>` : '';
    if (html === this.drawn) return;
    // Odak satırdaysa (klavye) yeni isteğin düğmesine geçer
    const had = this.el.contains(document.activeElement);
    this.drawn = html;
    this.el.innerHTML = html;
    this.el.classList.toggle('hidden', !html);
    if (had && html) this.el.querySelector<HTMLButtonElement>('button')?.focus();
  }
}
