// Douglas B-66B Destroyer: ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Wikipedia (Francillon, Knaack, Gunston ve Gilchrist'ten), aero-web.org, all-aero.com, irp.fas.org (RB-66),
// ABD Hava Kuvvetleri Ulusal Müzesi (Bat 21).

import { K, t, type Article } from '../tur';

export const B66B: Article = {
  id: 'b66b',
  summary: t(
    'Uçak gemisi bombardıman uçağı Skywarrior’dan doğan, kuyruk topları radarla yönetilen ok kanatlı jet bombardıman uçağı.',
    'A swept-wing jet bomber descended from the carrier-based Skywarrior, with tail guns aimed by radar.',
  ),
  lead: t(
    'Douglas B-66 Destroyer, ABD Hava Kuvvetleri’nin ok kanatlı taktik jet bombardıman uçağıdır. Donanmanın uçak gemilerinden kalkan A-3 Skywarrior’ına dayanır, ama o kadar çok yeri değişti ki ortaya neredeyse yeni bir uçak çıktı. B-66B sürümü 6.800 kilograma kadar bomba taşıyor, alçakta 1.000 km/sa’i aşıyordu. Yalnız 72 tane yapıldı; ailenin adını keşif ve radar karıştırma yapan kardeşleri duyurdu.',
    'The Douglas B-66 Destroyer was a swept-wing tactical jet bomber of the US Air Force. It was based on the Navy’s carrier-borne A-3 Skywarrior, but so much of it was changed that the result was almost a new aircraft. The B-66B version carried up to 6,800 kg of bombs and passed 1,000 km/h at low altitude. Only 72 were built; the family made its name through the versions that flew reconnaissance and jammed radars.',
  ),
  facts: [
    { k: K.first, v: t('28 Haziran 1954 (RB-66A); B-66B 4 Ocak 1955', '28 June 1954 (RB-66A); the B-66B on 4 January 1955') },
    { k: K.service, v: t('Mart 1956 (B-66B)', 'March 1956 (B-66B)') },
    { k: K.maker, v: t('Douglas (Long Beach)', 'Douglas (Long Beach)') },
    { k: K.built, v: t('72 B-66B; bütün sürümler 294', '72 B-66Bs; 294 of all versions') },
    { k: K.engine, v: t('2 × Allison J71-A-11, sonra J71-A-13; eksenel akışlı turbojet, her biri 45,4 kN', '2 × Allison J71-A-11, later J71-A-13, axial-flow turbojets, 45.4 kN each') },
    { k: K.speed, v: t('1.015 km/sa, yaklaşık 1.800 metrede', '1,015 km/h at about 1,800 m') },
    { k: K.guns, v: t('Radarla yönetilen kuyruk taretinde 2 × 20 mm M24 top; bölmede 6.800 kg’a kadar bomba', '2 × 20 mm M24 cannon in a radar-directed tail turret; up to 6,800 kg of bombs in the bay') },
    { k: K.crew, v: t('3', '3') },
    { k: K.size, v: t('22,1 m / 22,9 m', '22.1 m / 22.9 m') },
  ],
  sections: [
    {
      h: t('Gemiden karaya', 'From ship to shore'),
      p: [
        t(
          'Hava Kuvvetleri 1950’lerin başında pervaneli A-26 Invader’ın yerini alacak bir jet bombardıman uçağı arıyordu. En kısa yol hazır bir tasarımı almak gibi göründü: Donanmanın Skywarrior’ı istenen menzili tutturuyordu. Haziran 1952’de ilk beş uçak ısmarlandı. Uçak gemisine özgü parçaların çıkarılması ve gerisinin olduğu gibi kalması bekleniyordu.',
          'In the early 1950s the Air Force was looking for a jet bomber to replace the propeller-driven A-26 Invader. Taking over an existing design seemed the shortest way: the Navy’s Skywarrior had the range it wanted. The first five aircraft were ordered in June 1952. The parts needed only aboard ship were to come out and the rest was expected to stay as it was.',
        ),
        t(
          'Öyle olmadı. Hava Kuvvetleri uçağın alçaktan da uçmasını istedi ve değişikliklerin listesi uzadı. Kanat ve gövde baştan çizildi, iniş takımı yenilendi, J57 motorlarının yerini Allison J71 aldı. Skywarrior’da fırlatma koltuğu yoktu; B-66’da mürettebatın üçüne de verildi. İlk uçak 28 Haziran 1954’te havalandığında Skywarrior’dan geriye daha çok genel çizgileri kalmıştı.',
          'It did not work out that way. The Air Force also wanted to fly the aircraft at low level, and the list of changes grew. The wing and fuselage were drawn afresh, the landing gear was new, and Allison J71 engines took the place of the J57s. The Skywarrior’s crew had no ejection seats; in the B-66 all three had one. When the first aircraft flew on 28 June 1954, little more than the general outline of the Skywarrior was left.',
        ),
      ],
    },
    {
      h: t('Kuyrukta kimse yok', 'Nobody in the tail'),
      p: [
        t(
          'Mürettebatın üçü de öndeki basınçlı kabinde uçardı. Kuyruktaki iki 20 mm topun başında nişancı oturmuyordu: taret uzaktan yönetiliyor, topların üstündeki küçük radar arkadan yaklaşan uçağı izliyordu. Pilotun önündeki camlar yüksek ve genişti, bu yüzden kabin gövdenin üstünde belirgin bir kambur gibi durur.',
          'All three of the crew flew in the pressurised cabin at the front. Nobody sat behind the two 20 mm cannon in the tail: the turret was worked from a distance, and a small radar above the guns followed any aircraft closing in from behind. The windows in front of the pilot were tall and wide, which is why the cabin stands out like a hump on top of the fuselage.',
        ),
        t(
          'Burnun siyah kubbesinde K-5 bombalama radarı vardı. Hedef bulutun altında kalsa da, gece görünmese de radar ekranında seçilebiliyordu. Bombalar gövdenin ortasındaki uzun bölmede taşınır, motorlar kanadın altındaki iki naselde dururdu. Uçak en hızlı olduğu 1.800 metre dolayında 1.015 km/sa yapıyordu: onu kovalayacak ses altı avcılara yakın bir hız.',
          'The black dome of the nose held the K-5 bombing radar, so a target could be picked out on the scope even under cloud or in the dark. The bombs were carried in a long bay in the middle of the fuselage, and the engines hung in two pods under the wing. At about 1,800 m, where it was fastest, the aircraft reached 1,015 km/h, close to the speed of the subsonic fighters that would chase it.',
        ),
      ],
    },
    {
      h: t('Bomba yerine radar karıştırma', 'Jamming instead of bombs'),
      p: [
        t(
          'B-66B’ler 16 Mart 1956’da teslim edilmeye başladı, ama sipariş kısıldı ve üretim 72 uçakta kaldı; çoğu deneme işlerinde uçtu. Asıl kalabalık keşif sürümleriydi: fotoğraf çeken RB-66B, düşman radarlarını dinleyen RB-66C ve hava durumunu ölçen WB-66D. B-66B hiçbir savaşta bomba atmadı.',
          'Deliveries of the B-66B began on 16 March 1956, but the order was cut and production stopped at 72 aircraft, many of which flew in test programmes. The reconnaissance versions were far more numerous: the RB-66B took photographs, the RB-66C listened to enemy radars and the WB-66D measured the weather. The B-66B never dropped a bomb in war.',
        ),
        t(
          'On üç B-66B’ye sonradan karıştırma cihazları takıldı ve uçak EB-66B adını aldı. Vietnam’da silahsız EB-66’lar, F-105 akınlarını korumak için Kuzey Vietnam’ın radarlarını dinleyip karıştırdı. 2 Nisan 1972’de düşürülen Bat 21 çağrı adlı EB-66C’nin navigatörü on bir buçuk gün sonra kurtarıldı; bu, ABD Hava Kuvvetleri’nin en büyük kurtarma harekâtı oldu. Son uçaklar 1975’te emekliye ayrıldı.',
          'Thirteen B-66Bs were later fitted with jamming equipment and became EB-66Bs. Over Vietnam unarmed EB-66s listened to North Vietnamese radars and jammed them to protect the F-105 raids. The navigator of an EB-66C with the call sign Bat 21, shot down on 2 April 1972, was brought out after eleven and a half days in the largest rescue operation in US Air Force history. The last aircraft were retired in 1975.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda hızlı ve ağır bir jet bombardıman uçağıdır. Bölmesinde 6.800 kilograma kadar bomba taşır, B-57B’nin iki katı: on beş 1000 lb, yirmi dört 500 lb ya da yirmi sekiz 250 lb. Bomba koşusu başlayınca bölmenin iki uzun kapağı açılır, son bomba düşünce kapanır. Alçakta 1.015 km/sa yapar; ağır olduğu için geniş döner, yatarken kanadının üstündeki bozucular kalkar.',
      'In the game it is a fast, heavy jet bomber. It carries up to 6,800 kg of bombs in its bay, twice as much as the B-57B: fifteen 1,000 lb, twenty-four 500 lb or twenty-eight 250 lb bombs. When the bomb run begins the two long bay doors open, and they close after the last bomb falls. It reaches 1,015 km/h at low altitude; being heavy it turns wide, and the spoilers on its wing rise as it banks.',
    ),
    t(
      'Tek silahı kuyruktaki iki 20 mm M24’tür: taret nişancının hedefine döner ve arkadan yaklaşan avcıya ateş eder. Önden ve yandan gelene karşı savunmasızdır, o yüzden kol hâlinde ya da eskortla uçması iyidir. K-5 radarlı bombalama sistemi araştırılınca yatay bombardımandaki hatası beşte bir azalır.',
      'Its only guns are the two 20 mm M24s in the tail: the turret swings towards the gunner’s target and fires at a fighter closing from behind. Against attacks from ahead or from the side it has no defence, so it is best flown in formation or with an escort. Once the K-5 radar bombing system has been researched, its level-bombing error drops by a fifth.',
    ),
  ],
};
