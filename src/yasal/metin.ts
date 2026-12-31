// Gizlilik Politikası ve KVKK Aydınlatma Metni (TR/EN). Sayfaları ansiklopedinin çerçevesiyle sayfalar.ts üretir.
// Oyunun gerçekten yaptığını anlatır: toplanan veri ya da hizmet sağlayıcı değişirse metin de LEGAL_VERSION da değişir.

import { LEGAL_VERSION, TURTLE_ITEMS, TURTLE_PACKS, turtleMarket } from '../net/shared';
import { type LegalKind, legalUrl } from './liste';

/** Veri sorumlusu. */
const OWNER = { name: 'Halil (WarSimBox)', nameEn: 'Halil (WarSimBox)', email: 'warsimbox@gmail.com' };

/** Destekçi Paketi Koşulları'nın son değiştiği gün (öbür metinlerden ayrı: 2026-12-15, sandbox modu 2. ve 3. seviyede; 2026-12-28, avro). */
const SUPPORT_DATE = '2026-12-28';

const date = (lang: 'tr' | 'en', day: string = LEGAL_VERSION) => new Intl.DateTimeFormat(lang === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(`${day}T00:00:00Z`));

export interface LegalText {
  title: string;
  desc: string;
  /** Sayfa gövdesi (HTML). */
  html: string;
}

const privacyTr: LegalText = {
  title: 'Gizlilik Politikası',
  desc: 'WarSimBox hangi verileri, neden işler ve bu veriler üzerindeki hakların nelerdir.',
  html: `
<p class="legal-date">Yürürlük tarihi: ${date('tr')}</p>
<p>Bu metin, WarSimBox oynarken hangi verilerinin işlendiğini, neden işlendiğini ve bu veriler üzerindeki haklarını anlatır. Oyunu hesap açmadan, misafir olarak da oynayabilirsin. Kişisel verilerin işlenmesine ilişkin yasal bilgilendirme <a href="${legalUrl('kvkk', false)}">KVKK Aydınlatma Metni</a>’ndedir.</p>

<h2>Sorumlu kişi</h2>
<p>Veri sorumlusu: ${OWNER.name}. İletişim: ${OWNER.email}.</p>

<h2>Hangi verileri işliyoruz</h2>
<ul>
  <li><b>Hesap açarsan:</b> kullanıcı adın, e-posta adresin, şifrenin ve kurtarma kodunun özetleri, hesabın açılış ve son giriş tarihleri, oturum belirtecinin özeti, bu metinleri kabul ettiğin tarih ve sürüm, dil seçimin, e-posta tercihin. Şifren sunucuya gönderilmeden önce tarayıcında özetlenir; şifrenin ve kurtarma kodunun kendisi saklanmaz.</li>
  <li><b>E-postanı doğrularken:</b> doğrulama kodunun özeti (kod 10 dakika geçerlidir) ve gönderim sınırları için e-posta adresinin ve IP adresinin özetleri. Bunlar kısa süre sonra silinir.</li>
  <li><b>Hesabınla oynarsan:</b> buluta yüklenen oyun kayıtların, skorların (düşürme, zafer, kazanç gibi), harekât istatistiklerin, oynama süren, öğretici ve skor tablosu tercihlerin ve okuduğun haberler.</li>
  <li><b>Günlük görevler, hangar anahtarı ve görünümler:</b> o günkü görevlerin, görevlerdeki ilerlemen (cihazlarından gelen en yüksek değer), görev değiştirme hakkını kullanıp kullanmadığın, anahtarını aldığın görevler ve zamanı; anahtar bakiyen ve her anahtar hareketi (kazanma ve harcama: nedeni, zamanı, sonraki bakiye); günlük mağazanın yenileme hakkını hangi gün kullandığın; aldığın görünümler (ne zaman ve kaç anahtarla) ve uçaklarına takılı olanlar. İlerleme oyunda sayılır; sunucuya yalnız o günün görevleri için gönderilir.</li>
  <li><b>Zümrüt Kaplumbağa alırsan:</b> kaplumbağa bakiyen ve her hareketi (alım, harcama, iade: nedeni, zamanı, sonraki bakiye), kiralık kayıt yerinin bitiş tarihi; her sipariş için Xsolla’nın bize bildirdiği sipariş ve işlem numarası, paket, eklenen kaplumbağa, ödenen tutar ve para birimi, ödemenin yapıldığı ülke, sipariş durumu ve tarihleri. Fiyatın para birimi, isteğin geldiği ülkeye (Cloudflare’in IP adresinden bulduğu iki harfli ülke kodu) göre seçilir. Kart bilgilerin, fatura bilgilerin ve ödemede yazdığın e-posta adresi doğrudan Xsolla’ya girilir; bize gelmez.</li>
  <li><b>Arkadaş ekler ya da oda kurarsan:</b> oyuncu etiketin (sunucunun verdiği 6 karakter); arkadaşların, gönderdiğin ve sana gelen arkadaşlık istekleri ve tarihleri; hesabının son görüldüğü an ve bağlı olduğun oda; kurduğun ve katıldığın odalar (adı, ayarları, üyeleri, seçilen ülkeler), oda davetleri ve odanın ortak oyun kaydı. Oyunda sohbet yoktur. Telefonunun rehberine erişmeyiz.</li>
  <li><b>Bir oyuncuyu engeller ya da bildirirsen:</b> engellediğin oyuncular ve tarihi. Bildiriminde senin ve bildirdiğin oyuncunun adı ve etiketi, seçtiğin neden ve o oyuncunun kurduğu odaların adları ${OWNER.email} kutusuna e-posta olarak gelir; veritabanında saklanmaz. Engellediğin ya da bildirdiğin oyuncuya haber verilmez.</li>
  <li><b>Discord hesabını bağlarsan:</b> Discord hesabının numarası ve adı, bağladığın tarih; bağlama kodu (10 dakika geçerlidir, kullanılınca silinir).</li>
  <li><b>Discord sunucumuzda yazarsan:</b> sohbet seviyen için Discord hesabının numarası, sayılan mesajlarının sayısı ve son sayılan mesajının zamanı. Bu sayaç oyun hesabın olmasa da tutulur. Botumuz mesajlarının içeriğine bakmaz ve onları kaydetmez; dakikada en çok bir mesaj sayılır.</li>
  <li><b>Discord sunucumuzda /report ya da /suggestion kullanırsan:</b> yazdığın başlık ve ayrıntılar, hata bildirirken nerede oynadığın, eklediğin resim ve videolar, Discord hesabın. Oyun hesabına bağlanmaz ve kendi veritabanımızda tutulmaz: Discord sunucumuzda mesaj olarak durur.</li>
  <li><b>Oyundaki ankete oy verirsen:</b> seçtiğin yanıt ve tarihi. Oyunda yalnız oyların toplamı gösterilir; kimin ne seçtiği başka oyunculara gösterilmez.</li>
  <li><b>Geri bildirim gönderirsen:</b> mesajın ve türü (hata raporu ya da öneri), hesabının adı, e-posta adresin ve dil seçimin. Hata raporunda "Teknik bilgileri ekle" kutusunu işaretli bırakırsan oyunun teknik durumu da eklenir: kare hızı, ekran kartının adı, tarayıcının ve işletim sisteminin adı ve sürümü, ekran boyu, işlemci çekirdeği sayısı, grafik ayarları, oyunun süresi ve dünyadaki uçak, yapı ve yol sayıları. Geri bildirim için e-postalı hesap gerekir. Bunlar ${OWNER.email} kutusuna e-posta olarak gelir ve orada saklanır. İncelenmesini istersen mesajın, türü ve inceleme sonucu (durumu ve kazandığın katkı puanı) hesabınla birlikte veritabanında da saklanır ve sonuç sana e-postayla bildirilir. Katkı puanından gelen rütbe rozetin Profil’inde ve skor tablosunda adının yanında görünür.</li>
  <li><b>Destekçi paketi alırsan:</b> hesabında destekçi seviyen (rozetin), toplam ödeme tutarın (iadeler düşülmüş) ve ödeme sayın; her ödeme için Polar’ın bize bildirdiği sipariş numarası, tutar (vergi öncesi), iade edilen tutar, para birimi, sipariş durumu, ödeme tarihi ve o andaki toplam oynama süren (iade kuralı için). Fiyatın para birimi, isteğin geldiği ülkeye (Cloudflare’in IP adresinden bulduğu iki harfli ülke kodu) göre seçilir. Kart bilgilerin, fatura adın ve adresin, ödemede yazdığın e-posta adresi doğrudan Polar’a girilir; bize gelmez.</li>
  <li><b>Google Play kapalı testine katıldıysan:</b> hesabındaki test pilotu işareti, nasıl konduğu (Play uygulamasından giriş ya da elle) ve tarihi, test pilotu indiriminin başladığı tarih; indirimli ödemede indirimin tutarı. Kapalı test sürerken hesabınla Play uygulamasından giriş yaptığında oyun bunu (uygulamadan açıldığını ve tarayıcının Android olduğunu) sunucuya bildirir ve hesabın işaretlenir.</li>
  <li><b>Siteye giren herkes için:</b> sayfanın sunulabilmesi için IP adresin ve tarayıcı bilgilerin barındırma ve yazı tipi hizmetlerince (aşağıda) işlenir.</li>
</ul>
<p>Reklam ya da izleme çerezi ve analitik aracı kullanmıyoruz.</p>

<h2>Neden işliyoruz</h2>
<ul>
  <li>Hesabını açmak, giriş yapmanı sağlamak ve kayıtlarını başka cihazlarda sunmak.</li>
  <li>Skor tablosunu oluşturmak.</li>
  <li>E-posta adresinin sana ait olduğunu doğrulamak ve kod gönderiminin kötüye kullanılmasını önlemek.</li>
  <li>Hesabın sahibini doğrulamak; şifreni ve kurtarma kodunu kaybettiğinde yardımcı olmak.</li>
  <li>Hesabınla ilgili önemli konularda (güvenlik, hizmet değişikliği) sana ulaşmak.</li>
  <li>Hesap sayısı ve oynama süresi gibi toplu bilgilerle oyunu geliştirmek.</li>
  <li>Destekçi paketini hesabına teslim etmek (rozet ve fazladan kayıt yeri) ve iade isteklerini değerlendirmek (satın alma anındaki toplam oynama süren kaydedilir: ödemeden sonra 2,5 saat ve üstü oynandıysa iade yapılmaz).</li>
  <li>Google Play kapalı testine katılanlara test pilotu rozeti ve süreli indirim vermek.</li>
  <li>Günlük görevleri, hangar anahtarını, günlük mağazayı ve görünümleri sunmak.</li>
  <li>Zümrüt Kaplumbağa’yı hesabına teslim etmek, harcamalarını (hangar anahtarı, kiralık kayıt yeri) kaydetmek ve iade edilen siparişin kaplumbağalarını bakiyeden düşmek.</li>
  <li>Arkadaşlarını bulmanı ve aynı harekâtta birlikte oynamanızı sağlamak.</li>
  <li>Oyuncuları rahatsız edilmekten korumak ve bildirilen hesapları incelemek.</li>
  <li>Discord’da /profil yazdığında oyuncu kartını göstermek, sohbet seviyeni hesaplamak ve destekçiysen seviyenin rolünü vermek.</li>
  <li>Discord’da /report ve /suggestion ile gönderdiğin hata bildirimi ve önerileri incelemek, sonucunu sana bildirmek.</li>
</ul>

<h2>E-posta adresin</h2>
<p>Yeni hesap açmak için e-posta adresi gereklidir; daha önce açılmış hesaplarda isteğe bağlıdır. Adresin, ona gönderdiğimiz 6 haneli kodla doğrulanmadan kaydedilmez. Bir adresle yalnız bir hesap kullanılabilir. Adresin başka oyunculara ve skor tablosunda görünmez. Profil’den ekleyebilir ve değiştirebilirsin. Adresini satmayız, başkalarının reklamı için paylaşmayız.</p>
<p>Yenilik ve duyuru e-postaları yalnız ayrı kutuyu işaretlediysen, hesabında seçili dilde gönderilir. Bu kutu hesap açmanın şartı değildir. İznini istediğin zaman Profil’den, e-postalardaki bağlantıyla ya da bize yazarak geri alabilirsin.</p>

<h2>Herkese görünenler</h2>
<p>Kullanıcı adın ve skorların, skor tablosunda bütün ziyaretçilere görünür. Tablodaki profil düğmesi oyuncu profilini açar: orada hesap seviyen, rozetlerin (katkı rütben ve puanın dahil), toplam, haftalık ve harita başına skorların, harekât sayın, ülke istatistiklerin (her ülkeyle oynama süren, harekât, zafer ve düşürme sayın) ve en çok uçtuğun uçaklar görünür. E-posta adresin, hesap tarihlerin, oyun kayıtların, geri bildirimlerin ve sandbox harekâtlarının sonuçları görünmez.</p>
<p>İkisini Profil’den tek ayarla kapatabilirsin; kapalıyken adın ve skorların tabloda görünmez, oyuncu profilin de açılmaz. Kullanıcı adında gerçek adını ya da kişisel bilgilerini kullanmak zorunda değilsin. Destekçi paketi aldıysan hesap seviyen profilinde, rozetin profilinde ve skor tablosunda görünür; ödediğin tutar görünmez. Test pilotu rozetin de profilinde ve skor tablosunda görünür; indirimin görünmez.</p>

<p>Hesabı olan oyuncular seni adınla ya da etiketinle arayıp bulabilir; arama sonucunda adın, etiketin, rozetlerin ve çevrimiçi olup olmadığın görünür. Skorlarını gizlemen aramayı kapatmaz. Arkadaşların çevrimiçi olduğunu ve o an bağlı olduğun odanın adını, durumunu ve doluluğunu görür. Aynı odadaki oyuncular adını, etiketini, rozetlerini, seçtiğin ülkeyi ve uçaklarının görünümlerini görür. Engellediğin oyuncu seni aramada bulamaz, sana istek gönderemez ve kurduğun odaya girmek için izin isteyemez.</p>
<p>Discord hesabını bağlayıp sunucumuzda /profil yazarsan oyuncu kartın o kanaldaki herkese görünür: adın, rozetlerin, skorların, en çok uçtuğun uçak ve sohbet seviyen. Kartını yalnız sen çağırabilirsin. Skorlarını Profil’den kapattıysan kartta skorların ve uçağın görünmez. Destekçi paketi aldıysan hesabını bağlayınca Discord sunucumuzda destekçi seviyenin rolünü kendiliğinden alırsın: rolü sunucudaki herkes görür, bağlantıyı kaldırınca rol de kalkar. Oyunda ve skor tablosunda Discord hesabın görünmez.</p>
<p>Discord’da /report ya da /suggestion ile gönderdiğini önce yalnız sen, moderatörler ve sunucunun sahibi görür. Onaylanırsa Discord adın, eklediğin dosyalar ve durumuyla birlikte sunucudaki herkese açılır; onaylanmazsa yayınlanmaz. Sonucunu botumuz sana Discord’dan bildirir.</p>

<h2>Kimlerle paylaşıyoruz</h2>
<ul>
  <li><b>Cloudflare, Inc. (ABD):</b> sitenin barındırılması, sunucu ve veritabanı. Hesap ve oyun verilerin burada saklanır.</li>
  <li><b>Google LLC (ABD):</b> e-postaların ${OWNER.email} hesabından gönderilmesi ve geri bildirimlerin bu kutuda saklanması (Gmail; e-posta adresin ve e-postanın içeriği), yazı tipleri (Google Fonts; IP adresin). Önceki sürümde gönderilen geri bildirimler Google Forms’ta durur.</li>
  <li><b>Polar (polar.sh):</b> destekçi paketinin satıcısı ve ödeme sayfası. Ödeme Polar’ın sayfasında yapılır; kart bilgilerin, fatura bilgilerin ve e-posta adresin doğrudan Polar’a girilir. Polar’a bizden yalnız oyundaki hesap numaran (adın ya da e-postan değil) ve vergi hesabı için IP adresin gider. Polar bu verileri satıcı olarak kendi gizlilik politikasına göre işler.</li>
  <li><b>Xsolla (xsolla.com):</b> Zümrüt Kaplumbağa’nın satıcısı ve ödeme sayfası. Ödeme Xsolla’nın sayfasında yapılır; kart bilgilerin, fatura bilgilerin ve e-posta adresin doğrudan Xsolla’ya girilir. Xsolla’ya bizden yalnız oyundaki hesap numaran (adın ya da e-postan değil), fiyat için ülke kodun ve dil seçimin gider. Xsolla bu verileri satıcı olarak kendi gizlilik politikasına göre işler.</li>
  <li><b>Discord, Inc. (ABD):</b> Discord sunucumuz ve botumuz. /profil yazdığında karttaki bilgiler Discord’a gönderilir ve orada mesaj olarak durur; destekçiysen seviyenin rolü de orada kaydedilir. /report ve /suggestion ile gönderdiklerin de orada mesaj olarak durur. Hesabını yalnız kendin bağlarsan Discord’a veri gider; Discord kendi kullanıcı verilerini kendi gizlilik politikasına göre işler.</li>
</ul>
<p>Toplu gönderim için başka bir e-posta hizmeti kullanırsak adresin o hizmete de aktarılır ve hizmet bu listeye eklenir. Veritabanımız şu an Cloudflare’in Doğu Avrupa bölgesinde çalışıyor; bu konum kesin bir taahhüt değildir. Site Cloudflare’in dünya genelindeki ağı üzerinden sunulur. Yani verilerin Türkiye dışında işlenir. Yasal bir zorunluluk olduğunda veriler yetkili kurumlarla da paylaşılabilir.</p>

<h2>Tarayıcında saklananlar</h2>
<p>Oturumun, ayarların, dil seçimin ve kayıtlarının bir kopyası tarayıcında (localStorage ve IndexedDB) durur. Bunlar oyunun çalışması için gereklidir ve tarayıcı verilerini temizlediğinde silinir. Destekçi rozetin ve kayıt yeri sayın da hesabının bu kopyasında durur. Günlük görev sayaçların ve görünümlerinin bir kopyası da burada durur (internetsizken de sayılsın ve görünsün diye). Tanıtım aralarının ne zaman gösterileceğini belirleyen sayaç (oynama süresi ve son tanıtım arasından beri geçen süre) da yalnız tarayıcında tutulur, bize gönderilmez. Tanıtım araları için reklam ağı kullanılmaz ve hiçbir veri paylaşılmaz.</p>

<h2>Ne kadar saklıyoruz</h2>
<p>Hesap ve oyun verilerin, hesabın açık kaldığı sürece saklanır. Her hesapta 2 oyun kaydı yeri vardır; destekçi paketiyle 3 ya da 4 olur. 25 Kasım 2026’dan önce açılmış hesaplarda üçüncü kayıt silinmez: yüklenebilir ama üstüne yazılamaz, silinince bu yer kalkar. Yeni kayıt, seçilen yerdeki eski kaydın yerini alır. Kayıt sayın tutabileceğin sayıyı aşarsa (yer sayısı azaldığında ya da bir ödeme iade edildiğinde) oyunda uyarı gösterilir; kural değişikliğinin yayınlandığı ya da iadenin yapıldığı günden 7 gün sonra hâlâ fazlaysa en eski kayıtların silinir; bunun için oyuna girmen beklenmez. Destekçi paketi sipariş kayıtların hesabınla birlikte saklanır ve hesabınla birlikte silinir; Polar’ın tuttuğu satış kayıtları Polar’ın kurallarına tabidir. Günlük görev kayıtların, hangar anahtarların, kaplumbağa bakiyen ve görünümlerin de hesabınla birlikte saklanır ve hesabınla birlikte silinir. Etiketin, arkadaşların, arkadaşlık isteklerin, engellediklerin, oda üyeliklerin ve davetlerin hesabınla birlikte silinir. Kurduğun odalar, sen silince ya da hesabını silince ortak kayıtlarıyla birlikte herkesten silinir. Başkasının kurduğu bir odada oynadıysan adın, o oda silinene dek odanın kaydında kalabilir. Hesabını Profil’den kendin silebilirsin (şifren sorulur). Şifreni kaybettiysen bize yaz; başvurunu en geç 30 gün içinde sonuçlandırırız. Yasal olarak saklanması gereken veriler bunun dışındadır. Hesabın, kayıtların, skorların ve oturumların veritabanından birlikte silinir. Silinen veriler veritabanı yedeklerinde en çok 30 gün daha kalabilir; bu sürenin sonunda kendiliğinden yok olur. Oturumlar 90 gün sonra kapanır ve silinir. Sunucunun teknik kayıtları en çok 7 gün tutulur; Cloudflare’in kendi ağ kayıtları kendi kurallarına tabidir. İncelenmesini istediğin geri bildirimler ve katkı puanın hesabınla birlikte saklanır ve hesabınla birlikte silinir. Geri bildirimlerin e-posta kopyaları kutumuzda durur, hesabını silmek onları silmez: silinmesini istiyorsan bize hesabının adını belirt. Oyuncu bildirimlerinin e-posta kopyaları için de aynısı geçerlidir. Discord bağlantın, Profil’den kaldırınca ya da hesabını silince silinir. Discord’daki sohbet sayacın bir yıl yazmazsan kendiliğinden, bize yazarsan isteğinle silinir. Discord’a gönderilmiş kartlar ve /report ya da /suggestion ile gönderdiklerin orada silinene dek kalır; silinmesini istersen bize yaz.</p>

<h2>Güvenlik</h2>
<p>Bağlantı HTTPS ile şifrelenir; şifre, kurtarma kodu ve oturum belirteçleri yalnız özet olarak saklanır. E-posta adresin sana yazabilmemiz için okunabilir biçimde saklanır. Hiçbir sistem tam güvenli değildir; başka yerde kullandığın bir şifreyi burada kullanma.</p>

<h2>18 yaşından küçüksen</h2>
<p>Hesabı anne, baba ya da vasinin bilgisi ve izniyle aç. Misafir olarak oynamak için hesap gerekmez.</p>

<h2>Değişiklikler</h2>
<p>Bu metin değişirse yürürlük tarihi güncellenir. Önemli değişiklikleri oyunda duyururuz.</p>
`,
};

const privacyEn: LegalText = {
  title: 'Privacy Policy',
  desc: 'What data WarSimBox processes, why, and your rights over it.',
  html: `
<p class="legal-date">Effective date: ${date('en')}. This is a translation; the Turkish text prevails.</p>
<p>This policy explains what data is processed when you play WarSimBox, why, and your rights over it. You can also play as a guest without an account. The statutory notice on personal data is in the <a href="${legalUrl('kvkk', true)}">KVKK Privacy Notice</a>.</p>

<h2>Who is responsible</h2>
<p>Data controller: ${OWNER.nameEn}. Contact: ${OWNER.email}.</p>

<h2>What we process</h2>
<ul>
  <li><b>If you create an account:</b> your user name, email address, hashes of your password and recovery code, account creation and last login dates, a hash of your session token, the date and version of these texts you accepted, your language, and your email preference. Your password is hashed in your browser before it is sent; neither the password nor the recovery code itself is stored.</li>
  <li><b>While verifying your email:</b> a hash of the verification code (valid for 10 minutes) and, for sending limits, hashes of your email and IP addresses. These are deleted shortly afterwards.</li>
  <li><b>If you play with an account:</b> saves uploaded to the cloud, your scores (such as kills, wins and earnings), campaign statistics, play time, tutorial and leaderboard preferences and the news items you have read.</li>
  <li><b>Daily quests, hangar keys and looks:</b> your quests for the day, your progress on them (the highest value reported by your devices), whether you have used your quest change, the quests whose key you collected and when; your key balance and every key movement (earned or spent: the reason, the time and the balance after it); the day you used the daily shop’s refresh; the looks you bought (when, and for how many keys) and which are on your aircraft. Progress is counted in the game and sent to the server only for that day’s quests.</li>
  <li><b>If you buy Emerald Turtles:</b> your turtle balance and every movement (purchase, spending, refund: the reason, the time and the balance after it) and when your rented save slot ends; for each order, the order and transaction numbers Xsolla reports to us, the package, the turtles added, the amount paid and its currency, the country of payment, the order status and its dates. The currency of the price is chosen from the country your request comes from (the two-letter country code Cloudflare derives from your IP address). Your card details, billing details and the email address you give when paying go straight to Xsolla and never reach us.</li>
  <li><b>If you add friends or open a room:</b> your player tag (6 characters given by the server); your friends, the friend requests you sent and received, and their dates; when your account was last seen and the room you are connected to; the rooms you opened or joined (name, settings, members, chosen nations), room invites and the room’s shared save. The game has no chat. We do not access your phone’s contacts.</li>
  <li><b>If you link your Discord account:</b> your Discord account number and name and the date you linked it; the link code (valid for 10 minutes, deleted once used).</li>
  <li><b>If you write in our Discord server:</b> for your chat level, your Discord account number, how many of your messages were counted and the time of the last counted one. This counter is kept even if you have no game account. Our bot does not look at the content of your messages and does not store them; at most one message per minute is counted.</li>
  <li><b>If you use /report or /suggestion in our Discord server:</b> the title and details you write, where you play (for a bug), the pictures and videos you add, and your Discord account. It is not tied to your game account and is not kept in our own database: it stays in our Discord server as messages.</li>
  <li><b>If you vote in an in-game poll:</b> the answer you chose and when. The game only shows the totals; other players are never shown who chose what.</li>
  <li><b>If you block or report a player:</b> the players you blocked and when. A report arrives as email in the ${OWNER.email} mailbox with your name and tag, the reported player’s name and tag, the reason you chose and the names of the rooms that player opened; it is not stored in the database. The player you block or report is not told.</li>
  <li><b>If you send feedback:</b> your message and its type (bug report or suggestion), your account name, email address and language. If you leave the "Attach technical details" box ticked on a bug report, the game's technical state is attached too: frame rate, graphics card name, browser and operating system name and version, screen size, number of processor cores, graphics settings, game length and the number of aircraft, buildings and roads in the world. Feedback needs an account with an email. These arrive as email in the ${OWNER.email} mailbox and are kept there. If you ask for a review, your message, its type and the outcome of the review (its status and the contribution points you earned) are also kept in the database with your account, and the outcome is sent to you by email. The rank badge from your contribution points appears in your Profile and next to your name on the leaderboard.</li>
  <li><b>If you buy a supporter pack:</b> on your account, your supporter level (your badge), your total paid (minus refunds) and your number of payments; for each payment, the order number, amount (before tax), refunded amount, currency, order status, payment date and your total play time at that moment (for the refund rule), as reported to us by Polar. The currency of the price is chosen from the country your request comes from (the two-letter country code Cloudflare derives from your IP address). Your card details, billing name and address and the email you enter at checkout go straight to Polar; they never reach us.</li>
  <li><b>If you joined the Google Play closed test:</b> the test pilot mark on your account, how it was set (logging in from the Play app or by hand) and when, the date your test pilot discount started; for a discounted payment, the amount of the discount. While the closed test runs, when you log in with your account in the Play app, the game reports this to the server (that it was opened from the app and that the browser is Android) and your account is marked.</li>
  <li><b>For every visitor:</b> to serve the page, your IP address and browser details are processed by the hosting and font services listed below.</li>
</ul>
<p>We use no advertising or tracking cookies and no analytics tools.</p>

<h2>Why we process it</h2>
<ul>
  <li>To create your account, log you in and make your saves available on other devices.</li>
  <li>To build the leaderboard.</li>
  <li>To verify that an email address is yours and prevent abuse of code sending.</li>
  <li>To verify who owns an account and help if you lose your password and recovery code.</li>
  <li>To contact you about important account matters (security, service changes).</li>
  <li>To improve the game with aggregate figures such as account numbers and play time.</li>
  <li>To deliver the supporter pack to your account (badge and extra save slots) and to assess refund requests (your total play time at purchase is recorded: no refund is given if you have played 2.5 hours or more since paying).</li>
  <li>To give those who joined the Google Play closed test the test pilot badge and a time-limited discount.</li>
  <li>To provide daily quests, hangar keys, the daily shop and looks.</li>
  <li>To deliver Emerald Turtles to your account, record what you spend them on (hangar keys, a rented save slot) and take the turtles of a refunded order off your balance.</li>
  <li>To let you find your friends and play the same campaign together.</li>
  <li>To protect players from harassment and look into reported accounts.</li>
  <li>To show your player card when you type /profile in Discord, to work out your chat level and, if you are a supporter, to give you the role of your level.</li>
  <li>To review the bug reports and suggestions you send with /report and /suggestion in Discord and to tell you the outcome.</li>
</ul>

<h2>Your email address</h2>
<p>An email address is required to create a new account and optional for accounts created earlier. It is not saved until verified with a 6-digit code we send to it. An address can be used for only one account. It is not shown to other players or on the leaderboard. You can add or change it in your Profile. We do not sell it or share it for other parties’ advertising.</p>
<p>News and announcement emails are sent only if you ticked the separate box, in the language selected on your account. That box is not a condition of having an account. You can withdraw at any time in your Profile, through the link in the emails or by writing to us.</p>

<h2>What is public</h2>
<p>Your user name and scores are visible to every visitor on the leaderboard. The profile button there opens your player profile, which shows your account level, your badges (including your contribution rank and points), your total, weekly and per-map scores, your number of campaigns, your nation statistics (play time, campaigns, wins and kills with each nation) and the aircraft you fly most. It does not show your email address, account dates, saves, feedback or the results of sandbox campaigns.</p>
<p>You can turn both off with a single setting in your Profile; while it is off, your name and scores do not appear on the leaderboard and your player profile cannot be opened. Your user name does not have to be your real name or contain personal details. If you bought a supporter pack, your account level is shown in your profile and your badge in your profile and on the leaderboard; the amount you paid is not. Your test pilot badge is also shown in your profile and on the leaderboard; your discount is not.</p>

<p>Players with an account can find you by your name or tag; the result shows your name, tag, badges and whether you are online. Hiding your scores does not turn this off. Your friends see when you are online and the name, state and number of players of the room you are connected to. Players in the same room see your name, tag, badges, chosen nation and the looks of your aircraft. A player you block cannot find you in search, send you requests or ask to join a room you opened.</p>
<p>If you link your Discord account and type /profile in our server, your player card is visible to everyone in that channel: your name, badges, scores, the aircraft you fly most and your chat level. Only you can call up your card. If you turned your scores off in your Profile, the card shows neither your scores nor your aircraft. If you have the supporter pack, linking your account also gives you the role of your supporter level in our Discord server: everyone in the server can see the role, and it is removed when you unlink your account. Your Discord account is not shown in the game or on the leaderboard.</p>
<p>What you send with /report or /suggestion in Discord is at first visible only to you, the moderators and the server owner. If it is approved, it opens to everyone in the server with your Discord name, the files you added and its status; if not, it is not published. Our bot tells you the outcome in Discord.</p>

<h2>Who we share it with</h2>
<ul>
  <li><b>Cloudflare, Inc. (USA):</b> site hosting, server and database. Your account and game data are stored here.</li>
  <li><b>Google LLC (USA):</b> sending email from the ${OWNER.email} account and keeping feedback in that mailbox (Gmail; your email address and the email’s content), and fonts (Google Fonts; your IP address). Feedback sent with earlier versions remains in Google Forms.</li>
  <li><b>Polar (polar.sh):</b> seller of the supporter pack and its payment page. You pay on Polar’s page; your card details, billing details and email address go straight to Polar. From us, Polar receives only your in-game account number (not your name or email) and your IP address for tax purposes. Polar processes this data as the seller under its own privacy policy.</li>
  <li><b>Xsolla (xsolla.com):</b> seller of Emerald Turtles and their payment page. You pay on Xsolla’s page; your card details, billing details and email address go straight to Xsolla. From us, Xsolla receives only your in-game account number (not your name or email), your country code for the price and your language. Xsolla processes this data as the seller under its own privacy policy.</li>
  <li><b>Discord, Inc. (USA):</b> our Discord server and bot. When you type /profile, the details on the card are sent to Discord and stay there as a message; if you are a supporter, the role of your level is recorded there too. What you send with /report and /suggestion also stays there as messages. Data goes to Discord only if you link your account yourself; Discord processes its own users’ data under its own privacy policy.</li>
</ul>
<p>If we use another email service for bulk sending, your address is also transferred to that service and it is added to this list. Our database currently runs in Cloudflare’s Eastern Europe region; this location is not a firm commitment. The site is served through Cloudflare’s global network. Your data is therefore processed outside Türkiye. Data may also be shared with competent authorities where the law requires it.</p>

<h2>What is kept in your browser</h2>
<p>Your session, settings, language and a copy of your saves are kept in your browser (localStorage and IndexedDB). The game needs them to work, and they are deleted when you clear your browser data. Your supporter badge and save slot count are also kept in this copy of your account. A copy of your daily quest counters and your looks is kept there too (so they keep counting and showing while you are offline). The counter that decides when promo breaks are shown (play time and time since the last promo break) is also kept only in your browser and never sent to us. No ad network is used for promo breaks and no data is shared.</p>

<h2>How long we keep it</h2>
<p>Account and game data are kept for as long as your account exists. Each account has 2 game save slots, or 3 or 4 with the supporter pack; a new save replaces the old one in the slot you choose. Accounts created before 25 November 2026 keep a third save: it can be loaded but not overwritten, and the slot goes away once it is deleted. If you have more saves than you can keep (when the number of slots goes down or a payment is refunded), the game shows a notice; if you still have too many 7 days after the rule change was published or the refund was made, your oldest saves are deleted, whether or not you have logged in. Your supporter pack order records are kept with your account and deleted with it; the sales records kept by Polar follow Polar’s own rules. Your daily quest records, hangar keys, turtle balance and looks are also kept with your account and deleted with it. Your tag, friends, friend requests, blocked players, room memberships and invites are deleted with your account. Rooms you opened are deleted for everyone, with their shared saves, when you delete them or your account. If you played in a room opened by someone else, your name may remain in that room’s save until the room is deleted. You can delete your account yourself in your Profile (your password is required). If you have lost your password, write to us and we conclude your request within 30 days at the latest. Data the law requires us to keep is excepted. Your account, saves, scores and sessions are deleted from the database together. Deleted data may remain in database backups for up to 30 more days, after which it disappears automatically. Sessions end and are deleted after 90 days. The server’s technical logs are kept for up to 7 days; Cloudflare’s own network logs follow its own rules. Feedback you asked to have reviewed and your contribution points are kept with your account and deleted with it. Email copies of your feedback stay in our mailbox and deleting your account does not delete them: to have them deleted, tell us your account name. The same applies to player reports. Your Discord link is deleted when you remove it in your Profile or delete your account. Your chat counter in Discord is deleted by itself if you do not write for a year, or on request if you write to us. Cards already sent to Discord and what you sent with /report or /suggestion stay there until they are deleted there; write to us if you want them deleted.</p>

<h2>Security</h2>
<p>Connections are encrypted with HTTPS; passwords, recovery codes and session tokens are stored only as hashes. Your email address is stored in readable form so that we can write to you. No system is fully secure, so do not reuse a password from elsewhere.</p>

<h2>If you are under 18</h2>
<p>Create an account only with the knowledge and permission of a parent or guardian. Playing as a guest needs no account.</p>

<h2>Changes</h2>
<p>If this policy changes, the effective date is updated. We announce important changes in the game.</p>
`,
};

const kvkkTr: LegalText = {
  title: 'KVKK Aydınlatma Metni',
  desc: 'WarSimBox hesapları için 6698 sayılı Kişisel Verilerin Korunması Kanunu kapsamında aydınlatma metni.',
  html: `
<p class="legal-date">Yürürlük tarihi: ${date('tr')}</p>
<p>Bu metin, 6698 sayılı Kişisel Verilerin Korunması Kanunu’nun (KVKK) 10. maddesi uyarınca hazırlanmıştır. Ayrıntılar <a href="${legalUrl('privacy', false)}">Gizlilik Politikası</a>’ndadır.</p>

<h2>Veri sorumlusu</h2>
<p>${OWNER.name}. İletişim: ${OWNER.email}.</p>

<h2>İşlenen veriler ve amaçlar</h2>
<div class="legal-scroll"><table>
  <thead><tr><th>Veri</th><th>Amaç</th><th>Hukuki sebep (KVKK m. 5)</th></tr></thead>
  <tbody>
    <tr><td>Kullanıcı adı, e-posta adresi, şifre ve kurtarma kodu özetleri, hesap tarihleri, oturum özeti</td><td>Hesabın açılması ve yönetimi, hesap sahibinin doğrulanması, hesapla ilgili önemli bildirimler</td><td>Sözleşmenin kurulması ve ifası (m. 5/2-c); meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Oyun kayıtları, skorlar, harekât istatistikleri, oynama süresi, tercihler, okunan haberler</td><td>Oyun hizmetinin sunulması, skor tablosu ve herkese açık oyuncu profili (Profil’den kapatılabilir), oyunun toplu bilgilerle geliştirilmesi</td><td>Sözleşmenin ifası (m. 5/2-c); meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Metinlerin kabul tarihi ve sürümü, e-posta izni kaydı</td><td>Kabulün ve iznin kanıtlanması</td><td>Bir hakkın tesisi, kullanılması veya korunması (m. 5/2-e)</td></tr>
    <tr><td>Doğrulama kodu özeti, e-posta ve IP adresi özetleri</td><td>E-posta adresinin doğrulanması, kod gönderiminin kötüye kullanılmasının önlenmesi</td><td>Sözleşmenin kurulması (m. 5/2-c); meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>IP adresi ve tarayıcı bilgileri</td><td>Sitenin sunulması ve güvenliği</td><td>Meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Geri bildirimde yazılan ileti ve türü, hesabın adı, e-posta adresi ve dil seçimi; hata raporunda kullanıcı işaretli bıraktıysa oyunun teknik durumu (kare hızı, ekran kartı, tarayıcı ve işletim sistemi, ekran, grafik ayarları, oyunun büyüklüğü); incelenmesi istenirse inceleme sonucu ve katkı puanı</td><td>Görüşlerin değerlendirilmesi; incelenmesi istenen geri bildirimin sonucunun bildirilmesi ve katkı puanının verilmesi</td><td>Meşru menfaat (m. 5/2-f); inceleme istenirse sözleşmenin kurulması veya ifası (m. 5/2-c)</td></tr>
    <tr><td>E-posta adresi ve dil seçimi (yalnız izin verdiysen)</td><td>Yenilik ve duyuru e-postaları</td><td>Açık rıza (m. 5/1)</td></tr>
    <tr><td>Destekçi seviyesi, toplam ödeme tutarı, ödeme sayısı; her ödeme için sipariş numarası, tutar, iade tutarı, para birimi, durum, tarih ve o andaki toplam oynama süresi; fiyatın para birimi için isteğin geldiği ülke</td><td>Destekçi paketinin hesaba teslimi (rozet, kayıt yeri), iade isteklerinin değerlendirilmesi</td><td>Sözleşmenin kurulması ve ifası (m. 5/2-c); bir hakkın tesisi, kullanılması veya korunması (m. 5/2-e)</td></tr>
    <tr><td>Test pilotu işareti, nasıl ve ne zaman konduğu, indirimin başladığı tarih, indirimli ödemede indirimin tutarı; işaret için Play uygulamasından açılış ve tarayıcının Android olduğu bilgisi</td><td>Google Play kapalı testine katılanlara rozet ve süreli indirim verilmesi</td><td>Sözleşmenin kurulması ve ifası (m. 5/2-c); meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Günlük görevler, görevlerdeki ilerleme, görev değiştirme ve anahtar alma kayıtları; hangar anahtarı bakiyesi ve hareketleri; günlük mağazanın yenilendiği gün; alınan görünümler (zamanı, ödenen anahtar) ve takılı olanlar</td><td>Günlük görevlerin, hangar anahtarının, günlük mağazanın ve görünümlerin sunulması</td><td>Sözleşmenin ifası (m. 5/2-c)</td></tr>
    <tr><td>Zümrüt Kaplumbağa bakiyesi ve hareketleri, kiralık kayıt yerinin bitiş tarihi; her sipariş için sipariş ve işlem numarası, paket, eklenen kaplumbağa, tutar, para birimi, ödeme ülkesi, durum ve tarihler; fiyatın para birimi için isteğin geldiği ülke</td><td>Kaplumbağaların hesaba teslimi, harcamaların kaydı, iade edilen siparişlerin bakiyeden düşülmesi</td><td>Sözleşmenin ifası (m. 5/2-c)</td></tr>
    <tr><td>Oyuncu etiketi, arkadaşlar ve arkadaşlık istekleri, son görülme anı ve bağlı olunan oda, odalar ile üyeleri, ayarları, davetleri ve ortak oyun kaydı</td><td>Arkadaş bulma ve arkadaşlarla birlikte oynama</td><td>Sözleşmenin ifası (m. 5/2-c)</td></tr>
    <tr><td>Bağlanan Discord hesabının numarası ve adı, bağlama tarihi ve kodu; Discord sunucumuzda yazan kişinin Discord hesap numarası, sayılan mesajlarının sayısı ve son sayılan mesajın zamanı (mesajların içeriği işlenmez)</td><td>Kullanıcının isteğiyle oyuncu kartının Discord’da gösterilmesi, destekçi seviyesinin rolünün verilmesi, sohbet seviyesinin hesaplanması</td><td>Sözleşmenin ifası (m. 5/2-c); meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Discord sunucumuzda /report ya da /suggestion ile gönderilen hata bildirimi ve öneriler: Discord hesabı, yazı, nerede oynandığı, eklenen resim ve videolar</td><td>Bildirimlerin incelenmesi, onaylananların sunucuda durumuyla birlikte yayınlanması, sonucun gönderene bildirilmesi</td><td>Meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Oyun içi ankette verilen oy ve tarihi</td><td>Oyunun geliştirilmesine oyuncuların katılması, bir hesabın bir kez oy vermesi</td><td>Meşru menfaat (m. 5/2-f)</td></tr>
    <tr><td>Engellenen oyuncular; oyuncu bildiriminde bildirenin ve bildirilenin adı ve etiketi, neden ve bildirilenin kurduğu odaların adları</td><td>Oyuncuların rahatsız edilmekten korunması, bildirilen hesapların incelenmesi</td><td>Meşru menfaat (m. 5/2-f)</td></tr>
  </tbody>
</table></div>

<h2>Toplama yöntemi</h2>
<p>Veriler, hesap ve geri bildirim formlarını doldurman ve oyunu oynaman sırasında elektronik ortamda, otomatik yollarla toplanır.</p>

<h2>Aktarım</h2>
<p>Veriler, hizmetin sunulması amacıyla barındırma ve veritabanı hizmeti veren Cloudflare, Inc. ile e-posta (Gmail) ve yazı tipi hizmeti veren Google LLC’ye aktarılır; önceki sürümde gönderilen geri bildirimler Google Forms’ta durur. Toplu gönderim için başka bir e-posta hizmeti kullanılırsa adres o hizmete de aktarılır ve hizmet Gizlilik Politikası’nda belirtilir. Bu şirketler ABD merkezlidir. Veritabanı şu an Cloudflare’in Doğu Avrupa bölgesinde çalışır (kesin bir taahhüt değildir) ve site Cloudflare’in dünya genelindeki ağı üzerinden sunulur; yani veriler yurt dışında işlenir. Destekçi paketi alan kullanıcının hesap numarası ve IP adresi, satıcı ve ödeme hizmeti olarak Polar’a (ABD merkezli) aktarılır. Zümrüt Kaplumbağa alan kullanıcının hesap numarası, ülke kodu ve dil seçimi, satıcı ve ödeme hizmeti olarak Xsolla’ya (ABD merkezli) aktarılır. Kart ve fatura bilgileri doğrudan Polar’a ya da Xsolla’ya girilir, veri sorumlusuna ulaşmaz. Discord hesabını bağlayan kullanıcı Discord sunucumuzda oyuncu kartını çağırırsa karttaki bilgiler, destekçiyse seviyesinin rolü Discord, Inc.’e (ABD merkezli) aktarılır. Veriler yasal zorunluluk hâlinde yetkili kamu kurumlarıyla da paylaşılabilir.</p>

<h2>Saklama ve silme</h2>
<p>Hesap ve oyun verileri hesap açık kaldığı sürece saklanır. Hesap başına 2 oyun kaydı yeri tutulur (destekçi paketiyle 3 ya da 4; 25 Kasım 2026’dan önce açılmış hesaplarda üçüncü kayıt silinmeden kalır). Kayıt sayısı tutulabilecek sayıyı aşarsa kural değişikliğinin ya da iadenin tarihinden 7 gün sonra en eski kayıtlar silinir. Destekçi paketi sipariş kayıtları hesapla birlikte silinir. Günlük görev kayıtları, hangar anahtarları, kaplumbağa bakiyesi ve görünümler de hesapla birlikte silinir. Etiket, arkadaşlar, istekler, engellenenler, oda üyelikleri ve kurulan odalar da hesapla birlikte silinir; başkasının odasında oynayan kullanıcının adı, o oda silinene dek odanın kaydında kalabilir. Hesap Profil’den silinebilir; yazılı silme başvurusu en geç 30 gün içinde sonuçlandırılır. Discord bağlantısı Profil’den kaldırılınca ya da hesap silinince, Discord’daki sohbet sayacı bir yıl yazılmazsa ya da istek üzerine silinir; /report ve /suggestion ile gönderilenler istek üzerine silinir. Silinen veriler veritabanı yedeklerinde en çok 30 gün daha kalabilir, sunucunun teknik kayıtları en çok 7 gün tutulur. Ayrıntılar <a href="${legalUrl('privacy', false)}">Gizlilik Politikası</a>’ndadır.</p>

<h2>KVKK m. 11 kapsamındaki hakların</h2>
<ul>
  <li>Kişisel verilerinin işlenip işlenmediğini öğrenme, işlenmişse bilgi isteme,</li>
  <li>İşlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme,</li>
  <li>Aktarıldığı üçüncü kişileri bilme,</li>
  <li>Eksik veya yanlış işlenmişse düzeltilmesini isteme,</li>
  <li>Kanuni şartlar çerçevesinde silinmesini veya yok edilmesini isteme,</li>
  <li>Düzeltme ve silme işlemlerinin aktarılan üçüncü kişilere bildirilmesini isteme,</li>
  <li>Otomatik sistemlerle analiz edilmesi sonucu aleyhine bir sonuç çıkmasına itiraz etme,</li>
  <li>Kanuna aykırı işleme nedeniyle zarara uğrarsan zararın giderilmesini talep etme.</li>
</ul>

<h2>Başvuru</h2>
<p>Haklarını kullanmak için, kullanıcı adını belirterek ${OWNER.email} adresine yazabilirsin. Başvurun en geç 30 gün içinde ücretsiz olarak sonuçlandırılır; işlemin ayrıca bir maliyet gerektirmesi hâlinde Kişisel Verileri Koruma Kurulu’nun belirlediği ücret alınabilir.</p>
`,
};

const kvkkEn: LegalText = {
  title: 'KVKK Privacy Notice',
  desc: 'Notice for WarSimBox accounts under Turkish Personal Data Protection Law No. 6698 (KVKK).',
  html: `
<p class="legal-date">Effective date: ${date('en')}. This is a translation; the Turkish text prevails.</p>
<p>This notice is given under Article 10 of Turkish Personal Data Protection Law No. 6698 (KVKK). See the <a href="${legalUrl('privacy', true)}">Privacy Policy</a> for details.</p>

<h2>Data controller</h2>
<p>${OWNER.nameEn}. Contact: ${OWNER.email}.</p>

<h2>Data processed and purposes</h2>
<div class="legal-scroll"><table>
  <thead><tr><th>Data</th><th>Purpose</th><th>Legal basis (KVKK Art. 5)</th></tr></thead>
  <tbody>
    <tr><td>User name, email address, password and recovery code hashes, account dates, session hash</td><td>Creating and managing the account, verifying its owner, important account notices</td><td>Formation and performance of a contract (5/2-c); legitimate interest (5/2-f)</td></tr>
    <tr><td>Saves, scores, campaign statistics, play time, preferences, news items read</td><td>Providing the game, the leaderboard and the public player profile (can be turned off in the Profile), improving the game with aggregate figures</td><td>Performance of a contract (5/2-c); legitimate interest (5/2-f)</td></tr>
    <tr><td>Date and version of accepted texts, email permission record</td><td>Proving acceptance and permission</td><td>Establishing, exercising or protecting a right (5/2-e)</td></tr>
    <tr><td>Verification code hash, email and IP address hashes</td><td>Verifying the email address, preventing abuse of code sending</td><td>Formation of a contract (5/2-c); legitimate interest (5/2-f)</td></tr>
    <tr><td>IP address and browser details</td><td>Serving and securing the site</td><td>Legitimate interest (5/2-f)</td></tr>
    <tr><td>Feedback message and its type, account name, email address and language; on a bug report, if the user leaves the box ticked, the game's technical state (frame rate, graphics card, browser and operating system, screen, graphics settings, game size); if a review is requested, its outcome and contribution points</td><td>Reviewing feedback; reporting the outcome of a requested review and awarding contribution points</td><td>Legitimate interest (5/2-f); where a review is requested, establishing or performing a contract (5/2-c)</td></tr>
    <tr><td>Email address and language (only if you gave permission)</td><td>News and announcement emails</td><td>Explicit consent (5/1)</td></tr>
    <tr><td>Supporter level, total paid, number of payments; for each payment the order number, amount, refunded amount, currency, status, date and total play time at that moment; the country a request comes from, for the currency of the price</td><td>Delivering the supporter pack to the account (badge, save slots), assessing refund requests</td><td>Formation and performance of a contract (5/2-c); establishing, exercising or protecting a right (5/2-e)</td></tr>
    <tr><td>Test pilot mark, how and when it was set, the date the discount started, the discount amount of a discounted payment; for the mark, that the game was opened from the Play app and the browser is Android</td><td>Giving those who joined the Google Play closed test a badge and a time-limited discount</td><td>Formation and performance of a contract (5/2-c); legitimate interest (5/2-f)</td></tr>
    <tr><td>Daily quests, progress on them, quest change and key collection records; hangar key balance and movements; the day the daily shop was refreshed; looks bought (when, keys paid) and which are worn</td><td>Providing daily quests, hangar keys, the daily shop and looks</td><td>Performance of a contract (5/2-c)</td></tr>
    <tr><td>Emerald Turtle balance and movements, when a rented save slot ends; for each order the order and transaction numbers, package, turtles added, amount, currency, country of payment, status and dates; the country a request comes from, for the currency of the price</td><td>Delivering turtles to the account, recording what they are spent on, taking refunded orders off the balance</td><td>Performance of a contract (5/2-c)</td></tr>
    <tr><td>Player tag, friends and friend requests, last seen time and connected room, rooms with their members, settings, invites and shared save</td><td>Finding friends and playing together with them</td><td>Performance of a contract (5/2-c)</td></tr>
    <tr><td>Number and name of a linked Discord account, the link date and code; for people who write in our Discord server, their Discord account number, how many of their messages were counted and the time of the last counted one (message content is not processed)</td><td>Showing the player card in Discord at the user’s request, giving the role of the supporter level, working out the chat level</td><td>Performance of a contract (5/2-c); legitimate interest (5/2-f)</td></tr>
    <tr><td>Bug reports and suggestions sent with /report or /suggestion in our Discord server: Discord account, text, where the user plays, pictures and videos added</td><td>Reviewing them, publishing approved ones in the server with their status, telling the sender the outcome</td><td>Legitimate interest (5/2-f)</td></tr>
    <tr><td>Your vote in an in-game poll and when you cast it</td><td>Letting players take part in developing the game, one vote per account</td><td>Legitimate interest (5/2-f)</td></tr>
    <tr><td>Blocked players; in a player report, the names and tags of the reporting and the reported player, the reason and the names of the rooms the reported player opened</td><td>Protecting players from harassment, looking into reported accounts</td><td>Legitimate interest (5/2-f)</td></tr>
  </tbody>
</table></div>

<h2>How data is collected</h2>
<p>Data is collected electronically and automatically when you fill in the account and feedback forms and play the game.</p>

<h2>Transfers</h2>
<p>To provide the service, data is transferred to Cloudflare, Inc. (hosting and database) and Google LLC (email through Gmail and fonts); feedback sent with earlier versions remains in Google Forms. If another email service is used for bulk sending, the address is also transferred to that service, which is named in the Privacy Policy. These companies are based in the USA. The database currently runs in Cloudflare’s Eastern Europe region (not a firm commitment) and the site is served through Cloudflare’s global network, so data is processed abroad. The account number and IP address of a user who buys a supporter pack are transferred to Polar (based in the USA) as the seller and payment service. The account number, country code and language of a user who buys Emerald Turtles are transferred to Xsolla (based in the USA) as the seller and payment service. Card and billing details are entered directly with Polar or Xsolla and never reach the data controller. If a user who linked a Discord account calls up their player card in our Discord server, the details on the card and, for supporters, the role of their level are transferred to Discord, Inc. (based in the USA). Data may also be shared with competent public authorities where the law requires it.</p>

<h2>Retention and deletion</h2>
<p>Account and game data are kept for as long as the account exists. Each account has 2 game save slots (3 or 4 with the supporter pack; accounts created before 25 November 2026 keep a third save). If there are more saves than can be kept, the oldest are deleted 7 days after the rule change or the refund. Supporter pack order records are deleted with the account. Daily quest records, hangar keys, turtle balances and looks are also deleted with the account. The tag, friends, requests, blocked players, room memberships and rooms opened are deleted with the account too; the name of a user who played in someone else’s room may remain in that room’s save until the room is deleted. The account can be deleted in the Profile; written deletion requests are concluded within 30 days at the latest. A Discord link is deleted when it is removed in the Profile or the account is deleted; the chat counter in Discord is deleted after a year without writing or on request; what was sent with /report and /suggestion is deleted on request. Deleted data may remain in database backups for up to 30 more days, and the server’s technical logs are kept for up to 7 days. See the <a href="${legalUrl('privacy', true)}">Privacy Policy</a> for details.</p>

<h2>Your rights under KVKK Art. 11</h2>
<ul>
  <li>To learn whether your personal data is processed and, if so, to request information,</li>
  <li>To learn the purpose of processing and whether data is used accordingly,</li>
  <li>To know the third parties it is transferred to,</li>
  <li>To have incomplete or incorrect data corrected,</li>
  <li>To request deletion or destruction under the conditions of the law,</li>
  <li>To have corrections and deletions notified to those third parties,</li>
  <li>To object to an adverse result arising from analysis by automated systems alone,</li>
  <li>To claim compensation for damage caused by unlawful processing.</li>
</ul>

<h2>Applications</h2>
<p>To exercise your rights, write to ${OWNER.email} and state your user name. Your request is concluded free of charge within 30 days at the latest; if it involves a separate cost, the fee set by the Personal Data Protection Board may apply.</p>
`,
};

// Hesap silme (2026-11-19): Google Play'in istediği herkese açık sayfa (adımlar, silinen ve kalan veriler, ek saklama süresi).
// Kabul edilen metin değildir: değişince LEGAL_VERSION değişmez. Gizlilik Politikası'ndaki silme bilgisiyle uyuşmalı.
const deletionTr: LegalText = {
  title: 'Hesap silme',
  desc: 'WarSimBox hesabını ve verilerini nasıl silersin; neler silinir, neler kalır.',
  html: `
<p>Bu sayfa, WarSimBox hesabını (web sitesi warsimbox.com ve Android uygulaması aynı hesabı kullanır) ve verilerini nasıl sileceğini anlatır. Oyunun geliştiricisi ve veri sorumlusu: ${OWNER.name}.</p>

<h2>Oyunun içinden silmek</h2>
<ol>
  <li>Oyunu aç ve hesabınla giriş yap.</li>
  <li>Ana menünün üstündeki adına dokun. Oyunun içindeysen: Menü → Profil ve skorlar.</li>
  <li>Profil penceresinin altındaki <b>Hesabımı sil</b>’e dokun.</li>
  <li>Şifreni yaz ve <b>Hesabımı kalıcı olarak sil</b>’e dokun.</li>
</ol>
<p>Hesabın hemen silinir; bu işlem internet bağlantısı ister ve geri alınamaz.</p>

<h2>Şifreni unuttuysan ya da oyuna giremiyorsan</h2>
<p>${OWNER.email} adresine yaz: hesabının kullanıcı adını belirt, mümkünse hesaba kayıtlı e-posta adresinden yaz. Hesabın sana ait olduğunu doğrulamak için birkaç soru sorabiliriz. Başvurun en geç 30 gün içinde ücretsiz sonuçlandırılır.</p>

<h2>Neler silinir</h2>
<ul>
  <li>Hesabın: kullanıcı adın, e-posta adresin, şifrenin ve kurtarma kodunun özetleri, tercihlerin, metinleri kabul ve e-posta izni kayıtların.</li>
  <li>Buluttaki oyun kayıtların.</li>
  <li>Skorların, harekât istatistiklerin ve oynama süren; skor tablosundan da çıkarsın.</li>
  <li>Bütün oturumların (her cihazda oturum kapanır) ve e-posta doğrulama kodların.</li>
  <li>Destekçi seviyen, toplam ödeme tutarın, ödeme sayın ve sipariş kayıtların; rozetin ve fazladan kayıt yerlerin de gider. Hesap silindikten sonra geri getirilemez.</li>
  <li>İncelenmesini istediğin geri bildirimler, katkı puanın ve rütben.</li>
  <li>Günlük görevlerin, görevlerdeki ilerlemen, hangar anahtarların ve hareketleri, aldığın görünümler.</li>
  <li>Zümrüt Kaplumbağa bakiyen (harcanmamış kaplumbağalar dahil), hareketleri, kiralık kayıt yerin ve siparişlerinin oyundaki kaydı.</li>
  <li>Oyun içi anketlerdeki oyun.</li>
  <li>Discord bağlantın (Discord hesabının numarası ve adı) ve Discord’daki destekçi rolün.</li>
  <li>Oyuncu etiketin, arkadaşların, arkadaşlık isteklerin, engellediklerin, oda üyeliklerin ve davetlerin. Kurduğun odalar ortak kayıtlarıyla birlikte herkesten silinir.</li>
  <li>Silmeyi yaptığın cihazda: oturumun, kayıtlarının kopyaları, profilinin kopyası, görev sayaçların, görünümlerinin kopyası ve henüz gönderilmemiş skorların.</li>
</ul>

<h2>Neler kalır ve ne kadar</h2>
<ul>
  <li>Silinen veriler veritabanı yedeklerinde en çok 30 gün daha kalabilir; bu sürenin sonunda kendiliğinden yok olur.</li>
  <li>Sunucunun teknik kayıtları en çok 7 gün tutulur.</li>
  <li>Destekçi paketi aldıysan satışın kaydı satıcı olan Polar’da, Polar’ın yasal saklama kurallarına göre kalır.</li>
  <li>Zümrüt Kaplumbağa aldıysan satışın kaydı satıcı olan Xsolla’da, Xsolla’nın yasal saklama kurallarına göre kalır.</li>
  <li>Geri bildirimlerinin e-posta kopyaları kutumuzda kalır; silinmesini istiyorsan hesabının adını belirterek bize yaz.</li>
  <li>Oyuncu bildirimlerinin e-posta kopyaları için de aynısı geçerlidir.</li>
  <li>Discord sunucumuzdaki sohbet seviyen (Discord hesabının numarası ve mesaj sayın) oyun hesabına bağlı değildir: bir yıl yazmazsan silinir, hemen silinmesini istiyorsan bize yaz. /profil ile gösterdiğin kartlar ve /report ya da /suggestion ile gönderdiklerin Discord’da silinene dek orada kalır; silinmesini istiyorsan bize yaz.</li>
  <li>Başkasının kurduğu bir odada oynadıysan adın, o oda silinene dek odanın kaydında kalabilir.</li>
  <li>Başka cihazlarda hesabınla giriş yaptıysan o cihazdaki kopyalar (ayarlar, kayıt kopyaları, görev sayaçları, görünümler), tarayıcının site verileri temizlenince ya da uygulama kaldırılınca silinir.</li>
  <li>Yasal olarak saklanması gereken veriler bunun dışındadır.</li>
</ul>

<h2>Hesabı silmeden bazı verileri silmek</h2>
<ul>
  <li>Oyun kayıtlarını ana menüdeki Kayıtlar sekmesinden tek tek silebilirsin.</li>
  <li>Skor tablosunda görünmemeyi ve yenilik e-postalarını Profil’den kapatabilirsin.</li>
  <li>Discord bağlantını Profil’den kaldırabilirsin.</li>
  <li>Başka bir verinin silinmesi için ${OWNER.email} adresine yaz.</li>
</ul>

<h2>Misafir olarak oynadıysan</h2>
<p>Hesapsız oyunda sunucumuzda senin adına veri tutulmaz. Cihazındaki oyun verileri (ayarlar, tercihler) tarayıcının site verileri temizlenince ya da uygulama kaldırılınca silinir.</p>

<p>Ayrıntılar <a href="${legalUrl('privacy', false)}">Gizlilik Politikası</a>’nda ve <a href="${legalUrl('kvkk', false)}">KVKK Aydınlatma Metni</a>’ndedir.</p>
`,
};

const deletionEn: LegalText = {
  title: 'Account deletion',
  desc: 'How to delete your WarSimBox account and data, and what is deleted or kept.',
  html: `
<p>This page explains how to delete your WarSimBox account (the website warsimbox.com and the Android app use the same account) and its data. Developer and data controller: ${OWNER.nameEn}.</p>

<h2>Delete it in the game</h2>
<ol>
  <li>Open the game and log in to your account.</li>
  <li>Tap your name at the top of the main menu. During a game: Menu → Profile and scores.</li>
  <li>Tap <b>Delete my account</b> at the bottom of the Profile window.</li>
  <li>Enter your password and tap <b>Delete my account permanently</b>.</li>
</ol>
<p>Your account is deleted at once; this needs an internet connection and cannot be undone.</p>

<h2>If you forgot your password or cannot get into the game</h2>
<p>Write to ${OWNER.email}: give your account’s user name and, if you can, write from the email address registered to the account. We may ask a few questions to confirm that the account is yours. Your request is concluded free of charge within 30 days at the latest.</p>

<h2>What is deleted</h2>
<ul>
  <li>Your account: user name, email address, password and recovery code hashes, preferences, and the records of your acceptance of the texts and your email permission.</li>
  <li>Your saves in the cloud.</li>
  <li>Your scores, campaign statistics and play time; you are also removed from the leaderboard.</li>
  <li>All your sessions (you are logged out on every device) and email verification codes.</li>
  <li>Your supporter level, total paid, number of payments and order records; your badge and extra save slots go too. They cannot be restored after the account is deleted.</li>
  <li>Feedback you asked to have reviewed, your contribution points and your rank.</li>
  <li>Your daily quests, your progress on them, your hangar keys and their movements, and the looks you bought.</li>
  <li>Your Emerald Turtle balance (unspent turtles included), its movements, your rented save slot and the in-game record of your orders.</li>
  <li>Your votes in in-game polls.</li>
  <li>Your Discord link (the number and name of your Discord account) and your supporter role in Discord.</li>
  <li>Your player tag, friends, friend requests, blocked players, room memberships and invites. Rooms you opened are deleted for everyone, with their shared saves.</li>
  <li>On the device you delete from: your session, the copies of your saves, the copy of your profile, your quest counters, the copy of your looks and any scores not yet sent.</li>
</ul>

<h2>What is kept, and for how long</h2>
<ul>
  <li>Deleted data may remain in database backups for up to 30 more days, after which it disappears automatically.</li>
  <li>The server’s technical logs are kept for up to 7 days.</li>
  <li>If you bought a supporter pack, the record of the sale stays with Polar, the seller, under Polar’s legal retention rules.</li>
  <li>If you bought Emerald Turtles, the record of the sale stays with Xsolla, the seller, under Xsolla’s legal retention rules.</li>
  <li>Email copies of your feedback stay in our mailbox; to have them deleted, write to us and tell us your account name.</li>
  <li>The same applies to email copies of player reports.</li>
  <li>Your chat level in our Discord server (your Discord account number and message count) is not tied to your game account: it is deleted after a year without writing, or write to us to have it deleted at once. Cards you showed with /profile and what you sent with /report or /suggestion stay in Discord until they are deleted there; write to us to have them deleted.</li>
  <li>If you played in a room opened by someone else, your name may remain in that room’s save until the room is deleted.</li>
  <li>If you logged in on other devices, the copies there (settings, save copies, quest counters, looks) are deleted when that browser’s site data is cleared or the app is uninstalled.</li>
  <li>Data the law requires us to keep is excepted.</li>
</ul>

<h2>Deleting some data without deleting the account</h2>
<ul>
  <li>You can delete game saves one by one in the Saves tab of the main menu.</li>
  <li>You can hide yourself from the leaderboard and turn off news emails in your Profile.</li>
  <li>You can remove your Discord link in your Profile.</li>
  <li>To have any other data deleted, write to ${OWNER.email}.</li>
</ul>

<h2>If you played as a guest</h2>
<p>We keep no data about you on our server for guest games. The game data on your device (settings, preferences) is deleted when the browser’s site data is cleared or the app is uninstalled.</p>

<p>See the <a href="${legalUrl('privacy', true)}">Privacy Policy</a> and the <a href="${legalUrl('kvkk', true)}">KVKK Privacy Notice</a> for details.</p>
`,
};

// Destekçi paketi koşulları (2026-11-21, avukat onaylı; 2026-11-25'te sabit fiyatlı üç seviye ve erken erişim eklendi;
// 2026-12-02–06 arasında aylık abonelikti, 2026-12-06'da kullanıcı kararıyla yine tek seferlik: avukat onaylı tek seferlik metin geri
// geldi, kurucu destekçiler ve sandbox satırı eklendi): satıcı Polar; ne alındığı, teslim, iade (7 gün ve ödemeden sonra 2,5 saatten
// az oynama), hesap silinince ne olduğu. Polar'daki ürün açıklaması ve oyundaki paket penceresi buraya bağlanır. 2026-12-09: test pilotu
// indirimi maddesi (avukata sorulacak). 2026-12-15: Basic sandbox modu (2. ve 3. seviye) ve henüz olmayan Video Creator modu (3. seviye;
// avukat onaylı "özel sandbox modu (yakında)" cümlesinin aynısı).
const supportTr: LegalText = {
  title: 'Destekçi Paketi Koşulları',
  desc: 'WarSimBox destekçi paketi: ne alırsın, kim satar, nasıl teslim edilir ve iade.',
  html: `
<p class="legal-date">Yürürlük tarihi: ${date('tr', SUPPORT_DATE)}</p>

<h2>Teşekkürler</h2>
<p>Destekçi paketi WarSimBox’ın gelişmesine katkı olur. Katkın için teşekkür ederiz; aldığın seviyeyle hesabına sana özel bir rozet ve seviyesine göre ayrıcalıklar eklenir.</p>

<h2>Ne alıyorsun</h2>
<p>WarSimBox hesabına bağlı dijital içerik, üç seviye:</p>
<ul>
<li><b>1. seviye:</b> profil rozeti, geri bildirimlerden kazanılan katkı puanına %50 ek ve tanıtım aralarını beklemeden kapatma.</li>
<li><b>2. seviye:</b> 2. seviye rozeti, 1 fazladan kayıt yeri, geri bildirimlerden kazanılan katkı puanına %100 ek; tanıtım araları 30 yerine 45 dakikada bir ve beklemeden kapatılır; Basic sandbox modu.</li>
<li><b>3. seviye:</b> 3. seviye rozeti, 2 fazladan kayıt yeri, geri bildirimlerden kazanılan katkı puanına %150 ek, erken erişim, tanıtım arası yok, Basic sandbox modu ve Video Creator modu (yakında).</li>
</ul>
<p>Erken erişim, yapım aşamasındaki harita ve özellikleri herkese açılmadan önce oynayabilmendir. Bu içerik tamamlanmamıştır: değişebilir, hata içerebilir, kayıtları sonraki sürümlerde açılmayabilir; tamamlanınca herkese açılabilir. Erken erişim belirli bir içeriğin ne zaman ya da hangi biçimde geleceğine dair bir taahhüt değildir.</p>
<p>Basic sandbox modu, harekâtı kendi kurallarınla kurduğun oyun modudur (ör. başlangıç dönemi, para, botlar, süreler). Skor tablosuna bu moddan yalnız oynama süren eklenir. Ayarları oyun geliştikçe değişebilir. Seviyen geri alınırsa bu modun kayıtları, seviye yeniden alınana kadar açılmaz.</p>
<p>Video Creator modu henüz oyunda yoktur; eklendiğinde 3. seviyeye dahil olacaktır. Ne zaman ve hangi biçimde geleceğine dair bir taahhüt değildir.</p>
<p>Tanıtım araları, oyunun kendi içeriğini (destekçi paketi, oyun modları, yeni haritalar, ansiklopedi, geri bildirim) tanıtan kısa pencerelerdir; dışarıdan reklam gösterilmez. Sıklıkları ve biçimleri değişebilir; seviyelerin tanıtım arasıyla ilgili ayrıcalığı, tanıtım aralarının kendisi kaldırılırsa geçerliliğini yitirir.</p>
<p>Rozet, kayıt yeri ve diğer ayrıcalıklar yalnız bu hesapta geçerlidir, başka hesaba aktarılamaz, paraya çevrilemez.</p>

<h2>Fiyat</h2>
<p>Seviyeler tek seferlik ödemedir, abonelik değildir: 1. seviye 3 $, 2. seviye 7 $, 3. seviye 10 $. Avro kullanan ülkelerde fiyatlar aynı rakamlarla avrodur: 3 €, 7 €, 10 €. Seviyeler birikir: üst seviyeye geçerken yalnız aradaki fark ödenir (ör. 1. seviyeden 3. seviyeye 7 $ ya da 7 €). Önceki ödemelerin toplanırken 1 € ile 1 $ eşit sayılır. Ödeme sayfası avroyla açılamazsa ödeme dolarla alınır. Ülkene göre vergi eklenebilir; son tutar ödeme sayfasında görünür.</p>

<h2>Kurucu destekçiler</h2>
<p>Destekçi paketini 2 Aralık 2026’dan önce alanlar kurucu destekçidir: rozetlerinin yanında ayrı bir kurucu destekçi rozeti bulunur.</p>

<h2>Test pilotu indirimi</h2>
<p>Google Play kapalı testine katılan hesaplara (test pilotu rozeti olanlara) destekçi paketinde 14 gün boyunca %20 indirim uygulanır. Süre, rozet geldikten sonra hesapla oyuna ilk girişte başlar; kalan süre ödeme penceresinde görünür, süre bitince fiyatlar normale döner. İndirimle alınan seviye tam fiyatıyla sayılır: üst seviyeye geçerken yine yalnız aradaki fark ödenir (süre içindeyse o da indirimlidir). İndirim başka hesaba aktarılamaz ve paraya çevrilemez. İade kuralları aynıdır; iade edilen ödemenin indirimi de geri alınır.</p>

<h2>Satıcı ve ödeme</h2>
<p>Satıcı Polar’dır (polar.sh, “merchant of record”). Ödeme Polar’ın sayfasında yapılır; Polar’ın alıcı koşulları geçerlidir. Kart bilgilerin bize gelmez.</p>

<h2>Teslim</h2>
<p>İçerik ödemeden hemen sonra hesabına kendiliğinden eklenir. Birkaç dakika içinde gelmezse ${OWNER.email} adresine yaz.</p>

<h2>İade</h2>
<p>Ödemeden sonraki 7 gün içinde, sipariş numarasıyla ${OWNER.email} adresine yazarak iade isteyebilirsin. Ödemeden sonra toplam 2,5 saat ya da daha fazla oynadıysan iade kabul edilmez: paketin sağladığı kayıt yerleri o süre içinde kullanılmış sayılır. Oynama süresi hesabının harekâtlarda geçen gerçek süresidir ve satın alma anından itibaren sunucumuzda ölçülür. İade edilen ya da bankadan itiraz edilen ödemenin sağladığı seviye (rozet, kayıt yeri ve diğer ayrıcalıklar) geri alınır. Kayıt sayın yer sayını aşarsa 7 gün içinde fazlasını silmen istenir; silmezsen en eski kayıtların silinir.</p>

<h2>Hesabın silinirse</h2>
<p>Seviye ve sağladığı her şey hesapla birlikte silinir ve geri getirilemez.</p>

<h2>Oyun değişirse</h2>
<p>Oyun geliştikçe rozetlerin görünüşü değişebilir. Oyun kapanırsa içerik de kullanılamaz hâle gelir.</p>

<h2>İletişim</h2>
<p>${OWNER.email}. Kişisel verilerin için <a href="${legalUrl('privacy', false)}">Gizlilik Politikası</a>’na bak.</p>
`,
};

const supportEn: LegalText = {
  title: 'Supporter Pack Terms',
  desc: 'The WarSimBox supporter pack: what you get, who sells it, delivery and refunds.',
  html: `
<p class="legal-date">Effective date: ${date('en', SUPPORT_DATE)}. This is a translation; the Turkish text prevails.</p>

<h2>Thank you</h2>
<p>The supporter pack helps WarSimBox grow. Thank you for your contribution; the level you get adds a special badge and perks by level to your account.</p>

<h2>What you get</h2>
<p>Digital content tied to your WarSimBox account, in three levels:</p>
<ul>
<li><b>Level 1:</b> a profile badge, 50% more contribution points from feedback and skipping promo breaks right away.</li>
<li><b>Level 2:</b> the level 2 badge, 1 extra save slot, 100% more contribution points from feedback; promo breaks every 45 minutes instead of 30, skippable right away; Basic sandbox mode.</li>
<li><b>Level 3:</b> the level 3 badge, 2 extra save slots, 150% more contribution points from feedback, early access, no promo breaks, Basic sandbox mode and Video Creator mode (upcoming).</li>
</ul>
<p>Early access means you can play maps and features in development before they open to everyone. This content is unfinished: it may change, contain bugs, and its saves may not open in later versions; when finished it may open to everyone. Early access is no commitment about when or in what form any particular content arrives.</p>
<p>Basic sandbox mode lets you set up a campaign with your own rules (such as the starting era, money, bots and timers). Only your play time from this mode goes to the leaderboard. Its settings may change as the game develops. If your level is removed, saves from this mode do not open until you have the level again.</p>
<p>Video Creator mode is not in the game yet; when it is added, it will be part of level 3. This is no commitment about when or in what form it arrives.</p>
<p>Promo breaks are short windows that present the game’s own content (the supporter pack, game modes, new maps, the encyclopedia, feedback); no third-party ads are shown. Their frequency and form may change; if promo breaks are removed altogether, the related perk of each level no longer applies.</p>
<p>The badge, save slots and other perks are valid only on this account; they cannot be transferred to another account or exchanged for money.</p>

<h2>Price</h2>
<p>Levels are one-time payments, not a subscription: level 1 is $3, level 2 is $7, level 3 is $10. In countries that use the euro, the prices are the same figures in euros: €3, €7, €10. Levels add up: moving up, you pay only the difference (e.g. $7 or €7 from level 1 to level 3). When your earlier payments are added up, €1 and $1 count the same. If the payment page cannot open in euros, you pay in dollars. Tax may be added depending on your country; the final amount is shown on the payment page.</p>

<h2>Founding supporters</h2>
<p>Those who bought the supporter pack before 2 December 2026 are founding supporters: they have a separate founding supporter badge next to their badge.</p>

<h2>Test pilot discount</h2>
<p>Accounts that joined the Google Play closed test (those with the test pilot badge) get 20% off the supporter pack for 14 days. The period starts the first time you enter the game with your account after the badge arrives; the time left is shown in the payment window, and prices return to normal when it ends. A level bought with the discount counts at its full price: moving up later, you still pay only the difference (also discounted while the period lasts). The discount cannot be transferred to another account or exchanged for money. The refund rules are the same; the discount on a refunded payment is removed as well.</p>

<h2>Seller and payment</h2>
<p>The seller is Polar (polar.sh, the “merchant of record”). You pay on Polar’s page and Polar’s buyer terms apply. Your card details never reach us.</p>

<h2>Delivery</h2>
<p>The content is added to your account automatically right after payment. If it has not arrived within a few minutes, write to ${OWNER.email}.</p>

<h2>Refunds</h2>
<p>You can request a refund within 7 days of payment by writing to ${OWNER.email} with your order number. No refund is given if you have played 2.5 hours or more in total since paying: the save slots the pack provides count as used by then. Play time is the real time your account spends in campaigns and is measured on our server from the moment of purchase. If a payment is refunded or disputed through your bank, the level it provided (badge, save slots and other perks) is removed. If you then have more saves than slots, you are asked to delete the extra ones within 7 days; otherwise your oldest saves are deleted.</p>

<h2>If your account is deleted</h2>
<p>The level and everything it provides are deleted with the account and cannot be restored.</p>

<h2>If the game changes</h2>
<p>As the game develops, the look of the badges may change. If the game shuts down, the content can no longer be used.</p>

<h2>Contact</h2>
<p>${OWNER.email}. For your personal data, see the <a href="${legalUrl('privacy', true)}">Privacy Policy</a>.</p>
`,
};

/** Zümrüt Kaplumbağa Koşulları'nın son değiştiği gün. YAYIN GÜNÜ yazılır (aynı gün LEGAL_VERSION da: gizlilik metnine Xsolla girdi). */
const TURTLE_DATE = '2026-12-26';

/** Fiyat tablosu oyunun kendi fiyatlarından (shared.ts): mağaza, ödeme sayfası ve bu sayfa hep aynı tutarı yazar. */
function turtlePrices(lang: 'tr' | 'en'): string {
  const money = (c: number, currency: string) => new Intl.NumberFormat(lang === 'en' ? 'en-US' : 'tr-TR', { style: 'currency', currency, currencyDisplay: 'narrowSymbol' }).format(c / 100);
  const n = (v: number) => v.toLocaleString(lang === 'en' ? 'en-GB' : 'tr-TR');
  const market = (country: string, tr: string, en: string) => {
    const m = turtleMarket(country);
    return `<tr><td>${lang === 'en' ? en : tr}</td>${TURTLE_PACKS.map((p) => `<td>${money(m.cents[p.id], m.currency)}</td>`).join('')}</tr>`;
  };
  return `<div class="legal-scroll"><table><thead><tr><th>${lang === 'en' ? 'Country' : 'Ülke'}</th>${TURTLE_PACKS.map((p) => `<th>${n(p.turtles)}</th>`).join('')}</tr></thead><tbody>
${market('TR', 'Türkiye', 'Türkiye')}
${market('DE', 'Avro kullanan ülkeler', 'Countries that use the euro')}
${market('GB', 'Birleşik Krallık', 'United Kingdom')}
${market('SE', 'İsveç, Norveç, Danimarka, İzlanda, Polonya, Macaristan, Çekya, Romanya', 'Sweden, Norway, Denmark, Iceland, Poland, Hungary, Czechia, Romania')}
${market('US', 'ABD ve öbür ülkeler', 'USA and all other countries')}
</tbody></table></div>`;
}

// Zümrüt Kaplumbağa Koşulları (2026-12-26; avukata gösterilmedi): satıcı Xsolla; paketler, fiyat, harcama, teslim, iade (5 gün ve
// hiç harcanmamış olması; anahtar ve görünümde iade yok: 2026-12-26, kullanıcı kararı). Oyunun yaptığıyla uyuşmalı: iade edilen siparişin kaplumbağaları bakiyeden düşer (worker/index.ts takeBack).
const turtlesTr: LegalText = {
  title: 'Zümrüt Kaplumbağa Koşulları',
  desc: 'WarSimBox oyun içi parası Zümrüt Kaplumbağa: ne alırsın, kim satar, fiyatlar, teslim ve iade.',
  html: `
<p class="legal-date">Yürürlük tarihi: ${date('tr', TURTLE_DATE)}</p>

<h2>Ne alıyorsun</h2>
<p>Zümrüt Kaplumbağa, WarSimBox hesabına eklenen oyun içi paradır. Yalnız oyunda ve yalnız bu hesapta kullanılır, süresi dolmaz. Başka hesaba aktarılamaz, satılamaz, paraya çevrilemez. Tek seferlik alınır, abonelik değildir.</p>

<h2>Fiyat</h2>
<p>Fiyat bulunduğun ülkeye göredir. Paketlerin kaplumbağa sayısına göre fiyatları:</p>
${turtlePrices('tr')}
<p>Türkiye’de ve tabloda adı geçen Avrupa ülkelerinde vergi fiyata dahildir. ABD’de satış vergisi, bulunduğun eyalete göre ödeme sayfasında eklenir. Öbür ülkelerde vergi fiyatın içinde olabilir ya da ödeme sayfasında eklenebilir. Ödeyeceğin son tutarı ödeme sayfasında, onaylamadan önce görürsün.</p>

<h2>Kaplumbağayla ne alınır</h2>
<ul>
<li><b>Hangar anahtarı:</b> tanesi ${TURTLE_ITEMS.key.turtles} kaplumbağa. Anahtar günlük görevlerden bedava da kazanılır. Günlük mağazadaki uçak görünümleri anahtarla alınır; hangi görünümü kaç anahtara aldığını almadan önce görürsün, rastgele çıkan bir şey yoktur. Görünümler yalnız süstür: uçağın gücünü, hızını ya da dayanıklılığını değiştirmez.</li>
<li><b>Ek kayıt yeri kiralama:</b> 1 hafta ${TURTLE_ITEMS.slot7.turtles}, 2 hafta ${TURTLE_ITEMS.slot14.turtles.toLocaleString('tr-TR')}, 1 ay (30 gün) ${TURTLE_ITEMS.slot30.turtles.toLocaleString('tr-TR')} kaplumbağa. Aynı anda bir kiralık yerin olur; yeniden kiralarsan süre uzar. Süre dolunca oradaki kayıt silinmez: yüklenir ama üstüne yazılmaz. Kendiliğinden yenilenmez.</li>
</ul>
<p>Kaplumbağayla aldığın anahtar ve kiraladığın yer kaplumbağaya geri çevrilemez.</p>

<h2>Satıcı ve ödeme</h2>
<p>Satıcı Xsolla’dır (xsolla.com, “merchant of record”). Ödeme Xsolla’nın sayfasında yapılır; Xsolla’nın alıcı koşulları geçerlidir. Kart bilgilerin bize gelmez.</p>

<h2>Teslim</h2>
<p>Kaplumbağalar ödeme onaylanınca hesabına kendiliğinden eklenir. Birkaç dakika içinde gelmezse sipariş numaranla ${OWNER.email} adresine yaz.</p>

<h2>İade</h2>
<p>Kaplumbağa paketi iki koşul birlikte sağlanırsa iade edilir:</p>
<ul>
<li><b>Hiç harcanmamış olmalı:</b> paketi aldıktan sonra hiç kaplumbağa harcamamış olman gerekir. Bir kısmını harcadıysan paket iade edilmez.</li>
<li><b>5 gün geçmemiş olmalı:</b> isteğini ödemeden sonraki 5 gün içinde, sipariş numaranla ${OWNER.email} adresine yazman gerekir. Neden göstermene gerek yoktur.</li>
</ul>
<p>Hangar anahtarlarının, görünümlerin ve kiralanan kayıt yerinin iadesi yoktur: hepsi hesabına hemen teslim edilir.</p>
<p>Bir ödeme iade edilir ya da bankadan itiraz edilirse o paketin kaplumbağaları bakiyenden düşer. Harcadıysan bakiyen eksiye düşebilir; eksi bakiyeyle alışveriş yapılamaz, yeni paket alınca önce bu eksik kapanır. Yaşadığın ülkenin yasalarının sana tanıdığı, sözleşmeyle kaldırılamayan haklar saklıdır.</p>

<h2>18 yaşından küçüksen</h2>
<p>Kaplumbağa almadan önce anne, baba ya da vasinden izin al. İzinsiz bir ödeme yapıldıysa velin ${OWNER.email} adresine yazabilir.</p>

<h2>Hesabın silinirse</h2>
<p>Harcanmamış kaplumbağaların, anahtarların, görünümlerin ve kiralık kayıt yerin hesapla birlikte silinir ve geri getirilemez. İade isteyeceksen hesabını silmeden önce yaz.</p>

<h2>Oyun değişirse</h2>
<p>Fiyatlar ve kaplumbağayla alınanlar değişebilir; değişiklik daha önce aldıklarını etkilemez. Kaplumbağa satışı durursa bakiyendeki kaplumbağaları harcamaya devam edebilirsin. Oyun kapanırsa kaplumbağa ve onunla aldıkların da kullanılamaz hâle gelir.</p>

<h2>İletişim</h2>
<p>${OWNER.email}. Kişisel verilerin için <a href="${legalUrl('privacy', false)}">Gizlilik Politikası</a>’na bak.</p>
`,
};

const turtlesEn: LegalText = {
  title: 'Emerald Turtle Terms',
  desc: 'Emerald Turtles, the WarSimBox in-game currency: what you get, who sells it, prices, delivery and refunds.',
  html: `
<p class="legal-date">Effective date: ${date('en', TURTLE_DATE)}. This is a translation; the Turkish text prevails.</p>

<h2>What you get</h2>
<p>Emerald Turtles are an in-game currency added to your WarSimBox account. They can be used only in the game and only on this account, and they never expire. They cannot be transferred to another account, sold or exchanged for money. Each purchase is a one-time payment, not a subscription.</p>

<h2>Price</h2>
<p>Prices depend on your country. Price of each pack by its number of turtles:</p>
${turtlePrices('en')}
<p>In Türkiye and the European countries named in the table, tax is included in the price. In the USA, sales tax is added on the payment page depending on your state. In other countries, tax may be part of the price or added on the payment page. You always see the final amount on the payment page before you confirm.</p>

<h2>What turtles buy</h2>
<ul>
<li><b>Hangar keys:</b> ${TURTLE_ITEMS.key.turtles} turtles each. Keys can also be earned for free from daily quests. The aircraft looks in the daily shop are bought with keys; you see which look you get and how many keys it costs before buying, and nothing is drawn at random. Looks are decoration only: they do not change an aircraft’s power, speed or toughness.</li>
<li><b>Renting an extra save slot:</b> 1 week ${TURTLE_ITEMS.slot7.turtles}, 2 weeks ${TURTLE_ITEMS.slot14.turtles.toLocaleString('en-GB')}, 1 month (30 days) ${TURTLE_ITEMS.slot30.turtles.toLocaleString('en-GB')} turtles. You can have one rented slot at a time; renting again extends it. When the time runs out, the save in it is not deleted: it can be loaded but not overwritten. It does not renew by itself.</li>
</ul>
<p>Keys and rented slots bought with turtles cannot be turned back into turtles.</p>

<h2>Seller and payment</h2>
<p>The seller is Xsolla (xsolla.com, the “merchant of record”). You pay on Xsolla’s page and Xsolla’s buyer terms apply. Your card details never reach us.</p>

<h2>Delivery</h2>
<p>Turtles are added to your account automatically once the payment is confirmed. If they have not arrived within a few minutes, write to ${OWNER.email} with your order number.</p>

<h2>Refunds</h2>
<p>A pack of turtles is refunded if both conditions are met:</p>
<ul>
<li><b>Nothing spent:</b> you must not have spent any turtles since buying the pack. If you have spent some of them, the pack is not refunded.</li>
<li><b>Within 5 days:</b> write to ${OWNER.email} with your order number within 5 days of payment. You do not need to give a reason.</li>
</ul>
<p>Hangar keys, looks and rented save slots are not refunded: they are all delivered to your account right away.</p>
<p>If a payment is refunded or disputed through your bank, the turtles of that pack are taken off your balance. If you have spent them, your balance can go below zero; you cannot buy anything with a negative balance, and your next pack covers the shortfall first. Any rights that the law of your country gives you and that a contract cannot remove still apply.</p>

<h2>If you are under 18</h2>
<p>Ask a parent or guardian before buying turtles. If a payment was made without permission, your parent or guardian can write to ${OWNER.email}.</p>

<h2>If your account is deleted</h2>
<p>Your unspent turtles, keys, looks and rented save slot are deleted with the account and cannot be restored. If you want a refund, write to us before deleting your account.</p>

<h2>If the game changes</h2>
<p>Prices and what turtles buy may change; this does not affect what you have already bought. If turtles are no longer sold, you can keep spending the ones in your balance. If the game shuts down, turtles and what you bought with them can no longer be used.</p>

<h2>Contact</h2>
<p>${OWNER.email}. For your personal data, see the <a href="${legalUrl('privacy', true)}">Privacy Policy</a>.</p>
`,
};

export const LEGAL_TEXT: Record<LegalKind, { tr: LegalText; en: LegalText }> = {
  privacy: { tr: privacyTr, en: privacyEn },
  kvkk: { tr: kvkkTr, en: kvkkEn },
  deletion: { tr: deletionTr, en: deletionEn },
  support: { tr: supportTr, en: supportEn },
  turtles: { tr: turtlesTr, en: turtlesEn },
};
