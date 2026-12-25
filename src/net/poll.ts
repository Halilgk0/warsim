// Oyun içi anket (2026-12-25): sunucu istekleri ve son bilinen durum (kural ve biçim shared.ts POLL, sunucu worker/index.ts "anket").
// Oy vermenin tek şartı hesap. Verilen oy bu cihazda da tutulur: ana menüdeki düğme sunucuya sormadan "oy verdin" der.

import { api } from './api';
import { currentAccount } from '../persist';
import { POLL, POLL_SHOW_MS, type PollChoice, type PollReply } from './shared';

const KEY = 'warsim.anket';

/** Oylama sürüyor. */
export const pollRunning = (): boolean => Date.now() < POLL.ends;
/** Verilmiş oy artık değişmez (yeni oy verilebilir). */
export const pollLocked = (): boolean => Date.now() >= POLL.locks;
/** Menüde yeri var: sürerken ve bittikten sonra sonuçlar için birkaç gün. */
export const pollShown = (): boolean => Date.now() < POLL.ends + POLL_SHOW_MS;

/** Bu cihazda, bu hesapla verilmiş oy. */
export function localVote(): PollChoice | null {
  const acc = currentAccount();
  if (!acc) return null;
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? 'null') as { id?: string; acc?: string; choice?: string } | null;
    return v?.id === POLL.id && v.acc === acc.key ? POLL.choices.find((c) => c === v.choice) ?? null : null;
  } catch {
    return null;
  }
}

function keep(choice: PollChoice | null): void {
  const acc = currentAccount();
  if (!acc) return;
  try {
    if (choice) localStorage.setItem(KEY, JSON.stringify({ id: POLL.id, acc: acc.key, choice }));
    else if (localVote()) localStorage.removeItem(KEY);
  } catch {
    /* yazılamıyor */
  }
}

export async function loadPoll(): Promise<PollReply> {
  const r = await api<PollReply>('GET', '/poll');
  keep(r.mine);
  return r;
}

export async function castVote(choice: PollChoice): Promise<PollReply> {
  const r = await api<PollReply>('POST', '/poll', { poll: POLL.id, choice });
  keep(r.mine);
  return r;
}

/** Yüzdeler (toplamı 100; tek oy yoksa sıfır). */
export function pollShares(counts: number[]): number[] {
  const total = counts.reduce((s, n) => s + n, 0);
  if (!total) return counts.map(() => 0);
  const first = Math.round((100 * counts[0]) / total);
  return [first, 100 - first];
}
