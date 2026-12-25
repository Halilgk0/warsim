// Douglas A-4B Skyhawk: ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const A4B: Article = {
  id: 'a4b',
  summary: t(
    'Ed Heinemann’ın küçük, hafif ve ucuz uçak gemisi taarruz jeti; havada yakıt alan ilk Skyhawk sürümü.',
    'Ed Heinemann’s small, light and cheap carrier attack jet; the first Skyhawk version that could refuel in the air.',
  ),
  lead: t(
    'Douglas A-4 Skyhawk, ABD Donanması’nın pervaneli Skyraider’ın yerine istediği uçak gemisi taarruz jetidir. Tasarımcısı Ed Heinemann onu Donanma’nın verdiği ağırlık sınırının yaklaşık yarısında tuttu. İkinci üretim sürümü olan A4D-2, 1962’de A-4B adını aldı: gövdesi güçlendirilmişti, burnunun sağındaki uzun boruyla havada yakıt alabiliyordu. Hem ABD hem Arjantin uçak ve gemi savaşlarında onu kullandı.',
    'The Douglas A-4 Skyhawk is the carrier attack jet the US Navy wanted in place of the propeller-driven Skyraider. Its designer, Ed Heinemann, kept it to about half the weight the Navy had allowed. The second production version, the A4D-2, was renamed A-4B in 1962: it had a stronger airframe and could take on fuel in the air through the long probe on the right side of its nose. Both the United States and Argentina took it to war.',
  ),
  facts: [
    { k: K.first, v: t('22 Haziran 1954 (XA4D-1); A4D-2 26 Mart 1956', '22 June 1954 (XA4D-1); the A4D-2 on 26 March 1956') },
    { k: K.service, v: t('1956; A4D-2 1957', '1956; the A4D-2 in 1957') },
    { k: K.designer, v: t('Ed Heinemann (Douglas)', 'Ed Heinemann (Douglas)') },
    { k: K.maker, v: t('Douglas Aircraft', 'Douglas Aircraft') },
    { k: K.built, v: t('542 (A-4B); bütün sürümler 2.960', '542 (A-4B); 2,960 of all variants') },
    { k: K.engine, v: t('Wright J65-W-16A (lisanslı Armstrong Siddeley Sapphire), eksenel akışlı turbojet, 34,3 kN', 'Wright J65-W-16A (licence-built Armstrong Siddeley Sapphire) axial-flow turbojet, 34.3 kN') },
    { k: K.speed, v: t('Yaklaşık 1.070 km/sa, deniz seviyesinde', 'About 1,070 km/h at sea level') },
    {
      k: K.guns,
      v: t(
        'Kanat köklerinde 2 × 20 mm Mk 12 topu, namlu başına 100 mermi; gövde ve kanat altında yaklaşık 2.270 kg’a kadar bomba, ayrıca füze ve yakıt tankı',
        '2 × 20 mm Mk 12 cannon in the wing roots with 100 rounds each; up to about 5,000 lb of bombs under the fuselage and wings, or missiles and fuel tanks',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('8,4 m / 12,0 m', '8.4 m / 12.0 m') },
  ],
  sections: [
    {
      h: t('Her kilosu hesaplanmış', 'Every pound counted'),
      p: [
        t(
          'Sözleşme 12 Haziran 1952’de imzalandı, prototip iki yıl sonra, 22 Haziran 1954’te uçtu. 15 Ekim 1955’te bir Skyhawk saatte 695 mile (yaklaşık 1.119 km) ulaşarak bir dünya hız rekoru kırdı. Küçüklüğü ve çevikliği ona “Scooter” ve “Heinemann’ın Hot-Rod’u” gibi adlar kazandırdı.',
          'The contract was signed on 12 June 1952, and the prototype flew two years later, on 22 June 1954. On 15 October 1955 a Skyhawk reached 695 mph (about 1,119 km/h) and set a world speed record. Its small size and nimbleness earned it nicknames such as “Scooter” and “Heinemann’s Hot-Rod”.',
        ),
        t(
          'Hafiflik basitlikten geliyordu. Üçgen kanat o kadar kısaydı ki uçak gemisinde katlanması gerekmedi; yalnız bu, yaklaşık 90 kg kazandırdı. Hücum kenarındaki slatların motoru yoktu, yavaş uçuşta kendi ağırlıkları ve hava basıncıyla iniyorlardı. Ana takımda kanadın içine yalnız teker giriyor, bacak kanat altındaki bir kaportada kalıyordu; böylece kanadın ana kirişi kesilmedi. Motoru değiştirmek için arka gövde bütünüyle sökülüyordu.',
          'The lightness came from simplicity. The delta wing was so short that it did not have to fold aboard ship, which alone saved about 200 lb. The slats on the leading edge had no motors: in slow flight they dropped under their own weight and air pressure. Only the wheel of the main landing gear went into the wing, while the leg lay in a fairing beneath it, so the main spar did not have to be cut. To change the engine, the whole rear fuselage was taken off.',
        ),
      ],
    },
    {
      h: t('Yakıt alan ve veren uçak', 'Taking fuel and giving it'),
      p: [
        t(
          'A4D-2’nin en önemli yeniliği havada yakıt ikmaliydi. Uçak burnundaki boruyla yakıt alıyor, gövde altına asılan bir ikmal podu ile de başka bir uçağa yakıt verebiliyordu. Böylece uçak gemisindeki birkaç Skyhawk ötekilere tankerlik yapıyor, ayrı bir tanker uçağı gerekmiyordu. Bu sürümde dümen de hidrolikle çalışıyordu; tek saçtan yapılmış, kaburgaları dışarıda kalan dümen Skyhawk’ın tanınan bir işareti oldu.',
          'The most important novelty of the A4D-2 was refuelling in the air. It took on fuel through the probe on its nose, and with a refuelling pod under the fuselage it could also pass fuel to another aircraft. A few of a carrier’s Skyhawks could therefore act as tankers for the others, and no separate tanker was needed. The rudder of this version was hydraulically powered as well; made of a single skin with its ribs on the outside, it became one of the Skyhawk’s trademarks.',
        ),
        t(
          'Skyhawk, Vietnam Savaşı’nda ABD Donanması’nın başlıca hafif taarruz uçağıydı. 1960’larda A-4B filoları denizaltı avlayan uçak gemilerinde avcı görevi de yaptı. Radarları yoktu: gemilerin ve erken uyarı uçaklarının yönlendirmesiyle yaklaşan uçağı buluyor, kimliğini gözle belirliyorlardı.',
          'The Skyhawk was the US Navy’s main light attack aircraft in the Vietnam War. In the 1960s A-4B squadrons also served as fighters aboard the carriers that hunted submarines. They had no radar: guided by ships and early-warning aircraft, they found an approaching aircraft and identified it by eye.',
        ),
      ],
    },
    {
      h: t('Falkland’da', 'Over the Falklands'),
      p: [
        t(
          'Arjantin 1966 ve 1970’te toplam 50 A-4B aldı. 1982’deki Falkland Savaşı’na 48 Arjantin Skyhawk’ı katıldı, bunların 26’sı A-4B’ydi. Güdümsüz bombalarla ve alçaktan saldırarak destroyer HMS Coventry’yi batırdılar, başka gemilere de ağır hasar verdiler. Bedeli yüksekti: 10’u A-4B olmak üzere 22 Skyhawk kaybedildi.',
          'Argentina received a total of 50 A-4Bs in 1966 and 1970. In the Falklands War of 1982, 48 Argentine Skyhawks took part, 26 of them A-4Bs. Attacking at low level with unguided bombs, they sank the destroyer HMS Coventry and badly damaged other ships. The price was high: 22 Skyhawks were lost, 10 of them A-4Bs.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ABD’nin küçük ve hafif taarruz jetidir: ses hızının hemen altında uçar ve çok çabuk yuvarlanır. Kanat köklerindeki iki 20 mm topun her birinde yalnız 100 mermi vardır; asıl silahı bombadır. Üç 1.000 lb’lik ya da dört 500 lb’lik bomba, ya da iki 1.000 lb’lik bombayla birlikte büyük bir yakıt tankı taşır. Isı güdümlü iki AIM-9B Sidewinder füzesiyle devriye, önleme ve eskort görevine de çıkar. Art yakıcısı yoktur. Yerde, yavaş uçuşta ve sert dönüşte kanadının hücum kenarındaki slatlar aşağı iner; hız frenleri arka gövdenin iki yanından açılır.',
      'In the game it is the United States’ small, light attack jet: it flies just below the speed of sound and rolls very quickly. Each of the two 20 mm cannon in the wing roots has only 100 rounds, and bombs are its main weapon. It carries three 1,000 lb bombs, four 500 lb bombs, or two 1,000 lb bombs together with a large fuel tank. With two heat-seeking AIM-9B Sidewinder missiles it also flies patrol, interception and escort missions. It has no afterburner. On the ground, in slow flight and in hard turns the slats on the leading edge of the wing drop, and the speed brakes open on both sides of the rear fuselage.',
    ),
  ],
};
