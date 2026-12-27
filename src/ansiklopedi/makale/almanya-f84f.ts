// Republic F-84F Thunderstreak (Batı Almanya): ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const F84F_DE: Article = {
  id: 'f84fde',
  summary: t(
    'Batı Almanya’nın yeni hava kuvvetlerinin ilk avcı-bombardıman jeti: 450 Thunderstreak.',
    'The first fighter-bomber jet of West Germany’s new air force: 450 Thunderstreaks.',
  ),
  lead: t(
    'Batı Almanya 1950’lerin ortasında hava kuvvetlerini yeniden kurarken avcı-bombardıman uçağı olarak Amerikan F-84F Thunderstreak’ini aldı. 450 F-84F ve 108 keşif uçağı RF-84F uçurdu; Büchel’den Husum’a kadar altı avcı-bombardıman kanadı bu uçakla görev yaptı. 1966’da son Thunderstreak’ler de yerini Starfighter’a bıraktı.',
    'When West Germany rebuilt its air force in the mid-1950s, it chose the American F-84F Thunderstreak as its fighter-bomber. It flew 450 F-84Fs and 108 RF-84F reconnaissance aircraft, and six fighter-bomber wings, from Büchel to Husum, served with the type. In 1966 the last Thunderstreaks gave way to the Starfighter.',
  ),
  facts: [
    { k: K.first, v: t('3 Haziran 1950 (YF-96A); ilk üretim uçağı 22 Kasım 1952', '3 June 1950 (YF-96A); first production aircraft 22 November 1952') },
    { k: K.service, v: t('Batı Almanya’da 1957–1966', '1957–1966 in West Germany') },
    { k: K.designer, v: t('Alexander Kartveli’nin ekibi (Republic)', 'Alexander Kartveli’s team (Republic)') },
    { k: K.maker, v: t('Republic Aviation; ayrıca General Motors', 'Republic Aviation; also General Motors') },
    { k: K.built, v: t('2.711 (450’si Batı Almanya’ya)', '2,711 (450 of them for West Germany)') },
    { k: K.engine, v: t('Wright J65-W-3 (lisanslı Armstrong Siddeley Sapphire), eksenel akışlı turbojet, 32,1 kN', 'Wright J65-W-3 (licence-built Armstrong Siddeley Sapphire) axial-flow turbojet, 32.1 kN') },
    { k: K.speed, v: t('Yaklaşık 1.120 km/sa, deniz seviyesinde', 'About 1,120 km/h at sea level') },
    {
      k: K.guns,
      v: t(
        '6 × 12,7 mm M3 Browning (dördü burnun üstünde, ikisi kanat köklerinde); radar telemetreli nişangâh; 2.700 kg’a kadar bomba',
        '6 × .50 in M3 Browning (four in the upper nose, two in the wing roots); radar-ranging gunsight; up to 6,000 lb of bombs',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('10,2 m / 13,2 m', '10.2 m / 13.2 m') },
  ],
  sections: [
    {
      h: t('Yeniden kurulan hava kuvvetleri', 'An air force rebuilt'),
      p: [
        t(
          'İlk F-84F’ler 1957 yazında Büchel’e, pilotları yetiştiren silah okuluna geldi. Ardından Nörvenich, Lechfeld, Memmingen, Husum ve Hopsten’deki avcı-bombardıman kanatları kuruldu. Uçaklar çıplak metaldi; gövdede ve kanatlarda siyah-beyaz haç, kuyrukta siyah-kırmızı-altın bayrak vardı.',
          'The first F-84Fs reached Büchel in the summer of 1957, at the weapons school that trained the pilots. Fighter-bomber wings followed at Nörvenich, Lechfeld, Memmingen, Husum and Hopsten. The aircraft were bare metal, with a black-and-white cross on the fuselage and wings and the black, red and gold flag on the fin.',
        ),
        t(
          'Pilotlar Thunderstreak’e saygıyla yaklaşırdı. Motoru ağırlığına göre zayıftı: tam yükle uzun bir pist istiyor, sert çekişte kolayca tutunma kaybediyordu. 1966 baharına kadar 170 Alman F-84F’si onarılamayacak hasarla kayıttan düşüldü.',
          'Pilots treated the Thunderstreak with respect. Its engine was weak for its weight: fully loaded it needed a long runway, and it stalled easily when pulled up hard. By the spring of 1966, 170 German F-84Fs had been written off.',
        ),
      ],
    },
    {
      h: t('Berlin’e inen iki uçak', 'The two that landed in Berlin'),
      p: [
        t(
          '14 Eylül 1961’de, Berlin Duvarı’nın yapımının üstünden bir ay geçmişken, 32. avcı-bombardıman kanadının iki F-84F’si bir tatbikatta yolunu kaybedip Doğu Almanya’nın içlerine girdi. Kalın bulutlara saklanarak peşlerindeki çok sayıda Sovyet avcısından kurtuldular ve Batı Berlin’deki Tegel Havaalanı’na indiler. İki uçak bir daha geri uçmadı: Tegel’de toprağa gömüldü ve 1970’lerde rastlantıyla yeniden bulundu.',
          'On 14 September 1961, a month after the Berlin Wall went up, two F-84Fs of the 32nd fighter-bomber wing lost their way during an exercise and strayed deep into East Germany. Hiding in thick cloud, they shook off the many Soviet fighters chasing them and landed at Tegel Airport in West Berlin. The two aircraft never flew back: they were buried at Tegel and found again by chance in the 1970s.',
        ),
        t(
          'F-84F’ler 1960’ların ortasında yerini F-104G Starfighter’a bıraktı ve yabancı hava kuvvetlerine devredildi. Eski Alman uçaklarından biri bugün Yunanistan’daki hava kuvvetleri müzesinde duruyor.',
          'In the mid-1960s the F-84Fs made way for the F-104G Starfighter and were passed on to foreign air forces. One of the former German aircraft now stands in the air force museum in Greece.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Almanya’nın ağır avcı-bombardıman jetidir. Motoru, silahları ve uçuşu ABD’nin F-84F’siyle aynıdır: alçakta ve dalışta çok hızlıdır, ama ağır olduğu için geniş döner ve uzun kalkar. Altı 12,7 mm makinelisi ve radar telemetreli nişangâhı vardır; dört 1.000 lb’lik bomba ya da iki dış tank taşır.',
      'In the game it is Germany’s heavy fighter-bomber jet. Its engine, guns and flight are those of the American F-84F: very fast down low and in a dive, but its weight means wide turns and a long take-off run. It has six .50 in guns and a radar-ranging gunsight, and carries four 1,000 lb bombs or two drop tanks.',
    ),
  ],
};
