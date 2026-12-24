// Oyuncu bildirimi e-postası (2026-12-24): arkadaş penceresindeki ya da oyuncu profilindeki "Bildir"den warsimbox@gmail.com kutusuna.
// Yalnız geliştirici okur, hep Türkçe. Bildirilene haber gitmez; bildirim veritabanında saklanmaz.

import type { Mail } from './codeMail';
import type { ReportReason } from '../src/net/social';

export interface PlayerReport {
  by: string;
  byTag: string;
  name: string;
  tag: string;
  reason: ReportReason;
  /** Bildirilenin kurduğu odaların adları (uygunsuz oda adı görülsün). */
  rooms: string[];
}

const REASON: Record<ReportReason, string> = { name: 'Uygunsuz ad', harass: 'Rahatsız ediyor', cheat: 'Hile' };
const esc = (s: string): string => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export function reportMail(r: PlayerReport): Mail {
  const rows: [string, string][] = [
    ['Bildirilen', `${r.name} (#${r.tag})`],
    ['Neden', REASON[r.reason]],
    ['Bildiren', `${r.by} (#${r.byTag})`],
    ...(r.rooms.length ? [['Kurduğu odalar', r.rooms.join(', ')] as [string, string]] : []),
  ];
  const subject = `Oyuncu bildirimi: ${r.name} (${REASON[r.reason]})`;
  return {
    subject,
    text: rows.map(([k, v]) => `${k}: ${v}`).join('\n'),
    html: `<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(subject)}</title></head>
<body style="margin:0;padding:20px 12px;background:#eef1ec;font-family:Nunito,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;">
<div style="max-width:560px;margin:0 auto;padding:18px 20px;border-radius:12px;background:#fbf8f3;color:#45434f;font-size:15px;line-height:1.6;">
${rows.map(([k, v]) => `<div><span style="color:#8b8797;">${k}:</span> <b>${esc(v)}</b></div>`).join('\n')}
</div></body></html>`,
  };
}
