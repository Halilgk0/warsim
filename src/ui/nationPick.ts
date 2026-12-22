// Ülke seçimi penceresi (erken erişim, 2026-12-08 kullanıcı isteği): "Oyuna başla"dan sonra ülke kartları. Kartta ülkenin adı,
// ağacındaki uçak sayısı, başlangıç filosu (basic sandbox mode'da seçilen dönemin filosu, eras.ts); arkada kartla aynı renkte, soluk bir çizim (ülkenin simge yapısı) ve ülkenin
// başlangıç avcısının silueti (planlayıcının kart görselinden maske: public/uretim/kart-<uçak>.webp, service worker'da var).
// Çizimler elle yazılmış SVG: dosya inmez, renk kartın değişkeninden (--nc) gelir.

import { originName } from '../sim/aircraft/specs';
import { eraFleet, eraName, fleetText, type StartEra } from '../sim/eras';
import { NATIONS, nationTreeSize, type NationDef, type NationId } from '../sim/nations';
import { esc } from './dom';
import { L } from '../i18n';
import { XM_LIGHTS } from './xmas';

/** Kart rengi (koyu menüde, ülkeyle anılan ton): Kraliyet Hava Kuvvetleri mavisi, zeytin, sahra grisi, tuğla kırmızısı, çivit. */
const COLOR: Record<NationId, string> = { uk: '#33506e', us: '#56603a', de: '#50565c', su: '#76352c', jp: '#403f6c' };
/** Profil'in ülke satırları da aynı renkle. */
export { COLOR as NATION_COLOR };

// Çizim katmanları: f uzak (soluk), m orta, n yakın (en koyu kontrast). Hepsi currentColor; saydamlık CSS'te.
const g = (cls: string, d: string) => `<path class="${cls}" d="${d}"/>`;

/** Sivri kuleler ve mazgallar için yardımcılar. */
function spikes(x0: number, x1: number, y: number, step: number, h: number, w = 3): string {
  let d = '';
  for (let x = x0; x <= x1; x += step) d += `M${x - w / 2},${y}L${x},${y - h}L${x + w / 2},${y}Z`;
  return d;
}
function teeth(x0: number, x1: number, y: number, w: number, h: number): string {
  // Kremlin duvarının kırlangıç kuyruklu mazgalları
  let d = '';
  for (let x = x0; x < x1; x += w * 2) d += `M${x},${y}V${y - h}L${x + w / 2},${y - h * 0.6}L${x + w},${y - h}V${y}Z`;
  return d;
}
function onion(cx: number, top: number, r: number, base: number): string {
  // Soğan kubbe: sivri tepe, kasnaktan geniş şişkin gövde, ince boyun, kasnak
  const y1 = top + r * 1.15;
  const y2 = top + r * 2.2;
  const d = r * 0.62;
  return `M${cx},${top - r * 0.9}L${cx + 0.7},${top}C${cx + r * 0.9},${top + r * 0.35} ${cx + r * 1.32},${top + r * 0.8} ${cx + r * 1.26},${y1}`
    + `C${cx + r * 1.2},${top + r * 1.75} ${cx + r * 0.72},${top + r * 2.05} ${cx + d},${y2}V${base}H${cx - d}V${y2}`
    + `C${cx - r * 0.72},${top + r * 2.05} ${cx - r * 1.2},${top + r * 1.75} ${cx - r * 1.26},${y1}C${cx - r * 1.32},${top + r * 0.8} ${cx - r * 0.9},${top + r * 0.35} ${cx - 0.7},${top}Z`;
}
function pagodaTier(cx: number, y: number, w: number, h: number): string {
  // Kalkık saçaklı çatı katı: saçak uçları yukarı kıvrık, altında gövde
  const e = w * 0.5;
  return `M${cx - e - 5},${y - 3}Q${cx - e},${y} ${cx - e + 4},${y}H${cx + e - 4}Q${cx + e},${y} ${cx + e + 5},${y - 3}`
    + `Q${cx + e * 0.55},${y - h * 0.45} ${cx + e * 0.42},${y - h * 0.55}H${cx - e * 0.42}Q${cx - e * 0.55},${y - h * 0.45} ${cx - e - 5},${y - 3}Z`
    + `M${cx - e * 0.36},${y}H${cx + e * 0.36}V${y + h * 0.42}H${cx - e * 0.36}Z`;
}
/** Kuadriganın atı (sağa bakan, ön ayakları kalkık, kavisli boyun; arka tırnaklar y=22'de). */
const HORSE = 'M3,9C2,10 0,12 0,15L1.5,15C2,13 2.6,11.6 3.3,11C3.6,13 4.2,15 4.5,16V22H6.2L7,15H13.4L14,18.5H15.6L15.4,13.4L19,13.6L20.6,16H22.2L20.4,11.6L17.6,10.2L18.6,7.2L22.6,8.2L23.4,6.4L20,2.6L19.4,0.4L18.2,1.6L16.6,1.2L15.4,2.6L12.6,6.6H6.4C4.8,6.6 3.6,7.6 3,9Z';
const horse = (x: number, y: number, k: number) => `<path class="n" transform="translate(${x},${y}) scale(${k},${Math.abs(k)})" d="${HORSE}"/>`;

// Kompozisyonlar 200×248 içinde; kart dar ve uzunken (masaüstü) yanlar kırpılır, asıl yapı x 40–160 arasında kalır.
const ART: Record<NationId, string> = {
  // Westminster: Victoria Kulesi, gotik saray cephesi, ortada Elizabeth Kulesi (saat); uzakta St Paul's; önde Thames
  uk: [
    g('f', `M0,208V198H12V192H26V200H140V190H146V182C146,172 152,166 158,164V158H159V153H161V158H162V164C168,166 174,172 174,182V190H180V198H200V208Z`),
    g('m', `M12,226V182H186V226Z` + spikes(14, 186, 182, 7, 7) + `M38,226V124H36V118H62V124H60V226Z` + `M37,118L39,102L41,118ZM57,118L59,102L61,118ZM48,118V104H50V118Z`
      + `M84,182V156H86L88,132L90,156H92V182Z`),
    g('n', `M116,226V106H113V76H115V62H133V76H135V106H132V226Z` + `M115,62L120,40L124,16L128,40L133,62Z` + spikes(115, 133, 62, 18, 12, 4)),
    `<circle class="h" cx="124" cy="91" r="7"/><path class="h" d="M118,66h3v8h-3zM122.5,66h3v8h-3zM127,66h3v8h-3zM119,112h2v10h-2zM127,112h2v10h-2zM119,132h2v10h-2zM127,132h2v10h-2z
      M44,132h2v12h-2zM52,132h2v12h-2zM44,154h2v12h-2zM52,154h2v12h-2z${Array.from({ length: 12 }, (_, i) => `M${68 + i * 9 + (i > 5 ? 26 : 0)},192h2.4v12h-2.4z`).join('')}"/>`,
    g('w', `M0,228H200V248H0Z`),
    g('r', `M14,234H64V235.5H14ZM96,239H156V240.5H96ZM36,244H86V245.5H36Z`),
  ].join(''),
  // Capitol: kubbe, kolonlu kasnak, fener ve heykel; iki kanat, orta revak; uzakta Washington Anıtı, yanlarda ağaçlar
  us: [
    g('f', `M155,214V80L158,72L161,80V214Z`),
    g('m', `M8,222V182H30V174H72V182H128V174H170V182H192V222Z` + `M80,182L100,168L120,182Z`
      + `M0,222C0,208 8,200 16,204C20,196 32,196 34,206C38,204 42,212 40,222ZM200,222C200,208 192,200 184,204C180,196 168,196 166,206C162,204 158,212 160,222Z`),
    g('n', `M64,182V158H72V132H78V128C78,100 90,90 98,88V78H96V74H99V64L100,58L101,64V74H104V78H102V88C110,90 122,100 122,128V132H128V158H136V182Z`),
    `<path class="h" d="M76,136h3v16h-3zM84,136h3v16h-3zM92,136h3v16h-3zM100,136h3v16h-3zM108,136h3v16h-3zM116,136h3v16h-3z
      M14,188h3v26h-3zM24,188h3v26h-3zM40,188h3v26h-3zM52,188h3v26h-3zM64,188h3v26h-3zM133,188h3v26h-3zM145,188h3v26h-3zM157,188h3v26h-3zM173,188h3v26h-3zM183,188h3v26h-3z"/>`,
    g('w', `M0,222H200V248H0Z`),
  ].join(''),
  // Brandenburg Kapısı: kuadriga (dört at ve Viktorya), basamaklı attika, saçaklık, altı sütun ve beş geçit; yanlarda bekçi evleri;
  // arkada Tiergarten ağaçları
  de: [
    g('f', `M0,204C4,186 18,180 28,190C32,174 50,172 56,186C62,178 74,180 78,190H122C126,180 138,176 144,186C150,172 168,174 172,188C182,180 200,188 200,198V214H0Z`),
    g('m', `M10,222V186L22,177L34,186V222ZM166,222V186L178,177L190,186V222Z`),
    g('n', `M34,136H166V150H162V214H154V150H142V214H134V150H118V214H110V150H90V214H82V150H66V214H58V150H46V214H38V150H34Z`
      + `M31,131H169V136H31Z` + `M56,131V116H144V131Z` + `M74,116V110H126V116Z`
      + `M98,110V93C98,90 102,90 102,93V110ZM100,85.4A2.6,2.6 0 1 1 100,90.6A2.6,2.6 0 1 1 100,85.4Z` + `M103.5,110L107.6,74H109L105.2,110Z`),
    `<path class="n" fill-rule="evenodd" d="M104.3,70A4,4 0 1 1 112.3,70A4,4 0 1 1 104.3,70ZM106.3,70A2,2 0 1 0 110.3,70A2,2 0 1 0 106.3,70Z"/>`,
    horse(103, 88, 0.95), horse(109, 90, 0.85), horse(97, 88, -0.95), horse(91, 90, -0.85),
    `<path class="h" d="${Array.from({ length: 16 }, (_, i) => `M${38 + i * 8.2},139h2v8h-2z`).join('')}M66,119h68v9h-68z"/>`,
    g('w', `M28,214H172V222H28ZM4,222H196V248H4Z`),
  ].join(''),
  // Moskova: Aziz Vasil Katedrali'nin soğan kubbeleri ve çadır kulesi, Spasskaya Kulesi (saat), önde Kremlin duvarı
  su: [
    g('f', `M0,212V198H20V190H44V200H150V192H170V200H200V212Z`),
    g('m', `M20,214V168H104V214Z` + `M54,214V134L56,128L62,84L68,128L70,134V214Z` + onion(62, 78, 3.2, 86)
      + onion(36, 116, 8.5, 172) + onion(88, 112, 9, 172) + onion(47, 132, 7, 172) + onion(77, 130, 7, 172) + onion(26, 144, 5.5, 172) + onion(98, 144, 5.5, 172)),
    g('n', `M124,214V146H122V140H126V118H124V112H128V100H130V96L136,90L142,96V100H144V112H148V118H146V140H150V146H148V214Z`
      + `M130,96L136,38L142,96Z` + spikes(124, 148, 112, 24, 9, 3) + `M0,226V206H200V226Z` + teeth(0, 200, 206, 7, 8)),
    `<circle class="h" cx="136" cy="129" r="5"/><path class="h" d="M133,102h6v8h-6zM134,150h4v10h-4zM134,170h4v10h-4zM30,180h3v8h-3zM44,180h3v8h-3zM58,176h3v10h-3zM63,176h3v10h-3zM78,180h3v8h-3zM92,180h3v8h-3z"/>`,
    g('w', `M0,226H200V248H0Z`),
  ].join(''),
  // Fuji ve beş katlı pagoda (Chureito); önde ağaç öbekleri
  jp: [
    g('f', `M-30,214C26,180 72,124 104,96C110,90 114,86 118,86H130C134,86 138,90 144,96C176,124 222,180 260,214Z`),
    g('s', `M104,96C110,90 114,86 118,86H130C134,86 138,90 144,96C148,100 152,104 156,108L150,112L144,106L138,116L132,108L125,118L118,108L111,116L106,108L99,114L93,108C97,103 100,99 104,96Z`),
    g('m', `M112,226C118,208 132,203 142,210C148,198 166,196 174,206C184,200 200,204 200,214V226Z`),
    g('n', pagodaTier(64, 206, 52, 16) + pagodaTier(64, 189, 46, 15) + pagodaTier(64, 172, 40, 14) + pagodaTier(64, 156, 34, 13) + pagodaTier(64, 140, 28, 12)
      + `M63,130V98H65V130Z` + `M59,122H69V124H59ZM59,115H69V117H59ZM59,108H69V110H59Z` + `M40,212H88V226H40Z`
      + `M0,226C0,214 8,206 16,210C20,202 32,202 34,212C38,210 42,218 40,226Z`),
    g('w', `M0,226H200V248H0Z`),
  ].join(''),
};

/**
 * Ülke kartı: `attr` düğmenin olay özniteliği (ana menüde data-mm="nat"), `info` adın altındaki satırlar (HTML), `tag` sol üstteki
 * küçük işaret, `fighter` siluetteki uçak (yoksa ülkenin başlangıç avcısı). Eski harekâtın ülkeye geçiş penceresi de
 * (nationSwitch.ts) aynı kartı kullanır.
 */
export function nationCardHtml(n: NationDef, selected: boolean, attr: string, info: string, tag = '', fighter = n.fighter): string {
  const name = originName(n.origin);
  const mask = `${import.meta.env.BASE_URL}uretim/kart-${fighter}.webp`;
  return `<button class="np-c${selected ? ' sel' : ''}" ${attr} data-v="${n.id}" aria-pressed="${selected}" style="--nc:${COLOR[n.id]}">
    <svg class="np-art" viewBox="0 0 200 248" preserveAspectRatio="xMidYMax slice" aria-hidden="true">${ART[n.id]}</svg>
    <span class="np-pl" style="-webkit-mask-image:url(${mask});mask-image:url(${mask})" aria-hidden="true"></span>
    ${tag ? `<span class="np-tag">${tag}</span>` : ''}
    <span class="np-tx"><b>${esc(name)}</b>${info}</span>
  </button>`;
}

/** Ülke kartı: ağacındaki uçak sayısı ve başlangıç filosu. attr: düğmenin eylemi; extra: altta ek satır (oda: o ülkeyi seçenler). */
export function nationCard(n: NationDef, selected: boolean, era: StartEra = 1, attr = 'data-mm="nat"', extra = ''): string {
  const f = eraFleet(era, n.id, 0);
  return nationCardHtml(n, selected, attr, `<small>${L(`${nationTreeSize(n)} uçak`, `${nationTreeSize(n)} aircraft`)}</small>
      <span class="np-st"><i>${L('Başlangıç', 'Start')}</i>${esc(fleetText(f, ' · '))}</span>${extra}`, '', f.fighter);
}

/** Ülke seçimi penceresi (ana menünün üstünde). era: basic sandbox mode'un başlangıç dönemi (1: oyunun olağan başlangıcı). */
export function nationPickHtml(selected: NationId, era: StartEra = 1): string {
  const sel = NATIONS.find((n) => n.id === selected) ?? NATIONS[0];
  return `<div class="np-pop" data-mm="natclose"><div class="np-card" role="dialog" aria-label="${L('Ülkeni seç', 'Choose your nation')}">${XM_LIGHTS}
    <div class="np-head"><h3>${L('Ülkeni seç', 'Choose your nation')}${era > 1 ? ` <small>${eraName(era)}</small>` : ''}</h3>
      <p class="muted small">${L('Başlangıç uçakların, araştırma ağacın, mühendislik geliştirmelerin ve fabrikandaki üretim listesi bu ülkenin olur. Hava savunması herkeste ortak.', 'Your starting aircraft, research tree, engineering upgrades and factory production list come from this nation. Air defence is shared by all.')}</p>
      <button class="icon" data-mm="natclose" title="${L('Kapat', 'Close')}">×</button></div>
    <div class="np-row">${NATIONS.map((n) => nationCard(n, n.id === sel.id, era)).join('')}</div>
    <div class="np-foot"><span class="muted small">${L('Bazı ülkelerin ağacında henüz eksik uçaklar var.', 'Some nations are still missing aircraft in their trees.')}</span>
      <button data-mm="natclose">${L('Geri', 'Back')}</button><button class="primary" data-mm="natgo">${L(`${esc(originName(sel.origin))} ile başla`, `Start as ${esc(originName(sel.origin))}`)}</button></div>
  </div></div>`;
}
