// Ansiklopedi makaleleri, 1940–1941 uçakları (katalog yılına göre).

import { K, t, type Article } from '../tur';

export const A1940_1941: Article[] = [
  {
    id: 'ju88a4',
    summary: t(
      'Hızlı bombardıman olarak doğdu, savaşın en çok iş gören Alman uçağı oldu.',
      'Born as a fast bomber, it became the most versatile German aircraft of the war.',
    ),
    lead: t(
      'Junkers Ju 88, avcılardan kaçabilecek kadar hızlı bir “Schnellbomber” olarak tasarlandı. Sonradan pike bombardımanı da yapabilmesi istendi; uçak ağırlaştı, ama ortaya savaşın en çok yönlü Alman uçağı çıktı: bombardıman, pike bombardımanı, gece avcısı, keşif ve torpido uçağı. 15.000’i aşkın üretildi.',
      'The Junkers Ju 88 was designed as a “Schnellbomber”, a bomber fast enough to outrun fighters. It was later required to dive-bomb as well; it grew heavier, but the result was the most versatile German aircraft of the war: bomber, dive bomber, night fighter, reconnaissance and torpedo aircraft. More than 15,000 were built.',
    ),
    facts: [
      { k: K.first, v: t('21 Aralık 1936 (prototip Ju 88 V1)', '21 December 1936 (prototype Ju 88 V1)') },
      { k: K.service, v: t('1939; A-4 sürümü 1940', '1939; the A-4 in 1940') },
      { k: K.designer, v: t('W. H. Evers ve Alfred Gassner (Junkers)', 'W. H. Evers and Alfred Gassner (Junkers)') },
      { k: K.maker, v: t('Junkers ve başka Alman fabrikaları', 'Junkers and other German factories') },
      { k: K.built, v: t('15.000’i aşkın (bütün sürümler)', 'More than 15,000 (all variants)') },
      { k: K.engine, v: t('2 × Junkers Jumo 211J, ters V12, her biri yaklaşık 1.400 PS (kalkış)', '2 × Junkers Jumo 211J, inverted V12, about 1,400 PS each (take-off)') },
      { k: K.speed, v: t('Yaklaşık 470 km/sa, 5.300 m’de', 'About 470 km/h at 5,300 m') },
      { k: K.guns, v: t('Burunda, kokpit arkasında ve karın gondolunda 7,92 mm MG 81 ve MG 15 makineliler; gövde içinde ve kanat altında 2 tonu aşan bomba', '7.92 mm MG 81 and MG 15 guns in the nose, behind the cockpit and in the ventral gondola; more than 2 tonnes of bombs inside the fuselage and under the wings') },
      { k: K.crew, v: t('4', '4') },
      { k: K.size, v: t('20,08 m / 14,36 m', '20.08 m / 14.36 m') },
    ],
    sections: [
      {
        h: t('“Schnellbomber”', 'The “Schnellbomber”'),
        p: [
          t(
            'Ju 88, 1930’ların ortasında Luftwaffe’nin hızlı bombardıman uçağı isteğine yanıt olarak Junkers’te W. H. Evers ve ABD’de çalışmış mühendis Alfred Gassner tarafından tasarlandı. Prototipi 1936 sonunda uçtu ve zamanının en hızlı bombardıman uçaklarından biriydi.',
            'The Ju 88 was designed at Junkers by W. H. Evers and Alfred Gassner, an engineer who had worked in the United States, in answer to the Luftwaffe’s mid-1930s call for a fast bomber. The prototype flew at the end of 1936 and was one of the fastest bombers of its day.',
          ),
          t(
            'Sonra uçaktan dik dalışla bomba atabilmesi de istendi. Kanatlara hava frenleri ve yapıya ek dayanım eklendi; ağırlık arttı, hız düştü ve seri üretim gecikti. Yine de Ju 88 60 derecelik dalışla isabetli bombardıman yapabilen ender çift motorlu uçaklardan biri oldu.',
            'It was then also required to drop bombs in a steep dive. Dive brakes went into the wings and extra strength into the structure; weight rose, speed fell and production was delayed. Even so, the Ju 88 became one of the few twin-engined aircraft that could bomb accurately in a 60-degree dive.',
          ),
        ],
      },
      {
        h: t('Her işe koşulan uçak', 'An aircraft for every job'),
        p: [
          t(
            'Britanya Muharebesi’nde Luftwaffe’nin en hızlı bombardıman uçağıydı, ama yine de Hurricane ve Spitfire’lara karşı kayıp verdi. Savaş ilerledikçe Akdeniz’de gemilere karşı, Doğu Cephesi’nde kara desteğinde, keşifte ve torpido uçağı olarak kullanıldı.',
            'In the Battle of Britain it was the Luftwaffe’s fastest bomber, but it still took losses against Hurricanes and Spitfires. As the war went on it was used against shipping in the Mediterranean, in ground support on the Eastern Front, for reconnaissance and as a torpedo bomber.',
          ),
          t(
            'Radarlı Ju 88 gece avcıları, Bf 110’la birlikte Almanya’nın gece savunmasının belkemiği oldu. Temmuz 1944’te bir Ju 88 G gece avcısı yanlışlıkla İngiltere’ye indi; İngilizler üzerindeki radarı ve bombardıman uçaklarının radar yayınlarını izleyen düzeneği inceleyip karşı önlem geliştirdi. Savaşın sonunda eski Ju 88’ler, üzerlerine bir avcı bağlanıp patlayıcıyla doldurularak “Mistel” uçan bombalarına dönüştürüldü.',
            'Radar-equipped Ju 88 night fighters became, with the Bf 110, the backbone of Germany’s night defences. In July 1944 a Ju 88 G night fighter landed in England by mistake; the British studied its radar and the device that homed on bombers’ radar emissions, and devised countermeasures. Late in the war, old Ju 88s were filled with explosives and had a fighter mounted on top, becoming “Mistel” flying bombs.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda orta bombardıman uçağıdır ve hava frenleriyle 60 derece dalarak pike bombardımanına da gönderilebilir; bombayı yaklaşık 1.000 m’de bırakır. He 111’den hızlıdır. Savunması burun, kokpit arkası ve karındaki MG 81’lerdir; avcılara karşı yine de refakat ister.',
        'In the game it is a medium bomber that can also be sent on dive-bombing missions, diving at 60 degrees with its dive brakes and releasing at about 1,000 m. It is faster than the He 111. Its defence is MG 81 guns in the nose, behind the cockpit and in the belly; against fighters it still needs an escort.',
      ),
    ],
  },
  {
    id: 'do217e2',
    summary: t(
      'Do 17 ailesinin büyük ve güçlü son halkası: dört ton bomba taşıyan hızlı ağır bombardıman.',
      'The big, powerful last member of the Do 17 family: a fast heavy bomber carrying four tonnes of bombs.',
    ),
    lead: t(
      'Dornier Do 217, ince gövdeli Do 17 ve Do 215’in büyütülmüş ve güçlendirilmiş ardılıdır. Daha derin gövdesi uzun bir bomba bölmesine yer açtı, iki BMW 801 yıldız motoru ona dört tona varan yükle Alman bombardıman uçaklarının en hızlılarından biri olma gücü verdi. E serisi gemilere karşı, İngiltere’ye gece akınlarında ve sonra güdümlü bombalarla savaştı; J ve N sürümleri gece avcısı oldu.',
      'The Dornier Do 217 is the enlarged, more powerful successor of the slender Do 17 and Do 215. Its deeper fuselage made room for a long bomb bay, and two BMW 801 radial engines let it carry up to four tonnes while staying among the fastest German bombers. The E series fought against shipping, in night raids on Britain and later with guided bombs; the J and N versions became night fighters.',
    ),
    facts: [
      { k: K.first, v: t('1938 sonbaharı (prototip Do 217 V1; kaynaklar Ağustos ya da 4 Ekim verir)', 'Autumn 1938 (prototype Do 217 V1; sources give August or 4 October)') },
      { k: K.service, v: t('Mart 1941 (II./KG 40, E serisi)', 'March 1941 (II./KG 40, E series)') },
      { k: K.maker, v: t('Dornier-Werke', 'Dornier-Werke') },
      { k: K.built, v: t('Yaklaşık 1.700–1.900, bütün sürümler (kaynaklar ayrışır)', 'About 1,700–1,900, all variants (sources differ)') },
      { k: K.engine, v: t('2 × BMW 801 ML, 14 silindirli çift sıra yıldız, her biri 1.560 PS (kalkış)', '2 × BMW 801 ML, 14-cylinder two-row radial, 1,560 PS each (take-off)') },
      { k: K.speed, v: t('Yaklaşık 515 km/sa', 'About 515 km/h') },
      { k: K.guns, v: t('Burunda sabit 15 mm MG 151/15, elektrikli sırt taretinde ve karın basamağında birer 13 mm MG 131, burunda ve yan pencerelerde üç 7,92 mm MG 15; 4.000 kg’a dek bomba (1.500 kg’ı dışarıda)', 'A fixed 15 mm MG 151/15 in the nose, one 13 mm MG 131 each in the electric dorsal turret and the ventral step, three 7.92 mm MG 15 in the nose and side windows; up to 4,000 kg of bombs (1,500 kg of it external)') },
      { k: K.crew, v: t('4', '4') },
      { k: K.size, v: t('19,0 m / 17,3 m (kuyruk dalış freni olmadan)', '19.0 m / 17.3 m (without the tail dive brake)') },
    ],
    sections: [
      {
        h: t('Do 17’den büyük bir bombardıman', 'From the Do 17 to a heavy bomber'),
        p: [
          t(
            'Do 217 ilk bakışta Do 17’ye benzer: omuz kanat, çift dikey kuyruk ve dört kişilik mürettebatı bir arada toplayan basamaklı, camlı burun. Ama gövdesi çok daha derin ve uzundur; bomba bölmesi kanadın önünden arkasına uzanır. Prototipler farklı motorlarla denendi; seri üretim E sürümü BMW 801 yıldız motorlarıyla geldi.',
            'At first glance the Do 217 looks like the Do 17: a shoulder wing, twin fins and a stepped, glazed nose that keeps the crew of four together. But its fuselage is much deeper and longer, and the bomb bay runs from ahead of the wing to behind it. The prototypes were tried with several different engines; the production E version arrived with BMW 801 radials.',
          ),
          t(
            'Luftwaffe, ağır uçağın dik dalışla da bomba atmasını istedi. Kuyruğun ucuna şemsiye gibi açılan bir dalış freni takıldı; ama fren sorunluydu ve birliklerde çoğunlukla söküldü. E-2 sürümü elektrikli DL 131 sırt taretini ve burnun altında pilotun ateşlediği 15 mm topu getirdi.',
            'The Luftwaffe wanted the heavy aircraft to dive-bomb as well. A dive brake that opened like an umbrella was fitted to the tail cone; it gave trouble and was mostly removed in service. The E-2 introduced the electric DL 131 dorsal turret and a 15 mm gun under the nose fired by the pilot.',
          ),
        ],
      },
      {
        h: t('Gemiler, gece akınları ve güdümlü bombalar', 'Ships, night raids and guided bombs'),
        p: [
          t(
            'İlk Do 217’ler 1941 baharında KG 40’la Kuzey Denizi’nde gemilere karşı uçtu. 1942–43’te KG 2’nin Do 217’leri İngiltere’ye yapılan gece akınlarının yükünü taşıdı ve ağır kayıp verdi.',
            'The first Do 217s flew against shipping over the North Sea with KG 40 in spring 1941. In 1942–43 the Do 217s of KG 2 carried much of the burden of the night raids on Britain, at heavy cost.',
          ),
          t(
            'Daha sonra KG 100’ün Do 217’leri radyoyla güdümlenen Hs 293 süzülen bombasını ve Fritz X zırh delici bombasını taşıdı. 9 Eylül 1943’te Do 217 K-2’lerin attığı Fritz X’ler İtalyan zırhlısı Roma’yı batırdı.',
            'Later the Do 217s of KG 100 carried the radio-guided Hs 293 glide bomb and the Fritz X armour-piercing bomb. On 9 September 1943, Fritz X bombs dropped by Do 217 K-2s sank the Italian battleship Roma.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır ve yalnız yatay bombardıman yapar; kuyruk dalış freni takılı değildir. Uzun bölmesine sekiz SC 250 ya da (ağır bomba askısıyla) iki SC 1000, kanatlarının altına iki SC 500 alır; toplam yükü 4 tondur. Yüksekte He 111’den ve B-25’ten hızlıdır. Burnun altındaki 15 mm top yalnız ileri ateş eder; arkayı sırttaki elektrikli taret ile karın basamağındaki 13 mm’likler, yanları kabin pencerelerindeki MG 15’ler korur.',
        'In the game it is a heavy bomber that only bombs in level flight; the tail dive brake is not fitted. Its long bay takes eight SC 250s or (with the heavy bomb rack) two SC 1000s, and two SC 500s go under the wings; the total load is 4 tonnes. At altitude it is faster than the He 111 and the B-25. The 15 mm gun under the nose only fires forward; the rear is covered by the 13 mm guns in the electric dorsal turret and the ventral step, the sides by the MG 15s in the cabin windows.',
      ),
    ],
  },
  {
    id: 'a6m2',
    summary: t(
      'Çok hafif, çok çevik, çok uzun menzilli: savaşın başında Pasifik’in hâkimi.',
      'Very light, very agile, very long-ranged: master of the Pacific skies early in the war.',
    ),
    lead: t(
      'Mitsubishi A6M Sıfır, Japon İmparatorluk Donanması’nın uçak gemisi avcısıdır. Savaşın başında hafifliği, dönüşteki çevikliği ve olağanüstü menziliyle rakiplerini şaşırttı. Bu üstünlüğün bedeli zırhsızlık ve sızdırmaz depo yokluğuydu; Müttefik pilotlar ona karşı doğru taktiği bulunca Sıfır’ın üstünlüğü sona erdi.',
      'The Mitsubishi A6M Zero was the carrier fighter of the Imperial Japanese Navy. Early in the war it stunned its opponents with its lightness, agility in the turn and extraordinary range. The price was no armour and no self-sealing tanks; once Allied pilots found the right tactics against it, the Zero’s advantage was gone.',
    ),
    facts: [
      { k: K.first, v: t('1 Nisan 1939 (prototip A6M1)', '1 April 1939 (prototype A6M1)') },
      { k: K.service, v: t('Temmuz 1940', 'July 1940') },
      { k: K.designer, v: t('Jiro Horikoshi', 'Jiro Horikoshi') },
      { k: K.maker, v: t('Mitsubishi; lisansla Nakajima', 'Mitsubishi; under licence by Nakajima') },
      { k: K.built, v: t('10.000’i aşkın (bütün sürümler)', 'More than 10,000 (all variants)') },
      { k: K.engine, v: t('Nakajima Sakae 12, 14 silindirli çift sıralı yıldız, yaklaşık 940 bg', 'Nakajima Sakae 12, 14-cylinder twin-row radial, about 940 hp') },
      { k: K.speed, v: t('Yaklaşık 533 km/sa, 4.550 m’de', 'About 533 km/h at 4,550 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm Tip 99 top (namlu başına 60 mermi), motor kaputunda 2 × 7,7 mm Tip 97 makineli', '2 × 20 mm Type 99 cannon in the wings (60 rounds per gun), 2 × 7.7 mm Type 97 machine guns above the engine') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,0 m / 9,06 m', '12.0 m / 9.06 m') },
    ],
    sections: [
      {
        h: t('Ağırlıktan kazanılan her gram', 'Every gram saved'),
        p: [
          t(
            'Donanmanın istediği uçak, hem uzun menzilli hem de kara avcıları kadar çevik olmalıydı. Jiro Horikoshi bunu ağırlıktan kısarak başardı: gövdede ve kanatta ince, hafif bir alaşım, en az parça, pilot zırhı ve sızdırmaz depo yok. “Sıfır” adı, kabul edildiği yılın Japon takvimindeki 2600 yılının son hanesinden gelir; Müttefiklerin kod adı “Zeke”ti.',
            'The navy wanted an aircraft with both a long range and the agility of a land-based fighter. Jiro Horikoshi achieved it by saving weight: a thin, light alloy in the fuselage and wing, as few parts as possible, no pilot armour and no self-sealing tanks. The name “Zero” comes from the last digit of the Japanese imperial year 2600, the year it was adopted; the Allied code name was “Zeke”.',
          ),
        ],
      },
      {
        h: t('Savaşın başında', 'Early in the war'),
        p: [
          t(
            'Sıfır, Eylül 1940’ta Çin üzerinde ilk muharebesinde kayıp vermeden çok sayıda Çin avcısı düşürdü. Aralık 1941’de Pearl Harbor saldırısında ve ardından Filipinler’den Hint Okyanusu’na kadar Müttefik avcılarına üstün geldi. Alçak hızlı bir dönüş dalaşında onu yakalamak neredeyse imkânsızdı.',
            'In its first combat, over China in September 1940, the Zero shot down many Chinese fighters without loss. At Pearl Harbor in December 1941, and then from the Philippines to the Indian Ocean, it outclassed Allied fighters. In a slow turning fight it was almost impossible to catch.',
          ),
        ],
      },
      {
        h: t('Zayıf noktalar bulununca', 'When its weaknesses were found'),
        p: [
          t(
            'Temmuz 1942’de Aleut Adaları’nda neredeyse sağlam ele geçirilen bir Sıfır, ABD’de baştan sona incelendi. Müttefik pilotlar onunla dönüşe girmemeyi, yüksekten dalıp vurup uzaklaşmayı öğrendi; ABD Donanması’ndan John Thach’ın geliştirdiği, iki avcının birbirini koruyarak makas çizdiği “Thach örgüsü” Sıfır’a karşı çok etkili oldu.',
            'A Zero captured almost intact in the Aleutian Islands in July 1942 was studied from end to end in the United States. Allied pilots learned not to turn with it but to dive from above, strike and leave; the “Thach Weave”, devised by the US Navy’s John Thach, in which two fighters scissored to cover each other, proved very effective against it.',
          ),
          t(
            'Yüksek hızda kanatçıkları çok ağırlaşıyordu, dalışta da daha ağır Amerikan avcılarına yetişemiyordu. Zırhsız ve sızdırmaz deposuz olduğu için birkaç isabet onu düşürmeye yetiyordu. Savaşın sonuna doğru birçok Sıfır kamikaze saldırılarında kullanıldı.',
            'At high speed its ailerons became very heavy, and in a dive it could not keep up with the heavier American fighters. With no armour and no self-sealing tanks, a few hits were enough to bring it down. Towards the end of the war many Zeros were used in kamikaze attacks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda çok hafif bir dönüş avcısıdır: alçak hızda dalaşta neredeyse hiçbir avcı onunla dönemez, menzili de çok uzundur. Ama zırhı ve sızdırmaz deposu yoktur; birkaç isabet yeter. Yüksek hızda kanatçıkları ağırlaşır ve karbüratörlü motoru eksi G’de bir an kesilir.',
        'In the game it is a very light turn fighter: in a slow dogfight almost no fighter can turn with it, and its range is very long. But it has no armour and no self-sealing tanks, so a few hits are enough. At high speed its ailerons stiffen, and its carburetted engine cuts out for a moment under negative g.',
      ),
    ],
  },
  {
    id: 'yak1',
    summary: t(
      'Yakovlev’in ilk avcısı: ahşap kanatlı, hafif ve çevik; savaşın ilk yıllarında Sovyet avcı birliklerinin en iyisi.',
      'Yakovlev’s first fighter: light and nimble with a wooden wing, the best of the Soviet fighter units in the early war years.',
    ),
    lead: t(
      'Yakovlev Yak-1, Aleksandr Yakovlev’in tasarım bürosunun ilk avcı uçağıydı ve savaş boyunca on binlerce uçağa ulaşan Yak ailesinin başlangıcı oldu. Kıt alüminyum yerine ahşap ve çelik boru kullanılarak yapılmıştı; ucuz, hafif ve kolay üretiliyordu. 1941 yazında birliklere yeni yeni ulaşırken savaşa girdi ve Stalingrad’dan Kursk’a kadar Sovyet cephesinin her yerinde uçtu.',
      'The Yakovlev Yak-1 was the first fighter from Aleksandr Yakovlev’s design bureau and the start of the Yak family, which grew to tens of thousands of aircraft during the war. It was built from wood and steel tube instead of scarce aluminium, so it was cheap, light and easy to produce. It went to war in the summer of 1941 while it was still reaching the units, and flew everywhere on the Soviet front from Stalingrad to Kursk.',
    ),
    facts: [
      { k: K.first, v: t('13 Ocak 1940 (I-26 prototipi)', '13 January 1940 (I-26 prototype)') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.maker, v: t('Yakovlev tasarım bürosu', 'Yakovlev design bureau') },
      { k: K.built, v: t('Yaklaşık 8.700 (Yak-1B dahil)', 'About 8,700 (including the Yak-1B)') },
      { k: K.engine, v: t('Klimov M-105PF, 12 silindirli V sıra motor, kalkışta yaklaşık 1.180 bg', 'Klimov M-105PF, 12-cylinder V inline, about 1,180 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 580 km/sa, 5.000 m civarında', 'About 580 km/h at around 5,000 m') },
      { k: K.guns, v: t('Pervane göbeğinden ateş eden 1 × 20 mm ShVAK top, burunda 2 × 7,62 mm ShKAS makineli', '1 × 20 mm ShVAK cannon firing through the propeller hub, 2 × 7.62 mm ShKAS machine guns in the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,0 m / 8,48 m', '10.0 m / 8.48 m') },
    ],
    sections: [
      {
        h: t('Spor uçaklarından avcıya', 'From sports aircraft to fighter'),
        p: [
          t(
            'Yakovlev’in bürosu o güne dek hafif spor ve eğitim uçakları yapmıştı. 1939’da Sovyet hükümeti birkaç büroya aynı anda yeni bir avcı ısmarladı; Yakovlev’in I-26 tasarımı Klimov M-105 sıra motorunun çevresine kuruldu. Prototip 13 Ocak 1940’ta uçtu; Nisan’da ilk prototip düştü ve deneme pilotu Yuliyan Piontkovski öldü.',
            'Until then Yakovlev’s bureau had built light sports and training aircraft. In 1939 the Soviet government ordered a new fighter from several bureaus at once; Yakovlev’s I-26 design was built around the Klimov M-105 inline engine. The prototype flew on 13 January 1940; in April the first prototype crashed, killing test pilot Yulian Piontkovsky.',
          ),
          t(
            'Uçak Yak-1 adıyla üretime girdi. Kanadı tümüyle ahşaptı, gövde iskeleti kaynaklı çelik borudandı; arka gövde kumaşla kaplıydı. Pervane göbeğinden ateş eden 20 mm top, motorun silindir sıraları arasından geçiyordu. İlk seri uçakların işçiliği zayıftı, ama tasarım sağlamdı ve sürekli iyileştirildi.',
            'The aircraft went into production as the Yak-1. Its wing was all wood and the fuselage frame was welded steel tube, with fabric covering the rear fuselage. The 20 mm cannon firing through the propeller hub passed between the engine’s cylinder banks. Workmanship on the first production aircraft was poor, but the design was sound and kept improving.',
          ),
        ],
      },
      {
        h: t('Cephede', 'At the front'),
        p: [
          t(
            'Haziran 1941’de Almanya saldırdığında birliklerde yalnız birkaç yüz Yak-1 vardı. Fabrikalar doğuya taşınırken bile üretim sürdü. Bf 109 F’ye karşı biraz yavaştı ve daha az tırmanıyordu, ama dönüşte ondan iyiydi; alçak ve orta irtifada, deneyimli bir pilotun elinde tehlikeli bir rakipti.',
            'When Germany attacked in June 1941, only a few hundred Yak-1s were with the units. Production went on even as the factories were moved east. Against the Bf 109 F it was a little slower and climbed less well, but it turned better; at low and medium altitude, in the hands of an experienced pilot, it was a dangerous opponent.',
          ),
          t(
            'Kadın pilotlardan kurulu 586. Avcı Alayı Yak-1 uçtu; Stalingrad üzerinde ün kazanan Lidiya Litvyak da bu alaydan çıktı. Fransız Normandie-Niemen birliği de 1943’te Sovyet cephesine Yak-1 ile başladı. Arkadan görüşü kısıtlayan gövde sırtı, Yak-1B sürümünde damla biçimli kapakla açıldı.',
            'The 586th Fighter Regiment, made up of women pilots, flew the Yak-1; Lydia Litvyak, who became famous over Stalingrad, came from this regiment. The French Normandie-Niemen unit also began on the Soviet front with the Yak-1 in 1943. The fuselage spine that limited the view to the rear was cut down for a teardrop canopy on the Yak-1B.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dönüş avcısıdır: hafiftir ve iyi döner, ama Bf 109 F’den biraz yavaştır ve daha az tırmanır. Göbekten ateş eden 20 mm top ve burunda iki 7,62 mm ShKAS taşır. Zırhı azdır ve arka gövdesi yüzünden geriyi iyi göremez. Kanat altına iki FAB-100 bombası ya da altı RS-82 roketi takılabilir.',
        'In the game it is a turn fighter: it is light and turns well, but it is a little slower than the Bf 109 F and climbs less well. It carries a 20 mm cannon firing through the hub and two 7.62 mm ShKAS in the nose. It has little armour and its rear fuselage limits the view behind. Two FAB-100 bombs or six RS-82 rockets can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'mig3',
    summary: t(
      'Yüksek irtifa için yapılmış Sovyet önleme avcısı: 7–8 km’de çok hızlı, alçakta ağır; 1941’de birliklerdeki en kalabalık yeni avcı.',
      'A Soviet interceptor built for high altitude: very fast at 7–8 km, heavy down low; in 1941 the most numerous new fighter with the units.',
    ),
    lead: t(
      'Mikoyan-Gurevich MiG-3, Artyom Mikoyan ile Mihail Gureviç’in kurduğu tasarım bürosunun ilk seri üretim avcısıydı ve MiG adının başlangıcı oldu. Uzun burnunun içinde yüksek irtifa için yapılmış büyük bir Mikulin motoru taşıyordu. Almanya’nın saldırdığı Haziran 1941’de Sovyet birliklerindeki yeni avcıların çoğu MiG-3’tü; ama savaş çoğunlukla alçakta geçti ve uçak asıl yerini Moskova’nın hava savunmasında buldu.',
      'The Mikoyan-Gurevich MiG-3 was the first production fighter of the design bureau founded by Artem Mikoyan and Mikhail Gurevich, and the beginning of the MiG name. Its long nose held a large Mikulin engine built for high altitude. When Germany attacked in June 1941 most of the new fighters with the Soviet units were MiG-3s; but the fighting mostly took place low down, and the aircraft found its real place in the air defence of Moscow.',
    ),
    facts: [
      { k: K.first, v: t('1940 (I-200 prototipi)', '1940 (I-200 prototype)') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.maker, v: t('Mikoyan-Gureviç tasarım bürosu, Moskova 1 numaralı fabrika', 'Mikoyan-Gurevich design bureau, Factory No. 1 in Moscow') },
      { k: K.built, v: t('3.000’i aşkın', 'More than 3,000') },
      { k: K.engine, v: t('Mikulin AM-35A, 12 silindirli V sıra motor, kalkışta yaklaşık 1.350 bg', 'Mikulin AM-35A, 12-cylinder V inline, about 1,350 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 640 km/sa, 7.800 m’de; deniz seviyesinde yaklaşık 505 km/sa', 'About 640 km/h at 7,800 m; about 505 km/h at sea level') },
      { k: K.guns, v: t('Burunda 1 × 12,7 mm Berezin BS ve 2 × 7,62 mm ShKAS makineli', '1 × 12.7 mm Berezin BS and 2 × 7.62 mm ShKAS machine guns in the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,2 m / 8,25 m', '10.2 m / 8.25 m') },
    ],
    sections: [
      {
        h: t('I-200’den MiG-3’e', 'From the I-200 to the MiG-3'),
        p: [
          t(
            'Uçak, Polikarpov’un bürosunda başlayan I-200 tasarımından doğdu; projeyi Mikoyan ile Gureviç yönetti. Yüksek irtifada hızlı bir önleme avcısı isteniyordu; bu yüzden uçağın çevresine kurulduğu AM-35A, gücünü 6.000 m dolaylarında veriyordu. Prototip 1940 baharında uçtu ve ilk seri uçaklar MiG-1 adını aldı.',
            'The aircraft grew out of the I-200 design begun in Polikarpov’s bureau; Mikoyan and Gurevich led the project. The requirement was an interceptor that was fast at high altitude, so the AM-35A it was built around gave its power at about 6,000 m. The prototype flew in the spring of 1940 and the first production aircraft were named MiG-1.',
          ),
          t(
            'MiG-1’in menzili kısa, uçuşu da zordu. MiG-3’te ek bir yakıt deposu kondu, motor biraz öne alındı ve kapak arkası değiştirildi. Gövdenin ön kısmı çelik boru, arka gövde ve dış kanatlar ahşaptı. Kanadın hücum kenarında otomatik slatlar vardı, radyatör kokpitin altındaki karın teknesindeydi.',
            'The MiG-1 had a short range and was hard to fly. The MiG-3 received an extra fuel tank, the engine was moved slightly forward and the rear of the canopy was changed. The forward fuselage was steel tube, the rear fuselage and outer wings were wood. The wing leading edge carried automatic slats, and the radiator sat in the ventral bath under the cockpit.',
          ),
        ],
      },
      {
        h: t('Cephede ve Moskova üzerinde', 'At the front and over Moscow'),
        p: [
          t(
            'Yüksek irtifada Bf 109’la boy ölçüşebiliyordu, ama Doğu Cephesi’nde dalaşlar çoğunlukla 4.000 m’nin altında geçiyordu. Orada MiG-3 ağırdı, kumandaları sertti ve sert dönüşte vrille girmeye yatkındı. Silahları da hafifti: bir 12,7 mm ve iki 7,62 mm. Sovyetlerin en başarılı aslarından Aleksandr Pokriškin savaşa MiG-3 ile başladı.',
            'At high altitude it could match the Bf 109, but on the Eastern Front dogfights mostly took place below 4,000 m. Down there the MiG-3 was heavy, its controls were stiff and it was prone to spinning in a hard turn. Its armament was light too: one 12.7 mm and two 7.62 mm. Aleksandr Pokryshkin, one of the most successful Soviet aces, began the war in a MiG-3.',
          ),
          t(
            '1941’in sonunda AM-35A’nın üretimi durduruldu: aynı fabrika Il-2 taarruz uçağının AM-38 motorunu yapacaktı. MiG-3’ün üretimi de bununla bitti. Kalan uçaklar uzun süre hava savunma birliklerinde, Moskova’yı yüksekten gelen keşif ve bombardıman uçaklarına karşı korudu.',
            'At the end of 1941 production of the AM-35A was stopped: the same factory was to build the AM-38 engine of the Il-2 attack aircraft. That ended MiG-3 production too. The remaining aircraft served for a long time with the air defence units, guarding Moscow against reconnaissance aircraft and bombers coming in high.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır: 7–8 km’de çok hızlıdır, alçakta ise ağırdır ve dönüşte Yak-1’in gerisinde kalır. Burnunda bir 12,7 mm BS ve iki 7,62 mm ShKAS taşır. Sert dönüşte vrille girmeye yatkındır. Kanat altına iki FAB-100 bombası ya da altı RS-82 roketi takılabilir.',
        'In the game it is an energy fighter: very fast at 7–8 km, but heavy down low, and it turns worse than the Yak-1. It carries one 12.7 mm BS and two 7.62 mm ShKAS in the nose. It is prone to spinning in a hard turn. Two FAB-100 bombs or six RS-82 rockets can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'il4',
    summary: t(
      'Uzun camlı burunlu, iki yıldız motorlu Sovyet bombardıman uçağı: savaş boyunca uzun menzilli gece bombardımanında ve torpido uçağı olarak kullanıldı.',
      'A Soviet bomber with a long glazed nose and two radial engines: throughout the war it served as a long-range night bomber and as a torpedo bomber.',
    ),
    lead: t(
      'Il-4, Sergey İlyuşin’in bürosunun DB-3 bombardıman uçağından geliştirildi. Önce DB-3F adıyla üretildi; Sovyet uçakları 1942’de tasarımcılarının adını alınca Il-4 oldu. Uzun, sivri bir burnu vardı: önde sık çerçeveli camların arkasında navigatör ve nişancı otururdu. Savaş boyunca hem uzun menzilli gece bombardımanında hem de deniz havacılığında torpido uçağı olarak kullanıldı.',
      'The Il-4 was developed from the DB-3 bomber of Sergey Ilyushin’s bureau. It was first built as the DB-3F; when Soviet aircraft were named after their designers in 1942 it became the Il-4. It had a long, pointed nose: the navigator, who was also the gunner, sat behind its densely framed glazing. Throughout the war it served both as a long-range night bomber and as a torpedo bomber with naval aviation.',
    ),
    facts: [
      { k: K.first, v: t('1939 (DB-3F prototipi)', '1939 (DB-3F prototype)') },
      { k: K.service, v: t('1940 (DB-3F adıyla); 1942’den Il-4', '1940 (as the DB-3F); Il-4 from 1942') },
      { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
      { k: K.built, v: t('5.000’i aşkın', 'More than 5,000') },
      { k: K.engine, v: t('2 × Tumanski M-88B, 14 silindirli çift sıra yıldız motor', '2 × Tumansky M-88B, 14-cylinder twin-row radial') },
      { k: K.speed, v: t('Yaklaşık 410 km/sa, 6.400 m’de', 'About 410 km/h at 6,400 m') },
      { k: K.guns, v: t('Burunda ve karın kapağında 7,62 mm ShKAS, sırt taretinde 12,7 mm UBT; bölmede 1.000 kg, dış askılarla daha fazla bomba ya da torpido', '7.62 mm ShKAS in the nose and the ventral hatch, 12.7 mm UBT in the dorsal turret; 1,000 kg in the bay, more bombs or a torpedo on external racks') },
      { k: K.crew, v: t('4', '4') },
      { k: K.size, v: t('21,44 m / 14,76 m', '21.44 m / 14.76 m') },
    ],
    sections: [
      {
        h: t('DB-3’ten Il-4’e', 'From the DB-3 to the Il-4'),
        p: [
          t(
            'İlyuşin’in DB-3’ü 1930’ların ortasında Sovyetler Birliği’nin uzun menzilli bombardıman uçağı oldu. 1939’da Vladimir Kokkinaki onun bir türeviyle, “Moskva” adlı uçakla Moskova’dan Kuzey Amerika’ya uçtu. Aynı yıl bürosu uçağı yeniden çizdi: daha uzun ve aerodinamik bir burun, daha güçlü M-88 motorları ve yeni bir yapı. DB-3F adıyla 1940’ta seriye girdi.',
            'Ilyushin’s DB-3 became the Soviet Union’s long-range bomber in the mid-1930s. In 1939 Vladimir Kokkinaki flew a derivative of it, the aircraft named “Moskva”, from Moscow to North America. The same year the bureau redrew the aircraft: a longer, more streamlined nose, more powerful M-88 engines and a new structure. It entered production as the DB-3F in 1940.',
          ),
          t(
            'Burun uçağın en belirgin yeridir. Ucundaki camlı bölmede navigatör hem nişan alır hem de ShKAS makinelisini kullanırdı; arkasındaki metal burunda küçük pencereler ve üstte bir kapak vardı. Pilot burnun hemen arkasında, tek kişilik kabarık bir kapağın altında otururdu. Sırttaki taret ve karın kapağı arka gövdedeki iki nişancınındı. Savaş yıllarında alüminyum kıt olduğu için bazı parçalar ahşaptan yapıldı.',
            'The nose is the aircraft’s most distinctive feature. In the glazed compartment at its tip the navigator both aimed the bombs and manned the ShKAS machine gun; the metal nose behind it had small windows and a hatch on top. The pilot sat just behind the nose under a single, raised canopy. The dorsal turret and the ventral hatch belonged to the two gunners in the rear fuselage. Because aluminium was scarce during the war, some parts were made of wood.',
          ),
        ],
      },
      {
        h: t('Berlin’e ve denize', 'To Berlin and to sea'),
        p: [
          t(
            '1941 Ağustosu’nda Baltık Filosu’nun DB-3 bombardıman uçakları Estonya kıyısındaki Saaremaa adasından kalkıp Berlin’e gece saldırıları yaptı. Bombaların etkisi küçüktü ama saldırılar savaşın ilk aylarında büyük bir moral kaynağı oldu. Il-4 sonraki yıllarda uzun menzilli havacılığın asıl uçağı olarak düşman gerisindeki demiryollarını ve sanayiyi bombaladı, çoğunlukla geceleri.',
            'In August 1941 DB-3 bombers of the Baltic Fleet took off from the island of Saaremaa off the Estonian coast and raided Berlin by night. The bombs did little damage, but the raids were a great boost to morale in the first months of the war. In the following years the Il-4, as the main aircraft of long-range aviation, bombed railways and industry behind enemy lines, mostly at night.',
          ),
          t(
            'Deniz havacılığı onu torpido uçağı olarak da kullandı: Baltık’ta, Karadeniz’de ve Kuzey’de gemilere alçaktan saldırdı. Uçak yavaştı ve savunması hafifti; gündüz avcılara karşı ağır kayıplar verdi. Yine de menzili ve taşıdığı yük onu savaşın sonuna dek hizmette tuttu.',
            'Naval aviation also used it as a torpedo bomber: in the Baltic, the Black Sea and the North it attacked ships from low level. The aircraft was slow and lightly defended; by day it suffered heavy losses to fighters. Even so, its range and payload kept it in service until the end of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: yavaştır ama menzili uzundur. Bölmesinde on FAB-100 taşır; orta kanadın altındaki iki askıya ve gövdenin altına FAB-500’e kadar bomba takılabilir. Burnunda ve karın kapağında birer 7,62 mm ShKAS, sırt taretinde 12,7 mm UBT vardır; savunması hafif olduğu için eskortla uçmalıdır.',
        'In the game it is a level bomber: slow but with a long range. It carries ten FAB-100s in its bay; bombs up to the FAB-500 can be hung on the two racks under the centre section and under the fuselage. It has a 7.62 mm ShKAS each in the nose and the ventral hatch and a 12.7 mm UBT in the dorsal turret; with its light defence it should fly with an escort.',
      ),
    ],
  },
  {
    id: 'pe8',
    summary: t(
      'Dört motorlu Sovyet ağır bombardıman uçağı: yalnız 93 tane yapıldı; 1941’de Berlin’e uçtu, 1942’de Molotov’u Britanya’ya ve ABD’ye götürdü.',
      'A four-engined Soviet heavy bomber: only 93 were built; it flew to Berlin in 1941 and carried Molotov to Britain and the United States in 1942.',
    ),
    lead: t(
      'Pe-8, savaş yıllarında Sovyetler Birliği’nin tek dört motorlu ağır bombardıman uçağıydı. Tupolev’in bürosunda Vladimir Petlyakov’un ekibi ANT-42 adıyla tasarladı, önce TB-7 adıyla üretildi; Petlyakov 1942’de bir uçak kazasında ölünce onun adını aldı. Gövdesi derin ve uzundu: burnunda çift makineli tüfekli cam bir taret, sırtında ve kuyruğunda 20 mm toplu taretler, iç motorların arkasında birer nişancı yeri vardı. Motor sıkıntısı ve fabrikaların başka işlere ayrılması yüzünden yalnız 93 tane yapıldı.',
      'The Pe-8 was the Soviet Union’s only four-engined heavy bomber of the war years. Vladimir Petlyakov’s team at Tupolev’s bureau designed it as the ANT-42, and it was first built as the TB-7; when Petlyakov died in an air crash in 1942 it was named after him. Its fuselage was deep and long: a glazed turret with twin machine guns in the nose, 20 mm cannon turrets on the back and in the tail, and a gunner’s position behind each inboard engine. Because of engine troubles and factories being turned to other work, only 93 were built.',
    ),
    facts: [
      { k: K.first, v: t('27 Aralık 1936 (ANT-42 prototipi)', '27 December 1936 (ANT-42 prototype)') },
      { k: K.service, v: t('1940 (TB-7 adıyla); 1942’den Pe-8', '1940 (as the TB-7); Pe-8 from 1942') },
      { k: K.designer, v: t('Vladimir Petlyakov (Tupolev bürosu)', 'Vladimir Petlyakov (Tupolev bureau)') },
      { k: K.built, v: t('93', '93') },
      { k: K.engine, v: t('4 × Mikulin AM-35A, 12 silindirli sıvı soğutmalı V motor (başka örneklerde dizel ya da yıldız motor)', '4 × Mikulin AM-35A, 12-cylinder liquid-cooled V engine (other examples had diesel or radial engines)') },
      { k: K.speed, v: t('Yaklaşık 443 km/sa, 6.360 m’de', 'About 443 km/h at 6,360 m') },
      { k: K.guns, v: t('Burun taretinde 2 × 7,62 mm ShKAS, sırt ve kuyruk taretlerinde birer 20 mm ShVAK, iç naselin arkalarında birer 12,7 mm UBT; 4.000 kg’a kadar bomba', '2 × 7.62 mm ShKAS in the nose turret, a 20 mm ShVAK each in the dorsal and tail turrets, a 12.7 mm UBT each at the back of the inboard nacelles; up to 4,000 kg of bombs') },
      { k: K.crew, v: t('11', '11') },
      { k: K.size, v: t('23,59 m / 39,13 m', '23.59 m / 39.13 m') },
    ],
    sections: [
      {
        h: t('Yüksekten uçan bombardıman uçağı', 'A bomber for high altitude'),
        p: [
          t(
            'ANT-42, avcıların erişemeyeceği yükseklikte uçacak bir bombardıman uçağı olarak düşünüldü. İlk örneklerde gövdenin içinde beşinci bir motor vardı: dört motorun havasını sıkıştıran ortak bir kompresörü çeviriyordu. Bu düzen karmaşık çıktı; seri uçaklarda yerini motorların kendi kompresörleri aldı. Sorun hep motordu: denenen dizel motorlar arıza yaptı, AM-35A ise MiG-3 avcısına da gerekiyordu. Uçak bu yüzden farklı motorlarla küçük partiler hâlinde yapıldı.',
            'The ANT-42 was conceived as a bomber that would fly higher than fighters could reach. The first examples had a fifth engine inside the fuselage: it drove a common compressor that pressurised the air for all four engines. The arrangement proved complicated, and production aircraft used the engines’ own superchargers instead. The engines were the constant problem: the diesels that were tried kept failing, and the AM-35A was also needed for the MiG-3 fighter. So the aircraft was built in small batches with different engines.',
          ),
          t(
            'Savunma silahları uçağın her yanını kapsıyordu. Burunda çift ShKAS’lı döner cam taret, altında navigatörün sık çerçeveli camı vardı. Kanadın arkasında, sırttaki taret ve kuyruğun ucundaki cam kubbe 20 mm ShVAK topu taşıyordu. İç motor naselleri kanadın arkasına uzanır, ucundaki küçük camlı yerde bir nişancı alt ve arka yarım küreyi 12,7 mm UBT ile korurdu. Ana takım geriye, bu naselin içine toplanırdı.',
            'Its defensive guns covered every side. In the nose was a rotating glazed turret with twin ShKAS, and below it the navigator’s densely framed glazing. Behind the wing, the dorsal turret and the glazed dome at the tip of the tail each carried a 20 mm ShVAK cannon. The inboard engine nacelles extended behind the wing, and from a small glazed position at their tip a gunner covered the lower and rear hemisphere with a 12.7 mm UBT. The main gear retracted rearward into these nacelles.',
          ),
        ],
      },
      {
        h: t('Berlin ve Molotov’un uçuşu', 'Berlin and Molotov’s flight'),
        p: [
          t(
            '1941 Ağustosu’nda TB-7’ler Leningrad yakınından kalkıp Berlin’e bir gece saldırısı yaptı. Saldırı kötü geçti: motor arızaları ve kayıplar yüzünden uçakların çoğu hedefe varamadı ya da geri dönemedi; tümen komutanı Mihail Vodopyanov’un uçağı da dönüşte yere indi. Pe-8’ler sonraki yıllarda uzun menzilli havacılıkta, çoğunlukla geceleri, düşman gerisindeki demiryollarını ve şehirleri bombaladı; 1943’te 5.000 kg’lık FAB-5000 bombasını da attılar.',
            'In August 1941 TB-7s took off from near Leningrad and made a night raid on Berlin. The raid went badly: because of engine failures and losses, most aircraft either did not reach the target or did not return; the aircraft of the division commander, Mikhail Vodopyanov, also came down on the way back. In the following years Pe-8s of long-range aviation bombed railways and cities behind enemy lines, mostly at night; in 1943 they also dropped the 5,000 kg FAB-5000 bomb.',
          ),
          t(
            'En ünlü uçuşu bir bombardıman görevi değildi. Mayıs 1942’de Endel Pusep’in kullandığı bir Pe-8, Dışişleri Halk Komiseri Vyaçeslav Molotov’u işgal altındaki Avrupa’nın üstünden Britanya’ya, oradan da ABD’ye götürüp geri getirdi. Uzun ve yüksek uçabilmesi, onu bu yolculuk için seçilen uçak yaptı.',
            'Its most famous flight was not a bombing mission. In May 1942 a Pe-8 flown by Endel Pusep carried the People’s Commissar for Foreign Affairs, Vyacheslav Molotov, over occupied Europe to Britain, on to the United States and back. Its ability to fly far and high made it the aircraft chosen for the journey.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır yatay bombardıman uçağıdır: Il-4’ün 2,5 tonuna karşı 4 tona kadar bomba taşır, ama yavaştır, geç tırmanır ve dönüşte hantaldır. Bölmesinde yirmi FAB-100, sekiz FAB-250 ya da altı FAB-500 taşır; ağır bomba askısı araştırılınca dört FAB-1000 de alır. Burun taretinde çift ShKAS, sırtta ve kuyrukta 20 mm ShVAK, iç naselin arkasında birer 12,7 mm UBT vardır: arkadan ve alttan saldıran avcıya karşı güçlüdür.',
        'In the game it is a heavy level bomber: it carries up to 4 tonnes of bombs against the Il-4’s 2.5, but it is slow, climbs slowly and is clumsy in a turn. Its bay takes twenty FAB-100s, eight FAB-250s or six FAB-500s; once the heavy bomb rack is researched it also carries four FAB-1000s. It has twin ShKAS in the nose turret, 20 mm ShVAK on the back and in the tail, and a 12.7 mm UBT behind each inboard nacelle: it is strong against fighters attacking from behind and below.',
      ),
    ],
  },
  {
    id: 'lagg3',
    summary: t(
      'Tümüyle ahşap Sovyet avcısı: sağlam ama ağır; gövdesinden La-5 ve La-7 doğdu.',
      'An all-wooden Soviet fighter: sturdy but heavy; the La-5 and La-7 grew out of its airframe.',
    ),
    lead: t(
      'LaGG-3, adını üç tasarımcısından alır: Semyon Lavoçkin, Vladimir Gorbunov ve Mihail Gudkov. Metal kıt olduğu için gövdesi ve kanadı reçine emdirilmiş kontrplaktan yapıldı. 1941’de Yak-1 ve MiG-3 ile birlikte Sovyet birliklerine giren üç yeni avcıdan biriydi; motoru Yak-1’inkiyle aynıydı ama ondan ağırdı. Asıl mirası, gövdesine radyal motor takılarak doğan La-5 oldu.',
      'The LaGG-3 takes its name from its three designers: Semyon Lavochkin, Vladimir Gorbunov and Mikhail Gudkov. Because metal was scarce, its fuselage and wing were made of resin-impregnated plywood. In 1941 it was one of the three new fighters, with the Yak-1 and the MiG-3, to reach the Soviet units; it had the same engine as the Yak-1 but was heavier. Its real legacy was the La-5, born when a radial engine was fitted to its airframe.',
    ),
    facts: [
      { k: K.first, v: t('30 Mart 1940 (I-301 prototipi)', '30 March 1940 (I-301 prototype)') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.maker, v: t('Lavoçkin, Gorbunov ve Gudkov; başta Gorki’deki 21 numaralı fabrika', 'Lavochkin, Gorbunov and Gudkov; above all Factory No. 21 in Gorky') },
      { k: K.built, v: t('6.500’ü aşkın', 'More than 6,500') },
      { k: K.engine, v: t('Klimov M-105P ya da M-105PF, 12 silindirli V sıra motor', 'Klimov M-105P or M-105PF, 12-cylinder V inline') },
      { k: K.speed, v: t('Seriye göre yaklaşık 550–575 km/sa, 5.000 m dolaylarında', 'About 550–575 km/h depending on the series, at around 5,000 m') },
      { k: K.guns, v: t('Göbekte 1 × 20 mm ShVAK top; burunda 12,7 mm UBS ve 7,62 mm ShKAS makineliler (sayısı seriye göre değişir)', '1 × 20 mm ShVAK cannon in the hub; 12.7 mm UBS and 7.62 mm ShKAS machine guns in the nose (the number varies with the series)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,8 m / 8,81 m', '9.8 m / 8.81 m') },
    ],
    sections: [
      {
        h: t('Ahşaptan bir avcı', 'A fighter made of wood'),
        p: [
          t(
            '1939’da Sovyet hükümeti aynı anda birkaç büroya yeni bir avcı ısmarladığında Lavoçkin, Gorbunov ve Gudkov’un I-301 tasarımı da yarışa girdi. Uçağın gövdesi ve kanadı “delta ağacı” denen malzemeden yapılıyordu: ince huş kaplamaları reçineyle emdirilip preste sertleştiriliyordu. Bu malzeme metal kadar kıt değildi ve yanmaya karşı da dayanıklıydı.',
            'When in 1939 the Soviet government ordered a new fighter from several bureaus at once, the I-301 design of Lavochkin, Gorbunov and Gudkov entered the competition too. The fuselage and wing were made of a material called “delta wood”: thin birch veneers were impregnated with resin and hardened in a press. It was not as scarce as metal and it also resisted fire.',
          ),
          t(
            'Ama malzeme ağırdı. Seri uçaklar prototipten daha ağır çıktı ve Yak-1 ile aynı motorla tırmanışta da dönüşte de geride kaldı. Kapağın arkasında kapakla aynı yükseklikte bir sırt uzanıyordu; radyatör kanadın altındaki karın teknesindeydi. Göbekten ateş eden 20 mm top ve burundaki makineliler güçlü bir silahlanma sayılırdı.',
            'But the material was heavy. The production aircraft came out heavier than the prototype, and with the same engine as the Yak-1 they fell behind it both in the climb and in the turn. Behind the canopy a spine ran at canopy height; the radiator sat in the ventral bath under the wing. The 20 mm cannon firing through the hub and the machine guns in the nose counted as strong armament.',
          ),
        ],
      },
      {
        h: t('Cephede ve La-5’e giden yol', 'At the front and the road to the La-5'),
        p: [
          t(
            'LaGG-3 1941 ve 1942’nin zor aylarında cephede yoğun kullanıldı. Sağlamdı, isabet alınca kolay tutuşmuyordu ve dalışta iyi hızlanıyordu; ama ağırlığı ve kumandalarının sertliği yüzünden pilotlar ondan pek hoşlanmadı. Adının baş harflerini “cilalı, garantili tabut” diye okuyan acı bir şaka da bu yüzden yayıldı. Gorbunov’un hafifletme çalışmalarıyla sonraki seriler biraz daha hızlı ve çevik oldu.',
            'The LaGG-3 was used heavily at the front in the hard months of 1941 and 1942. It was sturdy, did not catch fire easily when hit and picked up speed well in a dive; but because of its weight and stiff controls pilots did not much like it. That is why a bitter joke spread that read its initials as “varnished guaranteed coffin”. Gorbunov’s work to lighten it made the later series somewhat faster and more agile.',
          ),
          t(
            '1942’de Lavoçkin’in bürosu aynı gövdeye Şvetsov ASh-82 radyal motorunu taktı. Ortaya çıkan La-5 çok daha güçlüydü ve LaGG-3’ün yerini aldı; ondan da La-7 doğdu. LaGG-3’ün üretimi 1944’te bitti.',
            'In 1942 Lavochkin’s bureau fitted the Shvetsov ASh-82 radial engine to the same airframe. The resulting La-5 was far more powerful and took the LaGG-3’s place; the La-7 in turn grew out of it. LaGG-3 production ended in 1944.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dönüş avcısıdır ama Yak-1’den ağırdır: aynı motorla daha yavaş tırmanır ve daha geniş döner, dalışta ise sağlamdır. Göbekte 20 mm ShVAK, burnunda bir 12,7 mm UBS ve iki 7,62 mm ShKAS taşır. Kanat altına iki FAB-100 bombası ya da altı RS-82 roketi takılabilir.',
        'In the game it is a turn fighter but heavier than the Yak-1: with the same engine it climbs more slowly and turns wider, while it is sturdy in a dive. It carries a 20 mm ShVAK in the hub and one 12.7 mm UBS and two 7.62 mm ShKAS in the nose. Two FAB-100 bombs or six RS-82 rockets can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'b5n2',
    summary: t(
      'Donanmanın gemi taarruz uçağı: Pearl Harbor’da ve büyük uçak gemisi muharebelerinde torpido ve bomba taşıdı.',
      'The Navy’s carrier attack aircraft: it carried torpedoes and bombs at Pearl Harbor and in the great carrier battles.',
    ),
    lead: t(
      'Nakajima B5N (Donanma Tip 97 Gemi Taarruz Uçağı), savaşın ilk yıllarında Japon uçak gemilerinin torpido ve yatay bombardıman uçağıydı; Müttefikler ona “Kate” kod adını verdi. Üç kişilik, tek motorlu bu uçak hizmete girdiğinde dünyanın en gelişmiş gemi torpido uçaklarından biriydi. Pearl Harbor’da ve 1942’nin uçak gemisi muharebelerinde Amerikan donanmasına en ağır kayıpları verenlerden oldu.',
      'The Nakajima B5N (Navy Type 97 Carrier Attack Bomber) was the torpedo and level bomber of Japan’s aircraft carriers in the early years of the war; the Allies gave it the code name “Kate”. When it entered service this three-seat, single-engined aircraft was one of the most advanced carrier torpedo bombers in the world. At Pearl Harbor and in the carrier battles of 1942 it inflicted some of the heaviest losses on the American navy.',
    ),
    facts: [
      { k: K.first, v: t('Ocak 1937 (prototip)', 'January 1937 (prototype)') },
      { k: K.service, v: t('1937; B5N2 1939’dan', '1937; the B5N2 from 1939') },
      { k: K.maker, v: t('Nakajima; ayrıca Aichi ve Hiro Donanma Cephaneliği', 'Nakajima; also Aichi and the Hiro Naval Arsenal') },
      { k: K.built, v: t('1.149 (bütün sürümler)', '1,149 (all variants)') },
      { k: K.engine, v: t('Nakajima Sakae 11, 14 silindirli çift sıralı yıldız, 1.000 bg', 'Nakajima Sakae 11, 14-cylinder twin-row radial, 1,000 hp') },
      { k: K.speed, v: t('Yaklaşık 378 km/sa, 3.600 m’de', 'About 378 km/h at 3,600 m') },
      { k: K.guns, v: t('Arkada 1 × 7,7 mm Tip 92; gövde altında bir 800 kg’lık torpido ya da 800 kg’a kadar bomba', '1 × 7.7 mm Type 92 in the rear cockpit; one 800 kg torpedo or up to 800 kg of bombs under the fuselage') },
      { k: K.crew, v: t('3 (pilot, gözcü-bombacı, telsizci-nişancı)', '3 (pilot, observer-bomb aimer, radio operator-gunner)') },
      { k: K.size, v: t('15,52 m / 10,30 m', '15.52 m / 10.30 m') },
    ],
    sections: [
      {
        h: t('Tek kanatlı gemi taarruz uçağı', 'A monoplane carrier attack aircraft'),
        p: [
          t(
            'Donanma 1935’te çift kanatlı torpido uçaklarının yerine tek kanatlı bir gemi taarruz uçağı istedi. Nakajima’nın tasarımında iniş takımı toplanıyor, uzun kanat uçak gemisinde yer kaplamasın diye katlanıyordu. Prototip Ocak 1937’de uçtu ve uçak aynı yıl Tip 97 olarak kabul edildi.',
            'In 1935 the Navy asked for a monoplane carrier attack aircraft to replace its biplane torpedo bombers. Nakajima’s design had a retractable undercarriage and a long wing that folded to save space on the carrier. The prototype flew in January 1937 and the aircraft was accepted the same year as the Type 97.',
          ),
          t(
            'İlk sürüm B5N1 Çin’de kara hedeflerine karşı kullanıldı. Daha güçlü Sakae motorlu B5N2, 1939’dan sonra uçak gemilerindeki ana sürüm oldu. Uçak torpido taşıdığı gibi, gözcü-bombacının burnun altındaki pencereden nişan aldığı yatay bombardıman da yapabiliyordu.',
            'The first version, the B5N1, was used against land targets in China. The B5N2, with the more powerful Sakae engine, became the main carrier version from 1939. Besides torpedoes it could carry out level bombing, with the observer-bomb aimer sighting through a window under the nose.',
          ),
        ],
      },
      {
        h: t('Pearl Harbor ve uçak gemisi muharebeleri', 'Pearl Harbor and the carrier battles'),
        p: [
          t(
            '7 Aralık 1941’de Pearl Harbor’a saldıran ilk dalgada B5N2’ler torpidolarla ve yüksekten bırakılan 800 kg’lık zırh delici bombalarla zırhlıları vurdu. Bu bombalardan biri USS Arizona’nın cephaneliğini infilak ettirdi.',
            'On 7 December 1941, in the first wave of the attack on Pearl Harbor, B5N2s struck the battleships with torpedoes and with 800 kg armour-piercing bombs dropped from high altitude. One of these bombs detonated the magazine of USS Arizona.',
          ),
          t(
            '1942’de B5N’lerin torpidoları Mercan Denizi’nde USS Lexington’ın, Midway’de USS Yorktown’ın ve Santa Cruz’da USS Hornet’in batmasında payı olan isabetler aldı. Ama yavaş ve zırhsız uçak, Amerikan avcılarına ve uçaksavarına karşı ağır kayıp verdi; deneyimli mürettebatların yeri doldurulamadı.',
            'In 1942 B5N torpedoes scored hits that contributed to the loss of USS Lexington in the Coral Sea, USS Yorktown at Midway and USS Hornet at Santa Cruz. But the slow, unarmoured aircraft suffered heavy losses to American fighters and anti-aircraft fire, and its experienced crews could not be replaced.',
          ),
        ],
      },
      {
        h: t('Son yıllar', 'The last years'),
        p: [
          t(
            '1943’ten sonra uçak gemilerinde yerini daha hızlı Nakajima B6N Tenzan’a bıraktı. B5N’ler kara üslerinden denizaltı devriyesi ve eğitim için uçmayı sürdürdü, bir kısmına radar takıldı; savaşın son aylarında bazıları kamikaze saldırılarında kullanıldı.',
            'From 1943 it gave way on the carriers to the faster Nakajima B6N Tenzan. B5Ns went on flying from land bases on anti-submarine patrol and in training, some fitted with radar; in the last months of the war some were used in kamikaze attacks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: gövde altında iki 250 kg’lık ya da altı 60 kg’lık bomba, ağır bomba araştırmasıyla tek bir 800 kg’lık bomba taşır. Büyük kanadıyla bombardıman uçaklarına göre çok sıkı döner, ama yavaştır ve kendini arkadaki tek bir 7,7 mm tüfekle savunur. Zırhı ve depo koruması yoktur: avcılara karşı refakat ister.',
        'In the game it is a level bomber: it carries two 250 kg or six 60 kg bombs under the fuselage, or a single 800 kg bomb once heavy bombs are researched. Its large wing lets it turn very tightly for a bomber, but it is slow and defends itself with a single 7.7 mm gun in the rear. It has no armour and no tank protection, so it needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'd3a1',
    summary: t(
      'Pearl Harbor’ın pike bombardıman uçağı: sabit tekerlekli, eliptik kanatlı ve çok isabetli.',
      'The dive bomber of Pearl Harbor: fixed wheels, an elliptical wing and great accuracy.',
    ),
    lead: t(
      'Aichi D3A (Donanma Tip 99 Gemi Bombardıman Uçağı), savaşın ilk yıllarında Japon uçak gemilerinin pike bombardıman uçağıydı; Müttefikler ona “Val” kod adını verdi. Sabit iniş takımıyla eski görünürdü, ama dalışı çok isabetliydi ve bombasını bıraktıktan sonra şaşırtıcı ölçüde çevikti. Pearl Harbor’dan Hint Okyanusu’na ve Mercan Denizi’ne, savaşın ilk yılındaki bütün büyük uçak gemisi harekâtlarında yer aldı.',
      'The Aichi D3A (Navy Type 99 Carrier Bomber) was the dive bomber of Japan’s aircraft carriers in the early years of the war; the Allies gave it the code name “Val”. Its fixed undercarriage made it look dated, but its dive was very accurate and, once its bomb was gone, it was surprisingly agile. It took part in every major carrier operation of the war’s first year, from Pearl Harbor to the Indian Ocean and the Coral Sea.',
    ),
    facts: [
      { k: K.first, v: t('Ocak 1938 (prototip)', 'January 1938 (prototype)') },
      { k: K.service, v: t('1940', '1940') },
      { k: K.designer, v: t('Tokuichiro Goake', 'Tokuichiro Goake') },
      { k: K.maker, v: t('Aichi; sonraki sürümü Showa da üretti', 'Aichi; the later variant also built by Showa') },
      { k: K.built, v: t('Yaklaşık 1.500 (bütün sürümler)', 'About 1,500 (all variants)') },
      { k: K.engine, v: t('Mitsubishi Kinsei 43, 14 silindirli çift sıralı yıldız, 1.000 bg', 'Mitsubishi Kinsei 43, 14-cylinder twin-row radial, 1,000 hp') },
      { k: K.speed, v: t('Yaklaşık 389 km/sa, 3.000 m’de', 'About 389 km/h at 3,000 m') },
      { k: K.guns, v: t('Motor kaputunda 2 × 7,7 mm Tip 97, arkada 1 × 7,7 mm Tip 92; gövde altında 250 kg, kanat altında 2 × 60 kg bomba', '2 × 7.7 mm Type 97 above the engine, 1 × 7.7 mm Type 92 in the rear cockpit; a 250 kg bomb under the fuselage and 2 × 60 kg under the wings') },
      { k: K.crew, v: t('2 (pilot ve arka nişancı)', '2 (pilot and rear gunner)') },
      { k: K.size, v: t('14,37 m / 10,20 m', '14.37 m / 10.20 m') },
    ],
    sections: [
      {
        h: t('Sabit takım, eliptik kanat', 'Fixed gear, elliptical wing'),
        p: [
          t(
            'Donanma 1936’da çift kanatlı D1A’nın yerini alacak tek kanatlı bir gemi pike bombardıman uçağı istedi. Aichi’nin tasarımı, şirketin yakından tanıdığı Heinkel uçaklarını andıran eliptik bir kanat taşıyordu. İniş takımı sabit bırakıldı: toplanır takımın getireceği hız kazancı, ağırlığına ve karmaşıklığına değmeyecek kadar küçük görüldü.',
            'In 1936 the Navy asked for a monoplane carrier dive bomber to replace the D1A biplane. Aichi’s design had an elliptical wing recalling the Heinkel aircraft the company knew well. The undercarriage was left fixed: the speed a retractable gear would add was judged too small to be worth its weight and complexity.',
          ),
          t(
            'Prototip Ocak 1938’de uçtu; gücü yetersizdi ve yön kararlılığı zayıftı. Daha güçlü Kinsei motoru, büyütülen kanat ve dikey kuyruğun önüne eklenen uzun sırt yüzgeciyle bu kusurlar giderildi. Kanatların altındaki pike frenleri dalışta hızı sınırlıyordu. Donanma uçağı Tip 99 Gemi Bombardıman Uçağı olarak kabul etti.',
            'The prototype flew in January 1938; it was underpowered and directionally unstable. A more powerful Kinsei engine, a larger wing and a long dorsal fin ahead of the tail cured these faults. Dive brakes under the wings held the speed down in the dive. The Navy accepted the aircraft as the Type 99 Carrier Bomber.',
          ),
        ],
      },
      {
        h: t('Pearl Harbor’dan Hint Okyanusu’na', 'From Pearl Harbor to the Indian Ocean'),
        p: [
          t(
            '7 Aralık 1941’de Pearl Harbor’a saldıran iki dalganın ikisinde de D3A’lar vardı; hava meydanlarını ve limandaki gemileri bombaladılar. Nisan 1942’de Hint Okyanusu’nda çok deneyimli mürettebatlarıyla İngiliz ağır kruvazörleri Cornwall ile Dorsetshire’ı ve uçak gemisi Hermes’i batırdılar; bu saldırılarda bombaların büyük çoğunluğu hedefini buldu.',
            'D3As flew in both waves of the attack on Pearl Harbor on 7 December 1941, bombing the airfields and the ships in the harbour. In the Indian Ocean in April 1942 their highly experienced crews sank the British heavy cruisers Cornwall and Dorsetshire and the aircraft carrier Hermes; in these attacks the great majority of the bombs found their targets.',
          ),
          t(
            'Mercan Denizi, Midway ve Solomon Adaları çevresindeki uçak gemisi muharebelerinde de ana pike bombardıman uçağıydı. Ama bu muharebelerde kayıplar ağır oldu: zırhsız ve depoları korumasız D3A, avcılara ve yoğun uçaksavar ateşine karşı çok dayanıksızdı ve deneyimli mürettebatların yeri doldurulamadı.',
            'It was also the main dive bomber in the carrier battles of the Coral Sea, Midway and the Solomon Islands. But losses in those battles were heavy: with no armour and unprotected tanks, the D3A was very vulnerable to fighters and heavy anti-aircraft fire, and its experienced crews could not be replaced.',
          ),
        ],
      },
      {
        h: t('Son yıllar', 'The last years'),
        p: [
          t(
            'Daha güçlü motorlu ve daha çok yakıt taşıyan D3A2, 1942’de hizmete girdi. 1943’ten sonra büyük uçak gemilerinde yerini çok daha hızlı Yokosuka D4Y Suisei’ye bıraktı; D3A küçük gemilerde ve kara üslerinde uçmayı sürdürdü. Savaşın son yılında birçoğu kamikaze saldırılarında kullanıldı.',
            'The D3A2, with a more powerful engine and more fuel, entered service in 1942. From 1943 it gave way on the large carriers to the much faster Yokosuka D4Y Suisei; the D3A went on flying from smaller ships and land bases. In the last year of the war many were used in kamikaze attacks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır: kanat altındaki frenlerle yaklaşık 65 derece dalar ve bombasını yaklaşık 600 m’de bırakır. Gövde altında 250 kg’lık bir bomba, kanat altında iki 60 kg’lık bomba taşır. Hafiftir; bir bombardıman uçağına göre çok sıkı döner. Ama yavaştır, zırhı ve sızdırmaz deposu yoktur: birkaç isabet yeter. Kendini iki 7,7 mm makineli ve arka nişancının tek tüfeğiyle savunur; avcılara karşı refakat ister.',
        'In the game it is a dive bomber: with its underwing brakes it dives at about 65 degrees and releases at about 600 m. It carries a 250 kg bomb under the fuselage and two 60 kg bombs under the wings. It is light; for a bomber it turns very tightly. But it is slow and has no armour and no self-sealing tanks, so a few hits are enough. It defends itself with two 7.7 mm machine guns and the rear gunner’s single gun, and needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'ki21',
    summary: t(
      'Ordunun ilk modern ağır bombardıman uçağı: Çin’de ve Pasifik savaşının ilk aylarında Japon bombardıman filosunun bel kemiği.',
      'The Army’s first modern heavy bomber: the backbone of the Japanese bomber force in China and in the first months of the Pacific War.',
    ),
    lead: t(
      'Mitsubishi Ki-21 (Ordu Tip 97 Ağır Bombardıman Uçağı), Japon İmparatorluk Ordusu’nun çift motorlu, yedi kişiye kadar mürettebatlı bombardıman uçağıydı; Müttefikler ona “Sally” kod adını verdi. Ordunun ölçüsünde “ağır” sayılsa da gövdedeki bölmesi en çok 1.000 kg bomba alıyordu. Çin’de, Nomonhan’da ve 1941 sonunda Filipinler’den Burma’ya uzanan ilk saldırılarda kullanıldı; 1942’den sonra hızla eskidi, ama savaşın sonuna dek nakliye, eğitim ve özel görevlerde uçtu.',
      'The Mitsubishi Ki-21 (Army Type 97 Heavy Bomber) was the Imperial Japanese Army’s twin-engined bomber with a crew of up to seven; the Allies gave it the code name “Sally”. Although “heavy” by the Army’s standards, its fuselage bay held at most 1,000 kg of bombs. It was used in China, at Nomonhan and in the first attacks at the end of 1941, from the Philippines to Burma; after 1942 it quickly became obsolete, but it flew in transport, training and special roles until the end of the war.',
    ),
    facts: [
      { k: K.first, v: t('18 Aralık 1936 (prototip)', '18 December 1936 (prototype)') },
      { k: K.maker, v: t('Mitsubishi; ayrıca Nakajima', 'Mitsubishi; also Nakajima') },
      { k: K.built, v: t('2.064 (bütün sürümler)', '2,064 (all versions)') },
      { k: K.engine, v: t('2 × Nakajima Ha-5 Kai, 14 silindirli çift sıralı yıldız, her biri 850 bg', '2 × Nakajima Ha-5 Kai, 14-cylinder twin-row radial, 850 hp each') },
      { k: K.speed, v: t('432 km/sa, 4.000 m’de', '432 km/h at 4,000 m') },
      { k: K.guns, v: t('6 × 7,7 mm Tip 89 (burun, sırt, karın, iki yan, kuyrukta uzaktan kumandalı); 1.000 kg bomba', '6 × 7.7 mm Type 89 (nose, dorsal, ventral, two beam, remotely controlled tail gun); 1,000 kg of bombs') },
      { k: K.crew, v: t('5–7', '5–7') },
      { k: K.size, v: t('22,50 m / 16,00 m', '22.50 m / 16.00 m') },
    ],
    sections: [
      {
        h: t('Ordunun yeni bombardıman uçağı', 'A new bomber for the Army'),
        p: [
          t(
            'Ordu 1936’da en az dört kişilik, 400 km/sa hızlı, beş saat havada kalabilen ve 750 kg bomba taşıyan bir bombardıman uçağı istedi. Mitsubishi’nin tasarımı Nakajima Ki-19’u geride bıraktı ve Kasım 1937’de üretime alındı. İlk seri uçaklar Ağustos 1938’de birliklere girmeye başladı.',
            'In 1936 the Army asked for a bomber with a crew of at least four, a top speed of 400 km/h, an endurance of five hours and a bomb load of 750 kg. Mitsubishi’s design beat the Nakajima Ki-19 and was ordered into production in November 1937. The first production aircraft began to enter service in August 1938.',
          ),
        ],
      },
      {
        h: t('Çin ve Nomonhan', 'China and Nomonhan'),
        p: [
          t(
            'Ki-21 1938 sonbaharından itibaren Çin’de, 60. Sentai ile refakatsiz, uzun menzilli saldırılarda kullanıldı; aynı görevlerde uçan İtalyan yapımı BR.20’lerden daha başarılı oldu. 61. Sentai’nin Ki-21’leri Haziran–Temmuz 1939’da Nomonhan’da Sovyet ve Moğol kuvvetlerine karşı yoğun biçimde uçtu.',
            'From the autumn of 1938 the Ki-21 flew long-range, unescorted missions in China with the 60th Sentai; it proved more successful than the Italian-built BR.20s flying the same missions. The Ki-21s of the 61st Sentai were used heavily against Soviet and Mongolian forces at Nomonhan in June–July 1939.',
          ),
          t(
            'İlk savaş kayıpları silahın azlığını ve sızdırmaz depo eksikliğini gösterdi. Ki-21-Ib’de tüfek sayısı beşe çıktı; kuyruğa uzaktan kumandalı bir tüfek kondu, yatay kuyruk ve flaplar büyüdü, depolar lastik levhalarla kısmen korundu. Ki-21-Ic altıncı tüfeği, arka bölmede 500 litrelik ek depoyu ve daha büyük ana tekerlekleri getirdi.',
            'The first combat losses showed that it had too few guns and no self-sealing tanks. On the Ki-21-Ib the number of guns rose to five; a remotely controlled gun was fitted in the tail, the tailplane and flaps were enlarged, and the tanks were partly protected with rubber sheets. The Ki-21-Ic added a sixth gun, a 500-litre auxiliary tank in the rear bay and larger main wheels.',
          ),
        ],
      },
      {
        h: t('Pasifik savaşı', 'The Pacific War'),
        p: [
          t(
            '8 Aralık 1941’de Tayvan’dan kalkan Ki-21’ler Filipinler’i, Çinhindi’nden kalkanlar Malaya’daki meydanları bombaladı. Aralık 1941 ve 1942 başında Burma üstünde P-40’lara ve Hurricane’lere karşı ağır kayıplar verdi. 1942’de tasarımın hızla eskidiği anlaşıldı: 1.500 bg’lik Ha-101 motorlu Ki-21-II geldi, Ha-5 motorlu ilk sürümler eğitime ve ikinci hat görevlerine çekildi.',
            'On 8 December 1941 Ki-21s from Taiwan bombed the Philippines, while those from Indochina attacked airfields in Malaya. Over Burma in December 1941 and early 1942 they suffered heavy losses to P-40s and Hurricanes. By 1942 it was clear that the design was quickly becoming obsolete: the Ki-21-II with 1,500 hp Ha-101 engines followed, and the early Ha-5-engined versions were moved to training and second-line duties.',
          ),
          t(
            'Tayland 1940’ta dokuz Ki-21 satın aldı. Bir kısım Ki-21-I silahları sökülerek Dai Nippon Koku için MC-21 nakliye uçağına çevrildi. 24 Mayıs 1945 gecesi her birinde 14 komando taşıyan on iki Ki-21-II Okinawa’daki Yontan meydanına indirme yapmaya çalıştı; yalnız biri sağlam indi, ama komandolar 265.000 litre yakıtı ve dokuz uçağı yok etti.',
            'Thailand bought nine Ki-21s in 1940. A number of Ki-21-Is were disarmed and converted into MC-21 transports for Dai Nippon Koku. On the night of 24 May 1945, twelve Ki-21-IIs, each carrying 14 commandos, tried to land on Yontan airfield on Okinawa; only one landed intact, but the commandos destroyed 70,000 US gallons of fuel and nine aircraft.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: gövdedeki bölmede on altı 50 kg’lık, sekiz 100 kg’lık ya da iki 250 kg’lık bomba taşır; ağır bomba araştırmasıyla dört 250 kg’lık bomba da alır. Burunda, sırtta, karında, iki yanda ve kuyrukta birer 7,7 mm tüfekle kendini savunur. Dönemine göre hızlı ve hafiftir, bir bombardıman uçağına göre sıkı döner; ama zırhı azdır ve tüfekleri küçük çaplıdır, avcılara karşı refakat ister.',
        'In the game it is a level bomber: its fuselage bay carries sixteen 50 kg, eight 100 kg or two 250 kg bombs, and with the heavy-bomb research it can also take four 250 kg bombs. It defends itself with a 7.7 mm gun each in the nose, dorsal, ventral, two beam and tail positions. For its time it is fast and light and turns tightly for a bomber, but it has little armour and small-calibre guns, and it needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'ki51',
    summary: t(
      'Ordunun iki kişilik saldırı uçağı: sabit tekerlekli, zırhlı ve cephenin hemen gerisindeki bozuk pistlerden kalkabilen.',
      'The Army’s two-seat assault aircraft: fixed wheels, armour, and able to fly from rough strips just behind the front.',
    ),
    lead: t(
      'Mitsubishi Ki-51 (Ordu Tip 99 Saldırı Uçağı), Japon İmparatorluk Ordusu’nun iki kişilik, tek motorlu yakın destek uçağıydı; Müttefikler ona “Sonia” kod adını verdi. Sabit iniş takımlı, sağlam ve alçakta çevik bu uçak, başka uçakların kullanamayacağı kadar bozuk pistlerden kalkabiliyordu. Çin’den Burma’ya, Yeni Gine’ye ve Filipinler’e, ordunun savaştığı her yerde kullanıldı; aynı uçak keşif uçağı olarak da uçtu.',
      'The Mitsubishi Ki-51 (Army Type 99 Assault Plane) was the Imperial Japanese Army’s two-seat, single-engined close-support aircraft; the Allies gave it the code name “Sonia”. With a fixed undercarriage, it was sturdy, agile at low level and able to fly from strips too rough for many other aircraft. It was used wherever the Army fought, from China to Burma, New Guinea and the Philippines, and the same aircraft also flew as a reconnaissance plane.',
    ),
    facts: [
      { k: K.first, v: t('1939 ortası (prototip)', 'Mid-1939 (prototype)') },
      { k: K.maker, v: t('Mitsubishi; ayrıca Tachikawa Ordu Hava Cephaneliği', 'Mitsubishi; also the Tachikawa Army Air Arsenal') },
      { k: K.built, v: t('Yaklaşık 2.385', 'About 2,385') },
      { k: K.engine, v: t('Mitsubishi Ha-26-II, 14 silindirli çift sıralı yıldız, yaklaşık 940 bg', 'Mitsubishi Ha-26-II, 14-cylinder twin-row radial, about 940 hp') },
      { k: K.speed, v: t('424 km/sa, 3.000 m’de', '424 km/h at 3,000 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 7,7 mm Tip 89 (sonraki uçaklarda 12,7 mm Ho-103), arkada 1 × 7,7 mm Te-4; 200 kg bomba', '2 × 7.7 mm Type 89 in the wings (12.7 mm Ho-103 on later aircraft), 1 × 7.7 mm Te-4 in the rear cockpit; 200 kg of bombs') },
      { k: K.crew, v: t('2 (pilot ve arka nişancı)', '2 (pilot and rear gunner)') },
      { k: K.size, v: t('12,10 m / 9,21 m', '12.10 m / 9.21 m') },
    ],
    sections: [
      {
        h: t('Ki-30’un küçük kardeşi', 'A smaller relative of the Ki-30'),
        p: [
          t(
            'Ordunun saldırı uçağı üzerindeki çalışmalar 1937 sonunda başladı; uçak hafif bombardıman uçağı Ki-30’dan türetildi. Mitsubishi’nin tasarımı Ki-30’un daha küçük bir sürümüne benziyordu, ama kanat gövdenin altına indirildi; böylece sabit iniş takımı kısaldı. İlk iki prototip Haziran ve Ağustos 1939’da tamamlandı.',
            'Work on the Army’s assault aircraft began at the end of 1937; it was derived from the Ki-30 light bomber. Mitsubishi’s design looked like a smaller Ki-30, but the wing was moved down to the bottom of the fuselage, which shortened the fixed undercarriage. The first two prototypes were completed in June and August 1939.',
          ),
          t(
            'Deneme uçaklarından sonra motorun ve kabinin altına ince çelik zırh eklendi: dönemin Japon uçakları için alışılmadık bir korumaydı. Arka kabine fotoğraf makinesi takılabiliyordu; aynı uçak hem saldırı hem keşif için kullanıldı.',
            'After the service-test aircraft, thin steel armour was added under the engine and the cockpit, unusual protection for a Japanese aircraft of the time. A camera could be fitted in the rear cockpit, and the same aircraft was used for both assault and reconnaissance.',
          ),
        ],
      },
      {
        h: t('Ordunun yakın destek uçağı', 'The Army’s close-support aircraft'),
        p: [
          t(
            'Ki-51 önce Çin’de, sonra Malaya’da, Burma’da, Endonezya’da, Yeni Gine’de ve Filipinler’de kara birliklerine yakın destek verdi. Kısa ve bozuk pistlerden kalkabildiği için cephenin hemen gerisindeki küçük meydanlardan uçabiliyordu. Sonraki uçaklarda kanattaki 7,7 mm’liklerin yerini 12,7 mm’likler aldı; bunun dışında uçak savaş boyunca pek değişmedi.',
            'The Ki-51 gave close support to ground troops first in China, then in Malaya, Burma, Indonesia, New Guinea and the Philippines. Because it could use short, rough strips, it could fly from small airfields just behind the front. On later aircraft the 7.7 mm wing guns gave way to 12.7 mm guns; otherwise the aircraft changed little during the war.',
          ),
          t(
            'Savaşın son aylarında kalan Ki-51’ler gövde altında 250 kg’lık bombayla kamikaze saldırılarında kullanıldı. 6 Ağustos 1945’te Bali açıklarında kaybolan Amerikan denizaltısı USS Bullhead’in, bir Ki-51’in bombalarıyla battığı düşünülür.',
            'In the last months of the war the surviving Ki-51s were used in kamikaze attacks with a 250 kg bomb under the fuselage. The American submarine USS Bullhead, lost off Bali on 6 August 1945, is thought to have been sunk by the bombs of a Ki-51.',
          ),
        ],
      },
      {
        h: t('Savaştan sonra', 'After the war'),
        p: [
          t(
            'Ele geçirilen Ki-51’ler savaştan sonra da uçtu. Endonezya’nın bağımsızlık savaşında 29 Temmuz 1947’de bir Ki-51, iki eğitim uçağıyla birlikte Hollanda mevzilerini bombaladı. Çin’de komünistlerin ele geçirdiği Ki-51’lerin sonuncuları 1953’te hizmetten çekildi. Bugün ayakta kalan tek tam Ki-51, Endonezya’daki Dirgantara Mandala Müzesi’ndedir.',
            'Captured Ki-51s went on flying after the war. In Indonesia’s war of independence, on 29 July 1947, a Ki-51 and two trainers bombed Dutch positions. In China the last of the Ki-51s captured by the Communists were retired in 1953. The only complete surviving Ki-51 is today in the Dirgantara Mandala Museum in Indonesia.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki kişilik taarruz uçağıdır: alçaktan kanatlarındaki iki 7,7 mm makineli ve bombalarla saldırır, pike freni olmadan yaklaşık 50 derecelik sığ bir dalışla da bomba bırakabilir. Kanat altında dört 50 kg’lık ya da iki 100 kg’lık, gövde altında tek bir 250 kg’lık bomba taşır. Hafif zırhı ve arka nişancısı vardır, ama Il-2 kadar dayanıklı değildir. Yavaştır; avcılara karşı refakat ister.',
        'In the game it is a two-seat ground-attack aircraft: it attacks from low level with its two 7.7 mm wing guns and bombs, and without dive brakes it can also bomb from a shallow dive of about 50 degrees. It carries four 50 kg or two 100 kg bombs under the wings, or a single 250 kg bomb under the fuselage. It has light armour and a rear gunner, but it is not as tough as the Il-2. It is slow and needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'ki43',
    summary: t(
      'Ordunun “Hayabusa”sı: çok hafif, çok çevik, ama yalnız iki makineli tüfekli.',
      'The Army’s “Hayabusa”: very light, very agile, but armed with only two machine guns.',
    ),
    lead: t(
      'Nakajima Ki-43 Hayabusa (“gökdoğan”), Japon İmparatorluk Ordusu’nun savaş boyunca en çok kullandığı avcıdır; Müttefikler ona “Oscar” kod adını verdi. Son derece hafif ve çevikti; Müttefik pilotlar onu sık sık donanmanın Sıfır’ıyla karıştırdı. Zayıf silahı, zırhsızlığı ve sızdırmaz deposunun olmayışı ise baştan beri en büyük eksiğiydi.',
      'The Nakajima Ki-43 Hayabusa (“peregrine falcon”) was the fighter the Imperial Japanese Army used most throughout the war; the Allies gave it the code name “Oscar”. It was extremely light and agile, and Allied pilots often mistook it for the navy’s Zero. Its weak armament, lack of armour and lack of self-sealing tanks were its greatest shortcomings from the start.',
    ),
    facts: [
      { k: K.first, v: t('Ocak 1939 başı (prototip)', 'Early January 1939 (prototype)') },
      { k: K.service, v: t('Ekim 1941', 'October 1941') },
      { k: K.designer, v: t('Hideo Itokawa', 'Hideo Itokawa') },
      { k: K.maker, v: t('Nakajima; sonraki sürümleri Tachikawa da üretti', 'Nakajima; later variants also built by Tachikawa') },
      { k: K.built, v: t('5.919 (bütün sürümler); 716’sı Ki-43-I', '5,919 (all variants), of which 716 were Ki-43-I') },
      { k: K.engine, v: t('Nakajima Ha-25 (Ordu Tip 99), 14 silindirli çift sıralı yıldız, yaklaşık 950 bg', 'Nakajima Ha-25 (Army Type 99), 14-cylinder twin-row radial, about 950 hp') },
      { k: K.speed, v: t('Yaklaşık 495 km/sa, 4.000 m’de', 'About 495 km/h at 4,000 m') },
      { k: K.guns, v: t('Motor kaputunda 2 × 12,7 mm Ho-103 makineli (Ki-43-I Hei); ilk üretimde 2 × 7,7 mm Tip 89', '2 × 12.7 mm Ho-103 machine guns above the engine (Ki-43-I Hei); 2 × 7.7 mm Type 89 on the first production aircraft') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,44 m / 8,83 m', '11.44 m / 8.83 m') },
    ],
    sections: [
      {
        h: t('Ki-27’nin yerine', 'Replacing the Ki-27'),
        p: [
          t(
            'Ordu, 1937’de sabit iniş takımlı Ki-27’nin yerini alacak avcıyı yalnız Nakajima’dan istedi: daha hızlı ve daha uzun menzilli olacak, ama Ki-27 kadar çevik dönecekti. İniş takımı toplanan prototip Ocak 1939’da uçtu ve pilotları hayal kırıklığına uğrattı: ağırdı ve Ki-27 kadar iyi dönemiyordu.',
            'In 1937 the Army asked Nakajima alone for a fighter to replace the fixed-undercarriage Ki-27: it was to be faster and longer-ranged, yet turn as nimbly as the Ki-27. The prototype, with a retractable undercarriage, flew in January 1939 and disappointed its pilots: it was heavy and could not turn as well as the Ki-27.',
          ),
          t(
            'Nakajima uçağı hafifletti ve dönüşte açılan “kelebek” savaş flaplarını ekledi. Bu flaplarla Ki-43 çok sıkı dönebiliyordu; Ordu onu 1941’de Tip 1 Avcı olarak kabul etti ve ona Hayabusa adını verdi.',
            'Nakajima lightened the aircraft and added “butterfly” combat flaps that were lowered in a turn. With them the Ki-43 could turn very tightly; the Army accepted it in 1941 as the Type 1 Fighter and gave it the name Hayabusa.',
          ),
        ],
      },
      {
        h: t('Malaya ve Burma üzerinde', 'Over Malaya and Burma'),
        p: [
          t(
            'Aralık 1941’de savaş Pasifik’e yayıldığında Hayabusa ile donatılmış yalnız iki alay vardı: 59. ve 64. Sentai. Malaya, Sumatra, Cava ve Burma üzerinde Buffalo ve Hurricane’lerle karşılaştılar; çevik Hayabusa dönüş dalaşında onlara üstün geldi. 64. Sentai’nin komutanı Tateo Kato, Mayıs 1942’de düşürülene kadar Japonya’nın en ünlü avcı pilotlarından biri oldu.',
            'When the war spread to the Pacific in December 1941 only two regiments flew the Hayabusa: the 59th and 64th Sentai. Over Malaya, Sumatra, Java and Burma they met Buffaloes and Hurricanes, and the nimble Hayabusa had the better of them in turning fights. Tateo Kato, commander of the 64th Sentai, became one of Japan’s most famous fighter pilots before he was shot down in May 1942.',
          ),
          t(
            'İlk uçaklarda kanat, sert dalış çıkışlarında zayıf kalıyordu; birkaç kazadan sonra güçlendirildi.',
            'On the first aircraft the wing proved weak in hard dive pull-outs; after several accidents it was strengthened.',
          ),
        ],
      },
      {
        h: t('Savaşın sonuna kadar', 'To the end of the war'),
        p: [
          t(
            'Daha güçlü motorlu, üç palalı pervaneli Ki-43-II 1942’nin sonunda geldi; pilot zırhı ve depo koruması ancak bu sürümle eklendi. Silahı ise hiç değişmedi: iki 12,7 mm makineli, 1943’ten sonra karşısına çıkan sağlam Amerikan avcılarına ve bombardıman uçaklarına karşı yetersizdi. Hızı da yeni rakiplerinin çok gerisindeydi.',
            'The Ki-43-II, with a more powerful engine and a three-bladed propeller, arrived at the end of 1942; pilot armour and tank protection came only with this version. The armament never changed: two 12.7 mm machine guns were not enough against the sturdy American fighters and bombers it faced from 1943. It was also far slower than its new opponents.',
          ),
          t(
            'Yine de Ordu’nun en çok üretilen avcısı oldu ve yerine geçecek uçaklar yetişmediği için savaşın son gününe kadar cephede kaldı; son aylarda birçoğu kamikaze saldırılarında kullanıldı.',
            'Even so it was the Army’s most-produced fighter, and because its replacements were slow to arrive it stayed at the front until the last day of the war; in the final months many were used in kamikaze attacks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda çok hafif bir dönüş avcısıdır: alçak hızda Sıfır’dan bile sıkı döner ve çabuk tırmanır. Silahı zayıftır: pervanenin arasından ateş eden iki 12,7 mm makineli. Zırhı ve sızdırmaz deposu yoktur; birkaç isabet yeter. Yavaştır, dalışta hız sınırı düşüktür ve karbüratörlü motoru eksi G’de bir an kesilir. Kanat altına iki atılabilir yakıt tankı takılabilir.',
        'In the game it is a very light turn fighter: at low speed it turns even tighter than the Zero, and it climbs quickly. Its armament is weak: two 12.7 mm machine guns firing through the propeller. It has no armour and no self-sealing tanks, so a few hits are enough. It is slow, its speed limit in a dive is low, and its carburetted engine cuts out for a moment under negative g. Two drop tanks can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'spitfire5',
    summary: t(
      'Bf 109 F’ye yanıt olarak çıkarılan, en çok üretilen Spitfire sürümü.',
      'The most-produced Spitfire, rushed out as the answer to the Bf 109 F.',
    ),
    lead: t(
      'Spitfire Mk V, 1941’de Bf 109 F’ye yetişebilmek için Mk I ve Mk II gövdesine daha güçlü Merlin 45 motoru takılarak hızla üretildi. Geçici bir çözüm olarak düşünülmüştü, ama yaklaşık 6.500 adetle en çok üretilen Spitfire sürümü oldu. Malta’dan Kuzey Afrika’ya, yurt dışında savaşan ilk Spitfire’lar Mk V’lerdi.',
      'The Spitfire Mk V was rushed out in 1941 by fitting the more powerful Merlin 45 to the Mk I and Mk II airframe, so as to keep pace with the Bf 109 F. It was meant as a stopgap, but at about 6,500 built it became the most-produced Spitfire version. The first Spitfires to fight overseas, from Malta to North Africa, were Mk Vs.',
    ),
    facts: [
      { k: K.service, v: t('1941 başı', 'Early 1941') },
      { k: K.designer, v: t('Joseph Smith’in Supermarine ekibi', 'Joseph Smith’s Supermarine team') },
      { k: K.maker, v: t('Supermarine; Castle Bromwich ve Westland', 'Supermarine; Castle Bromwich and Westland') },
      { k: K.built, v: t('Yaklaşık 6.500 Mk V', 'About 6,500 Mk Vs') },
      { k: K.engine, v: t('Rolls-Royce Merlin 45, V12, tek kademeli kompresör, yaklaşık 1.450 bg', 'Rolls-Royce Merlin 45, V12 with single-stage supercharger, about 1,450 hp') },
      { k: K.speed, v: t('Yaklaşık 595 km/sa, 5.900 m’de', 'About 595 km/h at 5,900 m') },
      { k: K.guns, v: t('2 × 20 mm Hispano top ve 4 × 7,7 mm Browning makineli tüfek', '2 × 20 mm Hispano cannon and 4 × .303 in Browning machine guns') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,23 m (kırpık kanatlılarda 9,93 m) / 9,12 m', '11.23 m (9.93 m with clipped wings) / 9.12 m') },
    ],
    sections: [
      {
        h: t('Geçici bir çözüm', 'A stopgap'),
        p: [
          t(
            '1941 başında Luftwaffe’nin yeni Bf 109 F’si Spitfire Mk I ve II’den üstündü. Asıl yanıt olarak daha büyük değişiklikler planlanıyordu, ama zaman yoktu: var olan gövdeye daha güçlü Merlin 45 takıldı ve Mk V çıktı. Vb sürümünde kanatlarda iki 20 mm Hispano topu ve dört makineli tüfek vardı; topların gücü Mk I’in sekiz makineli tüfeğine göre büyük bir sıçramaydı.',
            'In early 1941 the Luftwaffe’s new Bf 109 F outclassed the Spitfire Mk I and II. Bigger changes were planned as the real answer, but there was no time: the more powerful Merlin 45 went into the existing airframe and the Mk V was born. The Vb had two 20 mm Hispano cannon and four machine guns in the wings, a great step in hitting power over the eight machine guns of the Mk I.',
          ),
          t(
            'Merlin’in eksi G’de kesilmesi, 1941’de mühendis Beatrice Shilling’in karbüratöre eklediği küçük bir delikli pulla büyük ölçüde azaltıldı; pilotlar buna “Miss Shilling’in deliği” dedi. Sorun tümüyle ancak sonraki basınçlı karbüratörlerle çözüldü.',
            'The Merlin’s negative-g cut-out was largely cured in 1941 by a small restrictor that engineer Beatrice Shilling added to the carburettor; pilots called it “Miss Shilling’s orifice”. The problem only went away entirely with the pressure carburettors that came later.',
          ),
        ],
      },
      {
        h: t('Fw 190 sürprizi', 'The Fw 190 shock'),
        p: [
          t(
            '1941 sonbaharında Manş üzerinde beliren Focke-Wulf Fw 190, Spitfire Mk V’ten hızlıydı, daha iyi tırmanıyor ve çok daha çabuk yuvarlanıyordu. RAF bu üstünlüğü bir yıl kadar çekti; yanıt, iki kademeli kompresörlü Merlin 61’li Spitfire Mk IX oldu. Alçak irtifada yuvarlanmayı iyileştirmek için bazı Mk V’lerin kanat uçları kırpıldı.',
            'The Focke-Wulf Fw 190, which appeared over the Channel in the autumn of 1941, was faster than the Spitfire Mk V, climbed better and rolled much faster. The RAF suffered under this for about a year; the answer was the Spitfire Mk IX with the two-stage Merlin 61. Some Mk Vs had their wingtips clipped to improve their roll at low level.',
          ),
        ],
      },
      {
        h: t('Malta’dan Kuzey Afrika’ya', 'From Malta to North Africa'),
        p: [
          t(
            '1942’de kuşatma altındaki Malta’ya Spitfire Mk V’ler uçak gemilerinden kaldırılarak ulaştırıldı. Toza karşı burnun altına büyük bir hava filtresi takılan Mk V’ler Kuzey Afrika’da, İtalya’da ve Uzak Doğu’da savaştı; ABD Ordusu Hava Kuvvetleri’nin bazı birlikleri ve Sovyetler Birliği de Mk V kullandı.',
            'In 1942 Spitfire Mk Vs reached besieged Malta by flying off aircraft carriers. With a large air filter under the nose against the dust, Mk Vs fought in North Africa, Italy and the Far East; some US Army Air Forces groups and the Soviet Union flew Mk Vs too.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda alçak ve orta irtifada çok iyi bir dönüş avcısıdır; iki 20 mm topu onu Mk I’den çok daha öldürücü yapar. Tek kademeli kompresörü yüksekte güç kaybettirir. Merlin’in eksi G’de kesilmesi azalmıştır ama tümüyle kalkmamıştır.',
        'In the game it is a very good turn fighter at low and medium altitude, and its two 20 mm cannon make it far deadlier than the Mk I. Its single-stage supercharger loses power high up. The Merlin’s negative-g cut-out is reduced but not entirely gone.',
      ),
    ],
  },
  {
    id: 'whirlwind1',
    summary: t(
      'RAF’ın ilk tek kişilik, çift motorlu, toplu avcısı: burnunda dört 20 mm topla döneminin en ağır silahlı avcısı.',
      'The RAF’s first single-seat, twin-engined, cannon-armed fighter: with four 20 mm cannon in its nose, the most heavily armed fighter of its day.',
    ),
    lead: t(
      'Westland Whirlwind, 1938’de ilk uçtuğunda dünyanın en hızlı savaş uçaklarından biriydi ve burnundaki dört 20 mm Hispano topuyla en ağır silahlı avcıydı. İnce gövdesi, iki Rolls-Royce Peregrine motoru ve dünyanın ilk tam damla kanopilerinden biriyle ileri bir tasarımdı. Ama Peregrine’in üretimi Merlin uğruna durunca uçak da yarıda kaldı: yalnız 114 Whirlwind yapıldı.',
      'When it first flew in 1938, the Westland Whirlwind was one of the fastest combat aircraft in the world and, with four 20 mm Hispano cannon in its nose, the most heavily armed fighter. With its slim fuselage, two Rolls-Royce Peregrine engines and one of the world’s first full bubble canopies, it was an advanced design. But when the Peregrine was dropped in favour of the Merlin, the aircraft was cut short too: only 114 Whirlwinds were built.',
    ),
    facts: [
      { k: K.first, v: t('11 Ekim 1938 (prototip L6844)', '11 October 1938 (prototype L6844)') },
      { k: K.service, v: t('Haziran 1940; 263. Filo Aralık 1940’ta harekâta hazır', 'June 1940; No. 263 Squadron operational in December 1940') },
      { k: K.designer, v: t('W. E. W. “Teddy” Petter (Westland)', 'W. E. W. “Teddy” Petter (Westland)') },
      { k: K.maker, v: t('Westland Aircraft', 'Westland Aircraft') },
      { k: K.built, v: t('114 (iki prototip ve 112 seri üretim)', '114 (two prototypes and 112 production aircraft)') },
      { k: K.engine, v: t('2 × Rolls-Royce Peregrine I, V12, her biri 885 bg', '2 × Rolls-Royce Peregrine I, V12, 885 hp each') },
      { k: K.speed, v: t('Yaklaşık 580 km/sa, 4.600 m’de', 'About 580 km/h at 4,600 m') },
      { k: K.guns, v: t('Burunda 4 × 20 mm Hispano-Suiza HS.404 top; 1942 yazından iki 250 ya da 500 lb bomba', 'Four 20 mm Hispano-Suiza HS.404 cannon in the nose; from summer 1942, two 250 or 500 lb bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('13,72 m / 9,83 m', '13.72 m / 9.83 m') },
    ],
    sections: [
      {
        h: t('Toplu bir avcı', 'A cannon fighter'),
        p: [
          t(
            'Hava Bakanlığı 1935’te F.37/35 şartnamesiyle toplarla donatılmış bir avcı istedi. Westland’de yeni başa geçen W. E. W. “Teddy” Petter’in ekibi iki Peregrine motorlu, ince gövdeli, tek kişilik bir uçak tasarladı. Dört 20 mm top burunda toplandı: kanat silahları gibi belli bir uzaklıkta kesişecek biçimde ayarlanmaları gerekmedi.',
            'In 1935 the Air Ministry asked for a cannon-armed fighter with specification F.37/35. At Westland, the team now led by W. E. W. “Teddy” Petter designed a slim, single-seat aircraft with two Peregrine engines. The four 20 mm cannon were grouped in the nose, so unlike wing guns they did not have to be set to converge at a chosen distance.',
          ),
          t(
            'Radyatörler sürüklemeyi azaltmak için orta kanadın hücum kenarına gömüldü. Büyük Fowler flapları yüzünden ilk düşünülen çift dikey kuyruk bırakıldı, yatay kuyruk yükseğe alındı. Pilot, dünyanın ilk tam damla kanopilerinden birinin altında yüksekte oturuyordu. Prototip L6844 11 Ekim 1938’de uçtu.',
            'The radiators were set into the leading edges of the wing centre section to reduce drag. Because of the large Fowler flaps the twin tail first planned was dropped and the tailplane was mounted high. The pilot sat high under one of the world’s first full bubble canopies. The prototype, L6844, flew on 11 October 1938.',
          ),
        ],
      },
      {
        h: t('Motoru elinden alınan uçak', 'An aircraft that lost its engine'),
        p: [
          t(
            'Rolls-Royce gücünü Merlin’e ve sorunlu Vulture’a vermek zorundaydı; Peregrine geri planda kaldı. Peregrine’ler Westland’e ancak Ocak 1940’ta ulaştı. Uçak bu motor için tasarlandığından, daha büyük bir motor almak kapsamlı bir yeniden tasarım demekti. Üretim Ocak 1942’de, iki prototipin yanında yalnız 112 uçakla bitti.',
            'Rolls-Royce had to concentrate on the Merlin and the troubled Vulture, and the Peregrine was left behind. Peregrines did not reach Westland until January 1940. As the aircraft had been designed around this engine, taking a larger one would have meant an extensive redesign. Production ended in January 1942 with just 112 aircraft besides the two prototypes.',
          ),
        ],
      },
      {
        h: t('“Whirlibomber”', 'The “Whirlibomber”'),
        p: [
          t(
            'İlk iki seri uçak Haziran 1940’ta gece uçuşu denemeleri için 25. Filo’ya gitti. 263. Filo ilk Whirlwind’ini 6 Temmuz’da aldı ve 7 Aralık 1940’ta harekâta hazır sayıldı; ilk kesin düşürmesi 8 Şubat 1941’de bir Arado Ar 196 deniz uçağıydı. Eylül 1941’de ikinci Whirlwind birliği olarak 137. Filo kuruldu.',
            'The first two production aircraft went to No. 25 Squadron in June 1940 for night-flying trials. No. 263 Squadron received its first Whirlwind on 6 July and was declared operational on 7 December 1940; its first confirmed kill, on 8 February 1941, was an Arado Ar 196 floatplane. No. 137 Squadron was formed in September 1941 as the second Whirlwind unit.',
          ),
          t(
            'Peregrine’lerin gücü yükseklerde düşüyordu; alçak irtifada ise Bf 109’la baş edebiliyordu. Bu yüzden Whirlwind en çok Fransa üzerinde yer hedeflerine karşı kullanıldı. 1942 yazında iki filonun uçaklarına iki 250 ya da 500 lb bomba taşıyan askılar takıldı; “Whirlibomber” adını alan uçaklar Manş’ın öte yakasında alçaktan lokomotiflere, köprülere ve gemilere saldırdı. 263. Filo son Whirlwind görevini 29 Kasım 1943’te uçup Typhoon’a geçti; tip 1 Ocak 1944’te eskimiş sayıldı.',
            'The Peregrines lost power at altitude, while at lower altitudes the Whirlwind could hold its own against the Bf 109. It was therefore used mostly against ground targets over France. In the summer of 1942 the aircraft of both squadrons were fitted with racks for two 250 or 500 lb bombs; as “Whirlibombers” they attacked locomotives, bridges and shipping at low level across the Channel. No. 263 Squadron flew its last Whirlwind mission on 29 November 1943 and converted to the Typhoon; the type was declared obsolete on 1 January 1944.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda burnundaki dört 20 mm topla çok ağır vuran bir avcıdır, ama her topun 60 mermisi yalnız birkaç saniyelik atışa yeter. Alçak ve orta irtifada hızlıdır; 4.500 m’nin üstünde Peregrine’lerin gücü düşer. Ağır ve kanat yükü yüksek olduğu için tek motorlu avcılarla dönüşe girmez, hızını kullanıp dalarak vurur. İki 250 ya da 500 lb bombayla yer hedeflerine de gönderilebilir.',
        'In the game it is a fighter with a very heavy punch from the four 20 mm cannon in its nose, but each gun’s 60 rounds last only a few seconds of firing. It is fast at low and medium altitude; above 4,500 m the Peregrines lose power. Heavy and highly wing-loaded, it does not turn with single-engined fighters but uses its speed to dive and strike. It can also be sent against ground targets with two 250 or 500 lb bombs.',
      ),
    ],
  },
  {
    id: 'bf109f',
    summary: t(
      '“Friedrich”: yuvarlak kanat uçlu, burun toplu, 109 ailesinin en dengelisi.',
      'The “Friedrich”: round-tipped, hub-cannon armed, the best-balanced member of the 109 family.',
    ),
    lead: t(
      'Bf 109 F, pilotların “Friedrich” dediği sürüm, Bf 109’un aerodinamik açıdan baştan elden geçirilmiş hâlidir: yuvarlak kanat uçları, daha temiz bir motor kaputu, desteksiz kuyruk ve pervane göbeğinden ateş eden tek bir top. Birçok pilot onu 109 ailesinin en iyi uçan üyesi sayar.',
      'The Bf 109 F, the version pilots called the “Friedrich”, was the Bf 109 aerodynamically reworked from end to end: rounded wingtips, a cleaner engine cowling, a strut-free tail and a single cannon firing through the propeller hub. Many pilots consider it the best-flying member of the 109 family.',
    ),
    facts: [
      { k: K.service, v: t('1941 başı; F-4 1941 ortası', 'Early 1941; the F-4 in mid-1941') },
      { k: K.designer, v: t('Willy Messerschmitt’in ekibi', 'Willy Messerschmitt’s team') },
      { k: K.maker, v: t('Messerschmitt AG ve lisanslı fabrikalar', 'Messerschmitt AG and licensed factories') },
      { k: K.built, v: t('Bf 109 ailesi yaklaşık 34.000 (bütün sürümler)', 'Bf 109 family about 34,000 (all variants)') },
      { k: K.engine, v: t('Daimler-Benz DB 601E, ters V12, doğrudan yakıt püskürtmeli, yaklaşık 1.350 PS', 'Daimler-Benz DB 601E, inverted V12 with direct fuel injection, about 1,350 PS') },
      { k: K.speed, v: t('Yaklaşık 635 km/sa, 6.200 m’de', 'About 635 km/h at 6,200 m') },
      { k: K.guns, v: t('Pervane göbeğinden ateş eden 1 × 20 mm MG 151/20 (200 mermi), motor kaputunda 2 × 7,92 mm MG 17', '1 × 20 mm MG 151/20 firing through the propeller hub (200 rounds), 2 × 7.92 mm MG 17 above the engine') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,92 m / 8,94 m', '9.92 m / 8.94 m') },
    ],
    sections: [
      {
        h: t('Daha temiz bir 109', 'A cleaner 109'),
        p: [
          t(
            'F sürümünde kanat uçları yuvarlatıldı, motor kaputu inceltildi, radyatörler yeniden düzenlendi ve yatay kuyruğun dış destekleri kaldırıldı; kuyruk tekerleği de içeri katlanır oldu. Kanattaki toplar kalktı, yerine motorun içinden pervane göbeğinden ateş eden tek bir top geldi. Ateş gücü azaldı, ama uçak hafifledi, hızlandı ve çok daha iyi yuvarlanır oldu.',
            'On the F the wingtips were rounded, the cowling slimmed, the radiators redesigned and the external struts of the tailplane removed; the tailwheel became retractable too. The wing cannon went, replaced by a single cannon firing through the propeller hub from inside the engine. Firepower dropped, but the aircraft grew lighter, faster and much better in the roll.',
          ),
          t(
            'İlk F’lerde kuyrukta titreşim sorunları çıktı ve birkaç uçak kuyruğunu kaybetti; yapı güçlendirilince sorun çözüldü.',
            'Early Fs suffered from tail flutter and several aircraft lost their tails; the problem was solved by strengthening the structure.',
          ),
        ],
      },
      {
        h: t('1941–42’nin üstün avcısı', 'The top fighter of 1941–42'),
        p: [
          t(
            'Bf 109 F, 1941’de Manş üzerinde Spitfire Mk V’ten üstündü. Haziran 1941’de Sovyetler Birliği’ne saldırıda Alman avcı gücünün çoğunu oluşturdu ve I-16 gibi eski Sovyet avcılarına karşı ezici üstünlük kurdu. Kuzey Afrika’da Hans-Joachim Marseille gibi pilotlar Bf 109 F ile ün kazandı.',
            'In 1941 the Bf 109 F outclassed the Spitfire Mk V over the Channel. In the attack on the Soviet Union in June 1941 it made up most of the German fighter force and had a crushing advantage over older Soviet fighters such as the I-16. In North Africa pilots like Hans-Joachim Marseille made their names in the Bf 109 F.',
          ),
          t(
            '1942’de yerini daha güçlü motorlu, daha ağır silahlı ama daha ağır uçan Bf 109 G’ye bıraktı.',
            'In 1942 it gave way to the Bf 109 G, with a more powerful engine and heavier armament, but heavier to fly.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır ve 109 ailesinin en dengelisidir: hızlıdır, iyi tırmanır ve yuvarlanır. Tek topu Emil’in iki topuna göre daha çok mermi taşır. Dönüş dalaşına girmez, yukarıdan dalıp vurur; takip edilirse eksi G pikesiyle kurtulur.',
        'In the game it is an energy fighter and the best balanced of the 109 family: fast, a good climber and a good roller. Its single cannon carries more ammunition than the Emil’s two. It avoids turning fights and dives in from above; when pursued it escapes with a negative-g push-over.',
      ),
    ],
  },
  {
    id: 'il2',
    summary: t(
      '“Uçan tank”: tarihin en çok üretilen askerî uçağı.',
      'The “flying tank”: the most-produced military aircraft in history.',
    ),
    lead: t(
      'Ilyushin Il-2 Şturmovik, motoru, pilotu ve yakıtı taşıyıcı zırhlı bir kabuğun içine alan alçak irtifa taarruz uçağıdır. Yaklaşık 36.000 adetle tarihin en çok üretilen askerî uçağıdır. Stalin’in fabrikalara yazdığına göre Kızıl Ordu’ya “hava gibi, ekmek gibi” gerekliydi.',
      'The Ilyushin Il-2 Shturmovik was a low-level attack aircraft whose engine, pilot and fuel sat inside a load-bearing armoured shell. At about 36,000 built, it is the most-produced military aircraft in history. As Stalin wrote to its factories, the Red Army needed it “like air, like bread”.',
    ),
    facts: [
      { k: K.first, v: t('30 Aralık 1939 (TsKB-55 prototipi)', '30 December 1939 (TsKB-55 prototype)') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
      { k: K.maker, v: t('Sovyet devlet uçak fabrikaları', 'Soviet state aircraft factories') },
      { k: K.built, v: t('Yaklaşık 36.000 (bütün sürümler)', 'About 36,000 (all variants)') },
      { k: K.engine, v: t('Mikulin AM-38, V12, yaklaşık 1.600 bg', 'Mikulin AM-38, V12, about 1,600 hp') },
      { k: K.speed, v: t('Yaklaşık 420 km/sa, alçakta', 'About 420 km/h, at low level') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm ShVAK (sonra 23 mm VYa) ve 2 × 7,62 mm ShKAS; 8 × RS-82 roket ve 400–600 kg bomba', '2 × 20 mm ShVAK (later 23 mm VYa) and 2 × 7.62 mm ShKAS in the wings; 8 × RS-82 rockets and 400–600 kg of bombs') },
      { k: K.crew, v: t('1 (1942’den sonra 2)', '1 (2 from 1942)') },
      { k: K.size, v: t('14,6 m / 11,6 m', '14.6 m / 11.6 m') },
    ],
    sections: [
      {
        h: t('Zırhlı kabuk', 'The armoured shell'),
        p: [
          t(
            'İlyuşin’in fikri, zırhı uçağa sonradan vidalanan plakalar olarak değil, gövdenin kendisi olarak kullanmaktı: motoru, kokpiti ve yakıt deposunu saran çelik kabuk aynı zamanda yapının taşıyıcı parçasıydı. Böylece ağır zırh, uçağı fazla ağırlaştırmadan taşınabildi. Alçaktan uçan Il-2, tüfek ve makineli tüfek ateşine karşı neredeyse dokunulmazdı.',
            'Ilyushin’s idea was to use the armour not as plates bolted on later but as the fuselage itself: the steel shell around the engine, cockpit and fuel tank was also a load-bearing part of the structure. That way heavy armour could be carried without making the aircraft too heavy. Flying low, the Il-2 was almost immune to rifle and machine-gun fire.',
          ),
        ],
      },
      {
        h: t('Arkası açık uçak', 'Open from behind'),
        p: [
          t(
            'Üretime giren ilk Il-2’ler tek kişilikti, arkayı koruyan bir nişancı yoktu. Alman avcıları arkadan ve alttan saldırarak ağır kayıplar verdirdi. Cephedeki birlikler kokpitin arkasına kendi imkânlarıyla nişancı yeri açmaya başladı; 1942’den sonra fabrikalar iki kişilik Il-2 üretti.',
            'The first Il-2s to enter production were single-seaters, with no gunner to cover the rear. German fighters attacking from behind and below inflicted heavy losses. Front-line units began to cut gunner positions behind the cockpit themselves, and from 1942 the factories built two-seat Il-2s.',
          ),
        ],
      },
      {
        h: t('Doğu Cephesi’nin taarruz uçağı', 'The attack aircraft of the Eastern Front'),
        p: [
          t(
            'Il-2 Doğu Cephesi’nin her yerinde, çoğunlukla çok alçaktan, toplar, roketler ve bombalarla tanklara, topçuya, demiryollarına ve birliklere saldırdı. 1941 sonunda üretim aksadığında Stalin, fabrika yöneticilerine gönderdiği telgrafta Il-2’nin Kızıl Ordu’ya “hava gibi, ekmek gibi” gerekli olduğunu yazdı. Savaşın sonuna doğru yerini daha gelişmiş Il-10’a bırakmaya başladı.',
            'The Il-2 attacked tanks, artillery, railways and troops all along the Eastern Front, usually from very low level, with cannon, rockets and bombs. When production faltered at the end of 1941, Stalin wrote in a telegram to the factory directors that the Red Army needed the Il-2 “like air, like bread”. Towards the end of the war it began to give way to the more advanced Il-10.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz uçağıdır: oyundaki en ağır zırhlardan birini taşır, yerden ateşe ve makinelilere karşı çok dayanıklıdır. Alçaktan top, bomba ve araştırmayla gelen RS-82 roketleriyle saldırır. Tek kişilik olduğu için arkası korumasızdır; düşman avcılarının olduğu yerde refakat ister.',
        'In the game it is a ground-attack aircraft with some of the heaviest armour in the game, very resistant to ground fire and machine guns. It attacks from low level with cannon, bombs and, once researched, RS-82 rockets. As a single-seater its rear is unprotected; where enemy fighters are about it needs an escort.',
      ),
    ],
  },
  {
    id: 'sbd3',
    summary: t(
      '“Slow But Deadly”: Midway’de dört Japon uçak gemisini batıran pike bombardıman uçağı.',
      '“Slow But Deadly”: the dive bomber that sank four Japanese carriers at Midway.',
    ),
    lead: t(
      'Douglas SBD Dauntless, savaşın ilk yıllarında ABD Donanması’nın ana pike bombardıman uçağıydı. Yavaştı ve zamanının ötesinde değildi, ama kararlı ve çok isabetli bir dalışı vardı. Haziran 1942’de Midway Muharebesi’nde dört Japon uçak gemisini batırarak Pasifik Savaşı’nın gidişatını değiştirdi.',
      'The Douglas SBD Dauntless was the US Navy’s main dive bomber in the early years of the war. It was slow and not especially advanced, but its dive was steady and very accurate. At the Battle of Midway in June 1942 it sank four Japanese aircraft carriers and changed the course of the Pacific War.',
    ),
    facts: [
      { k: K.first, v: t('Öncülü Northrop BT-1 1935’te uçtu', 'Its forerunner, the Northrop BT-1, flew in 1935') },
      { k: K.service, v: t('1940; SBD-3 1941', '1940; the SBD-3 in 1941') },
      { k: K.designer, v: t('Ed Heinemann (Douglas, eski Northrop bölümü)', 'Ed Heinemann (Douglas, formerly the Northrop division)') },
      { k: K.maker, v: t('Douglas Aircraft', 'Douglas Aircraft') },
      { k: K.built, v: t('Yaklaşık 5.900 (bütün sürümler)', 'About 5,900 (all variants)') },
      { k: K.engine, v: t('Wright R-1820-52 Cyclone, dokuz silindirli yıldız, 1.000 bg', 'Wright R-1820-52 Cyclone, nine-cylinder radial, 1,000 hp') },
      { k: K.speed, v: t('Yaklaşık 410 km/sa', 'About 410 km/h') },
      { k: K.guns, v: t('Motor kaputunda 2 × 12,7 mm, arkada 1–2 × 7,62 mm; gövde altında 454 kg’a (1.000 lb) kadar bomba', '2 × .50 in above the engine, 1–2 × .30 in in the rear cockpit; up to 1,000 lb (454 kg) of bombs under the fuselage') },
      { k: K.crew, v: t('2 (pilot ve arka nişancı)', '2 (pilot and rear gunner)') },
      { k: K.size, v: t('12,66 m / 10,09 m', '12.66 m / 10.09 m') },
    ],
    sections: [
      {
        h: t('Delikli flaplar', 'The perforated flaps'),
        p: [
          t(
            'Dauntless, Northrop’un BT-1’inden geliştirildi; Northrop’un bu bölümü Douglas’a geçince uçak SBD adını aldı. En tanınan özelliği, kanadın arka kenarında açılan delikli flaplardı: “İsviçre peyniri” denen bu flaplar dalışta uçağı yavaşlatıyor, delikleri de kuyruğu sarsan hava girdabını önlüyordu. Böylece SBD 70 derecelik dalışta kararlı kalıyor ve bombayı çok isabetli bırakabiliyordu.',
            'The Dauntless was developed from Northrop’s BT-1; when that part of Northrop passed to Douglas, the aircraft became the SBD. Its best-known feature was its perforated split flaps: these “Swiss cheese” flaps slowed it in the dive, and the holes prevented the buffeting that would otherwise shake the tail. So the SBD stayed steady in a 70-degree dive and could release its bomb very accurately.',
          ),
        ],
      },
      {
        h: t('Mercan Denizi ve Midway', 'Coral Sea and Midway'),
        p: [
          t(
            'Mayıs 1942’de Mercan Denizi Muharebesi’nde Dauntless’lar Japon uçak gemisi Shoho’yu batırdı. Bir ay sonra Midway’de, Japon uçak gemilerinin güverteleri yakıt ve cephaneyle dolu uçaklarla kalabalıkken yukarıdan dalan SBD’ler Akagi, Kaga, Soryu ve Hiryu’yu vurdu. Dört gemi de battı; Japon donanması bu kaybı hiçbir zaman telafi edemedi.',
            'In May 1942, at the Battle of the Coral Sea, Dauntlesses sank the Japanese carrier Shoho. A month later at Midway, as the Japanese carriers’ decks were crowded with fuelled and armed aircraft, SBDs diving from above hit the Akagi, Kaga, Soryu and Hiryu. All four sank, a loss the Japanese navy never made good.',
          ),
          t(
            'Ekipleri uçağın adının baş harflerini “Slow But Deadly”, yani “yavaş ama ölümcül” diye okurdu. SBD, 1943–44’te yerini SB2C Helldiver’a bıraktı.',
            'Its crews read the letters SBD as “Slow But Deadly”. In 1943–44 it gave way to the SB2C Helldiver.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır: hava frenleriyle yaklaşık 70 derece dalar ve bombasını yaklaşık 700 m’de bırakır. Stuka’dan daha sağlam ve iyi silahlıdır; motor kaputunda iki 12,7 mm ve arkada çift makineli taşır. Yine de yavaştır ve avcılara karşı refakat ister.',
        'In the game it is a dive bomber: it dives at about 70 degrees with its dive brakes open and releases at about 700 m. It is tougher and better armed than the Stuka, with two .50 in guns above the engine and twin guns in the rear. It is still slow and needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'p40e',
    summary: t(
      'Sağlam ve dalışta hızlı; Uçan Kaplanlar’dan Kuzey Afrika’ya her cephede.',
      'Rugged and fast in a dive; from the Flying Tigers to North Africa, on every front.',
    ),
    lead: t(
      'Curtiss P-40, savaşın ilk yıllarında ABD’nin en çok bulunan avcısıydı; İngilizler ilk sürümlerine Tomahawk, sonrakilere Kittyhawk, Amerikalılar Warhawk dedi. Yüksek irtifada zayıftı, ama sağlamdı, dalışta hızlıydı ve iyi silahlıydı. Çin’de “Uçan Kaplanlar”la, Kuzey Afrika’da ve Pasifik’te avcı ve avcı-bombardıman olarak savaştı.',
      'The Curtiss P-40 was the most numerous American fighter in the early years of the war; the British called the early versions Tomahawk and the later ones Kittyhawk, and the Americans called it the Warhawk. It was weak at high altitude, but rugged, fast in a dive and well armed. It fought with the “Flying Tigers” in China and as a fighter and fighter-bomber in North Africa and the Pacific.',
    ),
    facts: [
      { k: K.first, v: t('14 Ekim 1938 (XP-40)', '14 October 1938 (XP-40)') },
      { k: K.service, v: t('1940; P-40E 1941', '1940; the P-40E in 1941') },
      { k: K.designer, v: t('Donovan Berlin', 'Donovan Berlin') },
      { k: K.maker, v: t('Curtiss-Wright', 'Curtiss-Wright') },
      { k: K.built, v: t('Yaklaşık 13.700 (bütün sürümler)', 'About 13,700 (all variants)') },
      { k: K.engine, v: t('Allison V-1710-39, V12, tek kademeli kompresör, 1.150 bg', 'Allison V-1710-39, V12 with single-stage supercharger, 1,150 hp') },
      { k: K.speed, v: t('Yaklaşık 580 km/sa, 4.600 m’de', 'About 580 km/h at 4,600 m') },
      { k: K.guns, v: t('Kanatlarda 6 × 12,7 mm M2 Browning; gövde ve kanat altında bomba', '6 × .50 in M2 Browning in the wings; bombs under the fuselage and wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,38 m / 9,66 m', '11.38 m / 9.66 m') },
    ],
    sections: [
      {
        h: t('P-36’dan P-40’a', 'From the P-36 to the P-40'),
        p: [
          t(
            'P-40, Curtiss’in yıldız motorlu P-36 Hawk’ına sıvı soğutmalı Allison V12 motoru takılarak geliştirildi. Hazır bir gövdeden türediği için çabuk ve bol üretildi; savaşın başında ABD’nin ve müttefiklerinin elindeki en kalabalık modern avcı oydu.',
            'The P-40 was developed by fitting a liquid-cooled Allison V12 to Curtiss’s radial-engined P-36 Hawk. Because it came from an existing airframe it was built quickly and in large numbers; early in the war it was the most numerous modern fighter the United States and its allies had.',
          ),
          t(
            'Allison’un tek kademeli kompresörü yüksek irtifada güç vermiyordu; P-40 bu yüzden en çok alçak ve orta irtifada savaştı. Buna karşılık sağlam yapısı, yüksek hızdaki iyi yuvarlanması ve dalış hızı onu tehlikeli bir rakip yapıyordu.',
            'The Allison’s single-stage supercharger gave little power at high altitude, so the P-40 fought mostly low and at medium altitude. On the other hand its rugged structure, good roll at high speed and diving speed made it a dangerous opponent.',
          ),
        ],
      },
      {
        h: t('Uçan Kaplanlar ve çöl', 'The Flying Tigers and the desert'),
        p: [
          t(
            'Çin’de savaşan Amerikalı gönüllü pilotların Amerikan Gönüllü Grubu, “Uçan Kaplanlar”, burunlarına köpekbalığı ağzı boyadıkları P-40’larla 1941–42’de Japon uçaklarına karşı ün kazandı. Pilotlar, daha çevik Japon avcılarıyla dönüşe girmeden dalıp vurmayı öğrendi.',
            'The American Volunteer Group of American volunteer pilots fighting in China, the “Flying Tigers”, made their name against Japanese aircraft in 1941–42 with P-40s painted with shark mouths on the nose. The pilots learned to dive, strike and leave rather than turn with the more agile Japanese fighters.',
          ),
          t(
            'Kuzey Afrika’da İngiliz Milletler Topluluğu birliklerinin Tomahawk ve Kittyhawk’ları önce avcı, sonra bombalarla kara birliklerini destekleyen avcı-bombardıman olarak yoğun biçimde kullanıldı. Sovyetler Birliği de Ödünç Verme ve Kiralama ile binlerce P-40 aldı.',
            'In North Africa the Tomahawks and Kittyhawks of the British Commonwealth squadrons were used heavily, first as fighters and then as fighter-bombers supporting the ground forces. The Soviet Union also received thousands of P-40s under Lend-Lease.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda sağlam bir enerji avcısıdır: altı 12,7 mm makinelisi güçlüdür, dalışta hızlıdır ve yüksek hızda iyi yuvarlanır. Yüksek irtifada güç kaybeder; dönüş dalaşında çevik avcılara yenilir. Bomba taşıyıp kara hedeflerine de gönderilebilir.',
        'In the game it is a rugged energy fighter: its six .50 in guns are powerful, it is fast in a dive and rolls well at high speed. It loses power high up and loses turning fights to agile fighters. It can also carry bombs against ground targets.',
      ),
    ],
  },
  {
    id: 'pe2',
    summary: t(
      'Avcı kadar hızlı pike bombardıman: Kızıl Ordu’nun en çok üretilen bombardıman uçağı.',
      'A dive bomber as fast as a fighter, and the Red Army’s most-produced bomber.',
    ),
    lead: t(
      'Petlyakov Pe-2, çift motorlu, hızlı bir pike bombardıman uçağıdır. Aslında yüksek irtifa avcısı olarak tasarlanmıştı; savaşın hemen öncesinde pike bombardımanına çevrildi. Yaklaşık 11.400 adetle savaşın en çok üretilen Sovyet bombardıman uçağıdır; pilotlar ona “Peşka” (piyon) derdi.',
      'The Petlyakov Pe-2 was a fast twin-engined dive bomber. It had originally been designed as a high-altitude fighter and was turned into a dive bomber just before the war. At about 11,400 built, it was the most-produced Soviet bomber of the war; crews called it the “Peshka” (pawn).',
    ),
    facts: [
      { k: K.first, v: t('Aralık 1939 (VI-100 prototipi)', 'December 1939 (VI-100 prototype)') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.designer, v: t('Vladimir Petlyakov', 'Vladimir Petlyakov') },
      { k: K.maker, v: t('Sovyet devlet uçak fabrikaları', 'Soviet state aircraft factories') },
      { k: K.built, v: t('Yaklaşık 11.400 (bütün sürümler)', 'About 11,400 (all variants)') },
      { k: K.engine, v: t('2 × Klimov M-105R, V12, her biri yaklaşık 1.100 bg', '2 × Klimov M-105R, V12, about 1,100 hp each') },
      { k: K.speed, v: t('Yaklaşık 540 km/sa, 5.000 m’de', 'About 540 km/h at 5,000 m') },
      { k: K.guns, v: t('Burunda ve sırtta 7,62 mm ShKAS ve 12,7 mm UB makineliler; 600 kg (en fazla 1.000 kg) bomba', '7.62 mm ShKAS and 12.7 mm UB guns in the nose and dorsal position; 600 kg (up to 1,000 kg) of bombs') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('17,16 m / 12,66 m', '17.16 m / 12.66 m') },
    ],
    sections: [
      {
        h: t('Hapishanede tasarlanan uçak', 'An aircraft designed in prison'),
        p: [
          t(
            'Vladimir Petlyakov, Stalin döneminin baskılarında tutuklanmış ve tutuklu mühendislerin çalıştırıldığı kapalı bir tasarım bürosuna gönderilmişti. Orada basınçlı kabinli, çift motorlu bir yüksek irtifa avcısı olan VI-100’ü tasarladı. 1940’ta Sovyet hava kuvvetleri hızlı bir pike bombardıman uçağına daha çok ihtiyaç duyunca tasarım birkaç haftada pike bombardıman uçağına çevrildi: Pe-2 böyle doğdu.',
            'Vladimir Petlyakov had been arrested in the purges of the Stalin era and sent to a closed design bureau where imprisoned engineers were put to work. There he designed the VI-100, a twin-engined high-altitude fighter with a pressurised cabin. In 1940, when the Soviet air force needed a fast dive bomber more, the design was turned into one in a few weeks: that is how the Pe-2 was born.',
          ),
          t(
            'Petlyakov serbest bırakıldı, ama uçağının başarısını uzun süre göremedi: Ocak 1942’de bir Pe-2 kazasında öldü.',
            'Petlyakov was released, but did not see his aircraft’s success for long: he died in a Pe-2 crash in January 1942.',
          ),
        ],
      },
      {
        h: t('Doğu Cephesi’nde', 'On the Eastern Front'),
        p: [
          t(
            'Pe-2 hızlıydı ve kanat altındaki hava frenleriyle dik dalış yapabiliyordu; alçak irtifada birçok avcı kadar hızlıydı. Savunma silahları ise zayıftı ve uçağı uçurmak, özellikle iniş ve kalkışta, deneyim istiyordu. Pike bombardımanının yanında düz bombardımanda, keşifte ve ağır avcı olarak da kullanıldı.',
            'The Pe-2 was fast and could dive steeply with the dive brakes under its wings; at low altitude it was as fast as many fighters. Its defensive armament was weak, though, and the aircraft took experience to fly, especially on take-off and landing. Besides dive bombing it was used for level bombing, reconnaissance and as a heavy fighter.',
          ),
          t(
            'Kadın pilot Marina Raskova’nın kurduğu, mürettebatı kadınlardan oluşan 587. Bombardıman Alayı da Pe-2 uçurdu.',
            'The 587th Bomber Regiment, formed by the woman pilot Marina Raskova and crewed by women, also flew the Pe-2.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır: hava frenleriyle yaklaşık 70 derece dalar ve bombasını yaklaşık 800 m’de bırakır. Tek motorlu pike bombardıman uçaklarından çok daha hızlıdır, ama savunması zayıftır.',
        'In the game it is a dive bomber: it dives at about 70 degrees with its dive brakes open and releases at about 800 m. It is much faster than the single-engined dive bombers, but its defence is weak.',
      ),
    ],
  },
  {
    id: 'b17g',
    summary: t(
      '“Uçan Kale”nin büyük kuyruklu, kuyruk nişancılı ve motorlu taretli ilk savaş sürümü.',
      'The first combat version of the Flying Fortress, with the big tail, a tail gunner and powered turrets.',
    ),
    lead: t(
      'Boeing B-17E Flying Fortress, “Uçan Kale”nin baştan elden geçirilmiş ilk savaş sürümüdür. Büyütülmüş kuyruğu yüksekte bombalarken uçağı daha kararlı yaptı; kuyruğun ucuna nişancı yeri, sırta ve karına motorlu taretler geldi. Turbo kompresörlü dört Wright Cyclone motoru onu yüksekte uçururdu. 512 tane yapıldı; ABD’nin İngiltere’den yaptığı ilk ağır bombardıman akını B-17E’lerle uçuldu.',
      'The Boeing B-17E Flying Fortress was the first thoroughly reworked combat version of the Flying Fortress. Its enlarged tail made it steadier as a high-altitude bombing platform; a gunner’s position was added at the end of the tail, and powered turrets on the back and belly. Four turbo-supercharged Wright Cyclones carried it high. 512 were built, and the first American heavy bomber raid from England was flown with B-17Es.',
    ),
    facts: [
      { k: K.first, v: t('28 Temmuz 1935 (Boeing Model 299); B-17E 5 Eylül 1941', '28 July 1935 (Boeing Model 299); B-17E 5 September 1941') },
      { k: K.service, v: t('1938; E sürümü 1941', '1938; the E in 1941') },
      { k: K.maker, v: t('Boeing', 'Boeing') },
      { k: K.built, v: t('512 B-17E (bütün sürümler yaklaşık 12.700)', '512 B-17Es (about 12,700 of all variants)') },
      { k: K.engine, v: t('4 × Wright R-1820-65 Cyclone, dokuz silindirli yıldız, turbo kompresörlü, her biri 1.200 bg', '4 × Wright R-1820-65 Cyclone, nine-cylinder radial with turbo-supercharger, 1,200 hp each') },
      { k: K.speed, v: t('Yaklaşık 510 km/sa, 7.600 m’de', 'About 510 km/h at 7,600 m') },
      { k: K.guns, v: t('8–10 × 12,7 mm M2 Browning (sırt, karın ve kuyrukta çifter, bellerde birer) ve burunda 7,62 mm; olağan yük yaklaşık 1.900 kg bomba', '8–10 × .50 in M2 Browning (twin in the dorsal, belly and tail positions, one in each waist) and a .30 in in the nose; normal load about 4,200 lb of bombs') },
      { k: K.crew, v: t('9–10', '9–10') },
      { k: K.size, v: t('31,62 m / 22,50 m', '31.62 m / 22.50 m') },
    ],
    sections: [
      {
        h: t('Model 299 ve kontrol listesi', 'The Model 299 and the checklist'),
        p: [
          t(
            'Boeing’in Model 299’u 1935’te uçtuğunda bir gazeteci onu “uçan kale” diye niteledi ve ad kaldı. Ekim 1935’teki bir gösteri uçuşunda pilotlar kumanda kilitlerini açmayı unuttu ve uçak düştü. Bu kazadan sonra uçuştan önce adım adım okunan pilot kontrol listesi doğdu; bugün hâlâ havacılığın temel güvenlik araçlarından biridir.',
            'When Boeing’s Model 299 flew in 1935, a journalist called it a “flying fortress”, and the name stuck. On an evaluation flight in October 1935 the pilots forgot to release the control locks and the aircraft crashed. That accident gave birth to the pilot’s checklist read step by step before flight, still one of aviation’s basic safety tools.',
          ),
        ],
      },
      {
        h: t('Büyük kuyruk ve taretler', 'The big tail and the turrets'),
        p: [
          t(
            'İlk B-17’lerin arkası savunmasızdı ve küçük kuyrukları yüksekte bomba koşusunda uçağı yeterince sabit tutmuyordu. E sürümünde gövdenin arkası uzatıldı; sırttan başlayan uzun bir yüzgeç, daha büyük dümen ve yatay kuyruk geldi. Kuyruğun ucuna, dümenin altına çift makineli bir nişancı yeri yerleştirildi.',
            'The early B-17s were defenceless from behind, and their small tails did not hold the aircraft steady enough on a high-altitude bomb run. On the E the rear fuselage was lengthened and given a long fin running forward along the spine, a bigger rudder and a bigger tailplane. A twin-gun position for a tail gunner went in at the very end, under the rudder.',
          ),
          t(
            'Kokpitin arkasına Sperry’nin motorlu sırt tareti, karına da önce periskopla nişan alınan uzaktan kumandalı bir taret kondu. Nişancılar bu periskopla hedef bulmakta zorlandı; sonraki uçaklarda yerini, nişancının içine kıvrılıp oturduğu Sperry küre tareti aldı. Burunda ise birkaç yuva arasında taşınan tek bir hafif makineli vardı.',
            'Sperry’s powered dorsal turret went in behind the cockpit, and at first a remotely controlled belly turret aimed through a periscope. Gunners struggled to find targets through the periscope, and later aircraft got the Sperry ball turret instead, with the gunner curled up inside it. In the nose there was only a single light machine gun, moved between several sockets.',
          ),
        ],
      },
      {
        h: t('İlk akınlar', 'The first raids'),
        p: [
          t(
            'B-17E’ler 1942’nin ilk aylarında Pasifik’te çarpıştı. 17 Ağustos 1942’de 97. Bombardıman Grubu’nun on iki B-17E’si Rouen’deki demiryolu tesislerini vurdu: ABD’nin İngiltere’den yaptığı ilk ağır bombardıman akınıydı. Alman avcıları çok geçmeden zayıf burun silahını fark edip önden saldırmaya başladı; sonraki sürümlerin burnuna daha çok silah, G sürümüne de çift makineli bir çene tareti eklendi.',
            'B-17Es fought in the Pacific in the first months of 1942. On 17 August 1942 twelve B-17Es of the 97th Bombardment Group struck the railway yards at Rouen, the first American heavy bomber raid from England. German fighters soon spotted the weak nose armament and began attacking head-on; later versions carried more guns in the nose, and the G added a twin-gun chin turret.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır: turbo kompresörlü motorları onu yüksekten uçurur. Sırttaki, karındaki ve kuyruktaki çift 12,7 mm taretlerle bellerdeki makineliler arkayı ve yanları korur; burnunda yalnız tek bir hafif makineli vardır, önden saldıran avcıya en az ateş açılan yer orasıdır. 8 × 500 lb, 4 × 1000 lb ya da alan bombardımanı için 20 × 100 lb taşır. Çok dayanıklıdır; avcılar onu düşürmek için çok mermi harcar.',
        'In the game it is a heavy bomber: its turbo-supercharged engines carry it very high. The twin .50 in turrets on its back, belly and tail and the waist guns cover the rear and the sides; the nose has only a single light machine gun, so a fighter attacking head-on meets the least fire. It carries 8 × 500 lb, 4 × 1,000 lb or, for area bombing, 20 × 100 lb. It is very tough; fighters spend a lot of ammunition bringing one down.',
      ),
    ],
  },
];
