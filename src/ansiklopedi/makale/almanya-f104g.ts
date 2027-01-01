// Lockheed F-104G Starfighter (Batı Almanya): ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Loftin (NASA SP-468), de.wikipedia (Lockheed F-104; Starfighter-Affäre), en.wikipedia, aerospaceweb.org, 916-starfighter.de.

import { K, t, type Article } from '../tur';

export const F104G: Article = {
  id: 'f104g',
  summary: t(
    'Starfighter’ın Almanya için güçlendirilen sürümü: Mach 2’ye çıkan avcı, avcı-bombardıman ve keşif uçağı.',
    'The Starfighter strengthened for Germany: a Mach 2 fighter, fighter-bomber and reconnaissance aircraft in one.',
  ),
  lead: t(
    'F-104G, Lockheed’in Starfighter’ı Batı Almanya’nın isteği üzerine baştan güçlendirdiği sürümdür; adındaki G, Almanya’nın İngilizcesi olan Germany’den gelir. Gövdesi ve kanadı sağlamlaştırıldı, kuyruğu büyütüldü, burnuna hem havadaki hedefi hem yeri gösteren bir radar kondu. Alman silahlı kuvvetleri 1960’tan 1991’e kadar bütün sürümlerinden 916 Starfighter uçurdu ve bu uçak ülkenin en çok konuşulan jeti oldu.',
    'The F-104G is the Starfighter that Lockheed strengthened throughout at West Germany’s request; the G stands for Germany. The fuselage and wing were made sturdier, the fin was enlarged, and the nose received a radar that could show both targets in the air and the ground below. The German armed forces flew 916 Starfighters of all versions from 1960 to 1991, and no other jet has been so much talked about in the country.',
  ),
  facts: [
    { k: K.first, v: t('4 Mart 1954 (XF-104)', '4 March 1954 (XF-104)') },
    { k: K.service, v: t('Batı Almanya’da 1960–1991', '1960–1991 in West Germany') },
    { k: K.designer, v: t('Lockheed (Clarence “Kelly” Johnson’ın ekibi)', 'Lockheed (Clarence “Kelly” Johnson’s team)') },
    { k: K.maker, v: t('Lockheed; Almanya, Hollanda, Belçika ve İtalya’da lisansla', 'Lockheed; under licence in Germany, the Netherlands, Belgium and Italy') },
    { k: K.built, v: t('Almanya’ya 586 F-104G (bütün sürümlerle 916)', '586 F-104Gs for Germany (916 of all versions)') },
    { k: K.engine, v: t('General Electric J79-GE-11A, eksenel akışlı turbojet; 44,5 kN, art yakıcıyla 69,4 kN', 'General Electric J79-GE-11A axial-flow turbojet; 44.5 kN, 69.4 kN with afterburner') },
    { k: K.speed, v: t('2.125 km/sa (Mach 2), yaklaşık 10.700 metrede', '2,125 km/h (Mach 2) at about 10,700 m') },
    {
      k: K.guns,
      v: t(
        'Burnun solunda 725 mermili, altı namlulu 20 mm M61 Vulcan; dört AIM-9B Sidewinder; bombalar ve yakıt tankları',
        'A six-barrel 20 mm M61 Vulcan with 725 rounds in the left side of the nose; four AIM-9B Sidewinders; bombs and fuel tanks',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('6,7 m / 16,7 m', '6.7 m / 16.7 m') },
  ],
  sections: [
    {
      h: t('Bir uçaktan üç iş', 'Three jobs for one aircraft'),
      p: [
        t(
          'Batı Almanya 1957’de ses üstü bir önleyici aramaya başladığında önünde Starfighter, Grumman F11F Tiger, Fransız Mirage III ve henüz kâğıt üstünde olan bir İngiliz tasarımı vardı. Walter Krupinski uçakları tek tek denedi ve Starfighter’ı önerdi; meclisin savunma komisyonu 6 Kasım 1958’de alımı oybirliğiyle onayladı. Ama Almanya tek bir uçaktan avcılık, bombardıman ve keşif işlerinin üçünü de istiyordu. Hafif bir gündüz avcısı olarak doğan Starfighter bunun için baştan elden geçirildi.',
          'When West Germany began looking for a supersonic interceptor in 1957, it had the Starfighter, the Grumman F11F Tiger, the French Mirage III and a British design still on paper to choose from. Walter Krupinski flew the aircraft one after another and recommended the Starfighter; parliament’s defence committee approved the purchase unanimously on 6 November 1958. But Germany wanted a fighter, a bomber and a reconnaissance aircraft in one, and the Starfighter, born as a light day fighter, had to be reworked for it.',
        ),
        t(
          'Üretim o güne kadarki en büyük ortak Avrupa sanayi işlerinden biriydi. Uçağın parçaları Almanya, Hollanda, Belçika ve İtalya’daki fabrikalarda yapılıyor, 140.000’den fazla çalışan Koblenz’deki bir merkezden yönetiliyordu. Parçalar o kadar ölçülü yapılıyordu ki 1962’deki sel Hamburg’daki fabrikayı durdurduğunda başka fabrikaların parçaları sorunsuz yerine oturdu.',
          'Building it was one of the largest joint industrial efforts Europe had seen. Parts were made in factories in Germany, the Netherlands, Belgium and Italy, and an office in Koblenz coordinated more than 140,000 workers. The parts were made so accurately that when the flood of 1962 stopped the factory in Hamburg, those of other factories fitted without trouble.',
        ),
      ],
    },
    {
      h: t('Zor bir uçak', 'A demanding aircraft'),
      p: [
        t(
          'Kısacık kanadı Starfighter’ı çok hızlı, ama yavaş uçuşta affetmez yapıyordu. Yaklaşık 400 km/sa’te yerden kesilir, inişte flapların üstüne motordan alınan basınçlı hava üflenirdi: motor durursa bu destek de kesilirdi. Burnu fazla kaldırılırsa uçak birden dikilip savrulabiliyordu; bunu önlemek için kumanda kolunu titreten ve gerektiğinde ileri iten bir düzenek takıldı.',
          'Its tiny wing made the Starfighter very fast but unforgiving at low speed. It left the ground at about 400 km/h, and for landing, compressed air from the engine was blown over the flaps: if the engine stopped, that help was gone. Raise the nose too far and the aircraft could suddenly pitch up and tumble; to prevent it, a device was fitted that shook the control column and pushed it forward if need be.',
        ),
        t(
          'Kısa sürede çok sayıda uçak, deneyimi az pilotlara ve teknisyenlere verilince kazalar arttı. 1965 ve 1966’da on sekiz ayda 44 Starfighter düştü; olay ülkede “Starfighter meselesi” diye anıldı ve hava kuvvetlerinin başındaki komutan görevden alındı. Yerine gelen Johannes Steinhoff hava kuvvetlerini ve eğitimi baştan düzenledi, 1967’den sonra da pilotu yerde duran uçaktan bile kurtarabilen yeni bir fırlatma koltuğu takıldı. Kazalar azaldı, ama 31 yılda 269 uçak düştü ve 116 pilot hayatını kaybetti.',
          'Accidents mounted when large numbers of aircraft reached pilots and mechanics with little experience in a short time. In 1965 and 1966, 44 Starfighters crashed within eighteen months; the country spoke of the “Starfighter affair”, and the head of the air force was dismissed. His successor, Johannes Steinhoff, reorganised the air force and its training, and from 1967 a new ejection seat was fitted that could save a pilot even from an aircraft standing on the ground. Accidents became rarer, but in 31 years 269 aircraft crashed and 116 pilots lost their lives.',
        ),
      ],
    },
    {
      h: t('Otuz yıllık hizmet', 'Thirty years of service'),
      p: [
        t(
          'Alarma hazır ilk birlik Nörvenich’teki 31. avcı-bombardıman kanadı oldu (20 Haziran 1962). Starfighter iki avcı, beş avcı-bombardıman, iki keşif ve iki deniz havacılığı kanadında uçtu; Alman pilotlar 1964’ten sonra eğitimlerini güneşli Arizona’daki Luke üssünde, Almanya’nın kendi uçaklarıyla aldı. 22 Mayıs 1991’de son Alman Starfighter’ı da indi; görevini Phantom ve Tornado devralmıştı. Türk Hava Kuvvetleri de 48 yeni F-104G aldı, başka NATO ülkelerinden devraldığı çok sayıda Starfighter ile birlikte uzun yıllar uçurdu.',
          'The first wing ready for duty was the 31st fighter-bomber wing at Nörvenich, on 20 June 1962. The Starfighter flew with two fighter, five fighter-bomber, two reconnaissance and two naval wings, and from 1964 its pilots trained at Luke Air Force Base in sunny Arizona, on aircraft that Germany supplied. The last German Starfighter landed on 22 May 1991; the Phantom and the Tornado had taken over its work. The Turkish Air Force received 48 new F-104Gs too and flew them for many years alongside a large number of Starfighters handed on by other NATO countries.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Almanya’nın en hızlı uçağıdır: art yakıcıyla yüksekte 2.125 km/sa’e çıkar, alçakta saniyede yaklaşık 200 metre tırmanır. F-104A’dan ağırdır ama motoru daha güçlüdür ve bomba da taşır. Dönüşü çok geniştir; pilot bu yüzden dönüş savaşına girmez, hızla dalar, tek geçişte vurur ve yeniden tırmanır. Kalkarken ve inerken üflemeli flaplarını açar, yine de öbür avcılardan hızlı iner.',
      'In the game it is Germany’s fastest aircraft: with the afterburner lit it reaches 2,125 km/h high up and climbs at about 200 metres a second low down. It is heavier than the F-104A, but its engine is stronger and it carries bombs as well. It turns very wide, so the pilot keeps out of turning fights, dives fast, strikes in a single pass and climbs again. It lowers its blown flaps for take-off and landing and still lands faster than other fighters.',
    ),
    t(
      'Burnundaki NASARR radarı uzaktaki düşmanı pilotun gözünden önce görür. Altı namlulu M61 Vulcan dakikada 4.000 mermi atar, 725 mermisi yaklaşık on bir saniye yeter. Araştırılınca kanat uçlarında ve gövde altında dört AIM-9B Sidewinder taşır; füze yalnız sıcak egzozu görür, pilot hedefin arkasına yerleşip başlığın tonunu bekler. AN/ALE-40 araştırılınca gövdesinin arka ucundaki iki kutudan flare ve chaff atıp üzerine gelen füzeyi şaşırtır. Kanat altına ve gövde altına bomba ya da yakıt tankı takılır.',
      'The NASARR radar in its nose finds a distant enemy before the pilot can see it. The six-barrel M61 Vulcan fires 4,000 rounds a minute, and its 725 rounds last for about eleven seconds. Once researched, it carries four AIM-9B Sidewinders on the wing tips and under the fuselage; the missile sees only the hot exhaust, so the pilot settles behind the target and waits for the seeker’s tone. Once the AN/ALE-40 has been researched, two boxes at the rear of its fuselage fire flares and chaff to mislead an incoming missile. Bombs or fuel tanks hang under the wings and the fuselage.',
    ),
  ],
};
