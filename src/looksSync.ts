// Görünümlerin hesap tarafı (2026-12-12): sahip olunanlar ve uçaklara takılı olanlar hesaptadır (worker/index.ts /looks). Burası sunucunun
// listesini skins.ts'e verir, oyuncunun seçimini sunucuya yazar, günlük mağazadan alımı yapar (/shop/buy). Son bilinen liste cihazda
// da durur (persist.ts LOOKS_KEY): internetsizken uçaklar görünümleriyle uçar, o sırada yapılan seçim bağlantı gelince gider.

import { ApiError, api } from './net/api';
import { lookKey } from './net/looks';
import { LOOKS_KEY, accountApi, currentAccount, watchAccount, type Account } from './persist';
import { adoptLooks, watchEquip } from './skins';

/** Sunucunun listesi: sürüm, sahip olunanlar ("uçak:görünüm"), uçaklara takılı olanlar. */
interface Reply {
  rev: number;
  owned: string[];
  worn: Record<string, string>;
}

interface Looks extends Reply {
  /** Hesabın adı ve açılış anı: aynı adla yeniden açılan hesap eskisinin listesini almasın. */
  who: string;
  /** Sunucuya yazılmayı bekleyen seçimler: uçak → görünüm (boş: çıkarıldı). */
  pending: Record<string, string>;
}

let looks: Looks | null = null;
/** Liste isteği sürüyor. */
let busy = false;
/** Görünüm alınıyor: yanıtı gelene dek liste istenmez (yanıt listeyi de günceller). */
let buying = false;

const whoOf = (a: Account): string => `${a.key}:${a.created}`;

function stored(who: string): Looks {
  try {
    const o = JSON.parse(localStorage.getItem(LOOKS_KEY) ?? 'null') as Looks | null;
    if (o?.who === who && Array.isArray(o.owned) && o.worn && o.pending) return o;
  } catch {
    /* depolama kapalı ya da bozuk: sunucudan gelir */
  }
  return { who, rev: 0, owned: [], worn: {}, pending: {} };
}

/** Listeyi sakla ve oyuna ver. */
function apply(l: Looks): void {
  try {
    localStorage.setItem(LOOKS_KEY, JSON.stringify(l));
  } catch {
    /* depolama kapalı: bu oturumda bellekte */
  }
  adoptLooks(l.owned, { ...l.worn, ...l.pending });
}

function bind(acc: Account | null): void {
  if (!acc) {
    looks = null;
    adoptLooks([], {});
    return;
  }
  const who = whoOf(acc);
  if (looks?.who !== who) {
    looks = stored(who);
    apply(looks);
  }
  if (!buying) void sync();
}

/** Bekleyen seçimleri yaz ya da hesaptaki liste yeniyse getir. Bağlantı yoksa sonraki hesap yenilemesinde yeniden denenir. */
async function sync(): Promise<void> {
  const l = looks;
  const rev = currentAccount()?.looksRev ?? 0;
  if (!l || busy) return;
  const set = { ...l.pending };
  const write = Object.keys(set).length > 0;
  if (!write && rev <= l.rev) return;
  busy = true;
  let ok = false;
  try {
    const r = write ? await api<Reply>('PUT', '/looks/worn', { set }) : await api<Reply>('GET', '/looks');
    ok = true;
    if (looks === l) {
      l.rev = r.rev;
      l.owned = r.owned;
      l.worn = r.worn;
      for (const [plane, look] of Object.entries(set)) if (l.pending[plane] === look) delete l.pending[plane];
      apply(l);
    }
  } catch (e) {
    // Sunucunun kabul etmediği seçim bir daha gönderilmez
    if (e instanceof ApiError && e.code === 'bad_look') {
      l.pending = {};
      if (looks === l) apply(l);
    }
  } finally {
    busy = false;
  }
  // İstek sürerken hesap değişmiş, seçim yapılmış ya da görünüm alınmış olabilir. Liste isteğin başındaki sürüme göre yine eskiyse
  // durulur: sunucu o sürümü veremiyorsa istek sonsuza dek yinelenmesin
  const next = currentAccount()?.looksRev ?? 0;
  if (looks !== l || (ok && (Object.keys(l.pending).length > 0 || (next > rev && next > l.rev)))) void sync();
}

/** Oyun açılırken bir kez: hesabı ve oyuncunun seçimlerini dinler. */
export function startLooks(): void {
  watchEquip((plane, look) => {
    if (!looks) return;
    looks.pending[plane] = look;
    apply(looks);
    void sync();
  });
  window.addEventListener('online', () => void sync());
  watchAccount(bind);
  bind(currentAccount());
}

/**
 * Günlük mağazadan görünüm al (day: mağazanın günü). Anahtarı sunucu düşer, görünüm hemen listeye girer. Yanıt kaybolursa ikinci istek
 * aynı alımın sonucunu verir, ikinci kez anahtar gitmez. Alınamazsa hata fırlatır (iletisi oyuncuya gösterilir).
 */
export async function buyLook(day: number, plane: string, look: string): Promise<void> {
  buying = true;
  try {
    const r = await accountApi<{ account: Account }>('POST', '/shop/buy', { day, plane, look });
    if (looks?.who !== whoOf(r.account)) return;
    const key = lookKey(plane, look);
    if (!looks.owned.includes(key)) looks.owned.push(key);
    // Listede başka değişiklik yoksa yeniden istenmez
    if (r.account.looksRev === looks.rev + 1) looks.rev++;
    apply(looks);
  } finally {
    buying = false;
    void sync();
  }
}
