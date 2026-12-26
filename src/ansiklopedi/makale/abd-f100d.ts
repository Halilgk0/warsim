// North American F-100D Super Sabre: ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Wikipedia (Knaack 1978 ve Thompson'dan), Smithsonian Ulusal Hava ve Uzay Müzesi (56-3440), Loftin NASA SP-468.

import { K, t, type Article } from '../tur';

export const F100D: Article = {
  id: 'f100d',
  summary: t(
    'Düz uçuşta ses hızını aşan ilk ABD avcısının bomba ve füze de taşıyan, en çok üretilen sürümü.',
    'The most-built version of the first American fighter to pass the speed of sound in level flight, carrying bombs and missiles as well.',
  ),
  lead: t(
    'North American F-100 Super Sabre, ABD Hava Kuvvetleri’nin düz uçuşta ses hızını aşabilen ilk avcısıdır. F-86 Sabre’ın yerini almak üzere 45 derece ok açılı ince bir kanat ve art yakıcılı J57 motoruyla tasarlandı. İlk sürümün ölümcül kusurları giderildikten sonra gelen F-100D, avcı-bombardıman uçağı olarak en çok üretilen sürüm oldu. Vietnam’da on yıl savaştı; Fransa, Danimarka, Türkiye ve Tayvan da F-100 uçurdu.',
    'The North American F-100 Super Sabre was the first US Air Force fighter able to exceed the speed of sound in level flight. It was designed to follow the F-86 Sabre, with a thin wing swept 45 degrees and an afterburning J57 engine. The F-100D, which came after the deadly flaws of the first version had been cured, was a fighter-bomber and became the most-built model. It fought in Vietnam for ten years; France, Denmark, Turkey and Taiwan flew F-100s too.',
  ),
  facts: [
    { k: K.first, v: t('25 Mayıs 1953 (YF-100A); F-100D 24 Ocak 1956', '25 May 1953 (YF-100A); the F-100D on 24 January 1956') },
    { k: K.service, v: t('Eylül 1954 (F-100A); F-100D Eylül 1956', 'September 1954 (F-100A); the F-100D in September 1956') },
    { k: K.maker, v: t('North American (Los Angeles ve Columbus)', 'North American (Los Angeles and Columbus)') },
    { k: K.built, v: t('1.274 F-100D; bütün sürümler 2.294', '1,274 F-100Ds; 2,294 of all versions') },
    { k: K.engine, v: t('Pratt & Whitney J57-P-21A, eksenel akışlı turbojet; 45,4 kN, art yakıcıyla 71,2 kN', 'Pratt & Whitney J57-P-21A axial-flow turbojet; 45.4 kN, 71.2 kN with afterburner') },
    { k: K.speed, v: t('1.487 km/sa (Mach 1,4), yaklaşık 10.700 metrede', '1,487 km/h (Mach 1.4) at about 10,700 m') },
    { k: K.guns, v: t('Burnun altında 4 × 20 mm M39 top; kanat altında 3.190 kg’a kadar bomba, roket, füze ya da yakıt tankı', '4 × 20 mm M39 cannon under the nose; up to 3,190 kg of bombs, rockets, missiles or fuel tanks under the wings') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('11,8 m / 15,2 m (burun borusuyla)', '11.8 m / 15.2 m (with the nose probe)') },
  ],
  sections: [
    {
      h: t('Düz uçuşta ses hızı', 'Supersonic in level flight'),
      p: [
        t(
          'North American 1949’da F-86’nın devamı için çalışmaya başladı ve tasarıma, 45 derecelik ok açısından ötürü Sabre 45 dedi. Kanat çok ince tutuldu; bütünüyle hareketli yatay kuyruk, burnun kendiliğinden kalkmasını önlemek için kanadın altında kalacak biçimde gövdenin dibine yerleştirildi. Yüksek hızda ısınan yerlerde o güne dek az kullanılan titanyum bolca kullanıldı.',
          'North American began work on a successor to the F-86 in 1949 and called the design the Sabre 45, after its 45-degree sweep. The wing was kept very thin; the all-moving tailplane sat at the very bottom of the fuselage, below the wing, to keep the nose from pitching up by itself. Titanium, little used until then, was used freely where the structure grew hot at high speed.',
        ),
        t(
          'Deneme pilotu George Welch 25 Mayıs 1953’teki ilk uçuşta, yaklaşık 10.700 metrede, ses hızını düz uçuşta aştı. Bunu art yakıcı sağlıyordu: türbinin arkasına püskürtülen yakıt egzozda yeniden yanıyor, itki yarıdan fazla artıyordu. Bedeli yakıttı; bu yüzden pilotlar alevi yalnız kalkışta, tırmanışta ve gerçekten hız gerektiğinde yakardı.',
          'On the first flight, on 25 May 1953, test pilot George Welch passed the speed of sound in level flight at about 10,700 m. The afterburner made it possible: fuel sprayed in behind the turbine burned a second time in the exhaust and raised the thrust by more than half. The price was fuel, so pilots lit it only for take-off, for climbing and when speed really mattered.',
        ),
      ],
    },
    {
      h: t('Kusurlar ve Sabre dansı', 'Flaws and the Sabre dance'),
      p: [
        t(
          'F-100A 1954’te aceleyle hizmete girdi. Hızlı yuvarlanırken burnu birden yana savrulabiliyor, uçak pilot düzeltemeden parçalanabiliyordu. Welch 12 Ekim 1954’te bir dalış denemesinde böyle öldü. Altı büyük kazanın ardından uçaklar kasımda yere indirildi; dikey kuyruk büyütüldü, kanat uzatıldı ve uçuşlar Şubat 1955’te yeniden başladı.',
          'The F-100A was rushed into service in 1954. In a fast roll its nose could suddenly swing sideways, and the aircraft could break up before the pilot was able to correct it. Welch died that way in a dive test on 12 October 1954. After six major accidents the type was grounded in November; the fin was enlarged, the wing was extended, and flying resumed in February 1955.',
        ),
        t(
          'Yavaş uçarken de bir tuzağı vardı. Ok kanadın uçları tutunmayı önce yitiriyor, burun kendiliğinden kalkıyor ve uçak kuyruğunun üstünde sallanmaya başlıyordu; yere yakınken bundan kurtulmak neredeyse olanaksızdı. Pilotlar buna Sabre dansı dedi. İlk sürümlerde iniş flabı yoktu, F-100D’ye flap eklendi; pistte uçağı kuyruktan açılan bir paraşüt yavaşlatıyordu.',
          'It had a trap at low speed too. The tips of the swept wing stalled first, the nose rose by itself and the aircraft began to sway on its tail; close to the ground there was hardly any way out. Pilots called it the Sabre dance. The first versions had no landing flaps, and the F-100D was given them; on the runway a parachute opening from the tail slowed the aircraft down.',
        ),
      ],
    },
    {
      h: t('Avcı-bombardıman', 'Fighter-bomber'),
      p: [
        t(
          'Taktik Hava Komutanlığı 1954’te daha donanımlı bir avcı-bombardıman uçağı istedi. F-100D’nin kanadı ve kuyruğu daha büyüktü, otomatik pilotu ve kanat altında altı askı noktası vardı; 184. uçaktan başlayarak ısı güdümlü Sidewinder füzesi de taşıyabildi. Kanadın altından öne uzanan boruyla havada yakıt alabiliyordu.',
          'In 1954 Tactical Air Command asked for a better-equipped fighter-bomber. The F-100D had a larger wing and tail, an autopilot and six hardpoints under the wings; from the 184th aircraft on it could also carry the heat-seeking Sidewinder missile. A probe reaching forward from under the wing let it take on fuel in flight.',
        ),
        t(
          'F-100’ler Vietnam’da 1961’den 1971’e dek 360 bini aşkın savaş uçuşu yaptı; çoğu, yerdeki birliklere yakın destekti. 4 Nisan 1965’te MiG-17’lerle ABD Hava Kuvvetleri’nin o savaştaki ilk jet çatışmasına girdiler. Uçak bağışlayıcı değildi: beş yüzü aşkın F-100D kazalarda yitirildi, Vietnam’da düşenlerden çok daha fazlası. Türk Hava Kuvvetleri iki yüzü aşkın F-100’ü 1958’den 1980’lerin sonuna dek uçurdu.',
          'In Vietnam F-100s flew more than 360,000 combat sorties between 1961 and 1971, most of them in close support of troops on the ground. On 4 April 1965 they met MiG-17s in the US Air Force’s first jet battle of that war. It was not a forgiving aircraft: more than five hundred F-100Ds were lost in accidents, far more than fell in Vietnam. The Turkish Air Force flew more than two hundred F-100s from 1958 to the end of the 1980s.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda ses hızını düz uçuşta aşan bir avcıdır: art yakıcısı itkiyi yarıdan fazla artırır ve onu yüksekte 1.487 km/sa’e çıkarır, ama yakıtı yaklaşık dört kat hızlı bitirir. Pilot alevi kalkışta, dövüşte ve uzaktaki hedefe koşarken yakar, dönüş yakıtı azalınca keser. Yanarken egzoz ağzı açılır ve arkasında alev görünür.',
      'In the game it is a fighter that passes the speed of sound in level flight: the afterburner raises its thrust by more than half and takes it to 1,487 km/h high up, but drains the fuel about four times as fast. The pilot lights it for take-off, in a fight and when running down a distant target, and cuts it when only the fuel for the way home is left. While it burns, the exhaust nozzle opens and the flame shows behind it.',
    ),
    t(
      'Burnunda dört 20 mm M39 topu vardır; kanat altına dört ısı güdümlü Sidewinder takılabilir: AIM-9B, AIM-9E ya da AIM-9J. Hepsi yalnız sıcak egzozu görür: pilot hedefin birkaç kilometre arkasına yerleşir, başlığın hedefi gördüğünü bildiren tonu bekler ve öyle ateşler. AIM-9B yalnız yumuşak uçarken atılır; soğutmalı arayıcılarıyla E ve J egzozu daha uzaktan görür ve sert dönüşte de atılır, J hedefin peşinden daha sert döner. Kıran hedef yine de füzeden kurtulabilir, yakındakiyle topla dövüşülür. Bombardıman yükü dört 1000 lb bomba ve iki dış tanktır. Ağır olduğu için yavaşken geniş döner; hızını korur, dalıp vurur ve yeniden tırmanır.',
      'It has four 20 mm M39 cannon in the nose and can carry four heat-seeking Sidewinders under the wings: the AIM-9B, AIM-9E or AIM-9J. All of them see only the hot exhaust: the pilot settles a few kilometres behind the target, waits for the tone that says the seeker has it, and then fires. The AIM-9B can be fired only in gentle flight; with their cooled seekers the E and J see the exhaust from farther away and can also be fired in a hard turn, and the J turns harder after its target. A target that breaks can still escape the missile, and one that is close is fought with the guns. The bombing load is four 1,000 lb bombs and two drop tanks. Being heavy it turns wide when slow; it keeps its speed, dives, strikes and climbs again.',
    ),
  ],
};
