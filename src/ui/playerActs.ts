// Oyuncuyu engelle ve bildir (2026-12-24, Google Play'in kullanıcı içeriği kuralı): arkadaş penceresindeki "⋯" satırı ve oyuncu
// profilinin altı aynı düğmeleri kullanır. Engellemek iki dokunuşla; Bildir önce nedeni sorar.

import { REPORT_REASONS, type ReportReason } from '../net/social';
import { L } from '../i18n';

/** menu: Engelle ve Bildir; arm: engelleme onayı; report: bildirme nedeni. */
export type ActMode = 'menu' | 'arm' | 'report';

const reasonName = (r: ReportReason): string =>
  r === 'name' ? L('Uygunsuz ad', 'Offensive name') : r === 'harass' ? L('Rahatsız ediyor', 'Harassment') : L('Hile', 'Cheating');

/** Düğmeler. attr: pencerenin tıklama özniteliği (data-fr, data-pf). */
export function actsHtml(attr: string, tag: string, mode: ActMode, blocked: boolean, busy: boolean): string {
  const off = busy ? ' disabled' : '';
  const b = (act: string, text: string, cls = '', extra = '') => `<button type="button"${cls ? ` class="${cls}"` : ''} ${attr}="${act}" data-tag="${tag}"${extra}${off}>${text}</button>`;
  if (mode === 'report') {
    return `<span class="pa-why">${L('Neden bildiriyorsun?', 'Why are you reporting this player?')}</span>${
      REPORT_REASONS.map((r) => b('report', reasonName(r), '', ` data-r="${r}"`)).join('')}${b('menu', L('Vazgeç', 'Cancel'), 'pa-quiet')}`;
  }
  if (mode === 'arm') {
    return `<span class="pa-why">${L('Seni aramada bulamaz, istek ve oda izni gönderemez. Arkadaşsanız arkadaşlıktan çıkar.', 'They cannot find you in search, send you requests or ask to join your rooms. If you are friends, you no longer are.')}</span>${
      b('block', L('Engelle', 'Block'), 'pa-arm')}${b('menu', L('Vazgeç', 'Cancel'), 'pa-quiet')}`;
  }
  return `${blocked ? b('unblock', L('Engeli kaldır', 'Unblock')) : b('arm', L('Engelle', 'Block'))}${b('why', L('Bildir', 'Report'))}`;
}

export const reportedText = (): string => L('Bildirimin gönderildi, inceleyeceğiz.', 'Your report was sent. We will look into it.');
