# WarSimBox — Claude için çalışma notları

Yukarıdan bakılan, pastel, low-poly bir hava savaşı strateji oyunu. Canlı sürüm: https://warsimbox.com (Cloudflare).
Oyuncuların çoğu **yatay telefonda** oynuyor. Arayüz **Türkçe ve İngilizce**. En öncelikli konu uçakların ve hava
savunmasının **gerçekçi davranması**: gerçek uçaklar, gerçek veriler. Şehir ve ekonomi katmanı ikinci planda.

## Kurallar

- Kullanıcıya Türkçe yaz.
- **Oyun iki dilli** (`src/i18n.ts`; ana menüdeki EN/TR düğmesi, `warsim.lang`):
  - Türkçe asıl. Her yeni metin İngilizcesiyle birlikte `L('Türkçe', 'English')` olarak yazılır.
  - `L()` iki dilin metnini de hesaplar. İçine yan etkili çağrı koyma (ör. `finishJob()` iki kez çalışıp oyunu
    düşürmüştü): önce değişkene al.
  - Büyük kataloglarda İngilizce, kimliğe göre yan dosyadadır: `specsEn.ts`, `techEn.ts`, `newsEn.ts`. Yeni uçak,
    araştırma ya da haber eklenince oraya da yazılır.
  - Sim mantığında anahtar olan Türkçe metinler değişmez, yalnız ekranda çevrilir: ülke adı (`originName`), düşürme
    nedeni (`world.ts` `CAUSE_EN`).
  - `index.html`'deki sabit metinler `data-en` / `data-en-title` taşır. İlk yükleme ekranını paket inmeden satır içi
    betik çevirir; kuralı `i18n.ts` `initial()` ile aynıdır.
  - Başsız simülasyon (Node) ve video kayıt kipi hep Türkçedir.
- **Commit ve push yalnız kullanıcı söyleyince.** `main`'e push, Cloudflare'de (Workers Builds) doğrudan canlıya çıkar.
  Push'tan önce `npm run build` (tsc dahil) ve kısa bir oyun denemesi yap.
  - Eski adres warsimbox.vercel.app: otomatik kurulumu kapalı (`vercel.json` ve proje ayarı). Eski oyuncuların
    kayıtları taşınana kadar açık kalır, sonra silinir.
- Kayıt anahtarları (`warsim.*`) ve IndexedDB adı (`warsim`) değişmez. Değişirse oyuncuların kayıtları silinir.
- **Telefon önce gelir:**
  - Arayüz ölçülerini `calc(Npx * var(--ui))` ile yaz. Çelik pencerelerde dokunma hedefi en az 32 px: `max(32px, calc(Npx * var(--ui)))`.
  - Bitti demeden 800×360 ve 844×390'da bak. Tarayıcıda adres çubuğu yüksekliği düşürür: menü ve pencereleri 780×300'de de
    dene. Yükseklikte `100vh` yerine `var(--vh100)` kullan.
  - Klavye yatay telefonda ekranın çoğunu kaplar, üstte ~100 px kalır: yazı alanı olan pencereler `ui/keyboard.ts` `.kb`
    ile üste dayanır. Yeni açılır pencereyi `style.css`'te `.kb` kuralına ekle. Başsız tarayıcıda klavye açılmaz; gerçek
    davranışı telefonda dene. Yazı alanına kodla odaklanırken `dom.ts` `focusField` kullan: telefonda klavye oyuncu alana
    dokununca açılır.
  - Görsel bir yenilik telefonun kare hızından ödün vermesin; ağır efektler ayarlardan kapatılabilsin.
- **Üslup:**
  - Pastel ve low-poly kalsın; arayüz War Thunder'a benzemesin.
  - Grafik yönü (2026-10-23 kararı): low-poly modeller kalır ama görünüm daha gerçekçi ve ayrıntılı olur. Önce gerçekçi
    ışık ve gölge, gökyüzü ve bulutlar, atmosfer, su ve arazi ayrıntısı gelir; uçaklar kodla zenginleşir. Hazır model yok;
    Blender yalnız oyunun kendi geometrisini dokulamak ve yeni model kurmak için (2026-11-19 kullanıcı kararı; uçaklar
    2026-11-20'den beri Blender dokulu, aşağıda). Her adımda telefon kare hızı ölçülür.
  - Planlayıcı yalnız göreve ilişkin alanları gösterir.
  - Arayüz dili (`style.css` sonundaki "Görünüm" bölümü): seçili öğede açık zemin ve altta sönen uçak izi (`--trail`); yeşil
    dolgu yalnız o ekranın asıl eyleminde; oyun içi üst çubuklar tepeden sarkar (ana menünün üst düğmeleri ayrı ayrı kalır,
    tek çubuğu kullanıcı beğenmedi); pencere köşeleri çapraz kanat (`--wing`); kutu içinde
    kutu yerine düz satırlar; büyük harfli başlık yok. Yenilik mevcut görünümden küçük adımlarla gelir: 2026-11-04'te retro
    temalar (harekât odası, afiş, seyir haritası) "çok eski ve kötü" diye reddedildi.
  - Çelik tema (2026-11-05, kullanıcı beğendi; `style.css` `.modal-card.steel`): ağır metal fabrikası. Satırlar soldan sağa
    koyu yeşilden siyaha, baklavalı sac başlık, ince ikaz şeridi. Üretim, Silah yuvası, Araştırma, Hangar ve Haberler'de (haber e-postası da aynı renklerde; ansiklopedi ve yasal
    sayfalar `ansiklopedi/stil.css`'te aynı renk ve desenlerin kopyasıyla); kartta
    `steel` sınıfı ve değişkenler (`--ink`, `--chip`, `--trail`…) başka menüye de taşır. Yayılması kullanıcının kararıyla.
    Araştırmada siluet rengi durumu söyler (`research.ts` `INK`, renk başına hazır dosya); hangar sahnesi saydam, arka planı `.steel .preview`.
- **Sesler:**
  - Yalnız gerçek kayıt, sentez yok.
  - Lisans yalnız CC0 ya da CC BY (Steam planı var). Lisansı kaydın kendi Freesound sayfasından doğrula; "Attribution"
    filtresi NC kayıtları da getiriyor. Atış alanı kayıtlarında arka planda konuşma olabilir.
  - Üretim `tools/sfx` ile yapılır.
- **Testte kullanıcının kendi Chrome profiline dokunma.** O profilde gerçek hesabı açık; orada oyun başlatma, çıkış
  yapma. Her zaman ayrı ve geçici profil kullan: Playwright betiği ya da `chrome-devtools` MCP (`--isolated`).
- Kullanıcı bir sesin ya da görüntünün "garip" olduğunu söylerse haklı varsay. Mevcut hâli savunma; katmanları
  ayırıp sebebi bul.

## Komutlar

```
npm run dev          # http://localhost:5173  (?rec ile video kayıt kipi, yalnız geliştirmede)
npm run build        # tsc --noEmit (sıkı: kullanılmayan değişken de hata) + vite build → dist/
npm run typecheck
npm run sim:bench    # başsız simülasyon ölçümü (tools/sim)
npm run sim:hits     # isabet/düşürme istatistikleri
npm run sim:ceiling  # servis tavanı ayarı: specs.ts CEILINGS üslerini bulur ve denetler
npm run sim:flak     # uçaksavar karnesi: mermi ve düşürme; silah verisi değişince öncesini ve sonrasını karşılaştır
npm run ucak:takim   # iniş takımı ve model denetimi: teker yerde, bacak ve kapak gövdede, gömülen parça, NaN (tools/ucak)
npm run ucak:yakin -- <klasör> [tür ...]   # uçak yakın çekim paftası; model ya da doku değişince önce ve sonra (tools/ucak)
npm run db:local     # yerel D1 veritabanı (tablolar)
node tools/yerel_hesap.mjs   # yerel deneme hesabı: "Deneme Pilot" / deneme123, skorlu (yalnız yerel D1)
npm run serve        # yerel Cloudflare sunucusu: dist/ + /api (http://localhost:8787; önce npm run build)
npm run deploy       # Cloudflare'e elle yayın (normalde GitHub bağlantısıyla kendiliğinden)
```

`npm run dev` sırasında `/api` istekleri `npm run serve`'e (8787) gider; hesap denemesi için ikisi birlikte açık olmalı.
Yerel yönetici anahtarı `.dev.vars` (git dışı).

## Mimari (kısa)

- **`src/sim/`: oyun mantığı, render bilmez.** 60 Hz sabit adım (`world.step`), Node'da başsız çalışır.
  - `aircraft/`: gerçek uçak katalogu (`specs.ts`), uçuş modeli, hasar.
    - Belgelenen azami hız türetmede tutturulur: Cd0, uçağın en hızlı olduğu irtifadaki hız belgelenene eşit olacak
      biçimde ayarlanır.
    - Avcıların servis tavanı `CEILINGS`'teki irtifa düşüşü üssüyle tutturulur. Üsleri `npm run sim:ceiling` bulur;
      açılışta aramak telefonda yavaş olduğu için tabloya yazılır. Motor, ağırlık, sürükleme ya da azami hız
      değişince aracı yeniden çalıştır. Bombardıman yok; tek ayrık B-66B, üssü elle: tavan 12,7 km (belge 12,0), yüklü seyir 850 km/sa (belgeyle aynı).
    - Dalga sürüklemesi (`aero.ts` `waveCd`) Lock kuralıyla ıraksama Mach'ına (`mdd`, yoksa mcrit + 0,1) kadar artar,
      ötesinde dik yükselir. Belgelenen hızı Mdd'nin üstünde olan jetin `mdd`'si tanımda verilir; F-86 ve MiG-15'inki,
      gerçekteki gibi deniz seviyesinde en hızlı olacakları biçimde seçildi.
    - Türev sürüm (Me 262 A-1a/U4, `me262u4`): kendi belgelenmiş tavanı yoksa tanımda `lapseOf` ile temel sürümün irtifa
      düşüşünü alır. Modeli temel sürümün `case`'ini paylaşır (`models.ts` `me262`), farkı bir bayrakla kurulur.
    - Ülke ağaçları için yeni uçaklar (2026-12-06'dan; plan `docs/YAPILACAKLAR.md`; kullanıcı kararı: yapıldıkça erken erişim
      sunucusuna gider, haber yazılmaz): Ki-43-I Hayabusa (`ki43`), Ki-61-I Hien (`ki61`; standart Otsu, Hei'nin MG 151/20'leri silah
      kiti; boyası `doku.py` `blotch`: çıplak metal üstüne benek), Ki-84-Ia Hayate (`ki84`; Homare'nin deniz seviyesi gücü
      cephedeki gibi düşük alındı, yoksa 5 km'ye 4 dakikada tırmanıyordu), Aichi D3A1 “Val” (`d3a1`, model `d3a`; pike bombardıman:
      sabit takım ve teker tulumları modelin parçası, `landingGear` boş döner; kanat altı pike frenleri `airbrakeL/R` eklemi; Japon
      bombaları `stores.ts`'te `jp` ailesi: `jp60`, `jp250`, `jp800`; A6M2 ile aynı basamakta, ikisi de Japon yolunun başı),
      Mitsubishi G4M2 “Betty” (`g4m2`, model `g4m`; çizim G4M2'dir: sırtta 20 mm'lik taret, dört palalı pervane; kokpit serası
      `jetCanopy` geniş satırlarla, gövde üstü kokpitte alçak ve koyu; motor gücü belgelenen tırmanışa göre kısıldı; 800 kg'lık bomba
      gövde altı askıda, ağır bomba araştırmasıyla), Yokosuka D4Y3 Suisei (`d4y3`, model `d4y`; çizim aynı gövdeli D4Y4'tür, RATO roketleri ve
      dış bombası alınmadı; ikinci mürettebat `canopySink.push(... crew: true)` ile kapaktan sonra; bomba `jp500` bölmede), Nakajima
      Ki-44-II Shoki (`ki44`; J2M'in çizimi olmadığı için önleme avcısı olarak; enerji şeridinde Ki-43 ile Ki-61 arasında; kök dolgusunda
      flap dolgunun uzun veterinden başlarsa firar kenarından taşar, flap dolgunun dışından başlatıldı), Nakajima
      B5N2 “Kate” (`b5n2`, model `b5n`; torpido oyunda yok, yatay bombardıman; bombardıman şeridi basamak 2: A6M2 ve D3A1 ile aynı yıl
      ve basamakta, `nationPaths` eşitleri birbirine bağlamaz; tırmanış ve tavan belgedeki 800 kg yükle tutar), Nakajima B6N2 Tenzan
      “Jill” (`b6n2`, model `b6n`; B5N2'nin ardından bombardıman şeridi basamak 3; geometri belgelenen ölçülerden, oyuncunun gönderdiği
      başka oyun görüntüleri yalnız ayrıntı için; Kasei 25'in gücü 800 kg yükle 5.000 m'ye 10 dk 24 sn tırmanışa göre kısıldı), Henschel
      Hs 129 B-2 (`hs129b2`, model `hs129`; Almanya'nın taarruz şeridinin başı, Il-2 gibi `a_tub` ister; üç görünüş çiziminden, üçgen kesitli
      gövde `JetHull` `pTop` 1,3 ile; nişangâh camın önünde dışarıda; ana takım geriye toplanır, menteşe tekerin naselde yarı görünür
      kalacağı yerde; gövde altı ETC'ye R2 kitinin 30 mm MK 101 gondolu `pod101`; taarruz uçağı olduğu için `CEILINGS`'te yok), Henschel Hs 123 A-1 (`hs123a1`, model `hs123`; çift kanatlı: üst kanat `WR`,
      alt kanat `WR2`, `geo_al.mjs` ve `doku.py` alt kanadı `WR2`'den tanır; `fabric_aft` kanadın kumaş kaplı arka kısmı; takım tulumları
      modelin parçası, `landingGear` boş; boya kullanıcı isteğiyle iki renk, RLM 70/65; ayrık flap yalnız alt kanatta, etkisi tanımda
      `flapCl`/`flapDrag`: genel flap çarpanı Cd0'ı 0,04 olan sabit takımlı uçakta 0,12'ye çıkarıp düzleştirmede düşürüyordu; taarruz
      şeridinde Hs 129'un önünde), Dornier Do 217 E-2 (`do217e2`, model `do217`; NAN tanıma silüetinden, üç görünüşte çizimle
      bindirilerek denetlendi; kuyruk dalış freni yok; burun kubbesinde yalnız ortadaki çerçeveli bölmeler camlı, çevresi sac
      (`noseSkin`); burun altındaki sabit 15 mm MG 151/15 dar yaylı taret `Burun altı`; bombardıman şeridinde Ju 88 A-4'ün ardılı,
      erken sürümde Ar 234 artık onun ardından gelir: bot Ar 234'e giderken Do 217'yi önkoşul olarak araştırır, üretimde daha yeni
      bombardıman uçaklarını seçtiği için kullanmaz), Heinkel He 112 B-1 (`he112b1`, model `he112`; Heinkel üç görünüş çiziminden
      (Commons, CC BY 3.0), üç görünüşte bindirilerek denetlendi; kabarcık kapağın altında gövdeye inen metal ray `SILL`; boya savaş öncesi
      RLM 63/65; tırmanış belgelenen 12,8 yerine 10,8 m/sn (daha yükseği gerçek dışı pervane verimi ister); Almanya'nın dönüş avcısı
      şeridinin başı, I-16 ve Ki-43 ile aynı basamak; motoru zayıf: 4'e 4 dalaşta Hurricane I ve I-16'ya belirgin yeniliyor, enerji
      taktiği daha kötü), Focke-Wulf Fw 190 D-9 (`fw190d9`, model `fw190d`; B. Huber'in üç görünüş çiziminden (Commons, CC BY-SA 3.0),
      üç görünüşte bindirilerek denetlendi; halka radyatörlü uzun burun, sağda kompresör hava girişi, altı egzoz ve önündeki kalkan,
      kanat ve takım A serisininki; boya geç savaş RLM 81/82, yanlarda benek; ağır avcı şeridinde Fw 190 A-5'in ardılı, `m_wep` ister;
      6.600 m'de 686 km/sa, 6.000 m'ye 6,98 dk (belge 7 dk 6 sn), tavan 12.000 m; mermi sayıları varsayım; dört topu yerine iki top ve
      iki 13 mm taşıdığı için 4'e 4 dalaşta A-5'ten biraz geride: P-51D'ye 108:67, P-47D'ye 61:40, La-7 ve Spitfire IX'a yenilir), Heinkel He 177 A-5 Greif (`he177a5`, model `he177`; Kaboldy'nin
      He 177 A-1 üç görünüş çiziminden (Commons, CC BY-SA), A-3'ten beri bomba bölmesinin arkasına eklenen 1,6 m ile; üç görünüşte
      bindirilerek denetlendi; camlı burun kubbesi sık çerçeveli, kokpit yanlarında ve tavanında çerçeveli paneller, Bola gondolu, sırtta
      FDL 131Z ve camlı HDL 131, camlı kuyruk nişancısı; DB 610 naseli halka radyatörlü, dört palalı pervane; nasel başına iki ana bacak:
      içteki içe, dıştaki dışa toplanır; boya RLM 70/71 kırık desen, altı 65; bombardıman şeridinde Do 217 E-2'nin ardılı, `m_v12` ister,
      erken sürümde Ar 234 B artık onun ardından gelir; 6.000 m'de 481 km/sa (belge 488), 6.000 m'ye 15 dk, tavan ~9.500 m; dörtlü inişte
      hasarsız, motoru duran ve pilotu yaralı 16/16; ince çerçeveler kırık çizgi boyunca tek parça boru (`tube`): çerçeve başına silindirle
      model 87 bin üçgendi, şimdi 60 bin / 12 bin, Do 217 düzeyi; mermi sayıları ve motor gücünün irtifa eğrisi varsayım), Messerschmitt
      Me 410 A-1 Hornisse (`me410a1`, model `me410`; charner1963'ün üç görünüş çiziminden (Commons, CC0) ve Me 210/410 kanat planı
      karşılaştırmasından (Commons, CC BY-SA 3.0), üç görünüşte bindirilerek denetlendi; kokpit ve nişancı kapağı tek uzun çerçeveli
      kubbe, arkada nişancı; gövde yanlarında FDSL 131/1B barbetleri (dönen halka, MG 131 namlusu geriye, `Sol/Sağ barbet`), burunda iki
      MG 151/20 ve iki MG 17; DB 603A naselinde çene yağ soğutucusu, dışta kompresör girişi, altı egzoz; kanat altında iki radyatör
      tüneli; ana bacak arkaya toplanır, nasel altında uzun bacak kapakları (`kapakL/R`); burun altı bomba bölmesi (`bayL/R`, 2 × SC 500
      ya da 12 × SC 50); dalış freni kaynakta doğrulanamadığı için yok; boya RLM 74/75 yumuşak geçişli, altı 76 (görsellerdeki yeşil
      değil); taarruz şeridinde Hs 129 B-2'nin ardılı, `m_v12` ister; deniz seviyesinde 508 km/sa (belge 507), 6.700 m'de 624, 6.000 m'ye
      10,9 dk (belge 10 dk 42 sn), tavan ~10.000 m; dörtlü inişte hasarsız, motoru duran ve pilotu yaralı 16/16; ince çerçeveler `polyTube`
      (He 177'den modül düzeyine taşındı); kanat açısı 3,5°, boş ağırlık, yakıt ve mermi sayıları varsayım), Mikoyan-Gurevich MiG-3 (`mig3`; Kaboldy'nin üç görünüş çiziminden (Commons, CC BY-SA 3.0), yan ve üst görünüşte bindirilerek denetlendi; uzun AM-35A burnu, yanlarda altışar egzoz koyu yuvada, burun üstünde silah kaportası ve iki oluk, karın radyatörü kokpitin altında, burun altında yağ soğutucu kabarcığı, kanat kökünde kompresör ağızları, hücum kenarında slat çizgisi, ön camın önünde anten direği; takım çizimde yok, oyuncunun görsellerinden; boya 1941 düz AII yeşili üst, AMT-7 alt; Sovyet enerji şeridinin başı (La-7 artık onun ardından), `m_v12` ister; deniz seviyesinde 506 km/sa (belge ~505), 7.600–7.800 m'de 640, 5.000 m'ye 5,55 dk (belge 5,7), tavan 12.000 m; sürekli dönüş 22 sn (Yak-1 19,6); 4'e 4 dalaşta 3–5 km'de Bf 109 F'ye ~0,08, Bf 109 E'ye ~0,17 (gerçekte de alçakta zayıftı, ayar yapılmadı); dörtlü inişte hasarsız ve pilotu yaralı 16/16; boş ağırlık ve yakıt varsayım), Lavochkin-Gorbunov-Gudkov LaGG-3 (`lagg3`; Kaboldy'nin üç görünüş çiziminden (Commons, CC BY-SA 3.0), yan ve üst görünüşte bindirilerek denetlendi; yanlarda altı egzozu toplayan boru, burun üstünde üç silah oluğu, göbekten ShVAK, burun altında yağ soğutucu ağzı, kanat altında karın radyatörü, kapağın arkasında aynı yükseklikte sırt ve yan pencereleri, kanat kökünde kompresör ağızları, sırtta dikey anten direği; takım oyuncunun görsellerinden; boya 1942 yaz AMT-4/AMT-6 lekeli, AMT-7 alt (görsellerdeki kış beyazı mevsimlik, alınmadı); ahşap gövde ve kanat; enerji şeridinde MiG-3 ile La-7 arasında, `m_v12` ister; deniz seviyesinde 512 km/sa, 5.000 m'de 571 (belge ~575), 5.000 m'ye 6,1 dk, tavan 9.700 m; 4'e 4 dalaşta 3–5 km'de Bf 109 E ve F'ye ~0,30, Yak-1'e ~0,49; dörtlü inişte hasarsız ve pilotu yaralı 16/16; seri karışık: silahlar ve egzoz erken seri (çizim), motor M-105PF; boş ağırlık ve yakıt varsayım), Ilyushin Il-4 (`il4`; Kaboldy'nin üç görünüş çiziminden (Commons), yan ve üst görünüşte bindirilerek denetlendi; uzun sivri burun: önde iki sütun sık çerçeveli cam (navigatör), arkasında metal burunda üç sıra küçük pencere, üstte iki sıra cam ve haç çerçeveli kapak, burun ucunda ShKAS; tek kişilik kabarık pilot kapağı, sırta inen kaplama, sırt taretinde UBT, karın kapağında ShKAS, telsizci pencereleri; M-88B naselleri silindirli, egzozlu, soğutma kapaklı; ana takım geriye nasele (çift bacak, kapaklı), kuyruk tekeri toplanır; küçük düz pencereler seyrek ızgarayla (`JetHull.patch` `n`; ayrıntılı 48 bin üçgen, düşük 9 bin); boya AMT-4/AMT-6 yaz, AMT-7 alt; bombardıman şeridinin başı (Sovyet), `m_radial1` ister, ülke yolunda Pe-2'nin ardından (`tech.ts` `PATH_PARENT`); deniz seviyesinde 328 km/sa, 6.400 m'de ~407 (belge 410); panoda tavan 10.500 m (belge ~8.700–9.700; bombardımanlar `CEILINGS`'te değil); dörtlü inişte hasarsız ve yaralı 16/16, tek motorla 15/16; yük: bölmede 10 × FAB-100, orta kanat altında iki ve gövde altında bir FAB-500'e kadar; boş ağırlık ve yakıt varsayım), Yakovlev Yak-9P (`yak9p`, model `yak9`; Kaboldy'nin Yak-9U/P üç görünüş çiziminden (Commons, CC BY-SA 3.0), yan ve üst görünüşte bindirilerek denetlendi; çizimde boy 8,10 m çıkıyor, belge 8,55 m (açıklıktan ölçeklendi); VK-107A burnu: yanlarda altışar egzoz koyu yuvada, burun üstünde iki B-20 oluğu, göbekten B-20, kanat kökü hücum kenarında yağ soğutucu ağızları, radyatör teknesi geride, kapağın arkasında sırtta cam bitiş, sırtta anten direği ve teli; takım oyuncunun görsellerinden; boya savaş sonrası çıplak metal; yeni silah `b20` (20 mm B-20); hafif şeritte Yak-3'ün ardından 5. basamak (Sea Fury ve Vampire ile aynı), `m_v12` ister; deniz seviyesinde 579 km/sa, 5.000 m'de 659 (belge ~650–670), 5.000 m'ye 4,6 dk, tavan 10.600 m; 4'e 4 dalaşta Fw 190 D-9'a karşı 125–15 (La-7 104–24, Yak-3 79–31), Bf 109 G'ye 107–38, P-51D'ye 116–45; dörtlü inişte hasarsız ve pilotu yaralı 16/16; dış yük yok; boş ağırlık, yakıt ve mermi sayıları varsayım), Sukhoi Su-9 (1946) (`su9`; 1946 prototipi, seriye girmedi: ansiklopedi ve kartta böyle yazılır; Commons'taki üç görünüş çiziminden, yan ve üst görünüşte bindirilerek denetlendi; çizim belgelenen boy ve açıklıktan ~%4 kısa: boy yönü boydan, açıklık yönü açıklıktan ayrı ölçeklendi; yatay kuyruk yüksekliği yan görünüşten (ön görünüş uyuşmuyor); burunda N-37 ve iki NS-23 (ağız kabarcıklı), kanat altında RD-10 naselleri (marş konisi, egzoz konisi, soğutma ağızları), kabarcık kapak, çift burun tekeri (oyuncunun görsellerinden), ana takım gövdeye; pitot sol kanatta; boya çıplak metal; ayrıntılı 47 bin, düşük 9 bin üçgen; Sovyet enerji şeridinde La-7'nin ardından ayrı dal (MiG-15'in öncülü değil), 5. basamak, `j_axial` ister; deniz seviyesinde 866 km/sa (belge 847), 5–6 km'de 885, 5.000 m'ye 4,6 dk (belge 4,2), tavan 12.800 m; 4'e 4 dalaşta P-51D'ye 35–13 (Me 262 50–11), Me 262'ye 56–107, F-80C'ye 10–104; dörtlü inişte hasarsız ve pilotu yaralı 16/16, tek motorla 15/16; yük: burun altına 2 × FAB-250 ya da 1 × FAB-500, hazır yüklerde N-37 sökülür (`stores.ts` `keepGuns`; serbest yüklemede sökülmez); boş ağırlık kalkış eksi yakıt), Mikoyan-Gurevich MiG-15bis (Doğu Almanya) (`mig15ddr`; Almanya ağacında, MiG-15'in modeli ve Blender dokusu (`models.ts` `skinOf`: aynı glb, önbellek iki türe de bakar), uçuş verisi aynı (`lapseOf: 'mig15'`); arma 1956–59 LSK'nin armasız siyah-kırmızı-altın baklavası (`liveries.ts` `MODEL_NATION`, `skin.ts` `nat == 7`: kanat ve kuyrukta, gövdede yok; siyah hep bakanın solunda, oyuncunun görsellerindeki gibi; 1959'da ortasına devlet arması geldi); Sovyet bomba ve tankı taşır (spec `family: 'su'`); enerji şeridinde He 162'nin ardından 6. basamak; ansiklopedi: 57 MiG-15bis ve 120 MiG-15UTI, 1956 sonbaharından), Petlyakov Pe-8 (`pe8`; airpages'in üç görünüş çiziminden (Commons'ta yok), yan ve üst görünüşte bindirilerek denetlendi; çizimde boy 23,2 m (belge 23,59); burnun tamamı çift ShKAS'lı döner cam kubbe (sık çerçeve), altında navigatörün sık çerçeveli çene camı, yanlarda iki sıra pencere; kanadın hücum kenarı hizasında iki sıra bölmeli, tavan camlı uzun pilot kabini; sırt taretinde ve kuyruk kubbesinde ShVAK, iç naselin arkasındaki camlı nişancı yerinde geriye bakan UBT (`turrets` Sol/Sağ nasel); AM-35A kaportaları çene radyatörlü, soğutma kapaklı, iki yanda altışar egzoz; ana takım çatallı tek bacak, geriye iç nasele, kuyruk tekeri toplanır; ayrıntılı 61,7 bin üçgen, düşük 11,3 bin (dış kanatta ara satırlar ayrıntılıda da atlanır); boya AMT-4/AMT-6 yaz, AMT-7 alt; bombardıman şeridinde Il-4'ün ardından 4. basamak (`m_v12`); 6.360 m'de 443 km/sa (belge 443; airpages'in 553'ü yazım hatası sayıldı), yüksüz 5.000 m'ye 16,6 dk, tavan ~10.000 m (belge 9.300, tam yükle); dörtlü inişte hasarsız, yaralı ve motoru hasarlı 16/16; yük: bölmede 20 × FAB-100, 8 × FAB-250, 6 × FAB-500 ya da ağır bomba askısıyla 4 × FAB-1000 (yeni Sovyet bombası `fab1000`); boş ağırlık ve yakıt varsayım), Mikoyan-Gurevich MiG-9 (`mig9`; Commons'taki üç görünüş çiziminden (Mig-9.svg, Arz, kamu malı; yalnız yan ve üst görünüş), yan ve üst görünüşte bindirilerek denetlendi; ölçek açıklıktan, boy 9,68 m (belge 9,75); burnun büyük oval girişi koyu ağız, ortadaki ayırıcıda N-37, girişin alt köşelerinde iki NS-23 ve arkalarında kabarcık kaplama; iki RD-20 gövdenin altında, lüleler kanadın firar kenarında gövdenin altından (ayarlı koni), kuyruk kirişinin altında koyu ısı kalkanı; kanat kökünde gövde yanında kabarık kaplama; yatay kuyruk dikey kuyruğun ortasında; kapağın arkasında anten direği, telden kuyruğun tepesine; takım çizimde yok: tek burun tekeri, ana bacaklar kanat altında içe (iz ~2,4 m ve yükseklik 3,225 m'den `gearHeight` 1,07 varsayım); ayrıntılı 44,6 bin, düşük 9,7 bin üçgen; boya çıplak metal; Sovyet enerji şeridinde La-7'nin ardından 5. basamak, MiG-15'in öncülü (`PATH_PARENT`), `j_axial` ister; 4.000–5.000 m'de 908–910 km/sa (belge 4.500 m'de 910), deniz seviyesinde 897 (belge 864; jet itki modelinde eğri düz kalıyor, dalga sürüklemesiyle düzelmedi), 5.000 m'ye 4,1 dk, tavan 13.000 m; dörtlü inişte hasarsız ve yaralı 16/16, tek motorla 14/16 (Su-9 ve Me 262'de de 15/16: tek motorla pas geçme ortak durumu); dış yük yok; boş ağırlık kalkış eksi yakıt; topların gazıyla motor sönmesi modellenmedi), Grumman F4F-4 Wildcat (`f4f4`, model `f4f`; Kaboldy'nin üç görünüş çiziminden (Commons, CC BY-SA 3.0) ve BuAer çizimlerinden, yan ve üst görünüşte bindirilerek denetlendi; R-1830 kaportası (tepede karbüratör ağzı, soğutma kapakları, altta egzozlar), kökte kanat altında yağ soğutucular, kanatta üçer 12,7 mm ve mermi kabarcıkları, katlama menteşesi kabarcığı, kayar kapağın rayları, öne eğik anten direği, karında gözetleme pencereleri, kuyrukta kanca; Grumman takımı gövdenin yanındaki yuvalara (`f4fGear`), kuyruk tekeri sabit; ayrıntılı 41,9 bin, düşük 8,4 bin üçgen; boya 1942 mavi-gri üst, açık gri alt; ABD ağır şeridinde P-40E ile F6F-5 arasında 2. basamak (`m_radial1`), F6F-5'in öncülü (`PATH_PARENT`); deniz seviyesinde 445 km/sa, 5.900 m'de 511 (Grumman raporu 443/512), 9,6 m/sn, 6.100 m'ye 11,7 dk (belge 12,7), tavan 10.600 m; taktik `energy`; 4'e 4 dalaşta Sıfır (A6M2) %81 kazanır (P-40E'ye %37), `bench.ts` beklentisi 0,65–0,85: Wildcat'in 1942 başarısı Thach örgüsünden ve irtifadan, sim eş irtifada başlar; dörtlü inişte 16/16; yük: kanat altında 2 × 100 lb ya da iki tank; yuvarlanma ve tutunma varsayım), Douglas A-20G Havoc (`a20g`, model `a20`; Kaboldy'nin A-20K üç görünüş çiziminden (Commons, CC BY-SA 4.0; gövde ve kanat G ile aynı, silah burnu ve taret fotoğraflardan), yan ve üst görünüşte bindirilerek denetlendi; camsız silah burnunda üç çift 12,7 mm (namlunun yeri gövde yüzeyinden aranır), çene kaplaması, çerçeveli tek kişilik pilot kapağı, elektrikli sırt taretinin kubbesi ve halkası, karın tüneli, yan nişancı penceresi, sırtta anten direği ve DF halkası; R-2600 naselleri: tepede karbüratör ağzı, motor yüzünde 14 silindir, külbütör kabarcıkları, soğutma kapakları, iki yanda üçer egzoz; ana takım geriye nasele (kapaklı), burun tekeri; bomba bölmesi iki kapaklı; ayrıntılı 44,5 bin, düşük 9,3 bin üçgen (küre parçaları ayrıntılıda da sabit 8 × 5); boya Olive Drab üst, Neutral Gray alt; ABD taarruz şeridinde 4. basamak (`m_radial2`), ülke yolunda B-25J → A-20G → A-26B; 4–5 km'de 516–518 km/sa (belge 4.400 m'de 523), deniz seviyesinde 464, bombasız tırmanış 8,4 m/sn (pervane verimi 0,6 tırmanış verisine göre), tavan bombasız ~9,5 km (belge 7.200 yüklü; bombardımanlar `CEILINGS`'te değil); dörtlü inişte hasarsız ve yaralı 16/16, tek motorla 15/16; yük: bölmede 4 × 500 lb ya da 8 × 250 lb, kanat altında 4 × 500 lb daha; zırh, dayanıklılık, yuvarlanma ve mermi sayısı varsayım), Hawker Sea Hurricane Mk IC (`seahurricane1c`, model `seahurricane`; Hurricane I modelinden (`models.ts` `hurricane` case'inde bayrak): kanatta dört 20 mm Hispano ve kılıfları, kuyrukta iniş kancası, gövde altında katapult makaraları; boya Temperate Sea Scheme (Extra Dark Sea Grey ve Dark Slate Grey üst, Sky alt); İngiliz ağır şeridinin başı (`w_20mm`), Hurricane I'in ardından (`PATH_PARENT`); 4.600–5.000 m'de 500 km/sa (kaynaklar çelişiyor: IC için 276 mph, aynı kaynakta IB 317 mph; IB'nin ~10 mph altı alındı), deniz seviyesinde 402, 5.000 m'ye 7,9 dk, tavan ~9.700 m (irtifa düşüşü Hurricane I'inki); dörtlü inişte hasarsız ve yaralı 16/16; yük: iki tank ya da 2 × 250 lb; boş ağırlık ve yakıt varsayım), Hawker Hurricane Mk IV (`hurricane4`; Hurricane I modelinden: 10 cm uzun Merlin XX burnu, derin radyatör, zırh; "evrensel" kanat: yeni top gondolu `podvs` (`stores.ts`; kanat altında 40 mm Vickers S, 15'er mermi), 8 × RP-3 ya da 2 × 500 lb; boya Ocean Grey ve Dark Green üst, Medium Sea Grey alt, Sky gövde bandı, dış kanatta sarı hücum kenarı; İngiliz taarruz şeridinin başı (`pilot_armor`), yol Hurricane I → Sea Hurricane IC → Hurricane IV → Typhoon; yüksüz 6.000 m'de 529 km/sa (BARC 330 mph, irtifa varsayım), deniz seviyesinde 446, 5.000 m'ye 6,1 dk; `jet_yer` taarruzunda madene Vickers S ile 4/4 yıkım, RP-3 ya da bombayla ~%40 (bitirmeyi 2 × .303 yapıyor; Typhoon'un dört Hispano'su tek başına yıkıyor); dörtlü inişte 16/16; boş ağırlık, yakıt ve zırh varsayım), Supermarine Spitfire F Mk XIV (`spitfire14`; ölçekli XIV çizimi bulunamadı: Spitfire Vb çiziminden (`models.ts` `spitfire9` case'inde `n14` bayrağı) ve belgelenen farklardan, oyuncunun görselleriyle denetlendi; Griffon burnu 0,74 m uzun (boy 9,96 m), kaportada iki yanda silindir kabarcıkları, altışar kısa egzoz, burun altında uzun karbüratör ağzı, kanat altında iki eş büyük radyatör, beş palalı pervane (çap 3,18 m), büyük dikey kuyruk ve geniş dümen, C kanadı (iki Hispano ve dört .303, top kabarcıkları), toplanan kuyruk tekeri, arka gövdede kamçı anten; ayrıntılı 43 bin, düşük 5,8 bin üçgen; boya Ocean Grey ve Dark Green üst, Medium Sea Grey alt, Sky gövde bandı, dış kanatta sarı hücum kenarı; `doku.py`'nin Sky "göbek" kuralı XIV'te kapalı (IX ve Vb'de kaportanın önünü de boyuyor: eski durum, dokunulmadı); İngiliz hafif şeridinde Spitfire IX'un ardından 5. basamak (`m_2stage`); deniz seviyesinde 588 km/sa (belge ~589), 1.700 m'de ~611 (belge 629: MS dişlisinin alçak tepesi tek motor eğrisiyle verilemiyor), 9.000 m'de ~707 (belge 710), deniz seviyesinde 25,9 m/sn, 6.000 m'ye 4,25 dk, tavan 13.265 m (`CEILINGS` 1,37); sürekli dönüş 17,0 sn (IX 18,5); 4'e 4 dalaşta Fw 190 D-9'a 56–11 (Spitfire IX 7–7); dörtlü inişte hasarsız ve yaralı 16/16; yük Spitfire IX'unki (tank, 500 lb); boş ağırlık ve yakıt varsayım), Hawker Tempest Mk V (`tempest5`, model `tempest`;
      Seri 2: Tempest II çiziminden (180,8 px/m), burun ondan 0,23 m kısa, Typhoon'unkinden 0,56 m önde; ön cam pervane ucundan 3,57 m
      geride, boy 10,28 m (belge 10,26); hücum kenarı düz, firar kenarı eliptik, kanat 2,45 m'ye dek düz, dışı 5,2° dihedral (çizimden,
      kaynak bulunamadı); dört kısa namlulu Hispano Mk V (oyuncunun görsellerindeki uzun namlular ilk 100 uçağın, Seri 1'in), dört
      palalı pervane (çap 4,26 m), çenede radyatör, büyük dikey kuyruk, dümen gövdenin altına dek iner; ayrıntılı 42 bin, düşük 5,4 bin
      üçgen; boya Ocean Grey ve Dark Green üst, Medium Sea Grey alt, Sky gövde bandı ve göbek, sarı hücum kenarı dış topun dışından
      uca (`le_span`); `geo_al` dikey kuyruğun alt ucunu dümenden okuyor (y −0,43), `doku.py` `META_FIX` kuyruk maskesini gövdenin
      üstüne çekiyor: yoksa bant üstte kesik, arka gövdenin altı kamuflajlı; İngiliz ağır şeridinde Typhoon'un ardından 5. basamak
      (`a_laminar`), Sea Fury'nin öncülü (`PATH_PARENT`); kritik irtifa 5.100 m (sim ram etkisini saymıyor, en hızlı irtifa belgeye
      gelsin diye), deniz seviyesinde 630 km/sa (belge 628), 5.000 m'de 700 (belge 5.180 m'de 700), deniz seviyesinde 21,6 m/sn
      (belge 24), 6.000 m'ye 5,3 dk (belge 6.100 m'ye 6 dk, savaş gücüyle), tavan 11.125 m (`CEILINGS` 1,33); Oswald 0,82 ile sürekli
      dönüş 19,1 sn çıkıyor, 4'e 4'te D-9'u 80–7, P-51D'yi 83–4 yeniyordu; AFDU karşılaştırmalarına göre (dönüşte Fw 190 A'dan çok az,
      Bf 109 G'den biraz iyi, Mustang III ve Spitfire'dan geri) 0,70: 20,3 sn (Bf 109 G 20,6, Sea Fury 20,0), D-9'a 67–29, P-51D'ye
      65–25, Bf 109 G'ye 62–27, Spitfire XIV'e 11–29; `sim:bench`'te D-9 satırı (0,55–0,8); dörtlü inişte hasarsız ve yaralı 16/16;
      yük iki tank, 2 × 500 ya da 1.000 lb; boş ağırlık ve yakıt varsayım), Gloster Meteor F.8 (`meteor8`; Observer's Book of
      Aircraft 1952'nin üç görünüş siluetinden (Commons, CC BY-SA 3.0; 57,6 px/m), yan ve üst görünüşte bindirilerek denetlendi;
      F.3'ten 76 cm uzun gövde (boy 13,54 m, belge 13,59), G 42 kuyruğu (uzun, düz kenarlı; tepesi 2,53 m: duruş yüksekliği ~4,15 m,
      belge 3,96), arkası metal kaplamalı şişirilmiş damla kanopi (çizimden 0,15 m geride: oyuncunun görselleriyle uzlaşma), F.4'ün
      kesik kanadı (11,33 m) F.3 modelindekinden 0,15–0,2 m önde ve dışta daha az ok açılı (siluet ve fotoğraflardan; F.3'ün dayandığı
      F.4 çizimiyle uyuşmuyor), Derwent 8'in büyük ağızlı naselleri (koyu kanal kanadın önünde biter, kanat ağızdan görünmesin),
      burunda dört Hispano ağzı, burun tekeri 0,45 m önde (`meteorGear` `nz`); ayrıntılı 40 bin, düşük 5,8 bin üçgen; boya 1950–55
      yüksek hız gümüşü; arma savaş sonrası D tipi (`liveries.ts` yeni ülke `ukd`, `MODEL_NATION`; `skin.ts` `nat == 8`: mavi, beyaz,
      kırmızı eşit halkalar, kuyrukta eşit şeritler; Vampire ve Canberra hâlâ savaş armasında); İngiliz hafif şeridinde 6. basamak
      (`j_nene`: Derwent 8 küçültülmüş bir Nene), ülke yolunda F.3'ün ardından (`PATH_PARENT`); deniz seviyesinde 965 km/sa (belge
      3.050 m'de 965; simde orada 953, en hızlı yer deniz seviyesi), 9.000 m'de 892 (Mach sınırı: `mdd` 0,81, `cdWave` 0,14; 0,83'te
      M 0,845'e çıkıyordu), deniz seviyesinde 46 m/sn, 6.000 m'ye 3,2 dk, tavan 13.100 m (`CEILINGS` 1,04, Oswald 0,7); deniz
      seviyesinde sürekli dönüş 19,6 sn (MiG-15 19,9, F-86F 21,4, F.3 21,2); 4'e 4 dalaşta MiG-15'e 5–27, F-86F'ye 15–21, Vampire'a
      21–25, F.3'e 52–10; dörtlü inişte hasarsız ve yaralı 16/16; yük karın tankı, 8 × RP-3 ya da 2 × 1.000 lb; boş ağırlık (pilot,
      cephane ve yağla 5.200 kg) ve Oswald varsayım), Supermarine Attacker FB.1 (`attacker`; Kaboldy'nin üç görünüş çiziminden
      (Commons, CC BY-SA 3.0), yan ve üst görünüşte bindirilerek denetlendi; Spiteful'un laminer kanadı ve kökte gövde kaplaması (yan
      görünüşteki kök merceği sadeleşti), girişte daralan gövde ve D ağızlı yan girişler (iç duvar koyu yama), kanatta dört Hispano
      (hücum kenarının önünde kılıf ve namlu), uzun sırt yüzgeci, kuyruk tekeri çift tekerli, iniş kancası, burunda pitot direği; ana takım
      içe (kapaklı); ayrıntılı 46 bin, düşük 6,4 bin üçgen; boya Extra Dark Sea Grey üst, Sky yanlar, alt ve dikey kuyruk, ayrım gövde
      yanının üst üçte birinde (`doku.py` `demarc` 0,1; kodla boyamada `sides: SKY`, çizgi biraz yüksekte); filo işaretleri (kırmızı
      burun, kuyruk kodu) yok; arma yeni ülke `ukn` (`MODEL_NATION`; `skin.ts` `nat == 9`: D tipi halkalar, kuyruk bayrağı yok: 1950'lerin
      Fleet Air Arm jetleri); İngiliz ağır şeridinde Tempest V'in ardından 6. basamak (`j_nene`), ülke yolunda Spitfire XIV'ün ardından
      (`PATH_PARENT`, Supermarine soyu); deniz seviyesinde 950 km/sa, 3.000 m'de 935, 6.000 m'de 905, 9.000 m'de 871 (belge 590 / 583 /
      561 / 538 mph: 950 / 938 / 903 / 866), deniz seviyesinde 36 m/sn (belge 32,3), 6.000 m'ye 3,9 dk, tavan 13.700 m (`CEILINGS`
      0,98); kuyruk tekerli jet: `TAIL_ANGLE` 8,6°, `gearHeight` 1,71; sürekli dönüş 21,2 sn (Meteor F.8 19,6; kanat yükü 264 kg/m²);
      4'e 4 dalaşta Meteor F.8'e 43–38, F-80C'ye 42–33, Vampire'a 20–14, F-86F'ye 12–17, Sea Fury'ye 9–13, MiG-15'e 6–32; dörtlü
      inişte 16/16 (motoru duran tek motorlu jetlerin hepsi gibi üsse varamıyor); yük: karın tankı (yeni `tank850`, 1.140 L), 8 × RP-3
      (tankla da), 2 × 1.000 lb; boş ağırlık kalkış eksi yakıt, iç yakıt ~1.090 kg ve tank hacmi varsayım), Westland Whirlwind Mk I
      (`whirlwind1`, model `whirlwind`; Greg Goebel'in üst görünüş siluetinden (Commons, kamu malı) ve fotoğraflardan (L6845, IWM
      E(MOS)1254, P7048), ölçüler oyuncunun üstten görselinden; ince uzun gövde, burunda kümelenmiş dört Hispano (namlular burundan
      taşar), kanat kökünün hücum kenarında radyatör ağızları, iç ve dış Fowler flapları, damla kanopi, yatay kuyruk dikey kuyruğun
      yarısından yüksekte ve kesişiminde mermi biçimli kaporta, egzoz borusu naselin dış alt yanından kanadın firar kenarına; ayrıntılı
      47,7 bin, düşük 6,4 bin üçgen; boya 1941 ağustosundan gündüz avcı düzeni: Ocean Grey ve Dark Green üst, Medium Sea Grey alt, Sky
      göbek ve gövde bandı, dış kanatta sarı hücum kenarı (görsellerdeki kanat üstü beyaz şeritler tarihsel değil, alınmadı); naselin
      göbeği `spinnerRows` değil boyalı gövde parçası (koyu parça dokuya girmez; kodla boyamada `liveries.ts` `nose`, uzunluğu yalnız
      göbekleri tutar); yatay kuyruk yüksek olduğu için kuyruk armasının yüksekliği tanımda (`finMarkY`, yeni: P7048'de arma yatay
      kuyruğun altında) ve gövde bandının yeri `doku.py` `band_z` (yeni); İngiliz ağır şeridinde 2. basamak (`w_20mm`), ülke yolunda
      Hurricane I'in ardından (`PATH_PARENT`); 2 × Peregrine I, kritik irtifa 4.400 m (varsayım; belge 3.000 m'de 885 hp, en hızlı
      4.600 m'de): deniz seviyesinde 474 km/sa, 4.400 m'de 580 (belge 4.600 m'de 580), 4.600 m'ye 5,9 dk (belge 5 dk 54 sn), tavan
      9.200 m (`CEILINGS` 1,89; belgedeki 9.100 m'ye 20,5 dk tavanla çelişiyor, tavan esas); sürekli dönüş 24,8 sn (Bf 110 C 25,2,
      Bf 109 E 20,4, Hurricane I 18,0); 4'e 4 dalaşta Hurricane I'e 33–17, Bf 110 C'ye 31–55, Bf 109 E'ye 11–79 (Bf 110 C'nin karnesi
      21–45 ve 19–70: eşit hızda enerji taktiği, topu başına 60 mermi); dörtlü inişte hasarsız ve motoru duran 16/16, yaralı 8/8; yük
      2 × 250 ya da 2 × 500 lb (1942 yazından); yakıt ~450 kg (138 galon), Vne ve yuvarlanma hızı varsayım), Bristol Beaufighter
      Mk VIC (`beaufighter6c`, model `beaufighter`; Emoscopes'un üç görünüş çiziminden (Commons, CC BY-SA 3.0; yan görünüş Mk IF,
      üst TF.X, düz burun VIF; yükseklikler yan görünüşten, görünüşler arası ~0,15 m kayma kanopi tepesiyle hizalandı) ve
      fotoğraflardan; kısa küt burun, çerçeveli pilot kubbesi, sırtta gözcü kabarcığı ve Vickers K (`turrets`), burun altında dört
      Hispano, kanatta altı .303 (sağda dört, solda iki); Hercules naselleri: egzoz toplama halkası, iki sıra yedişer silindir,
      redüktör, tepede uzun (tropikal) karbüratör ağzı, soğutma kapakları, dış yanda alev söndürücülü egzoz borusu, hücum kenarında
      yağ soğutucu ağzı; iç kanat düz, dışı 6,5° dihedral; yatay kuyruk 12° dihedral; ana takım tek bacak çatallı (`propGear` `dx: 0`),
      kuyruk tekeri toplanır; ayrıntılı 56 bin, düşük 7,4 bin üçgen (HIRES 1,25); boya Çöl Hava Kuvvetleri düzeni: Dark Earth ve
      Middle Stone üst, Azure Blue alt; yeni silah `vgo` (7,7 mm Vickers K); İngiliz ağır şeridinde Whirlwind'in ardından 3. basamak
      (`m_radial2`), ülke yolu Blenheim → Beaufighter → Mosquito (`PATH_PARENT`); 2 × Hercules VI (kritik irtifa 4.750 m, `sl` 1,12
      varsayım): deniz seviyesinde 480 km/sa, 4.750 m'de ~530 (belge 536), 5.000 m'ye 8,4 dk (belge 4.570 m'ye 7,8 dk), tavan
      8.080 m (`CEILINGS` 1,92); sürekli dönüş 26,3 sn; 4'e 4 dalaşta Bf 110 C'ye 28–73 (Bf 110 hafif ve burun silahları toplu),
      Ki-45'e 25–27, Whirlwind'e 59–30; dörtlü inişte hasarsız 16/16, tek motorla 7/8 (bir pas geçme kazası); yük 2 × 250 lb ya
      da 8 × RP-3; boş ağırlık, yakıt (~1.800 kg), topu başına 240 mermi ve yuvarlanma varsayım), de Havilland Hornet F.3 (`hornet3`, model `hornet`; airpages'in F Mk.III üç görünüş çiziminden
      (yalnız ölçü, 65,3 px/m; ön görünüşün düşey ölçeği bozuk, yan görünüş esas) ve fotoğraflardan; ince sivri burun, tek parça damla
      kanopi, burun altında dört Hispano; ince Merlin 130/131 kaportaları, iki yanda altışar egzoz, kaportanın ardında kanat üstüne inen
      sivri kaplama, iç kanadın hücum kenarında radyatör ağızları; iç kanat düz, dışı 3° dihedral; ana takım tek amortisörlü, geriye
      nasele toplanır, açıkken bacağın çıktığı yerde iki küçük kapak (`kapakL/R`); göbekler etiketsiz `body` (gövde boyası); ayrıntılı
      44,7 bin, düşük 8,5 bin üçgen (HIRES 1,2; `JetHull` `smooth` sayı da alır: gövde ve nasel tek Chaikin adımı, kanat ve kuyrukta
      ara satırlar yok; 69,5 binden indi); boya High Speed Silver (doku.py `plain`, ahşap gövde `cowl` 3,2 + `wood`, kanat
      `wood_wing`), işaret `ukd`; İngiliz ağır şeridinde 5. basamak (`m_2stage`), ülke yolu Mosquito → Hornet; 2 × Merlin 130/131
      (kritik irtifa 6.700 m, `sl` 0,96, iki kademeli, `wep` 1,1): deniz seviyesinde 617 km/sa, 7.000 m'de 751 (belge 6.700 m'de 760),
      tırmanış 20 m/sn, 5.000 m'ye 4,3 dk, tavan 11.420 m (`CEILINGS` 1,75); sürekli dönüş 23,6 sn; yatış 100°/sn (BAE: "yüksek
      yatış hızı"); 4'e 4 dalaşta Bf 110 C'ye 43–11, P-51D'ye 52–35, Fw 190 D-9'a 53–52, Spitfire XIV'e 15–11, Tempest V'e 10–19,
      P-38J'ye 26–57 (P-38J oyunda çok iyi döner: `clMax` 1,75, Oswald 0,95); dörtlü inişte hasarsız 8/8, tek motorla 8/8; yük iki
      200 galonluk tank, 2 × 1.000 ya da 2 × 500 lb, 8 × RP-3; iç yakıt 432 galon (~1.430 kg), normal kalkış ~7.680 kg ve topu başına
      190 mermi varsayım), Handley Page Halifax B Mk III (`halifax3`, model `halifax`; Emoscopes'un üç görünüş çiziminden (Commons,
      CC BY-SA 2.5; 262 px/m: yan görünüş Mk II Series IA'nın pleksiglas burnu ve D tipi kuyrukları, üst görünüş eski burunlu Mk II;
      açıklık Mk III'ün uzun kanat uçlarıyla 31,6 m'ye tamamlandı) ve fotoğraflardan; düz yanlı derin gövde, kalıplanmış pleksiglas burun
      (B-17'nin konisi gibi tek parça: tepede ve yanda birer çerçeve, tabanda halka, alt yanlarda oval pencere; ucunda Vickers K),
      basamaklı kokpit, gözcü kubbesi, D/F halkası, alçak Boulton Paul A sırt (yuvası halka) ve E kuyruk taretleri (dörder tüfek), H2S
      kubbesi; Hercules XVI kaportaları (egzoz toplama halkası, tepede karbüratör ağzı, dış yanda alev söndürücülü egzoz), iç naseller
      firar kenarının ardına uzar; ana takım çatallı, geriye nasele toplanır, kuyruk tekeri sabit; ayrıntılı 54,5 bin, düşük 9 bin üçgen
      (78 binden: gövde, nasel, hava ağzı ve H2S tek Chaikin adımı, göbek, Vickers yuvası, gözcü kubbesi ve D/F kaportası sade, kanat ve
      kuyrukta doğrusal ara satırlar yok); doku.py `META_FIX` dikey kuyrukları ve naselleri verir (geo_al değişkenle verilen FIN/RUD ve
      COWL satırlarını okuyamaz; yoksa Lancaster boyasının nasel ve kuyruk kuralları işlemez); boya Lancaster'ınki; İngiliz bombardıman
      şeridinde 4. basamak (`m_radial2`), ülke yolunda Blenheim'ın ardından Lancaster'ın yanında (`PATH_PARENT`); 4 × Hercules XVI
      (kritik irtifa 4.115 m, `sl` 1,1): 4.000 m'de 449 km/sa (belge 4.115 m'de 454), yüklü (28 t) deniz seviyesinde 5,3 m/sn, tavan
      ~6.850 m (belge 7.315), yüksüz 5.000 m'ye 13,4 dk (Lancaster 18,9); bölme gövdede 6 hücre (birer 1.000 lb ya da ikişer 500/250 lb),
      kanat köklerinde 6 hücre (birer 500 lb), oyunda 2.000 lb bomba yok; dörtlü inişte hasarsız 8/8, motorsuz 8/8; iç yakıt (Mk II'nin
      1.882 galonu), taret mermileri ve Vickers K'ya 400 mermi varsayım). Ağaç düğümü `tech.ts`'te `...(EARLY ? [...] : [])`
      içinde: ana oyunda ağaçta yoktur (hangar, ansiklopedi sayfası ve pazar ağaca bakar; pazar havuzu `world.ts` `updateMarket`),
      tanımı ve modeli ise her sürümde durur (başsız ölçümler çalışsın). Botlar araştırmaz (`commander.ts` `VEHICLE_PRIORITY`'de
      yok): eklemek bot dengesini değiştirir. Panodaki yeri yılından ve şeridinden, önkoşulu ülke yolundan kendiliğinden gelir.
      - Grafik ayarı: Düşük kalitede düşük ayrıntılı model (kodla boyalı), Orta ve Yüksek'te Blender dokusu ve uzakta seyrek kopya
        kendiliğinden; yeni modelin üçgen sayısı ötekilerin aralığında kalmalı (ayrıntılı 26–44 bin, düşük 4–7 bin;
        `tools/denetim/ucak_bak.mjs` ikisini de yazar). Çizimden fazla satır almak sayıyı ikiye katlar (Ki-43 ilk hâliyle 45 bin /
        10 bin; gövde 32 → 14 kesit, kanat 17 → 11 satırla 28 bin / 6 bin, silüet aynı). Küçük süs parçaları (silindir başları,
        kaporta yarıkları, namlu ağızları) `DETAIL ? [...] : []` ile yalnız ayrıntılı modelde. Üç kalitede oyun içi görüntü:
        `node tools/denetim/ucak_oyun.cjs <port> <uçak> <klasör>` (pistte, havada, uzakta). Hangar: `tools/denetim/hangar_bak.cjs <port> <uçak> <klasör>`;
        pano: `tools/denetim/arastirma_bak.cjs <port> <klasör> arac ac_<uçak>` (düğüm ortalanır ve seçilir).
      - Gövde arması (`markZ`): anten teli gövdenin üstünden geçiyorsa `markY` de ver (yükseklik üstten yoklanır, tel yakalanır ve
        arma üst kenara kayar; Ki-61, Ki-84 ve D3A1'de böyle düzeltildi).
      - Üretim ve araştırma görselleri ağaçtan okur: yeni uçak için `VITE_EDITION=erken node tools/uretim/gorseller.mjs ac-<uçak>`.
        Siluetin kadrajı yalnız görünen parçalardan (gizli iniş farı ışığı sayılınca jetler kartta minicik kalmıştı); üretince ağaçta bak.
      Yeni uçağın dokunduğu yerler: `specs.ts` (tanım, `LENGTHS`, `SPIN_PRONE`, `CEILINGS` + `sim:ceiling`), `specsEn.ts`,
      `stores.ts`, `tech.ts`, `flightModel.ts` (`TAIL_ANGLE`, `gearHeight`), `models.ts` (model, `landingGear`, `SKIN_KINDS`),
      `liveries.ts`, `tools/blender/doku.py` `STYLES`, ansiklopedi makalesi ve `liste.ts`, görseller (ansiklopedi, üretim, kart),
      `tools/sim/bench.ts` (tarihî eşleşme satırı).
  - `ai/`: kol, dalaş, pike, taarruz, bombardıman, taret, pist operasyonları.
    - Uzaktan ateş topu (`GunSpec.standoff`; 50 mm MK 214 A): bombardıman kutusunun en yakın uçağına arkadan, nişancı
      menzili dışından ateş eder, menzile girmeden yana kırıp yeniden arkaya geçer (`combat.ts` `standoffAttack`). Sesi
      seri döngüsü değil, mermi başına tek vuruş (`audio/battle.ts`). Bot bu uçağı araştırmaz (`commander.ts`
      `VEHICLE_PRIORITY`'de yok): eklemek bot dengesini değiştirir.
    - Bot ekonomisi (2026-11-13): ilk 3 maden ikinci üsten önce (4 fazla güçlendirdi); üs yeri 3 denemede bulunamazsa 30 dk üs aranmaz;
      savunma ve yatırım payı tehdide göre (`threat`: son 30 dk vurulduysa savunma ×1,6, 60 dk sakinse savunma ×0,6 ve
      yatırım ×1,3); ağır hasarlı maden varken yeni maden yok; itfaiyenin alanındaki maden, batarya ve radar yola bağlanır
      (`linkToRoads`). 240 dk ölçümünde maden 2 → 4, kazanç +%46, filo 15 → 18.
      Derin maden (2027-01-02): ilk üç ocak sıradan, dördüncüden sonrası derin (`DEEP_AFTER = 3`). Erken kurunca pahalı ocak savunmadan
      ve filodan yiyor: 240 dk × 12 tohumda taraf başına kazanç 337 bin; derin ocak ikinciden sonra −%19, üçüncüden sonra −%6,5;
      dördüncüden sonra aynı (dört saatte dördüncü ocağa varmıyorlar). 480 dk × 10 tohumda kazanç −%1, filo, elenen ve düşürme aynı.
      Araştırma ve çevirme gelince (aynı gün): `eco_deepmine` `TECH_PRIORITY`'de iki kademeli kompresörden sonra; araştırma bitene dek
      sıradan ocak kurarlar, bitince üç ocağı olan bot sıradan ocaklarını tek tek çevirir (`Invest` `deepen`), sonrakileri derin kurar. 240 dk ×
      12 tohumda eski kuralla birebir aynı (dört saatte bu araştırmaya varmıyorlar; daha öne alınca 48 botun 9'u 223. dakikada bitiriyor,
      filo −%3). Araştırması ve parası hazır bot 3 ocağını 4–24. dakikalarda çevirdi.
    - Fabrikası yıkılan bot (2026-12-11, oyuncu bildirimleri #76/#81: "fabrikalarını bombaladım, iki saat sonra bile yenisini kuramadılar";
      `commander.ts` `rebuildFactory`): son fabrikası yıkılan bot parayı yenisine ayırır (`reserve`); o arada konut, üretim, yatırım ve
      savunma harcaması yok, yalnız hava üssü onarılır; devriye ve akınlar sürer. Yenisi üssün fabrika yerine kurulur (`placeBaseFactory`,
      eskisinin yıkıntısı kalkar). Eskiden `nextInvest` yalnız fabrikası hiç olmayan üsse fabrika kuruyordu, bot bir daha uçak üretmiyordu.
      6 tohum × 240 dk, 20. dakikada yıkım (`tools/sim/bot_fabrika`): yeni fabrika 60–67. dk, yıkımdan sonra sipariş 0 → 5–8. Kurban bot
      artık 6/6 eleniyor (eskiden 0/6: uçaksız ama kimse uğraşmadığı için ayakta; yıkımsız kontrolde aynı yuva 3/6).
    - Yıkılan batarya ve radar (2026-12-16, oyuncu bildirimi: "yıkılan bataryanın tam üstüne hemen yenisini kuruyor"; `commander.ts`):
      yenisi `REBUILD_WAIT` (10 dk) sonra, yıkıntıdan en az `RUIN_GAP` (250 m) uzağa. O süre boyunca yıkılan yapı hem sayıda hem koruduğu
      noktada yerinde sayılır (`longGone`; yalnız sayıda beklenince bot sıradaki bataryasını 2 sn sonra boşalan noktaya kuruyordu).
      Yakınında sağlam batarya olan eski yıkıntı kalkar (`clearRuins`), onu hedef alan kol varken bekler. 24 tohum × 240 dk
      (`tools/sim/bot_savunma`): en kısa bekleyiş 75 → 751 sn, üst üste kurulan 4 → 0; ayaktaki batarya
      3,66 → 3,63, filo, kazanç ve elenen gürültü içinde aynı.
    - Büyük akın ve ağır bombardıman (2026-11-25, oyuncu bildirimi: "botlar kalabalık akın yapmıyor, ağır bombardımanı neredeyse hiç kullanmıyor"):
      45. dakikadan sonra küçük baskın yok; 20–30 dakikada bir saldırı uçakları birikir, 8–16 olunca (15 dk sonra en az 5) bütün üslerden
      aynı hedefe kalkar (`launchMass`: bombardıman, pike, taarruz ayrı paket; eskort bütün avcı tiplerinden, 2 avcı üste kalır).
      Asgari filoda bombardıman payı (`bomberWant`, 30. dk 2 → en çok 6); saldırı uçağı açığı önce onunla kapanır, fazla üretimde
      saldırı uçaklarının %40'ı bombardıman. Asgari saldırı uçağı 10 → 14, avcı payı (1,5× + 4 → 1× + 4). 6 tohum × 240 dk
      (`tools/sim/bot_akin`): en büyük akın 3–4 → 8–12 saldırı uçağı (eskortla 15'e kadar), takım başına bombardıman siparişi ~0 → ~8,
      yıkılan yapı (ortanca) ~3 → ~25, elenen taraf 0–1 → 0–2.
    - Bot dengesi (`commander.ts`) en az 240 dakikalık harekâtla denenir; görev kayıpları dönüş dahil ve kaynağına göre ölçülür. Kısa ölçüm iki kez yanılttı.
    - Tırmanış gücüne göre engel (2026-12-03, `nav.ts` `needAlong`, `avoidAround`): arazi takibi (`terrainFollow`) ve intikal/dönüş
      (`routeTo`: `brain.ts` intikal ve `navHome`, taarruz yaklaşması, pike girişi, bombardıman dönüşü) uçağın o anki tırmanış eğimiyle
      (`flightModel.ts` `climbGradient`, %70'i) 7 km'ye dek bakar: her uzaklıkta "zemin − oraya dek tırmanılabilecek" en büyüğü şimdi
      gereken irtifadır. Aşılamayan engelin (kaya sütunu, sütuna 300 m yan payla; dik yamaç) yanından geçilir; 57°'den çok sapan
      dolaşmada engelin üstüne de tırmanılır (yoksa sütunlarla çevrili hedefin çevresinde dönüp duruyordu). Varış noktasının 1,5 km
      ötesi sayılmaz. İniş paterni, bekleme çemberi ve bomba koşusu eski kuralda (`headingWithAlt` `ahead` yok). Alçak kollarda 10'ar
      uçuş × 4 (`tools/sim/harita_alcak`): kendi kazası Kanyonlar 37 → 9 (Ju 87 8 → 0), Anakara 31 → 8; hedefe varan 100/100. Normal
      irtifa ve bot harekâtı aynı, sim ~%4 yavaş. Kalan ara sıra kazalar kasıtlı bırakıldı (kullanıcı: pilot hatası doğallık katar,
      ileride tecrübe ve modifikasyonla azalacak). Not: alçak uçuş oyunda yalnız taarruzda (`planner.ts`); ölçümdeki alçak yatay
      bombardıman ve pike yalnız zor sınav.
    - Kalkış ve inişte gövde (2026-12-26, kullanıcı: "sanki piste vakumlanmışlar ve birden çıkıyorlar gibi aniden açı değiştirip
      kalkıyorlar"): görünen burun, uçuş yolunun eğiminden ayrı tutulur (`ac.tiltDeg`; `ops.ts` `stepTilt`, yalnız görüntü). Kuyruk tekerlekli
      önce kuyruğunu kaldırır; burun S eğrisiyle birkaç saniyede kalkar (`takeoffStyle`: açı ve süre uçağa ve ağırlığa göre), uçak pistten
      süzülerek ayrılır, takım ve flap sonra toplanır. İnişte burun yukarıda yaklaşır, teker koyunca burnunu tutup indirir. Tekerler
      pistteyken burun yalnız `flightModel.ts` `wheelsOffAngle`'a kadar kalkar, `LIFTOFF_ANGLE`'a uçak 4 m yükselene dek ulaşır (2026-12-28,
      kullanıcı: "burunlarını hemen kaldırıyorlar, motor çıkış yerleri yerin altına giriyor": F-100'de egzozla beton arası 17 → 44 cm, F-86'da
      30 → 58; iniş düzleştirmesi de bununla sınırlı). Yeni burun tekerlekli uçakta `takim.mjs --kuyruk` ("42 cm payla") ve oyunun kendi
      kalkışından `govde_acisi <uçaklar> seri=a.json` → `takim.mjs --pay a.json` ile ölç; alçak duran jet `WHEELS_OFF` tablosuna girer. Denetim
      `tools/sim/govde_acisi` (tek adımda en çok 0,3°): 29 türde burun en hızlı ~4°/sn; eskiden tek adımda 7° atlıyor, tekerler 0,6 m sıçrıyordu.
    - Taksi (2026-12-31, kullanıcı isteği: "aciliyeti olmayan görevlerde uçaklar direkt pistin başında spawn olmasın"; `structures/taxi.ts`):
      önleme ve alarm dışındaki her görevde uçak apronun park yerinde belirir, motorunu çalıştırır, taksi yolundan ve pist başının ötesindeki
      çevre yolundan gelir, sırası gelince piste girip kalkar. Emirden ilk kalkış koşusuna ~95 sn (`TAXI_TIME`; 124 türde 98–145 sn);
      planlayıcının süreleri ve botların nöbet devri bunu sayar. Önleme ve alarm kolu eskisi gibi pist başından, sıradakilerin önünden kalkar.
      - Yalnız harekâtta (`world.taxi`: `campaign.ts`, `save.ts`). Ana menü, senaryo ve ölçümlerde kapalı: sonuçları eski kodla bit bit aynı.
      - Yol üssün çizimine göre (`render/structures.ts` `airfieldGrounds`, `APRON_BAYS`, `placeParked`): orada yol ya da park yeri değişirse
        `taxi.ts` de değişir. Denetim `tools/sim/taksi_tur hepsi`: 124 tür × 4 uçak betondan çıkmıyor, en dar yerde iki uçak arası 12,8 m;
        olaylar (iniş trafiği, araya giren alarm, geri çağırma, yıkılan üs, bomba) `tools/sim/taksi_olay`.
      - Sıra `airbase.ts`: `taxiing`, `taxiBays`, `mayEnter` (inen uçak önünden geçince arkasından girilir). Kol geri çağrılır ya da üs düşerse
        `world.cancelTakeoffs` (hepsi kalkmadan geri alınan tekrarlanan görev durur: `standing.ts` `calledOff`). Takside bomba vurabilir, yakıt yakılmaz. Durum düz sayılar: kayda, canlı kopyaya ve `stateHash`'e girer.
      - Çizim: egzoz dumanı, dönen burun tekeri ve dümen (`gearMotion.ts`), gece farlar, yerde rölanti sesi; kışın yol birleşmeleri kürenmiş.
      - Bot dengesi (`tools/sim/bot_taksi`): 240 dk'lık harekâtlarda (78 koşu taksisiz, 30 koşu son hâl; elenen taraf sayısı sabit tutularak) filo, kayıp, maden, akın başarısı, önleme ve eskort aynı.
        Bot devriyesinin süresi taksi kadar uzun (`commander.ts` `maintainCap`): 600 sn'de kalınca eskort %15, önleme %8 azalıyordu.
    - İniş `ops.ts`: her denemenin tarzı `LandingStyle` (yaklaşma uzunluğu, hız, teker koyma, fren), uçak kimliği ve deneme
      sayısından türer; ortak `Math.random` akışına dokunmaz. Pas geçen uçak (`missed`) sırasını bırakır, pistin yanından döner.
      Pas geçme ve iniş tuzakları (2026-11-18; deneme scratchpad `kontrol/pas.ts`, `kontrol/inis.ts`, eski kodla yan yana):
      - Pas geçme dönüşü 30° yatış ve 1,15 g ile; dönüş başlayınca düz tırmanışa dönülmez (A-26 S çizip 100+ m alçalıyordu). Flaplar
        bir kez kalkınca açılmaz (`missFlapsUp`; Lancaster ve He 111 tam gazda hız kaybedip düşüyordu).
      - İniş izni çıksa da uçak ilk yaklaşma noktasının altındaysa önce bekleme paterninde (temiz) tırmanır, yaklaşmada 200 m altında
        kalırsa paterne döner; flap ve takımla ağır uçak tırmanamıyordu. Tutunma hızına yakın uçak paternde burnunu hafif indirir.
      - İniş izni 300 sn'de düşer ama son yaklaşmada ve yerde düşmez (`airbase.ts`); sırasını yaklaşmada kaybeden pas geçer.
      - Motoru duran uçak (`weak`) paternde tırmanmaz, yaklaşma noktası kendi irtifasına göre yakına alınır, flap son yaklaşmada açılır.
      - Düzleştirmede (`flare`) hız tutunma hızının %115'inin altına inince alçalma dikleşir (eğime +0,06'ya dek; 2026-12-06): kanat
        yükü düşük, yavaş uçak (Ki-43-I, tutunma ~100 km/sa) gazı kapalı sığ süzülüşte hızını yitirip pistin üstünde düşüyordu
        (32 inişte 6 → 1 kaza; Sıfır 2/24 → 0/32, Hurricane 1/24 → 0/32; bombardıman ve jet inişleri aynı).
      - Tepenin yanındaki üs (2026-12-28, oyuncu bildirimi #117: P-40 ve P-51 tepenin çevresinde dönüp yakıtı bitene dek inemiyordu):
        ilk yaklaşma noktasının arkasındaki tepe o noktadan yüksekse (`airbase.ts` `hillOver`) ya da bir uçak oraya 4 km'den yakınken
        120 sn'de giremezse (`longFinal`, kayda yazılmaz) uçak pist ekseninde uzaktan düz gelir (`farFinal` uzunluğu, `ops.ts`
        `longApproach`) ve bekleme katları tepenin üstüne kalkar. Üslerin %3–5'i; ötekilerde iniş aynı. Ölçüm `tools/sim/inis_yer`
        (başlangıç yeri havuzunun tamamı): inemeyen 7 → 0, ağır uçaklarla 4 → 0. Küçük kanatlı jet (`wideTurn`, F-104A) yakın paternde
        kalır, ancak kendisi 120 sn'de giremezse uzaktan gelir: uzaktaki dönüşte yüksekliğini tutamayıp yamaca giriyordu.
      - Bekleme çemberinin yarıçapı uçağın hızında 2,2 g ile uçulabilir olmalı (`ops.ts` hold: en az v²/(g·√(n²−1))·1,5). Stil yarıçapı (1,4–2,3 km)
        pervaneli içindi: Canberra, Ar 234 ve Il-28 çemberi tutamayıp alçalmak yerine 11 km'ye tırmanıyor, yakıtı bitene dek dönüyordu
        (2026-11-21, oyuncu bildirimi). Yüksekten dönen jet bombardıman kolu ve 4'lü iniş: eski 0/16'ya yakın, yeni 16/16 (scratchpad `kontrol/inis.ts`, `canberra.ts`).
      - Yatışı sınırlı uçak (bombardıman, `nMax` ≤ 4: 55°) alçalmak isterken dönüşte kaldırmanın dikey payını tutturur, en az 1 G
        (`pilot.ts`); eskiden en az seviyeli dönüş G'sinin üstüne yanal isteği de çekip tırmanıyordu. B-57B paternde 3,5 km'den
        14 km'ye çıkıp inemiyordu (2026-11-22). 13 bombardıman × 12 iniş (`tools/sim/inis`, hasarsız, motor, hepsi): hepsi indi, süre %5–30 kısaldı.
      - Kalkış ve ağır uçağın dönüşü (2026-12-14; görev denemesinde bulundu, canlıda da vardı): ilk tırmanış (`ops.ts` `climbout`) sabit
        %20 eğimle değil, hızı koruyan eğimle (`pilot.ts` `speedHoldGrad`: sürdürülebilen eğim, 1,25 Vs'nin üstündeki her m/sn için +0,01;
        en çok %20, en az sürdürülebilenin üçte biri); arazi korumasının alçak tabanı da yavaşken bununla sınırlı. Yüklü bombardıman
        (tam depo, varsayılan yük) tutunma hızına düşüp 30–100 m'de asılı kalıyor, yere iniyordu. Sert arazi kaçışı eskisi gibi (kısa
        tırmanış için hız harcamak doğru; sınırlayınca Kanyonlar'da alçak Ju 87 çakılıyordu). Yatışı sınırlı ağır uçak sürdüremeyeceği
        yatışa girmez (seviyeli dönüş G'si kaldırma sınırının %90'ı, en az 15°) ve dönüşte istenen dikey yolu tutar (o anki yatışa göre
        çeker, yat → çek payı yok): toplanma çemberinde 55° yatıp 65 m alçalan, intikal başında yatmadan 1,8 G çekip tutunma hızının
        altına düşen Pe-8 irtifasını tutuyor. İniş düzeninde (`FlyCommand.circuit`: bekleme, yaklaşma, pas geçme) bu kural yok: patern
        eski dönüşe göre kurulu; kuralla geniş dönen tek motorlu jet (Canberra, Il-28, Ar 234) eksene geç oturup pas geçiyor, tırmanamayıp
        düşüyordu. Ölçüm (`tools/sim/kalkis`; eski kodla yan yana scratchpad `gorev/`): tam depoda düşen bombardıman 28 → 0 (yedi tür
        4/4), havadaki en düşük hız 0,88 → 1,14 Vs, 1.000 m'ye bombardıman ~28 sn, pike ~60 sn erken, avcı aynı; derlenmiş oyunda
        (tarayıcı, `gorev/bomba_kalkis_tarayici.cjs`: He 111, B-17, Lancaster, Pe-8 ×4) düşen 16 → 0; alçak sınav (Kanyonlar, 240'ar uçak)
        He 111 kazası 25 → 12, B-17 27 → 6, Ju 87 aynı; iniş bataryası (840 uçak) ve tek motorlu iniş (18 tür × 32) birebir aynı,
        bombardıman dönüşü aynı (Lancaster yeniden tırmanma 4 → 0), koşu isabeti aynı; tohumlu avcı karnesi 192 koşunun 152'si birebir
        aynı, toplam aynı. 240 dk bot harekâtında (16 koşu) bombardıman kazası 4 → 0, yıkılan yapı ort. 28 → 33, üssü kalan taraf
        2,9 → 2,7: bombardımanlar artık görevlerini yapıyor.
      - Bombardıman dönüşü (2026-11-24, oyuncu bildirimi: "pistin arkasında dönüp alçalıyor, sonra yeniden tırmanıyor"): bombardıman
        en çok ~7° ile alçalır (`nav.ts` `headingWithAlt`; 18° ile dalan Lancaster bekleme irtifasının 850 m altına taşıyordu), üsse
        dönerken erkenden alçalıp bekleme yığınının üstüne varır (`brain.ts` `navHome`). İniş izninin 300 sn'si, izin anında ilk
        yaklaşma noktasının üstündeki her 8 m için 1 sn uzar (`airbase.ts`): yüksekten alçalan lider iznini kaybedip sıranın sonuna
        düşüyor, katına yeniden tırmanıyordu. `tools/sim/bombaci_donus`: yeniden tırmanma (Lancaster, Canberra, B-17 kolları) 8/12/1 → 0;
        yüksekten ve yakından dönen kolun inişi 2–4 dk uzadı (9° denendi, taşma geri geldi). Avcı inişleri aynı.
        Dönüş irtifası (2026-12-04, oyuncu bildirimi #54): bombardıman görev irtifasında (en çok o anki irtifasında) kalır, yalnız
        üsse yaklaşırken süzülür; eskiden hedefin üstünde 3.500 m'ye inip düşman uçaksavarına giriyordu. B-17 6 km'den 90 km: 60 km'de
        3.432 → 5.930 m, 20 km'den sonrası aynı; `bombaci_donus` inişleri aynı (Lancaster yeniden tırmanma 6 → 1).
      - Jet bombardıman paterni (2026-12-27; B-66B ile bulundu, Tu-14 ve B-57B'de de vardı): ilk yaklaşma noktasına piste ters yönden gelen
        geniş dönen uçak son yaklaşmada toparlayamayıp pas geçiyordu. Artık önce pistten uzaklaşan bir bacak uçar (`LandingStyle.outbound`),
        sonra döner: 28 yön × 6 tür, 672 iniş (`tools/sim/inis_yon`), pas geçme 17 → 0. Paternde yatarken istenen alçalma eğimini tutar
        (`pilot.ts` `cmd.circuit`): B-66B 19° dalıp bekleme katının altına taşıyor, geri tırmanıyordu; şimdi 7°, yeniden tırmanma 52 → ~2.
        25 bombardıman türü hasarsız 300/300, bir motoru duran 300'de 276 (eskisi gibi).
      - Kısa pist (2026-12-27, `ops.ts` `SHORT_FIELD`, ölçüm `tools/sim/kalkis_boyu`): tam depo ve en ağır yükle pisti yetmeyen uçak artık
        pistin son ~40 m'sinde ayrılır. Eskiden pist bitince tarlada koşmaya devam ediyordu (B-29 438 m, Ar 234 B 184 m, Lancaster 174 m).
      - Kalkış flabı (2026-12-27, `AircraftSpec.takeoffCl`, bugün yalnız F-104A): ayrılma hızı temiz kanattan (1,15 Vs) değil flaplı kanattan;
        435 → 352 km/sa (belgelenen). Uçak temiz hıza gelene dek flabı açık uçar (`climbout`), art yakıcı kesilmez. Öbür jetlerin hızı
        temiz kanatla da gerçeğine yakın (F-100D 344, F8U-2 303, B-66B 323 km/sa).
      - Küçük kanatlı hızlı jet (`AircraftSpec.wideTurn`: boş ağırlık kanat m²'si başına 300 kg'ı aşan avcı; bugün yalnız F-104A): paternde
        kaldırma sınırının %88'inden sert dönmez, uzaklaşan bacağı uçar. Önce 70° yatıp dönüş başına ~300 m kaybediyor, yaklaşmaya durmadan
        baştan başlıyordu. 28 yönden 112 iniş: pas geçme ve kaza 0.
      Sonuç: zorla pas geçirilen 14 türün neredeyse hepsi iniyor (Lancaster 0/6 → 6/6); tek motorlu He 111 ve B-25, hasarlı Ju 88 0/6 → 6/6.
    - Avcı hedef dağıtımı (2026-11-18, `flightGroup.ts` `assignTargets`), sırayla:
      1. Oyuncunun emri (`brain.order`).
      2. Bağlılık: saldırı evresindeki avcı 2,5 km'den (`COMMIT_RANGE`) yakın hedefini tutar; atış mesafesindeki (700 m içi)
         hedef hiç bırakılmaz. Eskiden her saniye baştan seçiliyor, 225–600 m'de bile bırakılıyordu. Geçişten sonra
         uzaklaşan ya da tırmanan dal-vur avcısı bağlı değildir (sıradaki dalışı için serbestçe seçer).
      3. Puan: uzaklık önceliklerle orantılı kısalır (bombardıman, görev hedefi, dosta saldıran); sabit metre indirimi
         uzaktakini yanı başındakinin önüne geçiriyordu.

      Kovalanan düşman devriye ya da eskort bölgesinden çıksa da aday kalır. Ölçüm: scratchpad `gorev/hedef.ts` (eski kod
      worktree'si `taban_gorev`); kanat adamının lidere saldıranı kovalaması (kapak doktrini) hedef değişiminin çoğudur,
      hata değildir.
    - Oyuncu emri: seçili avcının panelinde "Hedef ver" (`game.beginAirOrder`, etkileşim `pickAir`, sonra düşmana dokunuş
      `orderTarget`); "Emri kaldır". Hedef düşünce, kol dönüşe geçince, uçak kopunca ya da mühimmat bitince kalkar. Kayda
      yazılmaz. İşlem düğmeleri bilgi panelinde durum satırının hemen altında (telefonda kaydırmadan erişilir).
      Kapak doktrinindeki kanat adamı da emre uyar (2026-12-04; eskiden emir yok sayılıyor, lideri korumaya devam ediyordu).
      Kanat adamını emirsiz serbest bırakmak iki biçimde denendi, ikisi de dal-vur avcılarının karnesini 8–13 puan düşürdü
      (aralıkta 11 → 9 eşleşme, `sim:bench` 192 koşu); kapak doktrini kaldı.
      Dönüşteki avcı kolu da (2026-12-12, oyuncu bildirimi #89): "Hedef ver" panelde ve Aktif görevler'de, bütün kolu dönüşten çevirir
      (`game.returnOrder`, `world.redirectFlight`, `FlightGroup.beginIntercept`: plan bulunduğu yerden önlemeye döner, biten görevin ödülü
      o an verilir). Uçak başına yakıt (gidiş, 75 sn dövüş, dönüş, `GUIDED_RESERVE` 150 sn) ve mermi denetlenir: yetmeyen kopup iner;
      hiçbiri gidemiyorsa düğme soluk, dokununca neden (`redirectBlock`). Çevrilen kol (`guided`): hedefi dost kolların gördüğü yerden de
      izler, kovalaması üsten ölçülür (en az 30 km ya da hedefin uzaklığı, + 10 km), geriye dönerken irtifasını korur (split-S ile 2,5 km
      kaybediyordu), işi bitince dövüşe yeniden takılmaz. Emir verilmeyen kollar birebir aynı (tohumlu `sim:bench` ve 120 dk bot harekâtı).
      `tools/sim/donus_emri`: 4 Bf 109 G – 4 P-51D dövüşüne 25 km'den dönen 4 Bf 109 G: düşman kaybı 1,4 → 3,6, dövüşen kolun kaybı
      1,9 → 0,5, yakıtı biten yok. Planlayıcının en az yakıtıyla 30 km'de turunu bitiren Hurricane kolundan 30 km'deki hedefe hiçbiri
      ya da yarısı gidebilir; kalkışta %10 fazla yakıtla hepsi 50 km'ye gidebilir.
    - Saldırı koluna yeni hedef (2026-12-11, oyuncu bildirimi #68: "ilk uçaklar hedefi yıkınca kalanlar başka hedefe saldırabilsin"):
      yatay bombardıman, pike ve taarruz kolunun bilgi panelinde ve Aktif görevler'de "Hedef değiştir" (`game.beginStrikeOrder`, etkileşim
      `pickStrike`, sonra düşman yapısına dokunuş; `world.canRetargetStrike`, `retargetStrike`, `applyRetarget`). Kol bulunduğu yerden yeni
      yaklaşma noktasına intikal eder (planın ara noktaları düşer, paketten ayrılır, eskortu onu korumayı sürdürür), mühimmatı kalanlar
      saldırıya baştan girer, bitenler sırayı tutmaz; görev sonucu yeni hedefe göre. Yatay bombardımanda bombalar bırakılınca düğme yok.
      Dalıştaki uçak varsa emir bekler (`FlightGroup.retargetTo`, `midPass`): öbürleri toplanma noktasında bekler, bırakma irtifasının 1,6
      katından yüksekteki pike pilotu bombasını bırakmadan çıkar (`strike.ts`), taarruzda pop-up kesilir (`attack.ts`). Kayda yazılmaz.
      `tools/sim/hedef_degistir` (4 uçak, uçaksavarsız; intikalde, hedef bölgesinde, dalışta, ilk hedef yıkılınca): yeni hedefe Il-2 %93–96,
      P-47D %100, F-84G %80, Pe-2 %82, Ju 87 %40–50, He 111 %37–43 hasar; kayıp 0; emirsiz görev birebir aynı. Hedef ilk bombayla yıkılırsa
      pike kolunun ikinci çifti zaten alçakta, bombasını yıkıntıya bırakır (çiftler 7 sn arayla dalıyor).
    - Pilot alışkanlıkları (`habit.ts`, uçak kimliğinden; ortak `Math.random`'a dokunmaz): formasyon istasyonu yavaşça
      salınır (savaş kutusunda az), kanat adamı liderin dönüşüne kendi gecikmesiyle uyar (`brain.follow`, `holdFormation`
      `fwd`), çatışmanın başında kendi tepki süresiyle formasyondan kopar (`engageAt`; dövüşün içindeki hedef
      değişiminde beklemez). Taarruzda elemanlar farklı yönlerden girer
      (`attackYawOf`, `holdPoint` `yaw`), çift hâlinde ve düzensiz aralıkla (`mayStartAttack`). Il-2 taarruzunda uçaksavar
      kaybı 1,9 → 1,2, verilen hasar aynı; 240 dk bot ölçümünde denge değişmedi.
    - Avcı karnesi (`sim:bench`, 4'e 4) çok gürültülü: aynı kodda 24 koşuluk parçalar ±10 puan oynar. Değişiklik
      kararı için en az ~200 koşu (ör. 8 süreç × 24) ve eski kodla aynı anda; 16–96 koşu iki kez yanılttı (2026-11-18).
    - Jet ve ağır savunmalı bombardıman kutusu (`combat.ts` `slashTarget`): taretleri ateş eden B-17 jet için "savunmasız"
      sayılmaz, jet dalıp geçme saldırısını kutunun 3,2 km arkasından başlatır. Eskiden 1,5 km'de, arka uçakların
      nişancı menzilinde dönüp ateş edemeden ağır hasar alıyordu: 4 Me 262 / 9 B-17'de düşen B-17 0,83 → 3,2, mermi
      19 → 46 (jet kaybı ~2,5 aynı). Ölçüm scratchpad `gorev/jet.ts`.
      2026-11-21'den beri jet her savunmalı bombardıman uçağına dalıp geçer (`jetSlashes`; eskiden yalnız saniyede ≥60 mermi
      atan kutuya): He 111'in arkasında yavaşlayıp kuyruk nişancısının önünde oturuyordu. 4 Me 262 / 6 He 111: düşen 4,3 → 5,8,
      ağır hasar alan jet 1,6 → 0,1 (`tools/sim/jet_bombaci`).
    - İki jet (`combat.ts` `tacticVs`, 2026-11-21): belirgin hız (%8) ya da tırmanış (%25) üstünlüğü yoksa dönüş savaşı;
      denk iki jet ikisi de dal-vur yapınca çatışma ayrılmalarla geçiyordu (koşuların yarısı düşürmesiz; teşhis
      `tools/sim/jet_dalas`: evre, uzaklık ve arkada geçen süre). Rakibi hem belirgin hızlı hem en az onun kadar iyi dönen
      jet dönüşe girmez (F-80, MiG-15'e karşı). F-86–MiG-15 koşu başına düşürme 0,79 → 1,62 (168 koşu). İki tarafı da
      dönüşe sokmak düşürmeyi üçe katlıyor ama F-86 ve MiG–F-80 karnesini aralık dışına itiyordu. Jet ile pervaneli
      arasında dal-vur aynen.
    - Oyuncu bildirimi düzeltmeleri (2026-11-21):
      - Kol dönüşü (`flightGroup.ts`): yakıtı azalan uçak koldan ayrılıp tek başına döner, kolun kalanı görevde kalır (eskiden
        bütün kol dönüyordu). Önleme bitince (hedef düştü, yakında başka düşman yok) kol kendi bölgesinde `LOITER_S` (3 dk)
        devriye gezer (`loiter`: görev devriyeye döner). Dönüşün nedeni `rtbReason`'da (panelde) ve oyuncuya kısa bildirim
        (`game.ts` `watchFlights`). Ölçüm `tools/sim/onleme_donus`.
      - Uçaksavardan kaçınma (`aaEvade.ts` `avoidAA`): hedefi ya da bacağın varış noktasını (rota noktası, dönüş üssü; `dest`)
        menziline alan batarya dolanılmaz; 240 sn kesintisiz dolanan uçak 180 sn doğrudan gider (`aaAvoidSince`,
        `aaPressUntil`). Hedefi 5–8 km öteden ağır toplar koruyan Ju 87 ve Il-2 kolları menzilin kenarında 25 dk daire
        çiziyordu (0/3 → 3/3 vurdu; `tools/sim/ucaksavar_daire <koşu> <uçak> <görev>`).
        Dolanma sayacı kısa serbest anlarda sıfırlanmaz (60 sn serbest kalınca sıfırlanır; 2026-11-24): sıkı halkada dönerken
        bataryalar bir an arkada kalıp sayacı sıfırlıyordu. Hedefe son yaklaşmada (taarruz, pike) sınır 60 sn (`AVOID_FINAL`; evre
        320 sn'de biter). Üssü saran 12 bataryalık halkada Il-2 0/3 → 3/3 (`tools/sim/ucaksavar_halka`). Süre dolan kolun dönüş
        nedeni "süre aşıldı".
        Yatay bombardımanın koşu çizgisini (IP → hedef) menziline alan batarya da dolanılmaz (2026-12-11, oyuncu bildirimi: "hedefe
        yaklaşınca savruluyor, yeniden konumlanıyor"; `avoidAA` `runFrom`): hedefi uçaksavar halkasıyla korunan kol IP'ye gelirken
        40–60° sapıyor, IP'de koşuya 60–90° kırarak dönüyordu. `tools/sim/yatay_bukum` (halka, 3 uçak × 2 tohum × 6 koşu): IP'ye
        gelirken sapma B-17 52° → 0°, Lancaster 43° → 22°, koşuda 86° → 5°, 38° → 4°; isabet ve hasar aynı, kayıp 2 → 5 / 216.
      - Geri çağırma (2026-11-24, `flightGroup.ts` `assignTargets`, `brain.ts`): oyuncunun "Üsse dön" emriyle (`stats.recalled`)
        dönen avcı kolu kimseyi hedef almaz, saldırana karşı yalnız savunma manevrası yapar. Eskiden kendisine saldıran düşman
        aday kalıyordu; dövüşen iki kol birbirini tehdit sayıp dövüşü bitirmiyordu. Kapak doktrinindeki kanat adamı liderin
        hedefini geri çağrılınca sürdürmez. Spitfire IX / P-51D 4'e 4: emirden sonra dövüş 300 → 0 sn, üsten
        uzaklaşma +29 → +0,1 km, emirden sonra kayıp 0 (`tools/sim/geri_cagir`). Normal dalaş değişmedi (`sim:bench` üç tohumla,
        eski kodla birebir aynı).
      - Oyuncunun alarm kolu (2026-12-08, oyuncu bildirimi #71: "avcıları düşman üssüne yolluyor"; `commander.ts` `alertScramble`):
        tehdit uzaklığı alarmı açık üssün kendisinden ölçülür (eskiden herhangi bir yapımızdan: cephedeki radar düşman üssünün
        üstündeki uçağı tehdit sayıyordu); düşman hava üssünün 12 km içindeki temasa, üssümüze 25 km'den yakın değilse kalkılmaz;
        bombardımana erken kalkış payı en çok 15 km. Kovalama sınırı kalkılan üsten (`FlightGroup.leashFrom`): yarıçap + 10 km,
        çatışmadaysa +10 km. Botların alarmı aynı. `tools/sim/alarm_kolu`: düşman üssünün üstündeki kollara eski 2–3 kalkış (biri
        düşman üssüne dek uçtu) → 0; üsse gelen Ju 87'ye kalkış sürüyor.
      - Jetin yer hedefine saldırısı (2026-11-25, oyuncu bildirimi: "jetler yapılara çok isabetsiz"; `tools/sim/jet_yer [koşu] [uçak]
        [attack|diveBomb] [bomba|roket|yok]`): taarruz mesafeleri (pop-up, dalış, bırakma, ateş penceresi, çekiliş) pervaneli
        hızına göreydi; jette `k = vMax/190` (en çok 1,7) ile büyür, pervanelide 1 (değişmez). Jet dalışa yatarak girer
        (`FlyCommand.rollIn`: alçakta sırtüstü sınırı tam split-S payını değil 400 m'yi ister; split-S payı jette ~3 km çıkıyor,
        80° yatışta burun inmiyordu) ve gazı keser. Pike bombardımanında pike freni olmayan jet frenli dalış varsayımıyla uçmaz,
        burun hedefe gelince düzelir (`rollOut`). Taarruz (madene 2 bomba, 10 koşu): F-84G, F-80C, F-86F, Vampire 0–%15 → 10/10
        yıkım, MiG-15 %86, Me 262 %41; bomba hedefe 2–4 km'den 10–120 m'ye. Pike: F-84G %0 → %89, F-80C kazası 4 → 0; kalan jetler
        dalışta Vne'yi aşıp pilotun hız korumasıyla çekiliyor (hava freni simde yok). Dalaş değişmedi (`sim:bench` tohumlu, aynı).
  - `structures/`: üs, uçaksavar, radar, fabrika, şehir yapıları.
    - Zemin: yerleşim, inşaat ve kayıt yükleme aynı işlevle düzleştirir (`structure.ts` `flattenStructure`). Düzleşen
      alan yapının çizilen bütün parçalarını kapsar; hava üssünde yerel x −720…+232, z ±1360 (tel örgü dahil). Tabana
      değen her ızgara hücresi tam düzdür (`terrain.ts` `flattenFootprint`, bir hücre köşegeni taşar), yoksa yapı havada
      kalır. Kalan farkı çizimde `render/ground.ts` kapatır.
    - Su sınırı (2026-12-16, oyuncu bildirimi: "su kısıtlaması karanın çok içine giriyor"): yapı ve yolda `world.ts` `BUILD_WET` (−0,25 m),
      suyun ekranda göründüğü kotun ortalaması (boyalı zeminde kıyı çizgisi ±1 m oynar). Eskiden 2 m'ydi: 200 km'lik Anakara'da kuru
      görünen 169 km² yasaktı, şimdi 14. Başlangıç yerleri ve senaryolar 2 m ile bakmaya devam eder (`footprintStats` `wet`): yer havuzu aynı.
    - Kasaba (2026-11-12): harekâtta her taraf bir belediye binasıyla (`townhall`, 5.500 kr, gelirsiz) başlar; önünden ana
      cadde çıkar. Evler ancak kendi yolunun yanına kurulur (`world.roadRules`, yalnız harekâtta; `structure.ts`
      `ROAD_KINDS`). Yollar `sim/roads.ts` (düz parçalar, `world.roads`; `checkRoad` / `placeRoad`, metre başına
      `ROAD_COST`): her parça mevcut bir yoldan başlar, araziyi düzleştirmez, yıkılmaz. Botlar evleri `findLot` ile
      yola dizer, arsa bitince `growRoads` ile sokak açar (yol boyunca her 100 m'de bir kavşak yeri boş kalır). Yolsuz
      eski kayıt yüklenince her tarafa bedava belediye verilir (`save.ts`, `campaign.ts` `foundTown`).
    - Oyuncu isteğiyle (2026-11-20):
      - Yol kaldırma: İnşa → Şehir → Yol kartında "Kaldır" (`game.beginRoad(true)`, `world.roadRemoval` / `removeRoad`). Belediyenin
        ana caddesi kalkmaz, bedelin yarısı döner, yanındaki evler yerinde kalır.
      - Taşıma ve döndürme: belediye dışındaki şehir binaları (`structure.ts` `MOVABLE_KINDS`), panelde "Taşı / döndür"
        (`game.beginMove`, `world.checkMove` / `moveStructure`). Bedel kuruluşun beşte biri; durum aynen kalır. Taşırken R
        tam tur döner. Görünüm yer ya da yön değişince yeniden kurulur (`render/structures.ts` `placeKeyOf`).
    - Yıkım (2026-11-23, `world.demolishStructure`, panelde iki dokunuşla "Yık" / "Yıkıntıyı kaldır"): hava üssü, fabrika ve
      belediye dışındaki kendi yapısı (bu üçü yalnız yıkıntıyken, 2026-12-28, #112) listeden çıkar, yeri boşalır; sağlamsa bedelin dörtte biri (inşaat ve sağlamlık oranıyla)
      döner (`demolishRefund`). Yıkık üsten havadaki uçakların hangar kaydı en yakın öteki üsse geçer (`clearBase`; yoksa kayıtta
      kaybolurlar), hangardakiler yıkıntıyla gider (düğme sayısını söyler). Deneme `tools/sim/yikinti`. Yıkılan üs çöker, ışıkları söner,
      pisti çukurlarla dolar (`render/structures.ts` `ruinCraters`); ayaktaki yapı en az %1 yazar (`dom.ts` `hpPct`; #116). Kimlikle tutulan bağlar yapıyı bulamayınca bırakır; görünüm, halka ve etiketi `syncStructures` temizler.
      Yeni kurulan ya da taşınan yapının tabanına giren yıkıntılar kendiliğinden kalkar (2026-12-16, `world.clearRuinsUnder`,
      `structure.ts` `footprintsOverlap`): yıkıntıyı vuran kolun görev sonucu önce yazılır, ona giden düşman kolu yeni yapıyı hedef alır.
    - Fabrika teslim üssü (2026-11-20, `factory.ts` `deliverTo`, kayda yazılır): üretim penceresinde fabrika başına seçilir
      (birden çok üs varken). Seçilmemişse bağlı olduğu üs, o da yoksa en yakın üs; hangar doluysa en yakın boş üs. Üst
      çubuktaki Üretim seçili fabrikayı ya da seçili üssün fabrikasını açar (`modals.ts` `toggleFactory`).
    - Bakım personeli (2026-11-13): her uçak 1 kişi (`economy.ts` `MAINT_CREW`). Hangarda, havada ve fabrika bandındaki
      uçaklar `world.maintOf` ile her seferinde sayılır, `crewFree`'den düşer; sipariş (`orderAircraft`, nedeni `orderBlock`)
      ve pazar alımı boşta kişi ister. Harekât her tarafa 4 evle başlar (16 kişi: 6 bakımcı + 8 uçuş + 2 boş). Bütün
      kalkışlar `launchPackage`'dan geçer, mürettebat orada ayrılır.
      - Kuraldan önceki kayıt (`maintRule` yok) açılınca her tarafa eksik konut bedava kurulur (`campaign.ts`
        `maintHousing`; sokak da bedava uzar): eksik, bakımcılardan eski fazlayla (konut − itfaiye − bütün uçuş
        mürettebatı) karşılanamayan kısım; böylece eskiden kalkan her uçak yine kalkar. Ad sayaçları yüklendikten sonra
        kurulur. Yer bulunamazsa son çare o kadar uçak `noMaint`. Oyuncuya bir kez bildirim (`game.ts` `showMaintGift`).
      - Testler: scratchpad `sehir/test/bakim_test.ts` (59 deneme), tarayıcı `eski_kayit_tel.mjs`, `uretim_tel.mjs`.
    - İtfaiye merkezi (2026-11-12, `structures/fireStation.ts`): yolun yanına kurulur, kadrosu evlerden gelir
      (`personnel.staff`, `crewFree` düşer: kuruluşta 4, seviye başına +2; üç seviye). Alanındaki hasarlı ev, apartman ve
      belediyeye ekip yollardan araçla gider (`roads.ts` `roadPath`; ekip büyüklüğü `FIRE_CREW`, büyük binalar önce),
      elle onarımın yarı fiyatına onarır (`FIRE_COST_RATE`, `world.chargeRepair`; para yetmezse ekip bekler). İtfaiyenin baktığı binada elle onarım açılmaz (`world.fireCovers`); maden, üs, fabrika, radar ve
      batarya yalnız oyuncu onları yola bağladıysa (`roadLinked`: kendi yolu tabanına 17,5 m yaklaşıyor) ve alandaysa itfaiyece onarılır (`fireCrewFor`), yoksa eskisi gibi elle. Ekip yalnız merkezle aynı yol kümesindeki yapılara gider (`stationReaches`, `world.roadComponent`; ikinci belediyenin bağlantısız sokaklarına gitmez). Evler yıkılıp nüfus kadroyu karşılamazsa ekip o oranda küçülür (`world.staffRatio`). İtfaiye üstlenince elle onarım kapanır. Uç durum testleri: scratchpad `sehir/test/itfaiye_test.ts` (38 deneme). Botlar kasaba 6 eve ulaşınca bir merkez kurar, 12 ve 20 evde yükseltir (`commander.ts` `FIRE_HOMES`, `upgradeFire`; araştırma para beklerken yükseltmez). Seviye atlayınca model değişir (`cityModels.ts`
      `firestation`, görünüm yeniden kurulur); araçlar `render/fireVehicles.ts`.
    - Dükkânlar (2026-12-17, kullanıcı ve oyuncu isteği; `economy.ts` `SHOPS`): bakkal (`cornershop`, 20×20 m, 1.200 kr, 20 kr/dk) ve mağaza
      (`store`, 25×25 m, 4.200 kr, 60 kr/dk) yolun yanına kurulur, personel istemez. Menzilindeki (150 / 300 m) her bitmiş ev kazancı %5 / %3
      artırır, apartman 3 ev sayılır, en çok %50 (`SHOP_CAP`). Ev aynı türden yalnız en yakın dükkâna sayılır (`world.shopTrade`): yan yana
      dizilen dükkânlar aynı evden kazanmaz. Geri ödeme evsiz 60–70, çevresi doluyken 40–47 dk (ev 45–55). Müşteri saniyede bir sayılır
      (`Structure.trade`, kayda yazılmaz). Yerleştirirken şeritte o yerin kazancı, haritada müşteri evlerin payı (`ui/placing.ts`). Botlar 10 evde bir bakkal, 24
      evde bir mağaza kurar (`buildShops`). Modeller `cityModels.ts` `cornerShop` (üç biçim), `departmentStore` (iki biçim), ~3.300–4.500
      üçgen; tabela yazısı `lettering` (harfler `GLYPH`'te). Deneme `tools/sim/dukkan`.
    - Derin maden ocağı (2027-01-02, kullanıcı isteği; tür `deepmine`, yalnız erken erişimde): daha derine iner, verimli damara daha sık
      rastlar, aynı damardan biraz daha çok kazandırır. 18.000 kr (sıradan 11.000), inşaat 240 sn (150), sağlık 1.200 (900), taban
      160×124 m. Verim `economy.ts` `deepRichness`: yüzeydeki damarla ondan bağımsız derin damarın iyisi (aynı yerde sıradan ocaktan kötü
      çıkmaz), en az orta (`DEEP_MIN` 0,5; kullanıcı: "orta seviye damardan başlamalı"; eski kayıttaki zayıf derin ocak yüklenince çıkar),
      gelir ×1,2 (`DEEP_MINE_GAIN`). Üç haritada 6.000'er uygun yerde orta %40, verimli %44, zengin %16 (sıradan ocakta %30 zayıf ve altı,
      %34 / %28 / %8); ortalama gelir 436 → 730 kr/dk, geri ödeme ikisinde de ~25 dk. Her ocak sonrakini %30 pahalılaştırır, iki tür
      birlikte sayılır. Madenle ilgili her kural `structure.ts` `isMine` ile sorulur (`kind === 'mine'` yazma). Harekât sıradan ocakla başlar.
      - Araştırma ister (kullanıcı): `eco_deepmine` "Derin kuyu madenciliği", 20 dk, 9.400 kr, önkoşulsuz; her ülkenin Mühendislik
        panosunun 3. aşamasında, "Maden" sırasında. Kilitli inşa kartı ve ocağın paneli doğrudan o araştırmayı açar (`modals.openTech`).
      - Sıfırdan kurulur ya da çalışan ocak panelinden çevrilir (kullanıcı: "ya sıfırdan kuruyoruz ya da … seviye atlatıyoruz"):
        `world.startDeepen`, bedel iki ocağın fiyat farkı (7.000 kr, öteki her ocak için +%30), 3 dk (`DEEPEN_TIME`), ocak o sırada çalışır.
        Bitince aynı yapı derin ocak olur (`Structure.turnInto`: kimlik, kazanç ve can oranı kalır; görünüm, halka ve etiket yenilenir).
        Yeri `deepenPlace`: yanındaki yoldan ve bitişik yapıdan en çok 12 m öteye kayar; yine sığmazsa nedeni yazılır. Yoldan kaymadan
        büyüyünce binalar yolun üstüne oturuyordu.
      Botlar: yukarıda "Bot ekonomisi". Deneme `tools/sim/derin_maden` (damar, kural, cevir, itfaiye).
    - Para kalemleri: `world.pay` / `earn` kalem alır (`economy.ts` `MoneyCat`), toplamlar `Team.flow`'da; belediye
      ekranı (`ui/town.ts`) bunları gösterir. Belediye ekranında personel dökümü de var (uçuşta, bakımda, itfaiyede, boşta, yerine gelen). Yeni ödeme ya da gelir eklerken kalemini ver.
    - `airDefense.ts`: silahlar gerçek sistemlerdir (kaynaklar dosyanın başında). Silah kimlikleri (`mg`, `aa88`…) kayıtlara yazılır, değişmez.
      15 top (2026-11-18'de M45 `mg4`, 61-K `aa61k`, 52-K `aa85`, QF 3,7 inç `aa94`, 10,5 cm Flak 38 `aa105` eklendi; kaynaklar ve
      tahmin edilen değerler tanımlarının üstünde). Kaynakların ayrıştığı değer (52-K atış hızı) pratik hızdan seçildi.
      Botların bataryaları iki grupta (`commander.ts` `BOT_GUNS`; sınıf bataryanın takımdaki sırasından, her üçünden biri ağır; üçlüler A ve B arasında değişir, bot hangisiyle başlar rastgele; eskiden genel kimlikten seçiliyordu, kimi botta ağır batarya hiç olmuyordu): A eski toplar, B yeni beşi; B kendi topu
      açılana dek aradaki topu atlar (botlar benzer güçteki topa çevirmekle para harcamasın). 52-K 8,8 cm ile aynı önkoşulda, bot
      onu önce araştırır. 240 dk ölçümünde denge değişmedi; 4 saatte botlar 52-K, M45 ve 3,7 inçi takıyor, gerisi daha uzun oyunda.
      Savunma araştırma sırası bot başına (2026-11-18, `defenseOrder`): ağır top (52-K ya da 8,8 cm) sırada 4.–7. (eskiden hep 7.), yarısında
      radardan önce; öteki işler ±1 sıra kayar. Ana üssün yerinden tohumlanır (her harekâtta farklı, kayıtta aynı). 18 botluk ölçümde ağır top
      14 botta takılı (eskiden 12'de 8), ilk takılış 152–239. dk; kazanç ve filo aynı.
      - Boya (`structures.ts` `GUN_PAINT`): ordusunun belgeli rengi: Alman koyu gri (RAL 7021), Flak 41 kum sarısı (RAL 7028), ABD
        ve Bofors zeytin yeşili, Sovyet 4BO yeşil, 3,7 inç Khaki Green No. 3, Oerlikon gemi grisi. Ayrıntılar yalnız gerçekte
        olanlar: halka nişangâhlar, kalkanlar, veri alıcı kadranları, M2'nin su kabı, mevzide hazır mermi (pirinç kovan; mermi
        boyası belirsiz olduğu için koyu çelik). Top başına 600–1.750 üçgen.
      Yenileme planı `docs/PLAN.md` "Hava savunması yenileniyor".
    - **Araçlı uçaksavarlar** (2026-12-23, dal `arac`; erken erişimde canlı, ana oyunda yok): 29 araç (ABD M13, M16, M19A1, M42, M163;
      Almanya Flakpanzer I, Sd.Kfz. 6/2, Sd.Kfz. 251/21, Wirbelwind, Ostwind II, Kugelblitz; SSCB GAZ-MM 72-K, BTR-152A, BTR-152D, BTR-ZD,
      ZSU-57-2, ZSU-23-4M2; 2026-12-25'ten beri İngiltere Light AA Mk I, Staghound AA, Crusader AA Mk I ve Mk II, Skink, Falcon; Japonya Type 94,
      So-Ki, SUB I-2 ve JGSDF'nin M16, M19A1, M42'si). Silah tablosunda `vehicle` (taşıyıcı, yürüyen takım, zırh 0/1/2, ağırlık, boyutlar) ve `radar` (kendi radarı:
      M163, ZSU-23-4; görüşsüz bulur, hata payı radarlı gibi). Bataryanın yuvasına top gibi girer, gezmez:
      - Ön yüzü bataryanın ortasına döner (`AASite.hullYaw`), çizimde de (`structures.ts` `syncAA`: araç `atan2(-ox, -oz)` döner, taret
        `π − yaw − bu`). Yuvarlak çukur yerine üç yanı toprak set (`vehicleBerm`, önü ortaya açık).
      - Ölü bölge (`aaVehicleGeo.ts`, `tools/blender/arac_veri.mjs` Blender çıktısından üretir: `<araç>_bilgi.json` + `arac_olu.py`
        çıktısı `olu.log`; varsa ateş hattı `ates.txt`: mermi yolu kabine, kalkık panele ya da motor güvertesine çarpıyorsa, her yönde
        ikisinin büyüğü; `tools/blender/arac_ates.py` namlu ağızlarından gövdeye ışın atarak üretir): namlu kabinin ve gövdenin üstünden ancak `vehicleFloor(az)`'ın üstünde geçer; hedef oradaysa ateş etmez,
        taret önce yükselip sonra döner, hiç geçilemeyen dilimi (`vehicleWall`) uzun yoldan dolaşır; dinlenme duruşu en alçak ölü bölgeli
        yön (`restPose`). Hedef seçimi ölü bölgedeki uçağı 4 kat uzak sayar. Sınama: scratchpad `arac/olu_dene.ts` gibi sahte ölçüyle
        (ölü bölge altında 0 adım, duvar geçişi 0).
      - Hasarlı bataryada önce korunmasız silahlar susar (toplar, kamyon, açık platform), kapalı taretliler en son (`downMask`; toplarda eskisi).
      - Model: Blender (Orta/Yüksek, `public/top/<araç>.glb`, toplarla aynı hat; çok namlulu: `muzzle0…` düğümleri, alev sırayla); Düşük
        kalitede `render/aaVehicleCode.ts` (gerçek ölçülerle şasi ve silah düzeni). Hangarda dördüncü sekme "Araçlar" (ülke satırlarında,
        ülke içinde güce göre; sekme oyuncunun ülkesinin aracıyla açılır), bilgi satırları (taşıyıcı, zırh, ağırlık, üretilen, ölü bölge).
        JGSDF'nin ABD araçları ABD'ninkinin modelini paylaşır (`gunSkins.ts` `SHARED_MODEL`), dokusu ayrı (`toplar/_jgsdf.py`: NDS Z 8201 no 2314
        zeytin yeşili, yıldızsız).
        Lastik diş deseni (`toplar.py`, `P_TYRE` parçaları): tekerin merkezi `wc` köşe renginde oyun ekseninde yazılır ve öyle okunur.
        2026-12-23'e dek okurken Blender eksenine çevriliyordu: diş deseni yanlış merkez çevresinde birkaç iri şerit oluyordu. M13, M16,
        Sd.Kfz. 6/2 ve 37 mm M1A2 (`aa37m`) `--boya` ile yeniden boyandı; 57 ve 100 mm toplar (`aa57`, `aa100`; `_ara.npz` yoktu) baştan pişirildi (2026-12-23; değişen pikseller yalnız lastikte).
      - Araştırma: `av_<araç>` düğümleri, panoda "Hafif/Orta uçaksavar araçları" şeritleri; sıra güce göre (yıla göre değil; kullanıcı
        isteği), topu oyunda olan araç o topun araştırmasını da ister. Güç `npm run sim:flak` araç durumlarıyla ölçülür (`taarruzM16`,
        `pikeZ57`…). Botlar araç kullanmaz.
      - Kurulan araçlar (Blender modeli, kaynaklı veri, ansiklopedi): M13 ve M16 (ortak M3 gövdesi `toplar/_m3ht.py`; Olive Drab No. 9,
        1942–1943 yıldızları). M16 paneller katlı: yanlar ve arka −10°, ileride alt tüfeklerin mermi yolu ön cam zırhına (−1°); M13 paneller
        kalkık: yanlar ve arka −5 … −8°, ileride −2,5°. M19A1 (M24 parçaları, 1950'lerin yardımcı jeneratörlü yenilemesi) ve M42A1 Duster (kimlik
        `m42`; modelcinin seçtiği biçim: üç dişli alev gizleyici, yardımcı susturucu; ortak `toplar/_bofors2x.py`): her yönde −5°. Wirbelwind
        (onarılmış Ausf. H gövdesi, Zimmerit yalnız gövdede) ve Kugelblitz (Ausf. J; ortak Panzer IV `toplar/_pz4.py`, farklar `Spec`
        seçenekleriyle): Wirbelwind her yönde −4°, Kugelblitz önde ve yanlarda −7°, ön köşelerde ve arkada −4,5 … −6°. Sd.Kfz. 6/2
        (ikinci seri, kare telli kapaklar dışa yatık, 1941–42 Dunkelgrau; ortak yarı paletli yürüyüş takımı `toplar/_dhalb.py`): her yönde −8°. ZSU-57-2 (Omsk
        üretimi, tek parça taret), ZSU-23-4M2 Şilka (radarı sökülmüş M2: silah tablosunda `radar` yok) ve BTR-ZD (BTR-D tavanında
        tekerleksiz ZU-23-2; nişancılar açıkta, koruma 0; kabul yılı 1984 tahmin) ortak Sovyet yürüyüş takımı `toplar/_sovpalet.py` ile:
        her yönde −5°, −4° ve −10°. BTR-152A ve BTR-152D (erken BTR-152 gövdesi, 4BO; ortak `toplar/_btr152.py`): her yönde −5°;
        BTR-152D'nin dış çifti arka beşiklerde (paralel parça `lp0`), namlu ağzı da o parçaya bağlı (`aaVehicleGeo.ts` `tipNode`,
        `arac_veri.mjs` `TIP_NODES`; ana beşikte kalsa 85°'de ağız 1,3 m kayıyordu). M163 VADS (özgün sürüm, PIVADS öncesi: M741/M113A1
        gövdesi `toplar/_m113.py`, açık çanaklı AN/VPS-2, FS 34087 Olive Drab, yüzdürme kutularında 30 in yıldız; kule çanağının önünde
        beşik için çentik): tam önde topun yürüyüş kilidi yüzünden +0,5°, ±5°'de +2,1°, başka her yönde −5°. Ostwind II (`_pz4.py`; fotoğrafı ve çizimi
        kalmadığı için Ostwind I'in altı köşeli açık kulesi büyütülerek, yan yana iki Flak 43; üç renkli 1944 boyası): −10°, yalnız sol
        arkada anten ayağının üstünden −7°. Sd.Kfz. 251/21 (Ağustos 1944'te gösterilen erken araç: alçak üç yüzlü kalkan, ek zırh levhaları,
        üç MG 151/15; `_dhalb.py`. `SDKFZ251_CAL=20` serinin MG 151/20'sini kurar, ama seri kalkan belgelenemediği için bu bir karışım):
        ileride −5°, yanlarda ve arkada kalkan ve beşik yüzünden −1,1 … −4°. Beşik en çok 49° yükselir: üstündeki hedefe ateş etmez, hedef
        seçimi de onu ölü bölgedeki gibi 4 kat uzak sayar (`pickTarget`). Menzil 1.000 m (15 mm merminin kendini imha uzaklığı); hasar ve
        sınıf uçak katalogunun MG 151/15'iyle aynı. Flakpanzer I (taretsiz Pz.Kpfw. I Ausf. A cephane taşıyıcısı, 1941 yazı, yan levhalar
        atıştaki gibi yatık, tek renk RAL 7021; gövde `toplar/_pz1.py`, top `aa20.py`'den 0,865 m yükseltilip standart kalkanla `flakpz1.py`'de;
        `_pz1.py` parçalardan üretilmişti, artık kendisi esas): her yönde −20°. Kaynaktaki yükseklik 1,97 m, modelde kalkanın üstü 2,26 m.
        İngiltere ve Japonya (2026-12-25; kullanıcının listesi ve resimleri): Light AA Mk I (`lightaa1`; Light Tank Mk VI gövdesi
        `toplar/_lightmk6.py`, üstü açık küçük kulede 4 Besa; belgeli iki renkli desen ve kırmızı-beyaz şerit yerine resimlerdeki tek renk Khaki
        Green No. 3): her yönde 0°. Staghound AA (`_staghound.py`, resmî Ordnance çizimlerinden; Olive Drab No. 9, dönem fotoğraflarındaki yıldız
        konmadı): −10°, yalnız sağ arkada branda rulosu yüzünden −8,2°. Crusader AA Mk I ve Mk II (ortak `_crusader.py`, S.C.C. 15): Mk I −10°, tam arkada
        −4,5°; Mk II −10°, tam arkada −2,6°. Skink (Kanada'nın Grizzly gövdesi `_grizzly.py`; üst çift kendi paralel parçasında `lp0`): −5°. Falcon (Abbot gövdesi
        `_abbot.py`, tek prototip, 1970): −10°. Type 94 kamyonu (`_type94.py`, 1942 sonrası ot yeşili, kasa kapakları yatık): −5°, önde ±20°'de tente
        yayları yüzünden ~0°. So-Ki (Type 98 Ke-Ni gövdesi `_keni.py`; rengi belgesiz, toprak kahvesi seçildi): önde ve yanlarda −11 … −15°, arkada
        korkuluk yüzünden +3 … +7,4°. SUB I-2 (Type 73'ün Mitsubishi prototipi `_type73.py`; kullanıcının "SUB-I-II"si; açık halkadaki Rh 202'nin
        çizimi yok, bağın ölçüleri ve şerit boyu tahmin): −10°, arka köşelerdeki iki antenin üzerinde −3,2°. Ta-Se listeden çıktı. Skink'in dört şarjörünün değişimi belgeli (14–17 sn), Crusader
        Mk II'nin tamburu tahmin (10 sn): Skink dört namluya karşın ölçümde ondan zayıf (Il-2 taarruzunda 0,44 – 0,63, pikede 0,63 – 0,96 düşen
        uçak), ağaçta ondan önce ve ucuz. Orta ve uzak görünüşün keskin kenarları: `toplar.py`'nin seyreltmesi keskin kenar işaretlerini siliyor;
        kurarken `orta_normal.py` + `orta_aktar.mjs` (yakın görünüş bayt bayt aynı kalır; adımlar `tools/blender/README.md`). Aynı yerde `orta_ayir.py`
        (arkasındaki levhaya yapışan ince sac titremesin) ve `anten_cift.py` (tek yüzlü anten yarı yönlerden kaybolmasın). Hangar vitrininde namlu
        alevi oyundakinin aynısı (`effects.ts` `ShowroomFlash`; eskiden sarı bir elipsti).
        GAZ-MM (72-K) (1941, metal kabin, kasanın yan kapakları yatık, 4BO; kurulumun çizimi yok, masa ve dönüş ekseninin yeri savaş
        fotoğraflarından; `toplar/gazmm.py` ve `_gazmm_*.py`, yardımcıları `_btr152.py`'den): tam önde namlu kabin tavanındaki desteğe
        oturur (−7,3°), ±15°'ye dek kabin tavanının ön kenarı (−8,4 … −9,1°), başka her yönde −10°. Il-2 taarruzunda BTR-152A ve
        BTR-152D'den çok düşürür (25 mm zırhlı uçağa etkili), Ju 87'ye karşı onlardan az isabet alır: sırası ikisinin arası.
        Hangar uzun namlulu aracı biraz geriden ve yukarıdan çerçeveler (namlu uçları sığsın). Kurulum adımları: glb ve `dokular.mjs` → `arac_olu.py` ve `arac_ates.py` → `arac_veri.mjs` → silah
        tablosu ve ansiklopedi (`makale/hava-savunmasi-arac.ts`, `liste.ts`) → `uretim/gorseller.mjs`, `ansiklopedi/gorseller.mjs`,
        `uretim/kartlar.mjs` (`gun-<araç>`).
    - **Radarlı 35 mm'likler ve füzeli araçlar** (2027-01-02, kullanıcının listesi ve resimleri; "modellerinden ziyade davranışları oyun içindeki
      verileri daha önemli"; yalnız erken erişimde): ABD XM246 (`xm246`) ve Imp. Chaparral (`chaparral`, MIM-72C), Almanya Gepard (`gepard`) ve Strela-10M
      (`strela10`, 9M37M). Ağacın sonunda, ikinci nesil jetlerle açılır. Kaynaklar `aaWeapons.ts`'te tanımlarının üstünde; belgesiz olan (radarlı topların
      tepki süresi, Chaparral'ın dönüş hızı ve yenileme süresi, XM246'nın ağırlığı ve taret hızı) orada "tahmin" diye yazar.
      - Silah tablosunun yeni alanları: `stock` (namludaki cephane bitince uzun yenileme, sessizlikte azar azar doldurma; `quiet`, `ready`), `burst` (kısa
        diziler), `fcs` (hesaplayıcının nişan hatası `err` ve gecikmesi `lag`), `search` (arama radarı: gördüğünü karargâha bildirir, `AASite.scan`),
        `slewEl` (ayrı yükseliş hızı), `react` (hedefi bulduktan atışa; karargâh zaten biliyorsa dörtte üçü), `missile` (`id`, `min` en kısa atış, `rail`).
        Kalan cephane kayda yazılır (`aa.ammo`).
      - Arama radarının gördüğü alan "Radar kapsaması" katmanında (`gameRenderer.ts` `syncCoverage`) ve batarya panelinde ("Arama radarı", aynı düğme);
        tarama da çizim de `AASite.searchSees`'i kullanır. Bataryada yalnız kendi atış kontrolü olan araçlar (`fcs`, `missile`) varsa nişan aletleri satılmaz:
        onlara yaramaz (`panels.ts` `own`).
      - Füzeli araç (`kind: 'missile'`, `airDefense.ts` `launch`, `claimed`, `missileReaches`): her seferinde tek füze atar, sonucunu bekler, sonra
        sonrakini; üstünde füze olan uçağa ikinci araç atmaz, başkasını seçer; dördü bitince rampa yenilenir (Chaparral 300 sn, Strela 180 sn). Yalnız ısı
        güdümlü; füzenin verisi uçaklarınkiyle aynı tabloda ve gerçek. **Denge yalnız sayı, fiyat ve yenileme süresiyle** kurulur, füzenin verisiyle değil.
      - Söküp takmak rampayı doldurmaz: mühimmatı sınırlı araç depoya eksiğiyle döner, orada da aynı sürede dolar (`Team.gunLoading`, kayıtta;
        `world.installGun`, `gunLoadLeft`, yuva penceresinde kalan süre). Fabrikadan çıkan dolu gelir. Kural denemesi `tools/sim/arac_muhimmat`.
      - Sınır: taraf başına sağlam hava üssü × 2 (`MISSILE_VEHICLES_PER_BASE`; takılı + depodaki + banttaki, `world.missileVehicles`, yalnız siparişte;
        sandbox'ta yok). Yalnız fabrikadan gelir, bataryanın hazır seçeneklerinde yoktur. Botlar bu dört aracı kullanmaz.
      - Fiyat: Gepard 21.000, XM246 23.000, füzeliler 26.000 (ikisi denk çıktı; 20–22.000'de eski topların 2,4 katı verimliydiler).
      - Ölçüm (`akin_savunma`, dört yuvalı batarya, düşen uçak / 8; eski en iyiler → +2 radarlı top → +2 füzeli → hepsi): ABD A-4B 1,0 → 2,5 → 1,5 → 4,3, F-84G 0,8 →
        1,8 → 3,5 → 3,5, Il-2 1,8 → 2,5 → 5,3 → 5,8; Almanya A-4B 1,3 → 2,0 → 4,8 → 6,3, F-84G 0,3 → 3,5 → 4,0 → 5,5. 6,5 km'deki B-17 ve 8 km'deki Canberra 0: yüksek
        ağır topların işi. Bot harekâtında (`bot_fuzeli`) araçlı taraf 2–10 kat uçak düşürüyor, yıkılan yapısı çoğunlukla azalıyor.
      - Çizim: kit parçaları `g.spin` (`sp<i>`, dönen arama anteni) ve `g.store` (`ms<i>`, rampadaki füze; rampayla kalkar, atılınca kaybolur, sırası `TIPS`);
        oyunda ve hangarda `structures.ts` `poseStores`. Füzeler `storeModels.ts` `SAM_MISSILES`. En düşük kalitede kodla kurulan sade model (`aaVehicleCode.ts`).
      - Modeller (kullanıcının resimleri ve belgeli ölçüler; numara, yazı yok; yakın 118–154 bin, orta ~25 bin, uzak 3,5–5 bin üçgen): Chaparral M730A2 + M54A2 (1986, tablo ve
        makale de bu sürümün; gövde `toplar/_m730.py`, FS 34079): −9°, önde −7,7 … −8,1°. XM246 (M48A5 gövdesi `_m48.py`, FS 34079): her yönde −5°; taret dönerken değmesin diye
        motor güvertesi taretin altında 1–8 cm alçak. Gepard B2 (`_leopard1.py`, RAL 6014): −10°, arka çaprazlarda −8,8 … −9,1°. Strela-10M (alıcılı 9A35M, `_mtlb.py`, iki yanında
        DDR arması): her yönde −5°; SSCB'ye verilirse yalnız boyası ve arması değişir. Telefon benzetiminde eski en iyi araçlarla aynı kare süresi.
      - Uzun namlular: hangarda namlusu kalkınca 5,8 m'yi aşan araç daha az kalkar (`hangar.ts` `showTop`); üretim ve ansiklopedi resminde `tools/uretim/kadraj.ts` (XM246 ve Gepard: az
        yükseliş, kamçı anten kadrajda sayılmaz). Ağırlığı belgesiz araçta `AAVehicleInfo.weightOf` taşıyıcının adıdır (XM246: M48A5), ansiklopedi öyle olduğunu yazar.
      - Ansiklopedide füzeli aracın kendi satırları vardır (`sayfalar.ts`; atış hızı, mermi yavaşlaması gibi top satırları yazılmaz).
      - Deneme sayfası (yalnız geliştirmede): `?savunma`, Almanya `?savunma=de` (`dev/savunma.ts`): fabrikanın yanındaki bataryaya araçlar takılır, "Akın gönder"
        düşmanı saldırtır; araç, uçak ve füze kamerası, ağır çekim, mühimmat doldurma. Eski araçlarla karşılaştırma listede.
    - **Ülke ağaçları** (2026-12-23, dal `arac`, yerelde; kullanıcı: "hava savunma ağaçları ülkelere göre ayrılmalı"): ülke seçen taraf
      yalnız kendi ülkesinin toplarını ve araçlarını araştırır, üretir ve takar (`aaWeapons.ts` `AA_NATION_GUNS`; Bofors ABD,
      İngiltere ve Japonya'da, Oerlikon İngiltere ve ABD'de, M2 İngiltere'de de; İngiltere'de 5, Japonya'da 6 top, ikisinde 6'şar araç). Başlangıç topu
      (`AA_STARTER`: ABD ve İngiltere M2, Almanya 2 cm Flak 38, SSCB DŞK, Japonya Type 98 20 mm; 2026-12-24'e dek Type 96) baştan açık (`Research.setNation`, eski kayıtta
      da), yeni batarya ikisiyle kurulur (`AASite.starterGuns`, yuvalar yerinde değişir; fiyat aynı).
      - Ağaç `tech.ts` `aaNationPaths` (`AA_HIDE`, `AA_REQ`; `techVisible`, `requiresOf`): ülkenin topları sınıf şeridinde, araçları kendi
        şeridinde güce göre zincir; şeridin ilki hafif ve ortada başlangıç topunu, ağırda ilk orta topu ve telemetreyi, araçta tahkimat I'i
        ister. Top dışı önkoşullar kalır, araç kendi ülkesinin topunu ister (M16 M45'i); geri dönen önkoşul düşer (ABD 90 mm ↔ nişan
        hesaplayıcı). Top dışı düğümlerin top önkoşulu (2 cm, 37 mm, 8,8 cm) ülkenin o sınıftaki ilk topuna döner.
      - Pano (`research.ts`): ülkede boş şerit çizilmez; düğümü olan başlangıç topu kendi kartında "Mevcut". Üretim listesi, batarya
        seçenekleri ve sipariş `world.gunListed`: ülkenin topları ve ağaçlardan önceki kayıtta araştırılmış başka ülke topları. Hangar başka
        ülkenin topuna "başka ülkenin ağacında" yazar; ansiklopedi her ülkenin yolunu yazar (`sayfalar.ts` `gunUnlock`).
      - Botlar (`commander.ts`): sınıf listeleri ülkenin toplarından (`botGuns`); savunma sırasında ortak sıranın top yerlerine ülkenin
        aynı sınıftaki topları (`DEF_SLOTS`: ilk ağır top 52-K'nın, ikinci 90 mm'nin, sonrakiler Flak 41/10,5/12,8 cm'nin yerinde).
        Ülkesiz taraf ortak ağaçta, davranışı birebir aynı (rastgele çekişler dahil).
      - Ölçüm (6 tohum × 240 dk, beş ülkeli bot harekâtı, eski kodla aynı anda; scratchpad `arac/denge`): bataryalar takım başına harekâtta
        0–1 uçak düşürüyor, fark gürültü içinde; elenen taraf 7 → 5. Takılı topların ortalama gücü ABD 1,5, İngiltere 1,6 (M2 başlangıcı),
        Almanya 2,3, Japonya 2,2, SSCB 2,4. Sınama: scratchpad `arac/ulke_dene.ts` (ağaç açılabilir, döngü yok, başka ülkenin topu yok),
        pano görüntüsü `arac/ulke_pano.cjs`.
      - Blender modeli henüz olmayan araç (`aaVehicleGeo.ts`'te ölçüsü yok) Orta ve Yüksek kalitede de kodla kurulan modelle çizilir,
        dosyası istenmez (`gunSkins.ts` `requestGunSkin`).
  - **2. nesil jetler: art yakıcı, ses duvarı, güdümlü füze** (2026-12-25, dal `nesil2`; kullanıcı: "after burnerlar gerçekten çok önemli
    görsel ve model olarak", "havadan havaya roketler gelecek … roketli uçakların davranışları … basit olmamalılar"). Eski "füze yok"
    kuralı kalktı. ABD'nin yedisi: F9F-2 (`f9f`), F-84F (`f84f`), A-4B (`a4`), F-100D (`f100`), F8U-2 (`f8u`) ve 2026-12-27'de F-104A
    (`f104`), B-66B (`b66`; yalnız yatay bombardıman, araştırması `us_k5`); veriler ve kaynakları
    `specs.ts` ve `stores.ts` tanımlarının üstünde. Araştırmada 4. dönem: `j2_ab`, `j2_arearule`, `j2_ir` (`nationTech.ts`).
    - Art yakıcı (`engine.abKn` veren motor): önce lüle açılır (`engine.nozzle`), sonra alev tutuşur (`engine.flame`), itki ve yakıt alevle
      artar; kesilince ters sırayla. Karar `ai/burner.ts`: davranış ister (`FlyCommand.afterburner`, yolda `burnerDash`), pilot dönüş
      yakıtının üstünde 45 sn'lik alev kalıyorsa yakar; kalkıştan sonra tırmanış hızına dek (en çok 60 sn) açık kalır; füzeden kaçarken,
      flapta, frende ve gaz dibine kısılınca keser. İstek 0,7 sn sürünce yanar, en az 7 sn yanık kalır, söndükten 6 sn sonra yeniden yanabilir
      (2026-12-26, kullanıcı: "çok hızlı açılıp kapanıyor"; `tools/sim/yakici_sik`: uçak başına dakikada iki yakış → bir).
    - Önleme (`ai/intercept.ts`, yeni jetler: `climbRun`): önce alçakta tırmanış hızına (alevle Mach 0,88, alevsiz 0,78) koşar, sonra o
      hızı tutarak tırmanır (`jetClimb`); karşıdan gelen bombardıman uçağının yanından açılıp 2,6 km arkasına döner (`sternTurn`, formül
      dosyanın başında). Eskiden Mach 0,55'te tırmanıyor, burun buruna geçip 100 sn kovalıyordu. 100 km'den gelen 4 Il-28'e 4 F-100D
      (`tools/sim/onleme_jet`): üsse 19 → 43 km kala düşüyor, kayıp 3 → 0, üs vurulmuyor. Bombardıman uçağından uzaklaşarak tırmanmaz
      (`combat.ts` `chase`). Eski jetler (F-86F…) hâlâ Mach 0,35'te tırmanıyor: onlara da açmak dengeyi değiştirir, kullanıcıya önerilecek.
    - Planlayıcı yakıtı (`planner.ts` `flowOver`): jetin tırmanış ve toplanma yakıtı kendi irtifasının akışıyla, iniş sırası bekleme payıyla
      sayılır (F-86F devriyesi bölgeye varmadan "yakıt azaldı" diye dönüyordu; canlıdaki hata). Deneme: scratchpad
      `nesil2/araclar/yakit_gorev.cjs`.
    - Ses üstü: Cd0 kuru azami hızdan, dalga sürüklemesi art yakıcılı azami hızdan ayarlanır; art yakıcı itkisi `aero.ts` başında.
    - Yalnız yeni uçaklarda: hava freni (`airBrake`, kanat alanına göre ek Cd; dövüşte yaklaşmayı kısar, inişte açılır) ve radarlı
      nişangâh (`radarSight`: 1.800 m içinde görüş hattının dönüşü öndeliğe eklenir, ateş biraz uzaktan açılır). Onlarsız F-100D topla hiç
      düşüremiyordu: burnu öndelik noktasının 3–4° gerisinde kalıyor, 160 m/sn ile yaklaşıp geçiyordu (`tools/sim/jet_gecis`).
      Eski uçakların davranışı bit bit aynı kaldı (8 dalaş ve 30–40 dk harekât, eski kodla yan yana).
    - F-104A dövüşü (`combat.ts`, yalnız `wideTurn`; 2026-12-27): dönüş savaşına girmez. Dalıp geçer, kendi 5,5 G yarıçapının iki katı kadar
      uzaklaşıp yeniden gelir, avcının arkasına dönmeye uğraşmaz, karşıdan geçişte ateş eder. Önce hedefin çevresinde boşuna daire çiziyor, topla
      hiç düşüremiyordu. 4'e 4, yalnız top (`jet_dalas`): MiG-15'e karşı koşu başına 0 → 1,5 düşürme, F-86F'ye 0,2 → 1,8. Eski uçakların
      tohumlu karnesi bit bit aynı.
    - Nesil kuralı (2027-01-01, kullanıcı): birinci nesil jette art yakıcı ve havadan havaya füze olmaz. Birini taşıyan uçak tanımda
      `generation: 'J2'`, araştırmada 7. sıra (`tech.ts` `ac(…, 7, …)`); fiyat çarpanı 1,8'den 2,6'ya çıktığı için ses altında kalanların
      fiyatı `economy.ts` `PRICE_OVERRIDE` ile eski değerinde tutulur. Hunter F.6, Javelin, Scimitar, CL-13 ve MiG-17F böyle taşındı;
      araştırmanın üçüncü aşaması "Ses üstü jetler" değil "İkinci nesil jetler" (Hunter, Skyhawk, Buccaneer ses altında). Hunter,
      Venom'dan açılır (RAF filoları öyle geçti). Jet panolarında uçağı olmayan yıl dar sütun (`ui/research.ts` `PX_GAP`, `yx`), ikinci
      nesil panosu ülkenin ilk uçağından üç yıl önce başlar.
    - Hava görevi alan taarruz uçağı: `airDuty` (A-4B). Rol 'attacker' kalır; devriye, önleme, eskort ve alarmda avcı gibi dövüşür
      (`missions.ts` `missionFits`, `fightsAir`). Botlar onu yalnız taarruzda kullanır.
    - Füzeler bombalar gibi ortak katalogdan (2026-12-26, kullanıcı: "gerçekte kullandıkları olmalı ve gerçek veriler olmalı … bombalar gibi
      olmalılar"): `stores.ts` `MISSILES`, kaynakları tanımların üstünde. Füze uçağa göre değişmez; her uçağa yalnız gerçekte taşıdıkları
      takılır (`StoreDef.carriers`, `fits`; serbest yüklemede de): F-100D AIM-9B, E, J; F8U-2 AIM-9B, D ve radar güdümlü C; A-4B ve
      F-104A (kanat ucu raylarında) AIM-9B.
      F-100D'nin iç askısı ters Y çift ray (2026-12-28, kullanıcının üç görselinden; `Hardpoint.fork`, `storeModels.ts` `forkRack`): füzeler
      41 cm arayla, dıştaki 7 cm yukarıda, artı duruşta; önce dıştakiler ateşlenir. Eskiden aynı yandaki ikisi iç içeydi: askı başına birden
      çok füze taşıyan her uçakta `spots` her füze için ayrı yer vermeli.
      Askının üst kenarı baştan sona kanadın altında olmalı (2027-01-01; kullanıcı Buccaneer'in füze askısını uçaktan ayrı görmüştü). Eğik askı
      `SWEPT_PYLON` (kök, alt uç ve eğim uçağın kendi ekseninde, fotoğraftan; `at` askı başına kayma), kanadın alt çizgisini izler
      (`Mount.line`). Düz askının ya da HVAR'ın ön ayağının ucu hücum kenarından taşıyorsa `pylonRoot` onu kanadın içinde başlatır
      (`Mount.root`). Yeni uçakta `node tools/ucak/aski.mjs <uçak>`: 310 yükün hepsi 15 sn, kusur yalnız Javelin'in sivri kaportalı askısı.
      - Uçuş, arayıcı ve tapa `sim/missiles.ts`, kullanma ve kaçma `ai/missiles.ts` (arkaya yerleşme, ton bekleme, füzenin izin verdiği G'nin
        altında atış, füzesini izleme, bombardımana ikinci füze; dumanı gören gazı ve alevi kesip füzeye kırar). İkisi de sayıları katalogdan
        okur: yeni füzede kod değil tanım yazılır. Karışık yükte pilot duruma uyanı seçer (`brain.fireWith`).
      - Uçak radarları `radars.ts` (`AircraftSpec.radar`): F-100D ve F-84F'te yalnız nişangâha uzaklık veren AN/APG-30; Crusader'da AN/APQ-83.
        Radar güdümlü füze kendi radarını taşımaz, atan uçağın radarının hedefteki ışınına gider: isabeti radara, uzaklığa, burnun hedefte
        kalmasına ve hedefin irtifasına bağlı. İsabet oranı ölçülmedi.
      - Yeni füze eklerken: `MISSILES`, `missile(…)` satırı (taşıyanlar, araştırma), yük (`HARDPOINTS` hazır yükleri), `storeModels.ts`
        `MISSILE_SHAPES` (ölçü ve fotoğraftan), araştırma düğümü (`nationTech.ts`, `techEn.ts`: `us_aim9e` → `us_aim9j`, `us_aim9d` → `us_aim9c`).
      - Kendiliğinden seçilen yük açık füzelerin en iyisi (`missileRank`); planlayıcıda aynı işi gören yüklerden yalnız en iyisi, sıradaki
        araştırma ve seçili olan görünür (`planner.ts` `currentLoads`). Askı `Hardpoint.spots` (model ekseninde raylar; +x sol). Yük kimlikleri
        kayıtlarda: `aim9`, `aim9t`, `aim9x2`, `aim9e`, `aim9et`, `aim9j`, `aim9jt`, `aim9d`, `aim9dc`.
      - Karşı tedbir (2026-12-26, kullanıcı isteği; F-100D'de yoktu, F8U-2'de var): AN/ALE-29, 30 flare + 30 chaff. Veri `aircraft/dispensers.ts`
        (`AircraftSpec.decoys`), kural `sim/decoys.ts`, araştırma `us_ale29` (açılmadan kutular boş). Pilot üzerine gelen füzeyi görünce
        kaçarken yarım saniyede bir atar (`ai/missiles.ts` `missileBreak`): ısı güdümlüye flare, radar güdümlüye chaff. Aldatıcı
        parlayınca her uygun füze için bir kez zar (`MissileDef.lure`, tahmin; kaynak vermiyor); tutarsa füze hedefini kaybeder. Kutuların
        gövdedeki tam yeri belgelenmiş değil. Kalkışta ve sandbox ikmalinde dolar. Denetim `tools/sim/aldatici`.
        AN/ALE-40 (2027-01-01, kullanıcı: "eklenen hiçbir uçakta flare chaff yok bu gerçekten böyle mi?"; kaynaklar `dispensers.ts` başında):
        Buccaneer S.2 (`uk_ale40`; RAF'ın 1986–89 yenilemesi, 42 uçak; egzoz kaportalarının altında iki yandan sırayla, 30 + 60 varsayım) ve
        F-104G (`de_ale40`; deniz havacılığının 48 uçağı, 1982–84; kuyrukta solda 15 flare, sağda 30 chaff, yana atar). Lightning'de gerçekten
        yoktu; Hunter, Javelin, Scimitar ve Venom bunlar çıkmadan hizmetten ayrıldı; öteki jetlerde belge bulunamadı. Her atıcının
        araştırması yalnız kendi uçağına işler (`applies`). Kutular modelde çizili değil.
        Çizim `render/decoys.ts`: alev (gündüz küçük, gece ışınlı), dumanı füzenin şeridiyle (`SmokeRibbons`), chaff parıldayan lifler. Hale
        ayrı kare ve derinlikte öne alınır (`depthShift.ts` `nearer`: düz ve logaritmik derinlikte ayrı; art yakıcının pistteki ışığı da
        onu kullanır), yoksa parıltı gövdenin kenarında düz çizgiyle kesiliyor. Sesler `flare1`, `flare3`, `chaff1–2`.
    - Lüle ve alev `render/nozzle.ts`: modelde yalnız `nozzles` verilir (yer, iç yarıçap, tür: `j57a` F-100, `j57n` F8U, `j79` F-104, `pipe` art
      yakıcısız) ve gövdenin arkası açık bırakılır. Uçanda `NozzleRig`: yapraklar menteşeden döner ve kızarır; alev, şok elmaslarıyla ışın
      yürütme (`FLAME_STEPS` kaliteye göre). Park edende durağan ağ (`staticNozzle`). Gece alevin ışığı piste vurur (`burnerGlow.ts`).
      Yaprakların rengi, bombesi ve ucu kullanıcının fotoğraflarından (F-100D: çift sac, kaburgalı uç; F8U: gölgede koyu yaprak, çentik,
      itici çubuklar). Lüle değişince o uçağın ansiklopedi, üretim ve kart görselleri yeniden üretilir.
      Alevin görünüşü lüle türüne göre (`LOOKS`, 2026-12-26; kullanıcı: "F8u2 after burner boyu ve rengi F100 ile aynı mı gerçekten?"): renkler,
      çizgiler, şok elmasları ve boy fotoğraflardan. F-100 ağızda sarı-beyaz, arkaya düzgünce turuncu; F8U-2 krem, sonra somon pembesi ve
      boyuna çizgili; J79 geniş kuşaklı. İkisinin motoru da J57: boyları yakın (karanlıkta uçağın ~%40'ı). Yazılı bir boy kaynağı bulunamadı.
      J79 (F-104A; kullanıcının görsellerinden, 2026-12-27): 24 koyu, yanık yaprak, uçları çentikli. Lüle park hâlinde ve boşta açıktır, gaz
      verilince kapanır, art yakıcıda yeniden açılır (`RINGS` `idle`, `openNow`). Gündüz alevi geniş kuşaklı tek parça; önce ayrı toplar gibiydi.
      RD-9B (MiG-19; 2026-12-29, kullanıcı: "plazma gibi durmuyor, normal alev gibi duruyor"): `LOOKS` `plasma`, `flameAt`'te ayrı kol (`uPl`):
      eni değişmeyen düz dolgulu gül rengi sütun, ince turuncu kenar, ağızda yaylı krem kubbe. Renk kullanıcının gece görsellerinden ölçüldü
      (gövde sRGB 155,85,78). Eklenen ışık (`flAdd`) sRGB'den sonra toplanır: küçük bir mavi pay bile alevi fuşyaya çevirir. Gece parlaklığı
      kısık tutulur: kırmızı doyunca gül rengi turuncuya kayar. Yere vuran ışığı da gül rengi (`light.rose`); gece Yüksek ve Ultra'da dümeni ve
      kuyruğu aydınlatır (`lightTail`, `skin.ts` `skinBurn`; yalnız ekrandaki en büyük plazma alevli uçakta).
      Karanlık payı `atmosphere.ts` `dim`: güneş alçalırken başlar. Gece alev arkasını daha çok örter, yoksa karlı gecenin mavisi rengi
      beyaza çeviriyordu. Yere vuran ışık geniş bir yüzey: derinlikte `nearerWide` ile öne alınır (`nearer` kameranın yanındaki köşede bozulur).
      Alev iki saniyede büyür, gündüz ince ve saydamdır (kullanıcı: "fazla opak"). Alev, füze dumanı ve ses duvarının buğusu saydam olduğu için
      derinliğe yazmaz: bulutlardan sonra çizilir ve yalnız gerçekten önlerinde kalan bulut kadar söner (`clouds.ts` `veil`); önce çizilince
      kilometrelerce arkadaki bulut öndeymiş gibi duruyordu. Çizim sırası: bulut 1 ya da 2,5; buğu 2,55 ve 2,8; alev 2,6; füze dumanı 2,7.
    - Namlu alevi (`models.ts` `GUN_PORTS`): bu uçaklarda atışın alevi gerçek namlu ağızlarından sırayla çıkar, uçaksavarın hacimli
      kareleriyle çizilir ve uçakla birlikte gider (`effects.ts` `airGun`, `FlashHost`). Yeni jette ağızların yerini de yaz; verilmeyen
      uçakta eski burun parlaması.
    - Ses duvarı: buhar konisi `render/transonic.ts` (Mach 0,955–1,04; nem irtifa ve yere göre), patlaması Mach konisi kameradan geçince.
    - Füzenin çizimi `render/missiles.ts`: gövde (tür başına yakın ve uzak ağ), alev, duman şeridi (kameraya dönük, gürültüyle yırtılan), uzakta parıltı. Çıkış
      (2026-12-26, kullanıcının örnek videosuna göre; R-3S'in kendi modeli ve duruşu 2026-12-31: raydan uçağının yatışıyla çıkar, burnu iki saniye
      hafifçe salınır, kanatçıkları dönüşe kırılır, motor bitince alev ve duman kesilir; yalnız görüntü): tutuşma parlaması füzenin kuyruğuyla gider (parçacıkla yapılınca birkaç metre önde
      kalıyordu: uçaklar ara değerle çizilir), alev yanındaki gövdeyi ve kanadı aydınlatır (`skin.ts` `skinFlash`), duman ilk andan gövde kadar
      kalın ve beyaz (atan uçağın yanından geçen duman daha 0,1 sn'liktir; opaklığı 0,78: 0,96 "fazla opak" bulundu). İz boyunca bulut
      perdesi sırayla, karede noktaların onda birinde sorulur (telefonda milisaniyeler tutuyordu).
    - Sesler: `eng_jab_lo/hi` (J57 ve J65 ailesi `jet_ab`: B-57B dahil), `eng_ab`, `fly_ab1–3`, `boom1–3`, `boom_near`,
      `missile1–3` (dengeli, kısa ve sert, uzun ve yırtılan; rastgele biri), `missile_by`. Art yakıcının ayrı ateşleme sesi yok: gürleme alevle birlikte iki saniyede kabarır (ayrı ses
      patlama gibi duyuluyordu). Havada infilak `expl_air1–3`: gerçek büyük patlamalardan beş saniyelik derin ses (kısa ve tiz olan "torpil
      patlatıyor gibi" bulundu); füzenin harp başlığı ayrı ve tok: `expl_burst1–2`.
      Karışım (2026-12-26, kullanıcı: "içime sinmiyor"; ölçü örnek videosu, araçlar `tools/kulak` `sayfa.cjs`, `sahne.cjs`, `harita.mjs`):
      kuru motor < art yakıcı (+9–10 dB) < füze (+12–13 dB). Eskiden art yakıcı tavanda çalıyor, füze motorun 3–5 dB üstünde kalıyordu.
      Bunun için bu ailenin motoru kısık, rüzgâr sesi yarıdan az (motorun orta ve tizini örtüyordu), atışta motor yatağı 9–13 dB geri
      çekilir (`sound.ts` `bed`, `dip`). Çıkışta yumuşak sınırlayıcı var (`limitCurve`): yakın patlama 0 dB'yi aşıp çatırdıyordu.
      Füze (dördüncü tur; kullanıcı "tff-fouu" turunu beğenmedi: "berbat … war thunder seslerine yakın olmalı yada eski seslerine"): eski
      beğenilen atışın üstüne gerçek roket ve motor kayıtlarından gövde, sekiz ses bandının zamanla gürlüğü örnek videodaki dört atıştan
      ölçülen eğriye getirilir (`tools/sfx/build.mjs` `LAUNCH`, `octaves`, `launch`; örnek ses yalnız ölçü, dosyaya girmez). Benzerlik
      (`harita.mjs --ornek`): 0,56 → 0,77; örnek atışlar kendi aralarında 0,75–0,82. 160 kbps (112'de çatırtı eziliyor).
      Flare (2026-12-27, üçüncü tur; kullanıcı iki uçaktan flare atışı kaydetti: "ona benzetmeye çalışalım"): gerçek kayıtlar 13 atıştan
      ölçülen düzey eğrisine getirilir (`build.mjs` `FLARE`; örnek ses yalnız ölçü): 30 ms'lik tok vuruş, kısa boşluk, iki küçük parlama,
      bir saniyede sönen hafif "fşş". Üç çeşitten kullanıcı ikisini seçti (`flare1`, `flare3`; rastgele çalar). Eskisi tek parça bir üflemeydi (benzerlik 0,47 → 0,89; örnek atışlar kendi aralarında 0,85–0,98).
      Gövdesi pes olduğu için yakında motor 5–8 dB çekilir (`battle.ts` `nearLit`), yoksa art yakıcının altında kayboluyor. Füzede motorlar 0,35 sn geride kalır, "fouu" sönerken yavaşça gelir.
      Eski jetler ve F9F-2 (J42) eski, daha gür dengede: kullanıcı beğenirse onlar da bu dengeye getirilir.
    - Arayüz: planlayıcıda füzeli yükler (türü, güdümü, menzili, atış G'si: `missileFacts`) ve art yakıcılı görevin yakıtı (`burnerFuel`); hangarda
      "Art yakıcı" düğmesi (`.pv-ab`) ve radar satırı; panelde ses üstü,
      art yakıcı ve hava freni.
    - 1947 sonrası ABD arması (`liveries.ts` `us47`; deniz mavisi boyada `us47n`): çubuklarda kırmızı şerit. Dokuya pişmez.
      Kanat armasının okla dönüşü `ModelDef.wingMarkTurn`.
      Botun ve oyuncunun alarm kolunun hava görevi yükü kalkışta araştırmaya göre seçilir (`defaultPlan` boş yük kimliği; önce hep
      "Standart"tı, devriye ve önleme füzesiz kalkıyordu). Yaralı uçak sonradan düşse de haberde füze anılır (`Aircraft.lastHitWeapon`).
      Yeni jetli dört botla 45 dk × 3 (`tools/sim/bot_fuze`): 83 atış, 70 düşürmenin 33'ü füzeyle.
    - Mağaza: `net/looks.ts` `LOOK_TABLE`'a yedi jetin satırları ve mağaza resimleri (`tools/uretim/magaza.mjs`) erken'de eklendi (2026-12-27; ikisini de `gorunum_tablosu`
      denetler). Ana oyuna alınırken `LOOK_FROM`'a o yayından sonraki gün yazılır: günün mağazası oyuncunun önünde değişmesin. Migration yok.
    - Yerel deneme sayfası `http://localhost:5173/?jetler` (`src/dev/jetler.ts`, yalnız geliştirmede): hangarda yeni jetler (`JETS`; Almanya'nınkiler başta), altta
      kalkış, füzeyle önleme, "Bize füze at", flare, chaff, "Bombala", ses hızını aşma, gece ve ağır çekim düğmeleri; ikinci liste jetin taşıdığı
      füzelerden birini takar (radar güdümlüyse bize atılan füze de öyledir), "Füze sesi" listesi üç atış sesinden birini (ya da karşılaştırmak için eski iki sesten birini: `src/dev/eski-ses`, derlemeye girmez; ses seçilince silinir) sabitler.
      Seçili jetin taşımadığı şeyin (füze, roket, flare, chaff) düğmesi kapalıdır, listesinde "taşımaz" yazar (`fillLoads`); başka jete sessizce geçilmez. Denemesi scratchpad `nesil2/araclar/jetler_dene.cjs`.
    - Karlı haritada çıplak metal karı yansıtır (`atmosphere.ts` `syncGround`, `SNOW_ALBEDO`; altı yeşil kalıyordu).
    - Boya ve gölge örneği (2026-12-26, F-100D; kullanıcı: "png giydirme gibi duruyor", örnek onaylanınca öbür jetlere):
      - Reçete `tools/blender/ozel_f100.py`: dikişin kenarı kıvrık sac, perçin çukuru ve açık başı, dikey ton kolonları, dikiş kiri ve akıntı
        izleri, kırık yazılar. "Png" hissinin çoğu tertemiz arma ve yazılardandı: perçin başları armanın, yazının ve boyanın üstünde de parlar,
        arma ve harfler sac kenarında aşınır (kullanıcının başvuru fotoğraflarındaki gibi). Kanatta çapraz ton lekesi yok.
      - Görünüş oyunun gerçek uzaklığında ayarlanır: kamera tarayıcıda uçağa en çok 30 m yaklaşır (1080p'de piksel ~23 mm, 2K dokunun üç katı);
        yakın plan resim yanıltır. `SKIN_FINE` uzakta dokuyu keskinleştirir (`uz`) ve metalin yansımasına karşıtlık verir (`skEnv` `ep`: göğün
        parlaklığına oranla, gece ve alacakaranlık bozulmasın). Titreme uçak döndürülerek ölçüldü: artmadı.
      - Yansıma ölçüsü (2026-12-27, kullanıcı: "çok iyiler ama biraz ayna gibiler, azıcık düşür; sonraki modellerde de dikkat et"): çıplak metalde
        (`SKIN_FINE` + `SKIN_METAL`) pürüzlülük 0,54'e %42 çekilir (en cilalı levha 0,2 → 0,33), ortamın kırılması (`skEnv` üs 0,5 → 0,36) ve
        yansıyan bulut (0,6 → 0,4) azalır, eksilen ışık yayılan payla (0,1 → 0,2) döner: ortalama parlaklık aynı kalır. Yansıma azalınca çizgiler
        öne çıkıp uçak yine "resim giydirilmiş" durmasın diye uzaktaki keskinleştirme de 0,8 → 0,58. Ölçü (aynı kare, gövde kırpığı): çizgi gücü
        eskisinin üstüne çıkmamalı (F-104A 23,1 → 21,9; F-100D 29,8 → 26,9). Yeni uçağın parlaklık dokusunda `G` ortancası 0,6–0,7'yi geçmesin.
      - Gölgelendirici `skin.ts` `SKIN_FINE` (yalnız `models.ts` `FINE_SKIN`'deki türler): sac dalgası, fırçalı parıltı, yakında parlama sınırı
        (dikiş parlamanın içinde kaybolmasın), armada yıpranma ve gerçek yer yansıması (`skGround`: yansıyan ışının indiği yerin boyanmış
        zemini `groundBake.ts`'ten okunur; ek çizim yok; Yüksek ve üstü, yalnız oyun sahnesi çizilirken açık: `setSkinGround`).
      - Uçağın kendi üstüne ve yere düşen gölgesi `selfShadow.ts` (bütün uçaklar; Güneş gölgesi açıkken, ekranda en büyük 4 uçak, her kare).
        Örnekleyiciye hep bir derinlik dokusu bağlı olmalı (`EMPTY`), yoksa WebGL uçağı hiç çizmez.
      - F8U-2 (2026-12-26): aynı reçetenin boyalı gövde sürümü, `ozel_f8u.py`. Gövde parlak gri ve beyaz boya, metal değil: sac ve perçin aynı, metal yalnız
        dökülmelerde (karın yüzgeci, kapak kenarı, menteşe) ve ısınmış kuyruk halkasında. Dikiş kiri parça parça: boydan boya aynı koyulukta dikiş 30 m'den
        fıçı çemberi gibi duruyordu. `SKIN_FINE`'ın parlak boya kolu (`SKIN_GLOSS`): uzakta keskinleştirme 0,25 (metalde 0,8), armanın mavisi donuk (akşam
        göğünü yansıtıp kahverengi oluyordu), yerden gelen ışık grileşir ama gece kapanır (`HAZE`; gece uçağı kahverengi yapıyordu).
        AN/ALE-29 flare ve chaff atıcıları karnın altında art arda iki kutu (30'ar yuva), yalnız boya ve normal haritası; tam yeri bulunamadı, yaklaşık.
    - Zengin sürüm (2026-12-26 kullanıcı kararı: Ultra masaüstü uygulamasında tarayıcıdakinden belirgin iyi olacak; yeni jetlerin ayrıntısı eski
      uçaklara yaklaşsın diye düşürülmez, eskiler zamanla yükseltilir): `platform.ts` `RICH` (uygulama; geliştirmede adrese `uygulama`) + Ultra:
      - 4K uçak dokusu `public/ucak4k` (`models.ts` `RICH_KINDS`: F-100D, F8U-2, F-104A, B-66B, CL-13, F-86F, Batı Alman F-84F, Il-28; `wantRich`): uçak ekranda 130 px yarıçapı geçince iner, boyanın dokuları yerinde
        değişir; en çok 4 tür (tür başına ~190 MB ekran kartı belleği). Hangar vitrini de ister. Geometri ve UV 2K sürümünkiyle aynı.
      - Üretim `node tools/blender/dort_k.mjs <geo json> <klasör> <tür>`: `doku.py` dört karoda çalışır (`DOKU_KARO`; tek parçada bellek 18 GB'ı
        aşıp bilgisayarı doldurdu), karolar birleşir. Launcher'ın otomatik indirme listesinde yok (`tools/launcher/vite.ts` `SKIP_DIRS`): Ultra'da gerekince ağdan iner.
      - Uçak gölgesi iki kat keskin (`SelfShadows.setTile` 2048).
      - Kamera uçağa boyuna göre yaklaşır (`gameRenderer.ts` `closest`, `camera.ts` `followMin`): F-100D 10,7 m, B-17E 20 m; tarayıcıda 30 m (`NEAREST`).
    - Almanya'nın ilk üçü ve yenilenen Il-28 (2026-12-27; kullanıcının görsellerinden, renk, yazı ve süsler onlardan): CL-13 Sabre Mk.6 (`cl13`),
      Batı Alman F-84F (`f84fde`), Doğu Alman Il-28 (`il28ddr`). Eski uçakların yükseltilmesi Sovyet Il-28'iyle başladı. Veriler ve kaynakları
      `specs.ts` tanımlarının üstünde.
      - Araştırma: `il28ddr` ← `j_nene`; `f84fde` ← `j_axial`, `j_swept`; `cl13` ← `ac_f84fde` ve ikisi; Sabre'nin AIM-9B'si `de_aim9b`.
      - Armalar (`liveries.ts`, `skin.ts` çizer, dokuya pişmez): `ddr59` (çekiç, pergel, başaklı eşkenar dörtgen), `brd` (beyaz kenarlı haç), `brd2`
        (CL-13: kolları dar, beyazı kalın). Kanattaki yeri gerekirse `ModelDef.wingMarkZ`.
      - Süslü boyalar görünüm oldu (kullanıcı, 2026-12-27): iki uçağın olağan boyası süssüz; görsellerdeki süsler sıradışı görünüm: F-84F'te
        Kızıl diş (`boya-kizildis`: köpekbalığı ağzı, göz, kırmızı çizgiler), CL-13'te Yaban arısı (`boya-yabanarisi`: sarı halka, kara dişler) ve
        Orman sisi (`boya-ormansisi`, 2026-12-28: yeşil-gri örtme, bayrak, kalkan arma; ad geçici, kullanıcı bakacak).
        Aşağıda "Boya görünümü". Sıradaki uçakların görsellerinde büyük süs varsa aynı yol: süssüzü olağan, süslüsü görünüm.
      - Batı Alman F-84F'in geometrisi ABD'ninkiyle bir, boyası kendi (`ozel_f84fde.py`); kanat uçlarının altında açılır iniş ışığı
        (`streakTipLamps`, eklemler `kapakFL`, `kapakFR`) yalnız onda.
      - Il-28 sıfırdan (`ILY_HULL`, `ilyWing`, `ilyTail`…; çıplak alüminyum `ozel_il28.py`; Düşük'te aynı oranlarla sade hâli). İki ülke aynı modeli
        ve dokuyu paylaşır: `bakedSkin` ve `cached` da `skinOf` okur, yoksa ortak dokulu uçak (Doğu Alman Il-28) oyunda boyasız kalıyordu. Takım
        gerçek boyda (`gearHeight` 2,48 → 2,30), kuyruk topunun yeri modele uydu. Bomba kapakları `bayL/R`, içindeki bombalar `bayBombs`, taret
        `taret0`. Kuyruğun çapraz izi bilerek soluk: oyunun gölgelendiricisi 30 m'de çizgileri ~1,6 kat keskinleştirir, boyayı vitrinde değil oyunda yargıla.
      - Sıradaki uçaklarda düzen (kullanıcı, 2026-12-27: "neden bu kadar uzun sürdü"): model ve 2K boya bitince yerel sayfada gösterilir, 4K ancak o
        beğenince pişer (tür başına ~25 dk; her düzeltmede baştan).
      - Düşük kalitede sade model (kullanıcı, 2026-12-31): bundan sonra yenilenen uçağın eski kod modeli silinmez, Düşük (`detail` 0) onu
        çizer, yeni model `detail` ≥ 1'de. Eski hâli olmayan yeni uçakta Düşük modeli eskiler kadar sade olur: 4–9 bin üçgen, 20 civarı
        çizim parçası. Bu tarihe kadar yapılanlar olduğu gibi kalır.
      - Çıplak metalde büyük renkli süsü olan uçak `models.ts` `TRIM_SKIN`'e eklenir (`skin.ts` `skFr`): uzaktaki keskinleştirme doygun rengin
        kıyısında söner. Kanal kanal keskinleştirme kırmızının çevresindeki metalde camgöbeği hale bırakıyordu. Bu uçaklarda arma uzaktan aşınmış
        da görünmez (`skWorn`): uzak okuma haçın kolunu dokudaki komşu parçayla karıştırıp griye çeviriyordu.
      - CL-13'ün modeli sıfırdan (`ornModel`; boyası `ozel_cl13.py`). Hücum kenarı yarıkları (`slat0L/R`) yavaş uçuşta ve sert dönüşte açılır
        (277 km/sa'te 0,98; 6,8 G'de 0,91; düz uçuşta kapalı).
      - F-86F (2026-12-28, kullanıcının F-86A-5 görsellerinden; ad ve uçuş verisi F-86F'nin): aynı model (`ornModel(true)`: kanat kökü önde dar,
        ek renksiz cam çerçevesi), aynı reçete (`ozel_cl13.py`, tür `sabre`): sade çıplak metal, ABD yazıları, burun kapağında 129. Sarı kuşaklar
        bilerek yok (kullanıcı), ayrı görünüm olarak da eklenmez. Askılar ana bacağın dışına alındı (0,4 ve 0,57). Japon F-86F-40 (`sabre40`)
        eski modelinde.
      - Metalde yer yansıması (`skin.ts` `skGround`): kıyı geçişi ve arazinin deseni yansımanın gördüğü alan kadar yumuşar. Tek örnekten okunan
        su çizgisi, dik yatan uçağın düz kanat altında sert kenarlı leke bırakıyordu.
      - Bot sırası (`commander.ts` `nextNationVehicle`): en iyi jetinden hızlı ve boş ağırlık başına itkisi en az %25 çok olan jet avcı sırayı atlar.
        Kural olmadan Alman botu iyi dalaş avcısına 116 bin yerine 176 bin puanda varıyordu; öteki ülkelerin sırası aynı kaldı.
      - Park eden uçakların birleşmesi (`parkedParts`): camlardan yalnız kimisinde `uv` varsa o atılır, yoksa parçalar birleşmiyor (Tu-14).
    - Almanya'nın sonraki üçü (2026-12-29; kullanıcının görsellerinden, veri kaynakları `specs.ts` tanımlarının üstünde): F-104G (`f104g`), G.91 R/3
      (`g91r3`), Doğu Alman MiG-19S (`mig19ddr`, model anahtarı `mig19`: Sovyet MiG-19S gelince aynısı). Almanya'ya MiG-21 yok (kullanıcı);
      Gepard görsellerini bekliyor. Ansiklopedide gizliler (`ENCYCLOPEDIA_SECRET`).
      - F-104G F-104A'nın `case`'ini paylaşır (`G` bayrağı: `STA_HULL_G`, geniş dümen, buz çözücülü burun borusu); motoru ve alevi aynı J79. Gövde
        askısında füze yan yana iki ray. Boyası `ozel_f104g.py`.
      - G.91 kendi askılarını taşır (`storeModels.ts` `Mount.own`, `models.ts` `OWN_PYLON`): yük takılınca ortak askı çizilmez. Boyası `ozel_g91.py`.
      - MiG-19S `nin*` işlevlerinden: ana bacak eğik eksende 112° katlanır (`takimLC/RC`; 90° ile kanada girmiyor), kanopinin arka kaportası sırt
        borusunun kesitine döner (`ninSpineSec`). İki RD-9B'nin alevi `nozzle.ts` `rd9`: ince, uzun, somon rengi. Boyası `ozel_mig19.py`: soluk satine
        alüminyum; haddeleme izleri güçlü olunca burun ahşap damarı gibi duruyordu.
      - Azami hızı belgelenen irtifada değil tropopozda tutturulan uçakta `vmaxAlt` 11.000 verilir (MiG-19S 10.000 m ile %1,7 hızlı çıkıyordu).
      - Dalaşta MiG-19S güçlü (4'e 4, 6 koşu: F-100D'ye 17–1, MiG-15'e 20–0, F8U-2'ye 9–2, F-104G'ye 4–2): itkisi ağırlığına göre çok yüksek,
        kanat yükü hafif. `clMax` 1,02 (kalkış ve iniş tutunması ayrı: `takeoffCl`, `flapCl`).
      - Ses üstü jetin yer hedefine saldırısı: taarruza en çok 270 m/sn ile girer (`attack.ts` `RUN_IN`; azami hızının %92'siyle 4 G'lik dalış dönüşü
        hedefin dibinde bitiyordu), pikede bombayı bırakma irtifasının 1,4 katında ve 45 m payla bırakır (`strike.ts` `fast`; zeminden kaçış
        bombadan önce araya giriyordu). `jet_yer` 6 koşu, taarruz: MiG-19S %23 → %100, F-104G %85 → %100; pike: bombalar MiG-19S'te 219 → 47 m,
        F-104G'de 491 → 44 m. Ses altı jetler ve pervaneliler aynı kaldı.
      - Araştırma panosunda (3. aşama) halef, yeri boşsa öncülünün satırında durur (`research.ts` `own`): çizgisi başka kartın ardından geçmesin.
        Yine de araya kart giriyorsa çizgi kartların arasındaki boşluktan döner (`linkPath`, 2027-01-02: Su-9 → Su-7B, MiG-17F'nin ardından geçip
        ona bağlıymış gibi görünüyordu). A-4B F9F-2'den, Su-7B Su-9'dan açılır (kullanıcı: ikinci nesil pervaneliye değil ilk nesil jete bağlı).
        Pano ülkenin ilk ses üstü uçağından üç yıl önce başlar (2027-01-01; 1965'te başlayan İngiltere'de boş açılıyordu).
      - Başarım eğrisi (`specs.ts` `perfCurve`) 16 km'de biter, orada hâlâ tırmanan uçakta tavanına dek sürer: öncesinde hepsinin tavanı
        ekranda 16.000 m görünüyordu (MiG-21, Su-7B, F8U-2, MiG-19; 2027-01-01).
    - Sovyetler'in beşi (2026-12-31; kullanıcının listesi ve görselleri, kaynaklar `specs.ts` ve `stores.ts` tanımlarının üstünde): Yak-23 (`yak23`),
      MiG-17F (`mig17`), MiG-19PT (`mig19pt`), MiG-21F-13 (`mig21`, eski uçurulamayan taslağın yerine), Su-7B (`su7b`). Listenin son ikisi
      Yak-28B ve Tu-4 aşağıda. Ansiklopedide gizliler (`ENCYCLOPEDIA_SECRET`, makaleler `makale/sovyet-jet.ts`); 4K'ları tamam.
      - Araştırma: MiG-15bis → MiG-17F → MiG-19PT → MiG-21F-13, Yak-9P → Yak-23, Il-10 → Su-7B; motor ve füze düğümleri `nationTech.ts` `su_*`
        (VK-1F, RD-9B, R-11F, AL-7F, R-3S). R-3S, AIM-9B'nin aynı sayılarıyla (gerçekte kopyası).
      - Modeller `models.ts` "sovyet ortak" bölümündeki işlevleri paylaşır (kesitten gövde, kökten uca kanat, içe katlanan takım). MiG-19PT, MiG-19S'in
        `case`'inden: yeşil radar başlığı, burun topu yok. Su-7B'de dört hava freni levhası (`airbrake2L/R`), eklemde `userData.k` açı çarpanı.
      - Lüle ve alev `nozzle.ts`: `vk1f`, `r11`, `al7`. MiG-21 ve Su-7'nin alevi turuncu, içinde birkaç soluk halka (kullanıcı pembemsi hâlini
        beğenmedi); MiG-19'un somon rengi onaylı, değişmez.
      - Arma: savaş sonrası yıldızı (`liveries.ts` ulus `su50`: beyaz kenarın dışında ince kırmızı çizgi); MiG-17F ve Yak-23'te kanat yıldızı yalnız
        altta (`lowerWingMark`, `MarkSpot.low`). Boyalar çıplak metal: ortak adımlar `tools/blender/metal_ortak.py`, uçağa özeli `ozel_mig17/19/21.py`,
        `ozel_su7b.py`, `ozel_yak23.py` (Kiril yazılar `yazi.mjs` → `yazi/yak_*.png`).
      - Hız ve tavan belgeye göre; art yakıcılı uçağın tavanı artık alevle hesaplanır (`tools/sim/tavan.ts`). Dalaş (4'e 4, 16 koşu): MiG-17F–F-86F 24–0,
        MiG-15'e 20–8, F-100D ile 2–3; MiG-19PT–F-104A 4–1, F8U-2'ye 3–38; MiG-21–F-104A 3–11, F8U-2 ile 16–14, F-100D'ye 13–24; Yak-23–F-80C 0–10,
        F-84G'ye 0–14 (iki 23 mm topu, 90'ar mermi). CL-13'ün füzeleri flare'i olmayan her jete ~60–3 (eskiden beri).
      - Yak-28B (`yak28b`, model `yak28`; 2026-12-31): art arda iki ana takım ve kanat ucu destekleri (yerde burnu yukarıda durur, tekerler ~3°'de kesilir),
        R-11'in `nozzle.ts` `r11` alevi, tek bölme (en çok 3 ton), taret ve füze yok, chaff var. Boyası `ozel_yak28.py`. Araştırma Il-28'den sonra (`su_r11`).
      - Tu-4 (`tu4`) ve B-29 (`b29`) aynı modelden (2026-12-31, `models.ts` "b29yeni" bölümü, `superfort(tu)`; kullanıcı: "oyunda B-29 varsa onun da modelini
        güncelle"): fark top namluları, arma ve veri. Dört taret eklemi (`kule0–3`, `t.aim`e döner), iki bomba bölmesi (`bayL/R`, `bay2L/R`), Fowler flapları,
        öne katlanan ana takım (`gearTuck.ts`, `gearMotion.ts`). Boya ortak: `ozel_tu4.py` (`doku.py` `STYLES` 'b29' ve 'tu4'); geometrileri bir olduğu için
        ikinci uçak birincinin saklanan haritalarıyla pişer. `MO['percin']`: büyük uçakta perçinin izi piksele göre soluklaşır (yoksa "fermuar" gibi).
        Tu-4'ün taretlerinde NR-23. Ağaçta Pe-8'den sonra; `tech.ts` `PATH_PARENT` Il-28'in öncülünü Tu-2'de tutar.
    - İngiltere'nin altısı (2027-01-01; kullanıcının listesi ve görselleri, kaynaklar `specs.ts` ve `stores.ts` tanımlarının üstünde): Venom FB.4
      (`venomfb4`, model `venom`), Hunter F.6 (`hunterf6`, `hunter`), Javelin FAW.9 (`javelin9`, `javelin`), Scimitar F.1 (`scimitar`), Lightning F.6
      (`lightningf6`, `lightning`), Buccaneer S.2 (`buccaneers2`, `buccaneer`). Ansiklopedide gizliler (makaleler `makale/ingiliz-jet.ts`); 4K'ları tamam.
      - Araştırma: Vampire → Venom, Sea Fury → Hunter → Lightning, Meteor F.8 → Javelin, Attacker → Scimitar, Canberra → Buccaneer (`tech.ts`
        `PATH_PARENT`). Düğümler `nationTech.ts` `uk_*`: Ghost, Avon 200, Avon 301R, Sapphire, Spey, ADEN topu, Firestreak, Red Top, AIM-9B, SRAAM.
      - Füzeler ısı güdümlü: Firestreak, Red Top, AIM-9B ve SRAAM (1974–77'de yalnız Hunter'da denendi, adında "deneme füzesi" yazar). Radar ve
        komuta güdümlüler (Fireflash, Bullpup, Martel) yok. Flare ve chaff kutusu hiçbirinde yok. Modelleri `storeModels.ts` `UK_MISSILES`.
      - Modeller `models.ts` "ingiliz ortak" bölümündeki işlevleri paylaşır (`ingNose`, `ingTail`, `ingFillet`, `ingCanopy`, `ingHole`, `ingLid`). Düşük
        kalitede her biri 5–6 bin üçgenlik sade hâliyle. Kısa ad (`abbr`) 12 harfi geçmesin: araştırma kartında kesiliyor ("Javelin FA…").
      - Lüleler `nozzle.ts`: `saph` (Javelin), `avonr` (Lightning). Javelin'in art yakıcısı gerçekte yalnız 6.000 m'nin üstünde işe yarardı; oyunda her
        yükseklikte yanar (bilinçli sadeleştirme).
      - Boya `ozel_<uçak>.py`. Ortak adımlar `metal_ortak.py`; gövdeden ayrı kabukları olan uçakta (Javelin'in motor gövdeleri) `MO['kabuk_ek']` ve
        `MO['disyuz']`, tek boyanın parlaklığını kısmak için piksel başına çarpan `KATMAN['parlak']` (radar başlığı ayna gibi çıkıyordu).
        `_aos` dokusunun mavi kanalı uçağın cilasına göre okunur (`skin.ts`): `liveries.ts` `finish: 'gloss'` uçakta çıplak metali, `'metal'` uçakta
        boyayı işaretler. Cilalı boyalı uçağın tarifinde `MO['cilali'] = True` ve `boya_parlak` ≈ 0,5 olmalı; unutulunca bütün gövde ayna gibi
        çıkıyor (Hunter, Venom ve Javelin öyle çıkmıştı). Mavi kanalın ortancası cilalıda 0 olmalı.
      - Gösteri boyaları sıradışı görünüm: Hunter'ın siyahı `boya-karaoklar`, Scimitar'ın deneme uçağı boyası `boya-deneysel`. İngiliz rozeti ve tek kuyruğun bayrağı oyunda çizilir (`skin.ts`); çift
        kuyrukta (Venom) bayrak dokuda. Dikey kuyruğu boyalı uçakta (Javelin) `finMarkY: 9` oyunun bayrağını kapatır.
      - Buccaneer bombardıman uçağıdır ama alçaktan taarruza da çıkar (`strikeDuty`, `missionFits`). Taarruzda hedefe gidip dönene dek ağır uçağın
        sınırları (55° yatış, 7° alçalma, kaçınma yok) kalkar: `aircraft.ts` `heavy`. Roketi ve Sidewinder'ı yalnız taarruzda listelenir; füzesini
        yalnız önünden geçen düşmana atar (`brain.ts`, `missileSnap`). G sınırı 5,5 (1965 mürettebat notları: hafifken 6, bombayla 5,45); 4 iken
        dalışa yatamıyor, bombalar 4 km öteye düşüyordu. Ölçüm (6'şar koşu): bomba 6/6, roket 5/6, uçaksavara roket 4/4 yıkım; iniş 24/24, yaralı 16/16.
      - Ölçüm (4'e 4, kayıp bizim–onların): Hunter–MiG-15 2–15, Hunter–MiG-17F 12–8, Venom–F-84G 0–14, Venom–MiG-15 3–6, Javelin–MiG-15 0–32
        (füzeler; flare'i olmayana karşı), Scimitar–MiG-15 (yalnız top) 16–22. 4 Javelin 6 B-17'nin ortalama 4,7'sini düşürür, 1,3'ünü kaybeder.
        Lightning (yalnız top): MiG-21F-13 33–30 (16 koşu), MiG-19S 17–2; Il-28 kolunu üsten 41 km önde 16/16 düşürür (8 kayıp).
      - Boyanan destek çubuğu destek kalır: `painted` (ve `hunTint`) `stayRod`'un `userData.stay` etiketini taşır; takım katlanırken çubuk gövdedeki
        ucundan bacağa yeniden uzanır (2027-01-01'e dek MiG-21, Su-7B, Yak-23, Yak-28B, B-29 ve Tu-4'te bacağa yapışık dönüyordu).
    - Japonya'nın ses üstü jetleri (2027-01-02, kullanıcının listesi): F-104J (`f104j`, model aynı adla; F-104G'nin geometrisi), T-2 (`t2`) ve F-1 (`f1`; ikisi
      tek kurucudan, `models.ts` `>>> t2`). Ansiklopedide gizliler (`makale/japon-jet.ts`). Yalnız erken erişimde.
      - Araştırma: F-86F-40 → F-104J → T-2 → F-1 (`PATH_PARENT`), motorlar `jp_j79`, `jp_tf40`, füzeler `jp_aim9b`, `jp_aim9e`. Kanat ucu tankı düğümü
        (`j_tiptank`) Almanya ve Japonya'da da görünür: F-104G/J'nin uç tankını açan tek düğüm odur, eskiden gizliydi ve tank hiç açılamıyordu.
      - F-104J bomba taşımaz. F-1 yedi askılı (750/500 lb, J/LAU-3, uçlarda Sidewinder); gemisavar füzesi yok. Üçünde de flare ve chaff atıcısı
        kaynaklarda yok: eklenmedi.
      - Dokular 2K ve masaüstü Ultra'sı için 4K (`public/ucak4k`; Blue Impulse dahil). Boya reçetesi ortak: `ozel_t2.py` (`doku.py` `f1` → `t2`). `DOKU_SUS=1`: T-2'nin Blue Impulse boyası (`boya-blueimpulse`, sıradışı).
        Hinomarular gölgelendiricide: `jp54` (F-104J; yalnız gövdede beyaz kenar), `jp71` (T-2, F-1; kanatta da).
      - Ölçüm: iniş 48/48; kalkış en ağır yükte 1.230–1.540 m; F-1 madene 5 × 750 lb, 76 roket ve pikeyle 4/4 yıkım. 4'e 4 (8 koşu, yalnız top; kayıp
        bizim–onların): T-2–MiG-15 0–9, T-2–MiG-17F 0–3, F-104J–MiG-21F-13 8–2 (F-104G 11–2: ikisi de dalıp geçer, dönüş savaşında zayıf).
    - Kolun yoldaki tırmanışı ve devriye (2026-12-25, yeni jetler; ölçüm `tools/sim/devriye_jet`):
      - Lider en iyi tırmanma hızının biraz üstünde tırmanır (`perf.vy` + 0,06 Mach; `groupClimb`), gazı %95'te tutar ve kol dağılınca kısar;
        kanat adamı liderden dik tırmanmaz, önce hızlanır (`limitFollow`). Yavaş tiplerle giden jet onların temposunda tırmanır (`jetsOnly`).
        F-100D kolu: 523 → 707 km/sa, dağınıklık 3,0 → 0,5 km. Eskiden düşman gelince Mach 0,4'te yakalanıyordu.
      - Devriye çemberi (2026-12-29, `intercept.ts` `patrolCircle`): jet, seçilen çemberi alevsiz güçle hız ve irtifa kaybetmeden dönemiyorsa
        daha geniş döner. F-104A/G ve F-100D 9 km'lik devriyede dönerken 5 km'ye ve 500 km/sa'e iniyordu (irtifaya varış 0/4 → 2/2).
      - Önlemede alevsiz hız `min(0,78; azami Mach × 0,88)`: en iyi tırmanma hızı denendi, A-4B ve F-84F Il-28'e hiç yetişemedi (16/16 → 0/16).
      - Hızlı ya da füzeli kol bölgesine 8 km daha yakın olanı da alır, kovaladığını 9 km açılana dek (bölgeden en çok 45 km) bırakmaz
        (`flightGroup.ts` `swift`). Üsse gelen Il-28'lere karşı Crusader devriyesi 0/12 → 12/12.
      - Beş jet planlayıcının en az yakıtıyla 25, 60 ve 120 km'deki devriyeyi bitirip %7–14 ile iniyor. Eski uçaklar birebir aynı.
    - Ölçümler (`tools/sim`): `yakici`, `yakici_sik`, `fuze`, `fuze_atis`, `fuze_teshis`, `jet_gecis`, `onleme_jet`, `bot_fuze`.
    - Hareket hâlinde ve sesli denetim: kayıt kipi çekimleri `src/rec/jetTakes.ts` (`jet_yakis` havada yakış, `jet_kalkis` gece kalkışı,
      `jet_sesduvari`, `jet_fuze`); çekimde alevi pilotun kararına bakmadan yanık tutan `forceBurner` yalnız kayıt kipindedir.
    - Yer hedefi görevlerinde planlayıcının yakıtı beş tipte de yetti (20 uçağın hepsi indi, %6–27 yakıtla).
  - Diğerleri: `world.ts` (mermi, bomba, flak, olaylar), `terrain.ts` + `maps.ts` (üç harita: Anakara, Takımadalar, Kanyonlar),
    `scenarios.ts` (oyuncuya görünmez; test, video kayıt ve ölçüm için koddan `game.loadScenario`), `campaign.ts`, `commander.ts` (rakip yapay zekâ).
  - **Kanyonlar** (2026-11-25, `mapKanyon.ts`; 2026-12-03'ten beri herkese açık. Erken erişim düzeni yeni haritalar için duruyor:
    `MapDef.earlyAccess` verilen haritada yalnız 3. seviye destekçi harekât başlatır ya da kaydını açar, ötekiler ana menüde önizler,
    başlatınca `game.showEarlyAccess` penceresi seviye yükseltmeye götürür): basamaklı platolar
    (820–1.300 m), kıvrılan derin ana kanyon (nehir, doğuda göl), yan kanyon labirenti, anıt vadisi havzaları (`monumentShare`: ~240 m
    alçak, kızıl kumlu, sık kaya). Kayalar (`sim/pillars.ts`): kaide yükseklik haritasında (`pedestalAt`), dik kaya ayrı model
    (`render/pillars.ts`; sim zemine katar: `groundLevel`, `footprintStats`). 2026-11-27'den beri Blender'da oyulmuş 9 çeşit
    (`tools/blender/kaya.py`: plan görünüşünde eklem hücreli yükseklik alanı, kopmuş kenar blokları, seyrek derin yarık, katman sekileri,
    oluk, kapak kayası, basamaklı etek → voksel birleştirme → ~1.500–2.800 üçgen + ~300 uzak; boya, normal, AO pişirilir). Sim biçimi
    modelden: `pillarShapes.ts` (üretilir; 64×64 daire uzayı yükseklik kalıbı ve uzak görünüş ağı), `Pillar.shape` (`pickShape`).
    Düşük: her yerde uzak ağ + 512 atlas; Orta 6 km / Yüksek 9 km içinde `public/kaya/kaya.glb` + 1024/2048 atlas ve normal (yalnız
    Kanyonlar açılınca iner). Yeniden üretim: `kaya.py` → `kaya_doku.mjs`, glb ve `pillarShapes.ts` kopyalanır; denetim
    `tools/sim/kaya_kalibi`. Çöl görünümü `biome: 'desert'`:
    kaya ve zemin piksel başına (`desertRock.ts`), zeminin girdileri dokulardan (aşağıda "Kanyonlar zemini"), ardıç ve adaçayı çalıları (`scenery.ts`).
    Önizleme `MapDef.preview` (sütunsuz; sütun listesi kurmak birkaç saniye). Düzleştirme aralığı `MapDef.flat`. Görüntü aracı
    `tools/sim/harita_bak`. Haritanın ötesi deniz değil, kaba çöl halkası (`render/terrain.ts` `desertOuter`: ~14 bin üçgen + kenar perdesi;
    iç kenarı kenar profilinin altında, kanyon ağzında boşluk kalmasın). Görünmez duvar (bütün haritalar): kameranın baktığı nokta
    harita içinde (`camera.ts` `apply`), haritadan çıkan uçağın dışa yönü içe çevrilir (`pilot.ts`; kenarı en çok ~1 km aşar,
    `tools/sim/harita_kenari`). Sim denemeleri (2026-12-03): ana üs yerlerinin %13–18'inin iniş-kalkış koridorunda sütun vardı (biri
    pistin 722 m yanında; `tools/sim/us_sutun`). Yer havuzu ve oyuncunun/botun üs yerleşimi `airbase.ts` `pillarsBlockBase` ile bunu
    almaz: üssün çevresinde (havuzda 3 km, yerleşimde 1,5 km) pistten 30 m yüksek sütun yok; pistin iki ucunda eksenden 900 m, 10 km'ye
    dek sütun pist sonundan %4 çizgisinin 120 m altında. `bestRunwayHeading` sütunlu koridoru yalnız başka çare yoksa seçer. Havuz yine
    ~110 farklı yer. Alçak uçuş ve sütun: yukarıda "Tırmanış gücüne göre engel". Bot harekâtında (`tools/sim/harita_harekat`, 180 dk × 3
    tohum) Kanyonlar Anakara'ya denk; iniş kazaları aynı. Radar gölgesi denenmedi.
    - Bitkiler (2026-12-01, `render/desertFlora.ts`, Blender `tools/blender/bitki.py` → `public/bitki/bitki.glb`): Orta/Yüksek'te
      Sonora türleri (saguaro, palo verde, kreozot, brittlebush, cholla…) ve platoda ardıç-pinyon-adaçayı (`sonoranShare`), öbekler
      `floraPatch`; tam / seyrek / sade kopya, uzaklık Ayarlar → "Bitki uzaklığı" (`FLORA_DIST`). Sütunlar 206 (eski kayıtlarda da).
      Doluluk (2026-12-02, kullanıcı: "Anakara dolu, Kanyonlar boş"): halkalar `rings` ile (yakında ince hücre, ötesinde 2× hücre ve 4×
      olasılık), uzun bitki katmanı platoda da ardıç/pinyon (ardıç ormanının dışında), çölde 4 ek çalı geçişi (`scenery.ts`, yalnız sık
      katman), uzak çalılar zemin dokusunda düzensiz benekler (`desertRock.ts` `dDesert`, kameradan 110–220 m'den sonra; üçgen yok).
      Sonora düzlüğünde küçük bitki ~1,8 kat sık, görünen çalılar ağırlıkta; nehir kıyısında (suyun 6–18 m üstü) kavak şeridi (`scenery.ts`
      `riparian`, yapraklı ağaç). Küçük bitki boyunun 140 katından (öbek otu 60, yucca/dikenli armut 100: sade kopyaları iyi seyrelmiyor) uzakta çizilmez (`CUT`).
      `FLORA_DIST` 0,6 / 1,8 / 6 (`shadow`: gölgenin açıldığı kamera uzaklığı çarpanı 0,65 / 1 / 1,8, `shadows.ts` `reach`).
      Bitki gölgesi (`plantShadow.ts`, yalnız Yüksek + Güneş gölgesi): sade kopyadan vekil (renk ve derinlik yazmaz, yalnız gölge haritasının
      yenilendiği karede görünür); yapraklı ağaçlar da. Yakın halka bitki uzaklığıyla büyür (`scenery.ts` `ringRadius`). Ölçüm (4×, telefon benzetimi; `dokum.cjs` tür başına üçgen): en ağır yer Orta 2,4 M, Yüksek 3,3 M, kare ≤ 10 ms.
    - Nehir: taban nehre ~1,5 km'lik eğimle iner (`mapKanyon.ts`); su derinliği işaretli ve piksel başına (yükseklik dokusundan,
      `terrain.ts` `DZ_FS`: `vWater = -h`; kıyı pikselin içinden geçer, merdiven yok). Çölde su altı da çöl rengi (genel kıyı rengi kıyıya
      mavi şerit sızdırıyordu); nehrin rengi gölgelendiricide (`WATER_FS` `body`). Su ile karanın karıştığı pay en çok 0,4 m derinlik.
      Kıyı çizgisi ve köpük (2026-12-16): çizgi 0,2 m derinlikte (yapı sınırıyla aynı yer); köpük kıyıya uzaklıktan çizilen ince, kırık
      bir çizgi. Eskisi derinliğe bağlı sabit yönlü şeritlerdi, çok düz göl kıyısında yüzlerce metrelik beyaz çizgiler oluyordu.
      Performans tuzağı: `LAND_FS` boyunca saklanan tek bir ara değer (ör. su bölümünde yeniden kullanılan `dzUv`) su olmayan manzarayı
      bile %13 yavaşlatır (ekran kartı süresi, 4K); derleyici aynı yazımlı hesabı da birleştirdiği için su bölümü kendi yerini başka
      yazımla hesaplar (`shUv`). Ölçüm: oyunun döngüsü durdurulup `EXT_disjoint_timer_query_webgl2` ile art arda çizim (±%1).
    - Erken erişim girişindeki "yapım aşamasında" uyarısı kaldırıldı (2026-12-02, kullanıcı).
  - **Yapraklı ağaçlar ve ladin** (2026-12-02, `render/leafTrees.ts`; `bitki.py ... agac` → `public/bitki/agac.glb`): bütün haritalarda
    Orta/Yüksek'te yakın halkanın ağaçları Blender modeli (meşe, ıhlamur, karaağaç; çöl dışında iğne yapraklılar ladin). Konumlar ve
    renk `scenery.ts` `gatherNear`'dan; uzak kopyalar seyreltmeyle değil ayrı kurulur (kalın kollar + yaprak kitlesi: seyreltme
    yaprakları yok edip kuru dal bırakıyordu). Ötesinde ve Düşük'te `props.ts` basit ağaçları. Telefon ölçümü (4×, orman): Orta
    8–12 ms, Yüksek 10–15 ms; üçgen +0,3/+1 M.
    - Yüzey (2026-12-27, `leafSurface.ts`): yaprak kitlesi düz yeşil balon gibi duruyordu; modelin kendi ekseninde üç yönden okunan
      yaprak, iğne ya da çıplak dal dokusu (açılışta üretilir), normali büker, tacın kenarını deler. Kışın yapraklılar çıplak dallı
      (`leafSeason`; halkadaki uzak taçlarda `groundTrees.ts` `vBare`), kar bükülmüş normale konar: yuvarlak öbek dokusu karla
      benekli top gibi görünüyordu.
  - **Rastgele başlangıç yerleri** (2026-11-10, `startSites.ts`): harekâtta ana üsler haritanın sabit yerlerinde değil,
    yüklü haritada uygun rastgele noktalarda (karada, pist sığar, koridor açık, şehir ve kenardan uzak; arazi değişmez).
    Her tarafın en yakın rakibi sabit yerlerdeki ortalamanın 0,6–1,5 katı, ortalama ±%15. Harita `startZones` verirse
    (Takımadalar: altı büyük ada) her taraf ayrı bölgede. Ana menü dizilişi önizlemede gösterir ("Yeni yerler"), oyun
    aynısıyla başlar (`game.newCampaign` `layout`). Uygun nokta havuzu harita başına bir kez, menüde dilimlerle kurulur.
    Ana menü arka planı, senaryolar ve ölçümler sabit yerlerde kalır. Haritanın sabit yerleri (`sites`) araziyi de
    biçimlendirir (ova, yol); değiştirmek eski kayıtları bozar. Kaya sütunlu haritada sütunu pistin yanında ya da
    koridorunda olan yer alınmaz (`pillarsBlockBase`, 2026-12-03). Kayıt pist yönünü kendisi saklar: kural eski kayıtları değiştirmez.
  - **Harita büyüklüğü:**
    - Seçenekler: Küçük 150, Orta 200 (varsayılan), Büyük 300 km.
    - Haritalar 300 km için çizildi (`MAP_BASE`). Küçükte büyük şekiller ve yerler ölçeklenir; yerel ayrıntı, pist ve
      şehir gerçek boyda kalır. 300 km arazisi birebir korunur (eski kayıtlar).
    - `MAP_SIZE`, `MAP_HALF`, `TERRAIN_CELL` canlı bağlardır: modül düzeyinde sabite kopyalama, kullanırken oku.
    - Izgara her büyüklükte 2048 hücre. Ayrıntı düzeyi mesafeleri ve parça boyu ölçeğe göre ayarlanır; çizim yükü
      büyüklükten bağımsız kalsın.
    - Senaryolar ve video kayıt kipi 300 km'dir.
  - **Olaylar:** `w.events` her kare önce ses (`audio/battle.ts`), sonra render tarafından tüketilir; render listeyi
    siler. Pencere açıkken (`game.ts` `windowOpen`) ikisi de iki karede bir çalışır, olaylar sonraki kareye kalır: birini
    tek başına atlama, olay ya iki kez işlenir ya kaybolur. Bu karelerde otomatik çözünürlük durur.
  - **Zaman:** `world.time` simülasyon saati: hızlanır; günün saati, üretim süreleri, skor ona bağlı. `world.playTime` gerçek oynanma süresi: ekrandaki sayaç, kayıt başlığı, günlük satırları (`fmtStamp`). Hızlandırma etkilemez, duraklatınca durur; `Game.tick` sayar, simülasyon adımı dokunmaz. Eski kayıtta `time`'dan sürer.
  - **Kimlikler:** Kimlik sayaçları dünyanın kendisinde (`world.ids`, `nextSimId`), kayda yazılır.
  - **Determinizm** (2026-12-20, çok oyunculu kilit adım): aynı tohum ve komutlarla simülasyon her motorda bit bit aynı.
    - Rastgelelik dünyanın tohumlu üretecinden (`sim/rng.ts`: `world.rng`, sfc32; `rnd`, `rand`, `gauss`, `pick`, `shuffle`).
      Simülasyonda `Math.random` yok. `new World(tohum)`: tek oyunculuda `freshSeed()`, eski kayıtta harekâttan türer.
      Tohum, üretecin durumu ve kimlik sayaçları kayda yazılır.
    - Simülasyon yalnız adımda (`world.step`) ve komutta (`world.run(() => …)`) rastgele sayı ve kimlik çeker. Oyuncu komutu,
      kurulum ve kayıt yükleme `run` içinde. Arayüz ve çizim simülasyonun üretecine dokunmaz (kendi rastgeleliği `Math.random`).
      Bağlam dışı çağrıyı bekçi yığın iziyle bir kez yazar: geliştirmede hep, derlenmiş oyunda `?simguard` ile.
    - `Math.sin/cos/tan/asin/acos/atan/atan2/exp/log/log2/pow/hypot` ve `**` simülasyonda yok, `sim/dmath.ts` (`dm.*`) var.
      Motorlar bu işlevlerde son bitte ayrışıyor. `+ − × ÷`, `sqrt`, `abs`, `floor`, `round`, `min`, `max`, `imul` kesin,
      onlar olduğu gibi kalır. `dm.*` yerel Math'ten yavaş: sıcak yolda trigonometri azaltılır (ör. `cos(atan2(y, x))` yerine
      `x / √(x² + y²)`), yavaş salınım `dm.wave` ile (ucuz sinüs, yalnız davranışta), pilotun denetim açıları `dm.acosFast` ve
      `dm.atan2Fast` ile (|hata| < 2,2e-8 rad), yoğunluk tablodan (`atmosphere.ts`).
      Arazi üretiminde yalnız sonucu değiştirmeyen önbellek (`maps.ts` `anakaraRow`): eski kayıtların arazisi bit bit aynı.
    - Simülasyon saat (`Date.now`, `performance.now`), ayar, `localStorage` ve `navigator` okumaz. Dil (`L()`) yalnız metne
      girer (takım, yapı ve kol adı, günlük; oyuncuların dili farklı olabilir): mantık metne bakmaz, özet metni saymaz. Sıralama
      her motorda kararlı; karşılaştırıcı tutarlı olsun (NaN ve rastgelelik yok). Gece Noel Baba için `sim/daylight.ts`'ten;
      açık olup olmadığını (`santa.enabled`: takvim, ayar) oyun yazar, rastgele sayı çekişini belirlediği için çok oyunculuda
      herkeste aynı olmalı. `world.playTime` yalnız gösterim.
    - Dünya özeti `sim/stateHash.ts` `stateHash(w)` (~0,2 ms). Denemeler: `tools/sim/ikiz.ts` (iki dünya ve kayıt-yükleme),
      `motorlar.mjs` (Node, Chromium, Firefox, WebKit) ve `dmath_dene`. Simülasyona yeni bir hesap eklenince ikisi koşturulur.
- **`src/render/`: Three.js.**
  - `gameRenderer.ts`: sahne ve senkron.
  - `camera.ts`: strateji kamerası (dokunuş: tarayıcı parmağın kalktığını her zaman bildirmez; ilk parmak basınca, ekranda parmak
    kalmayınca ve sekme gizlenince eski parmaklar silinir, `dropTouches`; `turn.ts` ve `planner.ts` haritası da; 2026-12-28, oyuncu
    bildirimi #111: tek dokunuş haritayı döndürüyordu); `director` kancası sinematik kayıt içindir. Takip kamerası uçağın o karede aldığı yol kadar onunla
    gider, kalan arayı kapatır (2026-12-25; önce yalnız arayı kapatıyordu, 320 m/sn'de 31 m, 4×'te 126 m geride kalıyordu).
  - `effects.ts`: iki ponpon katmanı var: ışıkla gölgelenen duman/ateş ve ışıktan etkilenmeyen parlama.
    Gerçekçi duman ve patlama (2026-11-21):
    - Duman izi mesafeyle atılır (`trail(kaynak, yuva, …)`, her karede çağrılır): kaynağın son topağından eşit
      aralıkla, topaklar üst üste biner (eskiden saniyede 10 topak: 100 m/sn'de 10 m arayla boncuk dizisi). Aralık topak
      boyuyla orantılı, çağrı başına en çok 6. Kaynaklar: uçağın yangını ve motorları (`gameRenderer.ts` `damageSmoke`,
      yuvalar), düşen parça (`wreck.ts`), sac parçası (`Debris`), roket. Yeni duman kaynağı da `trail` kullanmalı.
    - Alev her karede: küçük beyaz çekirdek, hava akımıyla geriye uzanan yırtık iki dil, dumanın içinde soluk parıltı.
      Parçacık doğrultusunda uzar (`stretch`, `dir`; yoksa hız: kıvılcım çizgisi). Renk saniyeyle soğur (`cool`).
    - Havada infilak evreli: flaş, karışık renkli ateş topu, kıvılcım çizgileri, ateşin aydınlattığı ve uçuş yönünde uzayan,
      yarım dakika asılı kalan bulut (olay uçağın hızını taşır, `airExplosion` `vel`). Yanan sac parçaları (en çok üç) ince
      duman kolları çizer.
    - Flak bulutu bombardıman uçağı boyunda, 16–24 sn asılı kalır (eskiden 2–3 sn). Yere çakılan uçak 30–60 sn yanar
      (`burn`; alev ve rüzgârla yatan sütun; uzaktan bakışta büyür; suda yanmaz).
    - Kalıcılık kaliteye bağlı (`persist`: Yüksek 1, Orta 0,7, Düşük 0,4): parçacık sınırı yeni efektlere yer bıraksın.
    - Yer patlaması (2026-12-11, kullanıcı: "patlamalar ve dumanlar toz bulutu gibi"; `groundExplosion(pos, size, vis, fuel)`): eskiden
      parçacıkların ~%60'ı toz rengiydi, duman 5–8 sn'de kayboluyordu. Şimdi kısa ateş topu, koyu toprak dilleri (taç: her dil hız
      yönünde uzayan üç topak, yerçekimiyle düşer; çölde kızıl toprak), kara-kahverengi duman sütunu (8–12 sn), soluk toz halkası,
      Yüksek ve Orta'da asılı pus. Suda (`terrainHeight < 0`) beyaz su sütunu ve buğu (`waterBurst`). Uzaktan bakışta toprak ve duman
      büyür (√vis × 0,85, en çok 3 kat). Çakılma yakıt ateşi ve kara duman; yangın dumanı yoğun kara, griye açılır; flak kara başlar
      griye döner. Işıklı katmanda topağın alt yüzü koyu, doku lekeleri belirgin (`fxShader`; bulutlar etkilenmez).
      Ekranı kaplama (48 bombalık akın, 26. sn, 900 m'den; scratchpad `efekt/olc.cjs`): Düşük 0,40 → 0,20 kat, Orta 0,39 → 0,48,
      Yüksek 0,46 → 1,06. Çekimler `efekt/cek.cjs` (sabit yer, tohumlu, yaşa göre kare).
    - Krater, yanık izi ve ateş ışığı (2026-12-11, `scorch.ts`): bomba yerde krater bırakır (koyu çukur, toprak dudağı, ışınsal
      saçılma; yarıçap etki yarıçapının 0,55'i), çakılan uçak is lekesi; suda ve dik yamaçta iz yok. Her iz araziye serilen 5×5
      ızgara, hepsi tek ağda halka arabellek; ömrü dolan iz gölgelendiricide söner ve ekran dışına atılır. Sayı ve ömür kaliteye
      bağlı (Yüksek 240 iz / 8 dk, Orta 140 / 5 dk, Düşük 70 / 3 dk; oyun saati). Logaritmik derinlikte polygonOffset işlemediği
      için iz zeminden 0,45 m, hava üssünün 1,5 km'sinde 1,3 m yukarıda (pist ve apron betonunun üstü; `scorch.lift`, renderer
      verir). `GroundGlow`: patlamada bir an, enkaz yangınında titreyerek zemini turuncu aydınlatan eklemeli ızgara; gece
      belirgin, gündüz soluk (`archNight`); yalnız zemin. Yıkılan yapıda krater yok, çöken binanın açık gri tozu (`collapse`).
    - Enkaz kutu değil, bükük sac (`shardGeometry`, renkli). Görsel denetim scratchpad `hasar/cek.cjs` (tür başına çekim,
      `PORT`/`OUT` ile eski kodla), ölçüm `hasar/olc.mjs` (eski ve yeni derleme aynı koşuda).
    - Uçaksavar namlu alevi ve iz mermisi (2026-12-23): sim her atışı sayar (`AAMount.shots`, kayda yazılmaz), mermi yuvasını,
      sırasını ve anını taşır (`Bullet.mount/shot/born`). Alev o karede atılan her mermi için ateşleyen namlunun ucundan
      (`StructureView.muzzleAt`; çok namlulu silahta sırayla ya da `structures.ts` `FIRE_ORDER`), biçimi ağız düzeneğinden
      (`MUZZLE_DEVICE`: fren gazın çoğunu iki yana atar, gizleyici alevi kısaltır; yeni silahta ekle).
      Üçüncü sürüm (2026-12-24, kullanıcı: "çok basit, modellere uymuyor"): alev ve duman üç boyutlu gaz hacminden önceden çekilmiş
      kareler (`tools/efekt/namlu_patlama.py`, Blender'ın python'uyla → `src/render/doku/namlu_alevi.webp`, tek kanallı 2048 atlas,
      130 KB; sıra `effects.ts` `BLAST`). 45 mm ve üstünde loblu ateş topu (6 kare alev, 6 kare duman; içeriden soğur, kendi gölgesi
      var), altında küçük, girdaplı ve kenarı yırtık alev ile ince duman (düz ve sivri diller "çizgi film gibi" bulundu). `MuzzleFlashes`: kare kameraya döner, zamanla akar (iki kare karışır), namlu
      kameraya dönünce önden kareler; ışık dokuda hep üstten (sola bakan kare dikey aynalanır); duman genişler, ileri savrulur, rüzgârla
      kayar. Ölçüler çapa göre (`MUZZLE_STYLE`, 12,7–128 mm; uzaktan `vis` ile en çok 4 kat). Alevin rengi (`flashRamp`) 1 dolayında
      tutulur: ton eşlemesi daha parlak turuncuyu karda pembeye soldurur; soğuk ucu kırmızı değil kehribar, kenarı yarı saydam.
      Hücreler küçültmede (mip) birbirine sızmasın: ışık kanalı örtüyle çarpılı (boş yer sıfır) ve gölgelendirici hücre kenarını söndürür;
      sızıntı alevin çevresine ince kırmızı bir çerçeve çiziyordu. Çizgi kıvılcım yalnız ağır topta. Atış topu ve mevzisini aydınlatır (`arch.ts` `muzzleGlow`:
      tek ışık, son güçlü atış). Eski sürümler (elle çizilmiş diller) basit kaldı; Mantaflow simülasyonu da denendi, biçimi yönetilemiyor. İz mermisi aynı namlunun ucundan
      çıkıp 0,4 sn'de sim yoluna oturur (`gameRenderer.ts` `tracerShift`; sim mermiyi çukurun 2,5 m üstünden atar,
      `AASite.gunPoint`): çizilen iz namlu ekseninden ortanca 2 cm sapar (eskiden ~0,5–1 m). Ağır top mermisi (flak) havada
      çizilmez (gerçekte de iz bırakmaz). Yeni doğan parçacık ilk karede en çok ömrünün üçte biri kadar yaşlanır: 0,05 sn'lik
      parlama 4×'te ve düşük kare hızında da bir kare görünür (eskiden çizilmeden sönüyordu). Deneme: scratchpad
      `namlu/ates_dene.cjs` (silah, kalite, `bekle`: atış karesi), `namlu/iz_olc.cjs` (iz ile namlu ekseni arası).
  - **Uçak hasarı görselleri** (2026-11-21):
    - Parçalanma: `world.ts` `breakup` olayı (havada infilakta bütün parçalar, "kanat koptu"da o kanat, gövde dağılınca ya da
      kumanda kaybında bazen kuyruk). Uçağın kendi modeli `models.ts` `fractureModel` ile dört parçaya bölünür (gövde,
      kuyruk: boyun arka %30'u, sol ve sağ kanat motorlarıyla; üçgen ağırlık merkezine göre, köşe öznitelikleri paylaşılır:
      Blender dokulu model kendi boyasıyla kırılır). Kanadı ya da kuyruğu kopan uçağın görüntüsü parçalara bölünür, kopan parça
      ve eklemleri gizlenir (`gameRenderer.ts` `breakView`). Eklem, menteşesinin değil üçgenlerinin çoğunun düştüğü parçaya aittir;
      iki kanada birden yayılan eklem (kanat ucu tankları, F8U'nun kalkan kanadı) ikiye bölünür (`jointPart` 'split'). Kopan kanat flabını,
      ucundaki tankı, askısını, bombasını ve füzesini de götürür (`tearStores`, `WreckView.spawn` `extra`; 2026-12-25'e dek bütün
      uçaklarda bunlar havada asılı kalıyordu). Denetim scratchpad `nesil2/araclar/kirilma.cjs`, `eklem_liste.cjs`. Düşen parçalar `wreck.ts`: ağırlık merkezi çevresinde döner,
      parçaya göre hava direnci (gövde ~100 m/sn, kanat yaprak gibi), yanarken alev ve duman, yere çarpınca patlama ya da toz.
    - Duman ve alev gerçek yerinden (`gameRenderer.ts` `damageSmoke`): motor yangını ve hasarlı motor kendi egzozundan
      (`emitters`, motor başına), depo yangını ve sızıntı kanat kökünden.
    - Flak ve kendini imha eden mermi parçası uçakta kıvılcım ve bazen küçük parça bırakır (`world.ts` `markSplash`; eskiden
      flak hasarı hiç görünmüyordu). Bataryanın isabet ettirdiği ve düşürdüğü uçak sayısı panelde (`AASite.hits/kills`, kayıtta).
  - `atmosphere.ts`: gök kubbesi, güneş, yükseklik sisi (three.js sis parçalarının yerine). Kendi `onBeforeCompile`'ı
    olan malzeme `linkAtmosphere` çağırmalı, yoksa sisi bozulur.
  - `clouds.ts` (2026-12-13, kullanıcı onayladı: "yukarıdan bakınca daha güzel bulutlar"): bulut başına öz gölge. Her parçacık
    bulutunun tabanda oturan yarım elipsoidini taşır (`cShape`: merkeze göre yer, yatay ve dikey yarıçap; stratokümülüste yatay
    yarıçap eksi, sirrüste 0 = gölgesiz); piksel başına güneşe doğru bulutun içinde kalan yol (`cLit`, alçak güneşte ışık daha derine
    işler). Parçacığın küre normali yalnız yarı payda (tam payda alttan her parçacık kabarcık gibi parlıyordu). Kümülüsün çekirdeği
    iri gürültüyle delinmez, ortada kubbenin alt yarısında iri bir çekirdek parçacık var (sayı üretecine dokunmaz; küçük bulut halka
    gibi kalıyordu). Yer gölgesi parçacıklardan çizilir (`buildShadow`, Yüksek 2048, Orta 1536). Yük eskisinden az (telefon boyunda
    bulutun payı 0,25–0,80 → 0,13–0,45 ms, masaüstü kartı). Denetim scratchpad `grafik/bulut_bak.cjs` (yukarıdan, alttan, akşam),
    `bulut_olc.cjs` (bulutlu/bulutsuz kare).
  - **Işık efektleri** (2026-12-27, kullanıcı: "bulutların arasından gelen god rays gibi şeyler … orta grafikte kalkması ya da ışık
    seçeneğini düşürenlerde kalkması gibi"): Ayarlar → Grafik → Işık efektleri (`settings.graphics.light`; eski `bloom` ayarı çevrilir):
    Kapalı / Sade (yalnız parlama) / Tam (parlama, huzme, pus). Yalnız Yüksek ve Ultra'da; Orta ve Düşük'te kendiliğinden yok, ayrı
    "huzmeyi kaldır" düğmesi yok. Bilgisayarda Tam, dokunmatikte Kapalı başlar. Yeni ışık ya da hava efekti de bu ayara bağlansın
    (`gameRenderer.ts` `glowOn`, `airOn`).
    - Huzmeler (`shafts.ts`): ekranın en çok 300 satırlık küçük kopyasında 36 adım, bulut gölgesinin haritasından. Sonuç çevresinden
      farktır (ortalaması sıfıra yakın): açık gökte ve uzakta perde gibi pus eklemez. Bulut aralığı tül gibi ince bulutla bölünür
      (yoksa havada yalnız koyu sütunlar kalıyordu). Güneşe bakınca yelpaze, yukarıdan bakınca yere inen şerit; kameranın dibindeki
      4 km ve alçak güneşte yukarıdan bakış sayılmaz (ekranı boz perde kaplıyordu). Yarıklar 0,5–2 km (`GAP`): dar olunca uzağa
      bakan ışın onlarcasını kesip huzmeleri siliyordu. Gücü dakikalar içinde 1,8 ile 5,8 arasında gidip gelir (`shaftStrength`):
      ara ara belirgin, çoğu zaman hafif. Denerken gücü `shaftStrength` ezilerek en yüksek anında bak. `clouds.ts`'i içe aktarmaz (döngüsel): `cloudU` `Bloom` ile verilir.
    - Sabah pusu (`mist.ts`): harita başına 256² doku (vadi tabanı, yoğunluk, desen); 3.00–8.24 arası, akşam ve gece hafif. Bütün
      sisli malzemelerde (`atmosphere.ts` `atmoMistAmount`), en çok dörtte üç örter, kamera uzaklaşınca azalır. Hangar sahneleri aynı
      malzemeleri çizdiği için yalnız oyun karesinde açılır (`show`).
    - Alçak güneş (`atmosphere.ts` `KEYS` 6° ve 15°): sabah ve akşam zemin daha aydınlık. Ağaç taçlarında `softSun`: dik yüz ufuktaki
      güneşte fosforlu yeşil parlıyordu.
    - Maliyet (masaüstü kartı, 1920×1080): Sade +0,25 ms, Tam +0,2 ms daha.
  - **Rüzgâr** (2026-12-27, `groundMaterial.ts` `gWind`; `QUALITY.life` 2: Yüksek ve Ultra): yazın çayır ve ekinde esintiyle yürüyen
    açık dalgalar, kışın karın üstünde akan ince kar tülleri. Kum ve sürülmüş tarlada yok; 5 m'lik pikselden uzakta söner.
  - **Canlılık** (2026-12-27; `QUALITY.life` 0 / 1 / 2): `birds.ts` kuşlar (tarlada karga, kıyıda martı, kanyonda kartal, kaz katarı,
    belediyede güvercin; patlama ve alçak uçak ürkütür; "Ağaç, kaya ve yerleşimler" kapalıysa yok), `hearth.ts` baca dumanı ("Duman ve
    patlamalar" kapalıysa yok; yeni ev modelinin bacası kendiliğinden tüter), gece göğü (`DOME_FS`: Samanyolu, ay, kayan yıldız; kış
    gecelerinin ~%45'inde kuzey ışığı). Yalnız görüntü, simülasyon bilmez. En çok iki çizim çağrısı.
  - **Hava olayları: yağmur ve değişen gök** (2026-12-31, kullanıcı isteği: kış etkinliği kalkınca ambiyans; "ince ince yağacak, bulutların
    rengi yoğunluğu her yerde aynı olmayacak"). Yalnız görüntü ve ses, simülasyon bilmez:
    - Hava alanı `weather.ts`: haritanın üstünde rüzgârla akan üç gürültü katmanı (60, 21 ve 8 km'lik hücreler, 8–18 m/sn). Bir yerin 0..1
      değeri oradaki bulutun doluluğunu, boyunu ve koyuluğunu, yağışı (`rainOf`) ve ıslaklığı (`wetAt`: yarım dakikada ıslanır, ~4 dakikada
      kurur) verir; eşikler `WX`. Yağmur bu yüzden hep koyu bulutun altında. Dünya zamanından ve harekâtın kimliğinden hesaplanır: kayda
      yazılmaz, odada herkes aynı havayı görür. Ekran kartı aynı alanı kendisi okur (`WX_PARS`, `CLOUD_STATE`): işlemcideki karşılıklarıyla
      (`at`, `cloudState`) birlikte değişmeli. Bir yerde zamanın ~%22'si yağmurlu, bir yağış ortanca 11 dk; yağışlı sürenin ~%58'i ince, %27'si
      orta, %15'i sağanak (yağış aralığı 0,58–0,80; 0,70'te bitince sağanak %43'tü, kullanıcı ince yağmur istedi).
    - Nerede yağar (`game.ts`, `weather.allowed`): harekâtta ve kış görünümü olmayan haritada; mevsim (`xmasSeason`) sürerken yalnız sandbox
      maçında (kullanıcı kararı 12-31: "kış haritalarında yağmur olmasın"; mevsim bitince bütün normal haritalarda). Ana menü, senaryo ve
      video kaydında yok; deneme için `renderer.bringRain(0.8)` (sağanak; 0,705 normal, 0,66 ince, 0,57 yağmursuz kapalı).
    - Bulutlar `clouds.ts`: dördüncü tür yağmur bulutu (taban 1–1,4 km). Kamera tabanın 900 m üstüne çıkınca yağmur ve kapalı gök kalkar
      (`look`), yağmur bulutları seyrelir: harita okunur kalır. Güneş kameranın üstündeki bulutun boşluğuna göre açılıp kapanır (`lightAt`,
      saniyede on kez). Bulutların yere gölgesi tek dokuda (`cloudShade.ts`, 2,5 sn'de bir çizilir; çizim başına ekran kartında 1–3 ms).
      Bulut güneşi keserken altındaki gök ışığı artar (`atmosphere.ts` `SHADE_FILL`, `cloudFill`): yoksa yağmursuz kapalı hava sağanaktan
      karanlık, toprak simsiyah oluyordu. Sıra güneşli > kapalı > sağanak kalmalı; `cloudFill` tam 0 yalnız hava olayları kapalıyken (eski gök).
      Sağanakta (yağışın üst yarısı) gök, pus, ışık ve bulutlar ayrıca koyulaşır (2027-01-01, kullanıcı isteği; `atmosphere.ts` `s`,
      `CLOUD_STATE` z 1,3'e dek): yoğun pus göğü ince yağmurdakinden açık gösteriyordu. İnce ve orta yağmur değişmedi.
    - Damlalar `rain.ts`: dünyaya oturmuş iki kutuda ince çizgiler (yakında çarpacak bir şey yoksa çok soluk: kullanıcı kuralı), yüzeyde sıçrayan
      damlacık ve halkalar, saçaktan ve kanat ucundan damlayan su, yalnız Yüksek'te uzaktaki yağmur perdeleri. Hepsi gölgelendiricide; zaman
      gerçek saat (4×'te hızlanmaz).
    - Yağmur haritası `rainMap.ts`: bakılan yerin tepeden derinlik haritası (kenar 70–300 m; Yüksek 512², Orta 320²): damla neye çarpar, neresi
      kuru, saçak nerede. İki parça (2027-01-01, kullanıcı: "yansıma uçağı çok takılarak takip ediyor"; eskiden hepsi saniyede altı kez
      çiziliyordu): duranlar bakış kayınca, yoksa 3 sn'de bir çizilip saklanır; kımıldayanlar (uçak; `StructureView.turning`: anten, top,
      mesafe ölçer) ekranda seçilecek kadar kımıldadıkları her karede saklananın kopyasına eklenir. Yerdeki uçak park edenlerin birleşik uzak
      görünüşüyle girer (`userData.whole`: 44 yerine 2–3 çizim, işlemcide 1,0 → 0,13 ms). Bakılan uçak hep hücrenin aynı yerine oturtulur,
      okurken aradaki fark eklenir (`rmOff`, `rmFix`, `rmSet`): yoksa yansımanın kenarı her karede başka hücrelere düşüp kıpırdıyor. Haritayı
      okuyan yeni kod `rmTop` ya da `rmSet` kullanmalı.
    - Islak yüzey `wet.ts`: zemin, yapı, uçak, top, ağaç malzemelerinin ayrı sürümü (`snowQ` onlar basamağı 1–3). Yeni malzeme `wetMark` ve
      `wetKey` ister. Kuru havada gölgelendiricide fazladan iş yok; yağmur yaklaşınca geçilir, kuruyunca dönülür. Islak sürümler maç
      başladıktan 8 sn sonra arka planda hazırlanır (`gameRenderer.ts` `compileSurfaces`): bir seferde birkaç ms'lik iş, aynı anda en çok üç
      derleme. Hepsi tek karede istenince telefon benzetiminde 1,2 sn (Orta) ve 2,3 sn (Yüksek) donuyordu, şimdi en uzun kare 44 ms. Kalite
      değişince kar ayrıntısı da aynı yolla geçer: yeni yüzey sürümü topluca derletilmemeli.
    - Hareketli uçağın üstündeki su (2027-01-01, kullanıcı: "fazla büyük, fazla tane tane; hız arttıkça azalmalı"; `wet.ts` `wtBody`): dururken ve
      takside küçük damla, kalkışta kuyruğa uzanan ince solgun iplikler, 160 m/sn üstünde yalnız ıslak parlaklık. Hız en yakın altı uçağın
      kaydından (`wetAc`, 30 m içi; duran uçak da yazılır), kaydı olmayan uçak hızlı sayılır. Top ve araç hızdan etkilenmez (`wetBodyVs(false)`).
    - Ayar Grafik → "Hava olayları" (`WEATHER_FX`: Yok / Sade / Orta / Yüksek; kalitenin izin verdiği en çok `WEATHER_MAX`): Sade yalnız çizgiler,
      bulut ve koyulaşma; Orta birikinti, sıçrama, akan su; Yüksek yansıma, halkalar, uzak perdeler. Pil tasarrufunda kapalı.
    - Maliyet (telefon benzetimi, ana iş parçacığı kare başına, yok → sağanak): Düşük 4,0 → 4,3 ms, Orta ~9,5 → 10,3 ms, Yüksek ~7 → 8,2 ms; 8
      uçak yağmurda takside 7,9 → 8,9 ms. Ekran kartı (3376×1560): Yüksek 3,4 → 4,3 ms, Orta 2,3 → 2,6, Düşük +0,05. Kullanıcı kuralı: maliyet
      görüntüden kısarak değil, boşa giden iş bulunarak düşürülür.
    - Denemeler scratchpad `yagmur/`: `gor.cjs` (sayfa ve çekim), `tel2.cjs` (telefon: profil, harita çizimi, taksi), `basolay.cjs` (maç başındaki
      yavaş kareler), `ses_kayit.cjs` (oyunun ses çıkışı ve düzeyi).
  - `bloom.ts` (2026-12-13, parlama ışığı): yalnız Yüksek ve Ultra'da, Işık efektleri Sade ya da Tam iken (dokunmatik cihazda kapalı
    başlar; `EXT_color_buffer_float` yoksa kilitli: `device.hdr`; video kaydında yok). Sahne ekran boyunda, 4 örnekli, yarım kayan
    noktalı hedefe çizilir. Hedef three.js'e XR hedefi diye tanıtılır (`isXRRenderTarget`): malzemeler ton eşlemeyi ve sRGB'yi ekrandaki
    gibi kendileri yapar, gölgelendiriciler aynı kalır, parlama kapalıyken görüntü birebir aynı. Işık alfada taşınır ("1 + fazla"):
    - Opak yüzey, ton eşlemeden önceki en parlak kanalının `GLOW_FROM`'u (1,5) aşan kısmını alfaya ekler (`atmosphere.ts`
      `tonemapping_fragment`; gök kubbesinde güneş diski ve ay). Sis ve önündeki saydam yüzey (duman, bulut) bunu karışımla
      kendiliğinden azaltır. Güneşteki beyaz duvar ve kar ışımaz; metalin parlak noktası, deniz pırıltısı ve güneş ışır.
    - Işık kaynağı olan saydam katmanlar (ateş katmanı, iz mermisi) ikiz çizimle ışır (`glowTwin`, `glowTwinMaterial`): ışığının
      `fxGlow` payını (gündüz 0,2, gece 0,6; `setFxNight`) alfaya yazar. Toplamaz, en büyüğünü tutar: patlamada üst üste binen
      parçacıklar beyaz bir top yapıyordu. Yeni ışık kaynağı da ikiz alır.
    - Yere düşen ışık lekesi (ateşin yer aydınlığı, lamba havuzu) `additiveNoGlow` kullanır: toplamalı karışım alfaya kaynak
      alfasının karesini ekler, leke bütün dörtgeniyle ışıyordu. Yeni toplamalı ışık lekesi de bunu kullanmalı.
    - Süzgeç yarım çözünürlükte (parlaklıkla ters ağırlık: tek piksellik pırıltı yanıp sönmez), 1/32'ye dek küçültülüp büyütülür;
      ekrana en parlak kanala göre yumuşak doyumla eklenir (hale beyaza değil kendi rengine doyar). Geçişlerin gölgelendiricileri
      yükleme ekranında derlenir (`prepare`). Takılma önerisi Yüksek'te önce parlamayı kapatmayı önerir (`perfWatch.ts`).
    - Yük (ekran kartı zamanlayıcısı, masaüstü kartı): 1688×780'de +0,26–0,53 ms, 1920×1080'de ~+0,4 ms. Denetim scratchpad
      `grafik/parlama_bak.cjs` (uçak, gün batımı, üs), `parlama_ates.cjs` (ateş, patlama, iz mermisi), `parlama_olc.cjs` (hedefteki
      fazlanın dağılımı), `parlama_sure3.cjs` (ekran kartı süresi; duvar saatiyle ölçüm bu makinede çok gürültülü).
  - `arch.ts`: yapı yüzeyleri tek gölgelendiricide yordamsal (doku dosyası yok). İnce ayrıntı `aFade` ile yalnız
    yakında hesaplanır; yeni desen de böyle sönmeli (uzakta hem kıpırtı hem maliyet olmasın). Çeşme ve havuz suyu (`SURF.water`) cam
    gibi yansıtır ama gece pencere gibi yanmaz (2026-12-16; suyun bir kısmı sarı parlıyordu).
  - `lamps.ts`: yapı ışıkları (kameraya dönük lambalar, yerde ışık havuzları). Akşam `archNight` ile yanar; gündüz
    üçgenleri çöker, maliyeti yok.
    - Uçak ışıkları (2027-01-01, kullanıcı: "fazla göze batıyor"): `lampB` uçak lambasını ayırır. İniş farı yönlü (önden yumuşak ışır, yandan
      pırıltı, üstten ve arkadan yok), yerde ileri uzanan sönük huzme (`LampSet.beam`; gücü `lampU.beamK`; araları 4 m'yi aşan farların her
      birine ayrı huzme). Huzme eklemeli: alttaki rengi çarpan karışım gece asfaltında koyu mavi çıktı. Seyir lambasının camı gündüz söner
      (`propU.navLit`). Eskiden far her yönden, kanadın içinden de görünen beyaz bir top, yerdeki ışık kopuk bir daireydi.
  - `structures.ts`: hava üssü, uçaksavar, radar, fabrika.
    - Görünümler ertelenir (2026-11-21, `gameRenderer.ts` `syncStructures`): ağır görünüm (`StructureView`) yalnız görüşteki ve
      ekranda `viewMinPx`'ten (CSS px yarıçap; ana menüde 8, oyunda 3) büyük yapıya kurulur, yakından uzağa, kare başına ~6 ms
      bütçeyle (en az bir); dünya bağlanınca ilk eşlemede görüştekilerin hepsi. Takım halkası (`structureRing`) ve etiket her
      yapıda baştan. Yeni ya da taşınan yapı komşularını yeniden oturtur (`regroundNear`). Video kaydında hepsi baştan kurulur.
      Eskiden ilk karede bütün yapılar kuruluyordu: menü ve harekât başı telefonda saniyelerce donuyordu.
      Kurulum süresi (2026-12-12): `ArchBatch` parçayı tek geçişte kurar, birim geometrinin (BOX, CYL…) köşeleri önbellekte
      (`arch.ts` `flatOf`; birim geometriyi yerinde değiştiren konumun `needsUpdate`'ini vermeli). Üs masaüstünde, Düşük: 131 → 82 ms,
      kışlı 214 → 125 ms.
    - Kaldırılan görünüm bırakılır (2026-12-11, oyuncu bildirimi #83; `StructureView.dispose`): dünya değişince (harekâttan çıkış,
      kayıt açma), yapı taşınınca ya da yıkılınca, itfaiye seviye atlayınca; çukur, tesis ve top yuvaları yeniden kurulurken de
      (`arch.ts` `disposeOwned`). Kendi geometrisi `userData.owned` taşır (`ArchBatch.build`, `LampSet.build`); önbellekteki ortak ağ
      (`fireVehicles.ts`, `traffic.ts`) `owned = false`. Görünüme önbellekten ortak geometri alan yeni parça eklenirse onu da böyle
      işaretle. Eskiden her çıkış ve açılışta üssün ve fabrikanın ağı (~30 MB) bellekte ve ekran kartında kalıyordu: 6 turda sayfa
      belleği 208 → 436 MB, şimdi ~265 MB'da sabit (scratchpad `gb/dongu_iz.cjs`: yüklenip bırakılmayan, sahnede olmayan
      geometrileri sayar). Kanyonlar'ın kaya dokuları ve moloz ağları da harita değişince bırakılır (`pillars.ts`).
      Kış haritası açılıp kapanınca yeniden kurulan görünüm de bırakılır; yer personelinin kopyalarının iskeletleri
      `CrewGroup.clear` ile gider (geometrisi ortak). Yılbaşı süsleri yapının kendi `ArchBatch`/`LampSet`'ine çizildiği için ayrıca iş yok.
    - Yeni üs yapıları `|x| ≤ 400` içinde kalsın: simülasyonun üs alanı bu (dışına başka yapı kurulabiliyor). Üssün
      çizimi düzleşen alanın dışına taşarsa `flattenStructure`'ı da güncelle.
  - `roads.ts`: şehir yollarının şeridi (araziyi izler, arazi değişince yeniden oturur; yol boyunca ağaç temizlenir),
    yol önizlemesi ve yerleşim ızgarası (`BuildGrid`: 5 m, `sim/roads.ts` `GRID`). İnşa ederken ızgara açıkken yapı
    ızgarada gezer, şehir yapıları yola dizilip ön cephesiyle yola döner (`game.ts` `refreshBuild`); yer seçme şeridindeki
    Izgara düğmesi (X) serbest yerleşime geçirir (`warsim.grid`). Yola yakın şehir yapısının yönü yola göredir (2026-12-11, oyuncu
    bildirimi #85; `game.ts` `roadFor`): ızgarada çeyrek, serbestte 15° döner, taşırken de. Yol çizerken başlangıç seçilene dek
    oyuncunun yolları dışa doğru sönen kuşakla vurgulanır (`RoadMarks`; payı kamera uzaklığıyla büyür); dokunmatikte vurgulu yola
    dokunmak yolu hemen başlatır, "Başlat" düğmesi yalnız masaüstünde (#84). Yerleştirirken model
    ya da silüet gösterilmez, yalnız süslü taban işareti (`FootprintGhost`; 2026-11-12 kararı: hangi tasarımın geleceği
    kurulunca belli olur). Derinlik düz 24 bit (2026-12-13, `gameRenderer.ts` `makeRenderer`): yakın düzlem kameranın yerden
    yüksekliğiyle büyür (`camera.ts` `apply`, `plainDepth`). Logaritmik derinlik yalnız video kaydında ve derinliği 24 bitten az
    cihazda kalır (geliştirmede `?logz`); kendi gölgelendiricisi olan ağ orada da çalışmalı: standart malzemeyi `onBeforeCompile`
    ile genişlet. `scorch.ts`'teki yükseklik payı logaritmik derinlik içindi, iki kipte de duruyor.
  - `ground.ts`: yapıyı araziye oturtur (eğime göre). Düz alanın dışında kalan ya da yanına kurulan yapının
    düzleştirmesiyle arazisi değişen parçalar inilir: ince parçalar (arsa, yol, çit) eğimi izler, gövdeler bütün olarak
    kayar ve alt köşeleri toprağa uzar, çatılar altlarındaki gövdeyle gider. ArchBatch parça bilgisini (`userData.parts`)
    kullanır. Yeni yapı kurulunca yakındakiler yeniden oturtulur (`gameRenderer.ts` `syncStructures`).
    Yere yatan geniş ince parçalar (asfalt, beton, arsa, toprak saha, pist; 40 m'den geniş) `arch.ts` `drape` ile üst yüzü
    35 m'lik üçgenlere bölünür: eğimde ve tümsekte ortası toprağa gömülmez (2026-11-13; üssün düzleşen alanının kenarında 8 m'ye
    kadar gömülüyordu). Gövdeler (bina, hangar, fabrika) bölünmez. Daha sık bölme telefonda üçgeni çok artırıyor.
    - Park eden uçaklar `placeParked`: en yeni yarısı hangar ağzı, T2, çadır hangar, sığınak ve siperlere, kalanı
      aprona. Tür başına InstancedMesh (`models.ts` `parkedParts`), üç görünüşte (2026-12-19): her uçak ekrandaki boyuna göre
      yakın (tam model), orta (45 CSS px yarıçap altı: Blender modelinin seyrek kopyası) ya da uzak (10 px altı: cam, küçük parçalar
      ve takım dışı küçük eklemler de yok; takım Düşük modelinki: uçak başına ~4 bin üçgen az) kümesinde (`structures.ts` `parkedLevels`, her kare; uçuştaki uçağın `LOD_PX` / `FINE_PX` kuralı ve
      payı). Eskiden park eden her uçak uzaktan da tam modeldi (~30–60 bin üçgen): 22 uçaklı üsse 1,5 km'den bakışta kare 1,26 M →
      0,68 M üçgen, çizim çağrısı 178 → 138; yakında görünüş aynı (scratchpad `ucak_bake/park_bak.cjs`). Telefon benzetiminde
      (4× işlemci, 844×390×3; scratchpad `ucak_bake/ucak_ab.cjs`, eski derlemeyle aynı koşuda) bütün seviye atlamasıyla birlikte: üsse
      1,5 km'den kare 20,5 → 15,9 ms (Orta), 23,7 → 17,6 ms (Yüksek), ekran kartı −%10–12; apronda 30 m'den 7,4 → 7,9 ms (Orta),
      ekran kartı +%1.
  - `models.ts`: kodla üretilen parametrik uçaklar. Modelde `+x` sol kanat (burun `+z`, üst `+y`).
    - **Modeller arka planda kurulur** (2027-01-01; `modelLoad.ts`, `modelPack.ts`): yeni bir tür sahneye ilk çıkınca modelinin
      kurulması telefonda kareyi 1,2–1,9 sn donduruyordu. Oyun akarken model bir işçide kurulur, hazır ağlar sayfaya aktarılır; uçak (ve
      park yeri) hazır olunca çizilir. Yükleme ekranı, video kaydı, görsel araçları ve pencereler (hangar, araştırma…) eskisi gibi kurdukları
      karede çizer. İşçi açılamazsa, 10 sn yanıt vermezse ya da cihaz belleği 2 GB'ysa model sayfada kurulur. MiG-15 gövdesi glb'den: hep sayfada.
      - İşçi `modelLoad.ts`'in kendisidir ve paketin "modeller" parçasını çalıştırır (`vite.config.ts`): **`models.ts` ve içe aktardıkları
        sayfaya dokunmaz** (belge, pencere, çizici yok) ve oyunun kalanını içe aktarmaz; yoksa oyun işçide ikinci kez başlar.
      - Model verisine yeni bir three.js türü ya da modül düzeyinde yeni bir tablo (`RAD_SPOTS`, lüle önbelleği gibi) eklenirse `packModel` /
        `adoptModel` onu da taşımalı; `modelPack.ts` tanımadığı türde hata verir (o model sayfada kurulur, konsola yazar).
      - Kurulumun kendisi de iki kat hızlandı (kırık normaller, dönel gövde kökleri, gövde–kanat kesişimi: `geoTools.ts`, `cruRoot`, `last3`). Sıcak
        işlevde her çağrıda yeni dizi ya da tablo kurma: tabloyu dışarı al.
      - Ölçüm (4× yavaş işlemci, Yüksek; en uzun duraklama): Javelin 1.174 → 142 ms, Buccaneer 1.903 → 111, Lightning 1.820 → 95 (Orta);
        Düşük'te 54 ms (betik scratchpad `yagmur/teljet.cjs`). 132 türün iki ayrıntı düzeyi eski kodla aynı.
    - Gölgelendirici hata denetimi yayında kapalı (`warm.ts` `quietShaders`: her gölgelendiricinin ilk kullanımında telefonu ~10 ms bekletiyordu).
      Derlenmiş sürümü denerken adrese `?glsl` ekle, yoksa gölgelendirici hatası konsola düşmez.
    - Araştırma ağacındaki bütün jetler üç görünüş çiziminden kurulur (ölçüler px/m ile çizimden okunur, fotoğrafla
      karşılaştırılır): `JetHull` kesit listesinden gövde, kanopi ve kanal yapar; `jetCanopy`, `jetFin`, `jetGear`,
      `sideIntake`, `glassFrames`. Yeni uçak için önce Wikimedia Commons'ta "<uçak> 3-view" ara. Sim'deki `gearHeight`
      takımla uyuşmalı.
    - Yeni modelin silüeti çizimin üstüne bindirilerek denetlenir (`tools/denetim/ucak_bak.mjs`: dik yan, üst, ön görünüş sabit
      piksel/metreyle; 2026-12-06, Ki-43-I). Çizim SVG ise ince panel çizgileri atılıp yalnız dış hat taranabilir (ölçüler betikle
      okunur, elle değil). Gövde üst hattı kokpitte eşiğe indirilmez: kapak camı gövdenin üstüne oturur, yanında boşluk kalmasın.
    - Pitot borusu kendiliğinden kanat altına eklenir; yeri çizimde başkaysa modelde çizilir ve tanımda `ownPitot` verilir.
    - Pervaneliler de çizimden kurulur: gövde `JetHull`, kanat ve yatay kuyruk çizim satırlarından `planWing` (`WingRow`),
      düz menteşeli kuyruk `hingedFin`, ayrık flap `splitFlap` / `rowFlap`, pike freni `rowBrake`, kafesli kapak `jetCanopy`
      `rails`, camlı burun `noseGlass`, taret `turretDome`, alt renkli parça `underPaint`, takım `propGear`, `noseWheel`,
      `retractTailWheel`, `fixedTailWheel`. Sim'deki `turret` konumları modeldeki yerle uyuşmalı.
    - Camlı burun tek parça cam balon olmaz (2026-12-09, kullanıcı: "gerçekte neredeyse hiçbirinde yok"): `noseGlass(rows, [], [])`
      yalnız camı çizer, üstüne `glazedNose` çerçeveleri ve metal kısımları koyar (He 111, Ju 88, B-25, Lancaster; B-29 2026-12-31'den beri kendi modelinde; G4M'nin burnu
      kendi kodunda). Sık çerçeveli kokpit serası da aynı yolla: `jetCanopy` `frames: []` ile camı çizer, `glazedNose` camın kesitleri
      üstüne çizimdeki bölmeleri koyar (G4M `G4M_CAB`, `G4M_SCREEN`). Çerçeveler yüzeye yatan yassı şerit; metal ve pencere yamaları kenar boyuna göre bölünür ve camın 12–14 mm dışında
      durur (iri üçgenin ortası yüzeye sarkıp camı dışarı taşırıyordu). Küt kubbe burunda çerçeve ve metal önden görünüşte
      verilir (`front`, `frontMetal`), kubbenin yan kenarına yakın çizgi `zLines` ile (önden izdüşüm orada kırılıyor). Cam ile gövdenin
      birleştiği yere halka (`rings`) konur, yoksa gövdenin koyu kapağı görünür. Burun üçgeni +300–700; çerçeveler gövde
      parçası olduğu için Blender dokusu yeniden pişirilir.
      2026-12-10: Blenheim IV (burnun üçte ikisi camdı; alt yarı metal, üstte çerçeveli şerit, önde iki pencere: `jetCanopy`
      `frames: []` + iki `glazedNose`), Il-28 ve Tu-14 (eski `glassFrames`: dört çubuk, iki halka → sık kafes, metal uç; Il-28 2026-12-27'de baştan kuruldu, `ilyNose`). Halifax
      ve B-17'nin burnu gerçekte tek parça pleksiglas koni, öyle kaldı.
    - Gövde arması (2026-12-09, `markSpots`): gövdenin yalnız gövde parçalarından kurulan ışın hedefinde (`bodyProbe`; anten teli, kuyruk
      kökü sayılmaz) dikey ölçülen yüksekliğin ortasında, eksene en yakın dış yüzde (`Probe.hull`). `markY` verilirse yandan dış ışın
      (P-38 kirişleri). Savaş sonrası Sovyet uçaklarında gövdede yıldız yok (`noFuselageMark`: MiG-9, MiG-15, Su-9, Il-28, Tu-14;
      fotoğraflarda yalnız kuyrukta). Arma yeri değişen uçağın ansiklopedi, üretim ve kart görselleri yeniden üretilir (doku pişmez).
    - B-17E (2026-12-21, kullanıcı: "B-17E olsun"; kimlik `b17g` kayıtlar için, ansiklopedi adresi eski bağlantılar için aynı): çizim ve
      fotoğraflardan baştan kurulu; çerçeveli burun, çene tareti yok, eski tip kuyruk nişancısı. 1942 arması ayrı ülke kodu `us42`
      (`liveries.ts` `MODEL_NATION`, `skin.ts` nat 10): çubuksuz, kırmızı merkezli yıldız; kanatta üstte yalnız sol, altta yalnız sağ kanatta.
      Yılı 1943'ten 1941'e inince ülke yolu onu B-25J'nin önüne alıyordu: `tech.ts` `PATH_PARENT` eski sırayı tutar (SBD-3 → B-25J →
      B-17E → B-29). Park sırası yıla göre (`placeParked`): üsteki yeri de değişti.
    - Gece yenilemesi (2026-12-22, kullanıcının beş görseliyle; görseller yalnız biçim için kaynak, boya tarihî): Lancaster B.I,
      Halifax B.III, He 111 H-3, Ju 88 A-4, B-25J, A-20G, Blenheim IV, He 162 A-2, Sea Fury FB.11, F4U-4 ve I-16 çizim ve görsellerden
      baştan kuruldu, yeniden pişti, bütün görselleri (ansiklopedi, üretim, kart, siluet, mağaza) yenilendi. Ayrıntılı model bütçesi:
      avcı ≤ 45 bin, çift motorlu ≤ 65 bin, dört motorlu ≤ 80 bin üçgen; Düşük en çok +%30.
      - I-16 Tip 24 → Tip 27 (Maslov 1997): M-62 (588 kW), boş 1.618 kg, 2 ShKAS + 2 ShVAK, 461 km/sa @ 4.400 m (Tip 27'nin ölçümü
        yok, aynı motorlu Tip 18'inki), CEILINGS [9300, 1.66]; `nationTech.ts` `m_radial1` M-62'ye (deseni `/M-88|M-62/`). Kimlik
        `i16`, ansiklopedi adresi ve önkoşullar aynı.
      - Taret yerleri modeldeki namlulara çekildi (`specs.ts`: Lancaster, Halifax burnu, He 111, Ju 88, B-25J, Blenheim; Blenheim'ın
        kanat tüfeği sol kanat köküne). Yer duruşu: Blenheim `TAIL_ANGLE` 13,4 → 6,4 ve `gearHeight` 2,3 → 1,66; Lancaster
        `gearHeight` 3,19 → 3,41. Askılar (`stores.ts`): Sea Fury 0,3 → 0,42, F4U-4 0,24 → 0,18 (bomba takımın içinden geçiyordu).
      - Boya: Blenheim altı Sky (eskiden Night), B-25J çıplak metal, Sea Fury Kore'deki donanma boyası (`MODEL_NATION` `ukn`: kuyrukta
        bayrak yok), Ju 88 sarı Doğu Cephesi bandı, Halifax 640. Filo daması (kaynağı ikinci el), Lancaster ve Halifax yanları Night.
        Lancaster'ın nişancı kabarcığı gerçekte tek parça kalıp (yalnız düz optik camı çerçeveli); kokpitleri çerçeveli.
        He 162 baştan sona düz açık gri (0x9FA2A1, yarı mat; kullanıcı kararı 2026-12-22: görsellerdeki gibi, tarihî kamuflaj yerine).
      - `doku.py`'ye isteğe bağlı anahtarlar (varsayılanı kapalı, başka uçağın pişirmesi aynı): `exh` (`exh_wing`, `exh_mix`,
        `exh_streak`), `nac_glare`, `fin_face`, `fin_flash`, `fin_check`, `stripes`, `walkway`, `exh_panel`, `fold`, `fin_cap`,
        `fabric_x0`, `cowl_wear`.
      - Tuzaklar: kodda boyanıp `'dark'` etiketlenmeyen parça gövde rengine pişer. Ayrıntılı kipte `planWing` kanat satırlarını
        yumuşatır: `rowAt` ile konan parça `chaikinN(WR, 2)` satırlarını kullanmalı, yoksa ~1 cm havada kalır. `yakin --ucgen`
        yeniden pişirmeden önce eski glb'yi sayar. Birden çok çalışma kopyası aynı `node_modules`'u paylaşınca vite önbelleği
        (`node_modules/.vite`) aynı anda çalışan araçlarda yarışır, görsel dokusuz çıkabilir.
      - Kanat armaları (2026-12-22, `skin.ts`): ABD uçaklarında (`us` ve `us42`) yıldız yalnız sol kanadın üstünde ve sağ kanadın
        altında (Ordu Hava Kuvvetleri savaş boyunca; donanma 1 Şubat 1943'ten; oyunun yıldız-çubuk arması 1943 ortasından sonra).
        Bombardıman Komutanlığının gece düzeninde (Lancaster, Halifax: `Livery.noUnderMarks`, gölgelendiricide `skD.w`) siyah alt
        kanatta rozet yok. Arma gölgelendiricide çizilir: değişince yalnız görseller yeniden üretilir, doku pişmez.
      - Ar 234 B ve C (2026-12-22): ana bacakta kapak yok (`jetGear` `main.door` isteğe bağlı); yuvayı gövdedeki hidrolik kapaklar
        kapatır. Bacağa bağlı kapak gövdenin 32–34 cm dışında asılı kalıyordu. İki modelin Blender dokusu yeniden pişti.
      - Açık: A-20G yüksekliği çizimden 5,72 m (yayımlanan 5,36; fark kuyrukta mı duruşta mı belli değil, dokunulmadı), uzak park
        LOD'u Lancaster'da 17,7 bin (B-17E 14,9 bin).
      - Telefon benzetimi (2026-12-22, 4× yavaş işlemci, 844×390 ×3, eski ve yeni model aynı koşuda; 9 Lancaster ve 6 Halifax kolu,
        Orta ve Yüksek, 140 m / 600 m / 2,5 km): çizim süresi +0,1–0,9 ms, üçgen +%25–40 (en çok uzakta: Yüksek 734 → 974 bin). Gerçek
        telefon ekran kartında ölçülmedi.
    - Ana takım `propGear`: bacak kapağının yalnız çokgeni verilir, yeri ve eğimi bacaktan hesaplanır (`gearDoorOn`, tekerin
      karşı yüzünde). Teker bacağın tam altındaysa (`dx: 0`, tek teker) bacak çatal olur (`forkOf`), lastiğin içinden geçmez.
    - Kuyruk tekerlekli uçağın yer açısı `flightModel.ts` `TAIL_ANGLE` (yoksa 11°), yüksekliği `gearHeight`: ana tekerin düz ve
      kuyruk üstü duruştaki yüksekliklerinin ortası.
    - Takımın oturuşu ve ayrıntısı (2026-12-19, kullanıcı: "takımlar boşlukta, çoğu tam oturmuyor, ayrıntı az"; denetim
      `node tools/ucak/takim.mjs --glb [--sheets <klasör>]`, `tools/ucak/README.md`):
      - Yerdeki uçağın yüksekliği modelin tekerleklerinden: `groundLift(kind, burun açısı)` en alttaki teker yerdeyken gövde ekseninin
        yüksekliği. Uçuştaki çizim yere yakınken (`gameRenderer.ts`, o anki burun açısıyla), park eden uçaklar, hangar vitrini (tekerlekleri
        zeminde, yer duruşunda, sallanmaz), mağaza tablası (`bay.ts`) ve kutu açılışı (`reveal.ts`). Sim'in `gearHeight`'ı ve `TAIL_ANGLE`
        değişmedi; eskiden duran uçak 5–47 cm havada, kuyruğu kalkmış uçak o kadar gömülü, büyük uçaklar vitrinde 2–5 m havadaydı.
      - Bacak ve destek uçları gövdeye oturur (`seatEnd`: bacak doğrultusunda en çok 1 m uzar, yoksa en yakın gövde noktasına eğilir;
        aks ve eklem menteşesi yerinde, toplanma aynı). Kuyruk ve burun tekeri ana tekerlerle birlikte yere değecek biçimde yeniden
        kurulur (`refitGear`, `deferGear`; kuyruk tekerlekli `TAIL_ANGLE` duruşunda). Yoklama gövdenin içini yüzey sayısının tekliğine
        bakmadan bulur (`inFrame`).
      - Bacağa bağlı kapak bacakla kayar, üst kenarı gövdeye uzar (`glueDoor`, `fitDoors`); normaller yeniden hesaplanmaz (underPaint
        alt rengi normale göre seçer). Blender'da pişirilmiş kapağa aynı kayma yüklemede uygulanır (`doorFix`, `fitBakedDoor`: konumla
        eşleşir, yeniden pişirilmiş modelde kendiliğinden boşa çıkar): yeniden pişirme gerekmez. 78 model (`doorFixOf`).
      - Renkler ayrıntı ağında köşe rengiyle (`gearShade` etiketi, `gearLooks`): kara lastik, krom piston, bacak, destek ve jant uçağın
        alt renginde; etiketsiz koyu parça koyu metal. Amortisör `oleo` (görünen krom `pistonLen`, bilezik ve aks mafsalı ayrıntılıda),
        jant iki yüzlü profil (ana tekerin iç yüzü koyu fren), kuyruk ve burun tekerinde çatal. Mosquito kauçuk bloklu (`rubber`).
        Orta/Yüksek +1–2 bin üçgen/uçak (ortalama +%3), Düşük ~aynı.
      - Kalan: duruşta B-17'nin küre tareti (−9 cm), Lancaster'ın dikey kuyrukları (−4 cm), Sea Fury'nin kuyruğu (−5 cm) yere gömülü
        (model ya da `TAIL_ANGLE` incelenmeli); He 162, Ar 234 B/C'nin bacak kaportası yüksek kanadın 30–47 cm altında (bilerek).
    - Takımın hareketi ve dönen tekerler (2026-12-30, kullanıcı: "kapaklar kapandığında tekerlekler hâlâ dışarıda, tekerlekler bir anda
      kayboluyor", "yerdeyken dönmüyor"; `gearMotion.ts` `GearRig`, çizelge `gearTuck.ts`). Yalnız oyunda uçan modelde
      (`buildAircraftModel` `moving`): park eden uçak, hangar, mağaza ve ansiklopedi görselleri aynı, doku yeniden pişmez.
      - Sıra: önce bacak ve teker yuvaya girer (`LEG_TILL`), sonra ayrı kapaklar kapanır (`DOOR_FROM`), en son yuvayı örten kabuk
        (`ortu*`) içeriden yerine oturur; açılırken tersi. Süre kapaklı uçakta 1,45, kapaksızda 1,1 kat (`pace`; yalnız görüntü, sim aynı).
      - Oyunun kanatları gerçekteki gibi ince, yuvaları oyuk değil: teker yuvaya girerken son anda birkaç santim kayar ve yassılaşır.
        Her uçağın açısı, burulması, kayması ve basıklığı `gearTuck.ts`'te; `node tools/ucak/yuva.mjs --yaz <tür>` bulur. Takımı, kanadı
        ya da gövdesi değişen (ve yeni) uçakta yeniden çalıştır, `--tabaka <klasör> <tür>` ile toplanma karelerine bak.
        Ayrıca birleşik duran kapaklar ve koyu yuva ağızları oyunda ayrı parçalara bölünür (`FLAPS`, `PAIR`, `NOSE_PAIR`, `MOUTH`: F-104, F-8, F-86,
        A-4, MiG-19, G.91, B-66, Il-28, He 162; kesilecek dilimi kurucu `userData.cut` ile ayırır).
      - Gerçekte yarı açıkta kalan teker uçuşta da görünür (`HALF_OUT`: B-17, Il-2, Blenheim, Halifax, Pe-8, Hs 129, Ki-21, F4F).
      - Tekerin dönen parçalarını kurulumda `tagWheels` bulur (akstan ortalı ve yuvarlak olan ya da aksın çevresinde eşit aralıkla dizilen);
        kaliper, çatal ve makas durur. Yuvarlanma hızıyla döner: yavaşken jant ve lastikteki izler, hızlıyken bulanığı (`wheelGeo`); havada
        yavaşlar, takım toplanırken frenlenir. Denetim `yuva.mjs --teker`.
      - Destek gövdedeki ucundan bacağa her karede uzanır. Uzak görünüşte bacak ve teker tek ağdır (çizim çağrısı artmaz). Menteşesi
        kopan kanatta olan bacak ve kapak kanatla gider (`fractureModel` `jointPart`, `GearRig.lose`).
      - Ölçüm (telefon benzetimi, işlemci 4× yavaş): uçuşta kare 8,7 → 8,5 ms, takım hareket ederken 8,5 → 8,8 ms.
    - Hareketli parçalar eklemdir. Modeli değiştirince ansiklopedi görsellerini ve üretim listesi resimlerini de yeniden üret.
      - Kanat ve kuyruk `controlWing` / `controlFin` ile kurulur: ana yüzey ve kumanda yüzeyi aynı profilden kesilir
        (`airfoilPart`), aralarında yalnız menteşe çizgisi kalır.
      - Gövde (kapalı hava girişi ve egzoz) `migFuselage`, takım (içe ve öne katlanır, gövdeye girer) `migGear`.
      - Hava freni `airbrakes`.
    - Yerdeki uçak pist betonunun üstünde çizilir: `gameRenderer.ts` `RUNWAY_TOP`, büyütmede takım payı.
    - Eklem menteşe ekseniyle döner. `gameRenderer.ts` `animateParts` kumandalara bağlar.
    - Işıklar model tanımında (`lights`): seyir lambaları ve iniş farı. Ek çözünürlük `HIRES`.
    - Yeni uçağa eklerken bu dört parçayı ve ışıkları tanıma ekle.
    - Mürettebat figürü `canopySink`'in ilk kaydına oturur; ek koltuk (B-57B arka koltuk, Tu-14 navigatör ve kuyruk nişancısı)
      `crew: true` ile ve kokpit kanopisinden sonra eklenir (eskiden yalnız ilk kayıt çiziliyordu, B-57B'nin pilotu yoktu).
    - `jetGear` içe katlanan bacağın yan desteği arkaya (menteşe ekseni boyunca) uzanır: içe uzanan destek toplanınca yukarı
      dönüp kanadın üstünden çıkıyordu (F-86, 2026-11-22). Toplanan her parça menteşenin etrafında 90° döner; kanat içinde kalmalı.
    - Dış yükler (2026-12-19, `render/storeModels.ts`; kuran `buildStoreMeshes`, modele `attachStores`): gerçek ölçülü ve ülkesinin
      boyasında bomba (ABD sarı, İngiliz kırmızı bant, kutu kuyruk; Alman SC halka kuyruk ve sarı şeritler; FAB; Japon), tank (ABD
      çıplak metal), roket (RS-82, RP-3, HVAR; ray ya da sıfır boylu rampa) ve top gondolu; askıda kilit ve yalpa destekleri. Yük
      yüzeyden 10–12 cm (RS-82 ve RP-3 rayı 6 cm) aşağıda, askı yüzeye yoklanarak uzanır; askı yük atılınca yerinde kalır (yük ağının
      çocuğu). İngiliz gövde altı tankı askısız, gövdeye yaslı yassı tank (`slipperTank`; yuvarlak tank Spitfire'da duruşta yere
      değiyordu). Yakında (Orta, Yüksek; 2026-12-29) boyanın ince işi gölgelendiricide (`storeMaterial`, `STORE_MAT`): ton farkı, akıntı, kir;
      bombada kaynak dikişi, tankta perçin sırası, askıda gömme vida, çıplak metalde gök yansıması. Köşe türünü `Look.k`, en yakın dikişi
      `Tris.seams` ile taşır (`sd`); yazılar tek dokudan (`stencil`: bombanın ve tankın gerçek adı). Yeni yük eklerken `k` ve `seams` ver.
      Roket gondolu (2026-12-29; ORO-57K, Matra 116): `StoreDef.rounds` gondoldaki roket sayısıdır; yuva `n` roketi, `n0 / rounds`
      gondolu sayar (`aircraft.ts` `rocketSlot`, model `ROCKET_PODS` / `rocketPod`, boş gondol askıda kalır). 0,1 sn'de bir çift
      (`attack.ts`; rayda 0,3): gondol erken boşalsın, bomba nişanına süre kalsın. İz `effects.ts` `streak` (ince şerit; raydaki
      roketin topaklı dumanı salvoda uçağı örtüyordu), ses saniyede en çok 10 (`battle.ts` `lastSalvo`). Deneme sayfasında "Roket at".
      Havadaki roket (2026-12-31): her türün kendi motoru, son hızı ve sürüklemesi (`sim/rocketFlight.ts`, değerleri `RocketDef`), pilot düşüş payını hesaba
      katar; çizimi `render/rockets.ts` (türün kendi gövdesi, açılan kanatçıklar, motor yandıkça alev ve duman). Ölçüm `tools/sim/roket_isabet`.
    - Füze kilit alanı (2026-12-31, `render/lockCone.ts`; Ayarlar → Harita → Füze kilit alanı): seçili uçağın önünde füzenin kilitlenebildiği koni ve
      hedefin çevresinde kapanan köşeler; durum `ai/missiles.ts` `lockState`'ten okunur, simülasyonu değiştirmez. Kalan uçuş süresi panelde.
      Uzakta seyrek kopya (`model.lods`). Denetim: `tools/ucak/yakin.mjs --yuk` (görüntü), `--yer` (duruşta ve kuyruk
      kalkınca yerden yükseklik, 5 cm altı işaretli).
    - Soğutucu yüzleri (2026-12-19, `radFace`, elips ağızlarda `ellipseRad`): kanalın dibindeki koyu disk yerine petek: dikey
      kanatçıklar, yarı derinlikte yatay borular, ayırıcılar ve çerçeve (ayrıntı ağı, pişirilmez). Gövdeden geçen ağızda petek gövdenin
      alt yüzünün altında kalır (`JetHull.botY`). Yalnız soğutucuda; karbüratör ve jet hava ağzında değil. Yakından bakmak için
      `yakin.mjs --gorunus=sogutucu` (`radiatorSpots`).
    - Egzoz ve iz noktaları kendiliğinden motor kaportalarından bulunur; yanlış çıkan uçakta (yan yana motorlu Ar 234 C,
      B-57B, Tu-14) tanımda `emitters` ile verilir.
    - Pervaneler (2026-12-19, kullanıcı: "uçakların çoğunun detayı çok az"; `bladeGeo`, `propPaint`): profilli, burgulu palalar
      (kökte yuvarlak sap; geç dönem tek motorlu avcıda kürek pala, `pwide`), ülkenin boyasıyla: RAF ve ABD siyah pala sarı uç,
      Luftwaffe RLM 70, Sovyet siyah, Japon ordusu kahve sarı uçlu, donanma önde çıplak metal arkası kızıl kahve, iki kırmızı şerit.
      Dönerken disk dokusunda aynı renkte uç halkası (`discMaterial` uç rengine göre). Egzoz boruları ısıdan kararmış çelik, ağzı
      isli; kokpit içi ülkenin iç boyasında (RAF gri-yeşil, ABD çinko kromat, RLM 66, Sovyet gri, Japon haki ve zeytin yeşili).
    - Yıldız motor yüzü (2026-12-19; `radialEngineGeo`, tablo `RADIAL_FACES`): kaporta ağzının içinde kanatlı silindirler,
      alüminyum kapaklar, külbütör kutuları ve çift itme çubukları, ateşleme halkası, dişli kutusu; çift sıralıda arka sıra arada
      görünür. Düzen motor adından (`radialLayout`: 9 ya da 7 silindir, tek ya da çift sıra; Hercules ve Centaurus gömlek supaplı:
      itme çubuğu yok; BMW 801 ve Kasei 23 fanlı; ASh-82, M-62 ve M-63 ağızda kapakçıklı). Yerleşim (ağzın iç yarıçapı, derinlik,
      göbek) modelden ışınla ölçülüp tabloya yazıldı (`tools/ucak/yakin.mjs --motor-olc`; B-25, B-29, Blenheim, F6F ve F8F elle).
      Fw 190, J2M ve Ki-43 kendi motor yüzleriyle tablo dışında, Il-4 ölçülemedi. Yalnız ayrıntılı modelde, ayrı ağda (`engines`,
      `near`; pişirilmez): uçak seyrek kopyaya geçince (45 px) ve park eden uçağın orta ve uzak görünüşünde çizilmez. Silindir bir
      kez kurulup kopyalanır (tek tek kurmak modelin kurma süresini %20–40 uzatıyordu). Tablodaki türde eski kaba silindir kutuları kalkar (`crudeCyl`; Düşük'te durur). Motor başına ~1–3,5
      bin üçgen (P-47 +3,9 bin, B-29 +14 bin); tek motorlu avcıda yeni pervane +0,5–0,8 bin.
    - Görev eklemleri (2026-11-22, Ar 234 C-3 `ar234c`, B-57B `b57b`, Tu-14 `tu14`; çizim ve fotoğraftan sıfırdan kurulu):
      - Bomba kapakları: Tu-14 `bayL`/`bayR` (bölmenin kenarından menteşeli), B-57B döner kapı `bayRot` + üstündeki 8 bomba
        `bayBombs` (180° döner, bombalar dışarı gelir). Bomba koşusu başlayınca açılır, son bombadan 5 sn sonra kapanır.
      - B-57B parmak frenleri `fingerL`/`fingerR` (kanat üstü, hava freniyle), gövde yanındaki üçgen frenler `airbrakeL/R`.
      - Tu-14 kuyruk tareti `taret0`: nişancının hedefine döner (`t.aim`), boştayken geriye bakar.
      - Ar 234 C kalkış roketleri `rato`: kalkışta yanar (30 sn), havada atılır, paraşütle rüzgârla düşer (`gameRenderer.ts`
        `rato`, `ratoDrops`); inince yeniden takılı görünür.
    - **Blender dokuları** (2026-11-20; araçlar ve adımlar `tools/blender/README.md`): araştırma ağacındaki uçakların (51;
      2026-12-06'da yerelde Ki-43-I ile 52) oyun geometrisi Blender'da UV açılıp dokulanır (boya, normal haritası: panel, perçin, vida; AO + parlaklık), MiG-15'in gövdesi
      Blender'da kurulur. Yalnız ayrıntılı modelde: Orta ve Yüksek kalite, hangar vitrini; Düşükte kodla boyanmış model.
      - MiG-15'te kodla kurulan boyalı parçalar (takım kapakları, hava frenleri) pişmiş atlası kendi UV'leriyle okumasın: UV'leri
        atlasın boş köşesinde (`models.ts` `blankUv`; 2026-12-19'a dek kapakta karışık desen vardı). Yeni kod parçası eklerken de.
      - Dosyalar `public/ucak` (`<tür>.glb` Draco, `_albedo/_normal/_aos.webp`; normal haritası kayıpsız), çözücü `public/draco`.
        Ham çıktılar `tools/blender/cikti` (git dışı). Service worker'a girmez (internetsizken kodla boyanmış model).
      - İsteğe bağlı: tür ilk kez çizilince yüklenir (`models.ts` `requestSkin`); o zamana dek kodla boyanmış model, yüklenince
        model yerinde yenilenir (`gameRenderer.ts` `remodel`, park eden uçaklar `skinStamp` ile). Açılışta hiçbiri yüklenmez.
      - Doku yükleme (2026-12-13, `models.ts` `bakedTexture`): dosya ana iş parçacığında çözülmez. Tam boy `createImageBitmap` ile
        (tarayıcı arka planda çözer); dokunmatik cihazda (`(pointer: coarse)`) uçak ve top dokuları yarı boy, işçide (`texWorker.ts`;
        sayfadaki küçültme ana iş parçacığında kalıyordu). Ekran kartında tür başına ~50 MB yerine ~12 MB. Kaya dokuları tam boy.
        Aynı anda en çok 3 çözülmüş resim bekler (`DECODE_SLOTS`). Gönderilen resim kapatılır, yerine dosyanın kendisi (img) konur
        (`retire`): hangar vitrini ve yeniden kurulan grafik bağlamı ondan tam boy yükler (eski davranış). Kuyruk yoksa (görsel
        araçları), eski Safari ve Firefox'ta ve çözülemeyen dosyada eski yol (TextureLoader). Dokulu türün yordamsal modeli bir kez
        kurulur (`bases`): doku gelince yalnız Blender geometrisi ve kaplama değişir (eskiden baştan, telefonda 160–230 ms); MiG-15
        hariç (gövdesi glb'den). Akında yeni türlerin modeli kare başına bir kurulur (`syncAircraft` `spread`, `modelBuilt`; yükleme
        ekranında ve kayıtta hepsi birden). Camlı burnun noktaları bir kez hesaplanır (`glazedNose` `memo`; B-29'un kurulumu yarıya).
        Ölçüm (telefon benzetimi, işlemci 4× yavaş): yeni türün dokuları gelirken en uzun kare 157–193 → 19–41 ms; üç yeni türden
        4'er uçak (B-29, Lancaster, Tempest) görüşe girince hepsinin hazır olması canlıda 11,8 sn (5,9 sn'lik iki donma), yenide
        1,6 sn (en uzun kare 0,45 sn); masaüstünde 3,4 → 0,5 sn (en uzun 1,9 sn → 70 ms). Yarı boy doku 30 m'den bakışta gözle
        ayrılmaz (ortalama piksel farkı < 0,05/255); tam boy yol TextureLoader'la piksel piksel aynı. Denemeler scratchpad `grafik/`
        (`doku_olc2.cjs`, `doku_ayni.cjs`, `doku_yakin.cjs`, `model_ayni.cjs`, `model_iz.cjs`, `yeni_tur.cjs`, `doku_yan.cjs` hangar
        ve kaya, `dist_doku.cjs` derlenmiş sürüm). Kalan: yeni türün yordamsal kurulumu telefonda tür başına ~170–450 ms.
      - Uzak görünüş: aynı dosyada seyrek kopya (`-lod`, düzlemsel seyreltme 4°, UV sınırı korunur; üçgenin %20–40'ı); uçak
        ekranda `LOD_PX` (45 CSS px yarıçap) altına inince ona geçer. Seyrek geometride sarım yüklemede normale uydurulur
        (`matchWinding`: oyunun bazı dönel gövdeleri içe sarımlı, iki yüzlü çizim).
      - Model ya da boya değişince: `doku.py` → `sikistir.py` + `dokular.mjs`, sonra ansiklopedi ve üretim görselleri (araçlar
        Blender modelleriyle çizer). Hepsi birden: `tools/blender/hepsini_pisir.sh` (bkz. README).
      - Okunur dikişler (2026-12-19): panel dikişleri ve perçinler doku pikselinden inceydi, oyunda kayboluyordu; `doku.py` doku
        yoğunluğunu ölçüp dikişi, kabartmayı ve perçini ona göre büyütür (`TXO`, `SW`, `SG` en çok 3,6, `RW`), dikişlerde hafif kir.
        Bütün uçaklar yeniden pişirildi. Göz denetimi `tools/ucak/yakin.mjs` (yakın çekim paftası, `--karsilastir` önce/sonra).
      - `geo_al.mjs` kaporta ölçülerini kaynaktan okur; okuyamadığı uçakta (`ar234c`, `tu14`) `doku.py` `META_FIX` verir. Nasel yeri
        `podAt(x)` çağrısının sayısından; yalnız yan işaretiyle (`podAt(1)`, `podAt(-1)`) çağıran uçakta `NX`'ten (2026-12-09'a dek
        1 m okunuyordu: Hs 129, Ki-21, Ki-45, Ki-67, Ki-102, Il-4 ve Tu-2'nin nasel boyası yanlış yerdeydi). Üç renkli
        kamuflaj (B-57B Güneydoğu Asya boyası): `STYLES`'ta `camo` üç renk ve `camo_w` payları.
    - **Boya ışığı** (2026-12-13, kullanıcı: "gümüş uçaklarda yansıma, boyalılar da plastik görünümden çıkmalı"; `skin.ts`): Phong
      malzemesi fiziğe yakın kullanılır. Pürüzlülük (`skRough`) Blender `_aos` dokusunun G kanalından (parlaklık), kodla boyanan modelde
      boyadan; metal payı (`skMetal`) gümüş boyada 1 (burun, kumaş, is, arma ve kar azaltır). Yalıtkanda F0 0,04, metalde boyanın kendisi;
      pürüzlülük Blinn-Phong üssüne çevrilir; mat boyada Oren-Nayar (`DIFFUSE`). Yansıma (`REFL_FN` `skEnv`): gök, ufuk pusu ve havadan
      görünen yer (`atmosphere.ts` `atmoGround`: haritanın ortalama zemin rengi `GROUND_ALBEDO` × güneş ve gök ışığı), Karis'in
      `EnvBRDFApprox`'u ve ufuk örtmesiyle. Eskiden boyalı kanat karşı ışıkta beyazımsı plastik gibi parlıyor, gümüş düz gri duruyordu.
      Kar ve kırağı (`festive.ts` `snowMaterial`) boyanın sonundaki `/* sk:renk */` işaretine eklenir (Düşük'te de). Yük: uçak telefon
      ekranını kaplarken ~+0,05 ms (masaüstü kartında, 844×390@3).
  - Uçaksavar topları `structures.ts` `aaGun`; hangar vitrini aynı modeli `buildAAGun` ile alır (`ui/hangar.ts`, bilgiler `ui/hangarAA.ts`). Yapı
    malzemesi sis tanımı ister: başka sahnede kullanırken sahneye `fog` ver.
    - Blender dokuları (2026-11-20, `gunSkins.ts`; araçlar `tools/blender/README.md`): 15 topun oyun geometrisi dört parça
      hâlinde (taban, dönen kısım, beşik, namlu) dokulanır; `public/top` (`<top>.glb`, `_albedo/_normal/_aos.webp`). Orta ve
      Yüksek kalitede, inşaat bitince (kırpma yalnız yapı malzemesinde); Düşükte kodla kurulan model. Malzeme
      `arch.ts` `archBakedMaterial`: yapının hasar değerini paylaşır (`setArchDamage`). Top modeli değişince `top_al.mjs` →
      `top.py` → `dokular.mjs`, sonra ansiklopedi ve üretim görselleri.
    - Baştan kurulan toplar (2026-12-23/24, dal `arac`; kullanıcı: eski toplar yeni araçların yanında kötü kalıyordu): Oerlikon,
      Flakvierling (`aa20q`), M45 (`mg4`), 3,7 cm Flak 36, Bofors, 61-K, 52-K, QF 3,7 inç, 90 mm M1, Flak 41, 10,5 ve 12,8 cm Flak
      artık araçlar gibi Blender'da sıfırdan kurulu (`tools/blender/toplar/<top>.py`, kit `toplar.py` + `toplar_kit.py`; ortak parçalar
      `_bofors2x.py`, `_aa3790.py`, `_ek41q.py`). Üç görünüş (yakın 50–100 bin, orta ~9 bin, uzak ~2.500 üçgen), 2048 doku. Muylu ve
      namlu ağızları glb'den (`muzzle`, `muzzle0…`); `aaGun`'daki değerler yalnız Düşük kalitenin modeli için. Geri tepme kaynaklı
      (`recoilLen`; yükselişle kısalan `recoilHi`; kaynak yorum satırında). Flakvierling ve Wirbelwind çapraz çiftlerle ateşler
      (`FIRE_ORDER`, TM E9-228). Kurulum araçlarınki gibi (`dokular.mjs` → üretim, ansiklopedi ve kart görselleri); oyunda denetim
      scratchpad `hava/oyun_top.cjs` (yakın, orta, uzak, hangar), `namlu/ates_dene.cjs`. Biçim denetimi scratchpad
      `hava/cikti/aa41/_is/yon41.py` (içi dışına dönmüş kapalı parça) ve `kesit41.py` (kendini kesen kesit): 61-K kovan oluğu
      düzeltildi, Bofors yan çerçevesinde 0,08 cm²'lik kesişme kaldı. Telefon ölçümü (844×390 ×3, işlemci 4×, aynı derlemede eski
      dosyalarla; scratchpad `tel_ab`): kare süresi farkı gürültü içinde, üçgen %2–10 fazla (Yüksek'te yakın çekimde +100 bin);
      indirme top başına ~3 MB (eskisi ~0,6 MB).
    - Japon topları (2026-12-24, dal `arac`; altısı da Blender'da kurulu, Bofors ortak): Type 98 20 mm (`aa20j`) tekerlekleri sökülmüş
      atış duruşunda (el kitabı: her yöne ancak böyle döner), Type 99 88 mm (`aa88j`) kalkansız geç tip, topla dönen basamakları ve
      yuvarlak beton platformuyla (Krupp'un deniz topu 8,8 cm SK C/30'un kopyası; Flak 36'nın değil). Boya: Japon ordusu haki-kahvesi
      0x83724E, yalnız ikincil kaynaktan (topların kendi rengi belgesiz; Pekin'deki topun yeşili ve kırmızısı müze boyası).
      İngiltere ve Japonya'nın araçları 2026-12-25'te (yukarıda "Araçlı uçaksavarlar"). Gepard 2027-01-02'de ("Radarlı 35 mm'likler ve füzeli araçlar"); Type 87 sonra.
  - Diğerleri: `terrain.ts`, `scenery.ts` (yakın ağaç, kaya, çiftlik), `palette.ts`.
  - **Harita süsleri** (2026-11-13, `decor.ts`): haritanın dekor şehirleri, sokakları, şehirleri bağlayan yollar ve yol boyu
    köyler kaldırıldı (yalnız çizimden: `CITIES` arazinin düzlüklerini ve başlangıç yeri kuralını biçimlendirmeye devam
    eder, eski kayıtlar bozulmasın; arazi örtüsü `cities: []`). Yerine her harekâtta az sayıda süs: küçük köyler (toprak
    yol, yola bakan evler, kuyu, ahır; bazen bir ev yıkık), tek çiftlik evleri, yıkık evler, terk edilmiş maden ocakları
    (200 km'de ~5 köy, ~9 ev, ~3 maden; alanla ölçeklenir). Yerler ana üslerden tohumlanır (aynı kayıt aynı süsler), ana
    üslerden ≥14 km, birbirinden ayrı, düz ve kuru yerde. Yalnız görüntü: üstüne yapı kurulan süs gizlenir
    (`landcover.ts` `builtNear`), kapladığı yere ağaç konmaz (`setDecorClearings`). Modeller `cityModels.ts`
    (`buildDecorModel`: `ruin`, `oldmine`, `barn`, `well`; köy evleri `buildCityModel`); bir süs tek ağ (`ArchBatch.setOrigin`),
    yıkık parçalar hasar gölgelendiricili ikinci malzemede, zemin ve bitki sağlam malzemede. Köylerin ~%65'i ve tek evlerin yarısı gece ışık yakar (sokak lambası, kuyu feneri, pencere); ötekiler karartmada (`setArchLit` 0). Haritada sönük işaret (`.dlabel`, `updateLabels`): 9 km'den yakında simge ve ad (Köy, Çiftlik evi, Yıkık ev, Terk edilmiş maden), uzakta yalnız simge; etiketler kapalıysa ya da üstüne yapı kurulduysa yok. Kurulum kare başına ~5 ms
    dilimle, kameraya yakın olan önce; kameradan 16 km ötesi ve harita görünümü çizilmez.
  - **Boyalı zemin** (2026-12-13; Anakara ve Takımadalar, her kalitede; Kanyonlar boyanmaz, ağı ortak: aşağıda "Kanyonlar zemini"):
    - Renk dünya konumundan hesaplanır (`groundPaint.ts`: dönük parseller, çit, toprak yol, tek tek taçlı orman, kumsal, kaya,
      zirve karı, dağ gölgesi), her karede değil: kameranın çevresinde iç içe düzeylere bir kez boyanır (`groundBake.ts`: sarmal
      dizi doku, yalnız görünen dikdörtgen, kare başına piksel bütçesi `paintBudget`; yükleme ekranında ve kayıtta hepsi birden).
      Malzeme `groundMaterial.ts` (ışık, bulut gölgesi, yakın ot, su dalgası dokudan), ağ `groundMesh.ts` (uzaklıkla seyrelen dörtlü
      ağaç, tek çizim; en ince düzey simin yükseklikleri). Yapıların gölgesi zemine bir kez işlenir (`groundShadow.ts`, her kalite).
    - 3B ağaçlar boyalı taçların üstünde (`groundTrees.ts`, yerleri `groundFn.ts`): gölgelendiricideki formül değişirse `groundFn.ts`
      de değişir. Halka `QUALITY.ground.ring` × `FLORA_DIST.ring`; bitki uzaklığı artık her kalitede.
    - Yapının çevresinde orman 50 m geride başlar (2026-12-17, oyuncu bildirimi #96; `gameRenderer.ts` `WOOD_GAP`, eskiden 25 m:
      yatık bakışta ağaçlar evin önünü kapatıyordu). 3B ağaç ile boyadaki taç, orman tabanı ve gölge aynı daireleri okur (`Circle.wood`;
      `groundPaint.ts` `gOpens`, sığmayan dikdörtgen bölünür), kenarı hafif dalgalı (`openWobble`). Yıkıntının üstünde orman bitmez.
    - Gürültü dokudan (`noiseTex.ts`; yapılar ve çöl de). Bağlam kaybında boyama baştan (`groundBake.ts` `drop(true)`: eski
      bağlamın nesneleri silinmez). Yapılar: ekranda `QUALITY.cut` pikselden küçük parçalar çizilmez (`arch.ts` `cutParts`);
      ArchBatch köşeleri sayfa havuzunda. Gök opakların sonunda çizilir (yere bakan kamerada hesaplanmaz).
    - Hazırlık (`warm.ts`): sonradan kurulan ağların malzemeleri yükleme ekranında boş ağla derlenir (`warmMesh`: yapı, ağaç, uçak
      boyasının üç türü, `STORE_MAT`, Blender dokulu top). Yeni malzeme türü eklenince oraya da ekle, yoksa ilk göründüğü an oyun
      donar (deneme scratchpad `grafik/ilkler.cjs`). Blender dokuları kare başına bir doku gönderilir (`models.ts` `uploadTextures`),
      boya ancak dokuları gidince hazır sayılır. Model ışınları (askı yeri, arma) ızgarayla (`Probe`, ~80× hızlı; eski yol
      `verticalSlow` yalnız denemede).
    - Ayarlar: `QualityPreset.ground/plants/cut`. Yeni bilgisayar oyuncusunun ilk harekâtında kalite ölçülen boyama hızına göre
      seçilir ve bildirilir (`rateDevice`, `pickQuality`, `graphics.auto`; telefonda hiç, elle seçince kapanır). Kalite değişince
      modeller arka planda hazırlanır (`prepareModels`, `modelDetail`). Otomatik çözünürlük `autoRes.ts`; kare hızı göstergesi
      `ui/fpsMeter.ts` (`graphics.showFps`).
    - Kalite önerisi (2026-12-13; `game.ts` `offerQualityUp`, `settings.ts` `qualityUpOffer`, anahtar `warsim.kaliteOneri`): otomatik
      seçimden önce gelmiş, Düşük ya da Orta'da kalmış bilgisayar oyuncusuna bir kez. Cihaz ölçülmüş ve daha yükseğini kaldırıyor olmalı,
      harekâtın ilk 45 sn'si (pencere yokken) akıcı geçmeli (≥ 45 kare/sn, 30 sınırında 27); akıcı değilse o açılışta sorulmaz. Telefonda,
      pil tasarrufunda, senaryoda ve öğreticide yok. Kalite otomatik ya da elle seçilince de anahtar yazılır. Kabul edilince kalite hemen
      değişir. Deneme scratchpad `grafik/kalite_oneri.cjs`.
    - Ölçüm (telefon Düşük, canlı → yeni): üs görünüşü 1,05 → 0,29 milyon üçgen; ekran kartı (7 görünüş, 3× piksel) Anakara 16,7 →
      8,0 ms, Kanyonlar 219 → 18,5 ms; ilk kullanım donmaları 300–600 ms → çoğu 70 ms altı. Denemeler scratchpad `grafik/`
      (`catlak2.cjs` delik, `ucgen.cjs`, `uzak.cjs`, `ilkgiris.cjs`, `baglam.cjs`; önce/sonra çekimleri `onceson.cjs`).
  - **Kanyonlar zemini** (2026-12-13; `desertGround.ts`, `terrain.ts` `desertGroundMaterial`): ağ öteki haritalarınki (`groundMesh.ts`
    `style`: çölde en ince düzey simin yükseklikleri birebir, etekler üç kat derin; yarlarda iki düzeyin kenarı arasında yüzlerce metre
    var), renk ve gölge piksel başına, girdileri dokulardan. Eskiden 128 hücrelik parçalar köşelerinde renk, normal, kapalılık, su ve
    kaide taşıyor, 43 km'ye dek tam çözünürlükte çiziliyordu.
    - Su derinliği boyacının yükseklik dokusundan (`gHeightTex`). Normal, arazinin kapalılığı (sekiz yönde ~2 km'ye dek ufuk, eski köşe
      hesabının adımları) ve anıt vadisi payı ekran kartında bir geçişle `dzSurf`'e (harita açılınca bütünü, arazi düzleşince o yer:
      `region`; bağlam kaybında baştan). Ardıç örtüsü × yapı açıklıkları ve kaide payı işlemcide `dzAux`'a (açıklık değişince o yer).
    - Renk eski köşe renginin aynısı (`dzColor` = `desertColor` + ardıç kuralı; 200 ve 110 m eşikleri birkaç metrede yumuşar, sRGB'den
      doğrusala üçüncü derece yaklaşım). Ağın sıklığı `DESERT_DETAIL` ile ayrıca ayarlanabilir (1: öteki haritalarla aynı; uzaktaki
      yarlar biraz yumuşak ama eski testere dişi yok).
    - Ölçüm (844×390, 3× piksel, 7 görünüş; önceki sürüm → yeni): arazinin üçgeni Düşük 270–594 bin → 37–124 bin, Yüksek → 85–175 bin;
      çizim 8–29 → 1; ortalama renk farkı en çok 0,4 basamak. Masaüstü kartında arazinin süresi iki sürümde de ~0,4–1,5 ms (bu düzeyde
      ölçüm ±0,5 ms oynuyor; canlı sürümde 5,9–12,5 ms idi). Telefon benzetiminde (işlemci 4×) harekâtın kurulması 15–17 → 10 sn,
      hazırlık 3,0–3,4 → 1,9 sn; ilk 15 sn'de 7–12 takılma (en uzunu 0,45 sn) → hiç.
    - Ekran kartı ölçümünde kareler art arda çizilir (`grafik/kanyon_olc2.cjs`): aralarında bekleyince kart boşta hız düşürüp sonucu
      3–4 kat şişiriyordu. Öbür denemeler scratchpad `grafik/`: `kanyon_var.cjs` (gölgelendirici parçalarının payı; çoğu `dDesert`),
      `kanyon_insa.cjs` (yapı kurma ve yıkma, harita ve boy değişimi, bağlam kaybı), `madde6_resim.sh` ve `madde6_yukle.sh` (önceki
      sürümle yan yana resim, ölçüm ve kurulum süresi).
  - `groundTex.ts` (2026-11-13): açılışta üretilen 256 px'lik karo doku. Arazi iki ölçekte okur (her kalitede: ucuz;
    yordamsal arazi dokusu yalnız Yüksek'te kalır), ağaç taçları bir kez (`scenery.ts` `leafy`). Ağaç geometrileri
    `props.ts`: taç köşeleri ton taşır (alt koyu, üst açık); yakın yapraklı ağaç 68, iğne yapraklı 32 üçgen.
    - Taç normalleri öbek merkezinden dışa (`roundNormals`; ağaç malzemelerinde `flatShading` yok): köşeli taç "oyuncak"
      gibi duruyordu (2026-11-17). Yapıların ağaçları (şehir, çiftlik, üs; az sayıda) `broadleafGeo(renk, true)`: ince
      bölünmüş, gürültüyle bozulmuş öbekler ve dallar; arch yüzeyi `SURF.leaf` (gövde köşe rengi kırmızıya yakın olduğu
      için ayrılır). Çiçek tarhları `SURF.flowers` (yaprak zemininde çiçek benekleri; düz renkli küp değil).
  - **Boş arazi ağaçlı** (2026-11-10): `landcoverGen.ts` ormanın dışındaki açık araziye de seyrek ağaç ve koru yazar
    (`open`, tarla, şehir, üs yeri, ağaç sınırı ve uçurum hariç). Yakın ağaçlar `scenery.ts`'te çiftlik ve süs (`decor.ts`)
    çevresine dikilmez (`keepOut`, 40 m hücre; `buildSettlements` doldurur). Yalnız görüntü: sim arazisi değişmez.
  - **Çiftlikler** (2026-11-17, `farms.ts`): yerleri `scenery.ts` seçer (`farmSpots`, `farmVersion`; üstüne yapı kurulunca
    liste yenilenir). Kameradan 3,2 km'ye kadar ayrıntılı model (`cityModels.ts` `farmyard`, `farmBarn`, `silo`, `coop`,
    `paddock`, `orchard`; çiftlik evi şehir evi), ötesinde örneklenmiş kutular. Model görününce o çiftliğin kutuları
    gizlenir. Kurulum kare başına dilimle, ~8.500 üçgen, tek kurulum ~15 ms.
  - Kayalar `props.ts` `rockGeos`: üç biçim (yuvarlak, yassı, sivri), 36 üçgen (on iki yüzlü). Binlerce kaya var: 80 üçgen
    ekranı ~130 bin üçgen ağırlaştırıyordu. Taş dokusu `scenery.ts` `stony`.
  - Bomba, roket, paraşüt `munitions.ts` (köşe renkli tek geometri).
  - **İnşaat görünümü** (`construction.ts`, `structures.ts` `sync`): bina yerel kırpma düzlemiyle yerden yükselir
    (`renderer.localClippingEnabled`). Ana gövde inşaatın %90'ında tamamlanır, baca ve kuleler son %10'da. Her binanın
    çevresinde ahşap iskele, büyük yapıda vinç ve malzeme yığını; hava üssünde iskele yok.
    - Bina gövdesi `ArchBatch`'in parça başına yüzey türünden bulunur (`userData.surfs`). Parçaları birbirine bağlı tesiste (derin ocağın
      bant galerileri) bu yol bütün tesisi tek kafese sokar: yapı iskele yerlerini ve vinci kendi verir (`BodyInfo`, `deepMineSites`).
    - Yapı ışıkları inşaatta ve yıkıntıda sönük (`structures.ts` `lampsOn`; yarım kulenin üstünde ikaz lambası yanıyordu).
  - **Derin maden ocağı** (2027-01-02, `deepMine.ts`; kullanıcı: "2. nesil uçakların olduğu dönemden gibi"): 1960'ların ocağı, sıradan ocaktan
    ilk bakışta ayrılsın. İki beton kuyu kulesi (tepede camlı vinç dairesi, yanıp sönen kırmızı ikaz), tuğla ve şeritli sac kuyu binası,
    kömür yıkama tesisi, konik beton çöktürme havuzu, ayaklı kapalı bant galerileri, altından tren geçen yükleme silosu, kömür yığını
    (serici bant, dozer, damperli kamyon), üç katlı camlı büro, servis otobüsü ve otopark, portal vinçli malzeme sahası. ~12.900 üçgen
    (sıradan 9.800). Araç gövdeleri `SURF.plain` (`SURF.metal` yıpranması üst yüzlerde leke gibi). Tuğla ve vurgu rengi kimlikten.
    Model değişince: `node tools/uretim/yapilar.mjs deepmine` (inşa menüsü) ve `node tools/uretim/gorseller.mjs yapi-deepmine-0
    yapi-deepmine-1 yapi-deepmine-2` (hazine).
  - Hava üssü ve fabrika ayrıntıları (`structures.ts`): `watchOffice`, `airfieldFire`, `fuelFarm`, `fuelBowser`,
    `aircraftTractor`, `starterTrolley`, `windsock`, `latticeMast`, `waterTower`, `bombTrolley`.
    - Üs ~89 bin (araçlarla), fabrika ~36 bin üçgen (öncesi 50 ve 23 bin).
    - Üs araçları `airfieldVehicles.ts`: tanker, çekici, ambulans, akü arabası. `y` zeminin kotudur: apron betonu
      0,9 m, araç hangarı ve kamp avlusu 0,3 m; eskiden y=0'dı, araçlar betona gömülüyordu. Erken erişimde Orta ve Yüksek'te
      Blender modelleri (`vehicleModels.ts`, aşağıda "Üs araçları Blender'da").
    - Üs yapıları Blender'da (2026-12-18/19; kış yayınıyla ana oyunda): harekât kulesi, itfaiye, dört baraka ve su kulesi.
      `render/buildingModels.ts` (`BuildingModel`) doku setlerini yükler (`SETS`: `kule`, `us`; ad → set `setOf`, set başına malzeme).
      `tools/blender/kule.py` → `public/yapi/kule.*` (~2,2 MB), `tools/blender/us.py` → `public/yapi/us.*` (itfaiye, `kisla`,
      `su_kulesi`; üçü tek 2048 atlasta, ~30 px/m, ~2,1 MB). Kodla kurulan bu yapılar tek ArchBatch'te ayrı grupta (`modelCode`);
      Orta ve Yüksek'te inşaat bitince modeller iner, kodla kurulan gizlenir (`syncModels`, yerler `modelAt`); Düşük'te ve model inene
      dek kodla kurulan. Kaide döşemesi, itfaiyenin önlüğü, itfaiye araçları ve lambalar kodda kalır (iki hâlde aynı; su kulesinin
      engel lambası tepelikte, 23,55 m). Yeri `OFFICE_X/Z`, itfaiye (−300, 760), barakalar x −500 / z 180–450, su kulesi (−580, 520).
      Camlar `archBakedMaterial`
      pencere kipinde: `_aos` G camın yansıtıcılığı (kodla kurulan pencerelerle aynı Fresnel'le gök), B gece yanan pencere (aynı
      sıcak ışık, yalnız gece; hasarla kırılır). Kar dokuda (malzeme kar eklemez): kışın ayrı örtüler (`<yapı>_kar`). Duvar dibi karı ana
      yığında (`snowBodies`'e gövdeler, kapı önleri `snowClear`), iki hâlde de aynı; kodla kurulan hâl yalnız çatı karı alır
      (`SnowOpt.noDrift`). Yakın/uzak görünüş ekranda metre başına 3 CSS px'te (`NEAR_PPM`, panayırla aynı). Telefon (4×, kış, yapıların
      önünde 30–430 m): modelli ile kodla kurulan arasında fark ±1 ms (gürültü), yapılar 34,8 bin üçgen (kodla 10,7 bin). Kule 10,6 bin üçgen
      (uzak 2,8 bin), kar 6,2 bin. Lambalar ve yılbaşı süsleri (korkuluk ve saçak ampulleri, çelenk, ağaç) koddan, iki hâlde aynı.
  - Yıpranma `arch.ts` (`COLOR`, hasarın önünde; üçgen maliyeti yok): duvar dibinde kir, üst kenardan yağmur izleri,
    köşe gölgesi, geniş çatılarda leke. Bütün yapılara uygulanır.
  - Kemer çatılı yapıların (ambar, Nissen, cephanelik) alın duvarı `archWall` ile kemer biçiminde, kapı duvar yüzünde:
    kutu duvar kemerin dışına taşıyordu (2026-11-17). Fabrikanın üç ambarı ayrı (30 m, 40 m arayla; eskiden iç içeydi).
  - **Güneş gölgesi** (2026-11-17, `shadows.ts`): yalnız Yüksek kalitede, Ayarlar → Grafik → Güneş gölgesi
    (`graphics.shadows`). Gölge düşüren ve alan bayrakları yeniden çizimde konur (`mark`: yapılar, çiftlikler, süsler;
    opak Lambert/Standard düşürür, arch malzemesi alır); arazi parçaları ve yollar hep alır. Gölge haritası her karede
    çizilmez: kamera kayınca, yakınlaşınca, ışık dönünce, en geç saniyede bir. Işık her kare gölge alanının ortasına
    taşınır, yön `atmosphere.lightDir`'dedir (`sun.position` artık yön değil). İnşaat kırpması gölgede de geçerli
    (`clipShadows`). Yalnız yakınlaşınca açık (kamera 2,2 km'den yakın, 2,6 km'de kapanır; `NEAR_ON`/`NEAR_OFF`): asıl
    maliyet gölge alan her pikselin 16 örneği. Telefon çözünürlüğünde (2532×1170, masaüstü ekran kartı) 1,5 km'de +1,5 ms,
    700 m'de ~+0,7 ms; strateji görünümünde (her yere gölge alırken) 4,6 → 8,6 ms idi.
  - Efekt ve model büyütmesi kamera uzaklığına bağlı (`rig.fxScale`, `rig.modelScale`).
- **`src/audio/`:**
  - `sound.ts`: Web Audio, kanallar, örnek bankası.
  - `battle.ts`: kameraya göre duyulma, Doppler, geçiş sesleri.
  - `alerts.ts`: oyuncuya uyarılar.
  - Ses dosyaları `public/sounds`; künye `credits.ts`.
  - Ses yenilemesi (2026-12-19, kullanıcı: "haritada bütün uçakların sesi geliyor"; yine yalnız gerçek kayıt):
    - Duyma `hearing.ts`: kulak kameranın baktığı yerde (izlenen uçak ya da `rig.target`), yarıçap ~0,3 × kamera uzaklığı + 300 m;
      yakınlaşma kazancı (1200/d)^0,7, en çok 0,55, 30 km'de susar. Motorun önü ve arkası kameraya göre (`facing`).
    - Silahlar `guns.ts`: atış bankalarından (`gb_`, `gf_`) gerçek atış hızında döngü; döngü işçide kurulur (`gunMix.ts`,
      `gunMixWorker.ts`; kayıt kipinde ana iş parçacığında). Dakikada 420 atıştan yavaş silah atış atış.
    - Motorlar `engines.ts`: aileler (merlin, db, büyük ve küçük yıldız, jetler), alçak ve yüksek katman, 3+ pervaneli bombardımana
      `eng_bomber4`, en yakın iki çok motorlu uçağa vuru kopyası; uçak başına ±%2 devir ve ton.
    - Ortam `ambience.ts`: yüksek rüzgâr, gündüz, gece, deniz, kış, çöl ve uzak gürleme yatakları. Yağarken iki yatak daha (2026-12-31):
      yerde ve bitkide `amb_rain`, sacda `amb_rain_metal` (park eden ve izlenen uçak, hangar çatısı, top). Düzeyleri damlanın çarptığı yere
      yakınlıktan (`gameRenderer.ts` `hearRain`): kamera uzaklaştıkça azalır, bulutun üstünde susar.
    - Düzey eskiyle ±2,5 LU içinde (8 kayıt çekimi); `battle.frame` 4× yavaş işlemcide ortalama ~0,4 ms. Ses dosyaları 3 → 6,6 MB.
- **`src/ui/`:** DOM arayüzü: HUD, paneller, planlayıcı, araştırma, pazar, inşa, ana menü, haberler, geri bildirim
  (`feedback.ts`; sunucudan warsimbox@gmail.com'a e-posta, e-postalı hesap gerekir, ad hesaptan; `worker/index.ts` `sendFeedback`), hesap penceresi (`loginBox.ts`), skor tablosu (`leaderboard.ts`, ana menüde Skorlar sekmesi; ilk 5, "Tüm oyuncuları göster" ile kaydırmalı liste (sunucu ilk 200), oyuncunun kendi satırı sırasına göre renkli), profil
  (`profile.ts`: ad etiketi ya da Menü → Profil; skorlar, sıra, şifre değiştirme).
  - Hesap pencereleri (2026-12-03) koyu (`style.css` `.login` değişkenleri: giriş, hesap açma, kod, kurtarma kodu, e-posta sorusu,
    profil). Giriş, hesap açma ve şifremi unuttum geniş kartta (`.lg-card`): solda hesabın kazandırdıkları, sağda form; alan adları
    görünür (`.lg-field`), yer tutucu yalnız biçim ipucu. Geliştirmede yerel API kapalıysa ileti `npm run serve`'i söyler (`api.ts` `dev_api`).
  - Profil (2026-12-03): koyu (`.profile`), 760 px*ui geniş (2026-12-16; oyuncu penceresiyle aynı); üstte baş harf, ad ve rozetler;
    sonra sırayla skorlar (altı kutucuk: harekât, düşürme, zafer, kazanç, hava kuvveti, süre), ülke ve uçak istatistikleri,
    "Skorlarım ve oyuncu profilim herkese açık olsun" kutusu, sandbox sonuçları; altta hesap ve katkı yan yana. Skor sekmeleri Toplam
    ve her harita (`profileStats.ts` `scoreBox`): Toplam skor tablosunun değerleri (sıra, bu hafta); harita sekmeleri sunucunun `campaigns` tablosundan (`map`
    sütunu, migration 0014; istemci `StatsReport.map` gönderir, harekâtın ilk bildirilen haritası kalır), sıra yok. Bir dakikadan
    kısa harekât sayılmaz. Skor tablosu harita bilmez (kullanıcı: şimdilik aynı kalsın). Deneme: scratchpad `profil_dene.cjs`
    (sahte `/api/profile`). Geçmiş harekâtlar `tools/harita_doldur.mjs` ile doldurulur (canlıda migration 0014'ten sonra bir kez): buluttaki kaydın gzip verisinin
    başından harekât kimliği ve harita; 19 Ekim 2026'dan (haritalar) önce biten harekât anakara. Kaydı silinmiş sonraki harekât boş kalır.
  - Ülke ve uçak istatistikleri (2026-12-10, kullanıcı isteği; migration 0017): Profil'de skorların altında ülke başına oynama süresi
    (çubuk, yüzde), altında harekât, zafer ve düşürme sayısı (2026-12-16; 0 olan zafer ve düşürme yazılmaz; erken erişim harekâtında
    zafer sayılmaz, düşürme uçaklarınkidir: `worker` `flownQueries`; oynanmayan ülkeler sönük ve sonda) ve en çok uçurulan uçak (kart
    görseli, kalkış ve düşürme) ile sıradaki dört uçak (kısaltmayla). Bilgisayarda ülkeler ve uçaklar yan yana, kaydırmadan görünür
    (2026-12-16, kullanıcı isteği; eskiden kutunun altında ve alt altaydı). Ülke verisi yokken de beş ülke "henüz oynanmadı" diye
    durur. Sim `Team.typeStats` (tür → [kalkış, düşürme]; kalkış `spawnFromAirframe`'de, düşürme `creditKill`'de; kayda yazılır,
    eski kayıtta boş başlar), skor bildirimi `nation` ve `aircraft` (harekâtın toplamları) gönderir, bekleyen bildirimler tür başına en
    büyükle birleşir. Sunucu (`noteNationAircraft`) `campaigns.nation`'a ilk bildirilen ülkeyi, `campaign_aircraft`'a tür başına en
    büyükleri yazar (sayılar harekâtın oyun süresine göre kırpılır). Migration uygulanmadan worker eskisi gibi çalışır, Profil bölümü
    çizilmez. Ülke seçimi erken erişimde: erken harekâtları da sayılır. Deneme: scratchpad `profil/ulke_dene.cjs` (sahte API, ekran
    boyları), `profil/sunucu_dene.mjs` (yerel `wrangler dev`, migration öncesi ve sonrası).
  - **Oyuncu profili** (2026-12-15, kullanıcı isteği; önce erken erişimde denendi, 2026-12-16'dan beri ana oyunda; `ui/player.ts`): skor
    tablosunun her satırında sıra ile ad arasında yalnız simgeli düğme (`.lb-prof`; dokunma alanı satırın boyu, en az 36×32 px). O
    oyuncunun profilini yalnız bakmaya açar (`PlayerBox`); oyuncunun kendi satırında kendi Profil penceresi açılır. Skor kutucukları,
    ülkeler ve uçaklar Profil'le aynı çizim (`ui/profileStats.ts`; `own` metnin kime yazıldığını söyler).
    - Görünenler: ad, hesap seviyesi ("3. seviye hesap"; seviyesi olmayanda "Ücretsiz hesap"), rozetler (adlarıyla, katkı puanı dahil),
      skorlar (Toplam ve haritalar, sıra, bu hafta), harekât sayısı, ülke istatistikleri, en çok uçtuğu uçaklar. Seviye ve ülkeler verisi
      olmayan oyuncuda da yerinde durur (2026-12-16, kullanıcı: eksik görünüyordu): ülkeler sönük, altında sayımın 10 Aralık 2026'da
      başladığı yazar. Bilgisayarda pencere 760 px: ülkeler ve uçaklar yan yana, kaydırmadan görünsün. Sunucu `GET /api/player?name=` (`worker/index.ts` `playerProfile`) yalnız bunları gönderir; hesaptan
      okunan sütunlar tek tek yazılıdır. E-posta, tarihler, kayıtlar, ödeme, geri bildirimler ve sandbox sonuçları gitmez. Sıra
      tablodaki yerle aynı kuralla sayılır (eşit değerde ada göre).
    - Skorunu gizleyen oyuncunun profili de açılmaz; yanıt olmayan adla aynıdır (404 `no_player`). Ana sunucuda tablo gibi herkese
      (misafir dahil) açık, erken erişim sunucusunda yalnız 3. seviyeye.
    - Herkese görünen yeni bir alan eklenirse Gizlilik ve KVKK metni ("Herkese görünenler") ve `LEGAL_VERSION` da değişir.
    - Deneme: scratchpad `oyuncu/` (`tohum.mjs` yerel deneme oyuncuları, `sunucu_dene.cjs` (ana sürümde `ANA=1`), `rapor_dene.cjs` skor
      bildiriminden ülke istatistiğine, `icerik.cjs` bütün oyuncuların penceresi verisiyle, `dokun.cjs` gerçek dokunuş ve bağlantı
      durumları, `ekran.cjs` görüntüler, `son.cjs` derlenmiş sürümde kısa oyun) ve `anaprofil/` (`kendi_cek.cjs`, `tam_cek.cjs`: kendi Profil'i).
  - **Katkı puanı** (2026-11-24; kurallar `shared.ts` `feedbackStep`, `CONTRIB_RANKS`): geri bildirimde tür seçilir (hata raporu /
    öneri), "Gönder"de "İncelensin mi?" sorulur. İncelenen mesaj `feedback` tablosuna yazılır (migration 0011), yöneticinin
    e-postasında imzalı karar düğmeleri (`reviewLinks`; imza ADMIN_KEY ile mesaj ve işlem başına): düğme `/api/feedback/review`
    onay sayfasını açar (GET yalnız gösterir; Gmail bağlantıları kendiliğinden açabilir), puan "Onayla" (POST) ile verilir.
    Hata doğrulandı 50, öneri kabul 30, yapıldı +20; uygun değil ve tekrar 0. `accounts.contrib` her kararda mesajlardan yeniden
    hesaplanır; oyuncuya durum e-postası gider (`worker/feedbackStatusMail.ts`, yenilik izninden bağımsız: kendi isteğinin
    sonucu). 13 rütbe (`badges.ts` `rankSvg`, kalkan biçimi; destekçi rozetleri yuvarlak): Profil'de rozet, ilerleme çubuğu
    (sıradaki rütbenin adı ve rozeti gizli) ve mesajların durumu; skor tablolarında adın yanında. Puan artınca ana menüde kısa
    bildirim (`game.ts` `noteContrib`, `warsim.katki.<ad anahtarı>`). Bekleyenler: `node tools/admin.mjs geri-bildirim`.
    Hesap başına günde 3 geri bildirim (`shared.ts` `FEEDBACK_PER_DAY`). Destekçi seviyesi kararla kazanılan puanı artırır (2026-12-01,
    `contribMul`: 1.: +%50, 2.: +%100, 3.: +%150; karar anındaki seviye, önceki puanlar değişmez).
    Onay sayfası mesajın şu anki durumunu, tarihlerini ve yalnız geçerli düğmeleri gösterir (`validLinks`); aynı karar ikinci kez
    uygulanmaz (409). Her yönetici e-postasında ve onay sayfasında "Tüm geri bildirimler" (`/api/feedback/list`, imza `listToken`;
    bekleyenler önce). Kararla isteğe bağlı not (`feedback.note`, migration 0012, en çok 500 karakter; boş not öncekini silmez):
    oyuncunun durum e-postasında "Geliştiricinin notu" ve Profil'deki mesaj satırında.
    Eski sürümlerin "Steam'de _ $ veririm" fiyatı sunucuda hâlâ kabul edilir (önbellekteki eski paket); arayüzden kalktı.
  - `news.ts`: haberler (görünüm; verisi `newsData.ts`). Yeni haber `newsData.ts`'te listenin en üstüne yazılır ve izin
    verenlere e-postayla da gider (İngilizcesi `newsEn.ts`; ekran görüntüsünde yazı varsa
    İngilizce görseli `cover` ve `files` ile verilir). Okunmamış işareti kendiliğinden çıkar: açılan haberin kimliği hesaba
    yazılır (`accounts.news_seen`), misafirde işaret yok. `MARK_DAYS`'ten eski haber işaretlenmez. Kapak 1600×900; ana menüdeki kutuda alt
    %40'ına başlık biner (orası sakin ve koyu kalsın), telefonda açık haberde üstten ve alttan kırpılır: görünür kalacak yer `focus`.
    E-postaya ilk üç bölümün ilk maddesi (yoksa ilk cümlesi) girer: tek başına okununca anlaşılmalı.
    `go: { text, href }` bölümün altına bağlantı düğmesi (2026-12-30; Play uygulamasında mağaza ve indirme, launcher'da indirme düğmesi
    gizli: `goHere`). Sosyal simgeler `social.ts` `SOCIAL` (ilk sırada Discord; teşekkür e-postası `worker/thanksMail.ts` kendi listesinde).
  - Ayarlar penceresi (2026-11-20, `settingsMenu.ts`; değerler `settings.ts`): sekmeler (Grafik, Ses, Harita, Bilgi paneli, Oyun),
    gruplu satırlar: simge, ad, kısa açıklama, sağda denetim. Kaliteye bağlı seçenek o kalitede yoksa kilitli. Yeni ayar eklerken
    açıklamasını ve simgesini de yaz. `modals.openSettings(sekme, öneri)` belirli sekmeyi açar.
  - Performans tanısı (2026-11-25, oyuncu bildirimi: güçlü PC'de büyük haritada 4 saat sonra 5 kare/sn; tekrarlanamadı: 2 botlu
    büyük haritada 8 saatlik oyun zamanında kare 3–6 ms, birikme yok; ölçüm `tools/sim/gec_oyun`, tarayıcıda `tools/denetim/gec_oyun.cjs`):
    - Çizici güçlü ekran kartı ister (`powerPreference: 'high-performance'`; iki kartlı dizüstünde tarayıcı dahili kartı seçiyordu).
    - Tarayıcı yazılımla çiziyorsa (SwiftShader, llvmpipe: Chrome'da donanım hızlandırma kapalı; `diag.ts` `gpuInfo`, `renderer.gpu`)
      harekâtta bir kez uyarı: hızlandırmanın nasıl açılacağı ve çözünürlüğü düşürme (`game.ts` `warnSoftwareGpu`, `warsim.gpuWarn`).
    - Hata raporunda "Teknik bilgileri ekle" kutusu (varsayılan işaretli): kare hızı, ekran kartı, tarayıcı, ekran, grafik ayarları,
      oyun süresi ve dünyanın kalabalığı (`diag.ts` `diagText`, `game.diag()`) yönetici e-postasına gider (`feedbackMail` `diag`).
      Gizlilik ve KVKK metninde yazar; eklenen bilgi değişirse metni de güncelle.
  - Tanıtım arası ("reklam", 2026-11-27, `ui/ads.ts`): oyunun kendi tanıtımları, sırayla (`KINDS`; Japon uçakları ve beş hangar tanıtımları
    2026-12-11'de kalktı, kullanıcı kararı; radar ve soğuk hava tanıtımları 2026-12-21'de kış yayınıyla kalktı): günlük görev hatırlatıcısı (`quests`,
    2026-12-21: biten görev hangar anahtarı, anahtarla günlük mağazadan görünüm; hesapta bekleyen anahtar ya da bugünkü ilerleme; düğme Günlük görevler
    penceresini açar, misafire giriş orada; görsel `public/news/reklam-gorev.webp`, hangarda kızaklı B-17E; görevler kapalı sitede atlanır), destekçi paketi,
    arkadaşlarla oyna (`friends`, 2026-12-21: oda kur, en çok 5 taraf, "Şimdi gir", ayrılanın üssü 24 saat korumada; görsel `reklam-arkadas.webp`, ışıklı iki
    Spitfire; düğme yalnız kapatır), bilgisayar uygulaması (`desktop`, 2026-12-22: yalnız bilgisayardaki tarayıcıda, `desktopAd`: uygulamanın
    kendisinde, Play uygulamasında, dokunmatik cihazda ve Mac'te yok; görsel launcher, dile göre `reklam-masaustu(-en).webp`; düğme `/indir/`'i
    yeni sekmede açar), sandbox için iki tanıtım
    (aşağıda), geri bildirim
    (katkı puanı, rütbe), yeni harita Kanyonlar (2026-12-03'ten beri herkese açık, satın almaya yönlendirmez), ansiklopedi (görselde rastgele bir uçak, düğme ana sayfayı açar); reklam ağı ve veri toplama yok. Ekranı kaplar, arka plan buğulu, en çok 10 sn; ücretsiz oyuncu 5 sn sonra, destekçi (1. seviye ve üstü)
    hemen kapatır. Maça girişte (harekât başlatma ya da kayıt açma, yükleme bitince), maçtan çıkışta ve gerçek oynama süresiyle 30 dk'da bir
    (2. seviye 45 dk; 3. seviye hiç; erken erişim sunucusunda hiç yok, `allowed` `EARLY`, 2026-12-11 kullanıcı kararı). Sayaç kalıcı (`warsim.reklam`: toplam ve son reklamdan beri, yalnız harekâtta hız > 0 iken sayar).
    İlk 1 saat, öğretici, senaryo ve kayıt kipi reklamsız; Google Play uygulamasında (`IN_PLAY_APP`) yalnız satın almaya yönlendirmeyenler
    (sandbox, geri bildirim, Kanyonlar, ansiklopedi). Açıkken simülasyon durur (`game.ts`
    tick: `scale` 0), seçilen hız, planlayıcı ve açık pencereler olduğu gibi kalır; tuş, dokunuş ve geri tuşu reklamda kalır (`keyGuard`,
    `onBack`). Destekçi tablosunda "Tanıtım arası" satırı. Deneme: scratchpad `reklam_dene.cjs`.
    Uçaksavar araçları tanıtımı (2026-12-24, `vehicles`, erken erişim; sessiz döngü video): her cihazda bir kez sıranın önüne geçer
    (`FRESH`). Araçlar ana oyuna gelince kaldır ya da metnini değiştir. Haberde satın almayı anlatan bölüm (fiyat, nasıl alınır)
    `buy: true` taşır, iki dilde de: Play uygulamasında gizlenir, sitede altında seviye yükseltme düğmesi çıkar (`news.ts`).
    - Sandbox tanıtımları (2026-12-15, kullanıcı kararı): harekât emri (`order`: daktilo yazılı kâğıtta üstü çizilip elle değiştirilen değerler,
      "Onaylandı" damgası; tutarlar `START_MONEY`, `SB_MONEY_MAX`, `MAX_ENEMIES`'ten) ve "Ya ilk günden jetlerin olsaydı?" (`era`: aynı apronda
      dört dönemin avcısı, `public/reklam/donem-1…4.webp`; ABD'nin dönem filosu `eras.ts`'te değişirse yeniden çekilir). Alttaki not ve düğme
      (`sandboxEnd`) oyuncuya göre: seviyesi yetmeyene sitede destekçi paketi (2. seviye seçili), 2. seviyeye "hesabında açık". Google Play
      uygulamasında yalnız nasıl oynandığı yazar: fiyat, site ya da satın alma sözü yok, düğme yalnız kapatır.
    - Görsel ve yazı tipleri inene dek hareketler bekler (`ad-wait`, en çok `ART_WAIT`). Yazı tipleri `src/ui/fonts` (Special Elite, Kalam;
      yalnız Türkçe ve İngilizce harfler: `tools/yazi/kucult.py`), lisansları `public/lisans`.
    - Görsel alanda `cqh` kullanan tanıtımda yükseklik alanın kendi `min-height`'ından gelmemeli: Chrome `cqh`'yi 0 sayar, çizim kaybolur. En az
      yükseklik yazı sütununda (`.ad-text`), dikeyde görselin kendi `height`'ı.
  - Grafik bağlantısı koptu (2026-12-11, oyuncu bildirimi #83: Chromebook, harekâttan çıkıp açınca harita beyaz; `ui/glLost.ts`):
    WebGL bağlamı kopunca ekranı örten koyu pencere açılır, oyun durur (`game.ts` tick `scale` 0); bağlam geri gelince kalkar, kısa
    bildirim. Sayfa görünürken 5 sn'de gelmezse yeniden yükleme: hesapla harekâttaysa "Kaydet ve yeniden yükle" (otomatik kayıt yerine;
    kimliği `sessionStorage` `warsim.devam`, açılışta hazırlıktan sonra o kayıt açılır: `takeResumeId`), misafire yalnız "Yeniden
    yükle". Deneme: scratchpad `gb/gl_dene.cjs` (`WEBGL_lose_context`, bütün `/api` 503 ve sahte belirteçle çevrimdışı hesap).
  - Ekran kartı çökmesi (2026-12-30, oyuncu bildirimi: telefonda pencere her açılışta geliyor, yeniden yüklemek düzeltmiyor; `src/glGuard.ts`).
    Zayıf telefonda sürücü uzun süren tek işi çökmüş sayıp keser; ikinci kesilmede Chrome grafiği sayfaya ~2 dakika kapatır. Koruma:
    - Yükleme ekranında zemin parça parça boyanır, her parçanın bitmesi beklenir (`gameRenderer.ts` `paintSliced`, `warm.ts` `gpuDone`);
      telefonda önce hız ölçülür (`probe`), yavaşsa zemin dokusu 512, piksel oranı en çok 1,25. **Ekran kartına yeni bir büyük iş
      (doku pişirme, toplu boyama) eklerken onu da parçala, hepsini tek karede verme.**
    - Çökünce düzey `warsim.gl`'de saklanır: 1 hafif çizim (pil tasarrufu ayarları, kenar yumuşatma yok), 2 ayrıca ana menünün
      arkasında 3B yok, açılış resmi (`game.ts` `flatMenu`). Menüde ya da açılıştan sonraki 20 sn'de çökerse doğrudan 2 ve sayfa
      kendiliğinden yenilenir. Arka plandan dönerken kopma bellek içindir, sayılmaz. Oyuncu pil tasarrufunu kapatır ya da kaliteyi
      Düşük'ün üstüne alırsa sıfırlanır (`clearGlGuard`).
    - Chrome'un engeli sürerken geri sayımlı bekleme (`main.ts` `waitForGl`), açılınca oyun kendiliğinden başlar; kayıtlı çökme yoksa
      hata yazısının arkasında sessizce yeniden denenir (`retryGl`).
    - **Sade çizim** (2026-12-30, aynı oyuncu: kod `G2Z2 · PowerVR Rogue GE8320`; zemini boyayan gölgelendirici parça parça da çöküyor).
      2. düzeyde (`glPlain`) zemin ekran kartında boyanmaz: `plainGround.ts` köşe renklerini ve normallerini işlemcide hesaplar (yaz,
      kış, çöl; 2048² iki sıradan doku), `groundMesh.ts` düğüm başına sıradan ağ çizer (köşede doku okuma, örnekleme yok). Yapı ve
      yolların gölgelendiricisi kısadır (`arch.ts` `plainArch`: pencere, tuğla, boyalı gölge yok). Dizi doku, dokuya çizim ve
      `fenceSync` kullanılmaz (`gpuDone` tek piksel okur). **Zemine, yapılara ya da yollara yeni görünüm eklerken sade yolu da dene.**
      - Hazırlık parça parça (`gameRenderer.ts` `warmPlain`): sahnenin her parçası tek başına derlenip çizilir. Çökerten parçanın adı
        kodda (`G2C:scenery.near 3`) ve `warsim.gl` `skip`'te: sonraki açılışta çizilmez; zemin ve yapılar en yalın malzemeyle çizilir.
        Oyun sırasında çökerse çözünürlük bir basamak iner (`thin`).
      - PowerVR GE8xxx çökmesi beklenmeden bu düzeyde açılır (`presumeWeak`, `main.ts`); oyuncu ayarlardan çıkarsa yeniden uygulanmaz (`own`).
      - Deneme: scratchpad `gl30/sade.cjs` (ekran kartı adını taklit eder; `YAZ=1` yaz görünümü), `gl30/parca.cjs` (parçada çökme).
    - Pencerede kısa kod: `G2Z1 · ARM Mali…` = düzey, o anki iş (A açılış, Z zemin, D derleme, C çizim), çökme sayısı, ekran kartı.
      Oyuncunun ekran görüntüsünden okunur; sunucuya bir şey gönderilmez. Deneme: CDP `Browser.crashGpuProcess` (scratchpad `gl30/akis.cjs`).
  - İnşa çubuğu tek sıra (2026-12-11, oyuncu bildirimi #86): telefonda solda sekmeler, ortada yana kayan kartlar, sağda kapat (bilgi
    satırı ve açıklamalar gizli); masaüstünde Şehir kartları tek sırada, sığmayanlar yana kayar (tekerlek de; `build.ts`). Çubuk
    yarım saniyede bir yalnız değişen kısmı yazar (kaydırma yerinde kalır). Şehir sekmesi telefonda ekranın %55'i → %24–31'i,
    1366×768'de 399 → 252 px. Deneme: scratchpad `gb/yol_tel.cjs` (telefon, dokunuşla), `gb/masa.cjs` (masaüstü).
  - Duran oyun seyrek çizilir (2026-12-31, telefonda pil ve ısınma; `game.ts` `rest`, `stirAt`; `gameRenderer.ts` `unsettled`):
    duraklatılmış tek kişilik oyunda telefonda 1,5 sn dokunulmayınca, her cihazda da ekran pencereyle örtülüyken saniyede ~8 kare.
    Dokununca, kamera oynayınca, yapı görünümü, süs ya da zemin boyası kurulurken tam hız. Telefonda ana menü 30 kare, üstünde pencere
    varken 1 kare. Duraklatılmışken kendi kendine değişen yeni bir görüntü eklenirse `unsettled`'a yazılır, yoksa takılarak görünür.
    - Görünmeyen uçağın eklemleri ve parça matrisleri hesaplanmaz (`props.ts` `skipHidden`): gizli uçağın `matrixWorld`'ü eskidir,
      onu okuyan önce `updateWorldMatrix(true, false)` çağırır.
    - Çiftlikler ve süs köyleri karelere bölünerek kurulur (`farms.ts`, `decor.ts` üreteçleri; `busy`).
  - Kare hızı sınırı ve pil tasarrufu (2026-12-09, oyuncu isteği #64; `settings.ts` `FPS_CAPS`, `frameGap`, `setBatterySaver`):
    Grafik sekmesinde 30 / 60 / Sınırsız (varsayılan 60 = eski davranış; `game.ts` `loop`). Pil tasarrufu tek düğme: Düşük, %75,
    30 kare/sn, bulut ve gölge kapalı, bitki uzaklığı Yakın (2026-12-13); öncesi `graphics.saverPrev`'de, kapatınca döner; bu ayarlardan biri elle değişirse tasarruf
    biter (`dropBatterySaver`), öncekiler geri gelmez. Deneme: scratchpad `pil_dene.cjs`.
  - Ultra kalite (2026-12-23, kullanıcı isteği; `settings.ts` `QUALITY.ultra`): yalnız bilgisayarda (`qualityLevels`; dokunmatikte kayıtlı
    Ultra Yüksek'e iner). İndirilen dosyalar aynı, ağırlaşan yalnız çizim: ağaç, köy ve 3B halka daha uzağa, yapı parçası 0,3 px'e dek,
    boyalı zemin 3072 ve 16× yönlü süzme (`render/aniso.ts`: kayıtlı zemin dokuları kalite değişince yeniden yüklenir), gölge haritası 4096
    ve 1,5 kat kapsam (`sun`; `shadows.ts` `setMap`), ayrıntılı uçak, top ve park eden uçak 1,6 kat uzağa (`lod`), parçacık 8000. Otomatik
    seçim ve kalite önerisi en çok Yüksek'i önerir; takılma önerisi Ultra'dan Yüksek'e indirir. Yeni bir `=== 'high'` denetimi yazarken
    Ultra'yı da düşün (`QUALITY_RANK[q] >= 2`). Ultra + 4K dokular sonra (YAPILACAKLAR). Deneme: scratchpad `namlu/ultra_dene.cjs`.
  - Yılbaşı süsleri (2026-12-10, kullanıcı isteği: menülere ve pencerelere yılbaşı havası, tasarım değişmeden; önce erken erişimde, kış yayınıyla ana oyunda;
    `ui/xmas.ts`, stil `style.css` sonundaki "Yılbaşı süsleri" bölümü): 1 Aralık – 15 Ocak arası (`xmasSeason`, cihazın saati) ve
    Ayarlar → Grafik → "Yılbaşı süsleri" (`graphics.xmasDecor`, varsayılan açık; mevsim dışında satır kilitli) açıkken `<html>` `xmas`
    sınıfını alır. İkaz şeritleri şeker çubuğu; kartların üst şeridinden (`XM_LIGHTS`) ve çelik başlık sacının altından
    (`XM_LIGHTS_HEAD`) ışık zinciri (öğeler şablonlarda hep durur, sınıfsız gizli: ayar değişince yeniden çizim yok; yeni karta ya da
    pencereye de aynı öğeyi koy); ana menüde ve duraklatmada kartların arkasında kar (`attachSnow`); "Oyuna başla" ve "Devam et"in
    üstünde kar; logoda ve profildeki baş harfte Noel Baba şapkası. Pil tasarrufunda (`xmas-still`) ve "hareketi azalt"ta durgun.
    Maliyet dersi: oyun her ekran tazelemesinde kare istediği için (30 kare/sn sınırında da, `loop`) Chrome birleştiricideki CSS
    animasyonlarını da her karede ana iş parçacığında örnekler; maliyet animasyonlu öğe sayısıyla artar, kareleri `var()` içeren
    animasyon ~4 kat pahalı. Tek tek 34 kar tanesi telefon benzetiminde karede ~4 ms ekliyordu; 11 öbek (taneler içinde durgun) ve
    sabit karelerle ~0,5 ms. Yeni CSS animasyonunda da az öğe ve sabit kare. Deneme: scratchpad `xmas/ac_kapa.cjs` (aç/kapa, mevsim
    sınırları, pil tasarrufu, hareketi azalt), `xmas/perf_xmas.cjs` (derlenmiş erken sürümde sınıf açılıp kapanarak), `xmas/tur.cjs`
    (ekran görüntüleri).
  - **Kış haritası** (2026-12-11; 2026-12-12'de baştan, kullanıcı: "yalnız yüksek yerlere koymuşsun, kar her yerde olmalı, özellikle
    binalarda"; üsse "ufak bir panayır havası", "karların seviyelerini ve toplandığı yerleri iyi ayarla"; önce erken erişimde, kış yayınıyla ana oyunda): yılbaşı
    mevsiminde (`xmasSeason`) ve Ayarlar → Grafik → "Kış haritası" (`graphics.winter`, varsayılan açık; mevsim dışında kilitli)
    açıkken (`ui/xmas.ts` `winterOn`). Açıp kapatmak canlı: kar her karede (`gameRenderer.ts`
    `setSnowMap`), yapılar `StructureView.winter` bayrağıyla yeniden kurulur. Bayrak yer anahtarına (`placeKeyOf`) girmez: taşınma
    yolu her yapının komşularını da yeniden oturtuyor, kasabada yüzlerce gereksiz işle telefonda saniyelerce donduruyordu.
    - Derinlik (`render/snow.ts` `snowDepth`): her haritanın alçakta taban derinliği (`SNOW_MAPS` `base`: Anakara 1,02, Takımadalar
      0,98, Kanyonlar 0,82), `line`'ın üstünde dolar. Örtü = derinlik − yüzeyin pürüzü: ince yerde kuru ot, toprak, kızıl kaya görünür;
      dik yüzde tutunmaz, su kıyısında dar şerit karsız. Haritalar güney yarımkürede: güney (+z) soğuk, güneye bakan yamaç derin.
      Gürültü `snowTex` (128 × 128, rastgele yumuşak lekeler): kafes gürültüsü ve zemin dokusunun 2 m'lik kafesi beyazda ızgara
      çiziyordu; karda yeni desen de bundan okunsun.
    - Yüzeyler: arazi `groundMaterial.ts` (boyalı zemin; çölde `terrain.ts` `LAND_FS` sonu: kar kabartması, tarla, orman tabanı; kışın su
      çelik mavisi), ağaç, bitki ve kaya
      `linkSnow` (taçta yaz yeşili solar), yollar `roads.ts` `roadSnow` (iki tekerlek izi, kavşakta çiğnenmiş), yapılar `arch.ts`
      `ARCH_SNOW` (pist, taksi yolu ve apron kar bıçağının geçişleriyle kürenmiş: düz, keskin kenarlı, ıslak koyu beton, kenarında
      alçak kar duvarı; pistte seyrek basılmış kar, bıçak geçişleri arasında ince sırt, rüzgârın çapraz sürüklediği soluk kar tülü,
      derzde kar yalnız yakında; apron 3,6 m'lik geçiş şeritleri, kürenmiş alanın başı ve sonu enine yumuşak, dalgalı, uçta topaklı
      bir eğri (her geçişin ayrı yerde bitmesi kare kare basamak çiziyordu, kullanıcı 12-18); kaldırımda basılmış kar, çatı, çalı çit, göknar katları,
      kum torbası, duvar dibi, denizlik). Karsız kalacak parça yüzey koduna +0,25 alır
      (`winterDecor.ts` `bare`; üstü kapalı döşemeyi `addSnow` kendisi işaretler). Araçlarda az kar, hangar vitrininde yok
      (`archMaterial(payı)`).
    - Biriken kar geometridir (`render/snowPile.ts` `addSnow`, `b.build`'den hemen önce): çatı karı (eğime ve rüzgâraltına göre kalınlık,
      saçaktan taşar), duvar dibinde rüzgâraltı yığını (kapı, vitrin ve hangar ağzı açık), kum torbası halkası; `snowBank` küreme seti,
      `snowHeap` küme, `snowPatch` / `snowPath` çiğnenmiş alan. Yeni çatı ya da duvar kendiliğinden kar alır; ince levha duvarlı hangar
      `structures.ts` `snowBodies`'e elle yazılır. Çiftlikler, haritanın süs köyleri ve top mevzileri de bunu kullanır.
    - Hava üssü (`render/airbaseWinter.ts`): pist, taksi yolu, çevre yolu, bağlantılar, apron ve T2 sahası kenarında küreme setleri
      (levhanın kenarına oturur, `snowBank` `y0`; batıda yüksek; yol ağızları, park yerleri ve pist başları açık), kar kümeleri, iki
      küreyen kamyon; hangar kemerinde ampuller ve iri çelenk, hangarlar arasında flamalı ışık
      dizileri, kapıda şeker çubuğu takı. Yerler `structures.ts`'teki yerleşime göre elle: yol ya da hangar değişirse burası da.
    - Panayır (`render/winterFair.ts`, karargâhla ana yol arasında): süslü büyük ağaç, uçaklı atlıkarınca, dönme dolap, tezgâhlar, buz
      pisti ve kayanlar, kardan adamlar, ziyaretçiler. Kamera 5,2 km'ye girince kurulur (`syncFair`), uzakta gizli; inşaatta ve yıkık
      üste yok; hareket simülasyon saatiyle. İnsanlar (2026-12-18) Orta ve Yüksek'te yer personelinin modelinden (`buildCrowd`: dört
      sivil kıyafet, palto rengi figür başına; tezgâhtarlar, balon satıcısı, ziyaretçiler, çocuklar, üç yürüyen, pistte kayanlar
      `CrewGroup.circler`, ~50 kişi); model inene dek ve Düşük'te eski küçük figürler (ayrı ağ, `codeFolk`).
      Süsler (2026-12-18) Orta ve Yüksek'te Blender modeli (`render/fairModels.ts`, `public/panayir`, `tools/blender/panayir.py`;
      ~3,3 MB, kamera panayıra ilk yaklaşınca iner): ağaç, tezgâhlar ve tenteler, hediyeler, banklar, şeker çubukları, giriş takı,
      kardan adamlar, ateş varilleri, atlıkarınca, dönme dolap, gişe. Yerleri kodla kurulanlarla aynı (`put` → `items`); durağanlar
      tek ağda birleşir (`buildBaked`), yakın ve uzak (`-lod`) görünüş panayırın ortasında 1 m ekranda 3 CSS px'ten büyükken
      (`NEAR_PPM`). Dönen atlıkarınca üstü, dolap çemberi ve kabinler kendi gruplarında. Ampul, fener ve ateş gece yanar (`_aos` B
      kanalı, `archBakedMaterial` `glow`); ağaç, atlıkarınca ve dolabın ampul ışıkları modelin ampullerinde. Kodla kurulan süsler
      (`codeDecor`, `carouselCode`, `wheelCode`) Düşük'te ve model inene dek; buz pisti, flamalar, balonlar, zemin ikisinde ortak.
    - Kar ışığı (`atmosphere.ts` `snow`): alttan gelen ışık kardan yansır, gölgedeki duvar ve uçak altı aydınlanır.
    - Kar yenilemesi (2026-12-18; kullanıcı: "kar çok basit duruyor, kar tepeleri kötü, açık alanlardaki ufak kar tepeleri ve onların
      gölgesi jpeg gibi"; pistte, kenarlarda, park yerlerinde ve çatılarda gerçekçi; kaliteye göre ayarlı ama kaliteden ödün vermeden):
      - Arazi karı (`groundMaterial.ts`; Kanyonlar `terrain.ts` `LAND_FS`, aynı kural): yamaların kenarı keskin (`snow.ts` `snCut`;
        eskiden geniş geçişli, sıkıştırılmış resim gibi bulanık lekeler). Kar dalgaları ve topaklar renge boyanmaz, yükseklik dokusunun
        eğimiyle ışık alır (`reliefTexture`, `snowRelief`: sırtı güneş aydınlatır, arkası gökyüzünün mavisinde). Ölçek kaliteye göre
        (`SNOW_Q`): Düşük 150 m'lik kar tepeleri, Orta + 36 m'lik dalgalar, Yüksek + 6 m'lik dalgacıklar ve yakında buz kristali
        pırıltısı (`snowGlint`). Gölgedeki kar gökyüzünün mavisini alır (`snowLight`), gölge sınırı karın içinde yumuşar (`snowWrap`).
        Erime kenarında ıslak, koyu toprak şeridi; ince karda ot ve toprak uçları karın içinden çıkar.
      - Kar parçaları (yığın, set, çatı karı, duvar dibi) gölge düşürmez: ne güneş gölgesi (`arch.ts` `snowDepthMaterial`) ne boyalı
        zemin gölgesi (`groundShadow.ts` `tall`). Alçak kış güneşinde basamaklı, köşeli gölge lekeleri çiziyordu ("jpeg gibi"). Hacmi
        kendi ışığı, gök görüşü (`arch.ts` `aPile`) ve dipteki koyuluk (köşe rengi) verir.
      - Geometri kaliteye göre (`snowPile.ts` `snowDetail`: Düşük 0, Orta 1, Yüksek 2): set kesiti 5 / 7 / 9 sıra, boyunca 14 / 8 / 6 m;
        küme yuvarlak kubbe ve yumuşak loblar, 84 / 220 / 286 üçgen (eskiden 9 köşeli yıldız); çatı karının açık kenarı Orta ve
        Yüksek'te yuvarlak (eskiden dilimlenmiş levha gibi düz şerit), saçakta buz sarkıtları (yapı başına en çok 220 / 450). Setin bütün
        kesiti birlikte oynar, köşe normalleri pürüzsüz: sırtta testere dişi yok.
      - Küreme setleri levhanın kenarına oturur (`snowBank` `y0`): levhalar araziden ~1 m yüksek, araziden yükselen set levhanın üstüne
        ancak çıkıyor, uzaktan görünmüyordu.
      - Pist, taksi yolu ve apron kar bıçağının geçişleriyle kürenmiş (yukarıda "Yüzeyler"); eskiden gürültü lekeleri (apronda su
        birikintisi, taksi yolunda leopar deseni). Tuzak: kürenmiş yere uzaklık (`e`) sıçrarsa `snCut`'ın `fwidth`'i şişer, 2 × 2
        piksellik kesik çizgiler çıkar (apronda `e` 6 m'de kırpılır).
      - Levhanın yan yüzü gölgeyi üst kenarından okur (`arch.ts` `shadowmap_vertex` yerine): kışın yanlarda fermuar gibi şerit vardı.
      - Ölçüm (ekran kartı süresi, `kar3/gpu_ab.cjs`: Intel Arc B580, ANGLE Vulkan, 844×390 × 4 piksel oranı = 5,3 Mpx, eski kodla
        aynı koşuda): kar yenilemesi kareye Düşük'te +0,22–0,27 ms (+%20–26), Orta'da +0,29–0,43 ms (+%20–31), Yüksek'te +0,34–0,54 ms
        (+%17–38) ekler; en pahalısı apron görünüşü. Kalanın üçte ikisi pist, apron ve taksi yolu levhasının kürenmiş yüzeyi; tek pahalı
        parçası yok (parçaları tek tek kapatmak ~0 kazandırdı). Telefon tahmini (Düşük, 0,74 Mpx, 15–27 kat zayıf kart) +0,5–0,9 ms;
        telefon benzetiminde (`tel_ab.cjs`) Orta gürültü içinde, Yüksek +0,6–2 ms, 33 ms'yi aşan kare yok. Yapılan iyileştirmeler:
        - Kar kalitesi derleme sabiti (`snow.ts` `SNOW_Q` `#define`, `snowQDefine`; programın önbellek anahtarında kalite: `arch0`,
          `groundBaked2`…). D3D (ANGLE → FXC) tekdüze değişkenli dalları düzleştiriyordu: Düşük'te pırıltı 0 dönse de hesaplanıyordu.
          Artık Düşük'te pırıltı ve ince dalga katmanları derlenmez. Kalite değişince `markSnowQ` sahnedeki kar malzemelerini
          `needsUpdate` yapar. Tuzak: three.js önceden derlenmiş programa dönerken `onBeforeCompile`'ı çağırmaz; malzemede "derlendiği
          kalite"yi tutmak bir sonraki değişimde malzemeyi atlatıyordu (`kalite_gecis.cjs` buldu).
        - Duvar kabartması yalnız duvar bandında hesaplanır (türevler dalın dışında). İkisiyle D3D'de Düşük farkı +%25–36 → +%19–26.
        - Apronun kürenmiş alanının ucu piksel başına bir kez hesaplanır (iki küme tohumu, iki doku okuması), şerit başına değil:
          şerit başına uç hesabı apronu %9 yavaşlatıyordu.
        - Ölçüm tuzağı: D3D11 ölçümü gürültülü; Vulkan (`ANGLE=vulkan`) kararlı ve telefondaki gibi sürücüde derler. Orta ve Yüksek'te
          ilk ~450 kare ısınma (`WARM=450`), yoksa koşular %25 oynuyor.
      - Denemeler: scratchpad `kar3/bak.cjs` (önce/sonra çekim; `PICK="x,y;…"` ışının vurduğu parça, `GOLGE=0`), `kar3/yanyana.cjs`,
        `kar3/tel_ab.cjs` (kare süresi), `kar3/gpu_ab.cjs` (ekran kartı süresi; `MAP=kanyon`, `ANGLE=vulkan`, `VARS` ile ölçüm
        anahtarları: `kar3/olc_kur.cjs` kurar, `geri` kaldırır), `kar3/kar_say.cjs` (yapı başına kar üçgeni), `kar3/kalite_gecis.cjs`
        (oyunda Düşük → Yüksek → Orta → Düşük → Yüksek: her kar malzemesinin programı o kalitede mi), `kar3/fark.cjs` (iki çekim
        klasörünün piksel farkı); eski kod için `wkis_eski` çalışma ağacı.
    - Üçgen (yaz → kış, Yüksek; 12-18 kar yenilemesiyle, `kar3/kar_say.cjs`): üs 96 → 190 bin + panayır ~16 bin (Orta 172, Düşük 141 +
      14), fabrika 39 → 64 (Düşük 47), belediye 6 → 18, ev 2–2,9 → 4–7,5, maden 10 → 18 (Düşük 13). Bunun karı Yüksek / Orta / Düşük:
      üs 68 / 51 / 20 bin (yenilemeden önce 31 / 31 / 16; küreme setleri ve kümeler 41 / 24 / 9), fabrika 25 / 24 / 8, maden 8 / 7 / 2,7,
      belediye 2,1 / 1,7 / 0,5, ev 550–1.300 (Düşük 130–420).
    - Kar yağışı (2026-12-20, kullanıcı: "sürekli yağmasın, durup durup yağsın, durma ve yağma süreleri rastgele olsun";
      `render/snowfall.ts`): yalnız harekâtta (ana menüde, senaryolarda ve video kaydında yağmaz; `game.ts` `snowfall.allowed`), kış
      haritası ve Ayarlar → Grafik → "Kar yağışı" (`graphics.snowfall`, varsayılan açık; pil tasarrufunda kapalı, kış kapalıyken
      kilitli) açıkken. Takvim simülasyon saatiyle, kendi sayı üretecinden (ortak `Math.random`'a dokunmaz): yağış 80–380 sn, ara
      110–620 sn; 18–45 sn'de güçlenir, 25–60 sn'de diner; gücü 0,25–1 (hafif yağış sık, yoğun kar seyrek), arada ±%20 dalgalanır;
      oyun açılınca %40 yağışın ortasında. Taneler gerçek saatle düşer (oyun durunca da yağar). Tek `Points` (Düşük 14, Orta 24,
      Yüksek 36 bin tane): konum gölgelendiricide, kameranın önünde dünyaya oturmuş, dünyada saran kutu (yatayda kamera uzaklığının
      2,8 katı, dikeyde yerden görülen göğe dek; ufka bakarken yarı boyda ve kameraya yakın, yoksa alçak bakışta yakında tane
      kalmıyordu); işlemciye kare başına iş yok. Renk güneşin ve göğün ışığından (gece koyulaşır).
      Yağarken gök kapanır (`atmosphere.ts` `overcast`: gök grileşir, güneş %45, ay %55 kısılır; güneş diski, akşam kızıllığı,
      yıldızlar ve ay `veil` ile söner) ve pus artar (`haze`, kamera 1,5–9 km'ye uzaklaştıkça azalır). Taneler 1,5 km'den sonra
      seyrelir, 5–12 km'de söner (`THIN`, `FADE`): strateji görünüşünde harita okunur kalsın. Video kaydı `snowfall.force` (0..1) ve
      `distance` ile ister; geliştirmede `?kar` yağışı hemen başlatır.
      Ölçüm (tam yağış, aynı derleme karlı ve karsız): telefon benzetiminde (4× yavaş işlemci, 844×390 × 3) kare süresi değişmedi;
      ekran kartı (Intel Arc B580, ANGLE Vulkan, 4× piksel oranı) Düşük, Orta ve Yüksek'te +0,01–0,05 ms (%1–2).
      Denemeler: scratchpad `kisfix/kar_bak.cjs` (zorla yağışla çekim: yakın, alçak, uzak, gece, akşam), `kisfix/kar_ayar.cjs`
      (ayar satırı, pil tasarrufu, kış kapalı), `kisfix/kar_tel.cjs` (aynı derleme karlı/karsız, telefon
      benzetimi), `kisfix/kar_gpu.cjs` (ekran kartı süresi; `ANGLE=vulkan WARM=450`).
    - Süsler (`render/winterDecor.ts`): şehir yapılarında (`FESTIVE_KINDS`) saçakta ve beşik çatının alın kenarlarında ampul dizisi
      (gece `lamps.ts` `LampSet`, yarısı yanıp söner; Düşük'te evlerde yalnız gündüz taneleri, üs ve panayır her kalitede yanar; sık
      dizili ampul `lamp(…, dense)`: uzakta üst üste binip beyaz lekeye dönmesin), çoğunda kırmızı fiyonklu saçak çelengi, kapılarda
      çelenk, ön bahçeli evlerin yarısında süslü göknar, belediye meydanında ve harekât kulesinin önünde büyük ağaç (`xmasTree`: sarkık
      dallı katlar, dal uçlarında kar; kule balkonunda çelenk ve ampul). Yerler model kurulurken toplanır (`cityModels.ts`
      `setFestiveSink`: `gableRoof`, `hipRoof`, `door`, `garden`); yeni çatı, kapı ya da bahçe yardımcısı süsü kendiliğinden alır.
      Süs kendi tohumuyla: binanın biçimi süsle ve süssüz aynı. Ev başına ~1.000–2.500 üçgen.
    - Yer personeli (`render/groundCrew.ts`, `public/personel/personel.glb`; Blender `tools/blender/personel.py` v4, 2026-12-18): Orta
      ve Yüksek kalitede. Tek iskelette sekiz kıyafet (yazın `tulum`; kışın `kaban`, `parka`, pilot `deri`; panayırda dört
      sivil `sivil_a`, `sivil_b`, `kadin_a`, `kadin_b`: palto köşeleri açık gri ve `_tint` 1, rengi figür başına `FigOpts.tint`), ele
      bağlı aletler (anahtar, kürek, işaret raketleri, pano, alet çantası), on animasyon (paten ve sohbet dahil). Apronda park eden ilk
      uçakların burnunda anahtarla çalışan, yanında panoya yazan, bekleyen ya da (kışın) ellerini ovuşturan; aprondaki ilk uçağın önünde
      işaretçi; kışın hangar kapılarında kar küreyenler; apronda yürüyenler (`structures.ts` `placeCrew`). Kıyafet başına ~4–6 bin üçgen,
      dosya ~535 KB. Model ilk park eden uçakta iner (açılışta değil; internetsizken personelsiz); kameradan 3 km ötedeki gruba gizli.
      Animasyon simülasyon zamanıyla.
      - Çizim (2026-12-18, `CrewGroup`): ekranda 50 CSS px'ten uzun en çok 12 figür iskeletli (ağları tek iskeleti paylaşır: karede
        figür başına tek kemik dokusu); öbürleri kıyafetin seyreltilmiş kopyasından (`<kıyafet>-lod`, ~%20 üçgen) işlemcide pişmiş
        duruşlarla tek `BatchedMesh`'te (animasyon başına 1–6 duruş, `PROXY_FRAMES`; palto rengi örnek renginde); ekran dışındaki ve
        1,5 px'ten kısası çizilmez. Video kaydında hepsi iskeletli. Tuzak: three.js her karede görünen her iskeletli ağın kemik dokusunu
        yükler (`Skeleton.update`), animasyonu seyrek oynatmak bunu kurtarmaz. Eskiden 32 figürün hepsi iskeletli ve her karede çizilen:
        telefon benzetiminde (4×, 844×390 × 3) 200 m'den bakarken bile +4–6 ms, +32 çizim; şimdi +0,2–1,3 ms, +1 çizim
        (scratchpad `arac_tel/tel_ekip.cjs`; ölçerken `group.visible`'ı değil `update`'i kapat, `update` her kare yeniden açıyor).
    - Üs araçları Blender'da (2026-12-18, `render/vehicleModels.ts`; `tools/blender/arac.py` → `public/arac/arac.glb` + `arac_*.webp`, tek
      atlas): yakıt tankeri, uçak çekicisi, ambulans, kamyon, kar küreme kamyonu, akü arabası. Kodla kuranlar (`airfieldVehicles.ts`,
      küreme `airbaseWinter.ts` `plough`, kamyon `structures.ts` `truckAt`) yerini `vehicleTarget` ile bildirir, kodla kurulan hâli ayrı
      yığına gider (`StructureView.vehicleCode`; araç hangarındakiler kar tutmaz: `vehiclesCovered`). Orta ve Yüksek'te inşaat bitince
      model iner (ilk üste bir kez), kodla kurulanlar gizlenir; Düşük'te ve model inene dek kodla kurulanlar. Tür ve yer (açık / hangar)
      başına örnekli ağ; ekrandaki yarıçapı 30 CSS px'ten küçük araç `-lod` (~%35 üçgen), 0,6 px'ten küçüğü çizilmez (`archView.pxPerM`).
      Malzeme `archBakedMaterial` (hasar, sis, bulut gölgesi; açıktakiler kışın üst yüzde kar, `VEHICLE_SNOW` 0,85; hangardakiler
      `dry`). Araç başına ~1.300–5.700 üçgen. Telefon benzetiminde (4×, 844×390 × 3) kodla kurulanlara göre +3–20 bin üçgen, kare
      farkı ölçüm gürültüsünde (≤ 0,9 ms; scratchpad `arac_tel/tel.cjs`). Atlas yoğunluğu: boyalı yüz ~74 px/m (`arac.py` ağırlıklı UV).
    - Dokulu modelde kar yüzün yönünü köşe normalinden alır (`linkSnow(…, geo)`, `snow.ts` `snowOnTop`; araç ve top): dünya konumu
      float'ta üssün uzaklığında ~4 mm adımlı, ekran türeviyle bulunan yüz normali yakından pürüzleniyor, dik yüzde beyaz benek deseni
      çıkıyordu. Boyalı sacda kar yalnız yataya yakın yüzde (n.y 0,62–0,9; bitki ve kayada 0,3–0,74). Bitki, kaya ve sütun eski yolda.
    - Denemeler: scratchpad `kis/bak.cjs` (harita başına ekran görüntüsü; `force`: her yer karlı, saat: gece), `kis/personel.cjs`
      (personel yakından), `kis/tel.cjs` (telefon benzetimi; aynı sayfada kış açık / kapalı ve personel A/B), `kar2/us.cjs` (üs,
      panayır, kasaba, fabrika yakın çekimleri; kalite, harita, saat), `kar2/deney.cjs` (hareket, inşaat, hasar, ayarı açıp kapama),
      `kar2/prof.cjs` (üs görünümünün kurulum süresi, işlev başına), `kar2/ozet.cjs` (yapıların geometri özeti: iki kod aynı mı).
  - Takılma önerisi (2026-11-20, `perfWatch.ts`): harekâtta 20 sn'lik dilimde ortalama 24 kare/sn altı ya da karelerin dörtte
    birinden fazlası 70 ms üstüyse grafik ayarını bir basamak düşürmeyi önerir (`game.ts` `offerPerfHint`; sıra `suggest`: bitki çok
    uzak → uzak, Yüksek → Orta ya da Düşük, Orta → Düşük, bitki yakın, çözünürlük %50, süsler, efektler; yağarken önce Hava olayları → Sade); kabul edilince ayarlar
    Grafik sekmesinde, önerilen seçenek işaretli açılır, oyuncu istediğini seçer. İlk 30 sn, pencere açıkken, sekme gizliyken,
    öğreticide ve 4×'te sayılmaz; öneriden sonra 10 dk susar; "Bir daha sorma" `warsim.perfHint`. Senaryolarda kapalı (testler).
  - Görev planlayıcı (2026-11-25, `planner.ts`; koyu yarı saydam `.slate`, çelik temanın sadesi): ana sayfada yalnız görev, uçak sayısı, hedef ve
    irtifa/süre; altta başarı ve kalkış. Ayrıntılar açılır pencerede (`Pop`): tip başına yük, ayrıntılı ayarlar, başarı ayrıntısı, uyarılı kalkışta
    onay (öğreticide sormaz). Esc önce pencereyi kapatır (`planner.escape`). Öğretici `.psec` (ilk ikisi görev ve uçaklar), `pick`, `launch`
    seçicilerine bağlı. Deneme: scratchpad `plan_dene.cjs`.
    Ayrıntılı ayarlar penceresi yok (hız, kurallar, dağılım, geçiş göreve göre kendiliğinden); taarruz ve bombardımanda yalnız "Alçak uçuş".
    Eskort görevi ve üs transferi kartlarda yok: transfer üs panelinden ("Başka üsse gönder", `planner.open(base, undefined, 'ferry')`).
    Hava devriyesi (kullanıcı tasarımı): bölge penceresinde (`areaPop`, ana menünün harita önizlemesi) dokunarak merkez, kaydırıcıyla çap
    (2–24 km); ana sayfada irtifa, tur (`plan.laps`, süre turdan: tur = çevre ÷ ekonomik hız), yakıt. Hız hep seyir. Yakıt görevi yapmaya
    yetecek en aza kendiliğinden ayarlanır (`capFuel`: tırmanış verisiyle tam gaz, yol ve tur %20 paylı, dönüş simin `fuelToReturn`'ü);
    oyuncu artırabilir; depoyu aşarsa kalkış kapalı. Ölçüm (scratchpad `cap_yakit.cjs`): yakın, orta, uzak devriye turlarını bitirip %4–12
    yakıtla iniyor (paysız hesapta uzak devriye bölgeye varmadan dönüyordu). Öğretici adımları `pick` → `point` (harita) → `area` → `laps`.
    Avcı taraması planlayıcıdan kalktı (2026-11-26, kullanıcı: devriye ve önlemeyle aynı işi görüyor; `TYPES`), sim türü eski kayıtlar ve
    senaryolar için duruyor. Önleme hedefi aynı harita penceresinden: haritada oyuncunun gördüğü (radar, gözcü, kollarımız; savaş sisi
    kapalıysa hepsi) düşman kolları kırmızı üçgen, altta liste (`enemyContacts`: oyuncunun bildiği konum, kol başına bir kayıt, lider hedef);
    seçili temasa üsten kesik çizgi, izlenme durumu (`trackInfo`). "Oyun haritasından seç" eski yol. Deneme: scratchpad `onleme_dene.cjs`.
    Bombardıman ve taarruz hedefi de aynı pencereden (2026-11-26, `structTargets`): önemli düşman yapıları (`MAJOR_KINDS`) kırmızı kare ve
    kısa adıyla, uçaksavar turuncu baklava ve 4 km'lik soluk halka, evler nokta; adlar çakışırsa öncelikliler yazılır. Listede yapı, uzaklık
    ve 5 km içindeki uçaksavar sayısı. Seçilince harita hedefin ~30 km çevresine yaklaşır (`focusOn`). Deneme: scratchpad `hedef_dene.cjs`.
    Eskort uçaklar gibi (2026-11-26): eklenen satırlar ve "Eskort ekle" (`addesc`, `Pop` pick `escort: true`; yalnız avcılar, kuvvette
    kullanılanlar ve onların personeli düşülür: `pickerMax(…, escort)`). Deneme: scratchpad `yatay_dene.cjs`.
    Yaklaşma yönü (2026-11-26, kullanıcı tasarımı): hedef haritasında üsten hedefe çizgiye dokununca dokunulan yerde tutamak çıkar
    (`bendEdit`), sürüklenince yol kırılır; kırılma planın tek ara noktası (`plan.waypoints[0]`; sim yaklaşma yönünü son ara noktadan alır).
    Hedefe en az giriş noktası + 4 km (`bendMin`: yatay 24, taarruz 16, pike 13 km). "Düz yola dön" kaldırır; hedef değişince sıfırlanır.
    Görev tekrarı (2026-11-26, `sim/standing.ts`): Uçuş bölümünde "Görev bitince tekrarla" (devriye, bombardımanlar, taarruz). Kollar bitince
    uçaklar hazır olunca (en çok 15 dk beklenir, sonra hazır olanlarla) aynı plan yeniden kalkar; hedef yıkılınca, üs düşünce, uçak
    kalmayınca ya da Aktif görevler'deki "Tekrarı durdur" ile biter. Kayda yazılır (`SaveData.standing`). Deneme: scratchpad `yon_dene.cjs`.
    Yaklaşma çizgisi koyu kahve, beyaz kenarlıklı (kanyonda seçilsin); köşeler `missions.ts` `filletPath` ile 3 km yarıçaplı yay, sim rotası
    da aynı işlevle (`world.prepareFlight`, ara noktalı rotalar).
    Yakıt tip başına (2026-11-26; devriye, önleme, bombardımanlar, taarruz: `FUEL_TYPES`): her seçim (eskort dahil) kendi en azıyla kalkar
    (`Pick.fuel`/`fuelAuto`, `syncFuel`, `LaunchGroup.fuelFrac`); kaydırıcı uçağın kendi satırında, yükün altında (`acRow`, `.pl-acfuel`;
    kullanıcı: Uçuş bölümünde ayrı liste karışıyordu); oyuncu artırabilir, depo yetmezse kalkış kapalı. Devriye hesabı eskisi;
    ötekiler simle ölçülerek: varış `pkgTime` (toplanma 120 sn + 25 sn × en büyük kol, tırmanışta yatay hız %70), asıl uçak toplanma ve
    tırmanışta tam gaz, eskort bütün yolda %90 gaz. He 111 + Hurricane + P-51D eskortlu 92 km yatay: hepsi döndü, %6–21 yakıtla indi
    (eski hesapta eskort yolda "yakıt azaldı" diye dönüyordu). Ölçüm scratchpad `yakit_olc.cjs`, `yakit_sim4.cjs`. Gözlem: 8 × SC 250 ve dolu
    depolu He 111 kalkışta 150 km/sa ile zor tırmanıyor, bir koşuda kol 10. dakikada düştü (yakıt ayarından önce de varsayılan dolu depoydu).
    Görev geçmişi (2026-11-26, `standing.ts` `HistoryEntry`, kayıtta `history`): plan başlığında "Geçmiş"; takım başına son 30 görev. Seçilen
    görevin uçakları, yükleri, yakıtı, hedefi, yaklaşma yolu, turu ve tekrarı plana uygulanır (`applyHist`). Bu üste yeterli hazır uçak ya da
    personel yoksa seçilemez; hedef artık yoksa seçilir, hedef boş gelir (`histCheck`). Deneme: scratchpad `gecmis_dene.cjs`.
    Devriye haritası kaydırılır ve yakınlaşır (sürükle, iki parmak, tekerlek, +/−, ⌂; `View`, `mapDown/Move/Up`; dokunuş merkezi seçer,
    sürükleme seçmez): resim oyunun arazi ızgarasından tepe gölgeli (`mapPreview.ts` `terrainImage`, harita başına bir kez), işaretler
    görünüme göre svg. Oyun haritasında planlarken devriye çemberi (`renderer.plannerArea`); seçili kolun rotası gidiş-dönüş (kalkış üssü →
    hedef → dönüş üssü) ve çemberi planlayıcıyla aynı koyu yeşil. Ara nokta kaldırıldı. Uçaklar "Uçak ekle" penceresinden (`pickPop`:
    üsteki hazır tipler, göreve uymayan soluk; sayı hazır uçak ve personelle sınırlı), planda da sayısı değişir. Öğretici `force` →
    `pickac`; balon hiçbir yana sığmazsa vurguyla en az çakışan köşeye (`placeBubble`). Deneme: scratchpad `cap2_dene.cjs`, `tut_gorev.cjs`.
    Uçak resimleri (pencerede kart ızgarası, planda satır) ansiklopedinin kart görselinden: `public/uretim/kart-<uçak>.webp` (320×140, saydam;
    `node tools/uretim/kartlar.mjs`; ansiklopedi görselleri yeniden üretilince bunu da çalıştır). Dosyası yoksa kodla çizilen küçük resim.
    Yük ve silah penceresi (`loadPop`): üstte uçak resmi ve seçili yük; hazır yük kartlarında üç çubuk (bomba/roket, hız kaybı, menzil) ve
    görevdeki etkisi (`loadImpact`: devriyede en az yakıt, öteki görevlerde başarı tahmini ve farkı). Göreve uymayan yük listede yok, araştırma
    isteyen kilitli (dokununca araştırma ağacı). Mermi göreve göre, tek satır + "Değiştir". Formasyon göreve göre kendiliğinden (seçim yok).
    Serbest yükleme (`customEditor`, kullanıcı çizimi): uçağın önden görünüşü, altında soldan sağa askı kutuları ve kanattaki yerlerine çizgiler
    (kanat çifti iki kutu, bölme ortada tek kutu; yer `Hardpoint.at`); kutuya dokununca o askıya uyan yükler. Sınırlar uçak başına `stores.ts`
    askı tanımından (pylons, maxN, cap, heavyCap, accepts); büyük bombardımanın bölmesi bu sınırlarla belirlenir.
    Çift askının iki yanı ayrı yüklenir (2026-11-26): `Placement.side` (1 = sol kanat, modelde +x; −1 sağ; yoksa iki yan), adet
    `stores.ts` `pylonsOf` ile (sim, isabet tahmini, çizim `hardpointSlots` hep bundan). Hazır yük serbest kipe geçince iki yana bölünür
    (`splitSides`); "öbür yana da aynısı" düğmesi. Üstte başarı (devriyede en az yakıt) ve boş yüke göre farkı, bomba/roket, hız kaybı, menzil.
  - Üst çubuk sığdırma (2026-12-08, oyuncu bildirimleri #66/#67: 1366 px ve altında, İngilizcede ve kasa büyüyünce Hangar, Araştırma,
    Ayarlar ekran dışındaydı): `hud.ts` `fitTopbar` çubuğu ölçer, taşıyorsa `#topbar.fit1…fit5` adım adım sıkıştırır (Öğretici yalnız simge ve
    günün saati gizli; hazine dökümü; araştırma kutusu; Ayarlar düğmesi; tam ekran düğmesi). Yine sığmazsa düğme grubu yana kaydırılır.
    Yalnız ekran boyu, para ya da araştırma yazısının uzunluğu değişince yeniden ölçer. Üst çubuğa düğme eklemek bunu bozmaz; yeni öğe
    gizlenebilecekse bir adım ekle. Ölçüm: scratchpad `ustcubuk/olc.cjs` (genişlik × dil × kasa).
  - İnşa çubuğunun Şehir sekmesi genişliğe göre dizilir (2026-12-11, oyuncu bildirimi #77: sabit 8 sütun 1280 px'te çubuğa sığmıyor,
    İngilizcede son kart dışarı taşıyordu; `style.css` `.bcards.city` auto-fit, telefonda yine 4 sütun). Deneme: scratchpad `gb/insa.cjs`.
  - Basılıyken çizilmez (2026-12-15, `ui/press.ts` `pressedIn`): oyun akarken paneller ve pencereler saniyede birkaç kez `innerHTML` ile baştan
    çizilir; çizim fare düğmesi basılıyken gelirse basılan düğme yok olur, tarayıcı tıklamayı atar (dokunuşta olmaz). Ölçüm: seçili uçağın
    paneli %73, para ve araştırma kutuları %83, sol panel, pencereler ve planlayıcı %13–23 kayıp → 0 (10 yer × 30 tıklama). Oyun akarken
    kendiliğinden çizilen ve içinde düğme olan yeni kap çizmeden önce `pressedIn(kap)` sormalı; canlı kaydırıcısı olan pencerede yalnız
    düğmelerin kabı sorulur (planlayıcı `.pl-foot`). Denemesi hızlı ekran kartıyla: düşük kare hızı kusuru gizler (scratchpad `tiklama/`).
  - Sol ve sağ oyun panelleri de aynı görünümde (`index.html` `.panel.slate`, kenar düğmeleri dahil); üst çubuk, ipucu satırı (`#hint`) ve
    inşa rafı da (değişkenler `#topbar, #hint, #buildbar` kuralında). Zemin %88 opak (%75 bazen okunmuyordu). İpucu satırı ve raf açık panellerin
    arasındaki boşlukta ortalanır (`--hint-l`/`--hint-r`), telefonda düğmeli ipucu iki satır olur. Açık renk sabit yazan yeni bir parça
    eklerken `style.css` sonundaki `.panel.slate` karşılığını da ekle. Deneme: scratchpad `panel_dene.cjs`.
  - **İnşa menüsü: maket rafı** (2026-12-17, kullanıcı üç taslaktan seçti; `build.ts`, `placing.ts`, `style.css` "maket rafı" bölümü):
    - Altta çelik raf, üstünde her yapının maketi; ön yüzünde kısa ad, fiyat ve tek bilgi. Parası yetmeyen yapı boyasız alçı maket (CSS
      süzgeci), araştırma isteyen yalnız çizgi çizim (dokununca araştırma ağacı), o an ihtiyaç olan yapıda bayrak ve nedeni (`need`: sekme
      başına en çok bir; öteki sekmelerde küçük işaret). Kap dokunuş almaz, maketlerin arasından harita tutulur.
    - Sekmeler `SHELF`: Askerî, Konut, Ekonomi, Şehir; sekmede en çok 4–5 yapı (telefonda kaydırma yok). Yeni yapı: `SHELF`, kısa ad
      `SHORT`, kartın bilgisi `fact`, açıklama `structText.ts`, maket `tools/uretim/yapilar.ts` (`npm run uretim:yapi [tür…]`; çıktısındaki
      köşeler `EDGES`'e). Maketler `public/uretim/raf-<tür>.webp`, çizimler `raf-<tür>-cizgi.webp` (~420 KB, internetsiz önbellekte): menü
      3B çizmez. Maket bir örnektir: kurulan yapının tasarımı yine kurulunca belli olur.
    - Ayrıntı kartı (çizim, ölçü, açıklama): farede 180 ms, dokunmatikte 420 ms basılı tutma. Raf yarım saniyede bir tazelenir ama kartlar
      yeniden kurulmaz, yalnız değişen yazı yazılır. 140 px'ten dar kartta bilgi yerine fiyat (`@container`).
    - Yer seçerken telefonda raf kapanır, altta maketli şerit kalır (`#hint.pstrip`: maket rafa döndürür, ad ve fiyat, o yerin kazancı ya da
      neden kurulamadığı, düğmeler); masaüstünde raf açık, şerit altına eklenir. Haritada pay etiketleri (`.ptags`, kamera 2,6 km'den
      yakınken): dükkânın müşterisi evler, parkın kirasını artırdığı evler, evin yararlanacağı park ve dükkân; o sırada şehir binalarının
      adı gizli. Kurallar `world.shopHomes` / `shopTrade`'de, `placing.ts` yalnız gösterir.
    - Öğretici rafın seçicilerine bağlı: `.bcard[data-kind]`, `[data-tab]`, `.active`.
  - Ana menü de aynı koyu görünümde (2026-12-03, `style.css` "Ana menü koyu": değişkenler `#mainmenu`'de, kartın üst kenarında ince
    soluk ikaz şeridi; kayıt ve skor listeleri yalnız menüde koyu). Hesabı açık oyuncuda komutan adı alanı yok, komutan hesabın adı
    (`mainMenu.ts` `commander`; kutusuz düz yazı, başlığında "hesabının adı": kutulu hâli yazı alanı sanılıp "ad değişmiyor" diye
    bildirildi, #64 ve #91); ad alanı yalnız misafire. Geri bildirim penceresi de aynı koyu görünümde (`.fb`). Duraklatma menüsü ve öğreticinin başlarken sorusu da (`#pausemenu`, `.tut-prompt`; kayıt listesi kuralları iki menüde ortak). Haberler listesi
    ikişerli, ansiklopedinin uçak kartı gibi metal levhalar (`news.ts` `row`, `.news-row`: solda kapak, sağda tarih, başlık, iki
    satır özet; liste açıkken pencere en çok 860 px). Ana menüdeki büyük haber kutusu `newsCard` olarak kaldı. Deneme: scratchpad `menu_koyu.cjs`, `pencere_koyu.cjs` (sahte oturumla).
  - `production.ts`: üretim menüsü (fabrika; uçak ve top satırları) ve yuva penceresi (bataryada top takma). Uçak satırında Üret'in altında satış satırı (2026-11-27, haber `ucak-satisi`): −, yazılabilir adet kutusu (`sellQty`, hazır sayısına kırpılır), +, "Sat · +kr" ve iki dokunuşla onay (`sellArm`); her satışta hangarda hazır bir uçak gider (o türden en çok hazır uçağı olan üsten, en yıpranmışı; `world.disposeAircraft`), üretim maliyetinin üçte biri döner (`economy.ts` `disposeRefund`, hasar ve yıpranma fark etmez), bakım personeli kendiliğinden boşa çıkar. Pencere açıkken yalnız `data-cell` hücreleri güncellenir; tam çizim düğmeyi kaçırıyordu. Resimler hazır dosya (`public/uretim`; araştırma dosyası ve `plan/` altındaki siluetler de): telefon bu pencereler için model kurmaz, liste metni kısa kalır. Yeni uçak ya da top eklenince, model değişince `npm run uretim:gorsel [ac-<uçak> gun-<top>]`.
    Teslim bekleyen uçak (2026-12-08, oyuncu bildirimi #73): süresi dolan uçağı alacak, hangarında yer olan sağlam üs yoksa uçak bantta bekler
    (`factory.ts` `stalled`: 'full' / 'nobase', kayda yazılmaz). Bekleme başlayınca günlüğe ve bir kez kırmızı bildirim (`game.ts` `watchFactories`);
    satırda "hangarlar dolu", pencerenin üstünde neden ve çare (`hangarNote`); bantlardaki uçaklar sağlam üslerin boş yerini aşınca önceden uyarı.
    Hangar sayısına havadaki uçaklar da girer (üs başına 24, Ek hangarlar ile 36). Eskiden uçak sessizce "0 sn kaldı"da bekliyordu.
  - `fleet.ts`: Filo penceresi (2026-12-12, oyuncu bildirimi #90: "hangi uçak hangi üste, karışıyor"): bütün üsler alt alta, türler kart hâlinde, hazır /
    havada / bakımda sayılarıyla (ilkinin hazır olacağı süreyle). Uçağa dokununca planlayıcı o üsten ve o uçakla, görevi rolüne göre seçili açılır
    (`planner.openWith`); üs başlığında görev, üs transferi ve haritada gösterme. Girişleri: Üretim ("Serviste" sayısı o türü vurgulayarak, başlıktaki Filo
    düğmesi), üs paneli, sol paneldeki üs listesi; üst çubukta düğmesi yok (yer kalmadı). Soluk düğme de dokunuşu alır, nedenini söyler (`fleetBlock`). Üretim
    gibi yalnız `data-cell` hücreleri yenilenir. Deneme: scratchpad `gb90/ui90.cjs` (pencere), `tek90.cjs` (tek üs, boş üs, vurgu), `uctan90.cjs` (kalkış).
  - `tutorial.ts`: öğretici. "Oyuna başla"da sorar; "Bir daha sorma" hesapta ya da misafirde tarayıcıda saklanır.
    Oyunun içinden konu listesi (2026-11-13, `openTopics`): üst çubuktaki düğmelerin en solundaki Öğretici (telefonda yalnız
    simge) ve duraklatma menüsü. `TOPICS` adımları konulara böler; ana maddeye basınca yalnız o konunun adımları bu harekâtın
    içinde çalışır, bitince liste "izlendi" işaretiyle yeniden açılır; alt maddeler yalnız göstermek ve aramak için. Yeni
    adım eklenince `TOPICS`'e de yaz. Ana menünün üst çubuğunda da aynı düğme (2026-11-18, telefonda yalnız simge): orada
    listede ana menü konusu (menüde yürür, dil değişip sayfa yenilense de sürer) ve baştan sona tur da var; oyun konusu
    seçili ayarlarla harekâtı başlatır, konu oyun yüklenince başlar (`mainMenu.ts` `launch` `started`). Denemesi: scratchpad
    `menu_ogr.cjs`. `deep` adımlar (etkileşimli: kamera oyuncunun yapısına uçar `flyToOwn`, oyuncu dokunup seçer, sol panelden ilgili pencereye girer) hem baştan sona turda hem konularda; tur 65 adım (~10 dk). Konu turu denemesi: scratchpad `sehir/decor/konu_tur.cjs`. Liste çelik temanın koyu renklerinde; her konu kartının arkasında oyunun kendi sahnesi (`public/ogretici/<konu>.webp`, 900×300; üretimi scratchpad `sehir/decor/kart_gorsel.cjs`: harita, maden, kasaba, itfaiye ve fabrika oyundan çekilir, görev, araştırma ve savaş açılış görsellerinden kırpılır). Admin paneli gibi açık ve düz görünüm reddedildi (2026-11-13).
    Adımlar arayüzdeki seçicilere bağlı (`data-act`, `data-mm`, `.psec`…). Bu seçiciler değişirse öğretici de
    güncellenmeli. Tam tur denemesi: scratchpad'deki gibi bir Playwright betiğiyle her adıma tıklanır.
- **`src/persist.ts`:** Hesap sunucuda: ad + şifre. Kayıtlar bulutta; her kayıt önce IndexedDB'ye (önbellek ve yedek)
  yazılır, bağlantı yoksa orada bekler ve sonra yüklenir. Eski şifresiz hesabın (`warsim.accounts.v1`) sahibi şifre
  belirleyince bu tarayıcıdaki kayıtları yeni hesaba geçer.
  - **Kayıt yerleri** (2026-11-10; 2026-11-21'de 4 → 3, 2026-11-25'te 3 → 2; `src/saveSlots.ts`, `shared.ts` `SAVE_SLOTS_BASE`, `slotsFor`): hesap
    başına 2 yer, destekçi paketiyle 3 ya da 4 (sunucu hesaba göre verir: `publicAccount.slots`, `/saves` `slots`; istemci
    `persist.ts` `saveSlotCount`). Yerde bir kayıt (`SaveMeta.slot`); yazınca o yerdeki eski kayıt silinir (istemci ve sunucu).
    Sunucu boş yere yeni kaydı ancak yer sayısının içindeyse ve kayıt sayısı yer sayısının altındaysa alır (`no_slot`); yer sayısının
    içindeki dolu yerin üstüne yazmak hep olur, dışındakine hiç (`no_slot`). 2026-11-25'ten önce açılmış hesap 3 kayıt tutabilir
    (`keepFor`, `SAVE_SLOTS2_AT`): üçüncüsü "eski yer" (listede `sv-old`), yüklenir ve silinir, üstüne yazılmaz; silinince kalanlar
    yer sayısına sığar ve yer kalkar. Otomatik kayıt `autoSlotFor`: aynı harekâtın (`SaveMeta.campaign` =
    `world.campaignId`) otomatik kaydının yeri, yoksa son yerden geriye ilk boş, o da yoksa oyuncunun üstüne yazılmasını onayladığı
    kayıt; hiçbiri yoksa alınmaz (2026-12-12, #91; eskiden komutan adına bakıyordu, hesaplı oyuncuda ad hep aynı olduğu için her yeni
    harekât öncekinin otomatik kaydını sessizce siliyordu). Yer yoksa harekât başlamadan ve kayıt açılırken `game.ts` `askAutoSlot`
    sorar: en eski otomatik kaydın üstüne yaz (ilk otomatik kayıtta yazılır, başlarken silinmez), Kayıtlar'ı aç, otomatik kayıtsız gir.
    Kimliği listede yazmayan eski kayıtta harekât kaydın içinden okunur (`persist.ts` `knowCampaigns`). Elle kayıtta oyuncu yeri seçer (duraklatma → Kaydet), dolu yere onayla.
  - Kayıt sayısı tutulabilecek sayıyı (`keepFor`) aşınca (eski fazla kayıtlar, iade): sunucu `listSaves` `accounts.saves_warned`'a
    (migration 0008) ilk uyarı anını yazar (kural değişikliğinde yayın tarihi elle yazılır: 2026-11-21), `cleanupBy` döner; oyun her girişte "Bir kaydını sil" penceresini açar (`game.ts`
    `checkSaveCleanup`, metin `savesList.ts` `overText`). Yer sayısının dışındaki dolu yer listede "fazla". 7 gün sonra en
    yeniler tutulabilecek sayı kadar kalır, en eskiler silinir: oyuncu girmese de zamanlı görev yapar (`cleanupExpiredSaves`,
    e-postadan ayrı `waitUntil`; yerelde `wrangler dev --test-scheduled`, tetik `/cdn-cgi/handler/scheduled`); sığınca yeri olmayan ya da dışarıda kalan kayıtlar boş yerlere geçer
    (`placeSaves`: otomatikler sondan, elle olanlar 1'den). Yasal metinler bunu anlatır.
  - **Destekçi paketi** (2026-11-21; plan ve kararlar hafızada `supporter-pack`): oyuncu 1–50 $ seçer (`ui/support.ts`, çelik
    pencere, ana menü üst çubuğu ve Profil), sunucu Polar'da ödeme oturumu açar (`/api/support/checkout`; hesap numarası
    siparişin `metadata.account`'unda), ödeme oyunun üstünde Polar'ın gömülü sayfasında (satıcı Polar; kart bilgisi bize gelmez).
    Polar'ın imzalı bildirimi (`/api/support/webhook`, Standard Webhooks; `order.paid` / `order.refunded` / `order.updated`)
    siparişi `support_orders`'a yazar (migration 0009), `accounts.support_cents` iadeler düşülerek yeniden hesaplanır; yalnız
    USD sayılır. İade kuralı: ödemeden sonra 7 gün içinde ve toplam 2,5 saatten az oynandıysa; sipariş ilk yazılınca hesabın
    toplam oynama süresi `play_sec_at`'e girer (migration 0010), `tools/admin.mjs` bilgi çıktısı `support.orders[].playedSinceMin`
    verir. Ödeme oyunun üstünde Polar'ın gömülü sayfasında (`support.ts` `embed`, iframe + `POLAR_CHECKOUT` mesajları; oturum
    `embed_origin` ile açılır, site Polar'da Settings → Embedding listesinde olmalı). Üç seviye (`shared.ts` `LEVEL_PRICES`):
    1. seviye 3 $ (el sıkışma, bronz), 2. seviye 7 $ (kanatlar, gri, +1 yer), 3. seviye 10 $ (altın kask, +2 yer, erken erişim:
    `earlyAccess`); tek seferlik, toplamdan (2026-12-04 – 06 arası aylık 3 / 5 / 6 $ idi). Pencerede seviyeler yan yana karşılaştırılır (`support.ts`, `.sp-cmp`;
    "Sandbox mode: Video Creator mode" satırı yalnız 3. seviyede "Yakında": 2026-12-15 kullanıcı kararı, oyunda böyle bir mod henüz yok, koşullarda da
    böyle yazar). Polar'daki ürün açıklaması elle güncellenir.
    - **Yine tek seferlik** (2026-12-06, kullanıcı kararı): 3 / 7 / 10 $, toplam ödeme seviyeyi belirler, yükseltmede fark ödenir
      (`shared.ts` `LEVEL_PRICES`, `levelCost`; worker `supportCheckout` serbest fiyatlı tek ürün `POLAR_PRODUCT_ID`, `amount`). Kalıcı seviye
      `support_cents`'ten; `support_tier` sütunu artık yalnız kurucu rozeti (`FOUNDER_UNTIL`'den önceki tek seferlik siparişler; istemcide
      `pioneer` / `isFounder`). Aşağıdaki abonelik kodu (sub_* sütunları, bildirimler, iptal ve portal uçları) duruyor ama arayüzde abonelik
      yok, yeni abonelik açılmaz. Destekçi Paketi Koşulları eski tek seferlik metne döndü (kurucu ve sandbox satırlarıyla; kendi tarihi
      `metin.ts` `SUPPORT_DATE`: yalnız bu metin değişince ilerler, `LEGAL_VERSION` aynı kalır).
    - Eski: **Aylık abonelik** (2026-12-02 – 12-06; migration 0013): seviye başına Polar'da aylık ürün (`POLAR_SUB_PRODUCTS`: virgülle 3 kimlik,
      sırayla 1–3; jetonun kapsamları `checkouts:write`, `subscriptions:write`, `customer_sessions:write`). Bildirimler
      `subscription.*` → `support_subs` (eskimiş bildirim `modified` ile atlanır), hesapta `sub_level`, `sub_until` (dönem sonu + 12 sa
      pay; iptal edilmişse tam dönem sonu; ödeme alınamazsa + 2 gün), `sub_end`, `sub_renews`. Etkin seviye `tierOf` = kurucu seviyesi ile
      süresi dolmamış aboneliğin büyüğü (sunucu `accountTier`, istemci `persist.ts` `accountTier`; süre istemcide de denetlenir).
      Birikme yok: başka seviyeye geçmek yeni abonelik açar, yeni abonelik başlayınca eskisi iptal edilir (`revokeOlder`; başarısızsa
      zamanlı görev `revokeStaleSubs` yeniden dener), kalan günler aktarılmaz. "Aboneliği yönet" Polar müşteri portalını açar
      (`/api/support/portal`; kart, fatura, iptali geri alma). Aylık siparişin tam iadesi aboneliği bitirir.
      İptal oyunda "Aboneliği iptal et" (`/api/support/cancel`; önce `confirm`suz ön izleme, sonra onay): son ödemenin üstünden
      `REFUND_DAYS` (7) gün geçmemiş VE o ödemeden beri `REFUND_PLAY_SEC` (2 sa; `stats.play_sec` − `support_orders.play_sec_at`)
      az oynanmışsa Polar'da iade (`/refunds/`, tutar vergisiz `net_amount − refunded_amount`, siparişten okunur) ve abonelik hemen
      biter; değilse iade yok, `cancel_at_period_end` (dönem sonunda biter). Seviye değişiminde biten eskiye iade yok. Jetona
      `refunds:write` ve `orders:read` de gerekir. Kurucuların tek seferlik iadeleri eski kuralla (2,5 sa) elle. Hesap silinince abonelik iptal edilir (`eraseAccount`).
    - **Kurucu destekçi**: abonelikten önce tek seferlik ödeyenler (`support_orders.sub_id IS NULL`, `supportTier` toplamdan; 1. seviye
      eşiği 1 $). Seviyesi kalıcı, seviye rozetinin yanında ayrı kurucu destekçi rozeti (`badges.ts` `founderSvg`: kurdeleli madalyon, altın yıldız), oyunda bir kez bildirim (`warsim.kurucu.<ad>`).
      Kurucu kendi seviyesine ya da altına abone olamaz (`have_level`).
    - **Abonelik bitince**: ayrıcalıklar kalkar, kayıtlar silinmez. `accounts.support_peak` (iadesiz en yüksek seviye) `keepFor`'a girer:
      fazladan yerler "eski yer" olur (yüklenir, üstüne yazılmaz; `saveSlots.ts` `isOldSlot`, otomatik kayıt oraya gitmez). Eski yerden
      oyuna girerken uyarı (`game.ts` `openSaveFrom`), abonelik bitince bir kez bildirim (`warsim.abonelik.<ad>`, `checkSupportNotice`). Rozetler `ui/badges.ts` (sınıf `sbadge`; `.badge` panel etiketidir). Ödemeden önce pencerede
    rozetler kilitli "Özel rozet". Skor tablosuna yalnız basamak gider, tutar gitmez. Ödeme penceresi kapanınca oyun hesabı
    yeniler, rozet gelince teşekkür penceresi açar (yeni sekmede ödenirse `public/destek/`'e dönülür). Google Play uygulamasında
    (`platform.ts` `IN_PLAY_APP`) ve eski adreste düğmeler yok (Play kuralı); 3. seviyenin altındaki oyuncuya Profil'de paketin sitede alındığını söyleyen
    bağlantısız satır var (`profile.ts` `supportRow`, 2026-12-31; adres yazdırılır, çünkü dokunulan bağlantı uygulamada açılır). Sırlar Cloudflare'de: `POLAR_TOKEN`,
    `POLAR_WEBHOOK_SECRET`, `POLAR_PRODUCT_ID` (eski tek seferlik ürün; iadeleri için), `POLAR_SUB_PRODUCTS`; deneme için `POLAR_API` sandbox adresi ve `SITE_URL`. Yerel denemede
    `wrangler dev --var POLAR_WEBHOOK_SECRET:...` ve imzalı sahte bildirim.
    - **Test pilotu** (2026-12-09, kullanıcı kararı; migration 0016): Google Play kapalı testine katılanlara "Test pilotu" rozeti
      (`badges.ts` `testerSvg`: altıgen yama, damalı şerit, tırmanan jet; profil, skor tablosu, ana menüdeki ad) ve destekçi paketinde
      14 gün %20 indirim. İşaret: kapalı test sürerken (`shared.ts` `PLAY_TEST_UNTIL`; süre uzarsa ileri al) Play uygulamasından giren
      hesap (`persist.ts` `noteTester` → `/api/tester`, sunucu Android tarayıcı ister), kalanlar `tools/admin.mjs test-pilotu`
      (liste `test-pilotlari`, kaldırma `test-pilotu-kaldir`). Rozet ve süre işaretten sonraki ilk girişte başlar (`accounts.tester_from`;
      erken erişim sitesi başlatmaz). Kod yok: sunucu ödeme tutarını indirimli açar (`supportCheckout`, `testerPrice`), indirim payı
      metadata `credit` → `support_orders.credit_cents`, seviye tam fiyatla sayılır (iade edilen oranda düşer). Yalnız işaretli hesapta:
      destekçi penceresinde geri sayımlı şerit ve üstü çizili fiyatlar (`support.ts` `startClock`; süre bitince pencere ve ana menü
      normale döner), ana menüdeki destekçi düğmesinde %20 işareti. Bir kez bildirim (`warsim.testpilotu.<ad>`); Play uygulamasında
      indirim anılmaz (Play kuralı), sitede ilk girişte ayrıca indirim bildirimi (`warsim.testpilotu.indirim.<ad>`). Deneme: scratchpad
      `pilot/sunucu_dene.mjs` (28 deneme, sahte Polar), `pilot/arayuz_dene.cjs`.
- **Discord bağlantısı, `/profil` kartı ve destekçi rolleri** (2026-12-31): Profil → Discord satırı "Bağla" 8 karakterlik,
  10 dakikalık kod verir (`src/ui/profile.ts` `discordRow`, `net/social.ts` `makeDiscordCode`; `/api/discord`, `/api/discord/code`; migration 0027
  `discord_links`, `discord_codes`). Oyuncu Discord'da `/profil` yazar, bağlı değilse yanıttaki "Kodu gir" düğmesiyle kodu yazar (düğmenin adı oyundaki
  adımlarla aynı kalmalı). Bot ayrı Worker'dır (`warsimbox-discord`; kodu git dışında, `release/discord/oda`): oyuna yalnız
  Cloudflare'in servis bağlantısıyla, `worker/index.ts` `DiscordGate` (`link`, `card`, `supporters`) üzerinden gelir; internete açık ucu yok. Kart herkese açık profille aynı
  veriyi (`playerCard`) gösterir: skorunu gizleyende yalnız ad ve rozetler; duyurulmamış uçaklar yazılmaz (`ucak.json` yalnız ana oyunun ansiklopedisinden).
  Sohbet seviyesi oyunda değil, o serviste sayılır (Discord hesabı başına mesaj sayısı; içerik okunmaz, dakikada en çok bir mesaj, bir yıl yazmayanınki silinir).
  - Destekçi rolleri (kullanıcı, 2026-12-31): bağlı destekçi, seviyesinin rolünü (kurucuysa onu da) kendiliğinden alır (servis `oda/roller.js`; oyundan
    `supporters`: Discord numarası, seviye, kurucu; tutar gitmez). Hesap bağlanınca hemen, sonra 5 dakikada bir eşitlenir: seviye değişince, iadede,
    bağlantı ya da hesap silinince rol değişir. Yalnız servisin verdiği rol geri alınır, elle verilene dokunulmaz. Sunucudan çıkıp dönen, `/profil` yazınca
    ya da en geç bir günde rolünü geri alır.
  - `/report` ve `/suggestion` (kullanıcı, 2026-12-31): Discord'da hata bildirimi ve öneri; önce yetkililerin kanalına düşer, onaylanınca durumuyla herkese
    açılır (servis `oda/bildirim.js`). Oyuna ve veritabanına uğramaz, yalnız Discord mesajlarında durur; gizlilik, KVKK ve hesap silme metinleri anlatır.
  - Yayın sırası: migration 0027 (canlı, push'tan önce) → oyun (iki site) → Discord servisi (`yayinla.mjs`: simgeler, servis, komut) → `kur.mjs kur` (sık
    sorulanlar). `LEGAL_VERSION` yayın gününe çekilir (gizlilik, KVKK ve hesap silme metinleri Discord'u anlatır). Denemeler: `oda/profil_dene.mjs <kök>`
    (oyunun yerel sunucusu + servis + sahte Discord), `oda/yerel_dene.mjs` (ses odaları).
- **Discord daveti** (2027-01-02, kullanıcı isteği; `src/ui/invite.ts`, `.dcv`): ana menüde arada bir açılan pencere: sunucuya gelmek için dört neden ve
  davet bağlantısı. Hesabı Discord'a bağlı oyuncuya hiç çıkmaz (açmadan önce `GET /api/discord`; yanıt gelmezse o açılışta çıkmaz). "Zaten oradayım"
  misafirde bir daha çıkarmaz, hesabı açık oyuncuda Profil'i bağlama koduyla açar (`profile.open(true)`).
  - Kurallar: bu cihazda en az 30 dk oynanmış (`ads.played`), menünün önü 3 sn boş (`game.ts` `inviteFrame`, `menu.calm`), aynı açılışta başka
    bildirim, giriş penceresi ya da tanıtım çıkmamış (`toldHere`). "Şimdi değil"den sonra 7, 14, sonra 30 gün; katılınca 30 gün (`warsim.davet`).
  - Metindeki her neden sunucuda gerçekten olanı anlatır: kanallar ya da komutlar değişirse metni de güncelle.
  - Resim iki dosya (`public/davet`): zemin yavaşça kayar, üstünde beş ülkenin avcıları. Kaynağı ve denemesi (`dene.cjs <G> <Y> <tr|en> [port]`, sahte
    `/api`; `IS=cik,yeni,bagli,profil,hata,geri,katil,disi,misafir`) `release/yedek/davet_2027-01-02`.
- **Erken erişim sunucusu** (2026-12-03, `src/edition.ts`; erken.warsimbox.com): aynı oyunun ayrı derlemesi (`npm run build:erken`,
  `vite --mode erken`, `.env.erken`, çıktı `dist-erken/`) ve ayrı Worker'ı (`wrangler.erken.jsonc`, `EDITION=erken`, aynı D1). Hesaplar
  ve oturumlar ortak; kayıtlar `saves_erken` (migration 0015), yalnız 3. seviye (`need_tier`); skorda yalnız oynama süresi sayılır
  (iade kuralı süreye bakar; harekât satırı `erken:` önekli, Profil'in harekât sayısına girmez); zamanlı görev ve Polar bildirimi yok;
  destekçi paketi gizli; arama motorlarına kapalı. Ana menüde 3. seviye hesapta "Oyuna başla"nın altında geçiş satırı: sunucu yeni
  oturum açar (`/session/fork`), yeni sekme `#oturum=<belirteç>` ile açılır, belirteç saklanıp adresten silinir (`api.ts` `takeHandoff`).
  Erken sitede 3. seviyesiz hesaba ve misafire kapı (`mainMenu.ts` `gated`). Erken erişime özel yenilik `if (EARLY)` ile ve git'te
  `erken` dalında; altyapı main'de. Yerel: `npm run serve` + `npm run serve:erken` (8788; önce `build:erken`), `npm run dev` +
  `npm run dev:erken` (5174). `node tools/yerel_hesap.mjs "Uc Seviye" deneme123` sonra `sub_level=3` ile 3. seviye deneme hesabı.
  Erken dalında şu an (2026-12-03; karşılama penceresi listesi edition.ts EARLY_FEATURES): araştırma ağacında
  ülke yolları (tech.ts nationPaths: her uçak kendi ülkesinin önceki uçağından açılır; şeritler aynı); basic sandbox mode, artık ana oyunda da
  ("Oyuna başla"nın altındaki düğme ve açılır pencere, `mainMenu.ts` `sandboxBtn` / `sandboxPop`: başlangıç parası, önizleme haritasına dokunulan yere en yakın uygun
  havuz noktası `rollStartSites(…, at)`; oyunda duraklatma menüsünde inşaat, araştırma ve üretim anahtarları `Team.sandbox`,
  `world.instant`; yalnız oyuncu tarafı, kayda yazılır). 2026-12-06'dan ülke ağaçlarının yeni uçakları da (ilk: Ki-43-I; listeye
  madde eklenmedi, kullanıcı duyuru istemedi) ve panoda ülke satırları (`research.ts` `layoutTimeline`: her şeritte ülkenin
  uçakları kendi satırlarında; ortak panoda başka ülkenin yol çizgisi araya giren kartın arkasından geçiyordu). `EARLY` Node'da da
  bilinir (`edition.ts`: `import.meta.env` yoksa ortam değişkeni `VITE_EDITION`; `vite.config.ts` erken kipte koyar): derlemede
  ansiklopedi sayfaları ve site haritası erken ağaçla üretilir. Erken dalı ana dalla `git merge origin/main` ile güncellenir
  (2026-12-06; çakışma yalnız `edition.ts` listesi ve `mainMenu.ts`).
  - **Ülke ağaçları herkese** (2026-12-10, kullanıcı kararı; 2026-12-11'de main'e birleşip yayınlandı, haber `ulke-secimi`; profildeki
    "Ülkeler ve uçaklar" bölümü de onunla herkese açıldı): ülke seçimi, 49 yeni uçak,
    ülke yolları, ülkeye özel mühendislik, botların ülkesi ve eski kayıtta ülke geçişi `EARLY`'ye bağlı değil (`tech.ts` `fresh`,
    `NATION_NODES`, `nationPaths`; `mainMenu.ts` ülke kartları; `game.ts` geçiş sorusu; `pauseMenu.ts` "Ülke seç"). Erken'de kalanlar
    `EARLY` ile (karşılama penceresinin listesi `edition.ts` `EARLY_FEATURES`; basic sandbox mode 2026-12-15'te ana oyuna açıldı; bu kopyada özelleştirme ve görünümler günlük mağazayla `LOOKS` ile ana oyunda da açık, ikmal sandığı kalktı). Ülkesiz taraf (eski kayıt "Karışık", ana menü
    arka planı, senaryolar) canlı ağaçla aynı (aşağıda "Karışık ağaç"); pazar da (`world.ts` `updateMarket`: ülkesiz oyuncuya `fresh`
    uçak gelmez). Ülkesiz bot harekâtı (`tools/sim/bot_ulke … -`, 3 tohum × 240 dk) canlı main ile bit bit aynı; tek fark bilerek
    yapılan yavaş uçak iniş düzeltmesi (`ops.ts`, Ki-43 işi; geri alınınca aynı). Her yeni harekât ülke seçerek başlar: öğreticiden
    (konu ya da baştan sona tur) doğrudan gelen başlatma da önce ülke kartlarını açar (`mainMenu.ts` `launch` `natPicked`/`natThen`;
    kartlar kapatılırsa tur durur, `tutorial.ts` `cancelLaunch`). Kartlar Esc ile odak nerede olursa kapanır (`game.ts` keydown).
    Yayında yapılacak: `edition.ts` `EARLY_FEATURES`'tan `ulke-yollari`, `ulke-muhendislik`, `bot-ulke` maddeleri silinir; haber.
    Deneme: scratchpad `karisik/yayin.cjs` (ana sürüm kipi: kartlar, konu, tur, Esc, boylar), `karisik/reklam.cjs` (tanıtımlar).
  - **Ülke seçimi** (2026-12-08, kullanıcı isteği; `sim/nations.ts`, `ui/nationPick.ts`): "Oyuna başla" önce ülke kartlarını açar
    (İngiltere, ABD, Almanya, SSCB, Japonya; kartta ad, ağaçtaki uçak sayısı, başlangıç filosu, arkada kartla aynı renkte elle çizilmiş
    SVG simge yapı ve başlangıç avcısının silueti: `uretim/kart-<uçak>.webp` maske). Seçilen ülke `Team.nation` (kayda yazılır; son seçim
    `warsim.ulke`, kartlarda önceden seçili gelir). Oyuncu ülkesinin 4 avcısı + 2 saldırı uçağıyla başlar
    (`NATIONS`: İngiltere'de pike uçağı yok, Blenheim), `applyNation` başka ülkelerin başlangıç uçaklarını kapatır. Araştırma panosu
    (`research.ts` `shown`, boş şerit çizilmez, eksen ülkenin ilk yılından) ve fabrikanın üretim listesi (`production.ts`, yıl sırası)
    yalnız o ülkenin uçakları; mühendislik ülkeye özel (aşağıda), hava savunma ve radar ortak. Şimdilik ülkesiz kalanlar: pazar,
    ana menü arka planı, senaryolar ve ülke seçilmemiş eski kayıtlar (aşağıda "Eski kayıtta ülke geçişi"). Hangarda (2026-12-09, kullanıcı isteği; `hangar.ts`) bütün ülkelerin uçaklarına bakılır:
    ülke sekmeleri (`NATIONS` sırasıyla, uçak sayısıyla), ülkenin uçakları nesil satırlarında (şerit, sonra yıl sırası; telefonda tek akış,
    nesil kısaltması ayraç); hangar oyuncunun ülkesiyle açılır, başka ülkenin uçağında araştırma satırı "başka ülkenin ağacında".
    Ülke yolunda elle verilen öncüller `tech.ts` `PATH_PARENT` (Sovyet: Pe-2 → Il-4 → Pe-8; Su-9 ve MiG-9 La-7'nin ardından, MiG-15
    MiG-9'un ardından). Ülke panosunda (2026-12-09, kullanıcı): pervaneli hep pervaneliler sekmesinde (ortak ağaçtaki `stage: 2`
    ülke yollarında yok sayılır: F4U-4, F8F, B-29, AD-4, A-26B, Sea Fury), pervanelinin öncülü jet olmaz; ardıl, öncülü aynı sekmedeyse
    onun sağında durur (`research.ts` `layoutTimeline` `xOf`; başka şeritteki öncül de sayılır), kart yıl sütunundan geri gitmez,
    zincir uzadıkça yılının sağına kayar. Erken erişimin yeni uçakları (`EARLY` bloğu, `fresh()`) panoda kartın sağ üst köşesinde sarı kuşakla görünür
    (`TechNode.fresh`, `style.css` `.cp.fresh`). Deneme scratchpad `ulke/dene.cjs` (kartlar, harekât, pano, üretim),
    `ulke/ulke_kayit.ts` (kurulum ve kayıt), `ulke/ulke_agac.ts` (ülke ağaçlarını yazdırır).
  - **Botların ülkesi** (2026-12-10, kullanıcı isteği: "botlar ülke seçsin; sandbox modunda hangi botun hangi ülkeyi seçeceğini
    ayarlayabilelim"): oyuncu ülke seçince her bot da bir ülke alır (`nations.ts` `botNations`: oyuncudan ve birbirinden farklı,
    beş ülke bitince yeniden). Basic sandbox penceresinde "Botların ülkesi" satırları (bot başına Rastgele ya da ülke; `mainMenu.ts`
    `sbBots`, `CampaignOptions.bots`; seçilen ülke oyuncununkiyle aynı olabilir). Başlangıç günlüğü botun ülkesini yazar. Ülkeli botun
    araştırması (`commander.ts` `nextNationVehicle`): üç sınıfın (avcı; saldırı ve pike; bombardıman) en iyi uçağının yılı karşılaştırılır,
    en gerideki sınıfta ülke ağacından bedel başına en çok kazandıran yükseltme (avcıda azami hız, ötekilerde yıl; bedel önkoşul zinciriyle)
    seçilir, zinciri 12.000 kr'den (`NATION_REACH`) ucuz olan varsa yalnız onlar arasından; mühendislik ortak sıra + ülkenin kendi düğümleri.
    Üretimde ülkeli bot avcıyı hıza göre seçer (`bestUnlocked`; yıl Sea Hurricane'ı Spitfire'ın önüne koyuyordu). Ölçüm `tools/sim/bot_ulke`
    (240 dk × 5 tohum, 4 bot, ülkeler döner): ülkesiz botlarda 25 takımın 11'i elendi; ülkelilerde 5'i, kazanç ~271 bin → ~308 bin kr.
    Hep aynı yerde kalan ülke yok: ABD F6F-5, Sovyet MiG-3/Yak-3, İngiliz Spitfire V/IX, Japon Ki-44.
    Alman ve Japon botu düzeltmesi (2026-12-10, kullanıcı: "Alman botunun araştırma sırasını ayarla"): Alman botu 11. dakikada 9.850 kr'lik
    Ju 87 D'yi araştırıp ilk yarım saatte araştırmaya 20 bin kr harcıyordu (ötekiler 7–11 bin); sonra Bf 109 F iki saat para bekledi,
    araştırma beklerken üs tesisleri ve uçaksavar kurulmadı. Alman (He 111) ve Japon (Ki-21) botu ağır bombardımanla başladığı için
    30. dakikadan sonra avcı eksiğini kapatmadan ona para biriktiriyordu (Japon filosu 6–8 uçakta kaldı). Kural: ülkeli bot ilk 30 dakikada
    uçak araştırmaz (`NATION_RESEARCH_AT`), asgari avcı sayısı dolmadan ağır bombardıman almaz (`nextNeed` `heavy`); ülkesiz bot aynı.
    10 tohum × 240 dk: Alman botu 6/10 → 3/10 elendi, kazancı 212 → 309 bin kr; bütün botlarda elenme 12/50 → 9/50, kazanç 300 → 318 bin.
    Elenmenin çoğu başlangıç yerinden: aynı tohumda Alman botunun yerine konan İngiliz ya da Japon botu da eleniyor. Denenip alınmayanlar:
    zincir bedeline uçak fiyatını katmak (kazanç 318 → 289 bin), ilk araştırmanın avcı olması, bombardımanı ilk avcı yükseltmesine
    bağlamak (Alman botu hâlâ 5'te 3). Tanı betikleri (yerel, depoda değil): araştırma sırası ve para kalemleri dakika dakika.
    Jet çağı (2026-12-14, oyuncu bildirimi #88: "botlar jete geçmiyor"; `commander.ts` `nationReach`, `nextNationVehicle`): ufuk 2. saatten
    sonra saatte 12.000 kr genişler (sabit 12 bin kr'de jet avcısının zinciri, Me 262 ~36 bin, F-80C ~57 bin kr, ufka hiç girmiyordu); ufka
    giren, en iyi avcısından hızlı jet avcısı sınıf sırasını beklemez (zinciri en ucuz olan seçilir). 10 tohum × 600 dk (`tools/sim/bot_jet`,
    tohum başına ülke sırası kayar; 50 bot): jet avcısı araştırmış bot 7. saatte 4 → 15, 10. saatte 14 → 31; filodaki jet 7. saatte 0 → 22,
    10. saatte 66 → 124; 10. saatte toplam filo 696 → 735, üç üslü bot 17 → 17, elenen 17 → 16 (üçüncü üs ~1 saat geç: 7. saatte 15 → 5).
    Denenip alınmayan: araştırma para beklerken (2.–5. saatte zamanın %70–95'i; para çoğunlukla üçüncü üssün 56.700 kr'lik fonunda) o fonu
    kullanması. Her araştırmaya açılınca üçüncü üs hiç kurulmadı; yalnız ilk jetin zincirine açılınca jet biraz erken (7. saatte 19) ama
    10. saatte filo −%15, üç üslü bot 10. Saatte 8.000 kr'lik ufuk az geldi. Eski uçak satılmaz; filo kayıpla yenilenir.
  - **Sandbox ana oyunda** (2026-12-15, kullanıcı kararı: "sadece 2. ve 3. seviye; skora yalnız oynama süresi, kalanı profilde ayrı"):
    kim oynar tek yerde, `shared.ts` `sandboxAccess` (`SANDBOX_TIER` 2); erken erişim sitesi zaten yalnız 3. seviye.
    - Seviyesi yetmeyen sitede kilitli düğmeyi görür (`mainMenu.ts` `sandboxShown` / `sandboxAllowed`), dokununca destekçi paketi 2. seviyede
      açılır. Play uygulamasında yalnız nedeni söyleyen küçük pencere (`game.ts` `showSandboxLocked`; paket, fiyat, bağlantı yok: Play kuralı).
    - Skor: istemci `StatsReport.sandbox` gönderir; sunucu (`reportStats`, iki sitede de) harekâtı `sandbox:<kimlik>` satırına gerçek
      değerleriyle yazar, hesabın toplamına ve haftalık tabloya yalnız oynama süresini ekler. Profil ucu bu satırları harita, harekât sayısı,
      ülke ve uçak bölümlerinden ayırıp `sandbox` nesnesinde verir (`ui/profile.ts` `sandboxBox`; sıra yok). Migration yok. 2026-12-15'ten
      önceki sandbox harekâtları ayrılamadı.
    - Kayıt: olağan yerlerde durur, listede "Sandbox" etiketi (`SaveMeta.sandbox`). Seviye düşünce silinmez ama açılmaz (`loadSave` kaydın
      içine bakar, `openSaveFrom`); seviye dönünce açılır.
    - Mevsim seçeneği (takvime göre, kış, yaz; kış yayınından beri ana oyunda da).
    - Deneme: scratchpad `sbana/sunucu_dene.mjs` (yerel iki sunucu), `menu.cjs` (`ROL=` hesap seviyesi, Play görünümü), `mac.cjs`, `normal.cjs`.
  - **Sandbox kuralları ve penceresi** (2026-12-14, kullanıcı isteği; 2026-12-15'ten beri iki sitede): "Oyuna başla"nın altındaki düğme pencereyi açar
    (`mainMenu.ts` `sandboxPop`, `.mm-sbpop` / `.sbx`; açılır pencere `.kb` kuralında). Solda seçimleri gösteren sahne (`ui/sandboxScene.ts`,
    kodla SVG: saatin güneşi ya da ayı, kış karı; her bot kendi renginde bir uçak, davranışına göre saldırgan dalışta, normal seyirde,
    savunmacı üssün üstünde dönerken, barışçıl yerde) ve beş sekme (Hazır maçlar, Rakipler, Başlangıç, Kurallar, Dünya;
    son sekme hatırlanır), sağda sekmenin satırları. Kapalıyken sekme içeriği yerine beş satırlık özet (`.sbx-offlist`). Saat ve mevsim
    seçenekleri resimli kutular (`.sbx-tile`, `skyTile`, `seasonTile`: resim kutuyu doldurur, ad sol altta). Yeşil dolgu yalnız "Oyuna başla"da;
    duraklatma menüsünün açık sandbox düğmeleri de iz çizgili açık zemin (eskiden yeşil doluydu). Ana menü düğmesi seçimlerin özetini yazar.
    Askeri görünüm (2026-12-15, kullanıcı: "biraz daha askeri, görevler menüsü gibi"): günlük görev penceresinin dili. Sahne krem çerçeveli
    keşif fotoğrafı (`.sbx-photo`: kenar ve orta işaretleri, altında saat, mevsim, bot sayısı; kapalıyken "KAPALI" damgası); satırlar kenardan
    kenara, kutusuz; krem boya işaretler (`sandboxScene.ts` `mark(m)`, tür `Mark`; davranışlar `BEHAVIOR_MARK`: hangar, kalkan, uçak, bomba;
    seçili olan takımın renginde); bot sayısı beş uçak işareti; para kaydırıcısı bölmeli gösterge (`.sbx-range`); anahtarlar lambalı kol
    (`.sbx-sw`); bedavada para kutusunda damga (`sbStamp`, `.sbx-stamp`; menü her dokunuşta yeniden çizildiği için vuruş canlandırması yok);
    seçili saat ve mevsimde nişangâh köşeleri. Ana menü düğmesinde (`.mm-sbbtn`) pano simgesi ve botların davranış işaretleri, duraklatma
    menüsünde aynı işaretler. `plane`, `bomb`, `wrench`, `coin` çizimleri görev penceresinin `GLYPHS`'i ile aynı: dallar birleşince tekle.
    - Rakipler: bot başına ülke ve davranış (`commander.ts` `Behavior`; "Hepsi" satırı hepsine aynısını verir). Barışçıl uçak üretmez ve
      kaldırmaz (bataryaları ateş eder); savunmacı baskın yapmaz, yalnız avcı üretir; ikisi 6. dakikadan sonra +2 batarya (`defenses`). Saldırgan:
      `TEMPO_AGGRESSIVE` (büyük akın 25. dakikadan, 11–17 dk arayla), `minFleet`'te daha çok saldırı uçağı, ilk baskın 5. dakikadan bot başına
      1'er dk arayla (normal 12. dakikadan 2'şer dk; `campaign.ts` `firstRaid`). Normal eskisi gibi.
    - Başlangıç: para 0–1.000.000 kr (`SB_MONEY_MAX`; kaydırıcı `SB_STEPS` basamaklı, yazılan tutar sınıra kırpılır, sınırda uyarı yanıp söner).
      Yalnız oyuncunun parası; botlar dönemin olağan parasıyla (`ERA_START`). Üs yeri haritaya dokunarak (eskisi).
    - Kurallar (oyuncu anahtarları `Team.sandbox`, duraklatma menüsünde de): anında inşaat (top takma da), araştırma, üretim ve onarım (`repair`: bedel ödenir,
      tek karede biter; elle onarım ve itfaiye, üste bakımdaki uçak ve pist), sınırsız yakıt ve mermi (`supply`: yakıt yanmaz, mermi ve taret
      mermisi azalmaz). Dünya kuralları `World.rules` (`WorldRules`, kayda yazılır): her şey bedava (`economyEnabled` false, botlar dahil; para
      kutusu kilitlenir), sonsuz (`endless`: kimse elenmez, kazanan yok), 8× hız (`maxSpeed` 8: üst çubukta 8× düğmesi, 4 tuşu; üst çubuk sığar).
    - Dünya: başlangıç saati 8 / 12 / 18 / 22, günün akışı 1 / 0,25 / 0 (`clock`, `atmosphere.ts` `worldHour`; yalnız görüntü), mevsim takvime
      göre / yaz / kış (`season`, `xmas.ts` `forceSeason`).
    - **Hazır maçlar, dönem, kasa ve personel** (2026-12-15, kullanıcı isteği: "hazır maçlar, istenilen dönemden başlama; biten para maç
      içinde yenilensin; personel kuralı kapanabilsin ama yol kuralı kalsın"):
      - Hazır maçlar (`ui/sandboxMatch.ts` `PRESETS`): Klasik harekât, Hızlı savaş, Beşe karşı bir, Rahat inşa, Sınırsız hava savaşı. Tek
        dokunuş bot sayısını, davranışı, parayı ve kuralları doldurur; dönem, harita, üs yeri, bot ülkeleri, saat ve mevsim kalır. "Kendi
        maçın" bütün seçimleri tarayıcıda saklar (`warsim.sandbox`; okunurken her alan denetlenir, üs yeri saklanmaz). Yeni anahtar ya da
        kural eklenince `SB_KEYS`, `sameMatch`, `loadMine` ve hazır maçlar da güncellenir.
      - Dönem (`sim/eras.ts`; bütün taraflar için aynı, kayda yazılmaz: araştırma kaydın içinde): 1 olağan başlangıç (kod yolu birebir
        eskisi), 2 gelişmiş pervaneli, 3 ilk jetler, 4 her şey açık. Filo hep 4 avcı + 2 saldırı uçağı (`FLEETS`, ülkesize `MIXED`); dönemle para
        ve bedava maden artar (`ERA_START`; hazır maçın parası da döneme göre, elle yazılan tutar değişmez). 3. dönemde avcıların ikisi jet,
        ikisi pervaneli: yalnız jetle F-80C hep kazanıyor, Kikka hep kaybediyordu (düşürme payı şimdi uk 65, de 56, us 53, su 53, jp 40).
        4. dönemde F-86F-40 belirgin üstün (74), Meteor F.8 zayıf (34): gerçeğe uygun, bırakıldı.
      - Kasa: `World.refillTo` / `refillMoney` başta girilen tutara (`Team.sandbox.money`) tamamlar; istenen an, sınırsız kez. Kazanç
        sayılmaz (gelir tablosu ve skor değişmez). Hazine penceresinde (`market.ts` `refillRow`) ve duraklatma menüsünde; tutarın onda
        birine inince bir kez kısa bildirim (`game.ts` `watchTreasury`). 0 girildiyse 35.000, tutarı bilinmeyen eski sandbox kaydında 100.000.
      - Personel: `Sandbox.noCrew` yalnız oyuncunun tarafında kuralı kaldırır (`World.personnelOn(team)`; `personnelEnabled`'a doğrudan bakma);
        botlar kurala uyar. Maç içinde duraklatma menüsünden açılıp kapanır, havadakilerin kişileri geri döner. Yol kuralının anahtarı yok
        (`roadRules` hep açık; kullanıcı: "yol kuralı önemli").
      - Metinler kurala uyar: parasız (`economyEnabled` false) ya da personelsiz maçta kira, bedel, iade, ödül ve personel yazılmaz; yapı
        açıklaması `ui/structText.ts` `structDesc`, anında biten işin süresi `dom.ts` `jobDur` ("anında"). Yeni para ya da personel metni
        de bu iki koşula bağlanır. Öğretici de öyle (`tutorial.ts`): adımın `skip`'i o maçta karşılığı olmayan adımı atlar (`prune`; eskiden
        parasız maçta madene dokunmayı bekleyip takılıyordu), metinler ve konu adları `econ()`, `crew()`, `endless()` ile değişir.
      - Bot harekâtı 240 dk × 3 tohum, beş ülke: elenen taraf (15'te) dönem 1–4'te 3, 1, 3, 8; hiçbir ülke takılmadı. 4. dönem daha çabuk biter
        (ilk elenme 58. dk). Hazır maçlar 4 saat sürünce (`sandbox_donem mac`; oyuncu hiçbir şey yapmadan) yapı en çok 190, havadaki uçak
        en çok 80 dolayında kalır, hesap yükü zamanla büyümez; her şeyin bedava olduğu maçta da harita dolmaz. Deneme `tools/sim/sandbox_donem`.
    Başlangıç günlüğü seçimleri yazar (`campaign.ts` `logSandbox`). Deneme: `tools/sim/sandbox_kural` (her kural kapalı hâliyle karşılaştırılır),
    scratchpad `sandbox/pencere.cjs` (bütün pencere), `oyun.cjs` (hazır maçla oyun), `tarama.cjs` (kalmış para ve personel yazısı), `ogretici.cjs`
    (öğretici oyuncu gibi yürünür; iki dil), `funk.cjs`, `bak.cjs` ve `gor.cjs` (ekran görüntüleri; taşma, küçük dokunma hedefi ve kesik yazı denetimi). Gözlem: 200 km haritada Ju 87
    baskınının gidiş-dönüşü ~45–60 dk; botlar 2 saldırı uçağıyla başladığı için ilk saatte bot başına bir baskın olur (saldırgan 4 Ju 87 ile).
  - **Ülkeye özel mühendislik** (2026-12-10, kullanıcı isteği: "gelişmiş motor geliştirmesi her uçağı güçlendirmesin, daha spesifik
    olsun; aşırı fazla olmasın"; `sim/nationTech.ts`): ortak mühendislik düğümleri kimliğiyle kalır (kayıt, uçak önkoşulu, botlar); ülke
    seçen oyuncuda o ülkenin gerçek geliştirmesinin adını, açıklamasını ve daralmış etkisini taşır (`VARIANTS`; metin `tech.ts`
    `setTechNation`, etki `mods.ts` `computeMods(done, spec, nation)`). Her ülkeye 2–3 kendi düğümü (`NATION_NODES`, `TechNode.nation`;
    listede ülke renginde eğik işaret `.it-nat`): Sabre, Oboe, R-3350, APS-13, Jumo, GM-1, Mikulin, VK-107, Pokrışkin, Kinsei, Homare,
    donanma eğitimi. Ülkeye yaramayan düğüm gizlenir (`NATION_HIDE`, `techVisible`); birkaç uçağın motor önkoşulu kendi motorunun
    düğümüne geçer (`NATION_REQ`, `requiresOf`: Typhoon → Sabre, MiG-3 ve Pe-8 → Mikulin, Ki-84 ve N1K2 → Homare, D3A, Ki-45, Ki-51 →
    Kinsei). `Research.setNation` (`applyNation` ve kayıt yükleme) görünmeyen sıradakileri atar, eksik önkoşulları sıraya ekler.
    Uçak başına toplam kazanç ortağa yakın (sıra motor +%6 ve +600 m, yıldız motor +%12, yakıtla alçakta +%14; yıldız motor ailesini
    tek düğüm kapsıyorsa o düğüm +%12). Gerçekte olmayan kazanç yok: Alman B4 motorlarına C3, Peregrine'e güç, Sovyet ve Japon
    pervanelilerine jiroskoplu nişangâh (yalnız jetler), Alman ve Sovyet pilotlarına G elbisesi, İngiliz jetlerine radar telemetresi.
    Japon su-metanolü acil gücü olmayan Homare ve Kasei 23'e `ModEffects.wepAdd` ile (+%10; `aero.ts` `wepFactor`). Ülkeli bot kendi
    ülkesinin düğümleri ve etkileriyle; ülkesiz bot (ana menü arka planı, senaryolar, ülke seçilmeyen eski kayıt) ortak ağaç ve etkilerle. Hangarın geliştirme listesi oyuncunun ülkesinin uçaklarında ülke sürümünü gösterir. Deneme: scratchpad
    `muh/test.ts` (görünürlük, önkoşullar, sıra, uçak başına etki dökümü, eski kayıt, bot).
  - **Karışık ağaç** (2026-12-10): ülkesiz takımın (eski kayıt, ana menü arka planı, senaryolar) ağacı canlı sürümün ortak ağacıyla
    birebir aynıdır; ölçüt `EARLY` değil takımın ülkesi, yayında bayrak kalkınca da doğru kalır. `nationPaths` ortak önkoşulu ve basamağı
    `TechNode.shared`'a saklar; `requiresOf(t)` ve `stageIn(t)` ülkesizde onu verir, `techVisible(t)` ülkesizde yeni uçakları (`fresh`)
    gizler. Araştırma panosu, dosya, hangar ve üretim listesi bunlardan okur. Üretim kapısı `world.canProduce` (ağaçta görünmeyen ya da
    başka ülkenin uçağı: `orderBlock` "Bu uçak artık ülkenin ağacında değil"; fabrikanın tekrar üretimi de durur). Karşılaştırma: scratchpad
    `karisik/fark.cjs` (131 düğüm ve bütün geliştirme etkileri canlı main ile aynı).
  - **Eski kayıtta ülke geçişi** (2026-12-10, kullanıcı kararı; `sim/nationSwitch.ts`, `ui/nationSwitch.ts`): ülke seçilmemiş harekât
    kaydı açılınca bir kez beş ülke kartı ve "Karışık devam et" sorulur (`game.ts` `nationAskDue`; açıkken sim durur, otomatik kayıt
    beklemez). Kartta "X / Y uçak hazır" ve filodaki yabancı uçak sayısı; en az yabancılı, sonra en çok hazır uçaklı ülke "Önerilen".
    Seçim iki dokunuşla onaylanır, geri alınmaz. Araştırma karşılığı sınıf × pervane/jet basamağından (`classKey`: avcı, saldırı ve pike,
    bombardıman; her biri pervaneli ve jet): eski ağaçta ulaşılan en yüksek basamağa kadar seçilen ülkenin uçakları açılır
    (`equivalentPlanes`). Yabancı uçaklar uçar, onarılır, satılır ama üretilmez (`done`'dan çıkar, `canProduce`); fabrikadaki yabancı
    uçak biter. Süren yabancı uçak araştırması tam iade edilir, sıradakiler atılır. Botlar da aynı kuralla ülke alır (`botNations`:
    oyuncudan ve birbirinden farklı, rastgele). "Karışık devam et" eski ağacı aynen bırakır (`setup.mixed`, bir daha sorulmaz);
    sonradan duraklatma menüsündeki "Ülke seç" ile geçilir (`canSwitch`: kampanya ve oyuncunun ülkesi yok). Geçişten sonra çıkışta kayıt
    sorulur (`game.dirty`). Denemeler: scratchpad `karisik/gecis.ts` (beş ülke, başsız: ülkeler farklı, yabancı araştırma kalmaz, filo
    aynı, iade, fabrika, kayıt gidiş-dönüş), `karisik/pencere.cjs` (844×390, 800×360, 780×300, 1366×768).
  - **Özelleştirme ve yılbaşı görünümleri** (2026-12-10, kullanıcı isteği: ana menüde hangara benzemeyen özelleştirme yeri, her uçağa
    yılbaşı görünümü, nadirlik, uçak başına en çok 2; "sadece boya yapma": ışıklı ve ayrıntılı 3B süsler). Erken erişimde ve günlük
    mağazayla ana oyunda (`edition.ts` `LOOKS`). Görünümler `skins.ts`: Kırağı (yaygın; buz kristali gölgelendiricisi), Hediye kurdelesi (sıradışı; gövdede kurdele ve fiyonk,
    üç renk), Karlı sabah (sıradışı; kar gölgelendiricisi + buz sarkıtları), Işık zinciri (nadir; renkli, sıcak beyaz, kırmızı), Yılbaşı süsleri
    (destansı; sim, toplar, yıldız, çelenk), Yılbaşı gecesi (efsanevi; hepsi bir arada). Hangi uçakta hangisi olduğu `net/looks.ts` `LOOK_TABLE`'da.
    **Yeni uçağa yılbaşı görünümü eklenmez** (2027-01-01 kullanıcı kararı): satırı yalnız görselle verilen bir boyası varsa yazılır, yoksa uçak
    tabloya girmez ve pencerede yalnız "Standart" kartıyla durur. Sahiplik ve seçim hesapta (`/looks`, `/looks/worn`; `looksSync.ts`, son
    bilinen liste cihazda `warsim.gorunum.hesap`); görünüm yalnız sahip olunduysa kuşanılır, kilitli kartta "Günlük mağazada çıkar". Pencere `ui/customize.ts` (ana menüde haberlerin
    altında kart, dar ekranda üst çubukta düğme; kendi çizicisi, sergi hangarı, gece/gündüz; aşağıda). Ülke sekmeleri başlığın yanında tek satır,
    önlerinde uçakların ulusal işareti (`NATION_MARK`, elle SVG), açıklama altta tek satır (2026-12-18, kullanıcı: geniş ekranda sağ
    üstte iki satıra kırılıyordu). Uçak satırının sağında (aynı gün): bugün mağazada (dükkân simgesi), sende olan görünüm sayısı (yeşil),
    kuşanılan görünüm (nadirlik renginde onay). Kilitli görünüm bugünkü dörtlüdeyse (`shop.ts` `todayOffers`) kartta "Bugün mağazada" ve
    anahtar fiyatı; düğme mağazayı o görünümün bölmesinde açar (`shop.open(focus)`: kapılar o açılışta kalkmaz, günün kapı gösterisi sonraki
    açılışa kalır). Deneme scratchpad `magaza_dene/cz_bugun.cjs`. Uçak kendiliğinden dönmez, sürükleyerek sağa sola
    çevrilir (2026-12-10 kullanıcı isteği; hangarda da: `hangar.ts` `bindDrag`, dikey kaydırma sayfaya kalır).
    Süslerin oturması (2026-12-11, kullanıcı bildirimi: kuyruk kurdelesinin bir kısmı gövdenin içinde, burundaki çelenk kanada giriyor;
    `festive.ts` "kesitler"): kurdele, sim ve toplar gövdenin z kesitlerinden (`Slices`: üçgenler z dilimlerinde) çıkan dış çizgiye oturur.
    Çelenk burnun yan yüz haritasından en büyük sığan yere konur ve yan yüzün eğimine yatırılır (`placeWreath`): halkasından ya da fiyonğundan
    yüzey geçmez (kanat kökü, nasel), camı örtmez, merkezi bir gövdenin içinde kalmaz (`enclosed`; Ki-21'de nasel iç duvarına konuyordu).
    Sığmazsa çelenk yok (He 111, Hs 129, He 162). Ölçüm (104 uçak; köşe altı yönde de gövdeye çarpıyorsa içeride): içeride kalan süsü
    olan uçak çelenk 59, kurdele ucu 69, bant 47, sim 62 → 0–1. Süs kurulumu (tür başına bir kez) masaüstünde ortanca 15 → 20 ms.
    Denetim betiği `festivePieces` ile parçaları adıyla alır (scratchpad `yilbasi2/olc.cjs`).
  - **Sergi hangarı** (2026-12-27, kullanıcı: "uçaklar boşlukta havada duruyorlar, kapalı bir hangarda showroom gibi bir yerde duruyor olmalılar;
    skin açılışındaki gibi ama orası olmasın"; `render/showroom.ts`, `showroomShaders.ts`, dosyalar `public/vitrin`): özelleştirme penceresinin sahnesi.
    Aydınlık kapalı salon: ahşap kemerler, boydan boya tepe penceresi, iki uçta kemerli pencere, yeşil sürme kapılar, zeminde pusula gülü. Uçak
    tekerlekleri üstünde durur, kıpırdamaz; sürükleyince çevresinde kamera döner ve hep salonun içinde kalır.
    - Gerçek ölçü (2026-12-28, kullanıcı: "boyutları korumalıyız, P-51 F-104'ten büyük duruyor; hangar yeni uçakların yanında basit kalıyor"):
      salon 66 × 67,5 m, mahya 20,6 m ve hiçbir uçakta ölçeklenmez. Yarıçapı 9,3 m'ye dek bütün uçaklara aynı kamera bakar (`FIGHTER`): I-16
      küçük, F-104 büyük durur. Yalnız daha büyükte (bombardıman) kamera geri çekilir, 31 m'lik daire içinde kalır (`REACH`), mercek açılır.
      Uçağı ekrana sığdırmak için boyunu ya da kamerayı uçağa göre ayarlama. Yakınlaştırma oyuncuda.
    - Yüzeyler sekiz katlı ayrıntı dokusundan (`yuzey.jpg`: sıva, tuğla, kemer, tahta, çelik, metal, beton, kereste; metre cinsinden UV, kat
      köşe renginin alfasında) ve bütün zemini kaplayan iz dokusundan (`iz.jpg`: leke, teker izi, cila); kabartma Orta ve üstünde. Köprü
      vinç, galeri, atölyeler; küçük parçalar (`ayrinti`: somun, boru, radyatör) Düşük'te yok, yansımada çizilmez.
    - Kamera ile uçak arasına giren eşya ve kameranın burnunun dibindeki lamba ile kemer noktalı desenle soluklaşır (`clearView`, `uNear`).
    - Pencere düzeni (aynı gün, kullanıcı): hangar ekranı büyük (kart 1640×980), görünüm sütunu dar; açıklama yalnız önizlenen kartta.
    - Işık üç kanalda pişmiş (gün ışığı, tavan lambaları, kemer dipleri); gece/gündüz düğmesi kanalların karışımını değiştirir. Zeminde gerçek
      yansıma ve uçağın yumuşak gölgesi; Düşük'te yansıma yok, telefonda yarı boy dokular (toplam ~2,9 MB, geometri 1,8; bilgisayarda ~6,8).
    - Yalnız bir şey kıpırdarken çizilir (sürükleme, ışık geçişi, süslerin ampulleri); boşta çizim yok. Uçak hazırlanırken ya da salon
      inmezse uçağın kart resmi (`.cz-wait`), sonraki seçimde yeniden dener. Çizici, süren derleme bitince bırakılır (`busy`: three.js bitmemiş
      derlemenin üstüne bırakılınca hata veriyordu).
    - Yeniden üretim `tools/blender/README.md` "Sergi hangarı". Denemeler scratchpad `vitrin/pencere.mjs` (sahne listesiyle resim),
      `vitrin/etkilesim.mjs` (sürükleme, boşta çizim, hızlı değişim, kapat-aç, dosya inmezse).
  - **Boya görünümü** (2026-12-27; `SkinDef.paint`): uçağın kendi dokusunun yerine geçen boya; üstüne süs eklenmez. Dosyalar
    `public/ucak` ve `ucak4k` içinde `<tür>-<boya>_albedo` ve `_aos` (geometri, normal ve seyrek kopya uçağın kendisinden). Yüklenmesi
    `models.ts` `requestPaint` / `ensurePaint`; kırılan parçalar ve park eden uçaklar da onunla boyanır. Düşük kalitede ve dokusu inene dek
    kodla boyanan karşılığı `PAINT_LIVERIES` (`liveries.ts`). Yeni boya: `DOKU_SUS=1` ile pişirme (README), `skins.ts` `SKINS`
    (uçak başına birden çok olabilir), `net/looks.ts` (`LOOK_FROM`: mağazaya gireceği gün; tabloda duran uçağa sonradan eklenen görünüm
    `uçak:görünüm` anahtarıyla), mağaza resmi (`tools/uretim/magaza.ts`), sonra `tools/sim/gorunum_tablosu`. Dokuya girmeyen küçük parçası
    (numara, perde, kırmızı kama) `models.ts` `paintTrims`: kökte ya da bir eklemde durur, yalnız o boyada görünür.
  - **Ren geyiği ve Noel Baba'nın kızağı** (2026-12-11/12, kullanıcı isteği; kış yayınıyla ana oyunda). Ren geyiği (destansı, `geyik`): destansı ya da
    efsanevi görünümü olmayan 24 avcı ve jete: dallı boynuzlar (`festiveGeo.ts` `antlerGeo`; deri koşum yok,
    kullanıcı), küçük altın çanlar, kırmızı burun (pervanelide göbeğin ucunda, jette burun ucunda; lamba çekirdeği küçük, yoksa burun beyaz
    görünüyordu). Boynuzlar ön camın önünde, burnun sırtında. Yoklama tam kesitlerle (`festive.ts` `fullSlicesOf`: gövde, cam ve
    `ModelShape.details`: anten direği ve teli, namlu, pitot, pervane; eskiden bunlar görünmüyordu, kızak telin içinden geçiyordu).
    Kızak (efsanevi, `kizak`): yalnız kanat açıklığı en az 24 m bombardımanlara (`sleighFits`: B-17E, Lancaster, Halifax, Pe-8, B-29,
    He 177, G4M2). Yeri `placeSleigh`: sırtta, tareti tutmaz (tam dönen taret ±1,35 m; sınırlı açılı tarette namlunun en dik açısına göre
    ileri ya da geri uzanan alan), cam ve anten teli dışında (`SLEIGH_PROBES` hacim yoklaması); sığana dek boyu (k) ve uzunluğu (c)
    küçülür, kanat kökü ortasına yakın yer seçilir. Uçağın altına bir şey eklenmez (bomba kapakları, takım, park). Yer çıkmazsa ikinci arama: dar açılı
    silahın atış alanı sayılmaz (yuvası ve namlusu boş kalır), yayvan sırtta taban açıklığı 0,36 k; ilk aramada yeri bulunan uçak değişmez.
    B-17E (2026-12-21): kanat üstü kısa, anten teli alçak; kızak telsiz kapağının arkasında, bel bölümünde tam boy (k 1,19; eski B-17G
    taretler arasında k 0,68 idi). Telsizci silahı alçak açıyla geriye ateş ederken mermisi kızaktan geçebilir. Kırpma ölçümü (`yilbasi2/olc.cjs`, `SKINS=geyik,kizak`): gömülü yalnız boynuz dibi (10–16 cm, bilerek), jette
    burun küresinin arkası, kızak ayakları (4–7 cm).
    Özel patlama (`render/festiveFx.ts`, `gameRenderer.ts` `festiveBoom`): oyuncunun takımındaki uçak efsanevi görünümüyle düşünce
    olağan patlamanın içine karışır; olaylar `airExplosion`/`crash` uçak kimliğini ve takımını taşır (`world.ts`). Yılbaşı gecesi: çekirdekte
    çok renkli kıvılcım ve çatırtı, 4–6 fişek yükselip patlar (şakayık, halka, söğüt, çatırtı, iki renk); yerde enkazdan altın fıskiye ve
    art arda fişek. Kızak: altın toz, kameraya dönük beş köşeli altın Noel yıldızı, paraşütlü hediyeler (havada saçılır, yerde enkazdan
    fırlar, dumanın dışına). Kıvılcımlar ekran kartında (`Sparks`: 6.000'lik halka, yol kapalı biçimden), önceden çarpılmış alfa: gece
    eklemeli gibi parlar, gündüz arka planı örter (`archNight`; eklemeli renk açık gökte beyaza kaçıyordu). Büyüklük kamera uzaklığıyla
    (`sparkScale`: efekt ve model büyütmesinin büyüğü; yoksa 1 km'den büyütülen ateş topunun içinde kayboluyordu), hediyelerin çizimi ve
    hareketi model büyütmesiyle. Ayar: "Uçak görünümleri" ve harita efektleri; kalite sayıyı azaltır (`setQuality`). Önizlemede
    (`render/showroom.ts`) burun ve fenerler gerçek nokta ışık (4'lük sabit havuz: ışık sayısı değişince gölgelendiriciler yeniden derlenmesin),
    anahtar ışık gölge düşürür (Düşük kalitede yok). Denemeler (scratchpad `yilbasi2/`): `patlama.cjs` (oyunda zorla patlatma; görünüm sayfa
    açılmadan kayıttan verilir: betikten içe aktarılan `skins.ts` Vite'te ayrı modül kopyası olabiliyor), `oyun_dene_kis.cjs` (derlenmiş
    sürüm), `sandik_yeni.cjs` (sandıktan kızak ve ren geyiği), `cek.cjs`, `kizak_dbg.cjs`.
  - **Noel Baba** (2026-12-19, kullanıcı isteği; `sim/santa.ts` `SantaSky`, `render/santa.ts`, ses `audio/sleigh.ts`): yılbaşı
    mevsiminde (cihaz takvimi 1 Ara – 15 Oca) harekâtta her gecenin başında %25 olasılıkla gökte kızak; sabah solar. Kasabaların üstüne
    alçalıp paraşütlü hediye bırakır: paket başına yapının sahibine 50 kr (`SANTA.giftMoney`, gelir kalemi `gift`). Botlar avlar, anahtar
    almaz. Oyuncu düşürürse günde bir kez 4 hangar anahtarı (`SANTA_KEYS`, `POST /api/quests/noel`, `quest_claims` satırı 'noel';
    istemciye güvenir). Kızağın geyikleri kırmızı burunlu değil, adı anılmaz. Model `tools/blender/noel.py` → `noel_doku.mjs` →
    `public/noel` (`noel.glb` orta ve uzak; `noel_yakin.glb` yalnız Orta ve Yüksek'te, ekranda büyüyünce iner); ilk gelişte takılmasın
    diye `gameRenderer.ts` `warmSanta` önceden derler. Ses: her geyiğin kendi toynakları (tok, biraz uzaktan), çan, ara sıra "ho ho ho".
    Deneme: geliştirmede adreste `?noel` ya da konsolda `game.noel()`; zorluk `tools/sim/noel_av.ts`.
  - **Günlük mağaza, hangar anahtarı, görevler ve açılış** (2026-12-17/18, kullanıcı isteği; 2026-12-18'den erken erişimde,
    kış yayınıyla ana oyunda): görünümler günlük mağazadan hangar anahtarıyla alınır; anahtar günlük görevlerden gelir. Rastgele sandık
    yok (yılbaşı ikmal sandığı yayınlanmadan kalktı, aşağıda). `edition.ts` `SHOP` mağazayı, `LOOKS` görünümleri (özelleştirme, kendi
    uçaklarında süsler) ana oyunda da açar; eski adreste mağaza yok (`ui/shop.ts` `SHOP_ON`).
    - Kurallar `net/shop.ts` (saf; sunucu ve oyun ortak): her gün bütün ülkelerin uçaklarından 4 görünüm (kullanıcı: "rastgele ülkelerden
      rastgele uçaklardan"; ikisi nadir/destansı/efsanevi, ikisi yaygın/sıradışı; dörtlüde ülke ve tür yinelenmez), herkese aynı, gün
      Türkiye saatiyle döner. Sabit deste: hepsi gelmeden hiçbiri yinelenmez. Günde bir kez bedava Yenile günün öbür dörtlüsünü getirir
      (`SHOP_ROLLS`; parayla yenileme yok). Fiyat `KEY_COST`: yaygın 1, sıradışı 2, nadir ve destansı 3, efsanevi 4 (kullanıcının
      rakamları). Denetim `node tools/sim/calistir.mjs magaza_gunleri [gün]`; görünüm ve fiyat tablosu `gorunum_tablosu`.
    - Hesapta (migration 0018: `accounts.keys`, `looks_rev`, `shop_roll`; tablolar `looks`, `key_ledger`, `quest_days`, `quest_claims`):
      `/looks` (sahip olunanlar, takılılar), `/looks/worn`, `/shop/buy` (görünüm bugünkü ya da yenilenmiş dörtlüde olmalı, yoksa 409
      `offer_gone`; anahtar yetmezse 402 `need`/`have`; aynı görünüm iki kez ödenmez, aynı anda gelen istekler de), `/shop/roll`.
      Her anahtar hareketi `key_ledger`'da. Erken erişim sitesinin cüzdanı ayrı (2026-12-18, kullanıcı: orada alınanlar ana oyuna
      geçmez; `worker/index.ts` `wallet`): hesapta `erken_keys` (her hesaba 30), `erken_looks_rev`, `erken_shop_roll`; dört tabloda eksi hesap
      numarası (`wid`). Erken erişimde bu uçlar yalnız 3. seviyeye (`need_tier`), anahtar satın alınmaz. Hoş geldin hediyesi (2026-12-21, kullanıcı):
      ana oyunda her hesaba bir kez 5 anahtar (`net/shop.ts` `WELCOME_KEYS`), `GET /quests` ilk istendiğinde (`welcomeGift`; `quest_claims` gün 0
      'hosgeldin', defterde 'gift'); yanıtta `gift` (bu istek verdi) ve `welcome` (hesap hediyeyi aldı, önceden de). Ana menüde iki bir kezlik
      pencere (2026-12-21, kullanıcı; `game.ts` `showWinterNotice`, `showGiftNotice`): önce kış güncellemesinin yenilikleri (kış döneminde,
      misafire de; hesapta haber izi `bildiri-kis-2026`, misafirde `warsim.kisyenilik`), sonra hediye (`welcome` gelen hesaba, iz
      `bildiri-hosgeldin-hediyesi`; "Mağazayı aç"). Sunucudan gelen hesap haber izini silmez (`persist.ts` `adopt` yerel izi korur): PATCH
      yoldayken gelen eski liste pencereyi ikinci kez açtırıyordu. Erken erişime verilmez, pencereler de orada yok. İstemci `looksSync.ts` (son liste cihazda `warsim.gorunum.hesap`: internetsizken uçaklar
      görünümleriyle uçar), bakiye `hangarKeys.ts` (simge `public/magaza/anahtar.webp`, `anahtar-kucuk.webp`: kullanıcının seçtiği sade
      yeşil jet motoru anahtarı; çizim `tools/uretim/anahtar/oge3.py`). Yönetici: `node tools/admin.mjs anahtar "Ad" 2 "neden"` (−2 düşer).
    - Pencere `ui/shop.ts` (`.sh-win`): gece hangarının cephesi, dört bölme (en nadiri geniş bölmede; nadirlik arka duvarı yıkayan ışığın
      rengi). Resimler hazır (`public/magaza/<uçak>-<görünüm>.webp`, `node tools/uretim/magaza.mjs [uçak[:görünüm]]`; uçak modeli,
      görünüm ya da `render/bay.ts` değişince yeniden üret). Sac kapılar dörtlü değişince bir kez kalkar (`warsim.magaza.gorulen`). Kapıların sesi (2026-12-18 kullanıcı: hareketlerine uygun, kısık;
      `door_up1–2`, `door_down1–2`, `tools/sfx/build.mjs`): CSS animasyonlarının konum eğrisi (`sh-kapi`, `sh-iner`, cubic-bezier'leriyle) seste
      yeniden hesaplanır, takırtı kapının hızıyla açılıp kısılır; kalkışta mandal tıkı ve tepede dayanma, inişte 0,36 sn'de çarpma ve sekme.
      Kaynaklar hangar kapısı (CC BY 315943), sac kepenk (CC0 407313), mandal (CC0 383802). `shop.ts` `doorSound` her kapıyı kendi
      gecikmesiyle planlar, ses çıkışının gecikmesini düşer (geriye alınamayanı sesin başından atlar), sağ-sol bölmenin yerinden; pencere
      kapanınca susar (`hushDoors`). Animasyon süreleri değişirse `build.mjs`'teki anahtar kareleri de değiştir. Deneme `kapi_ses.cjs`.
      Üst kirişte anahtar sayısı (dokununca anahtar paneli), Yenile (iki dokunuş), Kapılar ve sayaç; odadayken Yenile ve Kapılar gizli.
      Bölmeye dokununca aynı kamerayla canlı 3B (`render/bay.ts`; döner tabla `ui/turn.ts`: sürükleyince döner, kendiliğinden dönmez);
      Satın al → açılış → Kuşan / Çıkar. Anahtar yetmeyince düğme kaç eksik olduğunu yazar ve anahtar panelini açar.
    - Anahtar paneli (`.sh-kp`): anahtar nereden gelir (görevler; erken erişimde 30 anahtar ve ana oyuna geçmediği notu); misafire
      giriş satırı. Misafir vitrine bakar, almak ve yenilemek için giriş yapar.
    - 3B ana menünün çizicisinden ayrı, odadan çıkınca bırakılır; boşta 30 kare/sn, kare 36 ms'yi aşarsa çözünürlük iner (`adapt`).
      Mağaza açıkken ana menünün haritası donar (`game.ts` `still`), doku kuyruğu doluysa (`renderer.uploading`) çizmeye devam eder:
      dokular ana sahnenin karelerinde yükleniyor, yoksa uçak 2–3 sn geç geliyordu.
    - **Açılış** (12-18, kullanıcı tasarımı; akış `ui/reveal.ts`, sahne `render/reveal.ts`, `render/revealShaders.ts`): alınan görünüm
      karanlık, geniş, yılbaşı süslü bir hangarda açılır. Tavan projektörleri arkadan öne altı sıra yanar, her sırada yankılı şalter
      sesi (`spot1–3`; Freesound CC0 49013 ve CC BY 381447, künye `credits.ts`). Arkada hangar rüzgârı (2026-12-18 kullanıcı seçimi;
      `hangar_wind`, CC BY 4.0 108668, 36 sn dikişsiz döngü, 9 sn'de bir ±2,5 dB kabarma ve kısa salon yankısı `tools/sfx/build.mjs`'te
      pişer): açılışla başlar, şalterlerin ~15 dB altında, ekran kapanana dek döner (`sound.ambience`, `RevealBox.hush`). En
      arkada uzaktan çalar kutu (`music_box`, CC0 150026 O Tannenbaum; aynı gün kullanıcı: rüzgârdan da kısık): ezgi bir kez + 6 sn
      sessizlik = 36 sn döngü, rüzgârın ~6 dB altında, ışıklarla birlikte belirir. İkisi `ON_DEMAND`: açılış yaklaşınca (`want`)
      yüklenir, mağaza kapanınca bellekten çıkar (`release`; çözülmüş 36 sn ~7 MB). Uçak önce siluettir, süs ampulleri sonra, görünümün
      kendi ışıkları en son yanar; kamera bu sırada yaklaşır. Dokunuş hızlandırır, Esc bölmeye döner, hareket azaltılmışsa ışıklar
      baştan yanık. Sonra hangar ışığı düğmesi (kapatınca süsler, ofis ve ay ışığı kalır) ve Kuşan. Hangar Blender'da kurulur ve
      pişirilir (`tools/blender/hangar.py` + `hangar_esya.py`, `hangar_pisir.py`, `hangar_paket.py`; sonra `node tools/blender/hangar_doku.mjs`
      → `public/hangar`, ~7 MB, telefonda yarı boy dokular; yalnız ilk açılışta iner, service worker'a girmez): her lamba sırasının,
      ayın, süslerin ve ortam ışıklarının payı ayrı kanalda pişer, gölgelendirici o anki ağırlıklarla toplar (yüzlerce ışık telefonda
      bedava); canlı olan yalnız uçağın ışığı, gölgesi, parıltılar ve cilalı zemindeki yansıma. Süs lambaları maketin ölçeğine uyar
      (`lamps.ts` `lampU.lampScaled`, yalnız bu sahnede; oyunda 0). Mağazanın çizicisini kullanır (ikinci WebGL bağlamı yok). Dosyalar
      gelmezse ya da ekran kartı çizemezse açılış atlanır (görünüm zaten oyuncunun).
    - **Günlük görevler** (2026-12-14; kurallar `net/quests.ts`, cihazdaki hâl `questStore.ts` (`warsim.gorev`), sayaç `questTracker.ts`,
      `questGains.ts`, `sim/questNotes.ts`): hesap başına günde üç görev (her gruptan bir), biten her görev 1 anahtar (`QUEST_KEYS`),
      anahtarı ertesi gün de alınır (`CLAIM_DAYS`), günde bir görev bedava değişir (`/quests/reroll`, `quest_days.rerolled`). Sunucu
      günün en yüksek ilerlemesini tutar (bütün cihazlar; `/quests`, `/quests/progress`, `/quests/claim`); misafir, senaryo ve basic
      sandbox mode sayılmaz. Pencere `ui/quests.ts` (`.qb`, kullanıcıyla kararlaştırıldı): düz satırlar, boyalı ilerleme işaretleri,
      biten göreve dile göre yeşil damga, "Anahtarı al"; oyunun içinde (duraklatma menüsü) mağazaya geçiş yok. Ölçüm `tools/sim/gorev_olcum.ts`.
      Cihaz ilerlemeyi, son gönderdiği değerden ya da sunucunun son yanıtından büyükse gönderir (`pushNow`; 2026-12-18: yalnız
      gönderilene bakınca sunucuda kaybolan ilerleme bir daha gitmiyordu, görev ekranda bitmiş görünüp anahtar "henüz bitmedi" diyordu).
    - Esc sırası (`game.ts` `bindKeys`): destek/bildirim → profil → oyuncu profili → giriş → görevler → özelleştirme →
      mağaza (açılış ve oda kendi içinde: önce bölmeye döner) → ülke geçişi → menü. Android geri tuşu (`onBack`) aynı pencereleri kapatır.
      Giriş penceresinin kökü odak alır (`loginBox.ts`; telefonda alana kodla odaklanılmaz): misafir mağazada Yenile'ye basınca açılan
      giriş Esc ile kapanır, mağaza açık kalır. Kod ekranlarında Esc kapatmaz.
    - Yasal: Gizlilik, KVKK ve hesap silme metinleri anahtar, görünüm ve görev verisini anlatır (`yasal/metin.ts`). Hesap silinince
      `looks`, `key_ledger`, `quest_days`, `quest_claims` de silinir (erken erişimin eksi numaralı satırları dahil).
    - Denemeler (scratchpad `magaza_dene/`): `sunucu_test.mjs [port]` (yarış, defter, `offer_gone`, silme),
      `akis3.cjs [WxH] [dil]` (29, uçtan uca), `akis_misafir.cjs` (misafir ve Play), `kenar3.cjs` (açılışın uç durumları), `ses3.cjs`,
      `cubuk3.cjs` (üst çubuk), `cz_bak.cjs`, `oyunda3.cjs` (duraklatma ve görevler). Hesap `node tools/yerel_hesap.mjs "Magaza Pilot" deneme123`.
  - **Yılbaşı ikmal sandığı KALKTI** (2026-12-18, kullanıcı: "sandıkları artık kaldırıyoruz"): hiç yayınlanmadı (yalnız erken'de ücretsiz
    denemeydi). `ui/giftBox.ts`, `render/giftCrate.ts`, `render/giftScene.ts`, ana menüdeki düğme ve kart, görev ödülü, Belçika ve Brezilya
    kuralı ve metinlerdeki karşılıkları silindi. Eski cihaz verileri (`warsim.gorunum*`, `warsim.kutu`) okunmaz, taşınmaz (12-14 kararı).
  - **Görünüm süsleri** (`render/festive.ts`): yerleşim modelin kendi geometrisinden plan görünüşü ızgarasıyla ölçülür (`survey`;
    tür ve ayrıntı başına bir kez, 5–17 ms; ışın yoklaması yalnız gövde yanında): kanat ve kuyruk hücum/firar kenarları (nasel ve
    gövde örtüsünde zincir kesilir), dikey kuyruk (ortada ya da çift), cam ve taret dışındaki sırt, sim için kanat kökünün firar
    kenarıyla kuyruk arasındaki en uzun açık gövde (P-38 gibi kirişlide kirişler). Ampuller örnekli tek ağ (`fg` cam/duy, örnek
    başına evreli yanıp sönme `festU.festTime`), gece parıltısı `LampSet`. Oyunda oyuncunun takımındaki (çok oyunculuda odadaki
    oyuncuların) uçaklarında (`gameRenderer.ts` `dress`, `skinOf`), süslerin ağları `model.fine`'a girer (küçükken gizli), parçalanınca
    kalkar. Park eden uçaklar da görünümle (2026-12-20, kullanıcı: "skinler sadece uçaklar uçuyorken aktif olmamalı her zaman olmalı";
    `structures.ts` `placeParked`, `parkedLooks`, `festive.ts` `parkedFestive`): tür ve görünüm başına süs parçaları uçak sayısınca
    örneklenir (yakın ve orta görünüşte, `fillParkedDeco`), ampuller park grubunda tek takım (uçak başına evre kayık), karlıda kaplama
    karlı kopyasıyla; görünüm, ayar ya da odanın görünümleri değişince park yerleri yeniden kurulur. Yük (6 türden 14 süslü park
    uçağı, aşırı durum): Orta +53 bin üçgen (+%6), +18 çağrı; Düşük +17 bin, +10 çağrı. Deneme: scratchpad `park/park_bak.cjs`,
    `park_olc.cjs`. Ayarlar → Grafik → "Uçak görünümleri" (`graphics.festive`). Oyunda ampuller kaba (5 dilim), önizlemede ince. Ölçüm ve
    çekim: scratchpad `yilbasi/olc.cjs` (tür başına bulunan parçalar ve üçgen), `bak.cjs` (pencere ve görünümler), `oyun.cjs`
    (senaryoda oyuncu/düşman, ayar aç-kapa).
  Not: eski oturumdan kalan `wrangler dev`/`vite` portu tutarsa yenisi sessizce başka porta kayar; denemeden önce portları denetle.
- **Kış yayını** (kullanıcı kararı 2026-12-19): erken'deki her şey, ses yenilemesi ve Noel Baba ana oyuna; yalnız yeni hava
  savunmaları dışarıda. Kodda `EARLY &&` kış kilitleri kalktı (kar haritası, süsler, yer personeli, kış ayarları, sandbox mevsimi;
  Noel Baba'nın anahtarı `SHOP` ile). Erken'e özel kalanlar: ayrı kayıtlar, erken cüzdanı (30 anahtar, ana oyuna geçmez),
  karşılama penceresi, destekçi paketi ve tanıtım arası yok. `EARLY_FEATURES` boş: yeni erken yenilik oraya yazılır.
- **`src/net/`:** sunucuyla konuşma (`api.ts`), istemci ve sunucu ortak kuralları (`shared.ts`: ad anahtarı, ölçütler),
  skor istatistiği (`stats.ts`).
- **Çok oyunculu** (2026-12-20; önce erken erişimde, orada oda uçları yalnız 3. seviyeye (`need_tier`); ana oyuna yılbaşı güncellemesiyle
  çıkar, takımlar ve ittifak sonra):
  - Oyuncu etiketi: 6 karakter, büyük harf ve rakam (`net/social.ts` `TAG_CHARS`: karışan 0/O, 1/I/L yok). Sunucu verir: yeni hesaba
    açılışta, eskilere ilk istekte ya da zamanlı görevde. Benzersiz (`accounts.tag`, migration 0020); aynı adlı eski hesaplar kalır,
    etiketleri ayırır. Profilde büyük harfle; arama büyük/küçük ayırmaz (`normTag`, ad için `nameKey`).
  - Arkadaşlar (`ui/friends.ts`, `net/friends.ts`, tablo `friends`): adla ya da etiketle arama, istek, kabul, çıkarma, çevrimiçi
    (`accounts.seen_at`). Hesap silinince `eraseSocial`. Pencere ekranın sağında boydan boya, yandan açılan panel; arkası akar
    (bulanıklık yok, `game.ts` `coverOpen` onu saymaz: arkadaki oyun tam hızla çizilir). Ada dokununca skor tablosundaki profil
    penceresi (`player.ts` `openPeer`, `/player?tag=`; skorunu gizleyenin yalnız adı, etiketi, rozetleri). Profilde etiket yazar.
  - Arkadaşın odası (2026-12-20 kullanıcı isteği; migration 0021 `accounts.room_id/room_at`, oda sunucusu `here`: bağlanınca, 2 dk'da
    bir, ayrılınca 0; 5 dk'dan eskisi sayılmaz): satırın altında "Şu an lobide / oyunda", odanın adı ve doluluğu (`friendRooms`).
    Girebiliyorsa "Şimdi gir" (üyesi, davetli ya da arkadaşlara açık odada kurucunun arkadaşı; boş koltuk varken), oda ya da oyun
    doluysa "İzle", giremiyorsa "İzin iste": istek oda sunucusuna (`roomAsk` → `tell ask`, `Saved.asks`; oyun sürerken de), kurucu
    lobide listenin başında, oyundayken üst çubuğun altındaki satırda görür (`ui/roomAsks.ts`; İzin ver / Reddet, `{t:'answer'}`),
    izin davet yazar, isteyen (pencere açıksa) kendiliğinden girer.
  - İzleyici (2026-12-20 kullanıcı kararı: "oda doluysa sadece izleyebilsin, lobiye girebilsin ama oyuna giremesin"): girebilen
    biri oda ya da oyun doluyken gelirse üye olmaz (`roomJoin` `watch: true`, kayıt ve oda yeri tutmaz, daveti durur). Lobiye girer
    (bilet `mayEnter` ile), "İzleyenler"de görünür, hazır olamaz, ülke seçmez, başlangıç ona gitmez; oyun sürerken arkada canlı oyunu
    izler (izleme `mp/liveSnap.ts`; tarafı olmadığı için ilk tarafın gözünden), "Oyuna gir" yok. Lobide koltuk boşalırsa "Yer al" ile
    oturur (aynı `roomJoin`; sunucu `tell members` ile lobiyi yeniler). Oyun ancak bütün koltuklar dolunca başladığı için başlamış oyun
    hep doludur: başlamış oyuna yeni oyuncu girmez. En çok `ROOM_WATCHERS_MAX` (6) izleyici (yönetene her biri bir canlı kayıt; fazlası
    4006 `watch_full`). Odadaki sayısına izleyiciler girmez.
  - Odaya giriş (`RoomSettings.access`, kurulurken lobide): "Her arkadaş girebilir" (varsayılan; kurucunun arkadaşı davetsiz girer,
    `roomJoin`) ya da "Davetle girilir". Kurucunun arkadaşı olmayan hep izin ister.
  - Yalnız özel oda (`rooms`, `room_members`, `room_invites`, `room_saves`): kuran 2–5 kişi (oyuncular ve botlar en çok 5, botlar da
    yer tutar: `ROOM_SIDES_MAX`; kullanıcı kararı 2026-12-20), harita, büyüklük, bot sayısı ve
    "Oyundan ayrılanın üsleri ve yapıları korunsun"u seçer, arkadaşlarını davet eder. Takılı görünümler (`looks`) oyuna girerken odaya yazılır,
    öteki oyuncular da görür (`renderer.setTeamLooks`).
  - Oda kurmak "Oyuna başla"nın ilk sorusundan (2026-12-20 kullanıcı kararı; `mainMenu.ts` `modePickHtml`): tek oyunculu ya da
    oda kur. Sandbox ve erken erişim kapısında soru yok. Oda Yeni harekât sekmesindeki harita, büyüklük ve düşman sayısıyla kurulur.
  - Oda yerleri (`social.ts` `roomSlotsFor`): herkese 2, 2. ve 3. seviyede 3; listedeki (gizlenmemiş) her oda bir yer, kurulan da
    katılınan da. Kişisel kayıt yerlerinden ayrı. Sunucu kurarken, katılırken ve gizlenen odaya dönerken bakar (`room_slots_full`).
  - Oda kaydı herkesin kayıt listesinde (`ui/roomsList.ts`). Adını değiştirmek ve silmek yalnız kuranın (herkeste değişir); üye
    silerse yalnız kendi listesinden gider (`room_members.hidden`). Satırda şu an kaç kişi oynuyor (oyun sürerken oynayanlar, lobide
    odadakiler).
  - Lobi (`ui/lobby.ts`): solda, üst çubuğun altında yarı saydam kart, sağ kenarı yumuşakça söner; ana menünün üst çubuğu (profil,
    tam ekran, dil, arkadaşlar, görevler) kullanılır, yalnız menünün kartı ve haber sütunu gizlenir. Arkada odanın haritası (harita
    değişince yükleme ekranı yok: `game.previewMap` sessiz), oyun sürüyorsa o anki oyun. Küçük haritada başlangıç yerlerinin
    üstünde oyuncuların adları; yerleri kuranın cihazı atar ve sunucuya yollar (`{t:'sites'}`), herkes aynısını görür; oyun
    sürerken harekâtın gerçek yerleri. Dil lobide değişirse sayfa aynı lobiyle açılır (`warsim.odaDonus`). Oyun süren odaya giren
    önce lobiyi görür (kim oynuyor), "Oyuna gir" ile girer (`{t:'join'}`; kopan oturum `join=1` ile kendiliğinden). Ayarlar (oyuncu,
    bot, harita, büyüklük, giriş) yalnız "Oda kur"un açtığı lobide (`lobby.open(room, true)`, kullanıcı: kayıtlardan girilen odada
    yalnız harita ve düğme); kayıtlardan, davetten ya da arkadaş listesinden girilende yazı.
  - Ülke lobide seçilmez, oyuna girerken (kullanıcı kararı): kuran başlatınca herkesin önüne ülke kartları gelir (`PICK_MS` 30 sn),
    aynı ülkeyi birden çok kişi seçebilir; herkes seçince ya da süre dolunca oyun başlar, seçmeyene rastgele ülke (sunucu atar).
    Kuran vazgeçer ya da biri ayrılırsa lobiye dönülür. Seçim sürerken ayarlar ve hazırlar değişmez. Lobide satırlarda "Ülke
    seçilmedi".
  - Oda sunucusu: Durable Object `RoomServer` (`worker/room.ts`, bağ `ROOMS`, SQLite sınıfı). Kilit adımı (`net/roomProto.ts`):
    100 ms'de bir tur, 1×'te 6 adım. Oyuncunun işleri emir olarak gider (`sim/commands.ts` `runCommand`; `game.issue` →
    `sendCommand`), sonraki turla herkese döner, her cihazda turun başında aynı sırayla çalışır (`mp/session.ts`). Sonucu yalnız
    veren görür (`game.roomResult`); sonucu sonra gelen yerler `// çok oyunculu: sonuç sonra gelir` ile işaretli.
  - Dünya her cihazda bit bit aynı yürür: odanın tohumuyla kurulur (`mp/simHooks.ts`), emirler ve olaylar `w.run` içinde. Simülasyona
    yeni rastgelelik ya da matematik eklerken `sim/rng.ts` ve `sim/dmath.ts` kullanılır. 20 turda bir özet (`sim/stateHash.ts`);
    tutmazsa herkes (yöneten de) aynı turda yönetenin anlık kaydını yükler, dünyanın sürümü (epoch) artar.
  - Oyunu yöneten (authority, odaya ilk giren): oda kaydını 1.200 turda bir ve çıkarken yükler, anlık kaydı verir. Kopan cihaz son
    turu ve sürümüyle döner; turlar sunucuda duruyorsa (son 3.000) dünya yeniden yüklenmez (`resumed`).
  - Oyundan ayrılanın tarafı (2026-12-20, kullanıcı kararı: "oyun bitmeden oyundan çıkanları bot oynamasın"): kimse yönetmez, bot
    yok. Oda ayarı "korunsun" açıksa (`RoomSettings.shield`, varsayılan açık) taraf korumaya girer (`Team.shield`, kayıtta ve özette):
    yapıları hasar almaz (`world.ts` `damageStructure`, `explodeGround`: hangardaki uçaklar da), uçaksavarı ateş etmez, alarm kolu
    kalkmaz, tekrarlanan görevleri bekler (`standing.ts`), görevdeki kolları üsse döner; botlar (`commander.ts` `pickFoe`,
    `strikeTarget`) ve planlayıcının hedef listesi onu almaz, bilgi panelinde "korumada". Dönünce kalkar; ötekilere bildirim ve günlük
    satırı. Koruma en çok 24 saat (gerçek saat, `social.ts` `ROOM_SHIELD_MS`; kullanıcı kararı, dönmeyen oyuncu oyunun bitmesini
    engellemesin): sunucu her tura saatini koyar (`turn.at`), ayrılış anı dünyada (`Team.awayAt`, kayıtta), süre `session.ts`
    `shieldClock` ile tur başında her cihazda aynı turda dolar; oda boşken geçen süre de sayılır. Bilgi panelinde kalan süre. Oyunda
    olmayanın tekrarlanan görevleri koruma kalksa da bekler. Ayrılanı bot yöneten eski oda kayıtlarında o botlar yüklenince kalkar
    (`session.ts` `attach`).
  - Lobide canlı izleme (2026-12-20, `mp/liveSnap.ts`, `{t:'watch'}`): oda kaydı havadaki kolları, mermileri ve pilot beyinlerini
    saklamadığı için yöneten cihaz sessizce kayıpsız canlı kayıt yollar (dünyası yerinde kalır, kimse beklemez); izleyici kaydın
    turundan sonraki turlarla oynayanlarla bit bit aynı yürür, "Oyuna gir" aynı dünyayla sürer (`joined`, yükleme yok). Oyunda kimse
    yoksa oda kaydı donuk görünür. Dünyaya yeni bir sınıf eklenirse `liveSnap.ts` `CLASSES` listesinin sonuna yazılır (yoksa izleme
    kurulmaz; oyun etkilenmez). Denemeler scratchpad `izle/` (`izle_tel.cjs`, `canli_ikiz.ts`).
  - Hız odanın: yalnız kuran değiştirir (kuran oyunda değilse yöneten). Menü ve pencereler oyunu durdurmaz; duraklatma menüsünde
    oyuncular ve "Odadan çık"; üstte bağlantı satırı (`ui/roomBar.ts`).
  - Çok oyunculuda kapalı: Noel Baba, tanıtım arası, otomatik 2×, kişisel ve otomatik kayıt, öğretici, ülke değişimi.
  - Skor (2026-12-20, kullanıcı: "çok oyunculuda skor sayılmalı"): oyunda tarafı olan her oyuncu kendi tarafını bildirir (`game.ts`
    kare döngüsü, `leaveRoom`'da hemen); harekât satırı `oda:<oda kimliği>`, aynı odaya her dönüşte aynı satır sürer. İzleyen ve
    lobideki bildirmez.
    Kar yağar.
  - Yerel deneme: `npm run serve` (wrangler dev Durable Object'i de çalıştırır), migration 0020 ve 0021 yerelde. Denemeler scratchpad
    `cok/`: `sunucu2_dene.mjs` (sunucu, 105), `oyun2_tel.cjs` (iki tarayıcı, tam oyun), `lobi2_tel.cjs` (yeni lobi akışı, 62),
    `giris_tel.cjs` (üç tarayıcı: Şimdi gir, izin, profil etiketi, kayıttan oda; 24), `izleyici_dene.mjs` (sunucu: 5 taraf, izleyici,
    oyun içi izin; 40), `izleyici_tel.cjs` (üç tarayıcı: dolu odayı izleme, Yer al, oyun içi istek satırı), `sunucu_izle2.mjs` (canlı
    izleme, 35), `arkadas_tel.cjs`; `API`/`WEB` ortam değişkeniyle başka sunucuya.
  - Engelle ve Bildir (2026-12-24, Google Play kullanıcı içeriği kuralı; migration 0023 `blocks`): arkadaş satırındaki "⋯" ve oyuncu profilinin
    altı, ortak düğmeler `ui/playerActs.ts`. Engellemek arkadaşlığı, istekleri ve davetleri siler; engellenen aramada bulamaz, istek
    gönderemez ("böyle etiket yok" yanıtı), kurucunun odasından izin isteği sessizce yutulur; haber verilmez. Ortak odadan çıkarmaz.
    Bildirim (ad, rahatsız etme, hile) yöneticiye e-posta (`worker/reportMail.ts`), veritabanına yazılmaz; günde 5, aynı oyuncu bir kez.
  - Yasal metinler etiket, arkadaş, oda, engelleme ve bildirimi anlatır (`LEGAL_VERSION` 2026-12-24); bunlar değişirse güncelle.
    Davranış kuralı (rahatsız etme ve hile yasak) hesap açma onayında (`loginBox.ts` `consentBoxes`) ve arkadaş penceresinin sonunda.
  - Odalar sürüme göre ayrı (2026-12-21, migration 0022 `rooms.edition`: 'erken' ya da 'ana', varsayılan 'erken': o güne dek açılan
    odaların hepsi erken'de): iki Worker'ın (`wrangler.jsonc`, `wrangler.erken.jsonc`, ikisinde de `ROOMS` bağı) Durable Object'leri
    ayrı ama `rooms` tablosu ortak. Her sunucu yalnız kendi sürümünün odasını açar (`roomById`: katılma, bilet, kayıt, davet), listeler,
    oda yerine sayar (`roomSlotsFull`), davetlerde ve arkadaşın "şu an odada" satırında gösterir (`friendRooms`; öteki sürümdeki
    arkadaş yalnız çevrimiçi görünür). Arkadaşlar ve etiket hesabındır, iki sürümde ortak. Hesap silinince bütün sürümlerdeki odaları gider.
- **`worker/` + `migrations/`: sunucu (Cloudflare Worker + D1).** Oyunun dosyalarını Cloudflare sunar, worker yalnız
  `/api/*`'ye ve olmayan adreslere bakar (404 durum koduyla `public/404.html`). Yapılandırma `wrangler.jsonc`.
  - Bedava planda istek başına ~10 ms işlemci süresi var. Bu yüzden şifre tarayıcıda PBKDF2 ile uzatılır, sunucu
    yalnız tuzlu SHA-256 yapar.
  - Ad anahtarında I, İ, ı ve i aynı sayılır (`nameKey`); istemci ve sunucu aynı işlevi kullanır.
  - Hesap açmak için e-posta (her sağlayıcı; `shared.ts` `validEmail`) ve Gizlilik/KVKK onayı zorunlu. Yenilik e-postası
    izni ayrı ve isteğe bağlı: yalnız `news_opt = 1` olanlara, hesabın dilinde (`accounts.lang`) gider. Toplu gönderimde her
    e-postada çıkma bağlantısı olmalı. Dil oyun açılınca eşitlenir (`persist.ts` `syncLang`). Adres yalnız sahibinin
    profilinde döner. Bir adresle tek hesap (`emailKey`: Gmail noktaları
    ve "+etiket" yok sayılır); çakışma kod doğrulanınca söylenir, kayıtlı adresler sızmasın. Eski adresin (vercel.app)
    paketi e-posta sormadığı için o kaynak muaftır.
  - Adres 6 haneli kodla doğrulanmadan kaydedilmez. Kod warsimbox@gmail.com'dan Gmail SMTP ile gider (`worker/mail.ts`,
    içerik `worker/codeMail.ts`; Google uygulama şifresi yalnız Cloudflare sırrı `MAIL_PASSWORD`, repoya girmez). Sınırlar `worker/index.ts`
    `LIMIT_*`: başkasının kutusuna yağdırılmasın, Gmail'in günlük sınırı (~500) aşılmasın.
  - Haber e-postası: her yeni haber kendiliğinden e-postayla gider (2026-11-10 kararı). `worker/newsMail.ts`
    `latestNewsMail` haberlerin en üstündekinden (`src/ui/newsData.ts` `NEWS_TR[0]`, İngilizcesi `newsEn.ts`) e-postayı
    kurar: başlık, özet, bölümlerin ilk maddeleri, kapak (İngilizcesi varsa İngilizce hesaplara). Push edilince zamanlı görev
    dakikada bir, izin vermiş tek hesaba gönderir; haberin günü sonuna kadar izin verenler alır, bir hafta sürer. Kime
    gittiği `news_seen`'de `mail:<haber>`. Çıkma `/api/news/unsubscribe`. Gitmemesi gereken haberde `noMail: true`.
    `newsData.ts` ve `newsEn.ts` sunucu da okuduğu için DOM'a, Vite'e ya da oyun koduna bağlanmamalı.
  - Teşekkür (6 saat): toplam oynama 6 saati geçen hesaba aynı zamanlı görev bir kez teşekkür e-postası atar
    (`worker/thanksMail.ts`, işaret `mail:tesekkur-6s`). Yalnız `news_opt = 1` olanlara: izinsiz ticari ileti yasal risk,
    kullanıcıyla böyle kararlaştırıldı. Oyunun içinde ise herkese (misafir dahil) bir kez teşekkür penceresi açılır
    (`ui/thanks.ts`; hesapta `news_seen` `tesekkur-6s`, misafirde `warsim.tesekkur`; misafir süresi `warsim.oynama`).
  - Yerel deneme: `node tools/mail-dev.mjs` (sahte SMTP; kodlar http://localhost:2526), `.dev.vars` ayarları dosyasında.
  - E-postası olmayan eski hesaba oyun her açılışta ve her girişte sorulur (`loginBox.ts` `askEmail`, `persist.ts`
    `shouldAskEmail`), adres bağlanana kadar; ertelenmez (2026-11-10 kararı). Pencere "Şimdi değil" ile kapatılabilir,
    sonraki girişte yine açılır. Adres Profil'den de eklenir; yenilik izni de oradan açılıp kapanır.
  - Yeni migration canlı veritabanına push'tan önce uygulanır (`wrangler d1 migrations apply warsimbox --remote`);
    Workers Builds'in bunu yaptığını varsayma. Yalnız eklemeli değişiklik: eski worker yeni tabloyla çalışabilsin.
  - Ziyaret ölçümü yok (2026-12-16, kullanıcı kararı): Cloudflare Web Analytics sayfalara kendi betiğini ekliyordu, gizlilik metni ise
    analitik araç kullanılmadığını söylüyor. `no-transform` başlıklı HTML'e betik eklenmez: oyunun ve sitenin sayfaları
    `public/_headers`'ta, sunucunun kendi sayfaları `worker/index.ts` `htmlPage`'de. Bu başlık sayfanın sıkıştırılmasını da kapatır; bu yüzden
    yalnız HTML'e verilir (stil, betik ve görseller eskisi gibi). Yeni bir sayfa klasörü eklenince `_headers`'a da yazılır. Denetim
    tarayıcı kimliğiyle ve `Accept: text/html` ile yapılır (yoksa Cloudflare betiği hiç eklemez, yanlış "temiz" görünür):
    `curl -s -A "Mozilla/5.0 … Chrome/140.0.0.0 Safari/537.36" -H "Accept: text/html" <adres> | grep -c cloudflareinsights` → 0.
  - Skorlar: harekâtın en yüksek değerlerine göre artış, akla yatkınlık sınırlarıyla kırpılır. Tüm zamanlar ve ISO hafta.
    Oyuncu Profil'den tabloda görünmemeyi seçebilir (`accounts.score_public`, varsayılan açık): gizli hesap tabloya ve sıra
    sayımına girmez, oyuncu profili de açılmaz; skoru yine işlenir.
  - Şifresini ve kurtarma kodunu unutan oyuncu ve yazılı silme başvurusu: `tools/admin.mjs` (önce kimlik sorusu sor; bkz.
    dosyanın başı). Oyuncu hesabını Profil'den şifresiyle kendi siler. Hesaba bağlı yeni tablo eklenirse
    `worker/index.ts` `eraseAccount`'a da ekle; yasal metinler hesabın bütün verisinin silindiğini söylüyor.
- **`src/game.ts`:** Denetleyici (kipler, seçim, kayıt, kare döngüsü). Giriş noktası `src/main.ts`.
  - Android geri tuşu (2026-11-19, Play'deki TWA ve telefon tarayıcısı; `bindBackButton`): geçmişe nöbetçi kayıt (`history.state.wsb`)
    konur, geri tuşu popstate verir: Esc gibi en üstteki pencere kapanır (`onBack`, oyunda `escapeInPlay`), oyunda boştaysa
    duraklatma açılır; geri tuşu oyundan çıkmaz. Ana menüde boşta ilk basış uyarır, ikinci basış çıkar. Chrome dokunuşsuz eklenen
    geçmiş kaydını geri tuşunda atlar: nöbetçi ilk dokunuşta ya da tuşta konur. Sayfadan ayrılan her şey (yeniden yükleme, aynı
    sekmede bağlantı) `game.leavePage` ile gider: önce nöbetçi geri alınır, yoksa dönüşte geri tuşu oyunu yeniden yükler. Yeni
    açılır pencere eklenince `onBack`'e de ekle. Deneme: scratchpad `geri.cjs`.
- **İnternetsiz oyun** (2026-11-19):
  - Service worker derlemede üretilir (`tools/sw/vite.ts` → `dist/sw.js`; `main.ts` yalnız derlenmiş sürümde, sahne kurulduktan
    sonra kaydeder; `public/_headers` `no-cache`). Önbelleğe oyunun sayfası, `assets`, `sounds`, `uretim`, `ogretici`, `acilis` ve
    kökteki simgeler girer (~19 MB); ansiklopedi, haber görselleri, yasal sayfalar ve `/api` girmez. Oyunun sayfası önce ağdan
    (4 sn), öbürleri önce önbellekten. Oyunun çalışması için yeni bir klasör gerekirse `DIRS`'e ekle.
  - Güncelleme yalnız değişen dosyaları indirir (2026-12-31): tek önbellek `warsimbox-dosya`, anahtar adres ve içeriğin özeti
    (`<adres>?h=<özet>`), sürümün listesi `__liste/<sürüm>`. Kurulumda yalnız sayfa ve kod iner; sesler ve görseller oyun hazır olunca
    sayfanın `fill` iletisiyle arkada (veri tasarrufu açıksa kullanıldıkça). Son iki sürüm kalır. Eskiden her sürüm 900 dosyayı (15 MB)
    baştan indiriyordu; şimdi yalnız kod değişince ~1,3 MB (sıkıştırılmış). Deneme: scratchpad `sw_dene.cjs` (eski ve yeni derleme).
  - Önbellekteki klasörlerde oyunun okuduğu sürümsüz bir liste dosyası (ses listesi `sounds/manifest.json` gibi) sürüm sorgusuyla
    istenir (`sound.ts` `?v=`, `vite.config.ts` `__SOUNDS_REV__`: listenin özeti). Güncellemeden sonraki ilk açılışta sayfayı hâlâ
    eski worker yönetir ve önbellekten eski listeyi verir: 2026-12-18'de erken'de mağazanın yeni sesleri o oturum boyunca hiç
    çalmadı. İnternetsizken worker sorgulu adresi önbellekteki sorgusuz kayıtla karşılar. Deneme: scratchpad `magaza_dene/ses_sw.cjs`
    (önbelleğe eski liste konur), `ses_offline.cjs`.
  - Skor bildirimi gönderilemezse cihazda, hesaba bağlı bekler (`net/statsOutbox.ts`, `warsim.stats.outbox.v1`): aynı harekâtın
    bildirimleri birleşir, oyun açılınca, `online` olayında ve sonraki bildirimden önce sırayla gider. O zamana dek tabloya
    girmez; Profil "henüz gönderilmedi" satırıyla gösterir. Sunucu (`reportStats`) oynama süresini son bildirimden bu yana geçen
    süreyle kırpar: birikmiş süre kırpılabilir.
  - Profilin son hâli cihazda saklanır (`persist.ts` `PROFILE_KEY`, e-postasız); internetsizken o gösterilir. Skorlar sekmesi
    internetsizken tablo yerine bilgi yazısı gösterir. Kayıtlar zaten önce IndexedDB'ye yazılır, bağlantı gelince yüklenir.
  - Deneme: scratchpad `internetsiz.cjs` (sunucu kapatılarak; `W`/`H` ile ekran boyu).
- **Android (Google Play, TWA)** (2026-11-19): paket `com.warsimbox.app`, siteyi tam ekran açan kabuk; oyunun kendisi sitedir,
  site güncellenince uygulama da güncellenir. Paket repoda değil: `C:\Users\Helss_0\warsimbox-android` (Bubblewrap core,
  JDK 17, Android SDK; üretim `tools/uret.cjs <versionCode> <versionName>`, çıktı `cikti/`). Yükleme anahtarı `anahtar/`
  (şifresi `sifre.txt`; ekrana, repoya ve günlüğe yazma). Site, `public/.well-known/assetlinks.json` ile uygulamayı tanır:
  yükleme anahtarının ve Play'in uygulama imzalama anahtarının SHA-256'sı orada olmalı, yoksa uygulama adres çubuğuyla açılır.
  Yeni paket yalnız kabuk ayarı (ad, simge, renk, yön) değişince gerekir; `versionCode` her yüklemede artar.
  - 2026-12-04: iç testte sürüm 3 (1.0.2). Başlangıç adresi `/?kaynak=play` (`platform.ts` bundan da tanır). `uret.cjs`'te
    `enableSiteSettingsShortcut: true` kalmalı: androidbrowserhelper 2.7 her açılışta o etkinliği açıp kapatıyor, `false` iken
    etkinlik pakete girmiyor ve uygulama açılışta çöküyordu (sürüm 2). assetlinks'te Play'in imza anahtarı da var (Play'den kurulan
    paketten `apksigner verify --print-certs` ile okundu). Telefon USB'yle bağlıysa hata kaydı `android_sdk/platform-tools/adb logcat`.
    Play uygulamasında satın almaya götüren her şey gizli; erken erişim satırı yalnız 3. seviyeye görünür (`mainMenu.ts`).
- **Masaüstü uygulaması (Windows launcher)** (2026-12-22, `launcher/`; kendi `package.json`'u: orada `npm install`, `npm run dist`):
  Electron. İki pencere: launcher (haberler, ayarlar, hesap, indirme, "Oyna"; arayüzü `launcher/ui/`, sitenin adresinde `/__launcher/`
  altında açılır, oyunla aynı yerel depoyu okur: dil, hesap adı, grafik kalitesi) ve oyun (sitenin kendisi, dosyaları diskten).
  - Site derlemesi `dist/launcher/`'a dosya listesini (`manifest.json`: yol, bayt, özet), son altı haberi ve launcher sürümünü yazar
    (`tools/launcher/vite.ts`). Launcher oyunu listeyle `%LOCALAPPDATA%\WarSimBox\oyun`'a indirir, sonra yalnız
    değişeni (`lib/oyun.cjs`; `index.html` en son); oyun inmiş sürümle bağlantısız da açılır. Liste sitede yoksa oyun ağdan açılır.
  - Güncelleme denetimi (2026-12-22, `main.cjs` `check`, `recheckIfIdle`): açılışta, oyundan launcher'a dönünce ve launcher boşta açık
    dururken (pencereye dönülünce ya da görünürken dakikada bir bakar) son denetimden 10 dk geçtiyse (`RECHECK_MS`, denemede
    `WSB_RECHECK_MS`). Bu sonuncusu sessiz: yeni sürüm yoksa ekran değişmez, Oyna kapanmaz; varsa kendiliğinden iner. Oyun açıkken,
    inerken ya da durdurulmuşken bakmaz. Launcher 1.0.1'den beri. Deneme: scratchpad `launcher_dene/yeniden.cjs` (yerel sunucu denemenin
    ortasında yeni sürüm yayımlar).
  - Hatalı güncellemeyi yeniden deneme (Launcher 1.0.2, `main.cjs` `scheduleRetry`): güncelleme inemeyen dosyayla biterse (çoğunlukla
    yayının Cloudflare'e yayılırken yakalanması) 20, 40 ve 60 sn sonra kendiliğinden yeniden dener (`RETRY_MS`, denemede `WSB_RETRY_MS`);
    beklerken ekranda "birazdan yeniden denenecek" (`state.retrying`), önceki sürüm varsa Oyna açık. Oyna, Doğrula ve başarılı denetim
    bekleyen denemeyi iptal eder; elle "Yeniden dene" ya da başarı sayacı sıfırlar. Deneme: scratchpad `launcher_dene/tekrar.cjs`.
  - İndirme (2026-12-22, kullanıcı isteği): 16 dosya aynı anda, büyükler önce. Launcher'da hız, inen/toplam MB ve kalan süre; büyük
    düğme indirirken "Durdur", durunca "Devam et". Ayarlarda hız sınırı (Sınırsız, 10, 5, 2, 1 MB/sn; `ayar.json` `speedLimit`,
    indirme sürerken de değişir): jeton kovası, veri 64 KB dilimlerle sınırın hızında sayılır (ağ başta yalnız tampon kadar önden
    alır), gösterilen hız sınırla aynı. Cloudflare dosyanın parçasını vermiyor (Range'e bütün dosya döner): durdurunca inmekte olan
    dosyalar atılır, devam edince baştan iner; durmuş ilerleme yalnız tamamlananları sayar. Deneme: scratchpad `launcher_dene/dene5.cjs`
    (sınır iki pencerede ölçülür, durdur, hızlı durdur–devam, bitiş).
  - Sitenin adresine giden her istek `protocol.handle` ile karşılanır (`main.cjs`): inmiş dosya diskten; `/api`, haber videoları,
    ansiklopedi ağdan; oda bağlantısı (WebSocket) doğrudan; `sw.js` 404 (service worker yok).
  - Oyun masaüstünü `window.wsbDesktop`'tan tanır (`platform.ts` `DESKTOP`): tam ekran pencerenin kendisi (F11, Alt+Enter;
    `fullscreen.ts`), oyuna girerken kendiliğinden tam ekran olmaz, ana menüde "Çık". Kaydedilmemiş ilerlemede pencere kapanmadan sorulur.
  - Ekran kartı: `force_high_performance_gpu`, `ignore-gpu-blocklist`, örtülen pencere yavaşlatılmaz.
  - İmzasız NSIS kurulumu (~114 MB, kullanıcı başına, yönetici izni istemez): Windows ilk açılışta SmartScreen uyarısı gösterir.
    Microsoft Store (MSIX'i Microsoft imzalar) hesap açılınca. Kaldırınca indirilen oyun dosyaları silinir, profil kalır
    (`build/installer.nsh`; launcher güncellenirken silinmez).
  - Simge `build/icon.ico` elle üretilir: 16–128 px BMP, 256 px PNG. electron-builder'ın PNG'den ürettiği simgeyi (hepsi PNG) Windows
    programdan okuyamıyordu: kurulum dosyası, kısayol ve görev çubuğu düz program simgesiyle görünüyordu. 2026-12-22'den beri yılbaşı
    logosu (şapkalı; `build/icon.*`, `ui/simge.png`, `ui/logo.png`); yılbaşından sonra şapkasız logoya dönülür.
  - Deneme: `WSB_URL` (yerel sunucu, ör. `npx vite preview --port 5331`), `WSB_DATA` (geçici veri klasörü); scratchpad
    `launcher_dene/dene*.cjs` (Playwright `_electron`). Paketlenmişi `launcher/dist/win-unpacked/WarSimBox.exe` ile dene.
  - Erken erişim sürümü (`npm run dist:erken`, `dist-erken.cjs`): "WarSimBox Erken" erken.warsimbox.com'a bağlanır (`main.cjs` `EDITION`),
    ayrı kimlikle ana sürümün yanına kurulur, verisi `%LOCALAPPDATA%\WarSimBox Erken`; launcher'da logonun yanında "Erken erişim". Site listesi iki
    derlemede de üretilir (`dist/launcher/`, `dist-erken/launcher/`).
  - Launcher'ın yeni sürümü: `launcher/package.json` sürümünü artır; site yayınlanınca eski launcher uyarır (`surum.json`; indirme
    adresi `tools/launcher/vite.ts` `DOWNLOAD_URL`: sürümün `/indir/` sayfası). Yeni kurulumu aşağıdaki gibi yükle.
  - İndirme sayfası (2026-12-22, `public/indir/`, adres `/indir/`; iki dilli, kendi içinde, oyun paketine girmez): ansiklopedinin çelik
    görünümü (baklavalı sac üst çubuk, oyunun açılış görsellerinden biri, perçinli metal satırlar). Paket başına bir satır (Windows,
    Linux .deb, Linux AppImage); seçili satır soldan aydınlanır, kurulum adımları onunki olur, yeşil dolgu yalnız tanınan sistemde
    (Windows'ta Windows, Linux'ta .deb). Windows adımları Edge'in "yaygın olarak indirilmiyor" uyarısını ve SmartScreen'i anlatır;
    SmartScreen'in iki penceresi görselli (`smartscreen-*.png`: kullanıcının Türkçe ekran görüntüleri, İngilizcesi yazılar yeniden
    yazılarak, tıklanacak yer işaretli; erken sitede `-erken` dosya adlı olanı). Üretim `tools/launcher/smartscreen/uret.cjs`
    (Windows'ta, Segoe UI ile); görselde kurulum dosyasının adı ve sürümü var: launcher sürümü değişince yeniden üret.
    Adımların altında "Windows neden uyarıyor?" notu (`#neden`, 2. adımdan bağlantı): imzasız ve az indirilmiş program tanınmadığı için
    riskli sayılır, dosyada sorun bulunduğu anlamına gelmez; imzalanana dek her yeni sürümde çıkabilir. İmza ya da Store gelince güncelle.
    Telefonda ve tablette paket yok, yerine not (tarayıcı kimliği, kendini Mac diye tanıtan iPad, `userAgentData.mobile`); sunucu
    da telefondan gelen indirme isteğini sayfaya döndürür (`worker/index.ts` `installer`, `MOBILE_UA`). Mac'te not: uygulama yok,
    oyun tarayıcıda. Ana menüde "İndir" yalnız tarayıcıda (Play uygulamasında ve masaüstü uygulamasında yok; dokunmatik asıl
    işaretçide gizli: `style.css` `.mm-dl`). Deneme: scratchpad `launcher_dene/sayfa/dene2.cjs`.
  - Paketler Workers KV'de (bağ `INDIR`, ad alanı `warsimbox-indir`; R2 hesapta açık değil, sitenin dosya sınırı 25 MiB): 24 MiB'lık
    parçalar; Windows kurulumunun bilgisi `<erken|ana>/son`, Linux'unkiler `<erken|ana>-deb/son`, `<erken|ana>-appimage/son`.
    `/indir/dosya` (Windows), `/indir/dosya/deb`, `/indir/dosya/appimage` parçaları sırayla tek dosya olarak akıtır
    (`FixedLengthStream`), `/indir/bilgi` hepsinin sürümünü ve boyunu verir; paket yoksa satırı "Hazırlanıyor". Yükleme:
    `node tools/launcher/yukle.mjs <paket> <erken|ana>` (tür uzantıdan; eski parçaları siler; `--local` yerel `wrangler dev` için).
    Yeni launcher sürümünde bütün paketleri yeniden yükle. Ana sürümün paketleri ana dala alınınca yüklenir.
  - Linux paketleri (AppImage ve deb; paket adı `warsimbox`, erken `warsimbox-erken`, ana sürümle yan yana kurulur) yalnız Linux'ta
    üretilir (AppImage için mksquashfs, deb için fpm): GitHub Actions `.github/workflows/masaustu-linux.yml`, `erken` ya da `main`
    dalına `launcher/` değişikliği gidince. İş paketleri üretir, dener (`launcher/test/linux-dene.cjs`, xvfb: deb Ubuntu 24.04'teki
    gibi kısıtlı kullanıcı ad alanıyla kurulup açılır, AppImage kısıtlı ve kısıtsız; oyun dosyaları canlı siteden iner, Oyna ile
    oyun penceresi açılır) ve sonucu ön sürüm (prerelease) olarak yayımlar: paketler, SHA256SUMS, SONUC.txt, ekran görüntüleri; eski
    ön sürümleri siler. Depo herkese açık: dosyalar `https://github.com/Halilgk0/warsim/releases/download/<etiket>/<dosya>` adresinden
    oturumsuz iner (etiket `masaustu-linux-<erken|ana>-<sürüm>-<commit'in ilk 7 hanesi>`). SONUC.txt "TAMAM" demeden KV'ye yükleme.
- **Açılış ve harita yükleme:**
  - `main.ts` önce yükleme ekranını çizdirir. Arka görsel her açılışta değişir (`public/acilis/1-8.webp`, 2400×1350,
    art arda aynısı gelmez, `warsim.acilis`); seçimi `index.html` başındaki betik yapar, `404.html` de aynı listeden seçer.
    Yeni görsel eklenince iki listeye de yaz. Görseller (2026-12-07) kayıt kipinin `yk_*` sahnelerinden (`src/rec/acilisTakes.ts`,
    yerelde; Yüksek kalite, Blender dokulu): kamera uçağa bağlı, biraz altında; yatay 3200×1800 çizilip küçültülür. Uçak kadrajın
    üst yarısında, ortadan yana kayık kalmalı (ortada yükleme kartı durur; görsel `object-position: center 40%`, 780×300'de de
    uçak kartın üstünde görünsün). `yukleme.jpg` yedek ve teşekkür e-postasının görseli, sıraya girmez.
  - Yükleme kartı ana menü gibi koyu (2026-12-07; stil yalnız `index.html` başındaki `#loading` kurallarında, stil dosyası inmeden
    çizilir; `style.css`'te kural yok). Alt satır "Hava savaşı strateji oyunu" (dönem adı yazılmaz). Hata iletisinde ilerleme
    çubuğu gizlenir (`main.ts` `fail`, `span.err`).
  - **Önce menü** (2026-12-31, telefon; `game.ts` `start`, `buildScene`, `ready`): ana menü 3B sahneyi beklemeden açılır, arkasında
    açılış resmi durur (`showFlat`). Harita işçilerde üretilirken (cihazda saklıysa okunurken) oyuncu menüyü kullanır; harita gelince
    sahne arkada dilim dilim kurulup derlenir (`warm.ts`) ve resmin yerinde belirir. Bu sırada harekât başlatılır ya da kayıt açılırsa
    iş sıraya girer (`waiting`, `withMap`), yükleme ekranı açılır, menünün sahnesi atlanır.
    - `game.renderer` sahne kurulmadan okunursa hata verir. Sahne isteyen iş `withMap` ile gelir; sahneden önce de çağrılabilecek geri
      çağrı `this.scene?.` kullanır ve değeri saklar (oda görünümleri `setRoomLooks`: lobi sahneden önce açılabilir, 2026-12-31'de sayfa
      yenilenince lobi hata veriyordu). Deneme betikleri `game.ready`'yi bekler; yükleme ekranının kalkması artık sahne demek değil.
    - Harita deposu (`mapWorker.ts`; IndexedDB `warsim-harita`, ipucu `warsim.harita`): üretilen harita cihazda saklanır (en çok 2
      harita, ~34 MB), sonraki açılışta dilim dilim okunur. Sürümü işçinin dosya adıdır: üretimin kodu değişince eski harita okunmaz.
      Özeti tutmayan ya da eksik dilimde baştan üretilir. Süren yükleme bırakılabilir (menüde başka harita seçilince).
    - Uçakların türetilen başarımı derlemede hesaplanıp pakete tablo olarak girer (`derived.ts`, `tools/turetim/vite.ts`; geliştirmede ve
      Node'da tablo boş, `derive` kendisi hesaplar). `derive`'a yeni bir sonuç alanı eklenince `derived.ts` `KEYS`'e de yazılır. İrtifa
      eğrileri istenince kurulur (`specs.ts` `perfCurve`; art yakıcılı uçakta kuru eğri `perfDry` de; menü açıldıktan sonra `readyCurves`).
    - Üretilen dokuların pikselleri iki işçide (`pixels.ts`, `pixelWorker.ts`, `pixelLoad.ts`; işçi yoksa aynı işlev o an çalışır).
      `pixels.ts` ve işçilerin okuduğu modüller three.js ve DOM istemez (sayı yardımcıları `core/pure.ts`). Zemin dokularının süzmesi
      `anisoTexture` ile (Ultra ayarı).
    - Menüdeki harita resimleri hazır dosya: `node tools/uretim/harita.mjs` → `src/ui/harita` (`--denetle` kaynakla karşılaştırır).
      Arazi üretimi ya da `ui/mapColors.ts` değişince yeniden üretilir.
    - three.js ayrı pakette (`vite.config.ts` `manualChunks`): oyun güncellenince oyuncu onu yeniden indirmez.
    - Bellek: arazinin düzenlenmemiş ikinci kopyası tutulmaz; her düzleştirme kendi yerinin eski yüksekliklerini saklar, geri alma sondan
      başa yapılır (`terrain.ts` `edited`, `undoEdits`). Belleği 2 GB'a kadar olan cihazda harita dört işçide üretilir.
    - Telefon benzetiminde (işlemci 4× yavaş, 20 Mbit/sn; canlı sürümle aynı koşuda): ana menü ilk
      açılışta 10,1 → 1,5 sn, sonraki açılışlarda 5,1 → 0,8 sn; sahne 10,2 → 7,8 ve 5,1 → 2,3 sn; açılıştaki en uzun donma 2,3 → 0,4 sn;
      oyunda sayfanın belleği ~300 → ~265 MB; oyundaki kare süresi aynı. Ölçüm scratchpad `tel31/son_olc.cjs`, `tel31/bellek.cjs`,
      akış denemesi `tel31/akis.cjs`, `akis3.cjs`.
    - Bilinen kalan: yapı malzemesinin (`arch`) derlenmesi Windows'ta (D3D11) saniyeler sürer; oyuncu menüde birkaç saniye durursa arkada
      biter. Neden: `fwidth` desenlerin `if` dallarının içinde, derleyici bütün dalları düzleştiriyor.
  - Arazi ve arazi örtüsü işçilerde paralel üretilir (`render/mapLoad.ts`, `render/mapWorker.ts`). Saf hesaplar
    `sim/terrainGen.ts` ve `render/landcoverGen.ts`'tedir; tek seferlik yol da aynı işlevleri kullanır, sonuç bit bit
    aynıdır (eski kayıtlar).
  - Oyun içinde harita değişimi (`withMap`) de işçilerle yapılır; bu sırada kare döngüsü bekler.
  - Hazırlık (2026-11-21, `game.ts` `warmUp`, `GameRenderer.warm`): açılışta, harekât başında, kayıt açılırken ve menüde harita
    değişince yükleme ekranı açık kalır; sahne bir kez çizilmeden eşlenir, gölgelendiriciler `compileAsync` ile arka planda
    derlenir (KHR_parallel_shader_compile), sonra ekran kalkar. İlk kare derlemeyi beklemez.
    - Oyunun içinde de ilk kullanımda donma olmasın (2026-12-25; boş gölgelendirici önbelleğinde ölçülür: her yeni sürümden sonra
      oyuncunun önbelleği boştur). Yapı malzemesinin (`arch`, ~107 kB) bir sürümü Windows'ta tek başına 5–15 sn derlenir; sahnede
      olmayan her sürüm ilk çizildiği karede oyunu o kadar dondurur. Kurallar: (1) sonradan kurulacak her malzemenin boş ağı
      sahnede bekler (`warm.ts` `warmMesh`); (2) yapı malzemesinin yeni sürümü çıkarılmaz (örnekli çizim, yeni `#define` ayrı sürümdür;
      dönme dolabın kabinleri bu yüzden sekiz ayrı ağ); (3) gölgeli sürümler, derleme sürerken kurulanlar için yeniden taranır ve
      hepsi hazır olmadan gölge açılmaz (`prepareShadows`); (4) oyun akarken kalite değişince yeni kar ayrıntısı önce arka planda
      derlenir, sonra geçilir (`prepareSnow`, `snow.ts` `compileSnowQ`); (5) art yakıcı, lüle, füze ve buhar gölgelendiricileri ilk hızlı jet
      görülünce hazırlanır (`prepareJets`). Yeni oyuncuda üsse ilk yaklaşma 12–35 sn → 0,2–0,4 sn (yüklü bilgisayarda).
      Ölçüm `tools/denetim/gec_derlenen.cjs`: kareyi bekleten WebGL çağrıları, programı ve kullanan ağ.
  - Yapı açıklıkları yalnız değişen yerin çevresinde okunur (`landcover.ts` `clearingsIn`; boyacı `groundPaint.ts`, çöl
    `desertGround.ts` `reclear`): yollar 20 m'de bir açıklık sayıldığı için tam liste yüzlerce kayıt; eskiden arazi parçası başına
    renk hesabı yeni görünen her parçada telefonda yarım saniyeyi aşan takılma yapıyordu.
  - Ölçüm (telefon benzetimi, işlemci 4× yavaş): scratchpad `acilis_olc.cjs` (menü süresi, uzun görevler, harekâtın ilk 30 sn'si;
    canlı siteyle aynı koşuda), `acilis_prof.cjs` (işlemci profili, 150 ms üstü dilimlerin işlevleri). 2026-11-21: ilk açılış 14,7 →
    8,6 sn (en uzun donma 10 → 1,7 sn), harekât kurulumu 7,7 → 2,6 sn, ilk 30 sn'deki 600–850 ms'lik 15 takılma gitti.
  - Başsız simülasyonda (Node) ilk harita `terrain.ts` yüklenirken eski yolla üretilir.
  - Kayıt kipi ve görsel denetim haritayı önceden yüklemez: `GameRenderer` kurulurken yüklü harita yoksa ilk haritayı
    300 km'de yükler (eski çekimler aynı kalır).
- **`src/yasal/`:** Gizlilik Politikası (`/gizlilik/`, `/en/privacy/`) ve KVKK Aydınlatma Metni (`/kvkk/`, `/en/kvkk/`).
  Metin `metin.ts`'te; sayfaları ansiklopedinin çerçevesiyle `ansiklopedi/sayfalar.ts` üretir, oyun paketine girmez.
  Metinler oyunun gerçekten yaptığını anlatır: toplanan veri ya da hizmet sağlayıcı (analitik, e-posta servisi…) değişirse
  metni ve `shared.ts` `LEGAL_VERSION`'ı güncelle.
  - Hesap silme sayfası (`/hesap-silme/`, `/en/account-deletion/`; Google Play'in istediği herkese açık adres): adımlar, silinen
    ve kalan veriler. Kabul edilen metin değildir (`LEGAL_VERSION` değişmez); silme akışı ya da `eraseAccount` değişirse güncelle.
    Profil'deki silme formu bağlanır.
  - Destekçi Paketi Koşulları (`/destekci-paketi-kosullari/`, `/en/supporter-pack-terms/`; 2026-11-21, avukat onaylı): satıcı
    Polar, ne alındığı, teslim, iade (7 gün ve ödemeden sonra 2,5 saatten az oynama). Destekçi paketi penceresi ve Polar'daki
    ürün açıklaması bağlanır. Gizlilik, KVKK ve hesap silme metinleri aynı gün Polar'ı, sipariş kayıtlarını ve 3 kayıt yerini
    anlatacak biçimde güncellendi (taslak `release/avukat/destekci_paketi_taslak.md`, git dışı). Oyunda metin değişince
    yeniden onay istenmez: önemli değişiklik haberle duyurulur.
- **`src/autoFast.ts`:** Boş yolda otomatik 2×. 1× seçiliyken kollar yalnız yoldaysa oyun 2× akar (taksideki kol da yolda sayılır; kamera taksiye yakından bakıyorsa gerçek hızda). Görev, çatışma,
  kalkış, iniş ya da bilinen düşman yakındaysa 1× olur. Ayarlar → Oyun.
- **`src/rec/`:** Video kayıt kipi. Tohumlu ve tekrarlanabilir sinematik çekimler, kare kare görüntü ve onunla senkron
  ses. Yayın derlemesine girmez.
- **`src/ansiklopedi/`:** Uçak ve hava savunması ansiklopedisi. Arama motorları için düz HTML: `/ansiklopedi/…` ve `/en/encyclopedia/…`.
  - Metin döneme göre `makale/*.ts`'te (TR/EN; biçim `tur.ts`, toplayan `makaleler.ts`). Sıra, ad, yıl ve "Oyunda"
    sayıları katalogdan (`specs.ts`) gelir. "Oyunda" metni yalnız oyunda gerçekten modellenmiş davranışı anlatır;
    araştırma yolunu sayfa kendisi ekler, metinde tekrarlama. Yalnız araştırma ağacındaki uçakların sayfası olur;
    uçurulamayanlar (`future`) girmez.
  - Gizli uçaklar (2026-12-28, kullanıcı kararı): duyurulmayan yeni jetler `liste.ts` `ENCYCLOPEDIA_SECRET`'ta durur. Sayfaları üretilmez, adları
    listede, site haritasında, "Ardından gelen" satırında ve hangar bağlantısında çıkmaz (ansiklopedi erken sitede de herkese açık).
    Duyurulunca satır `ENCYCLOPEDIA`'ya taşınır. Yeni jetin makalesi yazılınca adresi önce buraya.
  - `liste.ts` adresleri tutar; oyun da okur (menüde Ansiklopedi düğmesi, hangarda bağlantı). Makale metni oyun
    paketine girmez.
  - Sayfaları `sayfalar.ts` üretir. Vite eklentisi `tools/ansiklopedi/vite.ts` derlemede dist/'e yazar, geliştirmede
    anında sunar. Site haritası da oradan üretilir.
  - Liste sayfalarında arama ve sıralama (`tools()` ve sayfa sonundaki betik): kartlar düz HTML kalır, betik `data-*`
    değerleriyle süzer ve sıralar. Arama önce başlıkta (ad, kısaltma, yıl, ülke, rol), sonuç yoksa kısa açıklamada.
  - Görseller oyunun modellerinden: `node tools/ansiklopedi/gorseller.mjs [uçak] [--34 --yan --og --kart]` → `public/ansiklopedi/gorsel`.
    Liste kartı `-kart` (burun sağda, alçak açı, kadraj dolu piksellere göre), sayfa başı `-34`.
    Uçağın modeli değişince görselleri de yeniden üret; kendiliğinden güncellenmez.
  - Arka plan ana menünün haritası: `node tools/ansiklopedi/arkaplan.mjs` → `public/ansiklopedi/arka.webp`.
  - Yeni uçak: makale + `liste.ts` + görseller. Tarih ve sayılar yaygın kaynaklarla uyuşmalı; emin olunmayan bilgi
    yazılmaz.
  - Hava savunması bölümü (`/ansiklopedi/hava-savunmasi/…`, `/en/encyclopedia/air-defence/…`): makaleler
    `makale/hava-savunmasi.ts`, adresler `liste.ts` `AA_ENCYCLOPEDIA` (hangarın top bilgisi de bağlanır), görseller
    `gorseller.mjs gun-<silah>`. Sayılar silah tablosundan: `sim/structures/aaWeapons.ts` (saf veri; `airDefense.ts` onu aynen
    dışa aktarır). Ansiklopedi `airDefense.ts`'i içe aktarmasın: arazi modülü Node'da yüklenirken harita üretilir.
    Yeni top eklenince makalesi, adresi ve görseli de eklenir.

## Araçlar ve klasörler

- `tools/sfx/`: sesleri gerçek kayıtlardan üretir (`fetch → build → verify`). Bkz. README.
- `tools/rec/`: tanıtım videoları (`record.mjs`, `probe.mjs`, `ui.mjs`, `edit.mjs`) ve grafik önce/sonra denetimi
  (`audit/stills.mjs`, `audit/perf.mjs`; taban `audit/taban-2026-10-23.json`). Bkz. README.
- `tools/sim/`: başsız simülasyon betikleri; radar, jet dönüşü ve iniş ölçümleri dahil (`node tools/sim/calistir.mjs <ad>`, bkz. README).
- `tools/denetim/`: tarayıcıda görsel ve arayüz denetimi (radar paneli, ansiklopedi, haber e-postası, bina önce/sonra, push öncesi oyun denemesi; bkz. README).
- `tools/ucak/` (2026-12-19): uçak modeli denetimi, model ya da doku değişince önce ve sonra çalıştırılır (bkz. README). `yakin.mjs`:
  yakın çekim paftası (tam, burun, yan, kanat, takım, motor, park; Blender dokulu model), `--karsilastir` önce/sonra yan yana, `--ucgen`
  üçgen bütçesi (ayrıntılı, detay ağı, sade ve park eden uçağın üç görünüşü), `--motor-olc` yıldız motor yerleşimi. `takim.mjs`: iniş
  takımı (tekerlekler yere, bacaklar ve kapaklar gövdeye; göz denetimi tabakaları). `yuva.mjs`: toplanan takımın yuvaya oturması
  (`gearTuck.ts` çizelgesi, toplanma kareleri, dönen tekerler). Her araç kendi vite'ını ve geçici tarayıcı profilini açar.
- `tools/uretim/`: üretim listesi resimleri (`public/uretim/ac-*.webp`, `gun-*.webp`), araştırma siluetleri (`plan/`) ve inşa menüsünün maketleri (`raf-*.webp`, `yapilar.mjs`), oyunun modellerinden.
- `release/` (git dışı):
  - itch.io paketi;
  - `sosyal/` videolar ve gönderi metinleri;
  - `sosyal/biriktirilen.md`: sonraki video için biriken yenilikler. Görünür bir yenilik gelince buraya ekle.
- `tools/yazi/`: oyunun kendi sunduğu yazı tiplerini küçültür (`src/ui/fonts`).
- `brand/`: logo dosyaları.
- `docs/PLAN.md`: tasarım kararları ve yol haritası. Mimari bölümü kısmen eski; kod esas alınır.
- `docs/YAPILACAKLAR.md`: sıradaki işler. Kullanıcı "sonra yapalım" dediği işi buraya yaz, biteni sil.

## Test yolları

- **Simülasyon:** esbuild ile paketlenmiş küçük bir sürücü betiği. Betik scratchpad'de durur; `NODE_PATH` gerekir.
- **Tarayıcı:** Kendi Playwright betiğin, ayrı port (5291 ve üstü) ve temiz profille. `window.game` konsoldan
  erişilebilir. Başsız tarayıcı rAF'yi yavaşlatır; dünyayı `evaluate` içinde elle adımla.
- **Performans:** `chrome-devtools` MCP ile işlemciyi 4 kat yavaşlatarak telefonu taklit et.
  - Telefon benzetimi derlenmiş sürümde (`dist`), 3× piksel yoğunluğu ve gerçek dokunuş dizisiyle (`Input.dispatchTouchEvent`) yapılır; canlı sürümle aynı koşuda karşılaştır.
  - Model önbelleği (`models.ts` `geoCache`) pencereler arasında ortak: ilk açılış süresini temiz sayfada ölç, yoksa önce açılan pencere maliyeti gizler.
  - Telefon boyunda deneme betiği `warsim.phoneLow`'u önceden koymalı, yoksa ayarlar sessizce Düşük'e döner (`settings.ts` `phoneOnce`).
- **Görsel önce/sonra:** Kayıt kipi aynı sahneyi her seferinde aynı oynatır.

## Windows ortam tuzakları

- PowerShell (cp1254) Türkçe UTF-8 dosyaları bozar. Dosya düzenlemeyi Edit/Write ile yap.
- Git Bash, `/c` gibi argümanları `C:/`'ye çevirir. Bu tür komutları PowerShell'den çalıştır.
- Bazı kaynak dosyalar CRLF satır sonlu. Betikle metin değiştirirken buna dikkat et.
- Ters tırnak içeren heredoc'lar Bash aracında bozulur. Betiği önce Write ile dosyaya yaz.
- Elektrik kesilince git'in son yazdığı dal dosyası sıfırlarla dolabilir ("your current branch appears to be broken"; 2026-12-25). Son
  kayıt `.git/logs/refs/heads/<dal>` günlüğünün son satırındadır: `git cat-file -t` ile sağlamlığına bakıp dal dosyasına geri yaz.
  Uzun işte `git -c core.fsync=all commit` kullan.
