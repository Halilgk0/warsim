// Vought F8U-2 Crusader: ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Wikipedia (Tillman 1990 ve Weaver 2018'den), Vought Aircraft Heritage Foundation (F8U-2 sayfası), NASA (F-8 DFBW).

import { K, t, type Article } from '../tur';

export const F8U2: Article = {
  id: 'f8u2',
  summary: t(
    'Kalkarken ve inerken bütün kanadını yukarı kaldıran, ses hızını aşan uçak gemisi avcısı.',
    'A supersonic carrier fighter that raised its whole wing to take off and land.',
  ),
  lead: t(
    'Vought F8U Crusader, ABD Donanması’nın 1957’de hizmete giren, ses hızını aşan avcısıdır. Uçak gemisine yavaş inebilsin diye bütün kanadı gövdeden yukarı kalkar. F8U-2 daha güçlü motoru, kuyruğunun altındaki iki yüzgeci ve gövde yanlarında dört Sidewinder füzesi için askılarıyla gelen sürümdür; 1962’de adı F-8C oldu. Topla dövüşmek için yapılan son ABD avcısı olduğundan ona son silahşor dendi.',
    'The Vought F8U Crusader was a supersonic fighter that joined the US Navy in 1957. So that it could land slowly enough on an aircraft carrier, its whole wing tilts up out of the fuselage. The F8U-2 was the version with a stronger engine, two fins under the tail and pylons for four Sidewinder missiles on the sides of the fuselage; in 1962 it was renamed the F-8C. As the last American fighter built to fight with guns, it was called the last of the gunfighters.',
  ),
  facts: [
    { k: K.first, v: t('25 Mart 1955 (XF8U-1); F8U-2 deneme uçağı 20 Ağustos 1957', '25 March 1955 (XF8U-1); the F8U-2 prototype on 20 August 1957') },
    { k: K.service, v: t('Mart 1957 (F8U-1); F8U-2 1959', 'March 1957 (F8U-1); the F8U-2 in 1959') },
    { k: K.designer, v: t('Vought (John Russell Clark’ın ekibi)', 'Vought (John Russell Clark’s team)') },
    { k: K.maker, v: t('Chance Vought (Dallas)', 'Chance Vought (Dallas)') },
    { k: K.built, v: t('187 F8U-2; bütün sürümler 1.261', '187 F8U-2s; 1,261 of all versions') },
    { k: K.engine, v: t('Pratt & Whitney J57-P-16, eksenel akışlı turbojet; 47,6 kN, art yakıcıyla 75,2 kN', 'Pratt & Whitney J57-P-16 axial-flow turbojet; 47.6 kN, 75.2 kN with afterburner') },
    { k: K.speed, v: t('1.778 km/sa (Mach 1,67), yaklaşık 10.700 metrede', '1,778 km/h (Mach 1.67) at about 10,700 m') },
    { k: K.guns, v: t('Gövdenin yanlarında 4 × 20 mm Mk 12 top; gövde yanındaki raylarda iki ya da dört AIM-9 Sidewinder', '4 × 20 mm Mk 12 cannon in the sides of the fuselage; two or four AIM-9 Sidewinders on rails beside it') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('10,7 m / 16,8 m (burun borusuyla)', '10.7 m / 16.8 m (with the nose probe)') },
  ],
  sections: [
    {
      h: t('Kalkan kanat', 'The wing that lifts'),
      p: [
        t(
          'ABD Donanması Eylül 1952’de ses hızını aşan ama uçak gemisine yavaşça inebilen yeni bir avcı istedi. Kore’de 12,7 mm makineliler artık yetersiz kaldığı için uçak 20 mm topla silahlanacaktı. Vought’un ekibi alışılmadık bir çözüm buldu: gövdenin üstüne oturan kanat, kalkışta ve inişte 7 derece yukarı kalkıyordu. Ok kanatlı uçaklar yavaş uçabilmek için burnunu çok kaldırmak zorundaydı ve pilot önünü göremiyordu; Crusader’da kanat kalkıyor, gövde neredeyse düz kalıyordu. İniş takımı da bu sayede kısa ve hafif olabildi.',
          'In September 1952 the US Navy asked for a new fighter that would pass the speed of sound and still land slowly enough on a carrier. Over Korea .50 in machine guns had proved too light, so it was to carry 20 mm cannon. Vought’s team came up with an unusual answer: a wing set on top of the fuselage that rose by 7 degrees for take-off and landing. Swept-wing aircraft had to lift their noses very high to fly slowly, and the pilot could no longer see ahead; on the Crusader the wing rose and the fuselage stayed almost level. It also allowed the landing gear to be short and light.',
        ),
        t(
          'Deneme pilotu John Konrad 25 Mart 1955’teki ilk uçuşta ses hızını aştı. Uçak 21 Ağustos 1956’da 1.634 km/sa ile ABD hız rekorunu kırdı, tasarım ekibi de o yılın Collier Kupası’nı kazandı. 16 Temmuz 1957’de, sonradan astronot olan John Glenn silahsız keşif sürümüyle Amerika’yı bir kıyıdan öbürüne 3 saat 23 dakikada geçti: ses hızının üstünde yapılan ilk kıta geçişiydi.',
          'Test pilot John Konrad passed the speed of sound on the very first flight, on 25 March 1955. On 21 August 1956 a Crusader set an American speed record of 1,634 km/h, and the design team won that year’s Collier Trophy. On 16 July 1957 John Glenn, the future astronaut, crossed the United States from coast to coast in 3 hours 23 minutes in the unarmed reconnaissance version: the first supersonic crossing of the continent.',
        ),
      ],
    },
    {
      h: t('F8U-2 neyi değiştirdi', 'What the F8U-2 changed'),
      p: [
        t(
          'İlk Crusader’ların burnu yüksekte sağa sola savrulabiliyordu. F8U-2’de arka gövdenin altına iki kısa yüzgeç eklendi; daha güçlü J57-P-16 motoru uçağın hızını ses hızının bir buçuk katından öteye taşıdı. Art yakıcının çevresi daha çok ısındığı için titanyum kuyruk konisinin üstüne iki soğutma kepçesi kondu. Gövdenin iki yanındaki Y biçimli askılar füze sayısını ikiden dörde çıkarıyordu, ama dört füzenin sürüklemesi menzili ve çevikliği düşürdüğünden filolar bu yükü seyrek kullandı.',
          'High up, the first Crusaders’ noses could swing from side to side. The F8U-2 was given two short fins under the rear fuselage, and its stronger J57-P-16 engine took it beyond one and a half times the speed of sound. Because the area around the afterburner ran hotter, two cooling scoops were added on top of the titanium tail cone. Y-shaped pylons on the sides of the fuselage raised the number of missiles from two to four, but the drag of four cost range and agility, and squadrons seldom used that load.',
        ),
        t(
          'Gemiye indirmesi kolay bir uçak değildi. İniş hızı yüksekti, hızlı alçalırken toparlanması güçtü ve serbest dönen burun tekerleği güvertede yön vermeyi zorlaştırıyordu. Yerdeyken hava ağzı ve egzozu o kadar alçaktaydı ki güverte görevlileri ona timsah derdi. Buna karşılık dayanıklıydı: birkaç pilot kanat uçlarını katlı unutup havalandı ve yine de sağ salim indi.',
          'It was not an easy aircraft to bring aboard ship. It landed fast, recovered poorly from a high rate of descent, and its free-castering nosewheel made it hard to steer on the deck. On the ground its intake and exhaust sat so low that deck crews called it the Gator. But it was tough: several pilots took off with the wingtips still folded and landed safely all the same.',
        ),
      ],
    },
    {
      h: t('Son silahşor', 'The last gunfighter'),
      p: [
        t(
          'Crusader’lar Vietnam’da MiG-17’lerle ilk kez 3 Nisan 1965’te karşılaştı. Pilotları savaş boyunca 16 MiG-17 ve üç MiG-21 düşürdüklerini bildirdi; Amerikan kayıtlarına göre hava savaşında üç F-8 yitirildi. Düşürülenlerin yalnız dördü topla vuruldu, çünkü sert dönüşlerde topların mermi beslemesi tutukluk yapıyordu; ötekileri ısı güdümlü Sidewinder füzeleri düşürdü. Savaşta toplam 170 F-8 kaybedildi, çoğu yerden açılan ateşle ve kazalarda. 1966’dan başlayarak uçaklara, üzerlerine gelen füzeleri şaşırtmak için flare ve chaff atan AN/ALE-29 kutuları takıldı.',
          'Over Vietnam Crusaders first met MiG-17s on 3 April 1965. By the end of the war their pilots had claimed sixteen MiG-17s and three MiG-21s; American records list three F-8s lost in air combat. Only four of the victories came from the cannon, whose feed tended to jam in hard turns; the others fell to heat-seeking Sidewinder missiles. In all 170 F-8s were lost in the war, most of them to ground fire and accidents. From 1966 the aircraft were fitted with AN/ALE-29 dispensers that threw out flares and chaff to confuse incoming missiles.',
        ),
        t(
          'Silahsız keşif sürümü Ekim 1962’deki Küba Füze Krizi’nde adanın üstünde alçaktan uçarak Sovyet füzelerini görüntüledi. NASA bir F-8C’nin mekanik kumanda bağlantılarını söküp yerine Apollo uzay aracından bir bilgisayar taktı; uçak 25 Mayıs 1972’de bütünüyle elektronik kumandayla uçan ilk uçak oldu. ABD Donanması son avcı Crusader’ları 1976’da emekliye ayırdı, Fransız Donanması’nınkiler 1999’a dek uçtu.',
          'In October 1962, during the Cuban Missile Crisis, the unarmed reconnaissance version flew low over the island and photographed the Soviet missiles. NASA took the mechanical control linkages out of an F-8C and put in a computer from the Apollo spacecraft; on 25 May 1972 it became the first aircraft to fly entirely on electronic controls. The US Navy retired its last fighter Crusaders in 1976, while those of the French Navy flew on until 1999.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ses hızını düz uçuşta rahatça aşan bir avcıdır: art yakıcısı itkiyi yarıdan fazla artırır, onu yüksekte 1.778 km/sa’e çıkarır ve çok çabuk tırmandırır, ama yakıtı yaklaşık dört kat hızlı bitirir. Pilot alevi kalkışta, dövüşte ve uzaktaki hedefe koşarken yakar, dönüş yakıtı azalınca keser. Kalkışta ve inişte bütün kanadı gövdeden yukarı kalkar, hücum kenarı aşağı iner; uçak hızlanınca kanat yerine oturur.',
      'In the game it is a fighter that passes the speed of sound in level flight with ease: the afterburner raises its thrust by more than half, takes it to 1,778 km/h high up and makes it climb very fast, but drains the fuel about four times as quickly. The pilot lights it for take-off, in a fight and when running down a distant target, and cuts it when only the fuel for the way home is left. For take-off and landing the whole wing rises out of the fuselage and its leading edge droops; once the aircraft gathers speed the wing settles back.',
    ),
    t(
      'Gövdesinin yanlarında dört 20 mm Mk 12 topu, top başına 144 mermisi vardır; gövde yanındaki raylarda iki ya da dört Sidewinder füzesi taşır, bomba ve dış tank taşımaz. Isı güdümlü AIM-9B ve AIM-9D yalnız sıcak egzozu görür: pilot hedefin arkasına yerleşir, başlığın hedefi gördüğünü bildiren tonu bekler ve öyle ateşler; AIM-9D’nin arayıcısı daha uzağı görür, motoru da daha uzun yanar. Radar güdümlü AIM-9C karşıdan da atılır, ama füze vurana dek uçağın radarı hedefi aydınlatmalıdır: pilot burnunu çevirirse füze kör kalır. Sert dönen hedef füzeden kurtulabilir, yakındakiyle topla dövüşülür. Kendi üstüne füze gelirse pilot onu gördüğü anda sert döner; AN/ALE-29 araştırıldıysa karnındaki kutulardan flare ve chaff da atar: 30 flare ısı güdümlü, 30 chaff radar güdümlü füzeleri şaşırtabilir. Yavaşken geniş döner; hızını korur, dalıp vurur ve yeniden tırmanır.',
      'It has four 20 mm Mk 12 cannon in the sides of the fuselage with 144 rounds each, and carries two or four Sidewinder missiles on rails beside them; it takes no bombs or drop tanks. The heat-seeking AIM-9B and AIM-9D see only the hot exhaust: the pilot settles behind the target, waits for the tone that says the seeker has it, and then fires; the AIM-9D’s seeker sees farther and its motor burns longer. The radar-guided AIM-9C can also be fired head-on, but the aircraft’s radar must light up the target until the missile hits: if the pilot turns away, the missile goes blind. A target that turns hard can escape the missile, and one that is close is fought with the guns. When a missile comes for it, the pilot breaks hard on seeing it; once the AN/ALE-29 has been researched, they also fire flares and chaff from the boxes in the belly: 30 flares that can draw off heat-seekers and 30 chaff cartridges that can confuse radar-guided missiles. When slow it turns wide; it keeps its speed, dives, strikes and climbs again.',
    ),
  ],
};
