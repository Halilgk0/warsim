# Başsız simülasyon betikleri

`npm run sim:*` komutlarının yanında, tek seferlik ölçüm betikleri. Hepsi `node tools/sim/calistir.mjs <ad> [argümanlar]` ile derlenip çalışır
(esbuild paketi `tools/sim/.out`, git dışı). Simülasyonun rastgeleliği dünyanın tohumlu üretecinden (`new World(tohum)`, `src/sim/rng.ts`);
tohum verilmezse `Math.random`'dan alınır, sonuçlar koşudan koşuya oynar (betik `Math.random`'ı tohumlarsa koşu tekrarlanır). Değişiklik kararı
için birkaç koşu ve eski kodla yan yana ölçüm (eski kodu `git worktree add --detach <klasör> <commit>` ile al, betiğin içe aktarma yolunu ona çevir).

Determinizm denemeleri (çok oyunculu kilit adım: aynı tohum ve komutlarla her motorda bit bit aynı dünya):

| Betik | Ne ölçer |
|---|---|
| `ikiz` | `[dakika (60)] [bot (4)] [tohum (1)] [kayıt dk (30; 0 yok)] [dilim (1)] [harita]`: aynı süreçte aynı tohumlu iki dünya (A, B; sırayla `dilim` adım ilerler), dakikada bir dünya özeti (`sim/stateHash.ts`); ayrışınca ayrışan bölümler. Kayıt dakikasında B ve C, A'nın JSON kaydından yüklenir: B ile C hep aynı kalmalı (çok oyunculuda yeniden eşleme), A'dan ayrışmaları kaydın kaybettiğini gösterir (havadaki uçaklar, kollar, mermiler). Bağlam dışı rastgelelik ya da kimlik hata atar. Ayrışırsa çıkış 1 |
| `dmath_dene` | `[girdi sayısı (2000000)] [işlev…]`: `sim/dmath.ts` Node'un `Math.*`'ıyla bit bit (ayrışan sayısı, en büyük ULP) ve işlev başına çıktı özeti |
| `motorlar.mjs` | `node tools/sim/motorlar.mjs [dmath girdi sayısı] [motorlar] [dakika] [tohum] [bot]` (calistir'siz; playwright-core `tools/rec`'te ya da `PLAYWRIGHT_CORE`): dmath özetleri ve botlu harekâtın dakika dakika dünya özeti Node, Chromium, Chrome, Firefox ve WebKit'te (motor adına `:en` eki: İngilizce sayfa). Hepsi aynı olmalı |

| Betik | Ne ölçer |
|---|---|
| `jet_donus` | Jet bombardıman kolunun hedefe gidişi, bombalaması, dönüşü ve inişi (dakikada bir durum). Canberra hatası bununla bulundu |
| `inis` | Hasarlı ve kalabalık iniş: `inis <uçak> <adet> <yok\|motor\|kanat\|kumanda\|hepsi\|yara> <koşu> [düşman]` |
| `inis_pas` | Zorla pas geçirilen uçakların yeniden inişi |
| `inis_yon` | `[uçak,uçak] [adet] [yön sayısı] [km] [irtifa m]`: üsse her yönden dönen kollar; pas geçme (nedeniyle), kaza, inemeyen, son inişe dek süre |
| `kalkis_boyu` | `[hepsi\|bombaci\|uçak,uçak] [yakıt oranı]`: her hazır yükle kalkış koşusu; tekerlerin kesildiği yerden pistin sonuna kalan yol (eksi: pisti aşmış) |
| `inis_yer` | `[harita (anakara)] [uçak,uçak (p51d,p40e)] [km (200)] [tuz (0)] [dilim/adet (0/1)] [yakıt (0,4)]`: başlangıç yeri havuzundaki her yere üs kurar, dörtlü kol görevden döner; 25 dakikada inemeyen, kaza yapan uçak ve yeri. `YER=<no>` tek yer, `IZ=<sn>` o saniyeden sonra iz |
| `yikinti` | Yıkık üs, fabrika ve belediyenin yıkıntısını kaldırma: havada, pistte ve iniş sırasında uçak varken; kayıt açılıp sürer, uçaklar öteki üsse iner |
| `kalkis` | `[bombaci\|hepsi\|uçak,uçak] [yakıt oranı] [adet]`: varsayılan yükle kalkış; yerden kesildikten sonra 220 m ve 1.000 m'ye süre, havada en düşük hız / tutunma hızı, ilk 12 dk'da düşen. Yüklü bombardımanın tutunma hızında asılı kalıp yere inmesi bununla bulundu |
| `govde_acisi` | `[uçak,uçak\|hepsi]`: kalkış ve inişte görünen gövde açısı; tek adımlık en büyük atlama (0,3° üstü `!`), en hızlı değişim (°/sn), tekerler kesilirken ve değerken burun, ilk 5 sn'deki en çok G. Uçağın pistten bir anda açı değiştirip kopması bununla ölçüldü |
| `roket_isabet` | `[koşu] [uçak …]`: güdümsüz roketlerin yer hedefine uzaklığı (ortanca, %80), 30 m içine düşen pay, uçuş süresi ve en yüksek hız |
| `hazir_yuk` | Hazır yükler askı sınırlarına ve azami yüke uyuyor mu (yeni uçak ya da yük eklenince; hata varsa çıkış 1) |
| `onleme_donus` | Önlemeden sonra kol: evre değişimleri, dönüş nedenleri, koldan tek başına ayrılan (yakıtı azalan) uçaklar, 3 dk devriye |
| `donus_emri` | `[koşu] [bizim] [düşman]`: dönüşteki avcı koluna yeni hava hedefi. 18 denetim (bekleme paterninden çevirme, yakıt, mermi, bomba, ödül) ve süren dövüşe etkisi; denetim kalırsa yazar |
| `ucaksavar_daire` | `[koşu] [uçak] [görev]`: hedefini 5–7 km öteden ağır toplar koruyan kol hedefe varıyor mu, toplam dönüş (daire çizen binlerce derece) |
| `ucaksavar_halka` | `[koşu] [uçak] [görev] [yarıçap m] [batarya]`: üssü saran ağır uçaksavar halkası; kol halkayı geçip vuruyor mu, dönüş, kayıp (IZ=1: dakika dakika evre ve dolanma) |
| `yatay_bukum` | `[uçak] [adet] [irtifa m] [kırık °] [kırık km] [koşu] [yok\|halka]`: yatay bombardıman kolu hedefe 70 km'den; yaklaşma kırığı ve uçaksavar halkasıyla IP'ye gelirken ve koşuda sapma, bırakmada açı, bombaların hedefe uzaklığı, kayıp (TOHUM, IZ=1) |
| `yatay_harekat` | `[dakika] [bot] [tohum]`: bot harekâtında her yatay bombardıman kolunun koşusu (sapma, dönme, bırakma, isabet; 25°'yi aşan sapmanın durum satırı) |
| `jet_dalas` | `[koşu] [A] [B]`: 4'e 4 dalaşta evre payı, en yakın düşmana uzaklık, arkada ve ateşte geçen süre, iki yanın kaybı (jetleri pervaneliyle karşılaştır) |
| `yakici` | `[uçak] [rakip] [koşu]`: art yakıcı. Kalkışta lüle, alev ve hız çizelgesi; 11 km'de Mach 0,85'ten hızlanma; 4'e 4 dalaşta alevin yandığı süre, en yüksek Mach, yakılan yakıt |
| `yakici_sik` | `[uçak] [rakip] [koşu] [--neden]`: 4'e 4 dalaşta alevin ne sıklıkta yanıp söndüğü: uçak başına dakikada yakış, yanış ve ara süreleri (`--neden`: 5 sn'den kısa yanışlarda pilotun ne yaptığı) |
| `jet_gecis` | `[koşu] [A] [B] [yük]`: hızlı jetin toplu geçişleri: yaklaşma hızı, en küçük uzaklık ve nişan hatası, hedefin G'si, atılan mermi (neden ateş edemediği) |
| `fuze` | `[uçak] [rakip] [koşu] [denk\|arka\|bombaci] [irtifa] [yük]`: güdümlü füze karnesi: atılan, patlayan, düşüren; boşa gidenlerin nedeni, atış uzaklığı, uçuş süresi |
| `fuze_atis` | `[hedef] [atan] [deneme] [füze (aim9b)]`: ısı güdümlü füzenin atış alanı (pilot kararı yok): uzaklık ve açıya göre isabet; düz uçan, 3 G dönen, kıran, gaz kesen hedef |
| `aldatici` | flare ve chaff kuralının denetimi: araştırma, fişek sayısı, aldatıcı türü başına tutma payı, ikiz dünyalar (hata varsa çıkış kodu 1) |
| `fuze_teshis` | `[uçak] [rakip] [koşu] [saniye] [yük]`: füzeli avcının dalaşta nerede vakit geçirdiği (evre, uzaklık, hedefin kuyruğuna göre konum) |
| `devriye_jet` | `[uçak] [koşu] [km] [düşman\|-] [iz] [irtifa=m] [yuk=kimlik]`: devriyeye çıkan dörtlü jet kolunun tırmanışı, dağınıklığı, yakıtı; düşman verilirse karşılaşmanın sonucu |
| `onleme_jet` | `[önleyici] [hedef] [koşu] [km] [iz\|-] [top] [kos]`: dört önleyici üsse gelen dört bombardımana kalkar; kaç km kala düştükleri, ilk atış, kayıp |
| `arac_muhimmat` | Mühimmatı sınırlı araçların kuralları: yenileme süresi, söküp takma, satış, kayıt, füzeli araç sınırı (hepsi "tamam" olmalı). |
| `akin_savunma` | `[koşu] [uçaklar] [takımlar]`: sekiz uçaklık alçak, pike ve yüksek akınlar dört yuvalı bataryaya; eski en iyi toplar, +2 radarlı 35 mm, +2 füzeli araç, hepsi (ABD ve Almanya): düşen uçak, batarya kaybı |
| `bot_fuzeli` | `[dakika] [bot] [tohum] [yok\|var\|abd] [başlangıç dk] [jet]`: ilk tarafa radarlı ve füzeli araçlar verilen bot harekâtı ile verilmeyeni: gelen, yerden düşürülen, yıkılan yapı, elenen |
| `bot_fuze` | `[dakika] [tohum] [bot] [isabet]`: füzeli yeni jetlerle dolu botlar: kalkan kolların füzesi, atılan, isabet eden, füzeyle düşürme |
| `jet_bombaci` | `[koşu] [jet] [bombardıman] [adet]`: 4 jetin eskortsuz bombardıman koluna saldırısı |
| `harita_alcak` | `[harita] [uçak] [görev] [koşu] [alçak 1\|0] [km]`: iki rastgele kara noktası arasında kol; kendi kazası (sütun), hedefe varan. `AYRINTI=1` kaza anları, `TAKIP=<koşu>` liderin yarım dakikalık izi |
| `harita_harekat` | `[harita] [dakika] [bot] [tohum] [km]`: rastgele başlangıç yerli botlu harekât; kayıplar nedenine göre, sütuna çarpanlar, yapılar |
| `us_sutun` | `[harita] [km] [diziliş]`: başlangıç yeri havuzu; pistin çevresinde ve koridorunda kaya sütunu olan yer var mı |
| `bot_fabrika` | `[dakika] [bot] [tohum] [yıkım dk] [yeniden yıkım aralığı]`: fabrikası yıkılan bot yenisini kuruyor mu; yeni fabrikanın dakikası, sipariş, hangar, elenen (`IZ=1`: kurbanın kayıpları ve parası) |
| `bot_savunma` | `[dakika] [bot] [tohum] [yıkım dk] [yıkım aralığı dk]`: yıkılan batarya ve radarın yerine bot yenisini kaç saniye sonra ve yıkıntıdan kaç metre öteye kuruyor, sonda kalan yıkıntı, ayaktaki batarya; denge için taraf ortalamaları (kazanç, filo, kayıplar, elenen; JSON). Kod değişince aynı tohumlarla eski kodla yan yana, 20+ tohum × 240 dk |
| `hedef_degistir` | `[koşu] [uçak] [görev] [yol\|eylem\|dalis\|yikim\|yok]`: saldırı koluna yeni hedef emri; emrin uygulandığı an, iki hedefin hasarı, kayıp (`IZ=1`: emirden sonra üyelerin saldırı evresi) |
| `bot_jet` | `[dakika] [tohum] [ülkeler]`: botların jet çağına geçişi (#88); saatte bir yaşayan taraf, filo, jet avcısı araştıran ve uçuran taraf, üs, üç üslü taraf, avcı hızı; sonda ilk jetin dakikası ve uçak araştırma sırası. Karşılaştırmada tohum başına ülke sırası kaydırılır, 6–10 tohum × 420–600 dk |
| `derin_maden` | `[damar\|kural\|cevir\|itfaiye]`: derin maden ocağı. Sıradan ocakla aynı noktalarda damar dağılımı (üç harita), fiyat, gelir ve inşaat kuralları, kayıt alıp açma, sıradan ocağı derin ocağa çevirme (araştırma, bedel, süre, kayıt, bitişik yapı ve yol), yola bağlı ocağı itfaiyenin onarması. Kalan denetim varsa çıkış 1 |
| `dukkan` | Dükkân kuralları: kuruluş, inşaat, gelir, müşteri payı ve tavanı, yan yana dükkânların paylaşması, hasar, yıkım, taşıma, kayıt, itfaiye, sandbox. Kalan denetim varsa çıkış 1 |
| `kar_yukseklik` | `[km]`: her haritada kara yüksekliğinin dağılımı (bütün harita ve güneyden kuzeye üç şerit) ve başlangıç yerlerinin yüksekliği; kış haritasının kar çizgileri (`render/snow.ts` `SNOW_MAPS`) buna göre |
| `sandbox_kural` | `[dakika (90)] [tohum (7)]`: sandbox kuralları, her biri kapalı hâliyle karşılaştırılır: bot davranışları (barışçıl kalkmaz ve üretmez, savunmacı baskın yapmaz ve yalnız avcı üretir, saldırgan normalden erken ve kalabalık saldırır), sınırsız yakıt ve mermi, anında onarım, her şey bedava (botlar dahil), sonsuz oyun. Kalan denetim varsa çıkış 1 |
| `sandbox_donem` | `<bölüm> [seçenekler]`: sandbox'ın başlangıç dönemleri, kasa yenileme ve personel anahtarı. `baslangic` (her dönem × ülke: filo, araştırma, para, maden), `kasa`, `personel`, `kayit` (yeni ve eski kayıt), `ucus [dönem] [ülke]` (dönem filosu kalkar, vurur, iner), `botlar <dk> <dönem> <tohum>` (beş ülkenin botları: kazanç, filo, düşürme, elenme; JSON), `mac <hazır maç> <dönem> <dk> <tohum>` (hazır maç uzun sürünce: 30 dk'da bir yapı, filo, havadaki uçak, oyun dakikasının hesap süresi, elenme). Aynı betiği aynı anda birkaç kez başlatma: ortak paketi ezer, `.out`'taki kopyayı koştur |
| `gorunum_tablosu` | Görünümlerin sabit listesi (`net/looks.ts`) uçak kataloğuyla ve görünüm tanımlarıyla (`skins.ts`) uyuşuyor mu; günlük mağazanın dörtlüleri (`net/shop.ts`): her gün dört ayrı uçak, nadirlik dağılımı, yenilemenin dörtlüsü ilkinden farklı (hata varsa çıkış kodu 1) |
| `komut` | Oyuncu komutları (`src/sim/commands.ts`, çok oyunculu kilit adım): her komut JSON'dan geçerek çalışır; geçerli komut işini yapar, bozuk, bayat ya da başkasının nesnesine dokunan komut reddedilir ve dünyanın tam özeti değişmez. Harekât, sandbox ve it dalaşı (hava emirleri); komut eklenince ya da kuralı değişince buraya da ekle. Kalan denetim varsa çıkış 1 |
| `taksi_tur` | `[uçaklar\|hepsi] [adet] [taksi 0\|1] [yön 1\|-1] [i/n]`: tür tür taksi: emirden kalkışa süre, tekerin betondan taşması, uçaklar arası en dar pay, kalkışın pistteki yeri (hepsi: 124 tür; `i/n` ile parçalara bölünür) |
| `taksi_olay` | `[kalabalik\|dalga\|acil\|inis\|sira\|geri\|tekrar\|yikim\|bomba\|hepsi]`: taksideki uçakların başına gelenler: üst üste kalkan kollar, araya giren alarm kolu, iniş trafiği, geri çağırma (tekrarlanan görev dahil), yıkılan ve bombalanan üs |
| `bot_taksi` | `[dakika (240)] [tohum] [taksi 0\|1]`: dört botlu harekât taksili ve taksisiz: filo, maden, üs, düşme nedenleri, görev türüne göre kalkış beklemesi, elenme ve üs yıkılma anları, yarım saatte bir döküm (JSON). Karar için kip başına en az ~40 tohum |

- `jp_top [dakika] [tohum]`: üç Japon botunun açtığı ve taktığı toplar; başta eski kayıt (başlangıç topu Type 96) denetimi.

`npm run sim:bench`, `sim:hits`, `sim:flak`, `sim:ceiling` ayrı betiklerdir (package.json).
