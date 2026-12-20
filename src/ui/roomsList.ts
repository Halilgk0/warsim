// Kayıtlar sekmesindeki çok oyunculu odalar (2026-12-20; kullanıcı kuralları): odanın kaydı odadaki herkesin listesinde. Adını
// yalnız kuran değiştirir, herkeste değişir; kuran silince oda herkesten gider. Kurmayan silerse oda yalnız onun listesinden kalkar
// (oyun başlamadıysa koltuğu boşalır). Satırda şu an odada kaç kişinin oynadığı yazar. Odaların kişisel kayıt yerlerinden ayrı
// kendi yerleri var (kullanıcı 2026-12-20: herkese 2, 2. ve 3. seviyede 3; social.ts roomSlotsFor): listedeki her oda bir yer.

import { deleteRoom, listRooms, renameRoom } from '../net/friends';
import { ROOM_NAME_MAX, cleanRoomName, roomSlotsFor, type RoomInfo } from '../net/social';
import { accountTier } from '../persist';
import { ApiError, apiMessage } from '../net/api';
import { mapById } from '../sim/maps';
import { esc, fmtTime } from './dom';
import { L, LOCALE } from '../i18n';

const dateFmt = new Intl.DateTimeFormat(LOCALE, { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });

export class RoomsPanel {
  list: RoomInfo[] = [];
  loading = false;
  private error = '';
  private confirm: string | null = null;
  private renaming: string | null = null;
  private busy = '';

  constructor(
    private readonly onEnter: (room: RoomInfo) => void,
    private readonly rerender: () => void,
  ) {}

  async refresh(account: string | null): Promise<void> {
    if (!account) {
      this.list = [];
      return;
    }
    this.loading = true;
    try {
      this.list = await listRooms();
      this.error = '';
    } catch (e) {
      this.error = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    }
    this.loading = false;
    this.rerender();
  }

  html(): string {
    if (!this.list.length && !this.error) return '';
    const rows = this.list.map((r) => this.row(r)).join('');
    const slots = roomSlotsFor(accountTier());
    return `<h3 class="sv-legacy-h rm-h">${L('Çok oyunculu odalar', 'Multiplayer rooms')} <small class="muted">${L(`oda yerleri ${this.list.length}/${slots}`, `room slots ${this.list.length}/${slots}`)}</small></h3>
      ${this.error ? `<p class="login-err">${esc(this.error)}</p>` : ''}<div class="sv-list rm-list">${rows}</div>
      <h3 class="sv-legacy-h">${L('Kayıt yerleri', 'Save slots')}</h3>`;
  }

  private row(r: RoomInfo): string {
    const dis = this.busy === r.id ? ' disabled' : '';
    const map = mapById(r.settings.map);
    const names = r.members.map((m) => esc(m.name)).join(', ');
    const bots = r.settings.bots ? L(` + ${r.settings.bots} bot`, ` + ${r.settings.bots} bot${r.settings.bots > 1 ? 's' : ''}`) : '';
    const gameTime = Number(r.save?.meta?.gameTime);
    const phase = r.state === 'play'
      ? Number.isFinite(gameTime) && gameTime > 0 ? `${L('oyun', 'game')} ${fmtTime(gameTime)}` : L('oyun başladı', 'game started')
      : L(`lobide · ${r.members.length} / ${r.seats} oyuncu`, `in the lobby · ${r.members.length} / ${r.seats} players`);
    // Oyun sürerken oynayanlar, lobide odadakiler (worker/room.ts presence)
    const live = r.online > 0
      ? `<span class="rm-live">${r.state === 'play' ? L(`şu an ${r.online} kişi oynuyor`, `${r.online} playing now`) : L(`şu an ${r.online} kişi lobide`, `${r.online} in the lobby now`)}</span>`
      : '';
    let acts: string;
    if (this.renaming === r.id) {
      acts = `<span class="rm-ren"><input name="rmname" data-id="${r.id}" maxlength="${ROOM_NAME_MAX}" autocomplete="off" spellcheck="false" value="${esc(r.name)}">
        <button class="mini primary" data-rm="ren-ok" data-id="${r.id}"${dis}>${L('Kaydet', 'Save')}</button><button class="mini" data-rm="ren-no">${L('Vazgeç', 'Cancel')}</button></span>`;
    } else if (this.confirm === r.id) {
      acts = r.host
        ? `<span class="sv-confirm">${L('Herkesten silinsin mi?', 'Delete it for everyone?')} <button class="mini danger" data-rm="del-yes" data-id="${r.id}"${dis}>${L('Sil', 'Delete')}</button><button class="mini" data-rm="del-no">${L('Vazgeç', 'Cancel')}</button></span>`
        : `<span class="sv-confirm">${L('Yalnız senin listenden kalksın mı?', 'Remove it from your list only?')} <button class="mini danger" data-rm="del-yes" data-id="${r.id}"${dis}>${L('Kaldır', 'Remove')}</button><button class="mini" data-rm="del-no">${L('Vazgeç', 'Cancel')}</button></span>`;
    } else {
      acts = `<button class="primary mini" data-rm="enter" data-id="${r.id}"${dis}>${L('Gir', 'Enter')}</button>${r.host
        ? `<button class="mini" data-rm="ren" data-id="${r.id}"${dis} title="${L('Odanın adını değiştir (herkeste değişir)', 'Rename the room (for everyone)')}">${L('Adı', 'Rename')}</button>
          <button class="mini" data-rm="del" data-id="${r.id}"${dis} title="${L('Odayı herkesten sil', 'Delete the room for everyone')}">${L('Sil', 'Delete')}</button>`
        : `<button class="mini" data-rm="del" data-id="${r.id}"${dis} title="${L('Yalnız senin listenden kalkar', 'Removes it from your list only')}">${L('Kaldır', 'Remove')}</button>`}`;
    }
    return `<div class="sv-row rm-row${r.online ? ' live' : ''}"><span class="sv-slot rm-ic" aria-hidden="true">${r.members.length}</span><div class="sv-main">
      <b>${esc(r.name)}${r.host ? ` <span class="rm-host">${L('kurucu sensin', 'your room')}</span>` : ''}</b>
      <small>${esc(map.name)} ${r.settings.size / 1000} km · ${names}${bots} · ${phase} · ${dateFmt.format(r.updated)}</small>${live}</div>
      <div class="sv-act">${acts}</div></div>`;
  }

  /** Tıklamayı işler; odalarla ilgiliyse true. */
  handle(t: HTMLElement, account: string | null): boolean {
    const b = t.closest<HTMLElement>('[data-rm]');
    if (!b || (b as HTMLButtonElement).disabled) return !!b;
    const id = b.dataset.id ?? '';
    const r = this.list.find((x) => x.id === id);
    switch (b.dataset.rm) {
      case 'enter':
        if (r) this.onEnter(r);
        break;
      case 'ren':
        this.renaming = id;
        this.confirm = null;
        this.rerender();
        break;
      case 'ren-no':
        this.renaming = null;
        this.rerender();
        break;
      case 'ren-ok':
        void this.rename(id, account);
        break;
      case 'del':
        this.confirm = id;
        this.renaming = null;
        this.rerender();
        break;
      case 'del-no':
        this.confirm = null;
        this.rerender();
        break;
      case 'del-yes':
        this.confirm = null;
        void this.drop(id, account);
        break;
    }
    return true;
  }

  /** Ad alanında Enter. */
  key(e: KeyboardEvent, account: string | null): void {
    const t = e.target as HTMLInputElement;
    if (e.key === 'Enter' && t.name === 'rmname') {
      e.preventDefault();
      void this.rename(t.dataset.id ?? '', account);
    }
  }

  private async rename(id: string, account: string | null): Promise<void> {
    const input = document.querySelector<HTMLInputElement>(`input[name="rmname"][data-id="${id}"]`);
    const name = cleanRoomName(input?.value ?? '');
    if (!name) return;
    this.busy = id;
    this.rerender();
    try {
      await renameRoom(id, name);
      this.renaming = null;
    } catch (e) {
      this.error = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    }
    this.busy = '';
    await this.refresh(account);
  }

  private async drop(id: string, account: string | null): Promise<void> {
    this.busy = id;
    this.rerender();
    try {
      await deleteRoom(id);
      this.list = this.list.filter((x) => x.id !== id);
    } catch (e) {
      this.error = e instanceof ApiError ? apiMessage(e.code) : apiMessage('offline');
    }
    this.busy = '';
    await this.refresh(account);
  }
}
