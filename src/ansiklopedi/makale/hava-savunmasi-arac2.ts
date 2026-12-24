// Ansiklopedi makaleleri: İngiltere'nin ve Japonya'nın uçaksavar araçları (2026-12-25). Biçim hava-savunmasi-arac.ts ile aynı.
// Adresler liste.ts AA_ENCYCLOPEDIA'da: makalesi yazılmayan aracın adresi de olmaz (hangardaki bağlantı 404'e gitmesin).
//
// JGSDF araçları (M16, M19A1, M42): sayılar ve yıllar Japonca Vikipedi (M16対空自走砲, M19対空自走砲, M42ダスター自走高射機関砲,
// 87式自走高射機関砲); boya Japon Savunma Bakanlığı DSP Z 8001 (NDS Z 8201 renk no 2314, 7.5Y 3/1) ve Tsuchiura garnizonundaki
// M42'nin fotoğrafı. Aracın kendisi için kaynaklar ABD sürümünün makalesindeki gibi.
import { t } from '../tur';
import type { GunArticle } from './hava-savunmasi';
import { KV, BOFORS_MV, BOFORS_RATE, BOFORS_SHELL, M3_ENGINE, M50_MV, M50_ROUND, MAXSON_SIGHT } from './hava-savunmasi-arac';

const JGSDF = t('Japonya (ABD yapımı)', 'Japan (US-built)');

export const VEHICLE_ARTICLES_2: GunArticle[] = [
  {
    id: 'm16j',
    name: t('M16 dörtlü 12,7 mm (JGSDF)', 'M16 Quad .50 (JGSDF)'),
    summary: t(
      'ABD’nin 1952’den başlayarak Japonya’ya verdiği M16: M3 yarı paletlisinin arka bölmesinde dört 12,7 mm’lik makineli tüfekli elektrikli taret taşır; Japon kara kuvvetleri 1974’e dek kullandı.',
      'The M16 that the United States supplied to Japan from 1952: it carries an electric turret with four 12.7 mm machine guns in the rear compartment of an M3 half-track, and Japan’s ground forces used it until 1974.',
    ),
    lead: t(
      'M16, ABD ordusunun M3 yarı paletlisine M45 dörtlü taretini yerleştirerek yaptığı uçaksavar aracıdır. ABD, yeni kurulan Japon kuvvetlerine 1952’den başlayarak bu araçtan 168 tane verdi. Araçlar önce Ulusal Güvenlik Kuvveti’nde, 1954’ten sonra da onun yerini alan Japon Kara Öz Savunma Kuvvetleri’nde (JGSDF) kullanıldı ve 1974’te emekliye ayrıldı. ABD’deki araçla aynıdır; boyası Japon ordusunun koyu zeytin rengidir ve üstünde ABD yıldızı yoktur.',
      'The M16 is an anti-aircraft vehicle the US Army made by fitting the M45 quad turret to the M3 half-track. From 1952 the United States supplied 168 of them to Japan’s newly formed forces. They served first with the National Safety Force and, from 1954, with its successor, the Japan Ground Self-Defense Force (JGSDF), and were retired in 1974. The vehicle is the same as the American one; it is painted in the Japanese army’s dark olive drab and carries no US star.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('White Motor Company (araç), Maxson (taret)', 'White Motor Company (vehicle), Maxson (turret)') },
      { k: KV.service, v: t('Japonya’da 1952–1974', 'In Japan 1952–1974') },
      { k: KV.gun, v: t('4 × 12,7 mm M2 Browning (ağır namlulu), M45 taretinde', '4 × 12.7 mm M2 Browning (heavy barrel) in an M45 turret') },
      { k: KV.round, v: M50_ROUND },
      { k: KV.mv, v: M50_MV },
      { k: KV.rate, v: t('Tüfek başına dakikada 400–500, dördünde 1.600–2.000 (seri)', '400–500 rounds per minute per gun, 1,600–2,000 from all four (cyclic)') },
      { k: KV.ammo, v: t('5.000 mermi, 200’lük kutularda', '5,000 rounds in 200-round chests') },
      { k: KV.engine, v: M3_ENGINE },
      { k: KV.sight, v: MAXSON_SIGHT },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('Japonya’ya 168 araç verildi', '168 vehicles supplied to Japan') },
    ],
    sections: [
      {
        h: t('Yeni bir ordunun ilk uçaksavarları', 'First anti-aircraft vehicles of a new army'),
        p: [
          t(
            '15 Ekim 1952’de Ulusal Güvenlik Kuvveti’nin kuruluş töreninde M16’lar, tek 37 mm’lik topla iki 12,7 mm’lik makineli tüfek taşıyan M15 yarı paletlileriyle birlikte geçti. Dört tüfekli taret alçaktan gelen uçaklara karşı yoğun ateş açar; tek nişancı ortadaki koltuktan dördünü birden kullanır.',
            'M16s took part in the ceremony marking the founding of the National Safety Force on 15 October 1952, alongside M15 half-tracks, which carried one 37 mm gun and two 12.7 mm machine guns. The four-gun turret puts up dense fire against low-flying aircraft; a single gunner in the central seat fires all four.',
          ),
        ],
      },
      {
        h: t('Araçtan üs savunmasına', 'From vehicle to base defence'),
        p: [
          t(
            'Yarı paletliler 1974’te emekli olunca taretler atılmadı: M45 kaidesi araçtan sökülüp üslerin korunması için yerde kullanılmaya devam etti.',
            'When the half-tracks were retired in 1974 the turrets were not thrown away: the M45 mounts were taken off the vehicles and kept in use on the ground to guard bases.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M16’sıyla aynıdır: dört tüfek 800 mermilik bir seriyle ateş eder, sonra doldurucular kutuları değiştirir. Yanlara ve arkaya yataydan 10° aşağıya dek ateş eder; ileride kabinin üstünden ancak 1° aşağıya iner.',
        'In the game its weapon data is the same as the American M16’s: the four guns fire an 800-round burst, then the loaders change the chests. It can fire down to 10° below the horizontal to the sides and rear, but only 1° below it ahead, over the cab.',
      ),
    ],
  },
  {
    id: 'm19a1j',
    name: t('M19A1 çift 40 mm (JGSDF)', 'M19A1 Twin 40 mm (JGSDF)'),
    summary: t(
      'ABD’nin 1950’lerin başında Japonya’ya verdiği M19: M24 Chaffee’nin parçalarıyla kurulan gövdede üstü açık ikiz Bofors 40 mm; 1979’a dek kullanıldı.',
      'The M19 the United States supplied to Japan in the early 1950s: twin 40 mm Bofors guns in an open-topped mount on a hull built from M24 Chaffee parts; it served until 1979.',
    ),
    lead: t(
      'M19, ABD ordusunun M24 Chaffee hafif tankının motorlarını ve yürüyüş takımını kullanan ikiz 40 mm’lik uçaksavarıdır. ABD 1950’lerin başında Japonya’ya 35 tane verdi; araçlar Japon Kara Öz Savunma Kuvvetleri’nde (JGSDF) 1979’a dek kaldı. Aynı yıllarda Japon birlikleri M24 Chaffee tankını da kullanıyordu: iki aracın yedek parçaları büyük ölçüde ortaktı.',
      'The M19 is a twin 40 mm anti-aircraft vehicle of the US Army that uses the engines and running gear of the M24 Chaffee light tank. The United States supplied 35 to Japan in the early 1950s, and they stayed with the Japan Ground Self-Defense Force (JGSDF) until 1979. Japanese units used the M24 Chaffee tank in the same years, so the two shared many of their spare parts.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('Cadillac (General Motors)', 'Cadillac (General Motors)') },
      { k: KV.service, v: t('Japonya’da 1950’lerin başından 1979’a dek', 'In Japan from the early 1950s until 1979') },
      { k: KV.gun, v: t('2 × 40 mm M2 (ABD yapımı Bofors L/60), M4 ikiz lafetinde', '2 × 40 mm M2 (US-built Bofors L/60) on an M4 twin mount') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('352 mermi (4’lük taraklar)', '352 rounds (4-round clips)') },
      { k: KV.engine, v: t('2 × Cadillac 44T24 V8, toplam 220 bg', '2 × Cadillac 44T24 V8, 220 hp in all') },
      { k: KV.sight, v: t('Hesaplayıcı nişangâh ve iki yansıtmalı nişangâh; radar yok', 'Computing sight and two reflex sights; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Japonya’ya 35 araç verildi', '35 vehicles supplied to Japan') },
    ],
    sections: [
      {
        h: t('İki Bofors, güçle dönen lafet', 'Two Bofors guns on a powered mount'),
        p: [
          t(
            'Lafet yağ basınçlı motorlarla saniyede 40° döner. İki dolduran 4’lük tarakları otomatik doldurucuların üstüne sürdükçe iki top dakikada 240 mermi atabilir. Radarı yoktur; mürettebat gündüz ve görerek ateş eder.',
            'Oil-gear motors turn the mount at up to 40° a second. As long as the two loaders keep dropping 4-round clips onto the automatic loaders, the two guns can fire 240 rounds a minute. There is no radar; the crew fires by day and by sight.',
          ),
        ],
      },
      {
        h: t('Yerini M42 aldı', 'Replaced by the M42'),
        p: [
          t(
            'Japonya 1960’tan başlayarak M19’ların yerine 22 M42 satın aldı. İki aracın topu aynıdır; M42 daha yeni M41 tankının parçalarıyla yapıldığı için daha hızlıydı.',
            'From 1960 Japan bought 22 M42s to replace the M19s. Both vehicles carry the same guns; the M42, made from parts of the newer M41 tank, was faster.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M19A1’iyle aynıdır: iki top 4’lük taraklarla sürekli beslenir ve sabit Bofors’un iki katı ateş eder; lafet her yöne döner ve namlular her yönde yataydan 5° aşağıya iner.',
        'In the game its weapon data is the same as the American M19A1’s: the two guns are fed continuously with 4-round clips and fire twice as much as a single Bofors; the mount turns in every direction and the barrels depress 5° below the horizontal all round.',
      ),
    ],
  },
  {
    id: 'm42j',
    name: t('M42 Duster (JGSDF)', 'M42 Duster (JGSDF)'),
    summary: t(
      'Japonya’nın 1960’tan başlayarak satın aldığı 22 M42: M41 tankının parçalarıyla kurulan gövdede üstü açık kulede iki Bofors 40 mm; hepsi 7. Tümen’de toplandı ve 1994’te emekli oldu.',
      'The 22 M42s Japan bought from 1960: two 40 mm Bofors guns in an open-topped turret on a hull built from M41 tank parts; all were grouped in the 7th Division and were retired in 1994.',
    ),
    lead: t(
      'M42, ABD ordusunun M41 hafif tankının motorunu ve yürüyüş takımını kullanan ikiz 40 mm’lik uçaksavarıdır. Japonya, elindeki 35 M19’un yerine 1960’tan başlayarak 22 tane satın aldı. Araçların hepsi 7. Tümen’in topçu alayının 5. taburunda toplandı. Yerlerini radarlı Type 87 aldı; son M42’ler Mart 1994’te ABD’ye geri verildi. Tsuchiura garnizonunda ve Chiba’daki uçaksavar okulunda birer M42 sergilenir.',
      'The M42 is a twin 40 mm anti-aircraft vehicle of the US Army that uses the engine and running gear of the M41 light tank. From 1960 Japan bought 22 of them to replace its 35 M19s, and all were grouped in the 5th battalion of the 7th Division’s artillery regiment. The radar-equipped Type 87 took their place, and the last M42s were returned to the United States in March 1994. M42s are on display at the Tsuchiura garrison and at the anti-aircraft school in Chiba.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('Cadillac (General Motors) ve ACF Industries', 'Cadillac (General Motors) and ACF Industries') },
      { k: KV.service, v: t('Japonya’da 1960–1994', 'In Japan 1960–1994') },
      { k: KV.gun, v: t('2 × 40 mm M2A1 (ABD yapımı Bofors L/60), M4E1 kulesinde', '2 × 40 mm M2A1 (US-built Bofors L/60) in an M4E1 turret') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('480 mermi (4’lük taraklar)', '480 rounds (4-round clips)') },
      { k: KV.engine, v: t('Continental, 6 silindirli, hava soğutmalı benzinli (500 bg)', 'Continental six-cylinder air-cooled petrol engine (500 hp)') },
      { k: KV.sight, v: t('Hesaplayıcı ve yansıtmalı nişangâh; radar yok', 'Computing sight and reflex sight; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Japonya 22 araç satın aldı', '22 vehicles bought by Japan') },
    ],
    sections: [
      {
        h: t('Walker Bulldog’un parçalarıyla', 'From Walker Bulldog parts'),
        p: [
          t(
            '500 beygirlik motor aracı yolda 72 km/sa’e çıkarır. Kule yağ basınçlı sürmeyle saniyede 40° döner; iki dolduran 4’lük tarakları sürdükçe iki top dakikada 240 mermi atar. Zırhı ince levhalardır: tüfek mermisine ve küçük parçalara karşı korur.',
            'The 500 hp engine takes the vehicle to 72 km/h on roads. Oil-gear drives turn the turret at 40° a second, and as long as the two loaders keep feeding 4-round clips the two guns fire 240 rounds a minute. The armour is thin plate, enough against rifle bullets and small splinters.',
          ),
        ],
      },
      {
        h: t('Otuz yılı aşan hizmet', 'More than thirty years in service'),
        p: [
          t(
            'Araçlar otuz yılı aşkın süre Hokkaido’daki 7. Tümen’de kaldı. 1987’de kabul edilen Type 87, iki 35 mm’lik topu ve radarıyla onların ve eski M15A1 yarı paletlilerinin yerine geçti.',
            'For more than thirty years the vehicles stayed with the 7th Division on Hokkaido. The Type 87, adopted in 1987 with two 35 mm guns and radar, replaced them and the old M15A1 half-tracks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M42’siyle aynıdır: iki top 4’lük taraklarla sürekli beslenir, kule her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Mermileri M19A1’inkinden biraz daha az dağılır.',
        'In the game its weapon data is the same as the American M42’s: the two guns are fed continuously with 4-round clips, the turret turns in every direction and the barrels depress 5° below the horizontal all round. Its shells scatter a little less than the M19A1’s.',
      ),
    ],
  },
];
