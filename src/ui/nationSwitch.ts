// Eski harekâtın ülkeye geçişi (2026-12-10, kullanıcı kararı; kural sim/nationSwitch.ts). Ülke seçiminden önce başlamış harekâtın
// kaydı açılınca bir kez sorulur: beş ülke kartı ve "Karışık devam et". Kartta o ülkeye geçince araştırılmış sayılacak uçaklar ve
// filoda yabancı kalacak uçaklar; filosuna en uygun ülke "Önerilen". Seçim harekât için kesindir: ikinci dokunuşla onaylanır.
// Karışık devam edilirse yeniden sorulmaz (kayıtta `setup.mixed`); duraklatma menüsündeki "Ülke seç" pencereyi yeniden açar.
// Pencereyi kapatmak (×, Esc, geri tuşu) kararı erteler: sonraki açılışta yine sorulur. Açıkken simülasyon durur (game.ts tick).

import type { Game } from '../game';
import { NATIONS, nationOf, type NationId } from '../sim/nations';
import { switchPreviews, type SwitchPreview } from '../sim/nationSwitch';
import { originName } from '../sim/aircraft/specs';
import { setTechNation } from '../sim/tech';
import { nationCardHtml } from './nationPick';
import { esc } from './dom';
import { L, count } from '../i18n';
import { XM_LIGHTS } from './xmas';

export class NationSwitch {
  isOpen = false;
  private el: HTMLElement | null = null;
  private sel: NationId = 'uk';
  private best: NationId = 'uk';
  private list: SwitchPreview[] = [];
  /** Seçim onay bekliyor (ikinci dokunuş). */
  private arm = false;

  constructor(private readonly game: Game) {}

  open(): void {
    const w = this.game.world;
    const p = switchPreviews(w, w.playerTeam);
    this.list = p.list;
    this.best = this.sel = p.best;
    this.arm = false;
    if (!this.el) {
      this.el = document.createElement('div');
      this.el.className = 'np-pop ns-pop';
      this.el.addEventListener('click', (e) => this.onClick(e));
      document.body.appendChild(this.el);
    }
    this.isOpen = true;
    this.el.classList.remove('hidden');
    this.render();
  }

  /** Kapat: karar ertelenir (sonraki açılışta yine sorulur). */
  close(): void {
    if (!this.isOpen) return;
    this.isOpen = false;
    this.el?.classList.add('hidden');
  }

  private onClick(e: Event): void {
    const t = e.target as HTMLElement;
    if (t === this.el) return;
    const b = t.closest<HTMLElement>('[data-ns]');
    if (!b) return;
    const w = this.game.world;
    switch (b.dataset.ns) {
      case 'nat':
        this.sel = b.dataset.v as NationId;
        this.arm = false;
        this.render();
        return;
      case 'close':
        this.close();
        return;
      case 'mixed':
        if (w.setup) this.game.issue({ op: 'nationMixed' });
        this.close();
        this.game.toast(L('Harekât karışık ağaçla sürüyor. Ülke seçmek istersen: Menü → Ülke seç.', 'The campaign carries on with the mixed tree. To choose a nation later: Menu → Choose nation.'));
        return;
      case 'go':
        this.arm = true;
        this.render();
        return;
      case 'cancel':
        this.arm = false;
        this.render();
        return;
      case 'confirm': {
        const n = nationOf(this.sel)!;
        const pv = this.list.find((x) => x.nation === n.id)!;
        const r = this.game.issue({ op: 'nation', nation: n.id });
        // çok oyunculu: sonuç sonra gelir
        this.close();
        if (!r.ok) return;
        setTechNation(n.id);
        this.game.afterNationSwitch();
        const name = originName(n.origin);
        const planes = r.planes ?? 0;
        const foreign = pv.foreign > 0
          ? L(` Filondaki ${pv.foreign} yabancı uçak uçmaya devam ediyor; yenisi üretilmez.`, ` The ${count(pv.foreign, 'foreign aircraft', 'foreign aircraft')} in your fleet keep flying; no new ones can be built.`)
          : '';
        const refund = (r.refund ?? 0) > 0 ? L(` Süren uçak araştırmasının parası geri verildi.`, ` The running aircraft research was refunded.`) : '';
        this.game.toast(L(`Artık ${name} olarak oynuyorsun: ${planes} uçak araştırılmış sayıldı.${foreign}${refund}`,
          `You now play as ${name}: ${count(planes, 'aircraft counts', 'aircraft count')} as researched.${foreign}${refund}`));
        return;
      }
    }
  }

  private render(): void {
    if (!this.el) return;
    const sel = nationOf(this.sel)!;
    const cards = NATIONS.map((n) => {
      const p = this.list.find((x) => x.nation === n.id)!;
      const info = `<small>${L(`${p.planes} / ${p.tree} uçak hazır`, `${p.planes} / ${p.tree} aircraft ready`)}</small>
        <span class="np-st"><i>${L('Filoda yabancı', 'Foreign in fleet')}</i>${p.foreign} / ${p.fleet}</span>`;
      return nationCardHtml(n, n.id === this.sel, 'data-ns="nat"', info, n.id === this.best ? esc(L('Önerilen', 'Suggested')) : '');
    }).join('');
    const name = esc(originName(sel.origin));
    const foot = this.arm
      ? `<span class="ns-warn">${L(`Bu harekât ${name} olarak sürecek; geri alınamaz.`, `This campaign will carry on as ${name}; this cannot be undone.`)}</span>
        <button data-ns="cancel">${L('Vazgeç', 'Cancel')}</button><button class="primary" data-ns="confirm">${L('Onayla', 'Confirm')}</button>`
      : `<span class="muted small">${L('Hava savunması ve mühendislik araştırmaların olduğu gibi kalır.', 'Your air defence and engineering research stay as they are.')}</span>
        <button data-ns="mixed">${L('Karışık devam et', 'Carry on mixed')}</button><button class="primary" data-ns="go">${L(`${name} ile devam et`, `Carry on as ${name}`)}</button>`;
    this.el.innerHTML = `<div class="np-card ns-card" role="dialog" aria-label="${L('Ülke seçimi geldi', 'Nations have arrived')}">${XM_LIGHTS}
      <div class="np-head"><h3>${L('Ülke seçimi geldi', 'Nations have arrived')}</h3>
        <button class="icon" data-ns="close" title="${L('Sonra karar ver', 'Decide later')}">×</button></div>
      <p class="ns-note"><span class="ns-long">${L(
        'Bu harekât ülke seçiminden önce başladı. Bir ülke seçersen araştırman o ülkenin uçaklarına çevrilir: her sınıfta (avcı, saldırı, bombardıman; pervaneli ve jet ayrı) ulaştığın basamağa dek açılır. Botlar da birer ülke alır. Yabancı uçakların uçmaya devam eder ama yenisi üretilmez.',
        'This campaign began before nations. If you choose one, your research turns into that nation’s aircraft: in each class (fighter, attack, bomber; piston and jet apart) they open up to the step you reached. The bots take a nation each too. Your foreign aircraft keep flying, but no new ones can be built.',
      )}</span><span class="ns-short">${L(
        'Harekât ülke seçiminden önce başladı. Ülke seçersen araştırman o ülkenin uçaklarına çevrilir, botlar da ülke alır; yabancı uçakların uçar ama yenisi üretilmez.',
        'This campaign began before nations. Choose one and your research turns into its aircraft; the bots take nations too. Foreign aircraft keep flying, but no new ones are built.',
      )}</span></p>
      <div class="np-row">${cards}</div>
      <div class="np-foot">${foot}</div>
    </div>`;
  }
}
