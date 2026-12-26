// Lockheed F-104A Starfighter: ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Baugher (F-104 sayfaları), Knaack 1978, NASA TN D-6398 ve TN D-6943, Flight (30 Mayıs 1958), Vintage Aviation News (Swopes), Wikipedia.

import { K, t, type Article } from '../tur';

export const F104A: Article = {
  id: 'f104a',
  summary: t(
    'Ses hızının iki katına çıkan ilk ABD avcısı: iğne gibi bir gövde, jilet inceliğinde kısacık kanatlar.',
    'The first American fighter to reach twice the speed of sound: a needle of a fuselage with tiny, razor-thin wings.',
  ),
  lead: t(
    'Lockheed F-104 Starfighter, ses hızının iki katında uçabilen ilk ABD avcısıdır. Clarence “Kelly” Johnson’ın ekibi onu Kore’de dövüşen pilotların isteği üzerine tasarladı ve hızla tırmanıştan başka her şeyden vazgeçti: sivri bir gövde, kısa ve düz kanatlar, tek bir J79 motoru. Görünüşünden ötürü ona insanlı füze dendi. İlk sürümü F-104A 1958’de hizmete girdi ve aynı yıl hız ve irtifa rekorlarını birlikte elinde tutan ilk uçak oldu.',
    'The Lockheed F-104 Starfighter was the first American fighter able to fly at twice the speed of sound. Clarence “Kelly” Johnson’s team designed it at the wish of pilots who had fought over Korea and gave up everything but speed and climb: a pointed fuselage, short straight wings and a single J79 engine. Its looks earned it the name “the missile with a man in it”. The first version, the F-104A, entered service in 1958 and the same year became the first aircraft to hold the world speed and altitude records together.',
  ),
  facts: [
    { k: K.first, v: t('4 Mart 1954 (XF-104); J79 motorlu YF-104A 17 Şubat 1956', '4 March 1954 (XF-104); the J79-powered YF-104A on 17 February 1956') },
    { k: K.service, v: t('Ocak 1958', 'January 1958') },
    { k: K.designer, v: t('Lockheed (Clarence “Kelly” Johnson’ın ekibi)', 'Lockheed (Clarence “Kelly” Johnson’s team)') },
    { k: K.maker, v: t('Lockheed (Burbank)', 'Lockheed (Burbank)') },
    { k: K.built, v: t('153 F-104A; bütün sürümler yaklaşık 2.580', '153 F-104As; about 2,580 of all versions') },
    { k: K.engine, v: t('General Electric J79-GE-3B, eksenel akışlı turbojet; 42,7 kN, art yakıcıyla 65,8 kN', 'General Electric J79-GE-3B axial-flow turbojet; 42.7 kN, 65.8 kN with afterburner') },
    { k: K.speed, v: t('2.125 km/sa (Mach 2), yaklaşık 10.700 metrede', '2,125 km/h (Mach 2) at about 10,700 m') },
    { k: K.guns, v: t('Burnun solunda 725 mermili, altı namlulu 20 mm M61 Vulcan; kanat uçlarında iki AIM-9B Sidewinder ya da yakıt tankı', 'A six-barrel 20 mm M61 Vulcan with 725 rounds in the left side of the nose; two AIM-9B Sidewinders or fuel tanks on the wing tips') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('6,7 m / 16,7 m', '6.7 m / 16.7 m') },
  ],
  sections: [
    {
      h: t('Pilotların istediği uçak', 'The aircraft the pilots asked for'),
      p: [
        t(
          'Kelly Johnson Aralık 1951’de Kore’ye gidip Sabre pilotlarıyla konuştu. Pilotlar her yıl biraz daha ağırlaşan ve karmaşıklaşan avcılardan yakınıyor, MiG-15’ten daha hızlı uçup daha hızlı tırmanan hafif bir uçak istiyordu. Johnson bu isteği sonuna dek götürdü: eldeki en küçük gövdeye en güçlü motoru koydu. XF-104 ilk uçuşunu 4 Mart 1954’te yaptı; asıl motoru J79’la donatılan YF-104A 17 Şubat 1956’da havalandı.',
          'In December 1951 Kelly Johnson travelled to Korea and talked to Sabre pilots. They complained of fighters that grew heavier and more complicated every year and asked for a light aircraft that would outrun and outclimb the MiG-15. Johnson took the wish to its limit: he put the most powerful engine he could get into the smallest fuselage that would hold it. The XF-104 made its first flight on 4 March 1954; the YF-104A, with the J79 it had been meant for, took off on 17 February 1956.',
        ),
        t(
          'En şaşırtıcı yanı kanadıydı. Kalınlığı genişliğinin yalnız yüzde 3,4’ü kadardı ve hücum kenarı o kadar keskindi ki uçak yerdeyken teknisyenler yaralanmasın diye üstüne koruyucu takılırdı. Böyle ince bir kanada ne yakıt ne iniş takımı sığıyordu; hepsi gövdeye girdi. Yatay kuyruk dikey kuyruğun tepesine kondu. Bu yüksek kuyruk yana kayan uçağı yatırmaya çalıştığı için kanatlar 10 derece aşağı eğildi.',
          'Its wing was the most surprising part. It was only 3.4 per cent as thick as it was wide, and the leading edge was so sharp that guards were fitted over it on the ground to keep the mechanics from being cut. There was no room for fuel or landing gear in so thin a wing, and everything went into the fuselage. The tailplane sat on top of the fin. Because so tall a tail tried to roll the aircraft whenever it slipped sideways, the wings were angled 10 degrees downward.',
        ),
      ],
    },
    {
      h: t('J79 ve Vulcan', 'The J79 and the Vulcan'),
      p: [
        t(
          'General Electric’te Gerhard Neumann’ın geliştirdiği J79’un yeniliği, kompresörün ilk kademelerindeki duran kanatçıkların açısını değiştirebilmesiydi. Böylece hava kalkışta da ses hızının iki katında da kanatçıklara doğru açıyla geliyor, motor tek mille ve hafif kalarak havayı yaklaşık on iki kat sıkıştırıyordu. İnişte bu sıkışmış havanın bir bölümü flapların üstüne üflenirdi: hava akımı kanattan kopmuyor, uçak daha yavaş uçabiliyordu. Yine de son yaklaşma 300 km/sa’in üstünde yapılır, teker koyduktan sonra kuyruktan bir fren paraşütü açılırdı.',
          'What was new about the J79, developed at General Electric by Gerhard Neumann, was that the fixed vanes in the first stages of its compressor could change their angle. Air met the blades at the right angle at take-off and at twice the speed of sound alike, and the engine squeezed it about twelvefold while remaining light, with a single shaft. For landing, some of that compressed air was blown over the flaps, which kept the flow attached and let the aircraft fly more slowly. Even so the final approach was flown at more than 300 km/h, and after touchdown a braking parachute opened from the tail.',
        ),
        t(
          'Silahı da yeniydi. M61 Vulcan’ın altı namlusu bir arada dönüyor, her namlu sırayla ateş ediyordu; F-104A’da dakikada 4.000 mermi atıyordu. İlk toplar titreşim ve tutukluk çıkardığı için Kasım 1957’de uçaklardan söküldü, geliştirilmiş top ancak 1964’te takıldı. Arada uçağın tek silahı kanat uçlarındaki iki ısı güdümlü Sidewinder füzesiydi. Aynı top ailesi bugün de kullanılıyor.',
          'The gun was new as well. The six barrels of the M61 Vulcan spun together and fired in turn; in the F-104A it fired 4,000 rounds a minute. The first guns vibrated and jammed and were taken out of the aircraft in November 1957, and an improved one was fitted only in 1964. In between, two heat-seeking Sidewinder missiles on the wing tips were its only weapons. The same family of guns is still in use today.',
        ),
      ],
    },
    {
      h: t('Rekorlar ve kısa bir hizmet', 'Records and a short career'),
      p: [
        t(
          'F-104A’lar Ocak 1958’de Kaliforniya’daki Hamilton üssünde Hava Savunma Komutanlığı’nın önleyicisi olarak göreve başladı. Motor arızalarının yol açtığı kazalar yüzünden nisanda yere indirildiler ve temmuzda, düzeltilmiş J79-GE-3B motoruyla yeniden uçtular. Rekorlar aynı yıl geldi: 7 Mayıs’ta Howard Johnson 27.811 metreye çıktı, 16 Mayıs’ta Walter Irwin 2.260 km/sa’e ulaştı. Aralıkta bir F-104A 25.000 metreye dört buçuk dakikadan kısa sürede tırmandı.',
          'F-104As went on duty as interceptors of Air Defense Command at Hamilton Air Force Base in California in January 1958. Accidents caused by engine failures grounded them in April, and they flew again in July with the corrected J79-GE-3B. The records came the same year: on 7 May Howard Johnson climbed to 27,811 m, and on 16 May Walter Irwin reached 2,260 km/h. In December an F-104A climbed to 25,000 m in less than four and a half minutes.',
        ),
        t(
          'Önleyici olarak eksikleri vardı: menzili kısaydı ve küçük radarı gece ya da bulut içinde hedef bulmaya yetmiyordu. İlk fırlatma koltuğu, pilot yüksek kuyruğa çarpmasın diye aşağı doğru atıyordu; yere yakınken bu bir kurtuluş değildi ve 1960’ların başında yerini yukarı atan koltuk aldı. ABD Hava Kuvvetleri son F-104A’larını 1969’da emekliye ayırdı; Pakistan, Tayvan ve Ürdün de bu sürümü uçurdu. Uçağın asıl büyük serüveni, Avrupa, Kanada ve Japonya’da da üretilen avcı-bombardıman sürümü F-104G ile başladı. Türk Hava Kuvvetleri Starfighter’ı 1963’ten 1995’e dek kullandı.',
          'As an interceptor it had its gaps: its range was short, and its small radar was not enough to find a target at night or in cloud. The first ejection seat fired downward so that the pilot would clear the tall tail; close to the ground that was no escape, and from the early 1960s a seat that fired upward took its place. The US Air Force retired its last F-104As in 1969; Pakistan, Taiwan and Jordan flew this version too. The larger story began with the F-104G, a fighter-bomber built in Europe, Canada and Japan as well. The Turkish Air Force flew Starfighters from 1963 to 1995.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ses hızının iki katına çıkar: art yakıcısı itkiyi yarıdan fazla artırır, onu yüksekte 2.125 km/sa’e taşır ve alçakta saniyede 180 metreden hızlı tırmandırır, ama yakıtı yaklaşık dört kat hızlı bitirir. Pilot alevi kalkışta, dövüşte ve uzaktaki hedefe koşarken yakar, dönüş yakıtı azalınca keser. Yanarken egzoz ağzı açılır ve arkasında alev görünür. Küçük kanadı yavaş uçuşta az taşır: kalkarken ve inerken hem hücum kenarı hem üflemeli flapları iner, uçak yine de öbür avcılardan hızlı kalkar ve hızlı iner.',
      'In the game it reaches twice the speed of sound: the afterburner raises its thrust by more than half, takes it to 2,125 km/h high up and makes it climb at more than 180 metres a second low down, but drains the fuel about four times as fast. The pilot lights it for take-off, in a fight and when running down a distant target, and cuts it when only the fuel for the way home is left. While it burns, the exhaust nozzle opens and the flame shows behind it. The small wing lifts little at low speed: for take-off and landing both the leading edge and the blown flaps come down, and it still takes off and lands faster than other fighters.',
    ),
    t(
      'Burnunun solunda tek bir topu vardır: altı namlulu M61 Vulcan dakikada 4.000 mermi atar, 725 mermisi yaklaşık on bir saniyelik ateşe yeter. Kanat uçlarında iki AIM-9B Sidewinder ya da iki yakıt tankı, kanatların altında iki dış tank daha taşır; bomba almaz. Füze yalnız sıcak egzozu görür: pilot hedefin arkasına yerleşir, başlığın hedefi gördüğünü bildiren tonu bekler ve yumuşak uçarken ateşler. Dönüşü çok geniştir, bu yüzden dönüş savaşına girmez; hızla dalar, tek geçişte vurur ve yeniden tırmanır. Flare ve chaff kutusu yoktur: üstüne füze gelirse pilot sert dönüp kaçmaya çalışır.',
      'It has a single gun in the left side of the nose: the six-barrel M61 Vulcan fires 4,000 rounds a minute, and its 725 rounds last for about eleven seconds of fire. It carries two AIM-9B Sidewinders or two fuel tanks on the wing tips and two more drop tanks under the wings, but no bombs. The missile sees only the hot exhaust: the pilot settles behind the target, waits for the tone that says the seeker has it, and fires in gentle flight. It turns very wide and so keeps out of turning fights; it dives fast, strikes in a single pass and climbs again. It has no flare or chaff dispensers: when a missile comes for it, the pilot breaks hard and tries to shake it off.',
    ),
  ],
};
