# tools/ucak — iniş takımı denetimi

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
```

Ortam: `PORT` (varsayılan 5348). Tam koşu (üç çizelge) ~1,5 dk, tabakalarla ~5 dk.

## Çizelge (cm)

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
üstünde. Eşik dışındakiler satırın altında `!` ile yazılır; her çizelgenin sonunda en kötüler ve kapağı kodda gövdeye
uzatılan modeller (`doorFixOf`).

## Tabakalar

Satır başına bir uçak, dört kare: tam yan görünüş, ana teker yakın plan (yandan), kuyruk/burun tekeri yakın plan, ana
takım 3/4 önden alttan. Kırmızı çizgi yer. `--place game` eski yerleşim, `fit` oyunun şimdiki yerleşimi.

## Takımın kuralları (src/render/models.ts)

- Yerdeki uçağın yüksekliği modelin tekerleklerinden: `groundLift(kind, burun açısı)` (uçuştaki çizim yere yakınken, park,
  hangar vitrini, mağaza tablası, kutu açılışı). Sim'in `gearHeight`'ı ve `TAIL_ANGLE` değişmez.
- Bacak ve destek uçları gövdeye oturur (`seatEnd`); kuyruk ve burun tekeri ana tekerlerle birlikte yere değer
  (`refitGear`); bacağa bağlı kapak bacakla kayar, üst kenarı gövdeye uzar (`glueDoor`, `fitDoors`). Kapak kayması Blender
  modeline yüklemede de uygulanır (`doorFix`, `fitBakedDoor`), yeniden pişirme gerekmez.
- Takım parçalarının rengi `gearShade` etiketinden (`gearLooks`): kara lastik, krom piston, bacak/destek/jant uçağın alt
  renginde; etiketsiz koyu parça koyu metal.
