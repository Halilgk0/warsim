// Duraklatma menüsü (Esc ya da ☰ Menü): devam, elle kayıt, kayıtlar, ayarlar (ses, görünüm), ana menüye dönüş.
// Açıkken oyun durur; kapanınca önceki hıza döner.

import type { Game } from '../game';
import { NAME_MAX, currentAccount } from '../persist';
import { SavesPanel } from './savesList';
import { mapById } from '../sim/maps';
import { SCENARIOS } from '../sim/scenarios';
import { $, esc, fmtTime } from './dom';
import { L } from '../i18n';
import type { Sandbox, SandboxKey } from '../sim/world';
import { fmtMoney } from '../sim/economy';
import { canSwitch } from '../sim/nationSwitch';
import { XM_LIGHTS, attachSnow } from './xmas';
import { mark, type Mark } from './sandboxScene';
import { SB_KEYS } from './sandboxMatch';
import { QUESTS_ON } from '../questTracker';
import { questsReady } from './quests';
import { TEAM_SITES } from '../sim/mapData';
import { nationName } from './lobby';

type View = 'main' | 'saves' | 'slots' | 'exit' | 'leave';

export class PauseMenu {
  isOpen = false;
  private el = $('pausemenu');
  private view: View = 'main';
  /** Son çizilen görünüm: aynısı yeniden çizilince kartın kaydırması korunur. */
  private drawnView: View | null = null;
  /** Menü kapanınca dönülecek oyun hızı (öğretici konu listesi de bunu kullanır). */
  resumeScale = 1;
  private busy = false;
  private msg = '';
  private title = '';
  /** Kayıttan sonra ana menüye dön (Kaydet ve çık). */
  private exitAfter = false;
  readonly saves: SavesPanel;

  constructor(private readonly game: Game) {
    this.saves = new SavesPanel((id) => void this.game.openSaveFrom(this.saves.list, this.saves.list.find((m) => m.id === id), () => void this.game.loadSave(id)), () => this.render());
    // Kiralık kayıt yerine kaplumbağa yetmezse kaplumbağa mağazası
    this.saves.onTurtles = (note) => this.game.turtles.open(note);
    this.saves.saveTo = (slot) => void this.save(slot);
    this.el.addEventListener('click', (e) => this.onClick(e));
    this.el.addEventListener('input', (e) => {
      const t = e.target as HTMLInputElement;
      if (t.name === 'stitle') this.title = t.value;
    });
    this.el.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.target as HTMLElement).matches('input[name="stitle"]') && this.view === 'main') this.showSlots(false);
      else if (e.key === 'Escape') this.close();
      e.stopPropagation();
    });
  }

  open(): void {
    if (this.game.mode !== 'play' || this.isOpen) return;
    this.isOpen = true;
    this.busy = false;
    // "Devam et" oyunu her zaman yürütür: oyun zaten duraklatılmışken açılan menü eskiden 0'ı saklıyordu, Devam et oyunu
    // durmuş bırakıyor, Esc menüyü yeniden açıyordu (2026-12-04, oyuncu bildirimi #56: "duraklatınca bir daha devam etmiyor")
    this.resumeScale = this.game.timeScale || this.game.lastScale;
    // Çok oyunculu oyun menü açıkken de sürer (öbürleri oynuyor)
    if (!this.game.session) this.game.setTimeScale(0);
    this.view = 'main';
    this.msg = '';
    this.title = this.game.defaultSaveTitle();
    this.el.classList.remove('hidden');
    this.render();
  }

  /** Kayıtlar, kiralama kutusu görünür (kayıt yeri tanıtımından, ads.ts). */
  openSaves(): void {
    this.open();
    if (!this.isOpen) return;
    this.view = 'saves';
    this.render();
    void this.saves.refresh(currentAccount()?.key ?? null).then(() => this.saves.showRent(this.el));
  }

  /** resume: önceki hıza dön (ana menüye çıkarken ya da kayıt yüklenirken false). */
  close(resume = true): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el.classList.add('hidden');
    if (resume && !this.game.session) this.game.setTimeScale(this.resumeScale);
  }

  /** Kayıt yeri seçimi (Kaydet ya da Kaydet ve çık). */
  private showSlots(exitAfter: boolean): void {
    this.exitAfter = exitAfter;
    this.view = 'slots';
    this.render();
    void this.saves.refresh(currentAccount()?.key ?? null);
  }

  /** Seçilen yere elle kayıt; dolu yerin onayı listede alınır. */
  private async save(slot: number): Promise<void> {
    if (this.busy || !currentAccount()) return;
    this.busy = this.saves.busy = true;
    this.render();
    const ok = await this.game.saveNow('manual', this.title.trim() || this.game.defaultSaveTitle(), slot);
    this.busy = this.saves.busy = false;
    if (ok && this.exitAfter) {
      this.game.exitToMenu();
      return;
    }
    this.msg = ok ? L(`Kaydedildi (${slot}. yer).`, `Saved (slot ${slot}).`) : L('Kaydedilemedi.', 'Could not save.');
    if (ok) {
      this.title = this.game.defaultSaveTitle();
      this.view = 'main';
    }
    this.render();
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) {
      this.close();
      return;
    }
    const acc = currentAccount();
    if ((this.view === 'saves' || this.view === 'slots') && this.saves.handle(t, acc?.key ?? null)) return;
    const b = t.closest<HTMLElement>('[data-pm]');
    if (!b) return;
    const g = this.game;
    switch (b.dataset.pm) {
      case 'resume':
        this.close();
        return;
      case 'save':
        this.showSlots(false);
        return;
      case 'login':
        g.login.open((a, created) => {
          this.msg = created
            ? L(`Hesap oluşturuldu (${a.name}). Artık kaydedebilirsin.`, `Account created (${a.name}). You can save now.`)
            : L(`Giriş yapıldı: ${a.name}.`, `Logged in: ${a.name}.`);
          this.render();
        });
        return;
      case 'profile':
        void g.profile.open();
        return;
      case 'quests':
        g.questBox.open(true);
        return;
      case 'saves':
        this.view = 'saves';
        this.render();
        void this.saves.refresh(acc?.key ?? null);
        return;
      case 'settings':
        g.modals.open('settings');
        return;
      case 'feedback':
        g.feedback.open();
        return;
      case 'nation':
        // Ülke seçiminden önceki harekât: ülkeye geçiş penceresi (ui/nationSwitch.ts; açıkken oyun durur)
        this.close();
        g.nationSwitch.open();
        return;
      case 'tutorial':
        // Konu listesi: istenen konu bu harekâtın içinde (2026-11-13; eskiden baştan başlardı)
        this.close(false);
        g.tutorial.openTopics(this.resumeScale);
        return;
      case 'back':
        this.view = 'main';
        this.render();
        return;
      case 'exit':
        // Kaydedilmiş ve sonradan ilerlemedi ise doğrudan çık
        if (!g.unsavedProgress()) g.exitToMenu();
        else {
          this.view = 'exit';
          this.render();
        }
        return;
      case 'exit-save':
        this.showSlots(true);
        return;
      case 'exit-now':
        g.exitToMenu();
        return;
      case 'room-leave':
        this.view = 'leave';
        this.render();
        return;
      case 'room-leave-now':
        // Oyunu yöneten cihaz çıkarken odayı kaydeder (en çok birkaç saniye)
        if (this.busy) return;
        this.busy = true;
        this.render();
        void g.leaveRoom();
        return;
      case 'sb': {
        // Basic sandbox mode: süre anahtarı (yalnız oyuncu; kayda yazılır)
        const sb = g.world.teams[g.playerTeam]?.sandbox;
        const k = b.dataset.v as SandboxKey;
        if (sb && SB_KEYS.includes(k)) g.issue({ op: 'sandbox', key: k, on: !sb[k] });
        this.render();
        return;
      }
      case 'refill':
        // Kasa başta girilen paraya tamamlanır (Hazine penceresindeki düğmeyle aynı)
        g.issue({ op: 'refill' });
        this.render();
        return;
    }
  }

  /**
   * Basic sandbox mode: inşaat, araştırma, üretim ve onarım sürelerini kaldıran anahtarlar; sınırsız yakıt ve mermi
   * (2026-12-14), personel kuralı ve kasayı yenileme (2026-12-15). Maç kuralları (bedava, oyun sonu, hız, saat, mevsim, botlar,
   * dönem) başlarken seçilir, burada değişmez.
   */
  private sandboxHtml(sb: Sandbox | undefined): string {
    if (!sb) return '';
    const w = this.game.world;
    const me = this.game.playerTeam;
    const to = w.refillTo(me);
    const full = to !== null && w.teams[me].money >= to;
    const refill = to === null ? '' : `<button class="pm-refill" data-pm="refill" ${full ? 'disabled' : ''}>${mark('coin')}<span>${L('Kasayı yenile', 'Refill treasury')}</span><small>${
      full ? L(`dolu: ${fmtMoney(w.teams[me].money)}`, `full: ${fmtMoney(w.teams[me].money)}`) : `${fmtMoney(w.teams[me].money)} › ${fmtMoney(to)}`}</small></button>`;
    const sw = (k: SandboxKey, m: Mark, label: string, on = L('anında', 'instant')) =>
      `<button class="${sb[k] ? 'on' : ''}" data-pm="sb" data-v="${k}" aria-pressed="${!!sb[k]}">${mark(m)}<span>${label}</span><small>${sb[k] ? on : L('normal', 'normal')}</small></button>`;
    return `<div class="pm-sb"><div class="pm-sb-head">Basic sandbox <span class="muted small">${L('Yalnız senin için', 'Only for you')}</span></div>
      <div class="pm-sb-row">${sw('build', 'hammer', L('İnşaat', 'Build'))}${sw('research', 'flask', L('Araştırma', 'Research'))}${sw('produce', 'plant', L('Üretim', 'Production'))}${sw('repair', 'wrench', L('Onarım', 'Repair'))}</div>
      <div class="pm-sb-row two">${sw('supply', 'can', L('Yakıt ve mermi', 'Fuel and ammo'), L('sınırsız', 'unlimited'))}${sw('noCrew', 'crew', L('Personel', 'Personnel'), L('gerekmez', 'not needed'))}</div>${
        refill ? `<div class="pm-sb-row one">${refill}</div>` : ''}</div>`;
  }

  /** Çok oyunculu oyunda menü: oyun durmaz, kayıt yok (odayı oyunu yöneten cihaz kaydeder); oyuncular ve durumları. */
  private roomHtml(): string {
    const g = this.game;
    const s = g.session!;
    const w = g.world;
    const rows = s.start.players.map((p, seat) => {
      const on = s.playingNow.has(p.id);
      const state = on ? L('oynuyor', 'playing') : w.teams[seat]?.shield ? L('ayrıldı, üsleri korumada', 'left, bases protected') : L('ayrıldı', 'left');
      return `<div class="pm-room-row" style="--tc:${TEAM_SITES[seat]?.color ?? '#888'}"><b>${esc(p.name)}${seat === s.seat ? ` <span class="me">${L('(sen)', '(you)')}</span>` : ''}</b>
        <small>${esc(nationName(p.nation))}</small><small class="${on ? 'on' : ''}">${state}</small></div>`;
    }).join('');
    const bots = s.start.settings.bots;
    return `<h2>${esc(s.room.name)}</h2>
      <p class="muted small">${L('Çok oyunculu', 'Multiplayer')} · ${esc(mapById(w.mapId).name)} ${w.mapSize / 1000} km · ${L('oyun süresi', 'game time')} ${fmtTime(w.playTime)}${bots ? ` · ${L(`${bots} bot`, `${bots} bot${bots > 1 ? 's' : ''}`)}` : ''}</p>
      <div class="pm-col">
        <button class="primary big" data-pm="resume">${L('Oyuna dön', 'Back to the game')} <small class="kbd">Esc</small></button>
      </div>
      <p class="muted small pm-last">${L('Menü açıkken oyun durmaz. Oda kendini kaydeder.', 'The game keeps running while the menu is open. The room saves itself.')}</p>
      <div class="pm-room">${rows}</div>
      <div class="pm-col">
        <button data-pm="settings">${L('Ayarlar (ses, görünüm)', 'Settings (sound, display)')}</button>
        <button data-pm="feedback">${L('Geri bildirim gönder', 'Send feedback')}</button>
        <button data-pm="room-leave">${L('Odadan çık', 'Leave the room')}</button>
      </div>`;
  }

  render(): void {
    if (!this.isOpen) return;
    const g = this.game;
    const w = g.world;
    const acc = currentAccount();
    // Öğretici harekât içindir (it dalaşı ve saldırı senaryolarında hangar boş, kurulacak görev yok)
    const tutorial = (SCENARIOS.find((s) => s.id === g.scenarioId)?.group ?? 'harekat') === 'harekat';
    let body = '';
    if (this.view === 'saves' || this.view === 'slots') {
      // "Kaydet": yer seçilir (her yerde Buraya kaydet / Üstüne yaz); "Kayıtlar": yalnız yükle ve sil
      const slots = this.view === 'slots';
      const saveTo = this.saves.saveTo;
      if (!slots) this.saves.saveTo = null;
      const head = slots ? (this.exitAfter ? L('Kaydet ve çık', 'Save and quit') : L('Kaydet', 'Save')) : L('Kayıtlar', 'Saves');
      body = `<div class="pm-head"><button class="icon" data-pm="back" title="${L('Geri', 'Back')}">‹</button><h2>${head}</h2></div>
        ${slots
          ? `<p class="muted small">${L('Bir kayıt yeri seç. Dolu yerin üstüne yazmadan önce sorulur.', 'Pick a save slot. You are asked before a full slot is overwritten.')}</p>
            <div class="pm-save"><input name="stitle" maxlength="${NAME_MAX * 2}" value="${esc(this.title)}" placeholder="${L('Kayıt adı', 'Save name')}" ${this.busy ? 'disabled' : ''}></div>`
          : `<p class="muted small">${L('Yüklenen kayıt şu anki oyunun yerini alır.', 'Loading a save replaces the current game.')}</p>`}
        ${this.busy ? `<div class="mm-note">${L('Kaydediliyor…', 'Saving…')}</div>` : ''}
        ${this.saves.html()}`;
      this.saves.saveTo = saveTo;
    } else if (g.session && this.view === 'leave') {
      const guard = g.session.start.settings.shield !== false;
      body = `<h2>${L('Odadan çık', 'Leave the room')}</h2>
        <p class="muted">${guard
          ? L('Oyun öbür oyuncularla sürer. Sen yokken tarafını kimse yönetmez: üslerin ve yapıların 24 saat hasar almaz, havadaki kolların üsse döner. Odaya kayıtlardan yeniden girebilirsin.', 'The game goes on with the others. Nobody runs your side while you are away: your bases and buildings take no damage for 24 hours and your flights in the air return to base. You can rejoin the room from your saves.')
          : L('Oyun öbür oyuncularla sürer. Sen yokken tarafını kimse yönetmez ve üslerin saldırıya açık kalır. Odaya kayıtlardan yeniden girebilirsin.', 'The game goes on with the others. Nobody runs your side while you are away, and your bases stay open to attack. You can rejoin the room from your saves.')}</p>
        ${this.busy ? `<div class="mm-note">${L('Odadan çıkılıyor…', 'Leaving the room…')}</div>` : ''}
        <div class="pm-col">
          <button class="danger" data-pm="room-leave-now"${this.busy ? ' disabled' : ''}>${L('Odadan çık', 'Leave the room')}</button>
          <button data-pm="back"${this.busy ? ' disabled' : ''}>${L('Vazgeç', 'Cancel')}</button>
        </div>`;
    } else if (g.session) {
      body = this.roomHtml();
    } else if (this.view === 'exit') {
      body = `<h2>${L('Ana menüye dön', 'Back to main menu')}</h2>
        <p class="muted">${acc
          ? L('Son kayıttan sonraki ilerleme kaydedilmedi.', 'Progress since the last save has not been saved.')
          : L('Misafir oyun kaydedilmez: çıkınca bu harekât silinir.', 'Guest games are not saved: this campaign is lost when you leave.')}</p>
        <div class="pm-col">
          ${acc ? `<button class="primary" data-pm="exit-save">${L('Kaydet ve çık', 'Save and quit')}</button>` : ''}
          <button class="${acc ? '' : 'danger'}" data-pm="exit-now">${acc ? L('Kaydetmeden çık', 'Quit without saving') : L('Yine de çık', 'Quit anyway')}</button>
          <button data-pm="back">${L('Vazgeç', 'Cancel')}</button>
        </div>`;
    } else {
      const who = w.playerName ? `${L('Komutan', 'Commander')} ${esc(w.playerName)}` : L('Senaryo', 'Scenario');
      const foes = w.teams.length - 1;
      const last = g.lastSave
        ? L(`Son kayıt ${g.ago(g.lastSave.real)}`, `Last saved ${g.ago(g.lastSave.real)}`) + ` (${g.lastSave.kind === 'auto' ? L('otomatik', 'auto') : L('elle', 'manual')})`
        : L('Bu oyun henüz kaydedilmedi', 'This game has not been saved yet');
      const auto = acc ? L(` · sıradaki otomatik kayıt ≈ ${Math.max(0, Math.ceil(g.autosaveLeft() / 60))} dk`, ` · next autosave ≈ ${Math.max(0, Math.ceil(g.autosaveLeft() / 60))} min`) : '';
      // Günlük görevler (hesapla): anahtarı alınabilecek görev sayısı düğmede
      const ready = acc && QUESTS_ON ? questsReady() : 0;
      const saveBlock = acc
        ? `<div class="pm-save">
            <input name="stitle" maxlength="${NAME_MAX * 2}" value="${esc(this.title)}" placeholder="${L('Kayıt adı', 'Save name')}" ${this.busy ? 'disabled' : ''}>
            <button class="primary" data-pm="save" ${this.busy ? 'disabled' : ''}>${L('Kaydet…', 'Save…')}</button>
          </div>`
        : `<div class="pm-guest"><span>${L('Misafir oyun kaydedilmez.', 'Guest games are not saved.')}</span><button data-pm="login">${L('Giriş yap ve kaydet', 'Log in and save')}</button></div>`;
      body = `<h2>${L('Duraklatıldı', 'Paused')}</h2>
        <p class="muted small">${who} · ${esc(mapById(w.mapId).name)} ${w.mapSize / 1000} km · ${L('oyun süresi', 'game time')} ${fmtTime(w.playTime)}${foes > 0 ? ` · ${foes} ${L('düşman', foes === 1 ? 'enemy' : 'enemies')}` : ''}${acc ? ` · ${L('hesap', 'account')} ${esc(acc.name)}` : ''}</p>
        ${this.msg ? `<div class="mm-note">${esc(this.msg)}</div>` : ''}
        <div class="pm-col">
          <button class="primary big" data-pm="resume">${L('Devam et', 'Resume')} <small class="kbd">Esc</small></button>
        </div>
        ${saveBlock}
        <p class="muted small pm-last">${last}${auto}</p>
        ${this.sandboxHtml(w.teams[g.playerTeam]?.sandbox)}
        <div class="pm-col">
          ${acc && QUESTS_ON ? `<button class="pm-quests" data-pm="quests"${ready ? ` title="${L(`${ready} anahtar hazır`, ready === 1 ? '1 key ready' : `${ready} keys ready`)}"` : ''}>${L('Günlük görevler', 'Daily quests')}${ready ? `<i class="pm-qb-n" aria-hidden="true">${ready}</i>` : ''}</button>` : ''}
          ${acc ? `<button data-pm="saves">${L('Kayıtlar', 'Saves')}</button><button data-pm="profile">${L('Profil ve skorlar', 'Profile and scores')}</button>` : ''}
          ${g.scenarioId === 'kampanya' && canSwitch(w, g.playerTeam) ? `<button data-pm="nation">${L('Ülke seç', 'Choose nation')}</button>` : ''}
          <button data-pm="settings">${L('Ayarlar (ses, görünüm)', 'Settings (sound, display)')}</button>
          ${tutorial ? `<button data-pm="tutorial">${L('Öğretici', 'Tutorial')}</button>` : ''}
          <button data-pm="feedback">${L('Geri bildirim gönder', 'Send feedback')}</button>
          <button data-pm="exit">${L('Ana menüye dön', 'Back to main menu')}</button>
        </div>`;
    }
    // Aynı görünüm yeniden çizilince kart kaydırıldığı yerde kalsın (kayıt listesinin altındaki kiralama kutusu)
    const prev = this.el.querySelector<HTMLElement>('.pm-card');
    const keepScroll = prev && this.drawnView === this.view ? prev.scrollTop : 0;
    this.el.innerHTML = `<div class="pm-card">${XM_LIGHTS}${body}</div>`;
    this.drawnView = this.view;
    if (keepScroll) (this.el.firstChild as HTMLElement).scrollTop = keepScroll;
    // Yılbaşı süsü (erken erişim): kartın arkasında kar
    attachSnow(this.el, this.el.firstChild);
  }
}
