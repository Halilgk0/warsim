// Günlük görevlerin oyundaki hâli (2026-12-14; kurallar src/net/quests.ts, sunucu worker/index.ts /quests, sayaç questTracker.ts).
//
// Yalnız hesapla. Bu cihazda hesap başına (warsim.gorev): günün sayaçları, sunucunun son yanıtı ve sunucuya son bildirilen değerler.
// Sayaç bütün görevleri sayar (hangilerinin verildiği henüz bilinmese de); sunucuya yalnız o günün görevleri gider. Gün Türkiye
// saatiyle, sunucunun saatine göre döner (cihazın saati yanlış olabilir). Gün değişince yeni sayaç açılır; önceki günün
// bildirilmemiş ilerlemesi yine gönderilir, anahtarı ertesi gün de alınabilir (quests.ts CLAIM_DAYS).
//
// Sunucunun değeri bu cihazdakinden büyükse (başka cihazda oynandı) sayaç oradan sürer: iki cihazda sırayla oynanan gün toplanır.
//
// Günde bir görev değiştirilir (rerollQuest; sunucu seçer). Yeni görevde o gün bu cihazda sayılanlar geçerlidir: sayaç bütün
// görevleri gün boyu tutar, değiştirmeden sonra yeni görevin değeri gönderilir.

import { ApiError, api } from './net/api';
import { CLAIM_DAYS, QUEST_BY_ID, dailyPicks, questDay, questDone, questSeed, type QuestDayState } from './net/quests';
import { QUESTS_KEY, adoptAccount, currentAccount, type Account } from './persist';

const KEY = QUESTS_KEY;
/** Sunucuya bildirim aralığı (görev bitince beklemeden). */
const SEND_GAP_MS = 30000;
/** Cihaza yazma aralığı (sayaç sık artar: bomba, kazanç). */
const WRITE_GAP_MS = 5000;

interface DayCounts {
  day: number;
  /** Görev → bu cihazdaki sayaç (sunucunun değeri büyükse ondan sürer). */
  counts: Record<string, number>;
  /** Görev → sunucuya bildirilen son değer. */
  sent: Record<string, number>;
  /** Damgası bu cihazda vurulmuş görevler (görevler penceresi biten göreve damgayı bir kez vurur). Eski depoda yok. */
  stamped?: string[];
}

interface Store {
  /** Hesabın adı ve açılış anı (aynı adla yeniden açılan hesap eskisinin sayaçlarını almasın). */
  who: string;
  /** Sunucunun saati − cihazın saati (ms). */
  skew: number;
  /** Sayaçlar: bugün ve anahtarı hâlâ alınabilen önceki günler. */
  days: DayCounts[];
  /** Sunucunun son yanıtı (gün başına). */
  server: QuestDayState[];
}

interface Reply {
  now: number;
  today: number;
  days: QuestDayState[];
  account: Account;
  /** Hoş geldin hediyesi: bu istek hesaba verdiyse anahtar sayısı (worker/index.ts welcomeGift, yalnız GET /quests). */
  gift?: number;
  /** Hesap hoş geldin hediyesini aldı (şimdi ya da önce; yalnız ana oyunda): anahtar sayısı. */
  welcome?: number;
  /** Test pilotu teşekkür hediyesini aldı (şimdi ya da önce; yalnız ana oyunda): kaplumbağa sayısı. */
  testerGift?: number;
}

let store: Store | null = null;
let dirty = false;
let writeTimer = 0;
let sendTimer = 0;
let lastSend = 0;
let sending: Promise<void> | null = null;
let fetching: Promise<void> | null = null;
const listeners = new Set<() => void>();
const giftListeners = new Set<(keys: number) => void>();
const testerListeners = new Set<(turtles: number) => void>();

const whoOf = (a: Account): string => `${a.key}:${a.created}`;

function load(who: string): Store {
  try {
    const o = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Store | null;
    if (o?.who === who && Array.isArray(o.days) && Array.isArray(o.server) && typeof o.skew === 'number') return o;
  } catch {
    /* depolama kapalı ya da bozuk: baştan */
  }
  return { who, skew: 0, days: [], server: [] };
}

function save(): void {
  dirty = false;
  // Hesap kapandıysa ya da silindiyse bekleyen yazma eski hesabın sayaçlarını geri koymasın
  const acc = currentAccount();
  if (!store || !acc || whoOf(acc) !== store.who) return;
  try {
    localStorage.setItem(KEY, JSON.stringify(store));
  } catch {
    /* depolama kapalı: bu oturumda bellekte */
  }
}

function markDirty(): void {
  dirty = true;
  if (!writeTimer) writeTimer = window.setTimeout(() => {
    writeTimer = 0;
    if (dirty) save();
  }, WRITE_GAP_MS);
}

function emit(): void {
  for (const f of listeners) f();
}

/** Açık hesabın deposu (yoksa null); gün dönmüşse yeni sayaç açılır, eskiler bırakılır. */
function current(): Store | null {
  const acc = currentAccount();
  if (!acc) {
    store = null;
    return null;
  }
  const who = whoOf(acc);
  if (store?.who !== who) store = load(who);
  const today = todayOf(store);
  if (!store.days.some((d) => d.day === today)) {
    store.days.push({ day: today, counts: {}, sent: {} });
    markDirty();
  }
  const keep = (d: number) => d >= today - CLAIM_DAYS && d <= today;
  if (store.days.some((d) => !keep(d.day)) || store.server.some((s) => !keep(s.day))) {
    store.days = store.days.filter((d) => keep(d.day));
    store.server = store.server.filter((s) => keep(s.day));
    markDirty();
  }
  return store;
}

const todayOf = (s: Store): number => questDay(Date.now() + s.skew);

/** Bir günün görünen hâli: sunucunun bildiği ile bu cihazdaki sayaçların büyüğü. */
function viewOf(s: Store, acc: Account, day: number): QuestDayState {
  const srv = s.server.find((x) => x.day === day);
  const loc = s.days.find((x) => x.day === day);
  const picks = srv?.picks.length ? srv.picks : dailyPicks(questSeed(acc.key, acc.created), day);
  const progress: Record<string, number> = {};
  for (const id of picks) {
    const target = QUEST_BY_ID[id]?.target ?? 0;
    progress[id] = Math.min(target, Math.max(srv?.progress[id] ?? 0, Math.floor(loc?.counts[id] ?? 0)));
  }
  return { day, picks, progress, claimed: srv?.claimed ?? [], rerolled: !!srv?.rerolled };
}

export interface QuestView {
  /** Bugünün görevleri. */
  today: QuestDayState;
  /** Önceki günlerin bitip anahtarı alınmamış görevleri olan günleri. */
  earlier: QuestDayState[];
  /** Sunucudan en az bir kez yanıt geldi (anahtar alınabilir). */
  synced: boolean;
  /** Günün bitmesine kalan süre (ms). */
  left: number;
}

/** Görevlerin şu anki hâli (hesap yoksa null). */
export function questView(): QuestView | null {
  const s = current();
  const acc = currentAccount();
  if (!s || !acc) return null;
  const today = todayOf(s);
  const earlier: QuestDayState[] = [];
  for (let d = today - CLAIM_DAYS; d < today; d++) {
    const v = viewOf(s, acc, d);
    if (v.picks.some((id) => questDone(v, id) && !v.claimed.includes(id))) earlier.push(v);
  }
  const end = (today + 1) * 86400000 - 3 * 3600000;
  return {
    today: viewOf(s, acc, today), earlier, synced: s.server.some((x) => x.day === today), left: Math.max(0, end - (Date.now() + s.skew)),
  };
}

/** Biten görevin damgası bu cihazda vuruldu mu. */
export function questStamped(day: number, id: string): boolean {
  const s = current();
  return !!s?.days.find((d) => d.day === day)?.stamped?.includes(id);
}

/** Damga vuruldu (bir daha vurulmaz; günün sayaçlarıyla birlikte silinir). */
export function stampQuest(day: number, id: string): void {
  const s = current();
  if (!s) return;
  let d = s.days.find((x) => x.day === day);
  if (!d) {
    // Başka cihazda oynanan dün: bu cihazda sayacı yok (boş sayaç bir şey göndermez)
    const today = todayOf(s);
    if (day < today - CLAIM_DAYS || day > today) return;
    d = { day, counts: {}, sent: {} };
    s.days.push(d);
  }
  if (d.stamped?.includes(id)) return;
  (d.stamped ??= []).push(id);
  markDirty();
}

/**
 * Hesap hoş geldin hediyesini aldı (ana oyunda her hesaba bir kez; net/shop.ts WELCOME_KEYS): her görev yanıtında, hediye önceden verildiyse
 * de (oyun pencereyi hesap başına bir kez açar). Dinlemeyi bırakan işlev döner.
 */
export function onWelcomeGift(f: (keys: number) => void): () => void {
  giftListeners.add(f);
  return () => giftListeners.delete(f);
}

/** Test pilotu teşekkür hediyesini aldı (net/shared.ts TESTER_TURTLES): hoş geldin hediyesi gibi her görev yanıtında. */
export function onTesterGift(f: (turtles: number) => void): () => void {
  testerListeners.add(f);
  return () => testerListeners.delete(f);
}

/** Görevler değişince (sayaç, sunucu yanıtı, gün). Dinlemeyi bırakan işlev döner. */
export function onQuests(f: () => void): () => void {
  listeners.add(f);
  return () => listeners.delete(f);
}

/** Sayaç: bugünün görevine ekle (oyun sayar; görev bugün verilmemişse de sayılır). */
export function addQuest(id: string, n = 1): void {
  const s = current();
  if (!s || !(n > 0) || !QUEST_BY_ID[id]) return;
  const day = s.days.find((d) => d.day === todayOf(s))!;
  const target = QUEST_BY_ID[id].target;
  const before = day.counts[id] ?? 0;
  if (before >= target) return;
  // Sunucu başka cihazdan daha ileri biliyorsa oradan sürer
  const srv = s.server.find((x) => x.day === day.day)?.progress[id] ?? 0;
  day.counts[id] = Math.min(target, Math.max(before, srv) + n);
  markDirty();
  emit();
  const acc = currentAccount();
  const picked = acc && viewOf(s, acc, day.day).picks.includes(id);
  if (picked) schedulePush(day.counts[id] >= target);
}

function schedulePush(urgent: boolean): void {
  if (sendTimer) {
    if (!urgent) return;
    window.clearTimeout(sendTimer);
  }
  const wait = urgent ? 0 : Math.max(0, lastSend + SEND_GAP_MS - Date.now());
  sendTimer = window.setTimeout(() => {
    sendTimer = 0;
    void pushQuests();
  }, wait);
}

function adopt(s: Store, r: Reply): void {
  s.skew = r.now - Date.now();
  for (const st of r.days) {
    s.server = s.server.filter((x) => x.day !== st.day);
    s.server.push(st);
    // Başka cihazdaki ilerleme bu cihazın sayacına geçer (sonraki artış onun üstüne)
    const loc = s.days.find((d) => d.day === st.day);
    if (loc) for (const [id, v] of Object.entries(st.progress)) loc.counts[id] = Math.max(loc.counts[id] ?? 0, v);
  }
  adoptAccount(r.account);
  save();
  current();
  emit();
}

/**
 * Bildirilmemiş ilerlemeyi gönder (bugün ve önceki günler). Bağlantı yoksa sonra yeniden denenir. Gönderim sürerken çağrılırsa
 * onun bitmesini bekler, sonra kalanı gönderir: anahtar isteği görevi bitiren bildirimden önce varmasın.
 */
export function pushQuests(keepalive = false): Promise<void> {
  if (sending) return sending.then(() => pushQuests(keepalive));
  const p = pushNow(keepalive).finally(() => {
    if (sending === p) sending = null;
  });
  sending = p;
  return p;
}

async function pushNow(keepalive: boolean): Promise<void> {
  const s = current();
  const acc = currentAccount();
  if (!s || !acc) return;
  lastSend = Date.now();
  for (const d of [...s.days]) {
    const picks = viewOf(s, acc, d.day).picks;
    const srv = s.server.find((x) => x.day === d.day);
    const out: Record<string, number> = {};
    for (const id of picks) {
      const v = Math.min(QUEST_BY_ID[id].target, Math.floor(d.counts[id] ?? 0));
      // Sunucunun son yanıtı daha azını biliyorsa yeniden gönderilir (bildirim yolda kaybolduysa): yoksa görev burada biter,
      // sunucu anahtarı vermez (2026-12-18)
      if (v > Math.min(d.sent[id] ?? 0, srv?.progress[id] ?? Infinity)) out[id] = v;
    }
    if (!Object.keys(out).length) continue;
    try {
      const r = await api<Reply>('PUT', '/quests/progress', { day: d.day, progress: out }, { keepalive });
      if (store !== s) return;
      Object.assign(d.sent, out);
      adopt(s, r);
    } catch (e) {
      // Gün sunucuda kapanmış (cihazın saati geride kaldı): o günün bildirilmemişi bırakılır
      if (e instanceof ApiError && e.code === 'bad_quest') Object.assign(d.sent, out);
      else return;
    }
  }
}

/** Sunucudan görevlerin son hâlini al (oyun açılınca, harekâta girince, pencere açılınca). */
export function refreshQuests(): Promise<void> {
  const s = current();
  if (!s) return Promise.resolve();
  fetching ??= (async () => {
    try {
      const r = await api<Reply>('GET', '/quests');
      if (store === s) adopt(s, r);
      const gift = r.welcome ?? r.gift;
      if (gift) for (const f of giftListeners) f(gift);
      if (r.testerGift) for (const f of testerListeners) f(r.testerGift);
    } catch {
      /* bağlantı yok: cihazdaki hâl */
    } finally {
      fetching = null;
    }
    await pushQuests();
  })();
  return fetching;
}

/** Biten görevin anahtarını al. Sunucu reddederse ileti kodu fırlatır (ApiError). */
export async function claimQuest(day: number, id: string): Promise<void> {
  const s = current();
  if (!s) throw new ApiError('no_session', 401);
  // Önce son ilerleme gitsin: sunucu görevin bittiğini bilmiyorsa anahtarı vermez
  await pushQuests();
  const r = await api<Reply>('POST', '/quests/claim', { day, quest: id });
  if (store === s) adopt(s, r);
}

/**
 * Noel Baba düşürüldü (yılbaşı sürprizi, sim/santa.ts): günde bir kez SANTA_KEYS (4) anahtar (sunucu sayar). Bugün zaten alındıysa false. Sunucu
 * reddederse ileti kodu fırlatır (ApiError).
 */
export async function claimSanta(): Promise<boolean> {
  const s = current();
  if (!s) throw new ApiError('no_session', 401);
  const r = await api<Reply & { santa?: boolean }>('POST', '/quests/noel', {});
  if (store === s) adopt(s, r);
  return !!r.santa;
}

/**
 * Bugünün görevini değiştir (günde bir kez, bitmemiş ve anahtarı alınmamış görev; quests.ts rerollPick). Sunucu reddederse ileti kodu
 * fırlatır (ApiError: reroll_used, quest_done…).
 */
export async function rerollQuest(id: string): Promise<void> {
  const s = current();
  if (!s) throw new ApiError('no_session', 401);
  // Önce son ilerleme gitsin: görev bu cihazda bittiyse sunucu değiştirmez (anahtarı yanmasın)
  await pushQuests();
  const r = await api<Reply>('POST', '/quests/reroll', { day: todayOf(s), quest: id });
  if (store !== s) return;
  adopt(s, r);
  // Yeni görevde bu cihazın bugün saydıkları
  await pushQuests();
}

/** Sekme kapanırken ya da arka plana geçerken: cihaza yaz, bildirilmemişi gönder. */
export function flushQuests(): void {
  if (dirty) save();
  if (store) void pushQuests(true);
}
