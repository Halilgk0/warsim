// Ansiklopedi makaleleri, 1942–1943 uçakları (katalog yılına göre).

import { K, t, type Article } from '../tur';

export const A1942_1943: Article[] = [
  {
    id: 'spitfire9',
    summary: t(
      'İki kademeli Merlin’le Fw 190’a yetişen Spitfire: yine geçici diye yapıldı, kalıcı oldu.',
      'The Spitfire that caught up with the Fw 190 thanks to a two-stage Merlin: another stopgap that stayed.',
    ),
    lead: t(
      'Spitfire Mk IX, Fw 190’ın 1941–42’deki üstünlüğüne bir yanıt olarak Mk V gövdesine iki kademeli kompresörlü Merlin 61 motoru takılarak yapıldı. Yine geçici bir çözüm olarak düşünülmüştü, ama savaşın en iyi Müttefik avcılarından biri oldu ve yaklaşık 5.600 adet üretildi.',
      'The Spitfire Mk IX was built as an answer to the Fw 190’s superiority of 1941–42 by fitting the two-stage supercharged Merlin 61 into the Mk V airframe. It too was meant as a stopgap, but it became one of the best Allied fighters of the war, and about 5,600 were built.',
    ),
    facts: [
      { k: K.service, v: t('Temmuz 1942', 'July 1942') },
      { k: K.designer, v: t('Joseph Smith’in Supermarine ekibi', 'Joseph Smith’s Supermarine team') },
      { k: K.maker, v: t('Supermarine; en çok Castle Bromwich', 'Supermarine; most at Castle Bromwich') },
      { k: K.built, v: t('Yaklaşık 5.600 Mk IX', 'About 5,600 Mk IXs') },
      { k: K.engine, v: t('Rolls-Royce Merlin 61, 63 ya da 66, iki kademeli kompresör; Merlin 66 yaklaşık 1.700 bg', 'Rolls-Royce Merlin 61, 63 or 66 with two-stage supercharger; the Merlin 66 about 1,700 hp') },
      { k: K.speed, v: t('Yaklaşık 650 km/sa, 6.400 m’de', 'About 650 km/h at 6,400 m') },
      { k: K.guns, v: t('2 × 20 mm Hispano ile 4 × 7,7 mm ya da (1944’ten) 2 × 12,7 mm', '2 × 20 mm Hispano with 4 × .303 in or (from 1944) 2 × .50 in') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,23 m / 9,47 m', '11.23 m / 9.47 m') },
    ],
    sections: [
      {
        h: t('İki kademeli kompresör', 'The two-stage supercharger'),
        p: [
          t(
            'Kompresör, motora sıkıştırılmış hava vererek irtifada gücü korur. Merlin 61’de iki kompresör art arda çalışıyor ve aradaki soğutucu havayı soğutuyordu; böylece motor yüksek irtifada çok daha fazla güç verdi. Gövde neredeyse Mk V’inkiyle aynıydı; dışarıdan en belirgin farklar dört palalı pervane ve kanatların altındaki iki eşit radyatördü.',
            'A supercharger keeps up a piston engine’s power at altitude by feeding it compressed air. In the Merlin 61 two superchargers worked in series, with an intercooler cooling the air in between, so the engine gave far more power high up. The airframe was almost the same as the Mk V’s; from outside, the clearest differences were the four-bladed propeller and the two equal radiators under the wings.',
          ),
        ],
      },
      {
        h: t('Fw 190’a yanıt', 'The answer to the Fw 190'),
        p: [
          t(
            'Mk IX 1942 yazında hizmete girdiğinde Fw 190 A ile her irtifada boy ölçüşebiliyordu; dönüşte hâlâ üstündü. Dışarıdan Mk V’e çok benzediği için Alman pilotlar karşılarındaki Spitfire’ın hangisi olduğunu çoğu zaman anlayamadı. Alçak, orta ve yüksek irtifa için ayrı ayarlı motorlarla LF, F ve HF sürümleri yapıldı.',
            'When the Mk IX entered service in the summer of 1942 it could match the Fw 190 A at every altitude and still out-turned it. Because it looked so like the Mk V, German pilots often could not tell which Spitfire they faced. Versions with engines tuned for low, medium and high altitude were built as the LF, F and HF.',
          ),
          t(
            'Mk IX Avrupa’da savaşın sonuna kadar RAF’ın ana avcılarından biri kaldı. Savaştan sonra birçok ülkenin hava kuvvetlerinde uçtu; Türk Hava Kuvvetleri de Mk IX kullananlar arasındaydı.',
            'The Mk IX remained one of the RAF’s main fighters in Europe until the end of the war. After the war it flew with many air forces; the Turkish Air Force was among its users.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki kademeli kompresörü sayesinde yüksekte de güçlü bir dönüş avcısıdır: Fw 190 ile her irtifada boy ölçüşür ve dönüşte ondan iyidir. Kısa süreli acil güç kullanabilir. İki 20 mm topu ve iki 12,7 mm makinelisi vardır.',
        'In the game its two-stage supercharger keeps it strong high up: it matches the Fw 190 at every altitude and out-turns it. It has a short burst of emergency power. It carries two 20 mm cannon and two .50 in machine guns.',
      ),
    ],
  },
  {
    id: 'lancaster',
    summary: t(
      'Dört Merlinli gece bombardıman uçağı: dev bomba bölmesi, “Barajları Yıkanlar” ve Tirpitz.',
      'The four-Merlin night bomber: a huge bomb bay, the “Dambusters” and the Tirpitz.',
    ),
    lead: t(
      'Avro Lancaster, RAF Bombardıman Komutanlığı’nın Almanya’ya karşı gece bombardımanının ana uçağıdır. Bölmesiz, upuzun bomba bölmesi çağının en büyük yüklerini taşımasını sağladı: barajları yıkan zıplayan bomba da, Tirpitz’i batıran 5 tonluk Tallboy da Lancaster’larla atıldı.',
      'The Avro Lancaster was the main aircraft of RAF Bomber Command’s night offensive against Germany. Its long, unobstructed bomb bay let it carry the heaviest loads of its day: both the bouncing bomb that breached the dams and the 5-tonne Tallboy that sank the Tirpitz were dropped by Lancasters.',
    ),
    facts: [
      { k: K.first, v: t('9 Ocak 1941 (prototip BT308)', '9 January 1941 (prototype BT308)') },
      { k: K.service, v: t('1942 başı', 'Early 1942') },
      { k: K.designer, v: t('Roy Chadwick', 'Roy Chadwick') },
      { k: K.maker, v: t('Avro; Metropolitan-Vickers, Armstrong Whitworth, Vickers ve Kanada’da Victory Aircraft', 'Avro; Metropolitan-Vickers, Armstrong Whitworth, Vickers and, in Canada, Victory Aircraft') },
      { k: K.built, v: t('Yaklaşık 7.400', 'About 7,400') },
      { k: K.engine, v: t('4 × Rolls-Royce Merlin XX ya da 22/24, V12, her biri yaklaşık 1.300–1.600 bg', '4 × Rolls-Royce Merlin XX or 22/24, V12, about 1,300–1,600 hp each') },
      { k: K.speed, v: t('Yaklaşık 450 km/sa, 5.600 m’de', 'About 450 km/h at 5,600 m') },
      { k: K.guns, v: t('Burun, sırt ve kuyruk taretlerinde 8–10 × 7,7 mm Browning; normalde 6.350 kg’a (14.000 lb) kadar bomba', '8–10 × .303 in Browning in nose, dorsal and tail turrets; normally up to 14,000 lb (6,350 kg) of bombs') },
      { k: K.crew, v: t('7', '7') },
      { k: K.size, v: t('31,09 m / 21,11 m', '31.09 m / 21.11 m') },
    ],
    sections: [
      {
        h: t('Başarısız bir uçaktan', 'From a failure'),
        p: [
          t(
            'Lancaster, Avro’nun iki motorlu Manchester bombardıman uçağından doğdu. Manchester’ın Rolls-Royce Vulture motorları güvenilmezdi ve uçak başarısız oldu. Roy Chadwick ekibi kanadı uzatıp iki motor yerine dört Merlin taktı; ortaya çıkan uçak beklenenin çok üstünde başarılıydı.',
            'The Lancaster grew out of Avro’s twin-engined Manchester bomber. The Manchester’s Rolls-Royce Vulture engines were unreliable and the aircraft was a failure. Roy Chadwick’s team lengthened the wing and fitted four Merlins in place of the two engines; the result was far more successful than anyone expected.',
          ),
        ],
      },
      {
        h: t('Gece bombardımanı', 'The night offensive'),
        p: [
          t(
            'Lancaster’lar 1942’den savaşın sonuna kadar Alman şehirlerine ve sanayisine gece akınları yaptı. Bedeli ağırdı: Bombardıman Komutanlığı savaş boyunca 55.000’i aşkın uçucusunu kaybetti. Uçağın altında taret yoktu ve aşağıdan, yukarı doğru ateş eden toplarla gelen Alman gece avcılarına karşı korumasızdı.',
            'From 1942 to the end of the war Lancasters raided German cities and industry by night. The price was heavy: Bomber Command lost more than 55,000 aircrew during the war. The aircraft had no ventral turret and was defenceless against German night fighters that attacked from below with upward-firing guns.',
          ),
        ],
      },
      {
        h: t('Barajlar ve Tirpitz', 'The dams and the Tirpitz'),
        p: [
          t(
            'Mayıs 1943’te 617. Filo’nun özel donatılmış Lancaster’ları, Barnes Wallis’in suyun üstünde seken “zıplayan bomba”sıyla Ruhr’daki Möhne ve Eder barajlarını yıktı; filo bu akından sonra “Dambusters” (Barajları Yıkanlar) diye anıldı. Kasım 1944’te Lancaster’lar Alman zırhlısı Tirpitz’i 5 tonluk Tallboy bombalarıyla batırdı; bazıları 10 tonluk Grand Slam’i taşıyacak biçimde değiştirildi.',
            'In May 1943 the specially modified Lancasters of No. 617 Squadron breached the Möhne and Eder dams in the Ruhr with Barnes Wallis’s “bouncing bomb”, which skipped across the water; after the raid the squadron was known as the “Dambusters”. In November 1944 Lancasters sank the German battleship Tirpitz with 5-tonne Tallboy bombs, and some were modified to carry the 10-tonne Grand Slam.',
          ),
          t(
            'Savaşın son günlerinde Lancaster’lar bomba yerine yiyecek taşıdı: Nisan–Mayıs 1945’te açlık çeken Hollanda halkına havadan erzak atıldı.',
            'In the last days of the war Lancasters carried food instead of bombs: in April and May 1945 they dropped supplies to the starving people of the Netherlands.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır ve en büyük bomba yükünü taşır: 14 × 1000 lb, 14 × 500 lb ya da alan bombardımanı için 14 × 250 lb. Savunması burun, sırt ve kuyruk taretlerindeki 7,7 mm makinelilerdir; altı korumasızdır. Yavaş ve hantaldır, refakat ya da gece ister.',
        'In the game it is a heavy bomber with the largest bomb load: 14 × 1,000 lb, 14 × 500 lb or, for area bombing, 14 × 250 lb. Its defence is .303 in guns in the nose, dorsal and tail turrets; its underside is unprotected. It is slow and ponderous and needs an escort or the night.',
      ),
    ],
  },
  {
    id: 'bf109g',
    summary: t(
      '“Gustav”: daha güçlü, daha ağır; en çok üretilen 109 sürümü.',
      'The “Gustav”: more powerful, heavier, and the most-produced 109 version.',
    ),
    lead: t(
      'Bf 109 G, pilotların “Gustav” dediği sürüm, daha büyük DB 605 motoru ve giderek ağırlaşan silahlarıyla 1942’den savaşın sonuna kadar Alman avcı gücünün çoğunu oluşturdu. G-6 en çok üretilen Bf 109 sürümüdür. Gücü arttı, ama her yeni yük uçağı biraz daha ağır uçar yaptı.',
      'The Bf 109 G, the version pilots called the “Gustav”, with the larger DB 605 engine and ever-heavier armament, made up most of the German fighter force from 1942 to the end of the war. The G-6 was the most-produced Bf 109 version. Its power grew, but each new load made it a little heavier to fly.',
    ),
    facts: [
      { k: K.service, v: t('1942; G-6 1943', '1942; the G-6 in 1943') },
      { k: K.maker, v: t('Messerschmitt AG ve lisanslı fabrikalar', 'Messerschmitt AG and licensed factories') },
      { k: K.built, v: t('Bf 109 ailesi yaklaşık 34.000; bunun büyük kısmı G sürümü', 'Bf 109 family about 34,000, most of them G versions') },
      { k: K.engine, v: t('Daimler-Benz DB 605A, ters V12, yaklaşık 1.475 PS; bazılarında MW 50 su-metanol takviyesi', 'Daimler-Benz DB 605A, inverted V12, about 1,475 PS; MW 50 water-methanol boost on some') },
      { k: K.speed, v: t('Yaklaşık 630 km/sa, 6.600 m’de', 'About 630 km/h at 6,600 m') },
      { k: K.guns, v: t('Pervane göbeğinden 1 × 20 mm MG 151/20 (ya da 30 mm MK 108), motor kaputunda 2 × 13 mm MG 131; isteğe bağlı kanat altı 2 × 20 mm gondol', '1 × 20 mm MG 151/20 (or 30 mm MK 108) through the hub, 2 × 13 mm MG 131 above the engine; optional 2 × 20 mm underwing gondolas') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,92 m / 9,02 m', '9.92 m / 9.02 m') },
    ],
    sections: [
      {
        h: t('Daha fazla güç, daha fazla ağırlık', 'More power, more weight'),
        p: [
          t(
            'G sürümünde daha büyük DB 605 motoru geldi. G-6’da motor kaputundaki makineliler 13 mm MG 131’lere büyütüldü; bunların mekanizması kaputa sığmadığı için iki yanda çıkıntılar oluştu ve uçak Almanlar arasında “Beule” (şişlik) diye anıldı. Bombardıman uçaklarına karşı kanat altına iki 20 mm top gondolu ya da pervane göbeğine 30 mm MK 108 topu takılabiliyordu.',
            'The G brought the larger DB 605 engine. On the G-6 the cowling guns were enlarged to 13 mm MG 131s; their breeches did not fit under the cowling, so bulges appeared on either side and the type was nicknamed the “Beule” (bump). Against bombers it could carry two 20 mm cannon gondolas under the wings or a 30 mm MK 108 in the propeller hub.',
          ),
          t(
            'Her ek, Bf 109’u biraz daha ağırlaştırdı ve yüksek hızdaki ağır kumandaları daha da belirgin oldu. Gondollu Gustav’lar bombardıman uçaklarına karşı güçlüydü ama avcılara karşı hantallaşıyordu.',
            'Each addition made the Bf 109 a little heavier, and its heavy controls at high speed became more noticeable still. Gondola-armed Gustavs were strong against bombers but sluggish against fighters.',
          ),
        ],
      },
      {
        h: t('Her cephede', 'On every front'),
        p: [
          t(
            'Bf 109 G, Doğu Cephesi’nde, Akdeniz’de ve Almanya’yı Amerikan gündüz bombardımanına karşı savunmada savaştı. Tarihin en çok düşürme kaydeden pilotu Erich Hartmann, düşürmelerinin çoğunu Bf 109 G ile yaptı. Finlandiya, Macaristan, Romanya, Bulgaristan ve İsviçre de Gustav kullandı; Finlandiya’daki 109’lar 1950’lerin ortasına kadar uçtu.',
            'The Bf 109 G fought on the Eastern Front, in the Mediterranean and in the defence of Germany against American daylight bombing. Erich Hartmann, the highest-scoring fighter pilot in history, made most of his claims in the Bf 109 G. Finland, Hungary, Romania, Bulgaria and Switzerland also flew the Gustav; Finland’s 109s flew until the mid-1950s.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır: hızlıdır, iyi tırmanır ve MW 50 ile kısa süreli acil güç kullanır. Bombardıman uçaklarına karşı kanat altı 20 mm gondolları ya da araştırmayla gelen 30 mm burun topu takılabilir; bunlar onu ağırlaştırır. Yüksek hızda kumandası ağırlaşır.',
        'In the game it is an energy fighter: fast, a strong climber, with a short burst of MW 50 emergency power. Against bombers it can carry the 20 mm underwing gondolas or, once researched, the 30 mm hub cannon, which make it heavier. Its controls stiffen at high speed.',
      ),
    ],
  },
  {
    id: 'g4m2',
    summary: t(
      'Donanmanın uzun menzilli bombardıman uçağı: Prince of Wales’i batırdı, ama korumasız depoları yüzünden kolay yandı.',
      'The Navy’s long-range bomber: it sank the Prince of Wales, but its unprotected tanks made it burn easily.',
    ),
    lead: t(
      'Mitsubishi G4M (Donanma Tip 1 Kara Taarruz Uçağı), Japon donanmasının savaş boyunca kullandığı kara üslü ana bombardıman ve torpido uçağıydı; Müttefikler ona “Betty” kod adını verdi. Çift motorlu bir uçak için olağanüstü bir menzili vardı. Bu menzil, kanatlardaki büyük ve korumasız yakıt depolarıyla sağlanmıştı; uçak birkaç isabetle tutuşabiliyordu.',
      'The Mitsubishi G4M (Navy Type 1 Attack Bomber) was the Japanese Navy’s main land-based bomber and torpedo aircraft throughout the war; the Allies gave it the code name “Betty”. For a twin-engined aircraft it had an extraordinary range. That range came from large, unprotected fuel tanks in the wings, and a few hits could set the aircraft on fire.',
    ),
    facts: [
      { k: K.first, v: t('23 Ekim 1939 (prototip); G4M2 1942 sonu', '23 October 1939 (prototype); the G4M2 in late 1942') },
      { k: K.service, v: t('1941; G4M2 1943', '1941; the G4M2 in 1943') },
      { k: K.designer, v: t('Kiro Honjo', 'Kiro Honjo') },
      { k: K.maker, v: t('Mitsubishi', 'Mitsubishi') },
      { k: K.built, v: t('Yaklaşık 2.400 (bütün sürümler)', 'About 2,400 (all variants)') },
      { k: K.engine, v: t('2 × Mitsubishi Kasei 21, 14 silindirli çift sıralı yıldız, 1.800 bg', '2 × Mitsubishi Kasei 21, 14-cylinder twin-row radial, 1,800 hp') },
      { k: K.speed, v: t('Yaklaşık 437 km/sa, 4.600 m’de', 'About 437 km/h at 4,600 m') },
      { k: K.guns, v: t('Sırt taretinde ve kuyrukta 20 mm Tip 99 top, burunda ve yanlarda 7,7 mm Tip 92; 1.000 kg’a kadar bomba ya da bir 800 kg’lık torpido', '20 mm Type 99 cannon in the dorsal turret and the tail, 7.7 mm Type 92 guns in the nose and at the sides; up to 1,000 kg of bombs or one 800 kg torpedo') },
      { k: K.crew, v: t('7', '7') },
      { k: K.size, v: t('24,89 m / 19,97 m', '24.89 m / 19.97 m') },
    ],
    sections: [
      {
        h: t('Menzil her şeyin önünde', 'Range before everything'),
        p: [
          t(
            'Donanma 1937’de G3M’in yerine, iki motorla çok daha uzun menzilli ve daha hızlı bir bombardıman uçağı istedi. Kiro Honjo’nun ekibi dört motor önerdi, ama donanma iki motorda diretti. İstenen menzile ulaşmanın tek yolu, kanatları büyük yakıt depolarına çevirmek ve zırhtan, depo korumasından vazgeçmekti.',
            'In 1937 the Navy asked for a bomber to replace the G3M, with far more range and speed on two engines. Kiro Honjo’s team proposed four engines, but the Navy insisted on two. The only way to reach the required range was to turn the wings into large fuel tanks and to give up armour and tank protection.',
          ),
          t(
            'Ortaya puro biçimli kalın gövdesiyle tanınan bir uçak çıktı; prototip Ekim 1939’da uçtu ve G4M 1941’de hizmete girdi. Mürettebat gövdenin biçiminden ötürü ona “puro” diyordu; kolay tutuşması yüzünden başka adlar da taktılar.',
            'The result was an aircraft known for its fat, cigar-shaped fuselage; the prototype flew in October 1939 and the G4M entered service in 1941. Its crews called it the “cigar” for the shape of the fuselage; because it caught fire so easily it earned other names too.',
          ),
        ],
      },
      {
        h: t('Prince of Wales ve Repulse', 'Prince of Wales and Repulse'),
        p: [
          t(
            '10 Aralık 1941’de Çinhindi’ndeki üslerden kalkan G4M ve G3M’ler, Malaya açıklarında İngiliz zırhlısı Prince of Wales ile muharebe kruvazörü Repulse’ı torpido ve bombalarla batırdı. Açık denizde seyreden ve kendini savunan ana muharebe gemileri ilk kez yalnız uçaklarla batırılmıştı.',
            'On 10 December 1941 G4Ms and G3Ms flying from bases in Indochina sank the British battleship Prince of Wales and the battlecruiser Repulse off Malaya with torpedoes and bombs. It was the first time capital ships under way at sea and defending themselves had been sunk by aircraft alone.',
          ),
          t(
            'Savaşın ilk aylarında G4M’ler Filipinler’den Avustralya’nın kuzeyine kadar geniş bir alanda hedefleri bombaladı. Ama 1942’den sonra, Guadalcanal ve Solomon Adaları üzerinde avcılarla ve yoğun uçaksavar ateşiyle karşılaşınca kayıplar hızla arttı. 18 Nisan 1943’te Amiral Isoroku Yamamoto, bindiği G4M’in Bougainville üzerinde P-38’lerce düşürülmesiyle öldü.',
            'In the first months of the war G4Ms bombed targets over a vast area, from the Philippines to northern Australia. But from 1942, over Guadalcanal and the Solomon Islands, they met fighters and heavy anti-aircraft fire and losses rose quickly. On 18 April 1943 Admiral Isoroku Yamamoto was killed when the G4M carrying him was shot down by P-38s over Bougainville.',
          ),
        ],
      },
      {
        h: t('G4M2 ve savaşın sonu', 'The G4M2 and the end of the war'),
        p: [
          t(
            'G4M2 daha güçlü Kasei 21 motorları, dört palalı pervaneler, yeni bir kanat, daha çok yakıt ve sırtında 20 mm’lik güçle dönen bir taret getirdi; 1943’te hizmete girdi. Depo koruması ancak son sürüm G4M3’te, menzilden vazgeçilerek sağlandı.',
            'The G4M2 brought more powerful Kasei 21 engines, four-bladed propellers, a new wing, more fuel and a power-operated dorsal turret with a 20 mm cannon; it entered service in 1943. Tank protection came only with the final G4M3, at the cost of range.',
          ),
          t(
            '1945’te bazı G4M2’ler gövdelerinin altında roket motorlu Ohka intihar uçağını taşıdı. Ağustos 1945’te, beyaza boyanmış ve yeşil haç işaretli iki G4M Japon teslim heyetini Ie Shima’ya götürdü.',
            'In 1945 some G4M2s carried the rocket-powered Ohka suicide aircraft under the fuselage. In August 1945 two G4Ms, painted white with green crosses, flew the Japanese surrender delegation to Ie Shima.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: bomba bölmesinde dört 250 kg’lık ya da on iki 60 kg’lık bomba, ağır bomba araştırmasıyla tek bir 800 kg’lık bomba taşır. Yakıtı çok uzun süre yeter. Kendini sırt taretindeki ve kuyruktaki 20 mm toplarla, burundaki ve yanlardaki 7,7 mm tüfeklerle savunur. Ama zırhı yok denecek kadar azdır ve dayanıksızdır: avcılara karşı refakat ister.',
        'In the game it is a level bomber: its bomb bay holds four 250 kg or twelve 60 kg bombs, or a single 800 kg bomb once heavy bombs are researched. Its fuel lasts a very long time. It defends itself with 20 mm cannon in the dorsal turret and the tail and 7.7 mm guns in the nose and at the sides. But it has almost no armour and is fragile, so it needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'b6n2',
    summary: t(
      'B5N’in ardılı olan gemi taarruz uçağı: çok daha hızlıydı, ama savaşa Japon uçak gemilerinin gücünü yitirdiği dönemde girdi.',
      'The carrier attack aircraft that succeeded the B5N: much faster, but it entered the war as Japan’s carrier force was losing its strength.',
    ),
    lead: t(
      'Nakajima B6N Tenzan, Japon donanmasının B5N’in yerine geliştirdiği üç kişilik, tek motorlu gemi taarruz uçağıydı; Müttefikler ona “Jill” kod adını verdi. Torpido ya da 800 kg bomba taşıyordu. B5N’den çok daha hızlıydı, ama savaşa geç ve Japon uçak gemilerinin büyük kayıplar verdiği bir dönemde girdi; çoğu kara üslerinden uçtu.',
      'The Nakajima B6N Tenzan was the three-seat, single-engined carrier attack aircraft the Japanese Navy developed to replace the B5N; the Allies gave it the code name “Jill”. It carried a torpedo or 800 kg of bombs. It was much faster than the B5N, but it entered the war late, at a time when Japan’s carriers had suffered heavy losses, and most of them flew from land bases.',
    ),
    facts: [
      { k: K.first, v: t('14 Mart 1941 (B6N1 prototipi)', '14 March 1941 (B6N1 prototype)') },
      { k: K.service, v: t('1943', '1943') },
      { k: K.maker, v: t('Nakajima', 'Nakajima') },
      { k: K.built, v: t('1.268 (bütün sürümler)', '1,268 (all variants)') },
      { k: K.engine, v: t('Mitsubishi Kasei 25, 14 silindirli çift sıralı yıldız, 1.850 bg', 'Mitsubishi Kasei 25, 14-cylinder twin-row radial, 1,850 hp') },
      { k: K.speed, v: t('482 km/sa, 4.900 m’de', '482 km/h at 4,900 m') },
      { k: K.guns, v: t('Arka kokpitte ve karın tünelinde birer 7,7 mm Tip 92; bir 800 kg’lık torpido ya da 800 kg’a kadar bomba', 'One 7.7 mm Type 92 in the rear cockpit and one in a ventral tunnel; one 800 kg torpedo or up to 800 kg of bombs') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('14,89 m / 10,87 m', '14.89 m / 10.87 m') },
    ],
    sections: [
      {
        h: t('Asansöre sığan uçak', 'Built to fit the lift'),
        p: [
          t(
            'Donanma 1939’da B5N’in yerine, aynı silah yükünü taşıyan ama daha hızlı ve daha uzun menzilli bir uçak istedi. Uçak gemilerinin asansörleri yüzünden boy 11 metreyi geçemezdi. B6N’in kendine özgü, öne doğru yatık dikey kuyruğu bu sınırdan doğdu; dış kanatlar da gemide yer kaplamasın diye katlanıyor, açıklık 14,9 metreden 6,3 metreye iniyordu.',
            'In 1939 the Navy asked for a replacement for the B5N that would carry the same weapons but fly faster and farther. Because of the carriers’ lifts the aircraft could be no longer than 11 metres. That limit gave the B6N its distinctive forward-swept fin and rudder; the outer wings also folded to save space on board, reducing the span from 14.9 to 6.3 metres.',
          ),
          t(
            'Prototip 14 Mart 1941’de uçtu. Nakajima’nın Mamoru motoru beklenen gücü veremedi ve denemelerde uçak motorun torku yüzünden sert yalpalıyordu; dikey kuyruk inceltilip sola doğru iki dereceden biraz fazla açıyla yerleştirildi.',
            'The prototype flew on 14 March 1941. Nakajima’s Mamoru engine never delivered the power it promised, and in trials the aircraft rolled badly from engine torque; the fin was thinned and set at an angle of just over two degrees to the left.',
          ),
        ],
      },
      {
        h: t('Kasei motoruyla B6N2', 'The Kasei-engined B6N2'),
        p: [
          t(
            'Temmuz 1943’e dek 133 B6N1 yapıldıktan sonra üretim, Mitsubishi’nin Kasei 25 motoruna geçti: bu sürüm B6N2’dir ve Tenzan’ların büyük çoğunluğu onunla yapıldı. Kasei’nin gücü Mamoru’nunkine yakındı; uçak 480 km/sa’i aşan hızıyla B5N’den belirgin biçimde hızlıydı.',
            'After 133 B6N1s had been built by July 1943, production switched to Mitsubishi’s Kasei 25 engine: this version is the B6N2, and most Tenzans were built with it. The Kasei’s power was close to the Mamoru’s, and at over 480 km/h the aircraft was clearly faster than the B5N.',
          ),
          t(
            'Tenzan uçak gemilerinden ilk kez 19 Haziran 1944’te Filipin Denizi Muharebesi’nde savaştı. Bu muharebede Japon uçak gemisi kuvveti ağır kayıplar verdi; sonrasında B6N2’ler çoğunlukla kara üslerinden uçtu.',
            'The Tenzan first fought from carriers on 19 June 1944, at the Battle of the Philippine Sea. The Japanese carrier force suffered heavy losses in that battle; afterwards B6N2s mostly flew from land bases.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: gövde altında iki 250 kg’lık ya da altı 60 kg’lık bomba, ağır bomba araştırmasıyla tek bir 800 kg’lık bomba taşır. B5N’den çok daha hızlı tırmanır ve uçar. Kendini arkadaki ve karındaki birer 7,7 mm tüfekle savunur; zırhı ve depo koruması yok denecek kadar azdır, avcılara karşı refakat ister.',
        'In the game it is a level bomber: under the fuselage it carries two 250 kg or six 60 kg bombs, or a single 800 kg bomb once heavy bombs are researched. It climbs and flies much faster than the B5N. It defends itself with one 7.7 mm gun at the rear and one in the belly; it has next to no armour or tank protection and needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'he177a5',
    summary: t(
      'Dört motorun gücünü iki pervaneye veren Alman ağır bombardıman uçağı: hızlıydı, uzun menzilliydi, ama motorlarıyla uzun süre uğraştırdı.',
      'The German heavy bomber that put the power of four engines into two propellers: fast and long-ranged, but its engines gave years of trouble.',
    ),
    lead: t(
      'Heinkel He 177 Greif, Luftwaffe’nin savaş boyunca hizmete soktuğu tek uzun menzilli ağır bombardıman uçağıdır. Her naselinde yan yana iki motor tek bir pervaneyi döndürür; böylece dört motorlu bir uçağın gücü iki motorlu bir uçağın sürtünmesiyle taşınacaktı. Bu çift motorlar uçuşta alev alma ünüyle tanındı ve uçağın hizmete girmesini yıllarca geciktirdi. A-5, gövdesi uzatılmış ve kanadı güçlendirilmiş ana üretim sürümüdür.',
      'The Heinkel He 177 Greif was the only long-range heavy bomber the Luftwaffe put into service during the war. In each nacelle two engines side by side drive a single propeller, so that the power of a four-engined aircraft would be carried with the drag of a twin. These coupled engines became notorious for catching fire in flight and held back the aircraft’s service for years. The A-5, with its lengthened fuselage and strengthened wing, is the main production version.',
    ),
    facts: [
      { k: K.first, v: t('Kasım 1939 (prototip He 177 V1)', 'November 1939 (prototype He 177 V1)') },
      { k: K.service, v: t('1942', '1942') },
      { k: K.maker, v: t('Ernst Heinkel Flugzeugwerke; lisansla Arado', 'Ernst Heinkel Flugzeugwerke; under licence by Arado') },
      { k: K.built, v: t('Yaklaşık 1.100–1.170, bütün sürümler (kaynaklar ayrışır)', 'About 1,100–1,170, all variants (sources differ)') },
      { k: K.engine, v: t('2 × Daimler-Benz DB 610, her biri iki DB 605’in tek pervaneyi döndüren çifti; her biri yaklaşık 2.950 PS (kalkış)', '2 × Daimler-Benz DB 610, each a coupled pair of DB 605s driving one propeller; about 2,950 PS each (take-off)') },
      { k: K.speed, v: t('488 km/sa (6.000 m)', '488 km/h (6,000 m)') },
      { k: K.guns, v: t('Burunda 7,92 mm MG 81; Bola gondolunun önünde 20 mm MG 151, arkasında 13 mm MG 131; sırtta önde uzaktan kumandalı taretle iki, arkada bir MG 131; kuyrukta 20 mm MG 151', 'A 7.92 mm MG 81 in the nose; a 20 mm MG 151 at the front of the Bola gondola and a 13 mm MG 131 at its rear; two MG 131s in a remote-controlled forward dorsal turret and one in the rear dorsal turret; a 20 mm MG 151 in the tail') },
      { k: K.crew, v: t('6', '6') },
      { k: K.size, v: t('31,44 m / 22,0 m', '31.44 m / 22.0 m') },
    ],
    sections: [
      {
        h: t('Dört motor, iki pervane', 'Four engines, two propellers'),
        p: [
          t(
            'He 177’den büyük bir bombardıman uçağının orta açılı dalışla da bomba atması istendi. Dört ayrı nasel sürtünmeyi ve uçağın ağırlığını artıracağı için Heinkel her kanada iki motorlu tek bir nasel koydu: önce iki DB 601’den oluşan DB 606, sonra iki DB 605’ten oluşan DB 610. İki motor ortak bir dişli kutusuyla tek pervaneyi döndürür.',
            'The He 177 was a large bomber that was also required to dive-bomb at moderate angles. Four separate nacelles would have added drag and weight, so Heinkel gave each wing a single nacelle holding two engines: first the DB 606, made of two DB 601s, then the DB 610, made of two DB 605s. The two engines drive one propeller through a common gearbox.',
          ),
          t(
            'Sıkışık kaportalar uçuşta sık sık alev aldı ve uçağa “Reichsfeuerzeug” (Reich’ın çakmağı) lakabını kazandırdı. Egzoz düzeni, yakıt ve yağ sızıntıları, havalandırmanın ve bakım erişiminin yetersizliği sorunu büyüttü. Seri üretimde yapılan çok sayıda değişiklik ve DB 610 yangınları büyük ölçüde azalttı, ama ün uçağın üzerinde kaldı.',
            'The cramped cowlings often caught fire in flight and earned the aircraft the nickname “Reichsfeuerzeug” (the Reich’s lighter). The exhaust layout, fuel and oil leaks, and poor ventilation and maintenance access made the problem worse. Many changes during production and the DB 610 greatly reduced the fires, but the reputation stayed with the aircraft.',
          ),
        ],
      },
      {
        h: t('A-3’ten A-5’e', 'From the A-3 to the A-5'),
        p: [
          t(
            'Erken uçaklar yönde kararsızdı ve bombayı isabetsiz atıyordu. A-3 ile kanadın arkasındaki gövde 1,6 m uzatıldı; sonraki bütün He 177’ler bu uzun gövdeyle üretildi. A-5 güçlendirilmiş kanat, kısaltılmış amortisör bacakları ve kanat altında dış askılar getirdi.',
            'Early aircraft were unsteady in yaw and bombed inaccurately. The A-3 lengthened the fuselage behind the wing by 1.6 m, and every later He 177 was built with the longer fuselage. The A-5 brought a strengthened wing, shortened undercarriage oleo legs and external racks under the wings.',
          ),
          t(
            'Savunma silahları da büyüdü: kokpitin arkasında uzaktan kumandalı, iki MG 131’li FDL 131Z sırt tareti; arka sırtta elle kullanılan bir MG 131 tareti; kuyrukta kabarık camlı nişancı yerinde çoğunlukla 20 mm MG 151. Burnun altındaki uzun Bola gondolunun önünde 20 mm top, arkasında 13 mm makineli vardır. Ana takım her naselde iki bacaktan oluşur: içteki içe, dıştaki dışa kanattaki yuvasına toplanır.',
            'The defensive guns grew as well: the remote-controlled FDL 131Z dorsal turret with two MG 131s behind the cockpit, a manned MG 131 turret on the rear of the back, and in the tail, behind bulged glazing, usually a 20 mm MG 151. The long Bola gondola under the nose has a 20 mm cannon at its front and a 13 mm machine gun at its rear. Each nacelle has two main undercarriage legs: the inner one retracts inward, the outer one outward into its well in the wing.',
          ),
        ],
      },
      {
        h: t('İngiltere, Akdeniz ve Doğu', 'Britain, the Mediterranean and the East'),
        p: [
          t(
            'He 177’ler 1944’ün başında İngiltere’ye yapılan Steinbock gece akınlarına katıldı. KG 40’ın ve KG 100’ün uçakları radyoyla güdümlenen Hs 293 süzülen bombasını ve Fritz X’i taşıyarak Müttefik gemilerine saldırdı. Doğu Cephesi’nde de kullanıldı; 1944’ün ikinci yarısında yakıt sıkıntısı uçuşlarını büyük ölçüde durdurdu.',
            'He 177s took part in the Steinbock night raids on Britain early in 1944. The aircraft of KG 40 and KG 100 attacked Allied shipping with the radio-guided Hs 293 glide bomb and the Fritz X. The type was also used on the Eastern Front; in the second half of 1944 the fuel shortage largely grounded it.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır ve yalnız yatay bombardıman yapar. Uzun bölmesine on iki SC 250, altı SC 500 ya da kırk sekiz SC 50, ağır bomba askısıyla dört SC 1000 alır; kanat köklerinin altındaki iki askıyla toplam yükü 6 tondur. Yüksekte He 111’den ve B-17G’den hızlıdır ama büyük ve ağırdır, yavaş döner. Sırttaki uzaktan kumandalı çift 13 mm taret üst yarıküreyi, arka sırt tareti, Bola’nın arka makinelisi ve kuyruktaki 20 mm top arkayı korur; Bola’nın önündeki 20 mm top ve burundaki MG 81 öne ateş eder.',
        'In the game it is a heavy bomber that only bombs in level flight. Its long bay takes twelve SC 250s, six SC 500s or forty-eight SC 50s, or four SC 1000s with the heavy bomb rack; with the two racks under the wing roots the total load is 6 tonnes. At altitude it is faster than the He 111 and the B-17G, but it is big and heavy and turns slowly. The remote-controlled twin 13 mm dorsal turret covers the upper hemisphere; the rear dorsal turret, the rear gun of the Bola and the 20 mm cannon in the tail cover the rear, and the 20 mm cannon at the front of the Bola and the nose MG 81 fire forward.',
      ),
    ],
  },
  {
    id: 'hs129b2',
    summary: t(
      'Zırhlı burnunda tek pilot taşıyan çift motorlu saldırı uçağı: Doğu Cephesi’nde tanklara karşı kullanıldı, motorları ise hep sorun oldu.',
      'A twin-engined attack aircraft with a single pilot in an armoured nose: it was used against tanks on the Eastern Front, but its engines were always a problem.',
    ),
    lead: t(
      'Henschel Hs 129, Luftwaffe’nin yere yakın saldırı için özel olarak tasarlanmış ilk uçağıydı. Pilot, burnu oluşturan kaynaklı çelik zırhın içinde oturuyordu; iki motor kanatlarda, silahlar burnun yanlarındaydı. Ele geçirilen Fransız Gnome-Rhône motorlarıyla 1942’de cepheye çıkan B sürümü Doğu Cephesi’nde, Kuzey Afrika’da ve Romanya hava kuvvetlerinde kullanıldı.',
      'The Henschel Hs 129 was the Luftwaffe’s first aircraft designed specifically for close-support attack. The pilot sat inside welded steel armour that formed the nose; the two engines were on the wings and the guns along the sides of the nose. The B version, which reached the front in 1942 with captured French Gnome-Rhône engines, served on the Eastern Front, in North Africa and with the Romanian air force.',
    ),
    facts: [
      { k: K.first, v: t('Mayıs 1939 (prototip)', 'May 1939 (prototype)') },
      { k: K.service, v: t('1942', '1942') },
      { k: K.maker, v: t('Henschel', 'Henschel') },
      { k: K.built, v: t('~870 (kaynaklar biraz farklı)', '~870 (sources differ slightly)') },
      { k: K.engine, v: t('2 × Gnome-Rhône 14M, 14 silindirli çift sıralı yıldız, 700 PS', '2 × Gnome-Rhône 14M, 14-cylinder twin-row radial, 700 PS') },
      { k: K.speed, v: t('407 km/sa, 3.830 m’de', '407 km/h at 3,830 m') },
      { k: K.guns, v: t('2 × 20 mm MG 151/20, 2 × 7,92 mm MG 17; karında 30 mm top gondolu ya da bomba', '2 × 20 mm MG 151/20, 2 × 7.92 mm MG 17; a 30 mm gun pod or bombs under the belly') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('14,2 m / 9,75 m', '14.2 m / 9.75 m') },
    ],
    sections: [
      {
        h: t('Zırhlı burun', 'The armoured nose'),
        p: [
          t(
            'Hava Bakanlığı 1937’de küçük, ağır zırhlı, iki motorlu bir saldırı uçağı istedi. Henschel’in tasarımında burnun ön bölümü pilotu saran kaynaklı çelik levhalardan yapıldı, ön cam kalın zırhlı camdı. Gövdenin kesiti üçgene yakındı ve kokpit o kadar dardı ki motor göstergelerinin bir kısmı motor nasellerinin iç yüzüne, nişangâh da camın önüne, burnun üstüne kondu.',
            'In 1937 the Air Ministry asked for a small, heavily armoured, twin-engined attack aircraft. In Henschel’s design the front of the nose was built from welded steel plates that enclosed the pilot, and the windscreen was thick armoured glass. The fuselage was almost triangular in section, and the cockpit was so cramped that some engine instruments were moved to the inner faces of the engine nacelles and the gunsight was mounted outside, on top of the nose in front of the windscreen.',
          ),
          t(
            'İlk sürüm Argus motorlarıyla çok güçsüz kaldı. B sürümünde Fransa’nın işgalinden sonra ele geçirilen Gnome-Rhône 14M yıldız motorları kullanıldı; uçak bu motorlarla ancak yeterli güce kavuştu, ama tozdan ve bakımsızlıktan çabuk etkilenen motorlar hizmeti boyunca arıza çıkardı.',
            'The first version, with Argus engines, was badly underpowered. The B version used Gnome-Rhône 14M radials captured after the fall of France; with them the aircraft became just about adequately powered, but the engines suffered from dust and poor maintenance and gave trouble throughout its service.',
          ),
        ],
      },
      {
        h: t('Tank avcısı', 'Tank hunter'),
        p: [
          t(
            'Hs 129 B 1942’de Doğu Cephesi’ne çıktı. Burundaki iki 20 mm top ve iki makineli tüfeğe karnına takılan kitlerle daha ağır silahlar eklendi: önce 30 mm MK 101 topu, sonra 37 mm’lik ve en sonunda 75 mm’lik toplar. 30 mm top yeni Sovyet tanklarının zırhına karşı yetersiz kaldı. Uçak 1943 yazında Kursk’ta Sovyet tank birliklerine karşı kullanıldı; savaşın sonuna doğru üretim durdu.',
            'The Hs 129 B reached the Eastern Front in 1942. To the two 20 mm cannon and two machine guns in the nose, kits under the belly added heavier weapons: first the 30 mm MK 101, later 37 mm and finally 75 mm guns. The 30 mm gun proved inadequate against the armour of the newer Soviet tanks. The aircraft was used against Soviet tank units at Kursk in the summer of 1943; production ended before the end of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda tek kişilik saldırı uçağıdır: burnunda iki 20 mm top ve iki 7,92 mm tüfek vardır, karnına altı SC 50, bir SC 250 ya da R2 kitinin 30 mm MK 101 top gondolu takılır, kanat altına birer SC 50. Pilot zırhlı küvettedir, yerden ateşe dayanıklıdır; ama motorları zayıftır, yavaş tırmanır ve avcılardan kaçamaz, refakat ister.',
        'In the game it is a single-seat attack aircraft: two 20 mm cannon and two 7.92 mm machine guns in the nose, six SC 50s, one SC 250 or the R2 kit’s 30 mm MK 101 gun pod under the belly, and one SC 50 under each wing. The pilot sits in an armoured tub and stands up well to ground fire; but its engines are weak, it climbs slowly and cannot outrun fighters, so it needs an escort.',
      ),
    ],
  },
  {
    id: 'me410a1',
    summary: t(
      'Başarısız Me 210’dan doğan iki kişilik hızlı bombardıman ve ağır avcı: gövdesinin iki yanında uzaktan kumandalı makineli barbetler taşır.',
      'The two-seat fast bomber and heavy fighter born from the failed Me 210: it carries remote-controlled machine-gun barbettes on both sides of its fuselage.',
    ),
    lead: t(
      'Messerschmitt Me 410 Hornisse (eşek arısı), Bf 110’un yerini alması beklenen ama uçuşu kusurlu çıkan Me 210’un düzeltilmiş hâlidir. Daha güçlü DB 603 motorları, uzatılmış gövdesi ve otomatik hücum kenarı yarıklarıyla 1943’te hizmete girdi. Gece İngiltere’ye hızlı bombardıman akınları yaptı, gündüz Amerikan bombardıman kutularına saldırdı, sonunda keşif uçağı olarak kaldı.',
      'The Messerschmitt Me 410 Hornisse (hornet) is the corrected form of the Me 210, which was meant to replace the Bf 110 but proved to have flawed handling. With more powerful DB 603 engines, a lengthened fuselage and automatic leading-edge slats it entered service in 1943. It flew fast night bombing raids over Britain, attacked American bomber boxes by day, and ended up as a reconnaissance aircraft.',
    ),
    facts: [
      { k: K.first, v: t('1942 (prototip Me 410 V1)', '1942 (prototype Me 410 V1)') },
      { k: K.service, v: t('1943 (ilk teslimatlar Ocak 1943)', '1943 (first deliveries January 1943)') },
      { k: K.maker, v: t('Messerschmitt (Augsburg) ve Dornier (Münih)', 'Messerschmitt (Augsburg) and Dornier (Munich)') },
      { k: K.built, v: t('Yaklaşık 1.160–1.190, bütün sürümler (kaynaklar ayrışır)', 'About 1,160–1,190, all variants (sources differ)') },
      { k: K.engine, v: t('2 × Daimler-Benz DB 603A, ters V12, her biri 1.750 PS (kalkış)', '2 × Daimler-Benz DB 603A, inverted V12, 1,750 PS each (take-off)') },
      { k: K.speed, v: t('624 km/sa (6.700 m)', '624 km/h (6,700 m)') },
      { k: K.guns, v: t('Burunda 2 × 20 mm MG 151/20 ve 2 × 7,92 mm MG 17; gövdenin iki yanında uzaktan kumandalı FDSL 131/1B barbetlerinde birer 13 mm MG 131; 1.000 kg’a kadar bomba', '2 × 20 mm MG 151/20 and 2 × 7.92 mm MG 17 in the nose; one 13 mm MG 131 in each of the remote-controlled FDSL 131/1B barbettes on the fuselage sides; up to 1,000 kg of bombs') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('16,35 m / 12,48 m', '16.35 m / 12.48 m') },
    ],
    sections: [
      {
        h: t('Me 210’un düzeltilmesi', 'Fixing the Me 210'),
        p: [
          t(
            'Me 210’un uçuş denemelerinde boyuna kararlılığı zayıf çıktı ve değişikliklere rağmen yetersiz bulundu; kaza oranı yüksekti. Üretimi 14 Nisan 1942’de durduruldu. Messerschmitt aynı uçağı daha güçlü Daimler-Benz DB 603A motorlarıyla yeniden kurdu, gövdeyi uzattı ve ilk Me 210’larda bulunup sonra kaldırılan otomatik hücum kenarı yarıklarını geri getirdi; dış kanadın planı da değişti. Yeni ada Me 410 dendi.',
            'In flight testing the Me 210 showed poor longitudinal stability and, despite modifications, was judged unsatisfactory; its accident rate was high. Production was halted on 14 April 1942. Messerschmitt rebuilt the same aircraft with more powerful Daimler-Benz DB 603A engines, lengthened the fuselage and brought back the automatic leading-edge slats that the earliest Me 210s had had and later lost; the outer wing planform was also revised. The new aircraft was called the Me 410.',
          ),
          t(
            'Pilot önde, nişancı arkada geriye bakarak oturur. Nişancı kendi silahını tutmaz: gövdenin iki yanındaki yuvarlak FDSL 131/1B barbetlerinde birer 13 mm MG 131 vardır ve nişancı onları arka kokpitten uzaktan yönetir. Burnun altındaki bölme bomba alır, kanatların altına dört 50 kg’lık bomba askısı eklendi.',
            'The pilot sits in front and the gunner behind, facing aft. The gunner has no hand-held gun: each of the round FDSL 131/1B barbettes on the fuselage sides holds a 13 mm MG 131, aimed remotely from the rear cockpit. The bay under the nose takes bombs, and racks for four 50 kg bombs were added under the wings.',
          ),
        ],
      },
      {
        h: t('Hızlı bombardımandan bombardıman avcısına', 'From fast bomber to bomber destroyer'),
        p: [
          t(
            'Teslimatlar Ocak 1943’te başladı. İngiltere üzerinde ilk uçan birlik V./KG 2 oldu; ilk Me 410’unu 13–14 Temmuz 1943 gecesi bir Mosquito’ya kaybetti. Me 410’lar 1944’ün başındaki Londra bombardımanlarında önemli rol oynadı.',
            'Deliveries began in January 1943. The first unit to fly over Britain was V./KG 2, which lost its first Me 410 to a Mosquito on the night of 13–14 July 1943. Me 410s played a prominent part in the bombing of London early in 1944.',
          ),
          t(
            'ZG 26 ve ZG 76 ise onu gündüz Amerikan bombardıman kutularına karşı kullandı: refakatsiz bombardıman uçaklarına karşı 1943 boyunca kısmen başarılı oldu. Bazıları 50 mm BK 5 topuyla 900 m’den uzaktan ateş edebiliyordu, ama top sık tutukluk yapıyordu. 1944 ortasında Me 410’lar Reich savunmasından çekildi ve yalnız keşifte kaldı; üretim, ağır silahlı tek motorlu avcılar yeğlenerek 1944’te bitti.',
            'ZG 26 and ZG 76, by contrast, used it by day against American bomber boxes, and it was moderately successful against unescorted bombers through 1943. Some carried the 50 mm BK 5 cannon and could fire from more than 900 m away, but the gun jammed often. In mid-1944 the Me 410s were withdrawn from the defence of the Reich and stayed on reconnaissance only; production ended in 1944 in favour of heavily armed single-engined fighters.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki kişilik saldırı uçağıdır: burnunda iki 20 mm top ve iki 7,92 mm tüfek, gövdenin iki yanında arka kokpitteki nişancının yönettiği birer 13 mm barbet vardır. Burnun altındaki bölmeye iki SC 500, iki SC 250 ya da sekiz SC 50, dış kanatların altına dört SC 50 alır. Hs 129’dan çok daha hızlıdır ve yüksekte de iyi uçar; ama ağırdır, tek motorlu avcılarla dönüşe girmemelidir.',
        'In the game it is a two-seat attack aircraft: two 20 mm cannon and two 7.92 mm machine guns in the nose, and a 13 mm barbette on each side of the fuselage aimed by the gunner in the rear cockpit. The bay under the nose takes two SC 500s, two SC 250s or eight SC 50s, and four SC 50s go under the outer wings. It is far faster than the Hs 129 and flies well at altitude too, but it is heavy and should not turn with single-engined fighters.',
      ),
    ],
  },
  {
    id: 'ki44',
    summary: t(
      'Ordunun önleme avcısı: çeviklik yerine hız ve tırmanış için yapılmış küçük kanatlı Shoki.',
      'The Army’s interceptor: the small-winged Shoki, built for speed and climb rather than agility.',
    ),
    lead: t(
      'Nakajima Ki-44 Shoki, Japon İmparatorluk Ordusu’nun önleme avcısıydı; Müttefikler ona “Tojo” kod adını verdi. Japon avcılarının çevikliğe dayanan geleneğinden ayrılıyordu: küçük bir kanada büyük bir yıldız motor takılmış, hız ve tırmanış her şeyin önüne konmuştu. Çevik Ki-43’e alışmış pilotlar başta onu sevmedi; ama savaşın sonunda B-29’lara karşı Japonya’yı savunan avcılardan biri oldu.',
      'The Nakajima Ki-44 Shoki was the Imperial Japanese Army’s interceptor; the Allies gave it the code name “Tojo”. It broke with the Japanese tradition of agile fighters: a large radial engine was fitted to a small wing, and speed and climb were put before everything else. Pilots used to the nimble Ki-43 disliked it at first, but by the end of the war it was one of the fighters defending Japan against the B-29s.',
    ),
    facts: [
      { k: K.first, v: t('Ağustos 1940 (prototip)', 'August 1940 (prototype)') },
      { k: K.service, v: t('1942; Ki-44-II 1943', '1942; the Ki-44-II in 1943') },
      { k: K.maker, v: t('Nakajima', 'Nakajima') },
      { k: K.built, v: t('1.225 (bütün sürümler)', '1,225 (all variants)') },
      { k: K.engine, v: t('Nakajima Ha-109, 14 silindirli çift sıralı yıldız, yaklaşık 1.520 bg', 'Nakajima Ha-109, 14-cylinder twin-row radial, about 1,520 hp') },
      { k: K.speed, v: t('Yaklaşık 605 km/sa, 5.200 m’de', 'About 605 km/h at 5,200 m') },
      { k: K.guns, v: t('Ki-44-II Otsu: motor kaputunda 2, kanatlarda 2 olmak üzere 4 × 12,7 mm Ho-103 makineli', 'Ki-44-II Otsu: 4 × 12.7 mm Ho-103 machine guns, two above the engine and two in the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,45 m / 8,84 m', '9.45 m / 8.84 m') },
    ],
    sections: [
      {
        h: t('Önce hız', 'Speed first'),
        p: [
          t(
            'Ordu, Ki-43 ile aynı dönemde Nakajima’dan ikinci bir avcı istedi: bu kez dönüşte değil, hızda ve tırmanışta üstün olacak bir önleme avcısı. Nakajima, bombardıman uçakları için yapılmış Ha-41 yıldız motorunu olabildiğince küçük bir gövdeye ve kısa bir kanada yerleştirdi. Prototip Ağustos 1940’ta uçtu.',
            'At the same time as the Ki-43, the Army asked Nakajima for a second fighter: this time an interceptor that would excel not in turning but in speed and climb. Nakajima fitted the Ha-41 radial, built for bombers, into the smallest possible fuselage with a short wing. The prototype flew in August 1940.',
          ),
          t(
            'Küçük kanadın getirdiği yüksek kanat yüklemesi, iniş hızını ve dönüş yarıçapını büyüttü. Ki-27 ve Ki-43’e alışmış pilotlar uçağı tehlikeli buldu; buna karşın hızı ve tırmanışı, dönemin bütün Japon avcılarından üstündü. Ki-43’teki gibi dönüşte açılan “kelebek” savaş flapları vardı.',
            'The high wing loading that came with the small wing raised the landing speed and widened the turn. Pilots used to the Ki-27 and Ki-43 found the aircraft dangerous; yet its speed and climb were better than those of every other Japanese fighter of the time. Like the Ki-43, it had “butterfly” combat flaps that were lowered in a turn.',
          ),
        ],
      },
      {
        h: t('Cephede', 'At the front'),
        p: [
          t(
            'Ön üretim uçakları Aralık 1941’den sonra Malaya ve Burma’da küçük bir deneme biriminde savaşa girdi. Daha güçlü Ha-109 motorlu Ki-44-II, 1943’te ana üretim sürümü oldu ve Çin’de, Burma’da ve Sumatra’da kullanıldı. Ocak 1945’te Sumatra’daki Palembang petrol rafinerilerini İngiliz uçak gemilerinin saldırısına karşı savunan avcılar arasında Ki-44’ler de vardı.',
            'Pre-production aircraft went into action in Malaya and Burma with a small trials unit after December 1941. The Ki-44-II, with the more powerful Ha-109 engine, became the main production version in 1943 and was used in China, Burma and Sumatra. In January 1945 Ki-44s were among the fighters defending the Palembang oil refineries on Sumatra against British carrier strikes.',
          ),
        ],
      },
      {
        h: t('Japonya’nın savunması', 'Defending Japan'),
        p: [
          t(
            '1944’ten sonra Ki-44 alaylarının çoğu Japonya’ya çekildi. Hızlı tırmanışı, yüksekten gelen B-29’lara yetişmek için en değerli özelliğiydi. Bazı sürümler bombardıman uçaklarına karşı ağır toplar taşıdı; bazı pilotlar da B-29’lara bindirerek saldırdı. Uçak, savaşın sonuna kadar bu görevde kaldı.',
            'From 1944 most Ki-44 regiments were withdrawn to Japan. Its fast climb was its most valuable quality for reaching the B-29s that came in high. Some versions carried heavy cannon against the bombers, and some pilots attacked B-29s by ramming them. The aircraft stayed in this role until the end of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dal-vur avcısıdır: hızlıdır, çok iyi tırmanır ve dalar; ama küçük kanadı yüzünden dönüşü geniştir, iniş hızı yüksektir. Biri motor kaputunda, biri kanatlarda olmak üzere iki çift 12,7 mm makineli taşır. Pilot zırhı ve sızdırmaz deposu vardır ama yakıtı azdır. Kanat altına iki atılabilir yakıt tankı takılabilir.',
        'In the game it is a boom-and-zoom fighter: it is fast and climbs and dives very well, but its small wing gives it a wide turn and a high landing speed. It carries two pairs of 12.7 mm machine guns, one above the engine and one in the wings. It has pilot armour and self-sealing tanks, but little fuel. Two drop tanks can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'ki45',
    summary: t(
      'Ordunun ilk çift motorlu avcısı “Toryu”: uzun menzilli eskort olarak doğdu, bombardıman avcısı ve gece avcısı olarak savaştı.',
      'The Army’s first twin-engined fighter, the “Toryu”: born as a long-range escort, it fought as a bomber destroyer and night fighter.',
    ),
    lead: t(
      'Kawasaki Ki-45 Toryu (“ejderha öldüren”), Japon İmparatorluk Ordusu’nun hizmete giren ilk çift motorlu avcısıdır; Müttefikler ona “Nick” kod adını verdi. Alman Bf 110 gibi, bombardıman uçaklarına uzak hedeflere eşlik edecek iki kişilik bir ağır avcı olarak istendi. Tek motorlu avcılarla dalaşta zorlandı; ama ağır silahları onu bombardıman uçaklarına ve gemilere karşı değerli kıldı.',
      'The Kawasaki Ki-45 Toryu (“dragon slayer”) was the first twin-engined fighter to enter service with the Imperial Japanese Army; the Allies gave it the code name “Nick”. Like the German Bf 110, it was wanted as a two-seat heavy fighter to escort bombers to distant targets. It struggled in dogfights with single-engined fighters, but its heavy guns made it valuable against bombers and ships.',
    ),
    facts: [
      { k: K.first, v: t('Ocak 1939 (prototip)', 'January 1939 (prototype)') },
      { k: K.service, v: t('1942 (Ki-45 Kai)', '1942 (Ki-45 Kai)') },
      { k: K.maker, v: t('Kawasaki', 'Kawasaki') },
      { k: K.built, v: t('Yaklaşık 1.700 (bütün sürümler)', 'About 1,700 (all variants)') },
      { k: K.engine, v: t('2 × Mitsubishi Ha-102, 14 silindirli çift sıralı yıldız, kalkışta 1.080 bg', '2 × Mitsubishi Ha-102, 14-cylinder twin-row radial, 1,080 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 547 km/sa, 7.000 m’de', 'About 547 km/h at 7,000 m') },
      { k: K.guns, v: t('Ki-45 Kai Ko: burunda 2 × 12,7 mm Ho-103, karında 20 mm Ho-3 top, arkada 7,92 mm Tip 98 el tüfeği; kanat altında 2 × 250 kg bomba', 'Ki-45 Kai Ko: 2 × 12.7 mm Ho-103 in the nose, a 20 mm Ho-3 cannon in the belly and a 7.92 mm Type 98 flexible gun in the rear; 2 × 250 kg bombs under the wings') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('15,02 m / 10,6 m', '15.02 m / 10.6 m') },
    ],
    sections: [
      {
        h: t('Uzun bir doğum', 'A long birth'),
        p: [
          t(
            'Ordu 1937’de, Avrupa’daki ağır avcı fikrinden etkilenerek, uzun menzilli iki kişilik çift motorlu bir avcı istedi. Kawasaki’nin ilk prototipi Ocak 1939’da uçtu, ama motorları güvenilmezdi ve uçak beklenen hıza ulaşamadı. Daha güçlü motorlarla yapılan denemeler de sorunları çözmedi.',
            'In 1937, influenced by the heavy-fighter idea in Europe, the Army asked for a long-range, two-seat, twin-engined fighter. Kawasaki’s first prototype flew in January 1939, but its engines were unreliable and the aircraft fell short of the speed expected. Trials with more powerful engines did not solve the problems either.',
          ),
          t(
            'Sonunda gövde ve kanat yeniden tasarlandı ve uçağa Mitsubishi’nin Ha-102 motorları takıldı. Ki-45 Kai (“geliştirilmiş”) adlı bu sürüm Şubat 1942’de “Tip 2 iki kişilik avcı” olarak kabul edildi. İlk üretim sürümü Kai Ko, burnundaki iki 12,7 mm makineliye ek olarak karnında ağır mermili bir 20 mm top taşıyordu; arkadaki telsizci-nişancı kuyruğu bir el tüfeğiyle korurdu.',
            'In the end the fuselage and wing were redesigned and the aircraft was given Mitsubishi’s Ha-102 engines. This version, the Ki-45 Kai (“improved”), was accepted in February 1942 as the “Type 2 two-seat fighter”. The first production version, the Kai Ko, carried a 20 mm cannon with heavy shells in its belly in addition to the two 12.7 mm guns in its nose; the radio operator and gunner in the rear guarded the tail with a flexible gun.',
          ),
        ],
      },
      {
        h: t('Cephede', 'At the front'),
        p: [
          t(
            'Ki-45 Kai Çin’de, Burma’da ve Yeni Gine’de savaştı. Çevik tek motorlu Müttefik avcılarıyla dalaşa girdiğinde ağır kayıplar verdi; ama bombardıman uçaklarına karşı ağır silahları etkiliydi ve uçak konvoy korumasında, gemilere ve kara hedeflerine saldırıda da kullanıldı. Sonraki sürümler burunlarında ya da karınlarında 37 mm’lik bir top taşıdı.',
            'The Ki-45 Kai fought in China, Burma and New Guinea. When it got into dogfights with nimble single-engined Allied fighters it suffered heavy losses, but its heavy guns were effective against bombers, and the aircraft was also used for convoy protection and for attacks on ships and ground targets. Later versions carried a 37 mm cannon in the nose or in the belly.',
          ),
        ],
      },
      {
        h: t('Japonya’nın savunması', 'Defending Japan'),
        p: [
          t(
            'B-29’lar 1944’te Japonya’ya saldırmaya başlayınca Ki-45’ler ana adaların savunmasına çekildi. Gece avcısı olarak kullanılan sürümlerde, Alman gece avcılarındaki gibi yukarıya doğru eğik ateş eden 20 mm toplar vardı. Bazı pilotlar B-29’lara bindirerek saldırdı. Bugün ayakta kalan tek Ki-45, bir gece avcısı, ABD’de Smithsonian Ulusal Hava ve Uzay Müzesi’ndedir.',
            'When the B-29s began attacking Japan in 1944, the Ki-45s were withdrawn to defend the home islands. The versions used as night fighters had 20 mm cannon firing obliquely upwards, as in German night fighters. Some pilots attacked B-29s by ramming them. The only surviving Ki-45 today, a night fighter, is in the Smithsonian National Air and Space Museum in the United States.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Japonya’nın ağır avcısıdır: iki motoru ona iyi bir tırmanış ve yüksekte hız verir, ama tek motorlu avcılarla dönüş savaşına girerse kaybeder; dal-vur saldırısına uygundur. Burnundaki iki 12,7 mm makineli ve karnındaki 20 mm topla bombardıman uçaklarına karşı etkilidir; topun tamburunda yalnız 50 mermi vardır. Arkadaki nişancı kuyruğu korur. Kanat altına iki 250 kg bomba ya da iki atılabilir tank takılabilir.',
        'In the game it is Japan’s heavy fighter: its two engines give it a good climb and speed at altitude, but it loses a turning fight with single-engined fighters; it suits diving attacks. With the two 12.7 mm guns in its nose and the 20 mm cannon in its belly it is effective against bombers, though the cannon’s drum holds only 50 rounds. The gunner in the rear guards the tail. Two 250 kg bombs or two drop tanks can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'a6m5',
    summary: t(
      'Sıfır’ın en çok üretilen sürümü: daha hızlı, daha iyi dalan, ama hâlâ zırhsız.',
      'The most-produced Zero: faster and a better diver, but still unarmoured.',
    ),
    lead: t(
      'A6M5 Model 52, Mitsubishi A6M Sıfır’ın en çok üretilen sürümüdür. Kısaltılmış, ucu yuvarlak kanadı, daha güçlü Sakae 21 motoru ve egzoz itkisiyle A6M2’den belirgin şekilde hızlıydı, daha hızlı dalabiliyordu. Ama 1943’te karşısına çıkan Hellcat ve Corsair ondan hem hızlı hem de çok daha sağlamdı; Sıfır’ın eski üstünlüğü geri gelmedi.',
      'The A6M5 Model 52 was the most-produced version of the Mitsubishi A6M Zero. With its shortened, round-tipped wing, the more powerful Sakae 21 engine and thrust from its exhausts, it was clearly faster than the A6M2 and could dive faster. But the Hellcat and Corsair it met in 1943 were both faster and far tougher; the Zero’s old superiority never returned.',
    ),
    facts: [
      { k: K.first, v: t('1943', '1943') },
      { k: K.service, v: t('Sonbahar 1943', 'Autumn 1943') },
      { k: K.designer, v: t('Jiro Horikoshi', 'Jiro Horikoshi') },
      { k: K.maker, v: t('Mitsubishi; lisansla Nakajima', 'Mitsubishi; under licence by Nakajima') },
      { k: K.built, v: t('Sıfır’ın en çok üretilen sürümü (bütün Sıfırlar 10.000’i aşkın)', 'The most-produced Zero variant (more than 10,000 Zeros in all)') },
      { k: K.engine, v: t('Nakajima Sakae 21, 14 silindirli çift sıralı yıldız, kalkışta 1.130 bg', 'Nakajima Sakae 21, 14-cylinder twin-row radial, 1,130 hp for take-off') },
      { k: K.speed, v: t('565 km/sa, 6.000 m’de', '565 km/h at 6,000 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm Tip 99 Model 2 top (namlu başına 100 mermi), motor kaputunda 2 × 7,7 mm Tip 97 makineli (700’er mermi)', '2 × 20 mm Type 99 Model 2 cannon in the wings (100 rounds per gun), 2 × 7.7 mm Type 97 machine guns above the engine (700 rounds each)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,0 m / 9,12 m', '11.0 m / 9.12 m') },
    ],
    sections: [
      {
        h: t('Bir kez daha Sıfır', 'The Zero once more'),
        p: [
          t(
            'Sıfır’ın yerini alacak A7M Reppu’nun gecikmesi üzerine donanma eldeki avcıyı yeniden geliştirmek zorunda kaldı. Model 52’de kanat uçları kesilip yuvarlatıldı, açıklık 12 m’den 11 m’ye indi; kanat kaplaması kalınlaştırıldı ve dalış sınırı yükseldi. Sakae motorunun egzozu tek tek borulara ayrıldı; geriye bakan borular gazı itki olarak kullanıyordu.',
            'With the A7M Reppu that was to replace the Zero delayed, the navy had to improve the fighter it already had once more. On the Model 52 the wingtips were cut back and rounded, reducing the span from 12 m to 11 m; the wing skin was thickened and the dive limit raised. The Sakae engine’s exhaust was split into individual stacks; pointing aft, they turned the exhaust gas into thrust.',
          ),
          t(
            'Sonraki alt sürümlerde kayışla beslenen toplar, 13,2 mm makineliler, zırhlı ön cam ve yangın söndürücüler eklendi. Her ekleme uçağı ağırlaştırdı; Sıfır’ı efsane yapan hafifliği giderek azaldı.',
            'Later sub-variants added belt-fed cannon, 13.2 mm machine guns, an armoured windscreen and fire extinguishers. Each addition made the aircraft heavier; the lightness that had made the Zero a legend steadily faded.',
          ),
        ],
      },
      {
        h: t('Daha güçlü rakipler karşısında', 'Against stronger opponents'),
        p: [
          t(
            'Haziran 1944’teki Filipin Denizi Muharebesi’nde, çoğu deneyimsiz pilotların uçurduğu Model 52’ler Amerikan Hellcat’leri karşısında ağır kayıplar verdi; Amerikan pilotları bu çarpışmayı “Büyük Mariana Hindi Avı” diye andı. Ekim 1944’ten sonra birçok Sıfır kamikaze saldırılarında kullanıldı.',
            'At the Battle of the Philippine Sea in June 1944, Model 52s flown mostly by inexperienced pilots suffered heavy losses against American Hellcats; American pilots remembered the battle as the “Great Marianas Turkey Shoot”. From October 1944 many Zeros were used in kamikaze attacks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda A6M2’nin daha hızlı ve daha güçlü sürümüdür: yaklaşık 565 km/sa ile ondan belirgin şekilde hızlıdır, yükseğe daha iyi tırmanır, daha hızlı dalabilir ve yüksek hızda daha çabuk yuvarlanır. Alçak hızda dönüşte hâlâ çok çeviktir; kanatlardaki 20 mm topların mermisi 100’e çıktı. Zırhı ve sızdırmaz deposu yoktur: Hellcat gibi ağır avcılarla dalış ve hız yarışına girmemeli, onları dönüşe çekmelidir.',
        'In the game it is a faster, stronger version of the A6M2: at about 565 km/h it is clearly faster, climbs better at altitude, can dive faster and rolls more quickly at high speed. At low speed it is still very agile in the turn, and its 20 mm wing cannon now carry 100 rounds each. It has no armour and no self-sealing tanks: it should not race heavy fighters such as the Hellcat in a dive or at speed, but draw them into a turning fight.',
      ),
    ],
  },
  {
    id: 'ki61',
    summary: t(
      'Japonya’nın sıra motorlu tek avcısı: Müttefikler onu önce bir Alman ya da İtalyan uçağı sandı.',
      'Japan’s only inline-engined fighter: the Allies first took it for a German or Italian aircraft.',
    ),
    lead: t(
      'Kawasaki Ki-61 Hien (“uçan kırlangıç”), İkinci Dünya Savaşı’nda seri üretilen sıvı soğutmalı sıra motorlu tek Japon avcısıdır; Müttefikler ona “Tony” kod adını verdi. Öteki Japon avcılarının tersine hızlı dalabiliyor, pilot zırhı ve sızdırmaz depo taşıyordu. En büyük derdi, lisansla üretilen motorunun güvenilmezliğiydi.',
      'The Kawasaki Ki-61 Hien (“flying swallow”) was the only Japanese fighter with a liquid-cooled inline engine to be mass-produced in the Second World War; the Allies gave it the code name “Tony”. Unlike other Japanese fighters it could dive fast and carried pilot armour and self-sealing tanks. Its greatest trouble was the unreliability of its licence-built engine.',
    ),
    facts: [
      { k: K.first, v: t('Aralık 1941 (prototip)', 'December 1941 (prototype)') },
      { k: K.service, v: t('1943', '1943') },
      { k: K.designer, v: t('Takeo Doi, Shin Owada', 'Takeo Doi, Shin Owada') },
      { k: K.maker, v: t('Kawasaki', 'Kawasaki') },
      { k: K.built, v: t('Yaklaşık 3.000 (bütün sürümler)', 'About 3,000 (all variants)') },
      { k: K.engine, v: t('Kawasaki Ha-40 (Daimler-Benz DB 601A lisansı), ters V12, yaklaşık 1.175 bg', 'Kawasaki Ha-40 (licence-built Daimler-Benz DB 601A), inverted V12, about 1,175 hp') },
      { k: K.speed, v: t('Yaklaşık 592 km/sa, 4.860 m’de', 'About 592 km/h at 4,860 m') },
      { k: K.guns, v: t('4 × 12,7 mm Ho-103 makineli (ikisi burunda, ikisi kanatta; Ki-61-I Otsu); Hei’de kanatta 2 × 20 mm MG 151/20', '4 × 12.7 mm Ho-103 machine guns (two in the nose, two in the wings; Ki-61-I Otsu); 2 × 20 mm MG 151/20 in the wings of the Hei') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,0 m / 8,75 m', '12.0 m / 8.75 m') },
    ],
    sections: [
      {
        h: t('Alman motoru, Japon gövdesi', 'A German engine in a Japanese airframe'),
        p: [
          t(
            'Kawasaki, Alman Daimler-Benz DB 601A motorunun lisansını almış ve onu Ha-40 adıyla üretiyordu. Takeo Doi ile Shin Owada bu motorun çevresine ince gövdeli, uzun ve dar kanatlı bir avcı tasarladı; prototip Aralık 1941’de uçtu. Ordu’nun o günkü hafif avcılarından farklı olarak hız, dalış ve korunma öne alınmıştı: pilotun arkasında zırh, depolarda sızdırmaz kaplama vardı.',
            'Kawasaki had acquired the licence for the German Daimler-Benz DB 601A engine and built it as the Ha-40. Around it Takeo Doi and Shin Owada designed a fighter with a slim fuselage and a long, narrow wing; the prototype flew in December 1941. Unlike the Army’s light fighters of the day it put speed, diving and protection first: there was armour behind the pilot and self-sealing lining in the tanks.',
          ),
          t(
            'Müttefik pilotlar onu ilk gördüklerinde bir Alman avcısı ya da İtalyan Macchi’sinin kopyası sandılar; “Tony” kod adı buradan gelir. Tasarım ise bütünüyle Japon’du.',
            'When Allied pilots first saw it they took it for a German fighter or a copy of the Italian Macchi; hence the code name “Tony”. The design, however, was entirely Japanese.',
          ),
        ],
      },
      {
        h: t('Yeni Gine’de', 'Over New Guinea'),
        p: [
          t(
            'Hien 1943’te Yeni Gine’de savaşa girdi. Müttefik avcıları Japon uçaklarından dalarak kaçmaya alışmıştı; Hien onları dalışta izleyebiliyordu. Ama cephedeki sıcak, nem ve yetersiz bakım koşullarında Ha-40 sık sık arıza yaptı; yedek parça ve usta eksikliği yüzünden birçok uçak yerde kaldı.',
            'The Hien went into action over New Guinea in 1943. Allied fighters were used to escaping Japanese aircraft by diving; the Hien could follow them down. But in the heat, humidity and poor maintenance conditions of the front the Ha-40 broke down often, and for want of spares and skilled mechanics many aircraft stayed on the ground.',
          ),
          t(
            'İlk sürümlerin dört makineli tüfeği sağlam Amerikan uçaklarına karşı zayıftı. Almanya’dan denizaltıyla getirilen 20 mm MG 151/20 topları 388 uçağın kanadına takıldı (Ki-61-I Hei); sonraki sürümde burna Japon yapımı 20 mm toplar yerleştirildi.',
            'The four machine guns of the first versions were weak against sturdy American aircraft. German 20 mm MG 151/20 cannon, brought by submarine, were fitted in the wings of 388 aircraft (Ki-61-I Hei); the next version carried Japanese-made 20 mm cannon in the nose.',
          ),
        ],
      },
      {
        h: t('Anavatan savunması ve Ki-100', 'Home defence and the Ki-100'),
        p: [
          t(
            'Savaşın son yılında Hien’ler Japonya üzerinde B-29’lara karşı uçtu; yüksek irtifada yetişebilen az sayıdaki Japon avcısından biriydi. Daha güçlü motorlu Ki-61-II’nin motoru ise bir türlü yetişmedi: motorsuz kalan gövdelere yıldız motor takılınca ortaya savaşın en iyi Japon avcılarından Ki-100 çıktı.',
            'In the last year of the war Hiens flew against B-29s over Japan, among the few Japanese fighters that could reach them at high altitude. The engine for the more powerful Ki-61-II never arrived in numbers: when the engineless airframes were fitted with a radial engine, the result was the Ki-100, one of the best Japanese fighters of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda bir enerji avcısıdır: Japon avcıları içinde en hızlı dalan odur, pilot zırhı ve sızdırmaz deposu sayesinde isabete daha dayanıklıdır. Buna karşılık Sıfır ya da Hayabusa kadar sıkı dönmez. Standart silahı dört 12,7 mm makinelidir; 20 mm kanat topu araştırılınca kanada iki MG 151/20 takılabilir. Kanat altına iki atılabilir yakıt tankı alır.',
        'In the game it is an energy fighter: it dives fastest of the Japanese fighters, and its pilot armour and self-sealing tanks make it more resistant to hits. In return it does not turn as tightly as the Zero or the Hayabusa. Standard armament is four 12.7 mm machine guns; once the 20 mm wing cannon is researched, two MG 151/20 can be fitted in the wings. It carries two drop tanks under the wings.',
      ),
    ],
  },
  {
    id: 'fw190a5',
    summary: t(
      '“Würger”: yıldız motorlu, sağlam, çok çabuk yuvarlanan ve ağır silahlı Alman avcısı.',
      'The “Würger”: a radial-engined, rugged, fast-rolling and heavily armed German fighter.',
    ),
    lead: t(
      'Focke-Wulf Fw 190, 1941 sonbaharında Manş üzerinde ortaya çıktığında RAF’ın elindeki her avcıdan üstündü. Kurt Tank’ın tasarladığı uçak, Almanların sıvı soğutmalı motorlara yöneldiği bir dönemde yıldız motorla yapıldı; geniş iniş takımı, çok iyi yuvarlanması ve dört topuyla bir yıl kadar Batı’da gökyüzüne hâkim oldu.',
      'When the Focke-Wulf Fw 190 appeared over the Channel in the autumn of 1941, it outclassed every fighter the RAF had. Designed by Kurt Tank at a time when German fighters favoured liquid-cooled engines, it used a radial; with its wide undercarriage, superb roll and four cannon, it dominated the western skies for about a year.',
    ),
    facts: [
      { k: K.first, v: t('1 Haziran 1939 (prototip Fw 190 V1)', '1 June 1939 (prototype Fw 190 V1)') },
      { k: K.service, v: t('Ağustos 1941; A-5 1943', 'August 1941; the A-5 in 1943') },
      { k: K.designer, v: t('Kurt Tank', 'Kurt Tank') },
      { k: K.maker, v: t('Focke-Wulf; lisansla Arado, AGO, Fieseler ve başka fabrikalar', 'Focke-Wulf; under licence by Arado, AGO, Fieseler and others') },
      { k: K.built, v: t('20.000’i aşkın (bütün sürümler)', 'More than 20,000 (all variants)') },
      { k: K.engine, v: t('BMW 801D-2, 14 silindirli çift sıralı yıldız, yaklaşık 1.700 PS', 'BMW 801D-2, 14-cylinder twin-row radial, about 1,700 PS') },
      { k: K.speed, v: t('Yaklaşık 650 km/sa, 6.300 m’de', 'About 650 km/h at 6,300 m') },
      { k: K.guns, v: t('Kanat köklerinde 2 × 20 mm MG 151/20, kanatlarda 2 × 20 mm MG FF/M, motor kaputunda 2 × 7,92 mm MG 17', '2 × 20 mm MG 151/20 in the wing roots, 2 × 20 mm MG FF/M in the wings, 2 × 7.92 mm MG 17 above the engine') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,51 m / 8,95 m', '10.51 m / 8.95 m') },
    ],
    sections: [
      {
        h: t('Bir süvari atı', 'A cavalry horse'),
        p: [
          t(
            'Kurt Tank, Bf 109 gibi narin bir “yarış atı” değil, cephe koşullarında dayanıklı bir “süvari atı” istiyordu. Fw 190’ın geniş açıklıklı iniş takımı kanatlara bağlıydı ve bozuk pistlerde de güvenliydi. Yıldız motoru sağlamdı ve isabet alınca bile çalışmayı sürdürebiliyordu; motoru, pervaneyi ve karışımı tek kolla ayarlayan “Kommandogerät” düzeneği pilotun yükünü hafifletiyordu. Kabarcığa yakın kanopisi iyi görüş veriyordu.',
            'Kurt Tank wanted not a delicate “racehorse” like the Bf 109 but a “cavalry horse”, tough under front-line conditions. The Fw 190’s wide-track undercarriage was attached to the wings and safe on rough airfields. Its radial engine was robust and could keep running after being hit, and the “Kommandogerät”, which set throttle, propeller and mixture from a single lever, eased the pilot’s workload. Its near-bubble canopy gave a good view.',
          ),
        ],
      },
      {
        h: t('“Fw 190 bunalımı”', 'The “Fw 190 crisis”'),
        p: [
          t(
            'Fw 190 A, Spitfire Mk V’ten hızlıydı, daha iyi tırmanıyor ve çok daha çabuk yuvarlanıyordu. RAF bu üstünlüğü yaklaşık bir yıl çekti. Haziran 1942’de bir Alman pilot yolunu şaşırıp Galler’deki bir RAF üssüne inince İngilizler sağlam bir Fw 190’ı inceleme fırsatı buldu; yanıtları Spitfire Mk IX oldu.',
            'The Fw 190 A was faster than the Spitfire Mk V, climbed better and rolled much faster. The RAF suffered under this for about a year. In June 1942 a lost German pilot landed at an RAF airfield in Wales, giving the British an intact Fw 190 to study; their answer was the Spitfire Mk IX.',
          ),
        ],
      },
      {
        h: t('Zayıf yanı: yükseklik', 'Its weakness: altitude'),
        p: [
          t(
            'BMW 801’in kompresörü 6–7 km’nin üstünde yetersiz kalıyordu; Fw 190 A yüksekte hem Spitfire IX’a hem de Amerikan avcılarına göre zayıftı. Bu yüzden alçak ve orta irtifada, kara desteğinde ve ağır silahlarıyla bombardıman uçaklarına karşı kullanıldı. Sonraki uzun burunlu Fw 190 D, sıvı soğutmalı Jumo 213 motoruyla bu sorunu büyük ölçüde çözdü.',
            'The BMW 801’s supercharger fell short above 6–7 km, so high up the Fw 190 A was weaker than both the Spitfire IX and the American fighters. It was therefore used at low and medium altitude, in ground support and, with its heavy guns, against bombers. The later long-nosed Fw 190 D largely solved the problem with the liquid-cooled Jumo 213 engine.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır ve pervaneli uçakların en çabuk yuvarlananıdır. Dört 20 mm topuyla çok ağır ateş eder, sağlamdır ve bombardıman uçaklarına karşı etkilidir. Yüksek irtifada gücü düşer. Sabit hızda dönüş dalaşında Spitfire’a yenilir; yuvarlanma ve dal-vur ile kazanır.',
        'In the game it is an energy fighter and the fastest-rolling of the piston aircraft. Its four 20 mm cannon give it very heavy firepower, it is rugged and it is effective against bombers. It loses power at high altitude. In a sustained turning fight the Spitfire beats it; it wins with its roll and with dive-and-zoom attacks.',
      ),
    ],
  },
  {
    id: 'il2m3',
    summary: t(
      'Arkasına nişancı konan, ok açılı kanatlı ve 23 mm toplu iki kişilik Il-2.',
      'The two-seat Il-2, with a rear gunner, swept outer wings and 23 mm cannon.',
    ),
    lead: t(
      'Tek kişilik Il-2’ler Alman avcılarına karşı ağır kayıplar verince, kokpitin arkasına 12,7 mm makineli bir nişancı yeri eklendi. Ağırlık merkezi geriye kaydığı için dış kanatlara ok açısı verildi; daha güçlü AM-38F motoru ve 23 mm toplarla bu sürüm, batıda Il-2M3 diye bilinen iki kişilik Il-2 oldu. Il-2’nin büyük çoğunluğu bu biçimde üretildi.',
      'When single-seat Il-2s suffered heavy losses to German fighters, a gunner’s position with a 12.7 mm machine gun was added behind the cockpit. Because the centre of gravity moved back, the outer wings were given sweep; with the more powerful AM-38F engine and 23 mm cannon, this became the two-seat Il-2 known in the West as the Il-2M3. Most Il-2s were built in this form.',
    ),
    facts: [
      { k: K.service, v: t('1942–43', '1942–43') },
      { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
      { k: K.built, v: t('Il-2 ailesi yaklaşık 36.000; çoğu iki kişilik', 'Il-2 family about 36,000, most of them two-seaters') },
      { k: K.engine, v: t('Mikulin AM-38F, V12, yaklaşık 1.700 bg', 'Mikulin AM-38F, V12, about 1,700 hp') },
      { k: K.speed, v: t('Yaklaşık 410 km/sa, alçakta', 'About 410 km/h, at low level') },
      { k: K.guns, v: t('Kanatlarda 2 × 23 mm VYa ve 2 × 7,62 mm ShKAS, arkada 1 × 12,7 mm UBT; roket ve 400–600 kg bomba', '2 × 23 mm VYa and 2 × 7.62 mm ShKAS in the wings, 1 × 12.7 mm UBT in the rear; rockets and 400–600 kg of bombs') },
      { k: K.crew, v: t('2 (pilot ve arka nişancı)', '2 (pilot and rear gunner)') },
      { k: K.size, v: t('14,6 m / 11,6 m', '14.6 m / 11.6 m') },
    ],
    sections: [
      {
        h: t('Nişancının bedeli', 'The price of a gunner'),
        p: [
          t(
            'Arka nişancı Alman avcılarına karşı Il-2’yi çok daha zor bir hedef yaptı; arkadan rahatça yaklaşmak artık mümkün değildi. Nişancının yeri ise pilotunki kadar zırhlı değildi ve nişancı kayıpları pilotlarınkinden çok daha yüksekti.',
            'The rear gunner made the Il-2 a much harder target for German fighters, which could no longer close in from behind at leisure. The gunner’s position, however, was not as well armoured as the pilot’s, and gunners were lost at a much higher rate than pilots.',
          ),
        ],
      },
      {
        h: t('Kursk ve sonrası', 'Kursk and after'),
        p: [
          t(
            'Temmuz 1943’teki Kursk Muharebesi’nde Il-2’ler ilk kez yüzlerce küçük tanksavar bombacığını (PTAB) birden atarak Alman zırhlı birliklerine ağır kayıp verdirdi. İki kişilik Il-2 savaşın sonuna kadar Kızıl Ordu’nun ana taarruz uçağı olarak kaldı ve yavaş yavaş Il-10’la değiştirildi.',
            'At the Battle of Kursk in July 1943, Il-2s for the first time dropped hundreds of small anti-tank bomblets (PTAB) at once, inflicting heavy losses on German armoured units. The two-seat Il-2 remained the Red Army’s main attack aircraft until the end of the war and was gradually replaced by the Il-10.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz uçağıdır. Ağır zırhı korunur; arkasındaki 12,7 mm’lik nişancı arkadan gelen avcılara karşı onu korur. 23 mm topları zırhlı hedeflere daha etkilidir. Roketler araştırmayla gelir.',
        'In the game it is a ground-attack aircraft. It keeps the heavy armour, and its 12.7 mm rear gunner protects it against fighters coming from behind. Its 23 mm cannon are more effective against armoured targets. Rockets come with research.',
      ),
    ],
  },
  {
    id: 'typhoon',
    summary: t(
      'Avcı olarak hayal kırıklığı, taarruz uçağı olarak efsane: roketli “Tiffy”.',
      'A disappointment as a fighter, a legend as a ground-attack aircraft: the rocket-firing “Tiffy”.',
    ),
    lead: t(
      'Hawker Typhoon, Hurricane’in yerini alacak bir önleme avcısı olarak tasarlandı, ama yüksek irtifada hayal kırıklığı yarattı. Alçakta ise çok hızlıydı; dört 20 mm topu ve sekiz roketiyle savaşın en etkili taarruz uçaklarından biri oldu. 1944’te Normandiya’da Alman zırhlı birliklerinin korkulu rüyasıydı.',
      'The Hawker Typhoon was designed as an interceptor to replace the Hurricane, but it disappointed at high altitude. Down low, though, it was very fast, and with its four 20 mm cannon and eight rockets it became one of the most effective ground-attack aircraft of the war. In Normandy in 1944 it was the terror of German armoured units.',
    ),
    facts: [
      { k: K.first, v: t('24 Şubat 1940', '24 February 1940') },
      { k: K.service, v: t('Eylül 1941', 'September 1941') },
      { k: K.designer, v: t('Sydney Camm', 'Sydney Camm') },
      { k: K.maker, v: t('Hawker; en çok Gloster', 'Hawker; most built by Gloster') },
      { k: K.built, v: t('Yaklaşık 3.300', 'About 3,300') },
      { k: K.engine, v: t('Napier Sabre, 24 silindirli H tipi, yaklaşık 2.200 bg', 'Napier Sabre, 24-cylinder H-type, about 2,200 hp') },
      { k: K.speed, v: t('Yaklaşık 660 km/sa', 'About 660 km/h') },
      { k: K.guns, v: t('Kanatlarda 4 × 20 mm Hispano; 8 × RP-3 roket ya da 2 × 1.000 lb bomba', '4 × 20 mm Hispano in the wings; 8 × RP-3 rockets or 2 × 1,000 lb bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,67 m / 9,73 m', '12.67 m / 9.73 m') },
    ],
    sections: [
      {
        h: t('Zor bir başlangıç', 'A troubled start'),
        p: [
          t(
            'Typhoon, dönemin en güçlü motorlarından biri olan 24 silindirli Napier Sabre için tasarlandı. İlk yılları sorunlarla geçti: motor güvenilmezdi, kokpite egzoz gazı sızıyordu ve kuyruğun uçuşta koptuğu ölümcül kazalar oldu. Kalın kanadı yüksek irtifada ve çok hızlı dalışta sorun çıkarıyordu.',
            'The Typhoon was designed around the 24-cylinder Napier Sabre, one of the most powerful engines of its time. Its early years were troubled: the engine was unreliable, exhaust fumes leaked into the cockpit, and there were fatal accidents in which the tail broke off in flight. Its thick wing caused problems at high altitude and in very fast dives.',
          ),
          t(
            'Alçak irtifada ise Typhoon RAF’ın en hızlı uçaklarından biriydi. İlk büyük işi, güney İngiltere kıyılarına alçaktan vurup kaçan Fw 190 avcı-bombardımanlarını yakalamak oldu.',
            'At low altitude, though, the Typhoon was one of the RAF’s fastest aircraft. Its first big job was catching the Fw 190 fighter-bombers that made low-level hit-and-run raids on the south coast of England.',
          ),
        ],
      },
      {
        h: t('Roketli Typhoon’lar', 'Rocket Typhoons'),
        p: [
          t(
            '1943’ten itibaren Typhoon’lar kanat altında sekiz RP-3 roketi taşıdı. 1944’te Normandiya çıkarmasından sonra “kabin sırası” denen düzenle havada bekleyen Typhoon’lar, kara birliklerinin çağrısıyla dakikalar içinde Alman tanklarına, kamyonlarına ve toplarına saldırdı. Ağustos 1944’te Falaise cebinde geri çekilen Alman kollarına ağır kayıplar verdirdiler.',
            'From 1943 Typhoons carried eight RP-3 rockets under their wings. After the Normandy landings in 1944, Typhoons waiting in the air in the so-called “cab rank” could attack German tanks, lorries and guns within minutes of a call from the ground troops. In August 1944 they inflicted heavy losses on German columns retreating from the Falaise pocket.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz hattındadır ve enerji taktiğiyle savaşır: alçakta çok hızlıdır, dört 20 mm topu güçlüdür; araştırmayla gelen sekiz RP-3 roketiyle kara hedeflerine çok öldürücüdür. Kalın kanadı yüksek hızda sıkışmaya erken girer.',
        'In the game it sits in the attack line and fights with energy tactics: it is very fast down low and its four 20 mm cannon are powerful; with the eight RP-3 rockets that come with research it is deadly against ground targets. Its thick wing runs into compressibility early at high speed.',
      ),
    ],
  },
  {
    id: 'ju87d',
    summary: t(
      'Daha güçlü, daha zırhlı Stuka: Doğu Cephesi’nin kara destek uçağı.',
      'The more powerful, better armoured Stuka: the ground-support workhorse of the Eastern Front.',
    ),
    lead: t(
      'Ju 87 D, Stuka’nın daha güçlü Jumo 211J motorlu, daha zırhlı ve yeniden tasarlanmış motor kaputlu sürümüdür. Britanya’daki kayıplardan sonra Stuka, hava üstünlüğünün olduğu yerlerde, özellikle Doğu Cephesi’nde, kara desteğinde kullanılmaya devam etti. D-5’te kanat uçları uzatıldı ve kanattaki makinelilerin yerine iki 20 mm top kondu.',
      'The Ju 87 D was the version of the Stuka with the more powerful Jumo 211J, more armour and a redesigned cowling. After its losses over Britain, the Stuka went on serving in ground support where there was air superiority, above all on the Eastern Front. On the D-5 the wingtips were extended and two 20 mm cannon replaced the wing machine guns.',
    ),
    facts: [
      { k: K.service, v: t('1941–42; D-5 1943', '1941–42; the D-5 in 1943') },
      { k: K.maker, v: t('Junkers; Weserflug', 'Junkers; Weserflug') },
      { k: K.built, v: t('Ju 87 ailesi yaklaşık 6.500', 'Ju 87 family about 6,500') },
      { k: K.engine, v: t('Junkers Jumo 211J, ters V12, yaklaşık 1.400 PS (kalkış)', 'Junkers Jumo 211J, inverted V12, about 1,400 PS (take-off)') },
      { k: K.speed, v: t('Yaklaşık 410 km/sa, 4.100 m’de', 'About 410 km/h at 4,100 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm MG 151/20, arkada çift 7,92 mm MG 81Z; gövde altında 1.000 kg ve üzeri bomba', '2 × 20 mm MG 151/20 in the wings, twin 7.92 mm MG 81Z in the rear; 1,000 kg or more of bombs under the fuselage') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('15,0 m / 11,5 m', '15.0 m / 11.5 m') },
    ],
    sections: [
      {
        h: t('Güçlendirilmiş Stuka', 'A strengthened Stuka'),
        p: [
          t(
            'D sürümünde motor kaputu ve radyatörler yeniden düzenlendi, kokpit daha temiz bir kanopi aldı, pilot ve nişancının zırhı arttırıldı. Arka nişancıya hızlı ateş eden çift MG 81Z verildi. Daha güçlü motor sayesinde Ju 87 D, B’den çok daha ağır bomba taşıyabiliyordu.',
            'On the D the cowling and radiators were redesigned, the cockpit got a cleaner canopy and armour for the pilot and gunner was increased. The rear gunner got the fast-firing twin MG 81Z. Thanks to the stronger engine, the Ju 87 D could carry much heavier bombs than the B.',
          ),
        ],
      },
      {
        h: t('Doğu Cephesi’nde', 'On the Eastern Front'),
        p: [
          t(
            'Ju 87 D, Doğu Cephesi’nde kara birliklerini destekleyen başlıca uçaklardan biri oldu: köprülere, tank kollarına, topçuya ve demiryollarına saldırdı. Hava üstünlüğü kaybedildikçe gündüz kayıpları arttı; birçok Ju 87 D, alev söndürücülü egzozlarla gece saldırı birliklerine verildi. Yerini yavaş yavaş Fw 190’ın avcı-bombardıman sürümlerine bıraktı.',
            'The Ju 87 D became one of the main aircraft supporting the ground forces on the Eastern Front, attacking bridges, tank columns, artillery and railways. As air superiority was lost, daylight losses rose, and many Ju 87 Ds went to night attack units with flame-damped exhausts. It was gradually replaced by fighter-bomber versions of the Fw 190.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır. B gibi yaklaşık 75 derece dalar ve bombasını yaklaşık 650 m’de bırakır; daha zırhlı, kanatlarındaki 20 mm toplarla daha iyi silahlı ve arkasında çift MG 81Z ile daha iyi savunulur. Yine de yavaştır ve refakat ister.',
        'In the game it is a dive bomber. Like the B, it dives at about 75 degrees and releases at about 650 m; it is better armoured, better armed with its 20 mm wing cannon and better defended with the twin MG 81Z in the rear. It is still slow and needs an escort.',
      ),
    ],
  },
  {
    id: 'b25j',
    summary: t(
      'Doolittle akınının uçağı: her cephede savaşan, makineliyle dolu orta bombardıman.',
      'The aircraft of the Doolittle Raid: a gun-bristling medium bomber that fought on every front.',
    ),
    lead: t(
      'North American B-25 Mitchell, adını ABD’de bağımsız hava gücünün savunucusu General Billy Mitchell’den alan orta bombardıman uçağıdır. Nisan 1942’de uçak gemisi Hornet’ten kalkıp Tokyo’yu bombalayan Doolittle akınıyla ünlendi. Çift dikey kuyruğu ve burun tekerlekli iniş takımıyla tanınır; J sürümü en çok üretilenidir.',
      'The North American B-25 Mitchell was a medium bomber named after General Billy Mitchell, the advocate of an independent US air arm. It became famous with the Doolittle Raid of April 1942, when B-25s took off from the carrier Hornet to bomb Tokyo. It is recognisable by its twin tail and tricycle undercarriage; the J was the most-produced version.',
    ),
    facts: [
      { k: K.first, v: t('19 Ağustos 1940', '19 August 1940') },
      { k: K.service, v: t('1941; J sürümü 1943', '1941; the J in 1943') },
      { k: K.maker, v: t('North American Aviation', 'North American Aviation') },
      { k: K.built, v: t('Yaklaşık 9.800 (bütün sürümler)', 'About 9,800 (all variants)') },
      { k: K.engine, v: t('2 × Wright R-2600 Cyclone 14, çift sıralı yıldız, her biri yaklaşık 1.700 bg', '2 × Wright R-2600 Cyclone 14, twin-row radial, about 1,700 hp each') },
      { k: K.speed, v: t('Yaklaşık 440 km/sa, 3.900 m’de', 'About 440 km/h at 3,900 m') },
      { k: K.guns, v: t('12–13 × 12,7 mm M2 Browning (burun, sırt, yan, kuyruk); yaklaşık 1.360 kg (3.000 lb) bomba', '12–13 × .50 in M2 Browning (nose, dorsal, beam, tail); about 3,000 lb (1,360 kg) of bombs') },
      { k: K.crew, v: t('6', '6') },
      { k: K.size, v: t('20,6 m / 16,13 m', '20.6 m / 16.13 m') },
    ],
    sections: [
      {
        h: t('Doolittle akını', 'The Doolittle Raid'),
        p: [
          t(
            'Pearl Harbor’dan dört ay sonra, 18 Nisan 1942’de, Yarbay James Doolittle komutasındaki on altı B-25, uçak gemisi Hornet’in güvertesinden kalktı. Kara bombardıman uçaklarının bir uçak gemisinden kalkması daha önce hiç denenmemişti. Uçaklar Tokyo ve başka Japon şehirlerini bombalayıp Çin’e doğru uçtu. Verdikleri hasar küçüktü, ama akın Amerikan moralini yükseltti ve Japon komutasını Midway’e götüren kararları hızlandırdı.',
            'Four months after Pearl Harbor, on 18 April 1942, sixteen B-25s led by Lieutenant Colonel James Doolittle took off from the deck of the carrier Hornet. Land bombers had never before flown from an aircraft carrier. They bombed Tokyo and other Japanese cities and flew on towards China. The damage was small, but the raid lifted American morale and hastened the Japanese decisions that led to Midway.',
          ),
        ],
      },
      {
        h: t('Makineli tüfekle dolu bir burun', 'A nose full of guns'),
        p: [
          t(
            'B-25 her cephede savaştı: Akdeniz’de, Pasifik’te, Çin’de ve Sovyetler Birliği’nde. Pasifik’te bazı B-25’lerin camlı burnu kaldırılıp yerine çok sayıda makineli tüfek, hatta 75 mm top kondu; bu “gunship”ler Japon gemilerine ve hava üslerine çok alçaktan saldırdı. J sürümünde camlı burunla birlikte 12–13 makineli tüfek vardı.',
            'The B-25 fought on every front: in the Mediterranean, the Pacific, China and the Soviet Union. In the Pacific some B-25s had their glazed noses replaced with batteries of machine guns, even a 75 mm cannon; these “gunships” attacked Japanese ships and airfields from very low level. The J, with a glazed nose, carried 12–13 machine guns.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda orta bombardıman uçağıdır. Savunması güçlüdür: burun, motorlu sırt taretinde çift, iki yan pencere ve kuyrukta çift olmak üzere hepsi 12,7 mm makineliler. Burun tekerleklidir.',
        'In the game it is a medium bomber. Its defence is strong: all .50 in guns, in the nose, a twin powered dorsal turret, two beam windows and a twin tail position. It has a tricycle undercarriage.',
      ),
    ],
  },
  {
    id: 'b17g',
    summary: t(
      '“Uçan Kale”: on üç ağır makinelisiyle gündüz bombardımanının simgesi.',
      'The “Flying Fortress”: the symbol of daylight bombing, bristling with thirteen heavy machine guns.',
    ),
    lead: t(
      'Boeing B-17 Flying Fortress, ABD’nin Avrupa’daki gündüz bombardımanının simgesidir. Turbo kompresörlü dört motoru onu yüksekte uçurur, on üç 12,7 mm makinelisi kutu düzeninde uçan kolların birbirini korumasını sağlardı. Çok ağır hasar alıp yine de üssüne dönebilmesiyle ün kazandı.',
      'The Boeing B-17 Flying Fortress is the symbol of the American daylight bombing campaign in Europe. Its four turbo-supercharged engines carried it high, and its thirteen .50 in machine guns let formations flying in tight “boxes” protect each other. It became famous for bringing its crews home despite very heavy damage.',
    ),
    facts: [
      { k: K.first, v: t('28 Temmuz 1935 (Boeing Model 299)', '28 July 1935 (Boeing Model 299)') },
      { k: K.service, v: t('1938; G sürümü 1943', '1938; the G in 1943') },
      { k: K.maker, v: t('Boeing; lisansla Douglas ve Lockheed-Vega', 'Boeing; under licence by Douglas and Lockheed-Vega') },
      { k: K.built, v: t('Yaklaşık 12.700 (bütün sürümler); 8.600’ü aşkını G', 'About 12,700 (all variants), more than 8,600 of them Gs') },
      { k: K.engine, v: t('4 × Wright R-1820-97 Cyclone, dokuz silindirli yıldız, turbo kompresörlü, her biri 1.200 bg', '4 × Wright R-1820-97 Cyclone, nine-cylinder radial with turbo-supercharger, 1,200 hp each') },
      { k: K.speed, v: t('Yaklaşık 460 km/sa, 7.600 m’de', 'About 460 km/h at 7,600 m') },
      { k: K.guns, v: t('13 × 12,7 mm M2 Browning (çene, yanak, sırt, telsizci, küre, bel ve kuyruk); tipik 1.800–2.700 kg bomba', '13 × .50 in M2 Browning (chin, cheek, dorsal, radio room, ball, waist and tail); typically 4,000–6,000 lb of bombs') },
      { k: K.crew, v: t('10', '10') },
      { k: K.size, v: t('31,62 m / 22,66 m', '31.62 m / 22.66 m') },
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
        h: t('Gündüz bombardımanı', 'Daylight bombing'),
        p: [
          t(
            'ABD 8. Hava Kuvvetleri, Norden nişangâhıyla gündüz ve yüksekten isabetli bombardıman yapmaya inanıyordu. Kutu düzeninde uçan B-17’ler birbirini ateşle koruyacaktı. Gerçek daha acıydı: 1943’te refakatsiz akınlarda, örneğin Schweinfurt’a yapılanlarda, tek günde onlarca B-17 kaybedildi. G sürümüne, Alman avcılarının önden saldırılarına karşı burnun altına çift makineli bir çene tareti eklendi.',
            'The US Eighth Air Force believed in accurate bombing by day from high altitude with the Norden bombsight. B-17s flying in box formations would protect each other with their guns. The reality was harsher: in unescorted raids in 1943, such as those on Schweinfurt, dozens of B-17s were lost in a single day. The G added a twin-gun chin turret against German fighters’ head-on attacks.',
          ),
          t(
            '1944’te P-51 Mustang gibi uzun menzilli refakat avcıları bombardıman uçaklarına Almanya’nın içlerine kadar eşlik etmeye başlayınca kayıplar azaldı ve gündüz bombardımanı Alman sanayisini ve hava kuvvetlerini ağır biçimde yıprattı.',
            'In 1944, once long-range escort fighters such as the P-51 Mustang began accompanying the bombers deep into Germany, losses fell and daylight bombing severely wore down German industry and the Luftwaffe.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır: turbo kompresörlü motorları onu çok yüksekten uçurur, on üç 12,7 mm makinelisi her yönü korur ve çok dayanıklıdır. 12 × 500 lb, 6 × 1000 lb ya da alan bombardımanı için 24 × 100 lb taşır. Yavaş ve hantaldır; avcılar onu düşürmek için çok mermi harcar.',
        'In the game it is a heavy bomber: its turbo-supercharged engines carry it very high, its thirteen .50 in guns cover every direction and it is very tough. It carries 12 × 500 lb, 6 × 1,000 lb or, for area bombing, 24 × 100 lb. It is slow and ponderous; fighters spend a lot of ammunition bringing one down.',
      ),
    ],
  },
  {
    id: 'p38j',
    summary: t(
      'Çift kuyruk kirişli, turbo kompresörlü avcı: Yamamoto’yu düşüren uçak.',
      'The twin-boom, turbo-supercharged fighter that shot down Yamamoto.',
    ),
    lead: t(
      'Lockheed P-38 Lightning, iki motoru ve iki kuyruk kirişiyle savaşın en kolay tanınan avcılarından biridir. Turbo kompresörleri onu yüksekte hızlı, iki motoru çok uzun menzilli yaptı; bütün silahları burnunda toplandığı için ateşi çok isabetliydi. ABD’nin en çok düşürme kaydeden iki pilotu, Richard Bong ve Thomas McGuire, P-38 uçurdu.',
      'The Lockheed P-38 Lightning, with its two engines and twin tail booms, is one of the most recognisable fighters of the war. Its turbo-superchargers made it fast high up and its two engines gave it a very long range; with all its guns grouped in the nose, its fire was very accurate. The two highest-scoring American pilots, Richard Bong and Thomas McGuire, flew P-38s.',
    ),
    facts: [
      { k: K.first, v: t('27 Ocak 1939 (XP-38)', '27 January 1939 (XP-38)') },
      { k: K.service, v: t('1941; J sürümü 1943', '1941; the J in 1943') },
      { k: K.designer, v: t('Hall Hibbard ve Clarence “Kelly” Johnson', 'Hall Hibbard and Clarence “Kelly” Johnson') },
      { k: K.maker, v: t('Lockheed', 'Lockheed') },
      { k: K.built, v: t('Yaklaşık 10.000 (bütün sürümler)', 'About 10,000 (all variants)') },
      { k: K.engine, v: t('2 × Allison V-1710, V12, turbo kompresörlü, ters dönen pervaneli, her biri yaklaşık 1.400 bg', '2 × Allison V-1710, V12, turbo-supercharged with counter-rotating propellers, about 1,400 hp each') },
      { k: K.speed, v: t('Yaklaşık 665 km/sa, 7.600 m’de', 'About 665 km/h at 7,600 m') },
      { k: K.guns, v: t('Burunda 1 × 20 mm Hispano ve 4 × 12,7 mm M2 Browning', '1 × 20 mm Hispano and 4 × .50 in M2 Browning in the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('15,85 m / 11,53 m', '15.85 m / 11.53 m') },
    ],
    sections: [
      {
        h: t('Alışılmadık bir biçim', 'An unusual shape'),
        p: [
          t(
            'P-38’in motorları iki kuyruk kirişinin önündeydi, pilot ortadaki küçük gövdede otururdu. Bu düzen turbo kompresörlere ve radyatörlere yer açtı, silahları da pervanesiz buruna toplamaya izin verdi: kanattaki silahlar gibi belli bir uzaklıkta kesişmeleri gerekmiyordu. Pervaneler ters yönlerde döndüğü için motor torku uçağı bir yana çekmiyordu.',
            'The P-38’s engines sat at the front of two tail booms, with the pilot in a small central nacelle. The layout made room for turbo-superchargers and radiators and let the guns be grouped in a propeller-free nose: unlike wing guns, they did not need to converge at a set range. The propellers turned in opposite directions, so engine torque did not pull the aircraft to one side.',
          ),
          t(
            'Hızlı dalışta P-38 ses hızına yaklaşınca sıkıştırılabilirlik etkileri kuyruğu sarsıyor ve burun aşağı kilitleniyordu; birkaç pilot dalıştan çıkamadı. Sorun ancak J sürümünün son serilerinde eklenen dalış flaplarıyla hafifletildi.',
            'In a fast dive, as the P-38 approached the speed of sound, compressibility effects buffeted the tail and locked the nose down; several pilots could not pull out. The problem was only eased by dive flaps added in late production Js.',
          ),
        ],
      },
      {
        h: t('Pasifik’te', 'In the Pacific'),
        p: [
          t(
            'Uzun menzili P-38’i Pasifik’te çok değerli yaptı. 18 Nisan 1943’te Guadalcanal’dan kalkan P-38’ler, şifreleri çözülmüş bir uçuş planını izleyerek Japon Birleşik Donanma komutanı Amiral Isoroku Yamamoto’yu taşıyan uçağı Bougainville üzerinde düşürdü. Avrupa’da ise soğuk ve nemli havada motor sorunları yüzünden daha az başarılı oldu ve bir süre sonra refakat görevini P-51’e bıraktı.',
            'Its long range made the P-38 very valuable in the Pacific. On 18 April 1943, P-38s from Guadalcanal, following a flight plan revealed by broken codes, shot down the aircraft carrying Admiral Isoroku Yamamoto, commander of the Japanese Combined Fleet, over Bougainville. In Europe, engine trouble in cold, damp air made it less successful, and it later handed over the escort role to the P-51.',
          ),
          t(
            'P-38’in keşif sürümleri de çok kullanıldı; “Küçük Prens”in yazarı Antoine de Saint-Exupéry Temmuz 1944’te böyle bir keşif uçağıyla uçarken kayboldu.',
            'Reconnaissance versions of the P-38 were widely used; Antoine de Saint-Exupéry, author of “The Little Prince”, disappeared in July 1944 while flying one.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır avcıdır ve enerji taktiğiyle savaşır: turbo kompresörleri onu yüksekte çok hızlı yapar, burnundaki toplu ateş isabetlidir ve menzili çok uzundur. Ağır yuvarlanır. Hızlı dalışta sıkıştırılabilirlik burnu aşağı kilitler; dalıştan erken çıkmak gerekir.',
        'In the game it is a heavy fighter that fights with energy tactics: its turbo-superchargers make it very fast high up, its concentrated nose guns are accurate and its range is very long. It rolls heavily. In a fast dive compressibility locks the nose down, so you have to pull out early.',
      ),
    ],
  },
  {
    id: 'mosquito',
    summary: t(
      '“Ahşap mucize”: savunma silahı taşımayan, hızına güvenen çok yönlü uçak.',
      'The “Wooden Wonder”: a versatile aircraft that carried no defensive guns and trusted its speed.',
    ),
    lead: t(
      'de Havilland Mosquito, büyük ölçüde ahşaptan yapılmış, iki Merlin motorlu, çok hızlı bir uçaktır. Savunma silahı taşımaz, avcılardan kaçmak için hızına güvenirdi. Bombardıman, avcı-bombardıman, gece avcısı, keşif ve öncü uçak olarak kullanıldı; “ahşap mucize” diye anıldı.',
      'The de Havilland Mosquito was a very fast aircraft with two Merlin engines, built largely of wood. It carried no defensive guns and relied on its speed to escape fighters. It served as a bomber, fighter-bomber, night fighter, reconnaissance aircraft and pathfinder, and was known as the “Wooden Wonder”.',
    ),
    facts: [
      { k: K.first, v: t('25 Kasım 1940', '25 November 1940') },
      { k: K.service, v: t('1941; FB Mk VI 1943', '1941; the FB Mk VI in 1943') },
      { k: K.designer, v: t('Ronald Bishop’un de Havilland ekibi', 'Ronald Bishop’s de Havilland team') },
      { k: K.maker, v: t('de Havilland; Kanada ve Avustralya’da da', 'de Havilland; also in Canada and Australia') },
      { k: K.built, v: t('Yaklaşık 7.800 (bütün sürümler)', 'About 7,800 (all variants)') },
      { k: K.engine, v: t('2 × Rolls-Royce Merlin 25, V12, her biri yaklaşık 1.600 bg', '2 × Rolls-Royce Merlin 25, V12, about 1,600 hp each') },
      { k: K.speed, v: t('Yaklaşık 600 km/sa, 4.300 m’de', 'About 600 km/h at 4,300 m') },
      { k: K.guns, v: t('Burunda 4 × 20 mm Hispano ve 4 × 7,7 mm Browning; 4 × 500 lb bomba ya da 8 × RP-3 roket', '4 × 20 mm Hispano and 4 × .303 in Browning in the nose; 4 × 500 lb bombs or 8 × RP-3 rockets') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('16,52 m / 12,47 m', '16.52 m / 12.47 m') },
    ],
    sections: [
      {
        h: t('Ahşaptan bir uçak', 'An aircraft of wood'),
        p: [
          t(
            'de Havilland, savunma taretleri olmayan, hızıyla avcılardan kaçabilecek bir bombardıman uçağı önerdi; Hava Bakanlığı başta kuşkuyla baktı. Gövde, balsa çekirdekli kontrplak katmanlardan iki yarım kabuk olarak kalıplarda yapıldı ve birleştirildi. Ahşap, savaşta kıt olan alüminyumu harcamıyordu ve parçaları mobilya atölyeleri de üretebiliyordu.',
            'De Havilland proposed a bomber with no defensive turrets that could escape fighters by its speed; the Air Ministry was sceptical at first. The fuselage was made in two half-shells of plywood layers with a balsa core, formed in moulds and then joined. Wood did not use up aluminium, which was scarce in wartime, and furniture workshops could make the parts.',
          ),
        ],
      },
      {
        h: t('Alçaktan isabetli akınlar', 'Precise low-level raids'),
        p: [
          t(
            'FB Mk VI avcı-bombardıman sürümü burnunda dört top ve dört makineli taşıyordu. Mosquito’lar alçaktan çok isabetli akınlarıyla ün kazandı: Şubat 1944’te Fransa’daki Amiens hapishanesinin duvarlarını yıkarak direniş üyelerinin kaçmasına yardım ettiler, Danimarka ve Norveç’te Gestapo binalarını vurdular.',
            'The FB Mk VI fighter-bomber carried four cannon and four machine guns in the nose. Mosquitoes became famous for very precise low-level raids: in February 1944 they breached the walls of Amiens prison in France to help members of the Resistance escape, and they struck Gestapo buildings in Denmark and Norway.',
          ),
          t(
            'Bombardıman sürümleri gece Almanya’ya hızlı akınlar yaptı ve büyük bombardıman kollarına hedefi işaretleyen öncü uçaklar olarak kullanıldı. Radarlı gece avcısı sürümleri de savaşın en başarılı gece avcılarındandı.',
            'Bomber versions made fast night raids on Germany and served as pathfinders marking targets for the main bomber streams. Radar-equipped night-fighter versions were among the most successful night fighters of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz hattındadır ve enerji taktiğiyle savaşır: çok hızlıdır, burnundaki dört 20 mm top ve dört makineli güçlüdür. 4 × 500 lb bomba ya da 8 × RP-3 roket ve 2 × 500 lb taşıyabilir. Savunma silahı yoktur; avcılardan hızıyla kaçar.',
        'In the game it sits in the attack line and fights with energy tactics: it is very fast, and the four 20 mm cannon and four machine guns in its nose are powerful. It can carry 4 × 500 lb bombs, or 8 × RP-3 rockets with 2 × 500 lb. It has no defensive guns and escapes fighters by its speed.',
      ),
    ],
  },
  {
    id: 'la5fn',
    summary: t(
      'LaGG-3’ün ahşap gövdesine yıldız motor takılarak doğan Sovyet avcısı: Kursk’tan sonra Alman avcılarıyla alçakta eşit dövüştü.',
      'A Soviet fighter born when a radial engine was fitted to the LaGG-3’s wooden airframe: from Kursk on it fought the German fighters on equal terms down low.',
    ),
    lead: t(
      'Lavoçkin La-5FN, ahşap LaGG-3 gövdesine Şvetsov’un güçlü yıldız motoru takılarak doğan La-5’in en gelişmiş seri sürümüdür. Adındaki “FN”, motorun zorlanmış ve doğrudan yakıt püskürtmeli ASh-82FN sürümünü anlatır. 1943 yazında Kursk’ta cepheye çıktı; alçak ve orta irtifada Bf 109 G ve Fw 190 ile eşit koşullarda dövüşebilen ilk Sovyet avcılarından biriydi.',
      'The Lavochkin La-5FN was the most advanced production version of the La-5, the fighter born when Shvetsov’s powerful radial engine was fitted to the wooden LaGG-3 airframe. The “FN” in its name refers to the boosted, direct-injection ASh-82FN version of the engine. It reached the front at Kursk in the summer of 1943; it was one of the first Soviet fighters that could fight the Bf 109 G and the Fw 190 on equal terms at low and medium altitude.',
    ),
    facts: [
      { k: K.first, v: t('1942 (La-5)', '1942 (La-5)') },
      { k: K.service, v: t('1943 (La-5FN)', '1943 (La-5FN)') },
      { k: K.designer, v: t('Semyon Lavoçkin', 'Semyon Lavochkin') },
      { k: K.maker, v: t('Başta Gorki’deki 21 numaralı fabrika', 'Above all Factory No. 21 in Gorky') },
      { k: K.built, v: t('La-5 ailesinin tamamı yaklaşık 9.900', 'About 9,900 for the whole La-5 family') },
      { k: K.engine, v: t('Şvetsov ASh-82FN, 14 silindirli çift sıralı yıldız, doğrudan yakıt püskürtmeli, kalkışta yaklaşık 1.850 bg', 'Shvetsov ASh-82FN, 14-cylinder twin-row radial with direct fuel injection, about 1,850 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 650 km/sa, 6.000 m’nin biraz üstünde', 'About 650 km/h, a little above 6,000 m') },
      { k: K.guns, v: t('Motor kaportasının üstünde 2 × 20 mm ShVAK top', '2 × 20 mm ShVAK cannon above the engine') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,8 m / 8,67 m', '9.8 m / 8.67 m') },
    ],
    sections: [
      {
        h: t('Ahşap gövdeye yıldız motor', 'A radial engine on a wooden airframe'),
        p: [
          t(
            '1942’de LaGG-3’ün sıvı soğutmalı motoru yetersiz kalınca Lavoçkin’in bürosu aynı gövdeye çok daha geniş olan Şvetsov M-82 (sonra ASh-82) yıldız motorunu taktı. Geniş motor dar gövdeye yanlarına kaplama eklenerek oturtuldu. Ortaya çıkan La-5 hemen üretime girdi ve LaGG-3’ün yerini aldı.',
            'In 1942, when the LaGG-3’s liquid-cooled engine proved too weak, Lavochkin’s bureau fitted the same airframe with the much wider Shvetsov M-82 (later ASh-82) radial. The wide engine was blended into the narrow fuselage with fairings along its sides. The resulting La-5 went straight into production and took the LaGG-3’s place.',
          ),
          t(
            'Sonraki seriler arka gövdeyi alçalttı ve kapağın arkasına cam koydu; pilot arkasını görebiliyordu. 1943’te gelen ASh-82FN yakıtı doğrudan silindirlere püskürtüyordu: daha güçlüydü ve eksi G’de kesilmiyordu. Kaportanın tepesinde ön dudağa dek uzanan hava ağzı FN’i önceki La-5’lerden ayırır. Ahşap kanadın dış hücum kenarında otomatik slatlar vardır.',
            'Later series lowered the rear fuselage and put glazing behind the canopy, so the pilot could see behind him. The ASh-82FN that arrived in 1943 injected fuel straight into the cylinders: it was more powerful and did not cut out under negative g. The air intake on top of the cowling, running forward to the front lip, sets the FN apart from earlier La-5s. The wooden wing has automatic slats on its outer leading edge.',
          ),
        ],
      },
      {
        h: t('Kursk ve sonrası', 'Kursk and after'),
        p: [
          t(
            'La-5FN 1943 yazında Kursk muharebesinde cepheye çıktı. Alçak ve orta irtifada hızı ve tırmanışı Alman avcılarına denkti; ahşap yapısı ağır olsa da isabete dayanıklıydı. Müttefiklerin en çok düşürme kaydeden pilotu Ivan Kozhedub ilk düşürmelerini Kursk’ta bir La-5 ile aldı.',
            'The La-5FN reached the front at the Battle of Kursk in the summer of 1943. At low and medium altitude its speed and climb matched the German fighters; its wooden structure was heavy but stood up well to hits. Ivan Kozhedub, the highest-scoring Allied fighter pilot, scored his first victories at Kursk in an La-5.',
          ),
          t(
            '1944’te Slovak Ulusal Ayaklanması sırasında 1. Çekoslovak Avcı Alayı da La-5FN uçurdu. Aynı yıl gövdenin aerodinamik olarak temizlenmiş ve hafifletilmiş sürümü La-7 birliklere girmeye başladı.',
            'In 1944 the 1st Czechoslovak Fighter Regiment also flew the La-5FN during the Slovak National Uprising. The same year the La-7, an aerodynamically cleaned-up and lightened version of the airframe, began to reach the units.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır: alçak ve orta irtifada hızlıdır ve çabuk tırmanır, La-7’den biraz yavaş ve ağırdır. Kaportasındaki iki 20 mm ShVAK ileriye yoğun ateş açar. Kanat altına iki FAB-100 bombası takılabilir.',
        'In the game it is an energy fighter: it is fast and climbs quickly at low and medium altitude, a little slower and heavier than the La-7. The two 20 mm ShVAK in its cowling put out heavy fire forward. Two FAB-100 bombs can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'f4f4',
    summary: t(
      'Katlanır kanatlı, tıknaz Grumman deniz avcısı: Sıfır’a karşı yavaştı ama dayanıklıydı, 1942’de Pasifik’te hattı tuttu.',
      'The stubby Grumman naval fighter with folding wings: slower than the Zero but tough, it held the line in the Pacific in 1942.',
    ),
    lead: t(
      'Grumman F4F-4 Wildcat, ABD Donanması’nın ve Deniz Piyadeleri’nin 1942’deki asıl avcısıdır. Önceki F4F-3’e göre kanatları geriye katlanıyordu, böylece uçak gemisine daha çok uçak sığıyordu; dört yerine altı 12,7 mm makineli taşıyordu. Mercan Denizi’nde, Midway’de ve Guadalcanal’da Japon Sıfır’larına karşı savaştı. Sıfır’dan yavaş döner ve yavaş tırmanırdı, ama zırhı ve kendinden sızdırmaz depolarıyla ağır hasarı atlatabiliyordu.',
      'The Grumman F4F-4 Wildcat was the main fighter of the US Navy and Marine Corps in 1942. Unlike the earlier F4F-3 its wings folded back, so more aircraft fitted on a carrier, and it carried six 12.7 mm guns instead of four. It fought the Japanese Zero at the Coral Sea, at Midway and over Guadalcanal. It turned and climbed more slowly than the Zero, but its armour and self-sealing tanks let it survive heavy damage.',
    ),
    facts: [
      { k: K.first, v: t('Nisan 1941 (XF4F-4)', 'April 1941 (XF4F-4)') },
      { k: K.service, v: t('1942 (F4F-4)', '1942 (F4F-4)') },
      { k: K.maker, v: t('Grumman; General Motors (Eastern Aircraft) FM-1 adıyla da yaptı', 'Grumman; General Motors (Eastern Aircraft) also built it as the FM-1') },
      { k: K.built, v: t('Grumman yaklaşık 1.170 F4F-4; Wildcat ailesinin tamamı yaklaşık 7.900', 'About 1,170 F4F-4s by Grumman; about 7,900 for the whole Wildcat family') },
      { k: K.engine, v: t('Pratt & Whitney R-1830-86 Twin Wasp, 14 silindirli çift sıralı yıldız, iki kademeli kompresör, kalkışta 1.200 bg', 'Pratt & Whitney R-1830-86 Twin Wasp, 14-cylinder twin-row radial with a two-stage supercharger, 1,200 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 512 km/sa, 5.900 m’de', 'About 512 km/h at 5,900 m') },
      { k: K.guns, v: t('Kanatlarda 6 × 12,7 mm Browning, 240’ar mermi; kanat altında 2 × 100 lb bomba ya da 2 yakıt tankı', '6 × 12.7 mm Browning in the wings, 240 rounds each; 2 × 100 lb bombs or 2 drop tanks under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,58 m / 8,76 m', '11.58 m / 8.76 m') },
    ],
    sections: [
      {
        h: t('Katlanır kanat', 'The folding wing'),
        p: [
          t(
            'F4F-4’ün en önemli yeniliği Grumman’ın “Sto-Wing” kanadıdır: kanatlar kökteki eğik bir menteşenin çevresinde dönerek gövdenin yanına, hücum kenarı aşağı bakacak biçimde arkaya katlanır. Leroy Grumman bu düzeni bir silgiye batırdığı iki ataşla denediği anlatılır. Katlanmış Wildcat’ler uçak gemisinde çok daha az yer kapladı ve gemi başına avcı sayısı arttı.',
            'The F4F-4’s most important innovation was Grumman’s “Sto-Wing”: each wing turns about a skewed hinge at the root and folds back alongside the fuselage, leading edge down. Leroy Grumman is said to have worked the idea out with two paper clips stuck into an eraser. Folded Wildcats took up far less room on a carrier, so each ship could carry more fighters.',
          ),
          t(
            'Kanada katlama düzeni ve üçüncü bir silah çifti eklenince uçak ağırlaştı; tırmanışı ve menzili F4F-3’ün gerisinde kaldı. Silah sayısı artarken toplam mermi azaldı: silah başına 240 mermiyle tetiğe yalnız yaklaşık 20 saniye basılabiliyordu. Bunu sevmeyen pilotlar oldu.',
            'The folding gear and a third pair of guns made the aircraft heavier; its climb and range fell behind the F4F-3’s. While the number of guns went up, the total ammunition went down: with 240 rounds per gun the trigger could be held for only about 20 seconds. Not every pilot liked the change.',
          ),
          t(
            'Ana takım Grumman’ın eski çift kanatlılarından gelen bir düzendir: bacaklar gövdenin yanındaki yuvalara toplanır ve pilot bunları kokpitte bir kolu yaklaşık 30 tur çevirerek indirip kaldırırdı. Takım dardı; uçak gemisine iniş zor ve dikkat isteyen bir işti.',
            'The main gear came from Grumman’s earlier biplanes: the legs retracted into wells in the sides of the fuselage, and the pilot wound them up and down by turning a crank in the cockpit about 30 times. The track was narrow, and carrier landings took care.',
          ),
        ],
      },
      {
        h: t('Sıfır’a karşı', 'Against the Zero'),
        p: [
          t(
            'Japon A6M Sıfır Wildcat’ten hafifti, daha iyi döner ve daha çabuk tırmanırdı. Wildcat pilotları onunla dönüş savaşına girmemeyi öğrendi: dalıştan vurup uzaklaştılar ve birbirlerini korudular. John Thach’ın geliştirdiği “Thach örgüsü”nde iki uçak birbirinin arkasını kollayarak çapraz dönüşler yapıyordu; birinin peşine düşen Sıfır ötekinin önüne çıkıyordu. Bu taktik ilk kez Haziran 1942’de Midway’de kullanıldı.',
            'The Japanese A6M Zero was lighter than the Wildcat, turned better and climbed faster. Wildcat pilots learned not to get into a turning fight with it: they hit from a dive, broke away and covered each other. In the “Thach Weave” devised by John Thach, two aircraft crossed back and forth to guard each other’s tails, so a Zero chasing one ended up in front of the other’s guns. It was first used at Midway in June 1942.',
          ),
          t(
            'Guadalcanal’da Henderson Sahası’ndan uçan Deniz Piyadesi Wildcat’leri 1942 sonbaharında adaya saldıran Japon bombardıman uçaklarını ve eskortlarını karşıladı; Joe Foss burada 26 düşürme kaydetti. 1943’ten sonra Donanma’nın büyük uçak gemilerinde yerini F6F Hellcat aldı, ama General Motors’un yaptığı FM-1 ve daha hafif FM-2 küçük eskort gemilerinde savaşın sonuna dek uçtu.',
            'At Guadalcanal, Marine Wildcats flying from Henderson Field met the Japanese bombers and their escorts that attacked the island in the autumn of 1942; Joe Foss scored 26 victories there. From 1943 the F6F Hellcat took its place on the Navy’s big carriers, but the FM-1 and the lighter FM-2 built by General Motors flew from small escort carriers to the end of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır avcıdır: zırhlı ve sağlamdır, isabet alsa da uçmayı sürdürür, ama yavaş tırmanır ve hafif avcılar kadar iyi dönmez. Kanatlardaki altı 12,7 mm yoğun ateş açar; mermisi kısa sürede biter. Kanat altına iki 100 lb bomba ya da iki yakıt tankı takılabilir.',
        'In the game it is a heavy fighter: it is armoured and tough and keeps flying after taking hits, but it climbs slowly and does not turn as well as the light fighters. The six 12.7 mm guns in its wings put out heavy fire, but the ammunition runs out quickly. Two 100 lb bombs or two drop tanks can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'a20g',
    summary: t(
      'Douglas’ın hızlı, çevik taarruz bombardıman uçağı: camsız burnundaki altı 12,7 mm ile Pasifik’te alçaktan saldırdı, binlercesi Sovyetler Birliği’nde savaştı.',
      'Douglas’s fast, agile attack bomber: with six 12.7 mm guns in its solid nose it struck from low level in the Pacific, and thousands fought in the Soviet Union.',
    ),
    lead: t(
      'Douglas A-20G Havoc, A-20 ailesinin en çok yapılan sürümüdür. Önceki sürümlerin bombacı oturduğu camlı burnu yerine camsız bir silah burnu vardı; alçaktan gelip hedefi makinelileriyle taradıktan sonra bombalarını bırakmak için yapılmıştı. Üç kişilik mürettebatıyla iki motorlu bir uçağa göre hafif ve çevikti; pilotlar onu avcı gibi uçurabildiklerini anlatır. ABD Ordu Hava Kuvvetleri onu en çok Yeni Gine’de, Japon gemilerine ve havaalanlarına karşı kullandı.',
      'The Douglas A-20G Havoc was the most numerous version of the A-20 family. In place of the glazed nose where earlier versions carried a bombardier it had a solid gun nose; it was built to come in low, strafe the target with its machine guns and then drop its bombs. With a crew of three it was light and agile for a twin-engined aircraft, and pilots said they could fly it like a fighter. The US Army Air Forces used it above all in New Guinea, against Japanese ships and airfields.',
    ),
    facts: [
      { k: K.first, v: t('26 Ekim 1938 (Model 7B ön örneği); A-20G Şubat 1943’ten teslim', '26 October 1938 (Model 7B prototype); A-20G delivered from February 1943') },
      { k: K.service, v: t('1943 (A-20G)', '1943 (A-20G)') },
      { k: K.maker, v: t('Douglas', 'Douglas') },
      { k: K.built, v: t('2.850 A-20G; A-20 ve P-70 sürümleriyle toplam 7.478', '2,850 A-20Gs; 7,478 in all with the A-20 and P-70 versions') },
      { k: K.engine, v: t('2 × Wright R-2600-23 Twin Cyclone, 14 silindirli çift sıralı yıldız, kalkışta 1.600’er bg', '2 × Wright R-2600-23 Twin Cyclone, 14-cylinder twin-row radials, 1,600 hp each for take-off') },
      { k: K.speed, v: t('Yaklaşık 523 km/sa, 4.400 m’de', 'About 523 km/h at 4,400 m') },
      { k: K.guns, v: t('Burunda 6 × 12,7 mm; sırt taretinde 2 × 12,7 mm; karın tünelinde 1 × 12,7 mm; en çok 1.800 kg bomba (bölmede ve kanat altında)', '6 × 12.7 mm in the nose; 2 × 12.7 mm in the dorsal turret; 1 × 12.7 mm in the ventral tunnel; up to 1,800 kg of bombs (in the bay and under the wings)') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('18,68 m / 14,63 m', '18.68 m / 14.63 m') },
    ],
    sections: [
      {
        h: t('Silah burnu ve taret', 'Gun nose and turret'),
        p: [
          t(
            'A-20 savaşın başında Fransa ve Britanya için yapılan DB-7’den doğdu; ilk sürümlerin burnu camlıydı ve orada bir bombacı otururdu. 1942’de Yeni Gine’de savaşan birlikler bazı A-20’lerin burnuna sahada makineli yerleştirdi: alçaktan saldırıda bombacıya değil, öne ateş eden silahlara ihtiyaç vardı. A-20G fabrikadan doğrudan camsız silah burnuyla çıktı.',
            'The A-20 grew out of the DB-7 built for France and Britain early in the war; the first versions had a glazed nose with a bombardier in it. In 1942 units fighting in New Guinea fitted machine guns into the noses of some A-20s in the field: for low-level attack they needed forward-firing guns rather than a bombardier. The A-20G left the factory with a solid gun nose.',
          ),
          t(
            'İlk 250 A-20G’nin burnunda dört 20 mm top ve iki 12,7 mm vardı; toplar yeterince isabetli bulunmadı ve yerlerine makineliler kondu, burunda altı 12,7 mm oldu. 750 uçaktan sonra arkadaki elle kullanılan silahın yerine iki 12,7 mm’lik elektrikli bir sırt tareti geldi; bunun için gövde 15 cm genişletildi. Karındaki tünelden aşağıya ve arkaya ateş eden tek bir 12,7 mm kaldı.',
            'The first 250 A-20Gs had four 20 mm cannon and two 12.7 mm guns in the nose; the cannon were not found accurate enough and machine guns replaced them, giving six 12.7 mm guns in the nose. After 750 aircraft, a powered dorsal turret with two 12.7 mm guns replaced the hand-held rear gun, and the fuselage was widened by 15 cm to take it. A single 12.7 mm gun still fired down and back through a tunnel in the belly.',
          ),
        ],
      },
      {
        h: t('Pasifik’te alçaktan', 'Low level in the Pacific'),
        p: [
          t(
            'Yeni Gine’deki A-20 birlikleri neredeyse hep alçaktan uçtu. Japon havaalanlarına ağaç tepelerinin hizasından girip park eden uçakları taradılar ve üstlerine küçük paraşütlü parçalanma bombaları bıraktılar; paraşüt bombayı yavaşlattığı için uçak patlamadan uzaklaşabiliyordu. Gemilere karşı bombayı suyun üstünde sektirerek gemi bordasına çarptırdılar. 1944’ün başında 312. ve 417. Bombardıman Grupları yeni A-20G’lerle Yeni Gine’ye geldi.',
            'The A-20 units in New Guinea almost always flew low. They came in over Japanese airfields at treetop height, strafed the parked aircraft and dropped small parachute fragmentation bombs on them; the parachute slowed the bomb so the aircraft could get clear of the blast. Against ships they skipped their bombs across the water into the hull. Early in 1944 the 312th and 417th Bomb Groups arrived in New Guinea with new A-20Gs.',
          ),
        ],
      },
      {
        h: t('Sovyetler Birliği’nde', 'In the Soviet Union'),
        p: [
          t(
            'A-20’lerin en çok kullanıldığı ülke Sovyetler Birliği’ydi: Ödünç Verme ve Kiralama ile 3.000’i aşkın A-20 gönderildi. Sovyet hava kuvvetleri onları gündüz bombardıman ve keşif uçağı olarak kullandı; donanma havacılığı ise alçaktan torpido ve bomba saldırılarında. Sovyet birlikleri birçok uçağa kendi silahlarını ve taretlerini de taktı.',
            'The country that used the most A-20s was the Soviet Union: more than 3,000 were sent under Lend-Lease. The Soviet air force flew them as day bombers and reconnaissance aircraft, and naval aviation used them for low-level torpedo and bomb attacks. Soviet units also fitted many with their own guns and turrets.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz uçağıdır: burnundaki altı 12,7 mm yer hedeflerini tarar, bomba bölmesinde dört 500 lb, kanat altında dört 500 lb daha taşıyabilir. Sırt tareti ve karın tüneli arkadan gelen avcılara ateş eder. İki motorlu olduğu halde hızlı ve çeviktir, ama bir avcı kadar dönemez.',
        'In the game it is an attack aircraft: the six 12.7 mm guns in its nose strafe ground targets, and it can carry four 500 lb bombs in its bay and four more under the wings. The dorsal turret and the ventral tunnel gun fire at fighters coming from behind. For a twin-engined aircraft it is fast and agile, but it cannot turn like a fighter.',
      ),
    ],
  },
  {
    id: 'seahurricane1c',
    summary: t(
      'Hurricane’in donanma sürümü: Hurricane I gövdesine dört toplu kanat, iniş kancası ve katapult makaraları takılmış deniz avcısı.',
      'The naval Hurricane: a Hurricane I fitted with a four-cannon wing, an arrester hook and catapult spools.',
    ),
    lead: t(
      'Sea Hurricane, Hurricane’in Kraliyet Donanması Hava Kolu (Fleet Air Arm) için uyarlanmış sürümüdür. Donanmanın 1941’de uçak gemilerinde yeterince modern avcısı yoktu; Hurricane I’ler katapult makaraları, iniş kancası ve donanma telsiziyle deniz avcısına çevrildi. Mk IC’de Hurricane I gövdesine Hurricane IIC’nin dört 20 mm Hispano toplu kanadı takıldı. Topları ağır vururdu, ama ek ağırlık uçağı yavaşlattı.',
      'The Sea Hurricane was the Hurricane adapted for the Royal Navy’s Fleet Air Arm. In 1941 the Navy did not have enough modern fighters on its carriers, so Hurricane Is were turned into naval fighters with catapult spools, an arrester hook and a naval radio. The Mk IC put the Hurricane IIC’s wing with four 20 mm Hispano cannon on a Hurricane I fuselage. Its guns hit hard, but the extra weight made the aircraft slower.',
    ),
    facts: [
      { k: K.service, v: t('Sea Hurricane 1941; IC’nin tarihi kaynaklara göre 1942 ya da 1943', 'Sea Hurricane 1941; sources date the IC to 1942 or 1943') },
      { k: K.maker, v: t('Hawker (Hurricane I’lerden dönüştürüldü)', 'Hawker (converted from Hurricane Is)') },
      { k: K.built, v: t('Sea Hurricane I: 50 yeni yapım ve 378 dönüşüm (Şubat 1943); kaçının IC olduğu kaynaklara göre değişir', 'Sea Hurricane I: 50 new-build and 378 conversions (February 1943); sources differ on how many were ICs') },
      { k: K.engine, v: t('Rolls-Royce Merlin III, 12 silindirli V, 1.030 bg', 'Rolls-Royce Merlin III, V-12, 1,030 hp') },
      { k: K.speed, v: t('Kaynaklar çelişir: IC için 5.300 m’de 444 km/sa verilir; aynı kaynak sekiz makinelili IB için 4.600 m’de 510 km/sa yazar', 'Sources disagree: 444 km/h at 5,300 m is given for the IC, while the same source gives 510 km/h at 4,600 m for the eight-gun IB') },
      { k: K.guns, v: t('4 × 20 mm Hispano Mk II; kanat altında 2 × 250 lb ya da 2 × 500 lb bomba ya da 2 yakıt tankı', '4 × 20 mm Hispano Mk II; 2 × 250 lb or 2 × 500 lb bombs or 2 drop tanks under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,19 m / 9,55 m', '12.19 m / 9.55 m') },
    ],
    sections: [
      {
        h: t('Katapulttan uçak gemisine', 'From catapult to carrier'),
        p: [
          t(
            'İlk Sea Hurricane’ler, Sea Hurricane IA’lar, katapultlu ticaret gemilerinden (CAM gemileri) fırlatılıyordu. Bu gemilerin uçuş güvertesi yoktu: pilot görevden sonra karaya ulaşamazsa paraşütle atlıyor ya da denize iniyor, gemi onu sudan alıyordu. Uçaklar “Hurricat” diye anıldı; çoğu cephe filolarından gelmiş yıpranmış Hurricane I’lerdi.',
            'The first Sea Hurricanes, the Sea Hurricane IAs, were launched by catapult from merchant ships (CAM ships). These ships had no flight deck: if the pilot could not reach land after a sortie he bailed out or ditched, and the ship picked him up from the sea. The aircraft were known as “Hurricats”; most were worn-out Hurricane Is from front-line squadrons.',
          ),
          t(
            'Sea Hurricane IB’ye iniş kancası eklendi; Temmuz 1941’den uçak gemilerinden, Ekim 1941’den uçuş güverteli ticaret gemilerinden (MAC gemileri) uçtu. Mk IC aynı donanımı Hurricane IIC’nin dört toplu kanadıyla birleştirdi. Makineli tüfeklerin yerini alan dört 20 mm top atış gücünü katladı, ama ağırlaşan uçağın hızı ve tırmanışı düştü.',
            'The Sea Hurricane IB added an arrester hook; it flew from carriers from July 1941 and from merchant aircraft carriers (MAC ships) from October 1941. The Mk IC combined the same equipment with the Hurricane IIC’s four-cannon wing. The four 20 mm cannon that replaced the machine guns multiplied its firepower, but the heavier aircraft lost speed and climb.',
          ),
        ],
      },
      {
        h: t('Malta ve Arktik konvoyları', 'Malta and Arctic convoys'),
        p: [
          t(
            'Sea Hurricane’ler 1942’de konvoyların en çok zorlandığı iki yolda uçtu. Ağustos 1942’de Malta’ya erzak götüren Pedestal konvoyunu HMS Indomitable ve HMS Eagle’ın Sea Hurricane’leri korudu; Eagle bu harekâtta bir denizaltının torpidolarıyla battı. Teğmen Richard Cork’a Pedestal’da bir Sea Hurricane IC ile beş düşürme yazıldı. Eylül 1942’de Arktik’teki PQ 18 konvoyuna eşlik eden eskort uçak gemisi HMS Avenger da Sea Hurricane taşıyordu.',
            'In 1942 Sea Hurricanes flew on the two routes where convoys had the hardest time. In August 1942 Sea Hurricanes from HMS Indomitable and HMS Eagle protected Operation Pedestal, the convoy carrying supplies to Malta; Eagle was sunk by a submarine’s torpedoes during the operation. Lieutenant Richard Cork was credited with five victories in a Sea Hurricane IC during Pedestal. In September 1942 the escort carrier HMS Avenger, which accompanied the Arctic convoy PQ 18, also carried Sea Hurricanes.',
          ),
          t(
            'Mk IC’nin kaç tane yapıldığı ve ne kadar kullanıldığı tartışmalıdır: bazı kaynaklar onu 1942’de birkaç filoda gösterir, bazıları ise yalnız sekiz dönüşüm bilindiğini ve bunların 1943’te yapıldığını yazar. 1943’ten başlayarak uçak gemilerinde yerini Seafire’lar ve Amerikan yapımı Martlet’ler (Wildcat) aldı.',
            'How many Mk ICs were built and how widely they were used is disputed: some sources place it with several squadrons in 1942, while others say only eight conversions are known, made in 1943. From 1943 Seafires and American-built Martlets (Wildcats) took its place on the carriers.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır avcıdır: kanatlarındaki dört 20 mm Hispano kısa bir seride bile ağır hasar verir. Hurricane I’den ağır ve yavaştır, yavaş tırmanır; dönüşü yine iyidir. Kanat altına iki 250 lb bomba ya da iki yakıt tankı takılabilir.',
        'In the game it is a heavy fighter: the four 20 mm Hispanos in its wings do heavy damage even in a short burst. It is heavier and slower than the Hurricane I and climbs slowly, but it still turns well. Two 250 lb bombs or two drop tanks can be carried under the wings.',
      ),
    ],
  },
  {
    id: 'hurricane4',
    summary: t(
      'Hurricane’in son büyük sürümü: “evrensel” kanadına 40 mm tanksavar topları, roket ya da bomba takılan zırhlı taarruz uçağı.',
      'The last major Hurricane: an armoured attack aircraft whose “universal” wing took 40 mm anti-tank guns, rockets or bombs.',
    ),
    lead: t(
      'Hawker Hurricane Mk IV, avcı olarak eskiyen Hurricane’i yer saldırısına uyarlayan son sürümdür. Kanadı tek bir düzene getirilmişti: aynı bağlantılara iki 250 ya da 500 lb bomba, iki 40 mm Vickers S topu, sekiz RP-3 roketi ya da yakıt tankları takılabiliyordu. Motorun, radyatörün ve pilotun çevresine fazladan zırh kondu. RAF 524 Mk IV kullandı; çoğu Akdeniz’de ve Uzak Doğu’da uçtu.',
      'The Hawker Hurricane Mk IV adapted the Hurricane, by then outdated as a fighter, to ground attack. Its wing was standardised so that the same attachment points could take two 250 or 500 lb bombs, two 40 mm Vickers S guns, eight RP-3 rockets or drop tanks. Extra armour was added around the engine, radiator and pilot. The RAF used 524 Mk IVs; most flew in the Mediterranean and the Far East.',
    ),
    facts: [
      { k: K.service, v: t('1943', '1943') },
      { k: K.maker, v: t('Hawker', 'Hawker') },
      { k: K.built, v: t('RAF’ın kullandığı 524', '524 used by the RAF') },
      { k: K.engine, v: t('Rolls-Royce Merlin XX, 12 silindirli V, iki hızlı kompresör, 1.280 bg (bazı kaynaklar Merlin 24 ya da 27 yazar; RAF kayıtları Merlin XX gösterir)', 'Rolls-Royce Merlin XX, V-12 with a two-speed supercharger, 1,280 hp (some sources give the Merlin 24 or 27; RAF records show the Merlin XX)') },
      { k: K.speed, v: t('Yüksüz yaklaşık 531 km/sa; sekiz roket ve zırhla 4.100 m’de 457 km/sa', 'About 531 km/h clean; 457 km/h at 4,100 m with eight rockets and armour') },
      { k: K.guns, v: t('2 × 7,7 mm Browning; kanat altında 2 × 40 mm Vickers S (15’er mermi), 8 × RP-3 roketi, 2 × 250 ya da 500 lb bomba ya da 2 yakıt tankı', '2 × 7.7 mm Browning; under the wings 2 × 40 mm Vickers S (15 rounds each), 8 × RP-3 rockets, 2 × 250 or 500 lb bombs or 2 drop tanks') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,19 m / 9,83 m', '12.19 m / 9.83 m') },
    ],
    sections: [
      {
        h: t('Uçan tanksavar', 'The flying anti-tank gun'),
        p: [
          t(
            'Hurricane’in tanksavar topu Mk IV’ten önce Mk IID’de kullanıldı. Kanatlarının altında birer 40 mm Vickers S topu taşıyan IID’ler 1942’de Kuzey Afrika’da Alman ve İtalyan tanklarına karşı uçtu; No. 6 Squadron “uçan konserve açacakları” lakabını bu görevlerden aldı. Vickers S’in şarjörü 15 mermilikti ve dakikada yaklaşık 100 atış yapıyordu: pilot tanka alçaktan, düz bir koşuyla yaklaşıp birkaç mermi atıyordu.',
            'The Hurricane’s anti-tank gun went into action before the Mk IV, on the Mk IID. With a 40 mm Vickers S gun under each wing, IIDs flew against German and Italian tanks in North Africa in 1942, and No. 6 Squadron earned the nickname “the flying can openers” from these missions. The Vickers S had a 15-round magazine and fired about 100 rounds a minute: the pilot came in low on a straight run at the tank and fired a few rounds.',
          ),
          t(
            'Mk IV bu silahı roketlerle ve bombalarla aynı kanatta birleştirdi. Kanat altındaki “evrensel” bağlantılar sayesinde filo uçağı göreve göre toplarla, roketlerle ya da bombalarla donatabiliyordu. Fazladan zırh (yaklaşık 160 kg) uçağı ağırlaştırdı ve yavaşlattı; sekiz roketle hızı belirgin biçimde düşüyordu.',
            'The Mk IV combined this gun with rockets and bombs on the same wing. Thanks to the “universal” attachment points under the wing, a squadron could fit the aircraft with guns, rockets or bombs as the mission required. The extra armour (about 160 kg) made it heavier and slower, and with eight rockets its speed fell noticeably.',
          ),
        ],
      },
      {
        h: t('Manş’tan Uzak Doğu’ya', 'From the Channel to the Far East'),
        p: [
          t(
            'Mk IV 1943’te İngiltere’den kalkan taarruz filolarında kıyıdaki gemilere ve hedeflere saldırdı; 1944’ün başında bu görevleri Typhoon devraldı. Çoğu ise Akdeniz’de ve Uzak Doğu’da uçtu; buralarda 40 mm tanksavar topunu taşıyabilen tek RAF uçağıydı.',
            'In 1943 the Mk IV served with attack squadrons flying from England against shipping and targets along the coast; early in 1944 the Typhoon took over these tasks. Most, however, flew in the Mediterranean and the Far East, where it was the only RAF aircraft that could carry the 40 mm anti-tank gun.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz uçağıdır. Hazır yüklerden iki 40 mm Vickers S topu, sekiz RP-3 roketi, iki 500 lb bomba ya da iki yakıt tankı seçilir; azami yükü küçüktür, sekiz roketle birlikte büyük bomba taşıyamaz. Vickers S’in yalnız 15 mermisi vardır, ağır mermiyi yavaş atar. Zırhı motoru ve pilotu korur, ama yavaştır ve tırmanışı zayıftır: avcılara karşı eskort ister.',
        'In the game it is an attack aircraft. The preset loads are two 40 mm Vickers S guns, eight RP-3 rockets, two 500 lb bombs or two drop tanks; its maximum load is small, and it cannot carry large bombs together with eight rockets. The Vickers S has only 15 rounds and fires its heavy shells slowly. Its armour protects the engine and pilot, but it is slow and climbs poorly: it needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'halifax3',
    summary: t(
      'Handley Page’in dört motorlu ağır gece bombardıman uçağı: B Mk III’te Hercules yıldız motorları, pleksiglas burun ve dikdörtgen dikey kuyruklar.',
      'Handley Page’s four-engine heavy night bomber: the B Mk III brought Hercules radials, a Perspex nose and rectangular fins.',
    ),
    lead: t(
      'Handley Page Halifax, Lancaster’la birlikte RAF Bombardıman Komutanlığı’nın iki büyük dört motorlu bombardıman uçağından biridir. İlk sürümlerinin dümen sorunları ve zayıf başarımı uzun süre adını gölgeledi; Hercules yıldız motorlarıyla gelen B Mk III bunları giderdi ve en çok üretilen Halifax oldu. Bombardımanın yanında paraşütçü taşıdı, planör çekti ve 1961’e dek hizmette kaldı.',
      'The Handley Page Halifax was, with the Lancaster, one of RAF Bomber Command’s two great four-engine bombers. The rudder troubles and weak performance of its early versions overshadowed it for a long time; the B Mk III, with Hercules radial engines, cured them and became the most numerous Halifax. Besides bombing it carried paratroops, towed gliders and stayed in service until 1961.',
    ),
    facts: [
      { k: K.first, v: t('25 Ekim 1939 (prototip L7244)', '25 October 1939 (prototype L7244)') },
      { k: K.service, v: t('13 Kasım 1940 (35. Filo); B Mk III Ağustos 1943’ten', '13 November 1940 (No. 35 Squadron); B Mk III from August 1943') },
      { k: K.designer, v: t('George Volkert (Handley Page)', 'George Volkert (Handley Page)') },
      { k: K.maker, v: t('Handley Page; English Electric, Fairey, Rootes ve London Aircraft Production Group', 'Handley Page; English Electric, Fairey, Rootes and the London Aircraft Production Group') },
      { k: K.built, v: t('Bütün sürümlerden yaklaşık 6.170; B Mk III’ten 2.054', 'About 6,170 of all versions; 2,054 B Mk IIIs') },
      { k: K.engine, v: t('4 × Bristol Hercules XVI, 14 silindirli zarf supaplı yıldız, her biri 1.600 bg’ı aşkın', '4 × Bristol Hercules XVI, 14-cylinder sleeve-valve radial, over 1,600 hp each') },
      { k: K.speed, v: t('Yaklaşık 454 km/sa, 4.115 m’de', 'About 454 km/h at 4,115 m') },
      { k: K.guns, v: t('Burunda 7,7 mm Vickers K; sırt ve kuyruk taretlerinde dörder 7,7 mm Browning; en çok 5.900 kg (13.000 lb) bomba', 'A 7.7 mm Vickers K in the nose; four .303 in Brownings each in the dorsal and tail turrets; up to 13,000 lb (5,900 kg) of bombs') },
      { k: K.crew, v: t('7', '7') },
      { k: K.size, v: t('31,60 m / 21,82 m', '31.60 m / 21.82 m') },
    ],
    sections: [
      {
        h: t('Handley Page’in ağır bombardıman uçağı', 'Handley Page’s heavy bomber'),
        p: [
          t(
            'Halifax’ı Handley Page’in tasarımcısı George Volkert’in ekibi geliştirdi. Prototip L7244 25 Ekim 1939’da uçtu; uçak 13 Kasım 1940’ta Linton-on-Ouse’taki 35. Filo’yla hizmete girdi ve ilk harekâtını 10/11 Mart 1941 gecesi altı uçakla Le Havre’a yaptı.',
            'The Halifax was developed by a team under Handley Page designer George Volkert. The prototype L7244 flew on 25 October 1939; the type entered service with No. 35 Squadron at Linton-on-Ouse on 13 November 1940 and flew its first operation, six aircraft against Le Havre, on the night of 10/11 March 1941.',
          ),
          t(
            'Üretim tek bir şirkete sığmadı. English Electric, Fairey Aviation, Rootes ve London Aircraft Production Group’un firmaları, Handley Page’le birlikte “Halifax Grubu” olarak uçağı yaptı.',
            'Production outgrew a single company. English Electric, Fairey Aviation, Rootes and the firms of the London Aircraft Production Group built the aircraft alongside Handley Page as the “Halifax Group”.',
          ),
        ],
      },
      {
        h: t('Dümen sorunu ve B Mk III', 'The rudder problem and the B Mk III'),
        p: [
          t(
            'İlk Halifax’ların dümenleri bazı manevralarda aşırı dengelenip kilitlenebiliyordu. Çare, yüzde 40 daha büyük dikdörtgen “D tipi” dikey kuyruklar oldu.',
            'The rudders of the early Halifaxes could overbalance and lock in some manoeuvres. The cure was the rectangular “D-type” fins, 40 per cent larger.',
          ),
          t(
            'Ağustos 1943’te görünen B Mk III’te Merlin’lerin yerine Bristol Hercules yıldız motorları geldi; Hercules Halifax’a hem aerodinamik hem güç bakımından daha iyi uydu. Mk III pleksiglas burnu ve de Havilland Hydromatic pervaneleri taşıyordu; sonraki uçaklarda kanat açıklığı yuvarlak uçlarla büyüdü. Mk III ile Halifax’ın başarımı sonunda Lancaster’ınkine yetişti, ama Lancaster daha çok bomba taşıyordu. 2.054 uçakla en çok üretilen Halifax sürümü oldu.',
            'The B Mk III, which appeared in August 1943, replaced the Merlins with Bristol Hercules radials, which suited the Halifax better both aerodynamically and in power. The Mk III had the Perspex nose and de Havilland Hydromatic propellers; later aircraft gained a wider span with rounded wingtips. With the Mk III the Halifax’s performance finally matched the Lancaster’s, though the Lancaster carried a larger bomb load. With 2,054 built it was the most numerous Halifax variant.',
          ),
        ],
      },
      {
        h: t('Bombardımanın ötesinde', 'Beyond bombing'),
        p: [
          t(
            'Halifax’ın paraşütçü taşıyan ve planör çeken özel sürümleri yapıldı; uçak Kıyı Komutanlığı’nda ve Orta Doğu’da da kullanıldı, özel görev filoları işgal altındaki ülkelere ajan ve malzeme attı. Halifax’lar toplam 83.138 sorti uçtu ve bombardıman sortilerinde 224.207 uzun ton bomba attı; 1.833 uçak kayboldu. Arthur Harris Halifax’ı, kısmen daha küçük yükü yüzünden Lancaster’dan aşağı görüyordu; onu uçuran mürettebatın çoğu bu görüşte değildi.',
            'Specialised Halifax versions carried paratroops and towed gliders; the aircraft also served with Coastal Command and in the Middle East, and special duties squadrons dropped agents and supplies into occupied countries. Halifaxes flew 83,138 sorties in all and dropped 224,207 long tons of bombs on bombing sorties; 1,833 aircraft went missing. Arthur Harris thought the Halifax inferior to the Lancaster, partly because of its smaller payload; many of the crews who flew it did not share that view.',
          ),
          t(
            'Sivil yük sürümü Handley Page Halton havayollarında uçtu; Berlin ablukası sırasında 41 sivil Halifax yük uçağı kullanıldı. Mısır, Fransa ve Pakistan hava kuvvetleri de Halifax uçurdu; son Halifax bombardıman uçakları 1961’de Pakistan’da hizmetten çekildi.',
            'The civil freighter version, the Handley Page Halton, entered airline service, and 41 civil Halifax freighters were used during the Berlin Blockade. The Egyptian, French and Pakistani air forces also flew the Halifax; the last Halifax bombers were retired in Pakistan in 1961.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır bombardıman uçağıdır: Lancaster kadar hızlıdır ve irtifaya daha çabuk tırmanır, ama daha az bomba taşır. Gövdedeki altı hücreye birer 1000 lb ya da ikişer 500 ya da 250 lb, kanat köklerindeki altı hücreye birer 500 lb bomba girer; hazır yükler 6 × 1000 lb + 6 × 500 lb, 18 × 500 lb ve 18 × 250 lb. Savunması burundaki tek Vickers K ile sırt ve kuyruktaki dörder tüfekli taretlerdir; altı korumasızdır, avcılara karşı eskort ister.',
        'In the game it is a heavy bomber: as fast as the Lancaster and quicker to climb to altitude, but it carries fewer bombs. Each of the six fuselage cells takes one 1000 lb bomb or two 500 or 250 lb bombs, and each of the six wing-root cells one 500 lb bomb; the preset loads are 6 × 1000 lb + 6 × 500 lb, 18 × 500 lb and 18 × 250 lb. Its defence is the single Vickers K in the nose and the four-gun dorsal and tail turrets; the belly is unprotected, and it needs an escort against fighters.',
      ),
    ],
  },
  {
    id: 'beaufighter6c',
    summary: t(
      'Bristol’ün Beaufort bombardıman uçağından türettiği iki kişilik ağır avcı: dört 20 mm top ve altı makineli tüfekle gece avcısı, kıyı saldırı uçağı.',
      'Bristol’s two-seat heavy fighter derived from the Beaufort bomber: with four 20 mm cannon and six machine guns, a night fighter and coastal strike aircraft.',
    ),
    lead: t(
      'Bristol Beaufighter, Bristol’ün kendi girişimiyle Beaufort torpido bombardıman uçağının kanadı, kuyruğu ve iniş takımı üzerine kurduğu ağır avcıdır. İki Hercules yıldız motoru, kısa burnu ve dört 20 mm topuyla döneminin en ağır silahlı uçaklarından biriydi. Önce radarlı gece avcısı oldu; Mk VIC sürümüyle Kıyı Komutanlığı’nın gemi avcısına dönüştü. Avustralya’da yapılanlarla birlikte 5.928 Beaufighter üretildi.',
      'The Bristol Beaufighter was a heavy fighter that Bristol built as a private venture on the wing, tail and landing gear of the Beaufort torpedo bomber. With two Hercules radial engines, a short nose and four 20 mm cannon, it was one of the most heavily armed aircraft of its day. It first became a radar-equipped night fighter; in its Mk VIC version it turned into Coastal Command’s ship hunter. Including those built in Australia, 5,928 Beaufighters were produced.',
    ),
    facts: [
      { k: K.first, v: t('17 Temmuz 1939 (prototip R2052)', '17 July 1939 (prototype R2052)') },
      { k: K.service, v: t('Temmuz 1940 (Mk IF); Mk VI 1942', 'July 1940 (Mk IF); Mk VI in 1942') },
      { k: K.designer, v: t('Leslie Frise (Bristol)', 'Leslie Frise (Bristol)') },
      { k: K.maker, v: t('Bristol Aeroplane Company; ayrıca Fairey, Rootes ve Avustralya’da Department of Aircraft Production', 'Bristol Aeroplane Company; also Fairey, Rootes and, in Australia, the Department of Aircraft Production') },
      { k: K.built, v: t('Bütün sürümlerden 5.928', '5,928 of all versions') },
      { k: K.engine, v: t('2 × Bristol Hercules VI ya da XVI, 14 silindirli zarf supaplı yıldız, her biri yaklaşık 1.650 bg', '2 × Bristol Hercules VI or XVI, 14-cylinder sleeve-valve radial, about 1,650 hp each') },
      { k: K.speed, v: t('Yaklaşık 536 km/sa, 4.750 m’de', 'About 536 km/h at 4,750 m') },
      { k: K.guns, v: t('Burnun altında 4 × 20 mm Hispano; kanatlarda 6 × 7,7 mm Browning; gözcüde 7,7 mm Vickers K; 2 × 250 lb bomba ya da 8 × RP-3 roketi', '4 × 20 mm Hispano under the nose; 6 × 7.7 mm Browning in the wings; a 7.7 mm Vickers K for the observer; 2 × 250 lb bombs or 8 × RP-3 rockets') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('17,63 m / 12,60 m', '17.63 m / 12.60 m') },
    ],
    sections: [
      {
        h: t('Beaufort’tan bir avcı', 'A fighter from the Beaufort'),
        p: [
          t(
            '1938’de RAF’ın ağır silahlı, uzun menzilli bir avcıya ihtiyacı vardı ve Whirlwind’in üretimi gecikiyordu. Bristol, Leslie Frise’ın ekibiyle Beaufort’un kanadını, kuyruğunu ve takımını alıp üstüne daha ince bir gövde ve iki Hercules motoru koydu. Parçaların çoğu hazır olduğu için uçak hızla gelişti; Hava Bakanlığı daha prototip uçmadan, çizimden 300 uçak sipariş etti. R2052 17 Temmuz 1939’da uçtu.',
            'In 1938 the RAF needed a heavily armed, long-range fighter, and the Whirlwind’s production was running late. Bristol, with Leslie Frise’s team, took the Beaufort’s wing, tail and landing gear and put a slimmer fuselage and two Hercules engines on them. Since most parts already existed, development was quick; the Air Ministry ordered 300 aircraft off the drawings before the prototype had flown. R2052 flew on 17 July 1939.',
          ),
          t(
            'Pilot kısa burnun hemen arkasında, çerçeveli bir kubbenin altında oturuyordu; gözcü gövdenin ortasında, sırttaki pleksiglas kabarcığın altındaydı. Dört 20 mm Hispano burnun altındaydı. İlk uçaklarda topları 60 mermilik tamburlarla gözcü besliyordu; sonra bantlı besleme geldi.',
            'The pilot sat just behind the short nose under a framed canopy; the observer sat amidships under a Perspex blister on the spine. The four 20 mm Hispanos were under the nose. On the first aircraft the observer fed the guns with 60-round drums; belt feed came later.',
          ),
        ],
      },
      {
        h: t('Radarlı gece avcısı', 'The radar night fighter'),
        p: [
          t(
            'Beaufighter IF, AI Mk IV radarını taşıyacak kadar büyük ve sığınaklı ilk RAF avcısıydı. 604. Filo’dan John Cunningham 19/20 Kasım 1940 gecesi radarlı Beaufighter’la bir Ju 88 düşürdü; bu, radarla bulunarak düşürülen ilk uçaklardan biriydi. 1941 baharında Beaufighter’lar Alman gece akınlarına karşı RAF’ın başlıca gece avcısıydı.',
            'The Beaufighter IF was the first RAF fighter big and roomy enough to carry the AI Mk IV radar. On the night of 19/20 November 1940, John Cunningham of No. 604 Squadron shot down a Ju 88 with a radar-equipped Beaufighter, one of the first aircraft to be found and destroyed by radar. By the spring of 1941 the Beaufighter was the RAF’s main night fighter against the German night raids.',
          ),
        ],
      },
      {
        h: t('Mk VI ve gemi avcıları', 'The Mk VI and the ship hunters'),
        p: [
          t(
            'Mk VI 1942’de daha güçlü Hercules VI ya da XVI motorlarıyla geldi. Uçağın boyuna kararsızlığını gidermek için yatay kuyruğa 12° dihedral verildi. Gece avcısı Mk VIF, Kıyı Komutanlığı sürümü Mk VIC’ydi: VIC’ler topları, bombaları, torpidoları ve 1943’ten sekiz RP-3 roketiyle Norveç ve Hollanda kıyılarında konvoylara saldıran “strike wing”lerin uçağı oldu.',
            'The Mk VI arrived in 1942 with the more powerful Hercules VI or XVI. To cure the aircraft’s longitudinal instability, the tailplane was given 12° of dihedral. The night fighter was the Mk VIF and the Coastal Command version the Mk VIC: with its cannon, bombs, torpedoes and, from 1943, eight RP-3 rockets, the VIC became the aircraft of the strike wings that attacked convoys off Norway and the Netherlands.',
          ),
          t(
            'Akdeniz’de Beaufighter’lar gemilere, havaalanlarına ve Ju 52 ulaştırma kollarına saldırdı. Birmanya’da alçaktan sessizce gelip giden uçağa, Hercules’lerin zarf supaplarının sessizliği yüzünden Japonların “fısıldayan ölüm” dediği anlatılır.',
            'In the Mediterranean, Beaufighters attacked shipping, airfields and Ju 52 transport formations. In Burma, the aircraft came and went quietly at low level, and the Japanese are said to have called it “Whispering Death” because of the quiet sleeve-valve Hercules engines.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört 20 mm top ve altı makineli tüfekle çok ağır vuran, sağlam bir ağır avcıdır; arkadaki gözcünün Vickers K’si arkadan yaklaşana ateş eder. Ağır ve kanat yükü yüksek olduğu için tek motorlu avcılarla dönüşe girmez, hızını kullanıp dalarak vurur; daha hafif Bf 110’a karşı da dönüşte zorlanır. Tırmanışı ve tavanı yükseklerde zayıflar. İki 250 lb bomba ya da sekiz RP-3 roketiyle yer hedeflerine gönderilebilir.',
        'In the game it is a sturdy heavy fighter with a very heavy punch from four 20 mm cannon and six machine guns; the observer’s Vickers K fires at anything closing from behind. Heavy and highly wing-loaded, it does not turn with single-engined fighters but uses its speed to dive and strike; it also struggles in a turning fight with the lighter Bf 110. Its climb and ceiling fall away at altitude. It can be sent against ground targets with two 250 lb bombs or eight RP-3 rockets.',
      ),
    ],
  },
];
