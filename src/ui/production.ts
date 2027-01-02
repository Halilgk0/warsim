// Üretim menüsü ve yuva seçimi. Fabrika uzun satırlar hâlinde uçak ve topları listeler: model, ad, ikonlu bilgiler, serviste, bantta ve
// üretim çubuğu. Açılmamışlar gri ve kilitli. Yuva penceresi depodaki topları gösterir, seçilen yuvaya takar.
//
// Pencere açıkken yalnız değişen hücreler güncellenir (`data-cell`): bütün listeyi yeniden çizmek basılan düğmeyi kaçırıyordu.

import type { Game } from '../game';
import type { Structure } from '../sim/structures/structure';
import { SPEC_LIST, type AircraftSpec } from '../sim/aircraft/specs';
import { AA_WEAPONS, AA_WEAPON_ORDER, MISSILE_VEHICLES_PER_BASE, type AAWeaponDef, type AAWeaponId, gunBuildTime, practicalPerMin } from '../sim/structures/airDefense';
import { aircraftNode, techVisible } from '../sim/tech';
import { inNation } from '../sim/nations';
import { MAINT_CREW, aircraftPrice, disposeRefund, fmtMoney, gunRefund } from '../sim/economy';
import { QUEUE_MAX, stallText } from '../sim/structures/factory';
import { settings } from './settings';
import { bar, esc, fmtDur, jobDur, nf } from './dom';
import { L, LOCALE } from '../i18n';

const nf1 = new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 1 });

export type FactoryTab = 'ucak' | 'top';

// Küçük çizgi ikonlar: dil bağımsız, her tarayıcıda aynı görünür
const svg = (d: string) => `<svg class="prd-i" viewBox="0 0 16 16" aria-hidden="true"><path d="${d}"/></svg>`;
const ICON = {
  speed: svg('M2 12a6 6 0 1 1 12 0M8 12l3.5-5'),
  climb: svg('M8 14V3M4 7l4-4 4 4'),
  ceiling: svg('M2 3h12M8 14V6M5 9l3-3 3 3'),
  gun: svg('M2 8h9M11 5v6l3-1.5v-3zM5 8v4'),
  range: svg('M2 8h12M2 5v6M14 5v6'),
  rate: svg('M3 4v8M7 4v8M11 4v8M14 6v4'),
  shell: svg('M5 14V7l3-5 3 5v7z'),
  time: svg('M8 2a6 6 0 1 0 0 12A6 6 0 0 0 8 2M8 5v3l2 2'),
  lock: svg('M4 7h8v7H4zM5.5 7V5a2.5 2.5 0 0 1 5 0v2'),
  person: svg('M8 2.5a2.3 2.3 0 1 0 0 4.6a2.3 2.3 0 1 0 0-4.6M3.5 14c0-2.8 2-4.6 4.5-4.6s4.5 1.8 4.5 4.6'),
};
const info = (icon: string, text: string, title: string) => `<span class="prd-ic" title="${esc(title)}">${icon}${esc(text)}</span>`;

/** Toplu üretim: satır başına seçili adet (pencere kapanınca da kalır). */
const qty = new Map<string, number>();

export function changeQty(id: string, delta: number): void {
  qty.set(id, Math.max(1, Math.min(QUEUE_MAX, (qty.get(id) ?? 1) + delta)));
}

export const qtyOf = (id: string): number => qty.get(id) ?? 1;

/**
 * Adet seçici ve üret düğmesi: düğmede toplam fiyat ve (uçakta, personel kuralı açıkken) bakım personeli. Bant yeri, para
 * ya da boşta personel yetmiyorsa kapalı görünür ama dokunuşu alır: dokununca nedeni uyarı olarak çıkar (telefonda
 * title görünmez; modals.ts). `crew`: boştaki kişi (top için ya da kural kapalıyken sınırsız).
 */
function buildControls(id: string, act: string, price: number, money: number, econ: boolean, room: number, crew = Infinity, limit?: { left: number; why: string }): string {
  const n = qtyOf(id);
  const total = price * n;
  const people = Number.isFinite(crew) ? n * MAINT_CREW : 0;
  const can = room >= n && (!econ || money >= total) && crew >= people && (!limit || limit.left >= n);
  const why = limit && limit.left < n ? limit.why : room < n ? L('Bantta yer yok', 'The line is full')
    : econ && money < total ? L('Para yetmiyor', 'Not enough money')
    : L(`Bakım personeli yetmiyor: ${people} kişi gerekli, ${crew} boşta (ev kur)`, `Not enough ground crew: ${people} needed, ${crew} free (build houses)`);
  const tip = people ? L(`Her uçak ${MAINT_CREW} bakım personeli ister`, `Each aircraft needs ${MAINT_CREW} ground crew`) : '';
  return `<div class="prd-qty"><button class="mini" data-act="fab-qty" data-id="${id}" data-d="-1" title="${L('Azalt', 'Fewer')}">−</button><b>${n}</b><button class="mini" data-act="fab-qty" data-id="${id}" data-d="1" title="${L('Artır', 'More')}">+</button></div>
    <button class="mini ${can ? 'primary' : 'off'}" data-act="${act}" data-id="${id}" title="${can ? tip : why}" ${can ? '' : `aria-disabled="true" data-why="${why}"`}>${L('Üret', 'Build')}${econ ? ` · ${fmtMoney(total)}` : ''}${people ? ` · <span class="prd-crew${crew < people ? ' short' : ''}">${ICON.person}${people}</span>` : ''}</button>`;
}

/** Bant sayısı ve son siparişi iptal. */
function lineCell(queued: number, act: string, id: string): string {
  return `<small>${L('Bantta', 'On line')}</small><b>${nf.format(queued)}${queued ? `<button class="prd-x" data-act="${act}" data-id="${id}" title="${L('Son siparişi iptal et', 'Cancel the last order')}">✕</button>` : ''}</b>`;
}

/** Üretim akışı: yalnız üretimi süren satırda, görsel efektler açıksa. */
const rowClass = (running: boolean) => `prd-row${running && settings.map.effects ? ' on' : ''}`;

/** Bir hücre: id'si sabit, içeriği değişince yalnız o yenilenir. */
const cell = (id: string, cls: string, html: string) => `<div class="${cls}" data-cell="${id}">${html}</div>`;

const counter = (label: string, n: number, extra = '') => `<small>${label}</small><b>${nf.format(n)}</b>${extra ? `<small>${extra}</small>` : ''}`;

/** Önceden üretilmiş resim (tools/uretim/gorseller.mjs): telefon model kurmaz, liste metni kısa kalır. */
export const shotUrl = (kind: 'ac' | 'gun', id: string): string => `${import.meta.env.BASE_URL}uretim/${kind}-${id}.webp`;

/** Resmi henüz üretilmemiş (yeni) silahta kırık resim simgesi yerine boş yer kalır. */
const thumbImg = (kind: 'ac' | 'gun', id: string): string =>
  `<img src="${shotUrl(kind, id)}" alt="" loading="lazy" decoding="async" onerror="this.style.visibility='hidden'">`;

function progressCell(progress: number, left: number, waiting: boolean): string {
  if (progress <= 0 && !waiting) return `<span class="prd-idle">—</span>`;
  if (waiting) return `<span class="prd-idle">${L('sırada', 'queued')}</span>`;
  return `${bar(progress * 100, 'var(--accent)', true)}<small>${L(`${fmtDur(left)} kaldı`, `${fmtDur(left)} left`)}</small>`;
}

/** Satış onayı bekleyen tür (ilk dokunuş "Onayla"ya çevirir, 4 sn içinde ikincisi satar). */
export const sellArm = { spec: '', at: 0 };

/** Satış adedi (satır başına; yazılır ya da −/+ ile değişir; gösterirken hazır uçak sayısına kırpılır). */
export const sellQty = new Map<string, number>();

/** Hangarda hazır duran uçak sayısı (satılabilecek). */
export function readyCount(game: Game, team: number, specId: string): number {
  return game.world.airbasesOf(team).reduce((a, b) => a + b.inventory.filter((x) => x.specId === specId && x.status === 'ready').length, 0);
}

/**
 * Satış satırı (2026-11-27): −, adet kutusu (yazılabilir), +, "Sat · +kr" düğmesi; iki dokunuşla onay. Yalnız hangarda hazır
 * uçak varsa. Geri dönen para üretim maliyetinin üçte biri (hasar ve yıpranma fark etmez). each 0: "her şey bedava" maçta para
 * dönmez, düğmede tutar yazmaz.
 */
function sellControls(id: string, avail: number, each: number, kind: SellKind, title: string): string {
  if (!avail) return '';
  const key = sellKey(kind, id);
  const n = Math.max(1, Math.min(avail, sellQty.get(key) ?? 1));
  const armed = sellArm.spec === key && performance.now() - sellArm.at < 4000;
  const at = `data-id="${id}" data-kind="${kind}"`;
  return `<div class="prd-qty"><button class="mini" data-act="sell-qty" ${at} data-d="-1" title="${L('Azalt', 'Fewer')}">−</button><input class="prd-num" type="number" inputmode="numeric" min="1" max="${avail}" value="${n}" data-act="sell-n" ${at} aria-label="${L('Satılacak adet', 'Number to sell')}"><button class="mini" data-act="sell-qty" ${at} data-d="1" title="${L('Artır', 'More')}">+</button></div>
    <button class="mini prd-sellb${armed ? ' armed' : ''}" data-act="fab-sell" ${at} title="${title}">${armed ? L('Onayla', 'Confirm') : each ? L('Sat', 'Sell') : L('Elden çıkar', 'Scrap')}${each ? ` · +${fmtMoney(each * n)}` : ''}</button>`;
}

/** Satış türü: uçak (hangarda hazır) ya da top (depoda). */
export type SellKind = 'ac' | 'gun';
/** Satış adedi ve onay anahtarı (uçak ve top kimlikleri ayrı tutulur). */
export const sellKey = (kind: SellKind, id: string): string => (kind === 'gun' ? `gun:${id}` : id);

function aircraftRow(game: Game, s: Structure, sp: AircraftSpec): string {
  const w = game.world;
  const team = w.teams[s.team];
  const f = s.factory!;
  const open = team.research.hasAircraft(sp.id);
  const key = `ac-${sp.id}`;
  const icons = [
    info(ICON.speed, `${nf.format(sp.vMax * 3.6)} km/${L('sa', 'h')}`, L('Azami hız', 'Top speed')),
    info(ICON.climb, `${nf1.format(sp.climbRate)} m/${L('sn', 's')}`, L('Tırmanma', 'Climb')),
    info(ICON.ceiling, `${nf1.format(sp.ceiling / 1000)} km`, L('Servis tavanı', 'Service ceiling')),
    info(ICON.time, jobDur(w.instant(s.team, 'produce'), sp.buildTime), L('Üretim süresi', 'Build time')),
    info(ICON.person, `${sp.crew}`, L(`Uçuş mürettebatı: kalkarken ${sp.crew} kişi`, `Flight crew: ${sp.crew} at take-off`)),
    open ? `<button class="link prd-more" data-act="spec-info" data-spec="${sp.id}">${L('İncele', 'Inspect')}</button>` : '',
  ].join('');
  const head = `${cell(`${key}-img`, 'prd-thumb', thumbImg('ac', sp.id))}
    <div class="prd-info"><b>${esc(sp.name)}</b><div class="prd-ics">${icons}</div></div>`;
  const node = aircraftNode(sp.id);
  if (!open) {
    return `<button class="prd-row ac locked" data-act="fab-res" data-id="${node?.id ?? ''}">${head}
      <span class="prd-lock">${ICON.lock}${L('Araştırılmalı', 'Needs research')}</span></button>`;
  }
  const service = w.airbasesOf(s.team).reduce((a, b) => a + b.inventory.filter((x) => x.specId === sp.id).length, 0);
  const queued = f.queue.filter((q) => q.specId === sp.id).length;
  const first = f.queue[0]?.specId === sp.id ? f.queue[0] : null;
  const factor = 0.4 + 0.6 * (s.hp / s.maxHp);
  const price = aircraftPrice(sp);
  // Süresi dolan ama teslim edilemeyen uçak: "0 sn kaldı" yerine bekleme (nedeni pencerenin üstünde)
  const stuck = first && f.stalled
    ? `<span class="prd-stall">${bar(100, 'var(--warn)', true)}</span><small class="bad">${f.stalled === 'full' ? L('hangarlar dolu', 'hangars full') : L('üs yok', 'no airbase')}</small>`
    : null;
  return `<div class="${rowClass(!!first && s.active)} ac" data-rowkey="${key}">${head}
    ${cell(`${key}-svc`, 'prd-n', service ? `<button class="prd-where" data-act="fab-fleet" data-id="${sp.id}" title="${L('Hangi üslerde? Filo penceresini açar', 'At which bases? Opens the fleet window')}">${counter(L('Serviste', 'In service'), service)}</button>` : counter(L('Serviste', 'In service'), service))}
    ${cell(`${key}-q`, 'prd-n', lineCell(queued, 'fab-del', sp.id))}
    ${cell(`${key}-bar`, 'prd-prog', stuck ?? progressCell(first?.progress ?? 0, first ? ((1 - first.progress) * sp.buildTime) / factor : 0, !first && queued > 0))}
    <div class="prd-acts">${cell(`${key}-act`, 'prd-act', buildControls(sp.id, 'fab-add', price, team.money, w.economyEnabled, QUEUE_MAX - f.queue.length, w.crewFree(s.team)))}
    ${cell(`${key}-sell`, 'prd-act prd-sellrow', sellControls(sp.id, readyCount(game, s.team, sp.id), w.economyEnabled ? disposeRefund(sp) : 0, 'ac', w.economyEnabled
      ? L('Hangarda hazır uçakları satar ya da parçalar: her biri için üretim maliyetinin üçte biri döner', 'Sells or scraps ready aircraft from your hangars: a third of the build cost comes back for each')
      : L('Hangarda hazır uçakları elden çıkarır, yerleri boşalır', 'Scraps ready aircraft from your hangars and frees their places')))}</div>
  </div>`;
}

/** Silahın özellik simgeleri: menzil, tavan ve pratik atış; füzeli araçta atışa hazır füze. */
function gunIcons(g: AAWeaponDef): string {
  const min = Math.round(g.reload / 60);
  return info(ICON.range, `${nf1.format(g.range / 1000)} km`, L('Menzil', 'Range'))
    + info(ICON.ceiling, `${nf1.format(g.ceiling / 1000)} km`, L('Etkili tavan', 'Effective ceiling'))
    + (g.missile
      ? info(ICON.rate, L(`${g.mag} füze`, `${g.mag} missiles`), L(`Atışa hazır füze; bitince hepsi ~${min} dakikada yenilenir`, `Missiles ready to fire; once gone, all are replaced in ~${min} minutes`))
      : info(ICON.rate, `~${nf.format(practicalPerMin(g))}/${L('dk', 'min')}`, g.stock
        ? L(`Dizi hâlinde atış; araçta ${g.mag} mermi var, hepsi ~${min} dakikada yenilenir`, `Fires in bursts; ${g.mag} rounds on board, all replaced in ~${min} minutes`)
        : L('Pratik atış', 'Practical rate of fire')));
}

function gunRow(game: Game, s: Structure, g: AAWeaponDef): string {
  const w = game.world;
  const team = w.teams[s.team];
  const f = s.factory!;
  const open = team.research.has(g.requires ?? undefined);
  const key = `gun-${g.id}`;
  const icons = [
    gunIcons(g),
    info(ICON.time, jobDur(w.instant(s.team, 'produce'), gunBuildTime(g)), L('Üretim süresi', 'Build time')),
    open ? `<button class="link prd-more" data-act="aa-info" data-w="${g.id}">${L('İncele', 'Inspect')}</button>` : '',
  ].join('');
  const head = `${cell(`${key}-img`, 'prd-thumb', thumbImg('gun', g.id))}
    <div class="prd-info"><b>${esc(g.name)}</b><div class="prd-ics">${icons}</div></div>`;
  if (!open) {
    return `<button class="prd-row locked" data-act="fab-res" data-id="${g.requires ?? ''}">${head}
      <span class="prd-lock">${ICON.lock}${L('Araştırılmalı', 'Needs research')}</span></button>`;
  }
  let inPits = 0;
  for (const x of w.structures) if (x.team === s.team && x.aa && !x.destroyed) inPits += x.aa.mounts.filter((m) => m.weapon === g.id).length;
  const stock = team.gunStock[g.id] ?? 0;
  // Füzeli araç sınırı (world.missileVehicles): iki türü de birlikte sayılır
  const cap = g.missile ? w.missileVehicles(s.team) : null;
  const limit = cap && Number.isFinite(cap.max) ? {
    left: Math.max(0, cap.max - cap.n),
    why: L(`Hava üssü başına en çok ${MISSILE_VEHICLES_PER_BASE} füzeli araç: ${cap.n}/${cap.max} dolu. Yeni üs sınırı yükseltir.`, `At most ${MISSILE_VEHICLES_PER_BASE} missile vehicles per airbase: ${cap.n} of ${cap.max} in use. A new airbase raises the limit.`),
  } : undefined;
  const queued = f.gunQueue.filter((q) => q.gun === g.id).length;
  const first = f.gunQueue[0]?.gun === g.id ? f.gunQueue[0] : null;
  const factor = 0.4 + 0.6 * (s.hp / s.maxHp);
  return `<div class="${rowClass(!!first && s.active)}" data-rowkey="${key}">${head}
    ${cell(`${key}-svc`, 'prd-n', counter(L('Serviste', 'In service'), inPits, `${L(`depoda ${stock}`, `${stock} in stock`)}${limit ? ` · ${L('sınır', 'limit')} ${cap!.n}/${cap!.max}` : ''}`))}
    ${cell(`${key}-q`, 'prd-n', lineCell(queued, 'fab-del-gun', g.id))}
    ${cell(`${key}-bar`, 'prd-prog', progressCell(first?.progress ?? 0, first ? ((1 - first.progress) * gunBuildTime(g)) / factor : 0, !first && queued > 0))}
    <div class="prd-acts">${cell(`${key}-act`, 'prd-act', buildControls(g.id, 'fab-add-gun', g.cost, team.money, w.economyEnabled, QUEUE_MAX - f.gunQueue.length, Infinity, limit))}
    ${cell(`${key}-sell`, 'prd-act prd-sellrow', sellControls(g.id, stock, w.economyEnabled ? gunRefund(g.cost) : 0, 'gun', w.economyEnabled
      ? L('Depodaki topları satar: her biri için üretim bedelinin üçte biri döner (bataryaya takılı olanlar satılmaz)', 'Sells guns from stock: a third of the build cost comes back for each (guns fitted to batteries are not sold)')
      : L('Depodaki topları elden çıkarır (bataryaya takılı olanlar kalır)', 'Scraps guns from stock (guns fitted to batteries stay)')))}</div>
  </div>`;
}

export function factoryBody(game: Game, s: Structure, tab: FactoryTab): string {
  const w = game.world;
  const team = w.teams[s.team];
  const factories = w.structures.filter((x) => x.team === s.team && x.factory && !x.destroyed);
  const pick = factories.length > 1
    ? `<div class="seg prd-pick">${factories.map((x) => `<button class="${x.id === s.id ? 'active' : ''}" data-act="fab-pick" data-id="${x.id}">${esc(x.name)}</button>`).join('')}</div>`
    : '';
  // Teslim üssü (2026-11-20): her fabrika uçağını oyuncunun seçtiği üsse yollar (varsayılan: bağlı olduğu üs, yoksa en yakın)
  const bases = w.airbasesOf(s.team).filter((b) => !b.s.destroyed);
  const chosen = s.factory!.chosenBase(w, s);
  const dest = bases.length > 1 && tab === 'ucak'
    ? `<div class="prd-dest"><span class="muted small">${L('Uçaklar şu üsse gider:', 'Aircraft go to:')}</span><div class="seg prd-pick">${bases.map((b) => `<button class="${chosen?.s.id === b.s.id ? 'active' : ''}" data-act="fab-dest" data-id="${b.s.id}">${esc(b.s.name)}</button>`).join('')}</div></div>`
    : '';
  const idle = s.active ? '' : `<p class="note warn">${L('Fabrika çalışmıyor: inşaat ya da onarım sürüyor.', 'The factory is not running: under construction or repair.')}</p>`;
  // Ülke seçen oyuncu (erken erişim, nations.ts) yalnız kendi ülkesinin uçaklarını üretir
  // Hangar yeri (2026-12-08, oyuncu bildirimi #73): teslim bekleyen uçağın nedeni; yer bantlardaki uçaklara yetmeyecekse önceden
  const hangar = tab === 'ucak' ? hangarNote(game, s) : '';
  const planes = SPEC_LIST.filter((sp) => {
    const n = aircraftNode(sp.id);
    // Ülkesiz (karışık) tarafta ülke ağaçlarının yeni uçakları yok
    return sp.playable && !!n && !n.future && techVisible(n, team.nation) && inNation(team.nation, sp.id);
  });
  // Ülke listesinde yıl sırası (tanım sırası ülkeler karışıkken şeritlere göreydi; ülke listesinde F-86F-40 en üste çıkıyordu)
  if (team.nation) planes.sort((a, b) => a.year - b.year);
  const openFirst = <T,>(list: T[], open: (x: T) => boolean) => [...list.filter(open), ...list.filter((x) => !open(x))];
  const rows = tab === 'ucak'
    ? openFirst(planes, (sp) => team.research.hasAircraft(sp.id)).map((sp) => aircraftRow(game, s, sp)).join('')
    // Ülke seçen tarafta yalnız ülkesinin topları ve araçları (ülke ağaçlarından önce araştırdıkları da; world.gunListed)
    : openFirst(AA_WEAPON_ORDER.filter((id) => w.gunListed(s.team, id)).map((id) => AA_WEAPONS[id]), (g) => team.research.has(g.requires ?? undefined)).map((g) => gunRow(game, s, g)).join('');
  const f = s.factory!;
  const note = tab === 'top'
    ? L('Biten top depoya girer. Takmak için haritada bataryaya dokun, yuvasını seç.', 'A finished gun goes into stock. To fit it, tap a battery on the map and pick a gun pit.')
    : w.personnelOn(s.team)
      ? L(`Biten uçak seçili üssün hangarına teslim edilir (hangarı doluysa en yakın üsse). Her uçak ${MAINT_CREW} bakım personeli ister: siparişte ayrılır, uçak düşene ya da satılana dek onda kalır. Uçarken pilotu ve mürettebatı ayrıca gerekir.`,
        `A finished aircraft is delivered to the chosen base's hangar (the nearest base if it is full). Each aircraft needs ${MAINT_CREW} ground crew: assigned when ordered, they stay with it until it is lost or sold. Its pilot and crew are needed on top when it flies.`)
      : L('Biten uçak seçili üssün hangarına teslim edilir.', "A finished aircraft is delivered to the chosen base's hangar.");
  return `<div class="prd-head">
      <div class="seg prd-tabs"><button class="${tab === 'ucak' ? 'active' : ''}" data-act="fab-tab" data-v="ucak">${L('Uçaklar', 'Aircraft')}</button><button class="${tab === 'top' ? 'active' : ''}" data-act="fab-tab" data-v="top">${L('Hava savunma', 'Air defence')}</button></div>
      ${pick}
      ${tab === 'ucak' ? `<button class="mini prd-fleet" data-act="fab-fleet" title="${L('Hangi uçak hangi üste', 'Which aircraft is at which base')}">${L('Filo', 'Fleet')} ›</button>` : ''}
      ${cell('prd-money', 'prd-money', `${w.economyEnabled ? `${L('Hazine', 'Treasury')} <b>${fmtMoney(team.money)}</b>` : ''}${w.personnelOn(s.team) && tab === 'ucak' ? ` <span class="prd-pers" title="${L('Üretimde her uçak için 1 kişi ayrılır', 'One person is assigned per aircraft ordered')}">${ICON.person}<b class="${w.crewFree(s.team) < MAINT_CREW ? 'bad' : ''}">${w.crewFree(s.team)}</b> ${L('boşta', 'free')}</span>` : ''}`)}
    </div>
    ${idle || dest || hangar ? `<div class="prd-sub">${idle}${hangar}${dest}</div>` : ''}
    <div class="prd-list">${rows}</div>
    <div class="prd-foot"><span class="muted small">${note}</span>
      ${tab === 'ucak' ? `<label class="check"><input type="checkbox" data-act="fab-repeat" ${f.repeat ? 'checked' : ''}> ${L('Bitince tekrarla', 'Repeat when done')}</label>` : ''}</div>`;
}

/**
 * Hangar uyarısı: bu fabrikanın biten uçağı teslim bekliyorsa nedeni ve çaresi; yoksa sağlam üslerdeki boş yer bütün fabrikaların
 * bandındaki uçaklara yetmiyorsa önceden. Hangar sayısına havadaki uçaklar da girer.
 */
function hangarNote(game: Game, s: Structure): string {
  const w = game.world;
  const f = s.factory!;
  if (f.stalled) return cell('prd-hangar', 'note warn', esc(stallText(f.stalled, SPEC_LIST.find((x) => x.id === f.queue[0]?.specId)?.name ?? '')));
  if (!f.queue.length) return '';
  const free = w.airbasesOf(s.team).reduce((a, b) => a + (b.s.active ? Math.max(0, b.freeSlots) : 0), 0);
  const line = w.structures.reduce((a, x) => a + (x.team === s.team && x.factory && !x.destroyed ? x.factory.queue.length : 0), 0);
  if (line <= free) return '';
  return cell('prd-hangar', 'note warn', L(`Hangarlarda ${free} boş yer var, bantlarda ${line} uçak: yer açılmazsa fazlası teslim edilemez. Uçak sat, yeni üs kur ya da üsse "Ek hangarlar" yükseltmesini yap.`,
    `There are ${free} free hangar places and ${line} aircraft on the lines: without more room the rest cannot be delivered. Sell aircraft, build a new base or give a base the "Extra hangars" upgrade.`));
}

/** Yuva penceresi: o an takılı top ve depodaki toplar. */
export function pitBody(game: Game, s: Structure, slot: number): string {
  const w = game.world;
  const aa = s.aa!;
  const stock = w.teams[s.team].gunStock;
  const m = aa.mountAt(slot);
  const stats = (g: AAWeaponDef) => `<div class="prd-ics">${gunIcons(g)}<button class="link prd-more" data-act="aa-info" data-w="${g.id}">${L('İncele', 'Inspect')}</button></div>`;
  // Mühimmatı sınırlı araç: kalan mermi ya da füze; boşaldıysa ne zaman yeniden ateş edeceği
  const ready = (): string => {
    const g = AA_WEAPONS[m!.weapon];
    if (!g.stock) return `<small>${L('hazır', 'ready')}</small>`;
    const left = aa.reloadLeft(m!);
    const unit = g.missile ? L('füze', 'missiles') : L('mermi', 'rounds');
    return `${bar((m!.rounds / g.mag) * 100, left > 0 ? 'var(--warn)' : 'var(--accent)', left > 0)}<small>${left > 0 ? `${L('yenileniyor', 'reloading')}, ${fmtDur(left)}` : `${nf.format(m!.rounds)}/${nf.format(g.mag)} ${unit}`}</small>`;
  };
  const current = m
    ? `<div class="prd-row pit-now">${cell('pit-img', 'prd-thumb', thumbImg('gun', m.weapon))}
        <div class="prd-info"><small class="muted">${L('Bu yuvada', 'In this pit')}</small><b>${esc(AA_WEAPONS[m.weapon].name)}</b>${stats(AA_WEAPONS[m.weapon])}</div>
        ${cell('pit-state', 'prd-prog', m.install > 0 ? `${bar((1 - m.install / Math.max(m.installTotal, 1)) * 100, 'var(--warn)', true)}<small>${L(`takılıyor, ${fmtDur(m.install)}`, `fitting, ${fmtDur(m.install)}`)}</small>` : ready())}
      </div>`
    : `<p class="muted">${L('Bu yuva boş.', 'This pit is empty.')}</p>`;
  // Sökülen araç depoya eksik mühimmatıyla döner; hepsi eksikse ilk dolacak olanın kalan süresi
  const loading = (id: AAWeaponId): string => {
    const left = w.instant(s.team, 'supply') ? 0 : w.gunLoadLeft(s.team, id);
    return left > 0 ? L(`Mühimmatı yenileniyor, ${fmtDur(left)}`, `Reloading, ${fmtDur(left)}`) : '';
  };
  const owned = AA_WEAPON_ORDER.filter((id) => (stock[id] ?? 0) > 0 && id !== m?.weapon);
  const rows = owned.map((id: AAWeaponId) => {
    const g = AA_WEAPONS[id];
    return `<div class="prd-row">${cell(`pit-${id}-img`, 'prd-thumb', thumbImg('gun', id))}
      <div class="prd-info"><b>${esc(g.name)}</b>${g.stock ? cell(`pit-${id}-load`, 'muted small', loading(id)) : ''}${stats(g)}</div>
      ${cell(`pit-${id}-n`, 'prd-n', counter(L('Depoda', 'In stock'), stock[id] ?? 0))}
      <div class="prd-act"><button class="mini primary" data-act="pit-put" data-id="${id}">${L('Tak', 'Fit')} · ${jobDur(w.instant(s.team, 'build'), g.installTime)}</button></div>
    </div>`;
  }).join('');
  const hasFactory = w.structures.some((x) => x.team === s.team && x.factory && !x.destroyed);
  return `${current}
    <h3>${L('Depodaki toplar', 'Guns in stock')}</h3>
    ${rows ? `<div class="prd-list">${rows}</div>` : `<p class="muted">${L('Depoda takılacak top yok. Fabrikada üret; açılmamış toplar için önce araştırma gerekir.', 'No guns in stock to fit. Build some at a factory; guns not yet unlocked need research first.')}</p>`}
    ${m ? `<p class="muted small">${L('Çıkan top depoya döner. Takılırken yuva ateş edemez.', 'The removed gun returns to stock. The pit cannot fire while fitting.')}</p>` : ''}
    <div class="btn-row">${hasFactory ? `<button data-act="pit-fab">${L('Üretim menüsü', 'Production menu')}</button>` : `<span class="muted small">${L('Top üretmek için fabrika gerekir.', 'A factory is needed to build guns.')}</span>`}
      <button data-act="fab-open-hd">${L('Hava savunma araştırması', 'Air defence research')}</button></div>`;
}

/** Yalnız değişen hücreleri yenile. Yeni hücre çıktıysa false: tam çizim gerekir. */
export function patchCells(root: HTMLElement, html: string): boolean {
  const t = document.createElement('template');
  t.innerHTML = html;
  const fresh = t.content.querySelectorAll<HTMLElement>('[data-cell]');
  if (fresh.length !== root.querySelectorAll('[data-cell]').length) return false;
  for (const n of fresh) {
    const old = root.querySelector<HTMLElement>(`[data-cell="${n.dataset.cell}"]`);
    if (!old) return false;
    if (old.innerHTML !== n.innerHTML) old.innerHTML = n.innerHTML;
  }
  // Üretim akışı satırın sınıfında: hücre dışında kalıyor
  for (const n of t.content.querySelectorAll<HTMLElement>('[data-rowkey]')) {
    const old = root.querySelector<HTMLElement>(`[data-rowkey="${n.dataset.rowkey}"]`);
    if (old && old.className !== n.className) old.className = n.className;
  }
  return true;
}
