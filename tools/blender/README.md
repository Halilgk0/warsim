# Blender modelleri

Oyunun bazı modelleri Blender'da, Python betiğiyle kurulur ya da oyunun kendi geometrisi Blender'da dokulanır. Blender arka
planda çalışır (arayüz gerekmez):

```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python tools/blender/<betik>.py -- <argümanlar>
```

- `mig15.py`: MiG-15 gövdesi, kanat, kuyruk, kanopi; kumanda yüzeyleri eklem (glTF extras: joint, pivot, axis). Çıktı
  `mig15.glb` → `public/ucak/` (dokuları `mig15_normal.webp`, `mig15_ao.webp`). Oyunda `render/models.ts` `loadSkin('mig15')`.
  Boya, arma, takım, hava freni, lamba ve pilot oyunun kodundan.
- `personel.py <çıktı klasörü> [bölme düzeyi=1] [--onizleme]` (2026-12-11, v3 ve v4 2026-12-18, erken erişim): hava üssünün yer
  personeli ve panayırın sivilleri. Tek iskelette sekiz kıyafet (yazlık `tulum`; kışlık `kaban`, `parka`, pilot `deri`; siviller
  `sivil_a` kasketli, `sivil_b` fötrlü, `kadin_a` bereli, `kadin_b` ponponlu örgü bereli: palto köşeleri açık gri, `_tint`
  özniteliği 1, rengi oyunda) ve ele bağlı aletler (`p_anahtar`, `p_kurek`, `p_raket`, `p_pano`, `p_canta`), on animasyon (`yuru`,
  `calis`, `bekle`, `isin`, `kurek`, `isaret`, `tasi`, `pano`, `paten`, `sohbet`). Her kıyafetin seyreltilmiş kopyası
  `<kıyafet>-lod` (Decimate %20, aynı iskelet; oyun uzak figürleri bundan pişirir). İskelet çizgisi + Skin + Subdivision gövde,
  giysi ayrıntıları yüzeye ışınla yerleşir; renk ve ortam gölgesi köşe renginde. Çıktı `personel.glb` (~535 KB) →
  `public/personel/` (oyunda `render/groundCrew.ts`, yerleri `render/structures.ts` `placeCrew` ve `render/winterFair.ts`
  `buildCrowd`).
- `arac.py <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b] [--uvdene=açı,pay,biçim[,duz]]` (2026-12-18, erken erişim):
  hava üssü araçları (yakıt tankeri, uçak çekicisi, ambulans, kamyon, kar küreme kamyonu, akü arabası) kodla kurulup tek
  atlasta pişer: boya (solma, yağmur izi, kenar aşınması, kir, toz, aks çamuru; dikiş, panjur, ızgara, lastik dişi, somun,
  kızılhaç), normal (Bevel + dokudaki kabartmalar), ortam gölgesi. Her aracın `-lod` kopyası (küçük parçalar silinir,
  seyreltilir). UV yüz türüne göre yoğunlukta (boyalı panel tam, lastik 0,75, küçük parça ve cam 0,5, alt yüz 0,3; panel
  ~74 px/m). `--sekil` pişirmeden biçim önizlemesi, `--uvdene` yalnız UV doluluğunu ölçer. Çıktı `arac.glb` → `public/arac/`,
  dokular `node tools/blender/dokular.mjs <çıktı> public/arac arac`. Oyunda `render/vehicleModels.ts` (örnekli, uzaklıkla
  `-lod`); yerler `render/airfieldVehicles.ts` `vehicleTarget`.
- `panayir.py <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b] [--uvdene=açı,pay,biçim,pay yöntemi]` (2026-12-18, erken
  erişim): kış panayırının süsleri, `arac.py` düzeninde tek atlas: süslü büyük ağaç (sarkık dallı katlar, toplar, girlanda,
  ampuller), iki tezgâh (mallar, fener) ve beş renkli tente, hediye paketleri, bank, şeker çubuğu, giriş takı, iki kardan adam,
  ateş varili, atlıkarınca tabanı ve dönen üstü (uçaklar, tente), dönme dolap ayağı, çemberi ve kabini, bilet gişesi. Kar
  kapakları yüzeyin yönünden ve parça başına işaretten (`aux`: tente ve atlıkarınca örtüsünde üstte kalın, kenarı düzensiz ve
  keskin). Parlayan yerler (ampul, fener camı, ateş) `_aos`'un B kanalında: oyunda gece yanar (`arch.ts` `archBakedMaterial`
  `glow`). UV: içi boş geniş halkalar (atlıkarınca tabanı, dolap çemberi, saçak) sekiz yaya bölünür, paylar atlasın kesri (doluluk
  %19 → %48, ~38 px/m; `--uvdene` yalnız bunu ölçer). Her parçanın `-lod` kopyası (ayrıntı yüzleri silinir, seyreltilir).
  Çıktı `panayir.glb` + `panayir.json` (ağaç ampullerinin yeri ve rengi) → `public/panayir/`, dokular
  `node tools/blender/dokular.mjs <çıktı> public/panayir panayir --parlak` (B kanalı yakın kayıpsız). Oyunda
  `render/fairModels.ts`, yerler `render/winterFair.ts` (`put`). Pişirme ~11 dk.
- `kule.py <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b] [--uvdene=…]` (2026-12-18, erken erişim; üs yapılarının ilk
  örneği): hava üssünün harekât kulesi (watch office), `panayir.py`'nin pişirme yolu (betiğin yardımcıları ve doku adımları ondan
  kopya; yapı parçaları, sınıflar ve boya kuralları yeni). Ölçüler `structures.ts` `watchOffice`'tekiler: iki katlı sıvalı gövde
  (oyuk çelik pencereler, beton denizlik, kat kuşağı, ahşap çift kapı, saçak, yağmur boruları, tuğla baca), balkonlu düz çatı
  (korkuluk, keçe), dış çelik merdiven ve sahanlık, camlı kontrol odası ve kapısı, tepe feneri, rüzgârölçer, anten, işaret direği
  (seren, toplar, gergi telleri), meteoroloji kafesi. Kış örtüsü ayrı parça `kule_kar` (çatıda yastık kar, kontrol odasının dibinde
  yığılma, denizlik, kuşak, basamak; kulenin pişmeyen gölge kopyasıyla pişer, kulenin ortam gölgesine kar girmez). Boya: sıvada ton,
  denizlik ve kuşak altından yağmur izi, dipte sıçrama kiri, dökülmüş boya; betonda gözenek ve liken; keçede şerit dikişi; tuğla
  örgüsü ve derzi; çelikte pas; camda pencere başına perde ya da stor, kontrol odasında masa bandı. `_aos`: R ortam gölgesi,
  G camın yansıtıcılığı, B gece yanan pencere (oyunda `arch.ts` `archBakedMaterial` pencere kipi). `--sekil` kuleye ortalı dört
  yandan bakar; önizlemede parça görünüşlerinden sonra kule ve kar birlikte (`on_birlikte_*`). Çıktı `kule.glb` → `public/yapi/`,
  dokular `node tools/blender/dokular.mjs <çıktı> public/yapi kule --parlak`. Oyunda `render/buildingModels.ts`, yer
  `structures.ts` `OFFICE_X/Z`. Kule 10,6 bin üçgen (uzak 2,8 bin), kar 6,2 bin (uzak 0,4 bin); atlas %61, ~43 px/m; pişirme ~3 dk.
- `us.py <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b]` (2026-12-19, erken erişim): üssün itfaiyesi (`itfaiye`: tuğla
  gövde, üç katlanır kırmızı kapı, kiremit çatı, hortum kulesi), barakası (`kisla`: bindirme tahta, keçe çatı) ve su kulesi
  (`su_kulesi`: I kesitli ayaklar, perçinli depo, balkon, külah çatı) tek doku setinde; her birinin kış örtüsü `<yapı>_kar`. Betik
  tek dosya: `kule.py`'nin yardımcıları ve pişirme adımları kopya, yapı parçaları ve boya kuralları yeni. Piramit çatının saçağında
  8 cm alın tahtası var (`pyramid` `drop`):
  eğimle taban arasındaki dar açılı kenar normal pişirmesinde siyah şerit veriyordu. Çıktı `us.glb` → `public/yapi/`, dokular
  `node tools/blender/dokular.mjs <çıktı> public/yapi us --parlak`. Yerler `structures.ts` `modelAt`. İtfaiye 6,4 bin üçgen (uzak
  1,7 bin), baraka 6,7 bin (1,5 bin), su kulesi 4,5 bin (0,6 bin); karlar 1–4,4 bin; atlas %52, ~30 px/m; pişirme ~5 dk.

## Uçak dokuları (2026-11-19/20, yayında)

Oyunun kendi uçak geometrisi Blender'da UV açılıp dokulanır; şekil aynı kalır. Oyun bunları yalnız ayrıntılı modelde (Orta
ve Yüksek kalite, hangar) ve bir tür ilk kez çizilince yükler.

```
node tools/blender/geo_al.mjs <model> <geo.json>
blender ... --python tools/blender/doku.py -- <geo.json> <çıktı klasörü> <model>      # ham: tools/blender/cikti/
blender ... --python tools/blender/sikistir.py -- tools/blender/cikti/<model>_skin.glb public/ucak/<model>.glb 4
node tools/blender/dokular.mjs tools/blender/cikti public/ucak <model> ...
node tools/ansiklopedi/gorseller.mjs <uçak>   ve   node tools/uretim/gorseller.mjs ac-<uçak>
```

- `doku.py`'ye `<geo.json>` ve `<çıktı klasörü>` tam yolla verilir: göreli yolda Blender resmi başka yere kaydeder, betik ilk
  dosyada "dosya bulunamadı" ile durur (pişirme baştan gerekir).
- `geo_al.mjs`: boyalı geometri (gövde `solid`, eklemler `j:<ad>`) ve `meta`: modelin `models.ts`'teki çizim satırları
  (WR kanat, TR yatay kuyruk, NR ve `podAt` nacelleler, gövde kesitleri, `hingedFin` kuyrukları, ön cam, pervane; jetlerde
  WingOpts, `jetFin`, NX/NY nacelle profili). Jet nacelle profili hava girişinin dudağını sarar: yalnız en öndeki noktadan
  sonrası alınır.
- `doku.py` ham çıktısı `<model>_skin.glb`, `_albedo.jpg` (boya), `_normal.png` (panel, perçin, Dzus vidası, kumaş
  nervürü), `_aos.png` (R ortam gölgesi, G parlaklık). Ham dosyalar `tools/blender/cikti/` (git dışı; `public`'e koyma: derlemeye
  girer).
- Yeni uçak çoğunlukla yalnız `doku.py` `STYLES` ayarı ister: boya düzeni (`plain`, `raf`, `splinter2d/3d`, `soft`, `metal`),
  renkler, gövdede ayrım (`demarc`, nacellede `ndemarc`: eksenden yükseklik), kaporta (`cowl`), ahşap kısımlar, kumaş yüzeyler,
  işaretler (bant, göbek, parlama önleyici, hücum kenarı, tozluk). Satırları kodda hesaplanan model (Fw 190, P-51D)
  `META_FIX`'e, aynı gövdeyi paylaşan sürüm `BASE`'e yazılır. İlk altı uçak (`LEGACY`) elle yazılmış dallardadır.
- `sikistir.py`: her parçanın yanına uzak görünüş için seyrek kopya (`-lod`) ekler, Draco ile sıkıştırır. Seyrek kopya
  düzlemsel seyreltmedir (açı sınırı 4°, UV sınırı geçilmez): daraltma tipi seyreltme UV'yi bozup dokuyu karıştırıyordu.
  Önce aynı konumdaki köşeler birleşir (içe aktarılan ağ binlerce kopuk parçadır). Normaller korunur; sarım oyunda düzelir.
- `dokular.mjs` (sharp): boya WebP 2048, normal haritası yakın kayıpsız WebP 2048 (2026-11-20'ye dek kayıpsız; kayıplıda renk
  alt örneklemesi dikişleri bozuyordu, yakın kayıpsız 60 en çok 1,8° sapar), AO 1024.
- Bir pişirme ~4 dk (paralelde ~8 dk); 32 GB bellekte üç-dört tanesi aynı anda çalışabilir.
- Okunur dikişler (2026-12-19): dikiş ve perçin genişliği doku pikselinin (texel) boyuna göre. `doku.py` modelin doku yoğunluğunu
  ölçer (`TXO`, m/piksel; Bf 109E ~5 mm, B-17 ~15 mm); dikiş çarpanı `SW = max(1, 0,8 · TXO / 2,2 mm)`, kabartma `SG = SW^0,85`
  (en çok 3,6: büyük bombardımanda ızgara ağırlaşıyordu), perçin `RW`. Eskiden dikişler bir pikselden inceydi, oyunda (yarı boy
  dokuda) kayboluyordu. Dikişlerde hafif kir (metal boyada %24, boyalıda %17; geniş dikişte `1,75/√SW` ile azalır), basma yeri
  lekeleri öbekli (tuz serpintisi gibi tek tek değil). Eski sürüm git geçmişinde.
- Toplu pişirme: `PARALEL=5 PORT=5341 bash tools/blender/hepsini_pisir.sh <çalışma klasörü> [tür ...]` (türsüz: Blender dokulu
  hepsi). Geometri tek vite oturumunda alınır (`geo_al.mjs --hepsi`), sonra her tür `doku.py` → `sikistir.py` → `dokular.mjs`
  ile `public/ucak`'a kurulur. Günlük `<çalışma klasörü>/log/<tür>.log`, ekrana `<tür> tamam N sn` ya da `HATA`, sonda `BITTI`.
  Bir pişirme 7–16 dk, her biri 3–7 GB bellek: 32 GB'ta beşten fazlasını çalıştırma (2026-12-19'da 99 tür ~4,5 saat).
- Göz denetimi: `node tools/ucak/yakin.mjs <klasör> [tür ...]` (yakın çekim paftası) ve `--karsilastir <önce> <sonra> <çıktı>`.
- Uçağa özel reçete (`STYLES` `'ozel'`): `ozel_<ad>.py`, `doku.py`'nin değişkenleriyle adım adım çalışır (uv, bolge, dikis, boya, parlaklik).
  En ayrıntılısı `ozel_f100.py` (2026-12-26: kıvrık dikiş kenarı, perçin çukuru, ton kolonları, dikiş kiri, ısınmış arka gövde); parlak boyalı
  uçakta örneği `ozel_f8u.py` (dökülen boya, parça parça dikiş kiri, aşınmış arma ve yazı). Çıplak metalde büyük renkli süs (köpekbalığı ağzı,
  halkalar, çizgiler) örneği `ozel_f84fde.py`: süsler görsellerin kamerası çözülüp model eksenine açılarak yerleştirildi; geometrisi ortak uçakta
  'uv' ve 'bolge' adımları temel reçeteden okunur. Süssüz çıplak metal örneği `ozel_il28.py`: gövde, nasel ve kanat adaları dikişlere koşut
  açılır (çizgi doku eksenine oturur, basamaklanmaz), ara kaburgalar bölge bölge kaybolur; kanat kökü kaplaması kendi adasında, çizgisiz.
  Reçeteyi denerken `DOKU_SAKLA=<klasör>` ver: UV, konum, normal, parça ve gölge haritaları orada saklanır; geometri ve reçetenin
  `dikis` adımından önceki kısmı değişmedikçe yeniden kullanılır. Tür başına ~0,5 GB (4K karoları da saklanırsa ~3 GB): iş bitince klasörü sil.
- Pişirme hızı (2027-01-01; sonuç aynı, karo başına ~7 → ~2–4 dk): `doku.py` piksel hesabını `parcali` ile parça parça çok çekirdekte yapar
  (`DOKU_IS` iş parçacığı, varsayılan 8); konum, normal, numara ve gölge haritaları bütün parçalar tek ağda birleştirilerek bir kerede pişer
  (`tek_ag`; Blender eskiden her parça için bütün görüntüyü dolaşıyordu). Tek ağda `use_clear=False` şart: yoksa parça aralarındaki boşluk da
  boyalı sayılır. `DOKU_SAKLA` verilince dört karo aynı doku yerleşimini paylaşır, süslü boya olağan boyanın haritalarını kullanır.
  `DOKU_PROFIL=1` adımların süresini döker. Yeni ağır bir adım yazarken bütün görüntü üstünde `np` işlemi yerine `parcali` kullan.
- Çıplak metal jetlerin ortak adımları (2026-12-30): `metal_ortak.py`. `ozel_mig17/19/21.py`, `ozel_su7b.py` ve `ozel_yak23.py` onu çağırır, yalnız
  kendi dikişlerini, kapaklarını, yazılarını ve lekelerini verir. Parçalar sayıyla (10 kabuk, 11 kanat, 12 dikey kuyruk, 13 kuyruk kökü, 14 kanat
  perdesi, 15 yatay kuyruk, 20 kanopi çerçevesi, 23 kanat kökü…). `KUBBE`: başı dışarıda kalan yarım küre perçin sıraları (Yak-23); `perc_basi(güç, hariç)`.
  Kiril yazılar `yazi.mjs` ile maske olarak çizilir (`yazi/yak_*.png`).
- Süslü boya (2026-12-27): `ozel_f84fde.py` ve `ozel_cl13.py` olağan hâlde süssüz pişirir; `DOKU_SUS=1` süslü boyayı verir (CL-13'te
  `DOKU_SUS=2` yeşil-gri "Orman sisi"; aynı reçete `sabre` türünde F-86F'yi boyar). CL-13'te yatay kuyruğun, yarığın ve hava freninin iki yanı
  ayrı dokuda (yeşil-gri boyanın iki yanı farklı). Çıkan `_albedo` ve
  `_aos` `public/ucak/<tür>-<boya>_*` adıyla konur (normal haritası ve geometri aynı, yeniden kopyalanmaz); 4K'sı da `DOKU_SUS=1` ile `dort_k.mjs`,
  dosyalar `public/ucak4k`. Oyundaki karşılığı `skins.ts` `SkinDef.paint`.
- 4K doku (2026-12-26, masaüstü uygulamasının Ultra'sı; `platform.ts` `RICH`): önce 2K sürümü pişir, sonra aynı geometriyle
  `node tools/blender/dort_k.mjs <geo.json> <çalışma klasörü> <model> [aynı anda kaç karo]` → `public/ucak4k`. `doku.py` her karoda yalnız
  atlasın dörtte birini 4K yoğunluğunda boyar (`DOKU_KARO=i,j`, 64 piksel payla); dikiş ve perçin 2K'dakinden ince ama bir pikselden kalın kalır.
  Karo başına ~2–4 dk ve en çok ~8,5 GB bellek (32 GB'ta üç karo birden); yarım kalırsa biten karolar atlanır. Tek parça 4K pişirme 18 GB'ı aştı, kullanma.
  Tür `models.ts` `RICH_KINDS`'e eklenir.

## Sıfırdan kurulan toplar ve araçlar (2026-12-22)

Model betiği `toplar/<kimlik>.py` (kit `toplar_kit.py`, ortak gövdeler `toplar/_*.py`); `toplar.py` kurar, dokular ve üç görünüşle
(yakın, `-orta`, `-lod`) dışa aktarır. Kurulum:

```
blender -t 4 --background --factory-startup --python tools/blender/toplar.py -- <çıktı klasörü> <kimlik> [--onizleme] [--onbellek]
blender ... --python tools/blender/orta_ayir.py -- <çıktı>/<kimlik>.glb <ayrık>.glb
node tools/blender/orta_aktar.mjs <çıktı>/<kimlik>.glb <ayrık>.glb <ara>.glb
blender ... --python tools/blender/anten_cift.py -- <ara>.glb <çift>.glb
node tools/blender/orta_aktar.mjs <ara>.glb <çift>.glb <ara2>.glb
blender ... --python tools/blender/orta_normal.py -- <ara2>.glb <geçici>.glb
node tools/blender/orta_aktar.mjs <ara2>.glb <geçici>.glb public/top/<kimlik>.glb
node tools/blender/dokular.mjs <çıktı klasörü> public/top <kimlik>
node tools/blender/arac_veri.mjs <çıktıların üst klasörü> <kimlik>        # yalnız araç: ölü bölge, namlu uçları → aaVehicleGeo.ts
node tools/uretim/gorseller.mjs gun-<kimlik>, node tools/ansiklopedi/gorseller.mjs gun-<kimlik>, node tools/uretim/kartlar.mjs gun-<kimlik>
```

- Hareketli parçalar (2027-01-02, `toplar_kit.py`): taban `base`, dönen `yaw`, yükselen `pitch`, geri tepen `recoil` yanında `g.spin(P)` ekseni
  `P`'de sürekli dönen bir parça verir (`sp<i>`: arama radarı), `g.store()` rampadaki bir füze (`ms<i>`: rampayla kalkar, atılınca kaybolur). Füzelerin
  sırası `TIPS` ile aynı olmalı: oyun ilk `ms0`'ı atar. Oyundaki karşılıkları `gunSkins.ts` (`spins`, `stores`) ve `structures.ts` `poseStores`.
- `orta_normal.py` (2026-12-25): seyreltme (COLLAPSE) keskin kenar işaretlerini düşürüyor, orta ve uzak görünüş bütünüyle yumuşak
  gölgeleniyordu: yüzeyin %30–80'i 45°'den çok sapıyordu, telefonda her zaman görülen görünüş budur. Betik bu ağların normallerini
  yüzlerin yönünden yeniden hesaplar. `orta_aktar.mjs` yalnız `-orta` ve `-lod` ağlarını değiştirir, yakın ağın verisi aynı kalır
  (bütün dosyayı yeniden sıkıştırmak 65.535 köşeyi aşan ağda dizinleri bozdu). Bütün toplara ve araçlara uygulandı; dosya %3–4 büyür.
- `orta_ayir.py` (2026-12-25, bütün araçlara uygulandı, sabit toplara değil): seyreltme ince sacı (kapak, ızgara, köşebent) arkasındaki
  levhanın düzlemine yapıştırıyor, orta ve uzak görünüşte ikisi titreyebiliyor. Betik hangisinin üstte olduğunu yakın ağdan bulup 3 mm öne
  alır. `orta_kat.py -- <glb> <albedo.png>` ölçer ("AYNI … gorunur ve renkli": Crusader Mk I'de 1,3 m² → 8 cm²).
- `anten_cift.py` (2026-12-25, bütün araçlara uygulandı): seyreltme ince anteni tek yüzlü üçgene indiriyor, oyun arka yüzleri çizmediği için
  anten yarı yönlerden kayboluyordu; tersini ekler. Çıkış dosyası verilmezse yalnız sayar.
- Denetim yardımcıları: `doku_onar.py` (parçalar sırayla, 8 px payla pişer, UV adaları arası ~3,7 px: sonra pişen parça öncekinin kenarına
  yazabiliyor; önbellekte onarır, yeniden pişirme gerekmez), `delik_resmi.py` (görünüşlerde delikleri kırmızı çizer), `ters_yuz.py` (ters ya da
  eksik yüz). `toplar.py`'nin gizli yüz ayıklaması (`cull_hidden`) ince şeritlerin görünen yüzünü de silebiliyor: pişirmeden sonra delik ara.

## Sergi hangarı (2026-12-27, 12-28'de gerçek ölçüyle baştan)

Özelleştirme penceresinin salonu (`src/render/showroom.ts`). `vitrin.py` geometriyi kurar (kit `hangar.py`, eşya `hangar_esya.py`
ve `vitrin_esya.py`: köprü vinç, galeri, atölyeler, uçağın çevresindeki kümeler), `vitrin_yuzey.py` yüzeylerin döşenen ayrıntı dokusunu ve
zeminin izlerini üretir (numpy; pişirme değil),
`vitrin_pisir.py` ışığı üç kanalda pişirir (R gün ışığı, G tavan lambaları, B kemer dipleri; oyun karışımı ayarlar), `vitrin_paket.py` dışa aktarır.

```
blender --background --factory-startup --python tools/blender/vitrin.py -- <çıktı> bak --px 960 --ornek 48 --kukla 8 --cekim "ad:göz:hedef;…"   # hızlı bakış
blender --background --factory-startup --python tools/blender/vitrin.py -- <çıktı> pisir --boy 2048 --zemin 1024 --ornek 256 --kose 256          # ~2 dk
blender --background --factory-startup --python tools/blender/vitrin_yuzey.py -- <çıktı>                                                        # ~25 sn
blender --background --factory-startup --python tools/blender/vitrin.py -- <çıktı> paket
node tools/blender/vitrin_doku.mjs <çıktı>                                                                                                   # public/vitrin
```

- Kapalı parçaların yüzü dışa bakmalı: pişirme ışını yüzün önünden atar, içe bakan çubuk kapkara çıkar. `vitrin.py` `add()` bunu kendisi düzeltir;
  `hangar.py`'nin `beam`'i içe bakar (açılış hangarının koyu makasları bundan), orada dokunulmadı.
- Ölçüler metre ve gerçek; oyun salonu ölçeklemez. Her yüzün yüzey katı `malz(M_…)` ile ya da renginden (`bul`) gelir; sıra `vitrin_yuzey.py`
  ve `showroomShaders.ts` `TILE` ile aynı olmalı.
- Köşe ışığı (`ince`, `yakin…`) kopya üstünde ölçülür (`kopya`): köşeler yüzün içine çekilir ve çıta kalınlığı kadar öne alınır. Çekilmezse
  çıtanın altındaki köşe bütün panoyu karartır (sandıklar, takım panoları kapkara çıkıyordu).
- Salonun dışında kalan yüzler atılır (`dis_yuz`); günlükteki "ters yüz" alanı sıfıra yakın olmalı.

## Uçaksavar topu dokuları (2026-11-20)

Oyunun 15 topu da aynı yoldan: kodla kurulan geometri (`structures.ts` `aaGun`) UV açılıp dokulanır, şekil aynı kalır.
Oyun yalnız ayrıntılı modelde (Orta ve Yüksek, inşaat bitince; hangar vitrini her zaman) ve top ilk kez çizilince yükler
(`render/gunSkins.ts`).

```
node tools/blender/top_al.mjs [top ...]                                   # → tools/blender/cikti/top/<top>.json
blender ... --python tools/blender/top.py -- tools/blender/cikti/top/<top>.json tools/blender/cikti/top/out
copy tools/blender/cikti/top/out/<top>.glb public/top/
node tools/blender/dokular.mjs tools/blender/cikti/top/out public/top <top> ...
node tools/ansiklopedi/gorseller.mjs gun-<top>   ve   node tools/uretim/gorseller.mjs gun-<top>
```

- `top_al.mjs` oyunun kodunu tarayıcıda çalıştırır (`buildAAGun(top, true)`): dört hareketli parça ayrı (`base` sabit taban,
  `yaw` dönen kısım, `pitch` beşik, `recoil` geri tepen namlu), her biri kendi grup ekseninde; köşe rengi ve yüzey türüyle.
- `top.py`: malzeme sınıfı köşe renginden ve yüzey türünden (boya, koyu çelik, pirinç, ahşap, kanvas, beton, kadran).
  Normal haritası Bevel düğümüyle yuvarlanmış kenarlar (yumuşak gölgeli yüzler, yani namlu ve silindir yanları hariç: her
  yüzün kenarı çizgi gibi görünüyordu). Ortam gölgesi parça grubu başına (taban, dönen kısım, beşik+namlu; birbirine göre
  döndükleri için başkasının gölgesi yanlış yere düşerdi), taban ve dönen kısımda yer düzlemiyle. Boya: güneşte solma,
  yağmur izi, dışbükey kenarda aşınma (astar, altından çelik), yarıkta kir, dipte toz, namlu ağzında is. Doku 2048
  (yüzeyi 12 m²'den küçük toplarda 1024). Draco ile doğrudan dışa aktarır (seyrek kopya yok: top 600–2.300 üçgen).
- Bir pişirme ~2 dk.

Eksen: oyunda x yan, y yukarı, z ileri (burun). Betiklerde `P(x, y, z)` Blender'a çevirir: (x, -z, y).
Nesne adı `<yüzey ya da parça>-<ad>`: oyun yüzey türünü (`arch.ts` SURF) ya da parça türünü (body, glass, dark) addan alır.
