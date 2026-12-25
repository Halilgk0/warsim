// Yönetici: şifresini ve kurtarma kodunu unutan oyuncu için (warsimbox@gmail.com ya da sosyal medyadan yazdığında) ve KVKK
// silme başvuruları için.
//   node tools/admin.mjs bilgi "Oyuncu Adı"       e-posta adresi, onaylar, açılış tarihi, son giriş, son kayıtlar, skorları
//   node tools/admin.mjs sifirla "Oyuncu Adı"     yeni kurtarma kodu (oyuncu "Şifremi unuttum"dan yeni şifre belirler)
//   node tools/admin.mjs sil "Oyuncu Adı"         silinecek hesabı gösterir, bir şey silmez
//   node tools/admin.mjs sil "Oyuncu Adı" evet    hesabı, kayıtları, skorları ve oturumları siler; GERİ ALINAMAZ
//   node tools/admin.mjs geri-bildirim            incelenmeyi ya da "yapıldı"yı bekleyen geri bildirimler, karar bağlantılarıyla
//   node tools/admin.mjs test-pilotlari           test pilotu rozetli hesaplar (e-postayla: Play Console'daki testçi listesiyle karşılaştır)
//   node tools/admin.mjs test-pilotu "Oyuncu Adı"        elle rozet ver (Play uygulamasından girmeyen testçi); indirim sonraki girişinde başlar
//   node tools/admin.mjs test-pilotu-kaldir "Oyuncu Adı" rozeti ve indirimi kaldır (testçi olmadığı anlaşılan hesap)
//   node tools/admin.mjs anahtar "Oyuncu Adı" 2 "neden"         hangar anahtarı ekler (-2: düşer; ör. hatayla gitmeyen görev
//   node tools/admin.mjs kaplumbaga "Oyuncu Adı" 500 "neden"    kaplumbağa ekler (-500: düşer); nedeni hesabın defterinde kalır.
//                                                 Bakiye, siparişler ve son hareketler "bilgi"de. Xsolla iadeleri kendiliğinden düşer.
//                                                 anahtarı); nedeni anahtar defterinde kalır, bakiye ve son hareketler "bilgi"de.
//   node tools/admin.mjs anket                    oyun içi anketin sayımı (yalnız toplamlar)
//
// Ortam değişkenleri: WARSIM_ADMIN_KEY (Cloudflare'de worker'ın ADMIN_KEY sırrı; verilmezse ~/.warsimbox-admin-key
// dosyasından okunur) ve WARSIM_API (varsayılan https://warsimbox.com/api; yerelde http://localhost:8787/api).
//
// Kodu vermeden önce hesabın gerçekten o kişinin olduğunu sor: "bilgi" çıktısındaki açılış tarihi (yaklaşık), son
// harekâtın haritası ve büyüklüğü, düşman sayısı, kayıtların adları. Bunları yalnız hesabın sahibi bilir. Emin
// değilsen kod verme; hesap başkasının eline geçer.
//
// Oyuncu hesabını Profil'den kendi silebilir; bu komut şifresini kaybedenler içindir. Silmeden önce de aynı doğrulamayı
// yap: başvuru hesaptaki (doğrulanmış) e-posta adresinden geldiyse bu güçlü bir işarettir. Silinen veri veritabanı
// yedeklerinde en çok 30 gün kalır, sonra kendiliğinden yok olur.
// Geri bildirimler: incelenmesi istenenler hesapla birlikte silinir; e-posta kopyaları warsimbox@gmail.com kutusundan ve eski
// Google Formu yanıtlarından ayrıca silinir.

import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const [cmd, name, confirm, reason] = process.argv.slice(2);
const API = process.env.WARSIM_API ?? 'https://warsimbox.com/api';
const KEY_FILE = join(homedir(), '.warsimbox-admin-key');
const KEY = process.env.WARSIM_ADMIN_KEY ?? (existsSync(KEY_FILE) ? readFileSync(KEY_FILE, 'utf8').trim() : undefined);

// node tools/admin.mjs geri-bildirim: incelenmeyi ya da "yapıldı"yı bekleyen geri bildirimler (katkı puanı, 2026-11-24) ve karar
// bağlantıları. Bağlantı onay sayfası açar; puan orada "Onayla" ile verilir (e-postadaki düğmelerle aynı).
if (cmd === 'geri-bildirim' && KEY) {
  const STATUS = { review: 'İncelemede', verified: 'Doğrulandı', accepted: 'Kabul edildi' };
  const ACT = { verify: 'Doğrulandı', accept: 'Kabul', done: 'Yapıldı', reject: 'Uygun değil', dup: 'Tekrar' };
  const r = await fetch(`${API}/admin/feedback`, { headers: { 'x-admin-key': KEY } });
  const j = await r.json().catch(() => ({ error: `yanıt okunamadı (${r.status})` }));
  if (!r.ok) {
    console.log(j.error === 'forbidden' ? 'Yönetici anahtarı yanlış.' : `Hata: ${j.error}`);
    process.exit(1);
  }
  if (!j.open.length) console.log('Bekleyen geri bildirim yok.');
  for (const f of j.open) {
    console.log(`\n#${f.id} · ${f.kind === 'bug' ? 'Hata raporu' : 'Öneri'} · ${f.name ?? 'silinmiş hesap'} · ${STATUS[f.status]} (${f.points} puan) · ${f.created.slice(0, 10)}`);
    console.log(`  ${f.text.replace(/\s+/g, ' ')}`);
    for (const l of f.links) console.log(`  ${ACT[l.act]}: ${l.url}`);
  }
  process.exit(0);
}
// Oyun içi anket (2026-12-25): yalnız toplamlar
if (cmd === 'anket' && KEY) {
  const r = await fetch(`${API}/admin/poll`, { headers: { 'x-admin-key': KEY } });
  const j = await r.json().catch(() => ({ error: `yanıt okunamadı (${r.status})` }));
  if (!r.ok) {
    console.log(j.error === 'forbidden' ? 'Yönetici anahtarı yanlış.' : `Hata: ${j.error}`);
    process.exit(1);
  }
  console.log(`Anket ${j.id}, bitiş ${new Date(j.ends).toLocaleString('tr-TR')}`);
  if (!j.rows.length) console.log('Henüz oy yok.');
  for (const x of j.rows) console.log(`  ${x.poll} · ${x.choice}: ${x.n} oy (son oy ${new Date(x.last).toLocaleString('tr-TR')})`);
  process.exit(0);
}
// Test pilotları (2026-12-09): Play uygulamasından giren hesaplar kapalı test sürerken kendiliğinden işaretlenir (shared.ts
// PLAY_TEST_UNTIL); liste, elle verme ve kaldırma
if (['test-pilotlari', 'test-pilotu', 'test-pilotu-kaldir'].includes(cmd) && KEY) {
  const list = cmd === 'test-pilotlari';
  if (!list && !name) {
    console.log(`Kullanım: node tools/admin.mjs ${cmd} "Oyuncu Adı"`);
    process.exit(1);
  }
  const method = list ? 'GET' : cmd === 'test-pilotu' ? 'POST' : 'DELETE';
  const r = await fetch(`${API}/admin/tester${list ? '' : `?name=${encodeURIComponent(name)}`}`, { method, headers: { 'x-admin-key': KEY } });
  const j = await r.json().catch(() => ({ error: `yanıt okunamadı (${r.status})` }));
  if (!r.ok) {
    console.log(j.error === 'no_account' ? 'Bu adla hesap yok.' : j.error === 'forbidden' ? 'Yönetici anahtarı yanlış.' : `Hata: ${j.error}`);
    process.exit(1);
  }
  const day = (t) => (t ? t.slice(0, 16).replace('T', ' ') : '-');
  if (list) {
    console.log(`Play uygulamasından girenler ${day(j.autoUntil)} (UTC) tarihine dek kendiliğinden işaretlenir.\n`);
    if (!j.testers.length) console.log('Henüz test pilotu yok.');
    for (const t of j.testers) {
      const how = t.how === 'play' ? 'Play uygulaması' : 'elle';
      const deal = t.from ? `indirim ${day(t.from)} → ${day(t.until)}` : 'indirim henüz başlamadı (sonraki girişte)';
      console.log(`${t.name} · ${t.email ?? 'e-postasız'} · ${how} · ${day(t.at)} · ${deal}`);
    }
  } else if (cmd === 'test-pilotu') console.log(j.already ? `${j.name} zaten test pilotu.` : `${j.name} test pilotu oldu: rozet ve 14 günlük indirim oyuna sonraki girişinde başlar.`);
  else console.log(j.was ? `${j.name}: rozet ve indirim kaldırıldı.` : `${j.name} zaten test pilotu değildi.`);
  process.exit(0);
}
// Hangar anahtarı: elle ekleme ya da düşme (destek, hatayla gitmeyen görev anahtarı). Erken erişimin ayrı bakiyesi için
// WARSIM_API=https://erken.warsimbox.com/api
// Zümrüt Kaplumbağa: elle ekleme ya da düşme (destek, kısmi iade); yalnız ana sunucuda
if ((cmd === 'kaplumbaga' || cmd === 'anahtar') && KEY) {
  const keys = cmd === 'anahtar';
  const n = Number(confirm);
  if (!name || !Number.isInteger(n) || !n || !reason?.trim()) {
    console.log(`Kullanım: node tools/admin.mjs ${cmd} "Oyuncu Adı" ${keys ? 2 : 500} "neden"`);
    process.exit(1);
  }
  const r = await fetch(`${API}/admin/${keys ? 'keys' : 'turtles'}?name=${encodeURIComponent(name)}&n=${n}&note=${encodeURIComponent(reason.trim())}`, { method: 'POST', headers: { 'x-admin-key': KEY } });
  const j = await r.json().catch(() => ({ error: `yanıt okunamadı (${r.status})` }));
  if (!r.ok) {
    console.log(j.error === 'no_account' ? 'Bu adla hesap yok.' : j.error === 'forbidden' ? 'Yönetici anahtarı yanlış.' : `Hata: ${j.error}`);
    process.exit(1);
  }
  console.log(`${j.name}: ${j.before} → ${j.balance} ${keys ? 'anahtar' : 'kaplumbağa'}.`);
  process.exit(0);
}
if (!KEY || !name || !['bilgi', 'sifirla', 'sil'].includes(cmd)) {
  console.log('Kullanım: WARSIM_ADMIN_KEY=... node tools/admin.mjs bilgi|sifirla|sil "Oyuncu Adı"');
  process.exit(1);
}
// "evet" yazılmadan silinmez: önce silinecek hesap gösterilir
const remove = cmd === 'sil' && confirm === 'evet';
const method = remove ? 'DELETE' : cmd === 'sifirla' ? 'POST' : 'GET';
const r = await fetch(`${API}/admin?name=${encodeURIComponent(name)}`, { method, headers: { 'x-admin-key': KEY } });
const j = await r.json().catch(() => ({ error: `yanıt okunamadı (${r.status})` }));
if (!r.ok) {
  console.log(j.error === 'no_account' ? 'Bu adla hesap yok.' : j.error === 'forbidden' ? 'Yönetici anahtarı yanlış.' : `Hata: ${j.error}`);
  process.exit(1);
}
if (cmd === 'sifirla') {
  console.log(`${j.name} için yeni kurtarma kodu: ${j.recoveryCode}`);
  console.log('Oyuncu: Giriş yap → Şifremi unuttum → adını ve bu kodu yazıp yeni şifre belirlesin. Eski kod artık geçmez.');
} else if (remove) {
  console.log(`${j.name} silindi. Silinen satırlar: ${JSON.stringify(j.deleted)}`);
} else {
  console.log(JSON.stringify(j, null, 2));
  if (cmd === 'sil') console.log(`Hiçbir şey silinmedi. Silmek için: node tools/admin.mjs sil "${j.name}" evet`);
}
