// Mikoyan-Gurevich MiG-19S (Doğu Almanya): ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Belyakov ve Marmain, Gunston (en.wikipedia'dan), de.wikipedia (MiG-19; Jagdfliegergeschwader 3), airwar.ru, aerospaceweb.org.

import { K, t, type Article } from '../tur';

export const MIG19_DDR: Article = {
  id: 'mig19ddr',
  summary: t(
    'Sovyetler Birliği’nin düz uçuşta ses hızını aşan ilk avcısı; Doğu Almanya’da yalnız on iki tanesi uçtu.',
    'The first Soviet fighter to pass the speed of sound in level flight; only twelve of this version flew in East Germany.',
  ),
  lead: t(
    'MiG-19, Sovyetler Birliği’nin seri üretilen ilk ses üstü avcısıdır: yan yana iki ince motor, 55 derece geri çekik bir kanat ve üç ağır top. Doğu Almanya 1959’da on iki MiG-19S ile on iki radarlı MiG-19PM aldı. Hepsi Preschen’deki 3. avcı kanadında uçtu ve on yıl içinde yerini MiG-21’e bıraktı.',
    'The MiG-19 was the first supersonic fighter to be mass-produced in the Soviet Union: two slim engines side by side, a wing swept back 55 degrees and three heavy cannon. In 1959 East Germany received twelve MiG-19S fighters and twelve radar-equipped MiG-19PMs. They all flew with the 3rd fighter wing at Preschen and gave way to the MiG-21 within ten years.',
  ),
  facts: [
    { k: K.first, v: t('5 Ocak 1954 (SM-9/1)', '5 January 1954 (SM-9/1)') },
    { k: K.service, v: t('Doğu Almanya’da 1959–1969', '1959–1969 in East Germany') },
    { k: K.designer, v: t('Mikoyan-Gurevich tasarım bürosu', 'Mikoyan-Gurevich design bureau') },
    { k: K.maker, v: t('Gorki ve Novosibirsk’teki devlet fabrikaları', 'State factories at Gorky and Novosibirsk') },
    { k: K.built, v: t('Doğu Almanya’ya 12 MiG-19S (yanında 12 MiG-19PM)', '12 MiG-19S for East Germany (with 12 MiG-19PMs)') },
    { k: K.engine, v: t('2 × Tumanski RD-9B, eksenel akışlı turbojet; her biri 25,5 kN, art yakıcıyla 31,8 kN', '2 × Tumansky RD-9B axial-flow turbojets; 25.5 kN each, 31.8 kN with afterburner') },
    { k: K.speed, v: t('1.452 km/sa (yaklaşık Mach 1,35), 10.000 metrede', '1,452 km/h (about Mach 1.35) at 10,000 m') },
    { k: K.guns, v: t('3 × 30 mm NR-30 (ikisi kanat köklerinde, biri burnun sağ altında); iki 250 kg’lık bomba ya da iki dış tank, 8’li iki roket gondolu', '3 × 30 mm NR-30 (two in the wing roots, one low on the right of the nose); two 250 kg bombs or two drop tanks, two 8-round rocket pods') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('9,0 m / 12,5 m (burun borusu hariç)', '9.0 m / 12.5 m (without the nose probe)') },
  ],
  sections: [
    {
      h: t('Ses duvarının ötesine', 'Beyond the sound barrier'),
      p: [
        t(
          'MiG-15 ve MiG-17’nin tek ve iri motoru gövdeyi kalın yapıyordu. Mikoyan’ın bürosu yeni avcıda bunun yerine çapı küçük iki motoru yan yana koydu; kanadı da o güne kadarkilerden çok daha geriye, 55 dereceye çekti. İlk örnek 5 Ocak 1954’te uçtu ve ikinci uçuşunda ses hızını aştı. Üretim kararı yalnız altı hafta sonra, uçak daha doğru dürüst denenmeden verildi.',
          'The single large engine of the MiG-15 and MiG-17 made for a thick fuselage. For the new fighter Mikoyan’s bureau put two engines of small diameter side by side instead, and swept the wing back much further than before, to 55 degrees. The prototype flew on 5 January 1954 and passed the speed of sound on its second flight. The order to build it came only six weeks later, before it had been properly tested.',
        ),
        t(
          'Acelenin bedeli ağır oldu. Motorların ısısı arka gövdedeki yakıt depolarını kızdırıyor, bazı uçaklar havada patlıyordu; araya metal bir ısı kalkanı kondu. Yüksek hızda yatay kuyruğun dümenleri etkisiz kalıyordu. MiG-19S’de yatay kuyruğun tamamı dönecek biçimde yeniden yapıldı: addaki S bu “stabilizatör”den gelir. Aynı sürüm üç yeni 30 mm topu da getirdi.',
          'The haste had its price. Heat from the engines warmed the fuel tanks in the rear fuselage, and some aircraft exploded in the air until a metal heat shield was fitted in between. At high speed the elevators lost their effect, so on the MiG-19S the whole tailplane was made to move: the S in the name stands for this “stabiliser”. The same version brought the three new 30 mm cannon.',
        ),
      ],
    },
    {
      h: t('Preschen’deki “yaban domuzu”', 'The “warthog” of Preschen'),
      p: [
        t(
          'Doğu Almanya’ya gelen yirmi dört uçak, Sovyet hava kuvvetlerinin artık almak istemediği bir partidendi; onlar çoktan MiG-21’i bekliyordu. On iki MiG-19S Preschen’deki 3. avcı kanadının birinci filosuna verildi, radarlı ve füzeli MiG-19PM’ler ikinci filoya. Gövdesindeki çok sayıda hava kepçesinden ötürü uçağın adı havacıların dilinde “Warzenschwein”, yani siğilli yaban domuzu oldu.',
          'The twenty-four aircraft that came to East Germany were from a batch the Soviet air force no longer wanted, as it was already waiting for the MiG-21. The twelve MiG-19S went to the first squadron of the 3rd fighter wing at Preschen, and the MiG-19PMs, with radar and missiles, to the second. The many air scoops on its fuselage earned the aircraft the nickname “Warzenschwein”, the warthog, among airmen.',
        ),
        t(
          'Uçak çok bakım istiyordu: motor yangınları ve hidrolik arızaları yüzünden, pilot hatalarıyla birlikte, dokuz MiG-19 kaybedildi. İkisi 1968’de Magdeburg’daki dünya akrobasi şampiyonasının açılışı için kırmızı süslerle boyanmıştı ve provalarda düştü. Kalanlar 1969’da hizmetten çekildi. Uçağın öbür ucunda ise uzun bir ömür vardı: Çin aynı avcıyı J-6 adıyla binlerce yaptı ve onlarca yıl uçurdu.',
          'The aircraft needed a great deal of care: engine fires and hydraulic failures, together with pilot errors, cost nine MiG-19s. Two of them had been given red markings for the opening of the 1968 world aerobatic championship at Magdeburg and crashed during rehearsals. The rest were retired in 1969. Elsewhere the design had a long life: China built the same fighter by the thousand as the J-6 and flew it for decades.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda iki motorunun art yakıcısını birlikte yakar: çok hızlı tırmanır, çabuk hızlanır ve yüksekte 1.452 km/sa’e çıkar. Hafif olduğu için ses üstü jetlerin içinde iyi dönenlerdendir. Zayıf yanı yakıtıdır: art yakıcı depoyu çabuk bitirir, uzak görevde iki dış tank gerekir.',
      'In the game it lights the afterburners of both engines together: it climbs very fast, accelerates quickly and reaches 1,452 km/h high up. Being light, it is one of the better-turning supersonic jets. Its weak point is fuel: the afterburners drain the tanks quickly, and a distant mission needs the two drop tanks.',
    ),
    t(
      'Üç 30 mm NR-30’un mermisi yaklaşık 400 gramdır ve birkaç isabet bir avcıyı düşürmeye yeter; ama toplam 201 mermi yaklaşık beş saniyede biter. Radarı yalnız nişangâha uzaklık verir, uzaktaki hedefi aramaz. Güdümlü füze, flare ve chaff taşımaz. Kanat altına iki FAB-250 bombası ya da iki dış tank, yanlarına da sekizer güdümsüz roketlik iki gondol alır; yer hedefine alçaktan girip sığ dalışla vurur.',
      'The shells of its three 30 mm NR-30s weigh about 400 grams, and a few hits bring down a fighter; but its 201 rounds are gone in about five seconds. Its radar only gives the gunsight the range and does not search for distant targets. It carries no guided missiles, flares or chaff. Under the wings it takes two FAB-250 bombs or two drop tanks, plus two pods of eight unguided rockets each, and it attacks ground targets from low level in a shallow dive.',
    ),
  ],
};
