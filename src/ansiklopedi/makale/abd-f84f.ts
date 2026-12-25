// Republic F-84F Thunderstreak: ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const F84F: Article = {
  id: 'f84f',
  summary: t(
    'Thunderjet’in ok kanatlı, J65 motorlu halefi; 1950’lerde NATO’nun avcı-bombardıman uçağı.',
    'The swept-wing, J65-powered successor to the Thunderjet; NATO’s fighter-bomber of the 1950s.',
  ),
  lead: t(
    'Republic F-84F Thunderstreak, düz kanatlı Thunderjet’in ok kanatla ve daha güçlü bir motorla yeniden tasarlanmış hâlidir. Uzun ve sıkıntılı bir geliştirmenin ardından 1954’te hizmete girdi: ağır yük taşıyan, alçakta çok hızlı bir avcı-bombardıman uçağıydı. Yapılan 2.711 uçağın 1.301’i NATO ülkelerine gitti; Türk Hava Kuvvetleri de onu uçurdu.',
    'The Republic F-84F Thunderstreak is the straight-winged Thunderjet redesigned with a swept wing and a more powerful engine. After a long and troubled development it entered service in 1954 as a fighter-bomber that carried a heavy load and was very fast down low. Of the 2,711 built, 1,301 went to NATO countries; the Turkish Air Force flew it too.',
  ),
  facts: [
    { k: K.first, v: t('3 Haziran 1950 (YF-96A); ilk üretim uçağı 22 Kasım 1952', '3 June 1950 (YF-96A); first production aircraft 22 November 1952') },
    { k: K.service, v: t('1954', '1954') },
    { k: K.designer, v: t('Alexander Kartveli’nin ekibi (Republic)', 'Alexander Kartveli’s team (Republic)') },
    { k: K.maker, v: t('Republic Aviation; ayrıca General Motors', 'Republic Aviation; also General Motors') },
    { k: K.built, v: t('2.711', '2,711') },
    { k: K.engine, v: t('Wright J65-W-3 (lisanslı Armstrong Siddeley Sapphire), eksenel akışlı turbojet, 32,1 kN', 'Wright J65-W-3 (licence-built Armstrong Siddeley Sapphire) axial-flow turbojet, 32.1 kN') },
    { k: K.speed, v: t('Yaklaşık 1.120 km/sa, deniz seviyesinde', 'About 1,120 km/h at sea level') },
    {
      k: K.guns,
      v: t(
        '6 × 12,7 mm M3 Browning (dördü burnun üstünde, ikisi kanat köklerinde); radar telemetreli nişangâh; 2.700 kg’a kadar bomba ve roket',
        '6 × .50 in M3 Browning (four in the upper nose, two in the wing roots); radar-ranging gunsight; up to 6,000 lb of bombs and rockets',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('10,2 m / 13,2 m', '10.2 m / 13.2 m') },
  ],
  sections: [
    {
      h: t('Basit bir yükseltme olacaktı', 'It was meant to be a simple upgrade'),
      p: [
        t(
          'Republic 1948’de F-86 Sabre’ye yetişmek için F-84’e ok kanat ve ok kuyruk takmaya başladı. İlk prototip 3 Haziran 1950’de uçtu, ama kazanç azdı. Bunun üzerine İngiliz Sapphire motoru ABD’de J65 adıyla lisansla üretildi; motor sığsın diye gövde yükseltildi, hava girişi oval oldu. Kalıpların yarısından fazlası Thunderjet’ten kalacaktı, gerçekte ancak yüzde 15’i kullanılabildi: ortaya neredeyse yepyeni bir uçak çıkmıştı.',
          'In 1948 Republic began fitting the F-84 with a swept wing and tail to keep up with the F-86 Sabre. The first prototype flew on 3 June 1950, but the gain was small. So the British Sapphire engine was built under licence in the United States as the J65, and to make room for it the fuselage was made taller and the air intake became oval. More than half of the Thunderjet’s tooling was supposed to be reused; in the end only 15 per cent could be, and the result was almost a new aircraft.',
        ),
        t(
          'Sabit yatay kuyruklu ve irtifa dümenli ilk 275 uçak sert dönüşte burnunu kendiliğinden kaldırıyor, kötü dönüyordu. Sonraki uçaklarda yatay kuyruk hidrolikle bütün olarak hareket etti, bir kısmının kanadına da spoyler eklendi. J65 yoğun yağmurda ve karda sönebiliyordu; 1955’in başında bütün filo bir süre yere indirildi.',
          'The first 275 aircraft, with a fixed tailplane and elevators, pitched up in hard turns and turned poorly. Later ones had a one-piece, hydraulically powered tailplane, and some were given wing spoilers. The J65 could flame out in heavy rain or snow, and early in 1955 the whole fleet was grounded for a time.',
        ),
      ],
    },
    {
      h: t('NATO’nun avcı-bombardımanı', 'NATO’s fighter-bomber'),
      p: [
        t(
          'Bir F-84F 9 Mart 1955’te Los Angeles’tan New York’a 3 saat 44 dakika 53 saniyede uçarak rekor kırdı. ABD Hava Kuvvetleri’nin gösteri takımı Thunderbirds de bir süre bu uçakla uçtu. Ön hat birliklerinden 1958’e kadar çekildi, 1961’deki Berlin Krizi’nde yeniden göreve çağrıldı; Hava Ulusal Muhafızları onu 1970’lerin başına kadar kullandı.',
          'On 9 March 1955 an F-84F set a record by flying from Los Angeles to New York in 3 hours 44 minutes 53 seconds. The US Air Force display team, the Thunderbirds, also flew it for a while. It had left front-line units by 1958, was recalled in the Berlin Crisis of 1961, and served with the Air National Guard until the early 1970s.',
        ),
        t(
          'Avrupa’da Batı Almanya, Fransa, Belçika, İtalya, Hollanda, Yunanistan ve Türkiye onu yıllarca uçurdu. 1956’daki Süveyş Krizi’nde Fransız F-84F’leri Luksor’daki Mısır Il-28’lerini yerde yok etti. 16 Ağustos 1962’de iki Türk F-84F’si, yanlışlıkla Türk hava sahasına giren iki Irak Il-28’ini düşürdü.',
          'In Europe, West Germany, France, Belgium, Italy, the Netherlands, Greece and Turkey flew it for years. In the Suez Crisis of 1956 French F-84Fs destroyed Egyptian Il-28s on the ground at Luxor. On 16 August 1962 two Turkish F-84Fs shot down two Iraqi Il-28s that had crossed into Turkish airspace by mistake.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ağır hattın jet avcı-bombardıman uçağıdır: alçakta ve dalışta çok hızlıdır, ama ağır olduğu için geniş döner ve uzun kalkar. Altı 12,7 mm makinelisi ve radar telemetreli nişangâhı vardır; dört 1.000 lb’lik bomba ya da iki dış tankla birlikte sekiz HVAR roketi taşıyabilir.',
      'In the game it is the heavy line’s jet fighter-bomber: very fast down low and in a dive, but its weight means wide turns and a long take-off run. It has six .50 in guns and a radar-ranging gunsight, and can carry four 1,000 lb bombs, or eight HVAR rockets together with two drop tanks.',
    ),
  ],
};
