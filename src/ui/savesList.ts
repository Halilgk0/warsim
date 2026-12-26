// Kayıt listesi (ana menü ve duraklatma menüsünde ortak): hesabın kayıt yerleri (2; destekçi paketiyle 3 ya da 4); yükle,
// sil (onaylı). Duraklatma menüsünde ayrıca "Buraya kaydet" / "Üstüne yaz" (onaylı; yalnız yer sayısının içinde). Kayıt sayısı
// tutulabilecek sayıyı aşınca (iade, eski fazla kayıtlar) uyarı ve silinme tarihi; o yerler "fazla" işaretli. 2026-11-25'ten
// önce açılmış hesabın üçüncü kaydı ve aboneliği biten hesabın fazladan yerlerindeki kayıtlar "eski yer": silinmez, yüklenir,
// üstüne yazılamaz (shared.ts keepFor).
// Kayıt yerlerinden önceki fazla kayıtlar ayrı bölümde. Sandbox kaydı işaretli; seviye kalktıysa (iade) kilitli: silinmez,
// yüklenmeye kalkınca nedeni söylenir (game.ts showSandboxLocked).

import { type SaveMeta, accountTier, currentAccount, deleteSave, listSaves, saveKeepCount, saveSlotCount, savesCleanupBy, spendTurtles, turtleBalance } from '../persist';
import { TURTLE_ITEMS, rentActive, sandboxAccess, type TurtleItem } from '../net/shared';
import { ApiError } from '../net/api';
import { TURTLES_ON, turtlePrice } from './turtles';
import { canFill, legacySaves, slotsOf } from '../saveSlots';
import { fmtMoney } from '../sim/economy';
import { mapById } from '../sim/maps';
import { MAP_BASE } from '../sim/mapData';
import { esc, fmtTime } from './dom';
import { L, LOCALE } from '../i18n';

const dateFmt = new Intl.DateTimeFormat(LOCALE, { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
const dayFmt = new Intl.DateTimeFormat(LOCALE, { day: 'numeric', month: 'long' });

/** Kayıt sayısı yer sayısını aşınca: kaç kayıt silinmeli, ne zamana kadar (liste ve giriş uyarısı aynı metni kullanır). */
export function overText(n: number, count: number, by: number, keep = n): string {
  const k = count - keep;
  const when = dayFmt.format(by);
  const left = Math.max(0, Math.ceil((by - Date.now()) / 86400000));
  return L(
    `Hesabında <b>${n} kayıt yeri</b> var, senin <b>${count} kaydın</b> var. İstemediğin ${k === 1 ? 'bir kaydı' : `${k} kaydı`} sil: <b>${when}</b> tarihine kadar (${left} gün) silmezsen en eski ${k === 1 ? 'kaydın' : `${k} kaydın`} kendiliğinden silinir.`,
    `Your account has <b>${n} save slots</b> and you have <b>${count} saves</b>. Delete ${k === 1 ? 'one save' : `${k} saves`} you don't need: if you don't by <b>${when}</b> (${left} ${left === 1 ? 'day' : 'days'}), your oldest ${k === 1 ? 'save is' : `${k} saves are`} deleted automatically.`,
  );
}

/** Kaydın bilgi satırı: harita, tarih, oyun süresi, düşman, para, yapı (html). */
export function saveInfo(m: SaveMeta): string {
  return `${m.v === 2 && m.mapId ? `${esc(mapById(m.mapId).name)} ${(m.mapSize ?? MAP_BASE) / 1000} km · ` : `<b class="warn-ink">${L('eski harita', 'old map')}</b> · `}${dateFmt.format(m.created)} · ${L('oyun', 'game')} ${fmtTime(m.gameTime)} · ${m.enemies} ${L('düşman', m.enemies === 1 ? 'enemy' : 'enemies')} · ${fmtMoney(m.money)} · ${m.structures} ${L('yapı', 'structures')}`;
}

export class SavesPanel {
  list: SaveMeta[] = [];
  loading = false;
  private confirmDel: string | null = null;
  private confirmSlot: number | null = null;
  private error = '';
  /** Duraklatma menüsü: seçilen yere kaydet (yoksa liste yalnız yükler ve siler). */
  saveTo: ((slot: number) => void) | null = null;
  /** Kaydediliyor (düğmeler kapalı). */
  busy = false;
  /** Kaplumbağa yetmezse: kaplumbağa mağazası (iletiyle). */
  onTurtles: ((note: string) => void) | null = null;
  private renting = false;
  /** İkinci dokunuşu bekleyen kiralama düğmesi (yanlışlıkla kaplumbağa harcanmasın) ve ilk dokunuşun anı. */
  private armed: TurtleItem | '' = '';
  private armAt = 0;
  private armTimer = 0;
  private rentNote = '';
  private rentBad = false;

  constructor(
    private readonly onLoad: (id: string) => void,
    private readonly rerender: () => void,
  ) {}

  async refresh(account: string | null): Promise<void> {
    if (!account) {
      this.list = [];
      return;
    }
    this.loading = true;
    this.error = '';
    try {
      this.list = await listSaves(account);
    } catch (e) {
      this.error = `${L('Kayıtlar okunamadı', 'Could not read saves')}: ${(e as Error).message}`;
      this.list = [];
    }
    this.loading = false;
    this.rerender();
  }

  /** Dolu kayıt yeri sayısı (sekme rozeti). */
  used(): number {
    return slotsOf(this.list, saveSlotCount()).filter(Boolean).length + legacySaves(this.list).length;
  }

  private row(m: SaveMeta | null, slot: number | null): string {
    const dis = this.busy ? 'disabled' : '';
    const n = saveSlotCount();
    let acts = '';
    if (m) {
      acts += `<button class="primary mini" data-sv="load" data-id="${m.id}" ${dis}>${L('Yükle', 'Load')}</button>`;
      acts += this.confirmDel === m.id
        ? `<span class="sv-confirm">${L('Silinsin mi?', 'Delete it?')} <button class="mini danger" data-sv="del-yes" data-id="${m.id}">${L('Sil', 'Delete')}</button><button class="mini" data-sv="del-no">${L('Vazgeç', 'Cancel')}</button></span>`
        : `<button class="mini" data-sv="del" data-id="${m.id}" title="${L('Kaydı sil', 'Delete save')}" ${dis}>${L('Sil', 'Delete')}</button>`;
    }
    if (this.saveTo && slot !== null && slot <= n) {
      if (!m) {
        if (canFill(this.list, n, slot, saveKeepCount())) acts += `<button class="mini sv-put" data-sv="put" data-slot="${slot}" ${dis}>${L('Buraya kaydet', 'Save here')}</button>`;
      }
      else if (this.confirmSlot === slot) {
        acts += `<span class="sv-confirm">${L('Üstüne yazılsın mı?', 'Overwrite it?')} <button class="mini danger" data-sv="put-yes" data-slot="${slot}">${L('Üstüne yaz', 'Overwrite')}</button><button class="mini" data-sv="put-no">${L('Vazgeç', 'Cancel')}</button></span>`;
      } else acts += `<button class="mini sv-put" data-sv="put" data-slot="${slot}" ${dis}>${L('Üstüne yaz', 'Overwrite')}</button>`;
    }
    const head = slot !== null ? `<span class="sv-slot">${slot}</span>` : `<span class="sv-ic">${m?.kind === 'auto' ? '⟳' : '◆'}</span>`;
    // Yer sayısının dışındaki dolu yer: eski hesabın tutulabilecek sayısı içindeyse "eski yer" (yalnız yüklenir), değilse silinmeyi bekler
    const extra = slot !== null && slot > n;
    const old = extra && this.list.length <= saveKeepCount();
    const tag = old
      ? ` <span class="sv-extra sv-old" title="${L('Eski kayıt yeri: yüklenebilir, üstüne yazılamaz. Silersen bu yer kalkar.', 'Old save slot: you can load it but not overwrite it. Deleting it removes the slot.')}">${L('eski yer', 'old slot')}</span>`
      : ` <span class="sv-extra" title="${L('Kayıt yeri sayının dışında: kayıt sayın inmezse silinir', 'Outside your slot count: deleted unless your save count goes down')}">${L('fazla', 'extra')}</span>`;
    // Kiralık kayıt yeri (Zümrüt Kaplumbağa): yer sayısının son yeri, kalan süresiyle
    const until = currentAccount()?.rentUntil ?? null;
    const left = until ? until - Date.now() : 0;
    const rentTag = slot !== null && slot === n && rentActive(until)
      ? ` <span class="sv-extra sv-rent" title="${L('Kaplumbağayla kiralanan yer: süre dolunca kayıt silinmez, açılır ama üstüne yazılmaz.', 'Slot rented with turtles: when it expires the save is kept; you can load it but not overwrite it.')}">${L('kiralık', 'rented')} · ${left >= 86_400_000 ? L(`${Math.floor(left / 86_400_000)} gün`, `${Math.floor(left / 86_400_000)} d`) : L(`${Math.max(1, Math.floor(left / 3_600_000))} sa`, `${Math.max(1, Math.floor(left / 3_600_000))} h`)}</span>`
      : '';
    const locked = !!m?.sandbox && !sandboxAccess(accountTier());
    const sb = m?.sandbox
      ? ` <span class="sv-sandbox${locked ? ' lock' : ''}"${locked ? ` title="${L('Sandbox kayıtları 2. ve 3. seviyeyle açılır', 'Sandbox saves open with level 2 or 3')}"` : ''}>${locked ? L('Sandbox, kilitli', 'Sandbox, locked') : 'Sandbox'}</span>`
      : '';
    const main = m
      ? `<b>${m.kind === 'auto' ? '<span class="sv-auto">⟳</span> ' : ''}${esc(m.title)}${sb}</b>${extra ? tag : ''}${rentTag}${m.pending ? ` <span class="sv-pending" title="${L('Bağlantı gelince buluta yüklenecek', 'Will upload to the cloud when online')}">${L('bu cihazda', 'on this device')}</span>` : ''}
          <small>${saveInfo(m)}</small>`
      : `<b class="muted">${L('Boş', 'Empty')}</b>${rentTag}${slot === n ? `<small>${L('Otomatik kayıt önce bu yere yazılır.', 'Autosave goes to this slot first.')}</small>` : ''}`;
    return `<div class="sv-row ${m ? m.kind : 'empty'}${extra && !old ? ' sv-over' : ''}">${head}<div class="sv-main">${main}</div><div class="sv-act">${acts}</div></div>`;
  }

  html(): string {
    if (this.loading && !this.list.length) return `<p class="muted">${L('Kayıtlar yükleniyor…', 'Loading saves…')}</p>`;
    if (this.error) return `<p class="login-err">${esc(this.error)}</p>`;
    const n = saveSlotCount();
    const slots = slotsOf(this.list, n);
    const legacy = legacySaves(this.list).sort((a, b) => b.created - a.created);
    const by = savesCleanupBy();
    const count = slots.filter(Boolean).length + legacy.length;
    const full = count >= n;
    let out = '';
    const keep = saveKeepCount();
    if (by && count > keep) out += `<div class="sv-warn">${overText(n, count, by, keep)}</div>`;
    if (this.saveTo && full) {
      out += `<div class="sv-warn">${L(
        'Bütün kayıt yerleri dolu. Birinin üstüne yazabilir ya da birini silip yer açabilirsin.',
        'All save slots are full. Overwrite one, or delete one to make room.',
      )}</div>`;
    }
    // Temizlenecek eski kayıtlar önce: telefonda boş yerlerin altında kalıp görünmesinler
    if (legacy.length) {
      out += `<h3 class="sv-legacy-h">${L('Eski kayıtlar', 'Old saves')} <small class="muted">${L('kayıt yerlerinden önce', 'from before save slots')}</small></h3>
        <div class="sv-list">${legacy.map((m) => this.row(m, null)).join('')}</div>
        <h3 class="sv-legacy-h">${L('Kayıt yerleri', 'Save slots')}</h3>`;
    }
    out += `<div class="sv-list">${slots.map((m, i) => this.row(m, i + 1)).join('')}</div>`;
    out += this.rentBox();
    if (!this.list.length && !this.saveTo) {
      out += `<p class="muted small">${L(
        'Oyunda Menü → <b>Kaydet</b> ile bir yer seçip kaydedebilirsin; oyun her 5 dakikada otomatik de kaydedilir.',
        'In game, use Menu → <b>Save</b> and pick a slot; the game also autosaves every 5 minutes.',
      )}</p>`;
    }
    return out;
  }

  /**
   * Ek kayıt yeri kiralama (Zümrüt Kaplumbağa; 2026-12-11, kullanıcı: kiralama kayıtların yerinde, kaplumbağa penceresinde değil).
   * Yalnız ana sitede ve hesapla. Aynı anda bir kiralık yer; yeni kiralama süreyi uzatır; süre dolunca kayıt "eski yer" olur.
   */
  private rentBox(): string {
    const acc = currentAccount();
    if (!TURTLES_ON || !acc) return '';
    const until = acc.rentUntil ?? null;
    const now = Date.now();
    const on = rentActive(until, now);
    const left = on ? until! - now : 0;
    const d = Math.floor(left / 86_400_000);
    const h = Math.floor((left % 86_400_000) / 3_600_000);
    const lt = d > 0 ? L(`${d} gün ${h} saat`, `${d} d ${h} h`) : L(`${Math.max(1, h)} saat`, `${Math.max(1, h)} h`);
    const status = on
      ? L(`Kiralık yerin var: <b>${lt}</b> kaldı.`, `You have a rented slot: <b>${lt}</b> left.`)
      : acc.rentEver
        ? L('Kiralık yerinin süresi doldu; içindeki kayıt duruyor (açılır, üstüne yazılmaz).', 'Your rented slot has expired; its save is kept (you can load it, not overwrite it).')
        : L('Kaplumbağayla bir kayıt yeri daha kirala.', 'Rent one more save slot with turtles.');
    const dis = this.renting || this.busy ? 'disabled' : '';
    const opt = (item: TurtleItem, name: string) => {
      const arm = this.armed === item;
      return `<button class="mini sv-rent-opt${arm ? ' arm' : ''}" data-sv="rent" data-item="${item}" ${dis}><span>${arm ? L('Onayla', 'Confirm') : on ? L(`${name} uzat`, `Extend ${name}`) : name}</span>${turtlePrice(TURTLE_ITEMS[item].turtles, 15)}</button>`;
    };
    return `<div class="sv-rentbox"><div class="sv-rent-h"><b>${on ? L('Kiralık kayıt yeri', 'Rented save slot') : L('Ek kayıt yeri', 'Extra save slot')}</b><span>${status}</span></div>
      ${this.rentNote ? `<p class="sv-rent-note${this.rentBad ? ' bad' : ''}">${esc(this.rentNote)}</p>` : ''}
      <div class="sv-rent-opts">${opt('slot7', L('1 hafta', '1 week'))}${opt('slot14', L('2 hafta', '2 weeks'))}${opt('slot30', L('1 ay', '1 month'))}</div>
      <small class="muted">${L('Aynı anda bir kiralık yer olur; yeni kiralama süreyi uzatır. Süre dolunca o yerdeki kayıt silinmez: açılır ama üstüne yazılmaz.', 'You can rent one slot at a time; renting again extends it. When it expires the save in it is not deleted: you can load it but not overwrite it.')}</small></div>`;
  }

  /** Kiralama kutusunu görünür yere kaydır (liste çizildikten sonra). */
  showRent(root: HTMLElement): void {
    root.querySelector('.sv-rentbox')?.scrollIntoView({ block: 'nearest' });
  }

  /** Kirala ya da uzat: sunucu kaplumbağayı düşer; yetmezse kaplumbağa mağazası açılır. */
  private async rent(item: TurtleItem): Promise<void> {
    if (this.renting || !this.confirmed(item)) return;
    this.renting = true;
    this.rentNote = '';
    this.rerender();
    const extend = rentActive(currentAccount()?.rentUntil);
    try {
      await spendTurtles(item);
      const days = TURTLE_ITEMS[item].days;
      this.rentNote = extend ? L(`Kiralık kayıt yeri ${days} gün uzadı.`, `Rented save slot extended by ${days} days.`)
        : L(`Kayıt yeri ${days} günlüğüne senin.`, `The save slot is yours for ${days} days.`);
      this.rentBad = false;
    } catch (e) {
      if (e instanceof ApiError && e.code === 'not_enough_turtles') this.onTurtles?.(e.message);
      else {
        this.rentNote = (e as Error).message;
        this.rentBad = true;
      }
    } finally {
      this.renting = false;
      this.rerender();
    }
  }

  /** İlk dokunuş düğmeyi "Onayla" yapar, ikincisi harcar (4 sn). Bakiye yetmiyorsa sormaz: kaplumbağa mağazası açılacak. */
  private confirmed(item: TurtleItem): boolean {
    if (turtleBalance() < TURTLE_ITEMS[item].turtles) return true;
    const now = performance.now();
    clearTimeout(this.armTimer);
    if (this.armed === item && now - this.armAt >= 400) {
      this.armed = '';
      return true;
    }
    if (this.armed !== item) {
      this.armed = item;
      this.armAt = now;
      this.rerender();
    }
    this.armTimer = window.setTimeout(() => {
      this.armed = '';
      this.rerender();
    }, 4000);
    return false;
  }

  /** Tıklamayı işler; listeyle ilgiliyse true. */
  handle(t: HTMLElement, account: string | null): boolean {
    const b = t.closest<HTMLElement>('[data-sv]');
    if (!b) return false;
    const id = b.dataset.id ?? '';
    const slot = Number(b.dataset.slot);
    switch (b.dataset.sv) {
      case 'rent':
        void this.rent(b.dataset.item as TurtleItem);
        break;
      case 'load':
        this.onLoad(id);
        break;
      case 'del':
        this.confirmDel = id;
        this.confirmSlot = null;
        this.rerender();
        break;
      case 'del-no':
        this.confirmDel = null;
        this.rerender();
        break;
      case 'del-yes':
        this.confirmDel = null;
        void deleteSave(id).then(() => this.refresh(account));
        break;
      case 'put':
        // Boş yere hemen, dolu yere onayla
        if (slotsOf(this.list, saveSlotCount())[slot - 1]) {
          this.confirmSlot = slot;
          this.confirmDel = null;
          this.rerender();
        } else this.saveTo?.(slot);
        break;
      case 'put-no':
        this.confirmSlot = null;
        this.rerender();
        break;
      case 'put-yes':
        this.confirmSlot = null;
        this.saveTo?.(slot);
        break;
    }
    return true;
  }
}
