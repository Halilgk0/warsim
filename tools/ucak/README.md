# tools/ucak — uçak modeli denetimi

Model ya da doku değişince önce (eski kod, ayrı çalışma kopyası) ve sonra çalıştırılır. Her araç kendi vite geliştirme
sunucusunu (erken kipi) ve başsız Chrome'u geçici profille açar, bitince kapatır; kullanıcının Chrome profiline dokunmaz.
Çalışma kopyasında Playwright yoksa `PLAYWRIGHT_REC=<ana kopyanın tools/rec klasörü>`.

## yakin.mjs — yakın çekim paftası, önce/sonra, üçgen bütçesi

```
node tools/ucak/yakin.mjs <klasör> [tür ...] [--port=5349] [--gorunus=tam,burun,yan,kanat,takim,motor,park,alt,sogutucu]
node tools/ucak/yakin.mjs <klasör> [uçak ...] --yuk        yüklü uçak: yük başına alttan görünüş, ilk iki yüke yakın
node tools/ucak/yakin.mjs <klasör> [uçak ...] --yer        yüklerin yerden yüksekliği (duruşta ve kuyruk kalkınca) → yer.json
node tools/ucak/yakin.mjs <klasör> [tür ...] --ucgen        üçgen sayıları → <klasör>/ucgen.json
node tools/ucak/yakin.mjs <klasör> tür ... --motor-olc      yıldız motor yüzünün yerleşimi (models.ts RADIAL_FACES)
node tools/ucak/yakin.mjs --karsilastir <önce> <sonra> <çıktı>   aynı adlı paftalar yan yana (solda önce)
```

- Türler verilmezse Blender dokulu bütün uçaklar. Görünüşler Yüksek kalitenin ayrıntılı modeliyle (Blender dokusu yüklü):
  tam (3/4), burun, yan, kanat, takım, motor; `park` park eden uçağın üç görünüşü yan yana (soldan yakın, orta, uzak:
  `models.ts` `parkedParts` seviye 0–2). Tür başına `<tür>_<görünüş>.png` ve pafta `<tür>.jpg`.
- `--ucgen`: ayrıntılı model (toplam, detay ağı), sade (Düşük) model ve park eden uçağın üç seviyesi. Eski kodla aynı
  türlerde karşılaştır: 2026-12-19'da ayrıntılı model +600–14.000 (yıldız motor yüzü, pervane), sade yalnız pervaneyle
  +200–1.350; park eden uçağın uzak görünüşü tam modelin %13–25'i.
- Tür adları model adlarıdır (`specs.ts` `model`): F-86 `sabre`, Ju 87 `ju87b`; bilinmeyen ad yedek modeli çizer.
- `alt`: alttan 3/4 önden (soğutucular, askılar); `sogutucu`: en büyük soğutucu ağzına önden yakın (`models.ts` `radiatorSpots`;
  kayıtlı soğutucusu olmayan uçakta `alt`).
- `--yuk` ve `--yer` uçak adı olarak `specs.ts` kimliğini de alır (`il2`, `p47d`); verilmezse dış yükü olan bütün uçaklar. `--yer`
  oyunun yerleşimiyle (`groundLift`, kuyruk tekerlekli `groundAngle` ile ve düz) yükün ve askının en alçak noktasını verir; 5 cm'den
  alçak olan `!` ile. 2026-12-19: 224 yükten Spitfire gövde altı tankları 0,3–1,2 cm idi (yassı tankla 35 cm), kalanlar ≥ 9,7 cm.

## aski.mjs — askılar

```
node tools/ucak/aski.mjs [uçak ...] [--jet] [--port=5348]
```

Dış yükü olan her uçağın her hazır yükünde askının üst kenarı baştan sona kanadın altında mı, arada boşluk var mı, kanadın üstünden çıkıyor
mu. Uçak verilmezse yalnız kusurlular yazılır (310 yük ~15 sn; kusur varsa çıkış kodu 1). Javelin'in iki Firestreak askısı bilerek sayılır:
gerçeğinde kökünün sivri kaportası hücum kenarının önüne uzar.

## takim.mjs — iniş takımı

Her uçak modelinde (bütün `SPECS`, erken erişimdekiler dahil; aynı modeli paylaşanlar tek satır) oyunun yer duruşunda
(kuyruk tekerlekliler `groundAngle` ile burun yukarı, öbürleri düz) tekerleklerin yere, bacakların ve kapakların gövdeye
oturmasını ölçer. Vite geliştirme sunucusunu (erken kipi, port 5348) ve başsız Chrome'u geçici profille kendisi açar,
bitince kapatır.

```
node tools/ucak/takim.mjs                         kodla kurulan modeller (Düşük ve Orta/Yüksek ayrıntı)
node tools/ucak/takim.mjs --glb                   ek olarak Blender modelleri (public/ucak, Orta/Yüksek ve vitrin)
node tools/ucak/takim.mjs --sheets <klasör>       göz denetimi tabakaları (--place game|fit|both)
node tools/ucak/takim.mjs --sheets <k> --scale 2.5 bf109g p51d   büyük kareler, verilen uçaklar
node tools/ucak/takim.mjs --json <dosya>          ölçümler JSON'a da
node tools/ucak/takim.mjs --kuyruk                kalkışta kuyruğun piste değdiği burun açısı (`LIFTOFF_ANGLE` en az ~1,5° altında olmalı)
```

Ortam: `PORT` (varsayılan 5348). Tam koşu (üç çizelge) ~1,5 dk, tabakalarla ~5 dk.

### Çizelge (cm)

| sütun | anlamı |
|---|---|
| düzen, açı | kuyruk tekerlekli ve yer açısı (`groundAngle`) ya da burun tekerlekli |
| gh, lift | sim'in `gearHeight`'ı; modelden `groundLift` (en alttaki teker yerdeyken gövde ekseninin yüksekliği) |
| eski: ana, öbür, koşu, hangar | 2026-12-19'a dek oyunun yerleşimi: gövde ekseni `gearHeight` yukarıda (duruşta, kalkış koşusunda kuyruk kalkık), hangar vitrininde zemin −0,35 yarıçap. + havada, − gömülü |
| şimdi: öbür | oyunun şimdiki yerleşiminde (`groundLift`) kuyruk ya da burun tekeri |
| bacak | bacak ve destek uçlarından en kötüsü: + gövdeye boşluk, − gövdenin içinde |
| kapak | takım kapaklarının (gövde boyalı eklem parçası) üst kenarı: + boşluk |
| pervane, gövde | duruşta pervane ucunun ve gövdenin (tekerlekler hariç) en alçak noktasının yerden yüksekliği |
| üçgen (takım) | modelin toplam üçgeni ve takım eklemlerinin (bacak, teker, kapak) üçgeni |

Eşikler: teker yere ±3 cm, bacak/destek ucu ≤ 3 cm boşluk, kapak üst kenarı ≤ 3 cm, pervane ucu ≥ 12 cm, gövde yerin
üstünde, modelde sonlu olmayan konum ya da normal yok (sıfır boylu silindirin normalleri NaN çıkar; B-29'un aksı böyleydi).
Eşik dışındakiler satırın altında `!` ile yazılır; her çizelgenin sonunda en kötüler ve kapağı kodda gövdeye uzatılan
modeller (`doorFixOf`).

### Tabakalar

Satır başına bir uçak, dört kare: tam yan görünüş, ana teker yakın plan (yandan), kuyruk/burun tekeri yakın plan, ana
takım 3/4 önden alttan. Kırmızı çizgi yer. `--place game` eski yerleşim, `fit` oyunun şimdiki yerleşimi.

## yuva.mjs — takımın yuvaya oturması ve dönen tekerler

Oyunda toplanan takım (`src/render/gearMotion.ts`) her uçakta yuvasına tam girsin, kapaklar kapanınca dışarıda bir şey
kalmasın diye toplanmış hâli arar: açı, burulma, kayma (cm), basıklık ve sapma. Sonuç `src/render/gearTuck.ts` çizelgesidir;
elle değiştirilmez. Vite'ı (port 5347) ve başsız Chrome'u geçici profille kendisi açar, bitince kapatır.

```
node tools/ucak/yuva.mjs [tür ...]                     hesap: önce → sonra dışarıda kalan (en derin nokta, pay); dosyaya yazmaz
node tools/ucak/yuva.mjs --yaz [tür ...]               sonucu gearTuck.ts'e yazar (yalnız verilen türlerin satırları değişir)
node tools/ucak/yuva.mjs --tabaka <klasör> [tür ...]   toplanma kareleri: önden, alttan, arkadan; tabaka başına 6 uçak
node tools/ucak/yuva.mjs --teker [tür ...]             dönen tekerler: sayısı, yuvarlaklığı, aksı (iki ayrıntı düzeyinde)
```

`tür` modelin adıdır (`p51d`, `b17`…); verilmezse katalogdaki bütün modeller. Takımı, kanadı ya da gövdesi değişen ve yeni
eklenen uçakta `--yaz <tür>`, sonra `--tabaka` ile bak. Uçağa özgü istisnalar `gearMotion.ts`'in başındaki çizelgelerde: yarı
açıkta kalan tekerler `HALF_OUT`, bölünen kapaklar `FLAPS`, `PAIR`, `NOSE_PAIR`, yükseltilen menteşe `LIFT`.

### Takımın kuralları (src/render/models.ts)

- Yerdeki uçağın yüksekliği modelin tekerleklerinden: `groundLift(kind, burun açısı)` (uçuştaki çizim yere yakınken, park,
  hangar vitrini, mağaza tablası, kutu açılışı). Sim'in `gearHeight`'ı ve `TAIL_ANGLE` değişmez.
- Bacak ve destek uçları gövdeye oturur (`seatEnd`); kuyruk ve burun tekeri ana tekerlerle birlikte yere değer
  (`refitGear`); bacağa bağlı kapak bacakla kayar, üst kenarı gövdeye uzar (`glueDoor`, `fitDoors`). Kapak kayması Blender
  modeline yüklemede de uygulanır (`doorFix`, `fitBakedDoor`), yeniden pişirme gerekmez.
- Takım parçalarının rengi `gearShade` etiketinden (`gearLooks`): kara lastik, krom piston, bacak/destek/jant uçağın alt
  renginde; etiketsiz koyu parça koyu metal.
