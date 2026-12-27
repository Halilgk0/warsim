// Canadair CL-13B Sabre Mk.6 (Batı Almanya): ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const CL13: Article = {
  id: 'cl13',
  summary: t(
    'Kanada’da güçlü Orenda motoruyla yapılan Sabre: Batı Almanya’nın ilk av jetlerinden ve Sabre’ların en iyilerinden.',
    'The Sabre built in Canada with the powerful Orenda engine: one of West Germany’s first jet fighters and among the best Sabres of all.',
  ),
  lead: t(
    'Canadair CL-13B Sabre Mk.6, F-86 Sabre’ın Montreal’de lisansla üretilen son sürümüdür. Kanada yapımı Orenda 14 motoru Amerikan Sabre’larınınkinden belirgin biçimde güçlüydü, hücum kenarındaki slatlar da yavaş uçarken kanadı havada tutuyordu; çoğu zaman üretilmiş en iyi Sabre sayılır. Batı Almanya 225 tane aldı ve yeni kurduğu avcı kanatlarını bu uçakla donattı.',
    'The Canadair CL-13B Sabre Mk.6 was the last version of the F-86 Sabre built under licence in Montreal. Its Canadian-made Orenda 14 engine was markedly more powerful than those of the American Sabres, and slats on the leading edge kept the wing flying at low speed; it is often considered the best production Sabre ever built. West Germany bought 225 and equipped its newly formed fighter wings with them.',
  ),
  facts: [
    { k: K.first, v: t('1 Ekim 1947 (F-86 prototipi); ilk Mk.6 2 Kasım 1954’te tamamlandı', '1 October 1947 (F-86 prototype); the first Mk.6 was completed on 2 November 1954') },
    { k: K.service, v: t('Batı Almanya’da 1959', '1959 in West Germany') },
    { k: K.designer, v: t('North American Aviation; Kanada’ya uyarlayan Canadair', 'North American Aviation; adapted by Canadair') },
    { k: K.maker, v: t('Canadair, Montreal', 'Canadair, Montreal') },
    { k: K.built, v: t('655 (225’i Batı Almanya için)', '655 (225 of them for West Germany)') },
    { k: K.engine, v: t('Avro Canada Orenda 14, eksenel akışlı turbojet, 32,4 kN', 'Avro Canada Orenda 14 axial-flow turbojet, 32.4 kN') },
    { k: K.speed, v: t('Yaklaşık 1.120 km/sa, deniz seviyesinde', 'About 1,120 km/h at sea level') },
    {
      k: K.guns,
      v: t(
        '6 × 12,7 mm M3 Browning; radar telemetreli nişangâh; 2 × AIM-9B Sidewinder, bomba ya da iki dış tank',
        '6 × .50 in M3 Browning; radar-ranging gunsight; 2 × AIM-9B Sidewinder, bombs or two drop tanks',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('11,3 m / 11,4 m', '11.3 m / 11.4 m') },
  ],
  sections: [
    {
      h: t('Kanada motorlu Sabre', 'A Sabre with a Canadian engine'),
      p: [
        t(
          'Kanada 1948’de hava kuvvetlerini F-86 Sabre’la donatmaya ve uçağı Montreal’deki Canadair fabrikasında kendisi yapmaya karar verdi. 1950’den 1958’e kadar altı sürümde 1.815 Sabre üretildi. İlk sürümler Amerikan uçaklarının neredeyse aynısıydı; Mk.5’te Kanada’nın kendi motoru Orenda geldi ve uçak önceki sürümlerden daha hızlı tırmandı, daha yükseğe çıktı.',
          'In 1948 Canada decided to equip its air force with the F-86 Sabre and to build the aircraft itself, at the Canadair factory in Montreal. Between 1950 and 1958 1,815 Sabres were made in six versions. The first ones were almost identical to the American aircraft; the Mk.5 brought Canada’s own Orenda engine, and with it a faster climb and a higher ceiling than the versions before it.',
        ),
        t(
          'Mk.5’in kanadında slatlar yoktu: uçak hızlıyken daha iyi dönüyordu, ama hızlı iniyor ve yavaşken zor kumanda ediliyordu. Mk.6’da slatlar geri geldi, motorun yerini de iki kademeli türbini olan ve yaklaşık 3.300 kg iten yeni bir Orenda aldı. Sonuç hem hızlı tırmanan hem yavaşken uysal bir avcıydı. Kanat altına iki Sidewinder füzesi de takılabiliyordu.',
          'The Mk.5’s wing had no slats: it turned better at speed, but it landed fast and was hard to handle when slow. The Mk.6 brought the slats back and received a new Orenda with a two-stage turbine that pushed with about 3,300 kg. The result was a fighter that climbed fast yet was docile at low speed. It could also carry two Sidewinder missiles under the wings.',
        ),
      ],
    },
    {
      h: t('Batı Almanya’nın avcısı', 'West Germany’s fighter'),
      p: [
        t(
          'Batı Almanya önce Kanada’nın kullandığı 75 Sabre Mk.5’i, ardından 225 yeni Mk.6’yı aldı. Mk.6’lar 1959’dan başlayarak 71., 72. ve 73. avcı kanatlarında uçtu. 1959 Haziran’ında kurulan 71. kanadın ilk komutanı, tarihte en çok uçak düşüren pilot olan Erich Hartmann’dı; kanat 1961’de “Richthofen” adını aldı.',
          'West Germany first received 75 Sabre Mk.5s that Canada had used, then 225 new Mk.6s. From 1959 the Mk.6 flew with the 71st, 72nd and 73rd fighter wings. The first commander of the 71st, formed in June 1959, was Erich Hartmann, the highest-scoring fighter pilot in history; in 1961 the wing was given the name “Richthofen”.',
        ),
        t(
          '1960’ların ortasında yerini daha yeni jetlere bıraktı. Almanya 1966’nın başında 90 Mk.6’yı İran’a sattı; uçaklar kısa sürede Pakistan’a geçti ve orada başlıca gündüz avcısı oldu, son örnekleri 1980’e kadar uçtu. Almanya’da eğitimde kullanılan son Mk.6 ise 1983’te emekliye ayrıldı.',
          'In the mid-1960s it gave way to newer jets. At the beginning of 1966 Germany sold 90 Mk.6s to Iran; they soon passed to Pakistan, where they became the main day fighter, and the last of them flew until 1980. In Germany the last Mk.6, used for training, was retired in 1983.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ok kanatlı bir jet avcısıdır: ses hızının hemen altında uçar, güçlü motoru sayesinde Amerikan F-86F’inden belirgin hızlı tırmanır ve sıkı döner. Yerde, yavaş uçuşta ve sert dönüşte kanadının hücum kenarındaki slatlar öne ve aşağı açılır. Burnunun iki yanında altı 12,7 mm makineli tüfeği, tüfek başına 267 mermisi vardır; radar telemetreli nişangâhı uzaktan daha isabetli attırır.',
      'In the game it is a swept-wing jet fighter: it flies just below the speed of sound, and its powerful engine makes it climb much faster than the American F-86F while still turning tightly. On the ground, in slow flight and in hard turns the slats on the leading edge of its wing slide forward and down. It has six .50 in machine guns in the sides of the nose with 267 rounds each, and its radar-ranging gunsight makes them more accurate at long range.',
    ),
    t(
      'AIM-9B araştırılınca kanat altında iki Sidewinder taşır. Isı güdümlü füze yalnız sıcak egzozu görür: pilot hedefin arkasına yerleşir, başlığın hedefi gördüğünü bildiren tonu bekler ve yumuşak uçarken ateşler; yakındakiyle topla dövüşülür. Füzelerin yanında ya da onların yerine iki dış tank, taarruzda iki 1.000 lb ve iki 500 lb bomba takılır. Art yakıcısı, flare ve chaff kutusu yoktur.',
      'Once the AIM-9B has been researched it carries two Sidewinders under the wings. The heat-seeking missile sees only the hot exhaust: the pilot settles behind the target, waits for the tone that says the seeker has it, and fires in gentle flight; a target that is close is fought with the guns. Two drop tanks go with the missiles or in place of them, and for ground attack it takes two 1,000 lb and two 500 lb bombs. It has no afterburner and no flare or chaff dispensers.',
    ),
  ],
};
