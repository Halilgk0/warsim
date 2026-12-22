// Günlük görevler (2026-12-14; sunucu ve oyun ortak: saf veri ve hesap, DOM'a, çeviriye, simülasyona bağlanmaz). Her hesap her gün
// havuzdan üç görev alır, her gruptan bir tane; biten her görev bir hangar anahtarı verir (QUEST_KEYS; görünümler bununla alınır,
// net/shop.ts). 2026-12-18'e dek ödül yılbaşı ikmal sandığıydı (yayınlanmadı).
//
// Gün Türkiye saatiyle döner (UTC+3, yaz saati yok). Bir günün görevleri hesabın adından ve açılış anından türer: oyun da sunucu
// da aynısını hesaplar (internetsizken de görünür), aynı grupta dünkü görev bugün gelmez. İlerleme oyunda sayılır (questTracker.ts),
// sunucu günün en yüksek değerini tutar (bütün cihazlar ve harekâtlar birlikte); anahtarı sunucu verir (worker/index.ts, /quests).
// Günde bir görev bedava değiştirilir (rerollPick).
//
// Kimlikler sunucuya yazılır, değişmez. Hedefi değiştirmek o günün görevlerini de değiştirir: gün ortasında yapma.

export type QuestGroup = 'hava' | 'saldiri' | 'us';
/** Grupların sırası: görevler bu sırayla seçilir ve gösterilir. */
export const QUEST_GROUPS: readonly QuestGroup[] = ['hava', 'saldiri', 'us'];

export interface QuestDef {
  id: string;
  group: QuestGroup;
  /** Gereken sayı (kg, kr ya da adet). */
  target: number;
  title: { tr: string; en: string };
  /** Görevin tanımı; {n} hedefle değişir (dilin sayı biçimiyle). */
  text: { tr: string; en: string };
}

/** Gece: oyunun saatine göre (atmosphere.ts dayHour; güneş ~19:00'da batar, ~05:00'te doğar, arada alacakaranlık). */
export const NIGHT_FROM = 20;
export const NIGHT_TO = 4;
/** "Panayır nöbeti": düşürülen uçak kendi hava üssüne bu kadar yakın (m). */
export const BASE_WATCH_M = 15000;
/** "Kayıpsız dönüş": görevde birlikte kalkan en az uçak. */
export const NO_LOSS_MIN = 5;

export const QUESTS: readonly QuestDef[] = [
  // Hava
  { id: 'kis-devriyesi', group: 'hava', target: 10, title: { tr: 'Kış devriyesi', en: 'Winter patrol' },
    text: { tr: '{n} düşman uçağı düşür', en: 'Shoot down {n} enemy aircraft' } },
  { id: 'bombaci-avi', group: 'hava', target: 5, title: { tr: 'Bombacı avı', en: 'Bomber hunt' },
    text: { tr: '{n} düşman bombardıman uçağı düşür', en: 'Shoot down {n} enemy bombers' } },
  { id: 'havai-fisek', group: 'hava', target: 5, title: { tr: 'Havai fişek gösterisi', en: 'Fireworks show' },
    text: { tr: '{n} düşman uçağını havada infilak ettir', en: 'Make {n} enemy aircraft explode in mid-air' } },
  { id: 'kapida-karsila', group: 'hava', target: 4, title: { tr: 'Kapıda karşıla', en: 'Meet them at the gate' },
    text: { tr: 'Önleme görevlerinde hedef koldan {n} uçak düşür', en: 'Shoot down {n} aircraft from the target flight on intercept missions' } },
  { id: 'kayipsiz-donus', group: 'hava', target: 1, title: { tr: 'Kayıpsız dönüş', en: 'Everyone home' },
    text: { tr: `En az ${NO_LOSS_MIN} uçaklı bir görevi hiç kayıp vermeden başarıyla bitir`, en: `Complete a mission of at least ${NO_LOSS_MIN} aircraft without losing any` } },
  { id: 'panayir-nobeti', group: 'hava', target: 4, title: { tr: 'Panayır nöbeti', en: 'Guarding the fair' },
    text: { tr: `Kendi hava üssünün ${BASE_WATCH_M / 1000} km yakınında {n} düşman uçağı düşür`, en: `Shoot down {n} enemy aircraft within ${BASE_WATCH_M / 1000} km of one of your airbases` } },
  { id: 'gece-kusu', group: 'hava', target: 4, title: { tr: 'Gece kuşu', en: 'Night owl' },
    text: { tr: `Gece (${NIGHT_FROM}:00–0${NIGHT_TO}:00) {n} düşman uçağı düşür`, en: `Shoot down {n} enemy aircraft at night (${NIGHT_FROM}:00–0${NIGHT_TO}:00)` } },
  // Saldırı
  { id: 'hediye-paketi', group: 'saldiri', target: 5, title: { tr: 'Hediye paketi', en: 'Special delivery' },
    text: { tr: '{n} düşman yapısı yık', en: 'Destroy {n} enemy structures' } },
  { id: 'bacadan-inis', group: 'saldiri', target: 2, title: { tr: 'Bacadan iniş', en: 'Down the chimney' },
    text: { tr: 'Pike bombardımanıyla {n} düşman yapısı yık', en: 'Destroy {n} enemy structures with dive bombing' } },
  { id: 'sessiz-gece', group: 'saldiri', target: 2, title: { tr: 'Sessiz gece', en: 'Silent night' },
    text: { tr: '{n} düşman uçaksavar bataryası yık', en: 'Destroy {n} enemy anti-aircraft batteries' } },
  { id: 'alcaktan-surpriz', group: 'saldiri', target: 1, title: { tr: 'Alçaktan sürpriz', en: 'Low surprise' },
    text: { tr: 'Alçak uçuşlu bir taarruz görevini başarıyla bitir', en: 'Complete a low-level ground attack mission' } },
  { id: 'eskortlu-teslimat', group: 'saldiri', target: 1, title: { tr: 'Eskortlu teslimat', en: 'Escorted delivery' },
    text: { tr: 'Eskortlu bir bombardıman görevinde hedefi yok et', en: 'Destroy the target on an escorted bombing mission' } },
  { id: 'agir-yuk', group: 'saldiri', target: 5000, title: { tr: 'Ağır yük', en: 'Heavy load' },
    text: { tr: 'Toplam {n} kg bomba at', en: 'Drop {n} kg of bombs in total' } },
  { id: 'gece-baskini', group: 'saldiri', target: 1, title: { tr: 'Gece baskını', en: 'Night raid' },
    text: { tr: `Gece (${NIGHT_FROM}:00–0${NIGHT_TO}:00) bir bombardıman görevini başarıyla bitir`, en: `Complete a bombing mission at night (${NIGHT_FROM}:00–0${NIGHT_TO}:00)` } },
  // Üs ve kasaba
  { id: 'atolye', group: 'us', target: 4, title: { tr: 'Atölye', en: 'Workshop' },
    text: { tr: '{n} araştırma bitir', en: 'Complete {n} research projects' } },
  { id: 'uretim-bandi', group: 'us', target: 10, title: { tr: 'Üretim bandı', en: 'Assembly line' },
    text: { tr: '{n} uçak üret', en: 'Build {n} aircraft' } },
  { id: 'kale-duvari', group: 'us', target: 4, title: { tr: 'Kale duvarı', en: 'Castle wall' },
    text: { tr: 'Uçaksavarlarınla {n} düşman uçağı düşür', en: 'Shoot down {n} enemy aircraft with your anti-aircraft guns' } },
  { id: 'maden-ocagi', group: 'us', target: 40000, title: { tr: 'Maden ocağı', en: 'Gold mine' },
    text: { tr: '{n} kr kazan', en: 'Earn {n} kr' } },
  { id: 'tamir-ekibi', group: 'us', target: 3, title: { tr: 'Tamir ekibi', en: 'Repair crew' },
    text: { tr: 'Hasarlı {n} yapıyı onar', en: 'Repair {n} damaged structures' } },
];

export const QUEST_BY_ID: Readonly<Record<string, QuestDef>> = Object.fromEntries(QUESTS.map((q) => [q.id, q]));

/** Günde verilen görev (gruplar kadar). */
export const QUESTS_PER_DAY = QUEST_GROUPS.length;

/** Görevin tanımı, hedef sayısı dilin biçimiyle. */
export function questText(q: QuestDef, lang: 'tr' | 'en'): string {
  const n = q.target.toLocaleString(lang === 'tr' ? 'tr-TR' : 'en-US');
  return q.text[lang].replace('{n}', n);
}

// ------------------------------------------------------------------------------------------------------------- gün

const DAY_MS = 86400000;
/** Türkiye saati: UTC+3 (2016'dan beri yaz saati yok). */
const TZ_MS = 3 * 3600000;

/** Türkiye takvimindeki gün (1970-01-01'den beri gün sayısı). */
export const questDay = (now: number): number => Math.floor((now + TZ_MS) / DAY_MS);
/** Günün başladığı an (ms, UTC). */
export const dayStart = (day: number): number => day * DAY_MS - TZ_MS;
/** Gün kimliğinin takvim yazımı (YYYY-AA-GG; sunucu günlüğü, denetim). */
export const dayLabel = (day: number): string => new Date(day * DAY_MS).toISOString().slice(0, 10);

/** Biten görevin verdiği hangar anahtarı. */
export const QUEST_KEYS = 1;

/**
 * Noel Baba'yı düşürmenin ödülü (yılbaşı sürprizi, sim/santa.ts; 2026-12-19; 3 → 4 aynı gün): günde bir kez bu kadar anahtar (quest_claims'te 'noel'
 * satırı).
 */
export const SANTA_KEYS = 4;

/** Biten görevin anahtarı bu kadar gün sonra da alınabilir (dün bitip alınmamış olan bugün alınır). */
export const CLAIM_DAYS = 1;

// ---------------------------------------------------------------------------------------------------------- seçim

/** Hesabın görev tohumu: ad anahtarı ve açılış anı (aynı adla yeniden açılan hesap eskisinin görevlerini almasın). */
export const questSeed = (nameKey: string, created: number): string => `${nameKey}:${created}`;

function fnv(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

/** İki sayıdan karışık 32 bit (murmur3 sonu). */
function mix(a: number, b: number): number {
  let h = (a ^ Math.imul(b, 0x9e3779b1)) >>> 0;
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return (h ^ (h >>> 16)) >>> 0;
}

/** Çift günün görevi: havuzdan rastgele. */
const evenPick = (seed: number, day: number, gi: number, pool: readonly QuestDef[]): string => pool[mix(seed, day * 8 + gi) % pool.length].id;

/**
 * Günün görevleri: her gruptan bir tane, aynı grupta dünküyle aynısı olmadan. Çift gün havuzdan rastgele çeker; tek gün iki
 * komşu çift günün görevleri dışında kalanlardan çeker. Böylece her gün hem dününden hem yarınından farklıdır ve hiçbir gün
 * öncekileri hesaplamayı gerektirmez (grupta en az üç görev olmalı).
 */
export function dailyPicks(seed: string, day: number): string[] {
  const h = fnv(seed);
  return QUEST_GROUPS.map((g, gi) => {
    const pool = QUESTS.filter((q) => q.group === g);
    if (day % 2 === 0) return evenPick(h, day, gi, pool);
    const near = [evenPick(h, day - 1, gi, pool), evenPick(h, day + 1, gi, pool)];
    const rest = pool.filter((q) => !near.includes(q.id));
    return rest[mix(h, day * 8 + gi + 4) % rest.length].id;
  });
}

/**
 * Görev değiştirme (2026-12-14, kullanıcı kararı: günde bir kez, bedava). Yalnız bugünün bitmemiş ve anahtarı alınmamış görevi
 * değişir. Yerine aynı gruptan bugün verilmemiş bir görev gelir; olabiliyorsa dünkü ve yarınki görevlerden de başka. Seçim hesabın
 * tohumundan ve günden: aynı istek aynı görevi verir. Yeni görevde o gün yapılanlar sayılır (oyun bütün görevleri gün boyu sayar).
 * Uygun görev yoksa null.
 */
export function rerollPick(seed: string, day: number, picks: readonly string[], id: string, yesterday: readonly string[]): string | null {
  const q = QUEST_BY_ID[id];
  if (!q || !picks.includes(id)) return null;
  const pool = QUESTS.filter((x) => x.group === q.group && !picks.includes(x.id));
  const near = [...yesterday, ...dailyPicks(seed, day + 1)];
  const fresh = pool.filter((x) => !near.includes(x.id));
  const from = fresh.length ? fresh : pool;
  if (!from.length) return null;
  return from[mix(fnv(seed) ^ 0x5bd1e995, day * 8 + QUEST_GROUPS.indexOf(q.group)) % from.length].id;
}

// ------------------------------------------------------------------------------------------------------ ilerleme

/** Sunucuya giden ilerleme: hedefle sınırlı, tam sayı. Bilinmeyen görev ya da geçersiz değer null. */
export function cleanProgress(id: string, v: unknown): number | null {
  const q = QUEST_BY_ID[id];
  if (!q || typeof v !== 'number' || !Number.isFinite(v)) return null;
  return Math.max(0, Math.min(q.target, Math.floor(v)));
}

/** Bir günün görev durumu (sunucunun yanıtı; oyun da cihazda böyle saklar). */
export interface QuestDayState {
  day: number;
  /** Görevler, grup sırasıyla. */
  picks: string[];
  /** Görev → ilerleme (hedefle sınırlı). */
  progress: Record<string, number>;
  /** Anahtarı alınan görevler. */
  claimed: string[];
  /** O günün görev değiştirme hakkı kullanıldı (rerollPick). */
  rerolled?: boolean;
}

export const questDone = (s: QuestDayState, id: string): boolean => (s.progress[id] ?? 0) >= (QUEST_BY_ID[id]?.target ?? Infinity);
