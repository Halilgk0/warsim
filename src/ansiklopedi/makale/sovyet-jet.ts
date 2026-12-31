// Sovyet uçakları, 1949–1961 (Yak-23, MiG-17F, MiG-19PT, MiG-21F-13, Su-7B, Yak-28B, Tu-4): ansiklopedi makaleleri (biçim ../tur.ts).
// Kaynaklar: en.wikipedia ve ru.wikipedia (Yak-23, MiG-17, MiG-19, MiG-21, Su-7, K-13, Yak-28, Tu-4), airwar.ru.

import { K, t, type Article } from '../tur';

const MIG = t('Mikoyan-Gurevich tasarım bürosu', 'Mikoyan-Gurevich design bureau');

export const YAK23: Article = {
  id: 'yak23',
  summary: t(
    'Kocaman bir motorun üstüne oturmuş küçücük bir gövde: iki ton ağırlığıyla döneminin en hızlı tırmanan jetlerinden.',
    'A tiny airframe sitting on top of a big engine: at two tonnes empty, one of the fastest-climbing jets of its day.',
  ),
  lead: t(
    'Yak-23, Yakovlev’in düz kanatlı son jet avcısıdır. Motoru burnun altında durur, egzozu kanadın hemen arkasında gövdenin altından çıkar, kuyruk ince bir kolun ucundadır. Küçük ve hafif olduğu için çok iyi tırmanıyor ve kolay dönüyordu; ama aynı yıl üretime giren geri çekik kanatlı MiG-15’in hızına yetişemedi. Yaklaşık 310 tane yapıldı, çoğu Sovyetler Birliği’nin müttefiklerinde uçtu.',
    'The Yak-23 was the last straight-winged jet fighter from Yakovlev. Its engine sits under the nose, the exhaust leaves beneath the fuselage just behind the wing, and the tail is carried on a slim boom. Small and light, it climbed superbly and turned easily, but it could not match the speed of the swept-wing MiG-15 that entered production at the same time. About 310 were built, and most of them flew with the allies of the Soviet Union.',
  ),
  facts: [
    { k: K.first, v: t('8 Temmuz 1947', '8 July 1947') },
    { k: K.service, v: t('1949 sonu', 'Late 1949') },
    { k: K.designer, v: t('Aleksandr Yakovlev’in tasarım bürosu', 'Alexander Yakovlev’s design bureau') },
    { k: K.maker, v: t('Tiflis’teki 31 numaralı fabrika', 'Factory No. 31 in Tbilisi') },
    { k: K.built, v: t('Yaklaşık 310 (1949–1951)', 'About 310 (1949–1951)') },
    { k: K.engine, v: t('Klimov RD-500 (Rolls-Royce Derwent V’in kopyası), 15,6 kN', 'Klimov RD-500 (a copy of the Rolls-Royce Derwent V), 15.6 kN') },
    { k: K.speed, v: t('925 km/sa, deniz seviyesinde', '925 km/h at sea level') },
    { k: K.guns, v: t('2 × 23 mm NR-23; kanat uçlarında iki tank ya da kanat altında iki küçük bomba', '2 × 23 mm NR-23; two wingtip tanks or two small bombs under the wings') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('8,73 m / 8,13 m', '8.73 m / 8.13 m') },
  ],
  sections: [
    {
      h: t('İzin beklemeden çizilen uçak', 'Drawn without waiting for permission'),
      p: [
        t(
          '1947’de tasarım bürolarından tek motorlu, düz kanatlı yeni bir jet avcısı istendi. Yakovlev istenen uçağın yanında, kendi kararıyla ikinci ve çok daha hafif bir uçak da çizdi. Riski azaltmak için önceki Yak-17’nin düzenini korudu, ama gövdeyi baştan, yük taşıyan metal kaplamayla kurdu. Pilot egzozun tam üstünde oturur; kuyruk kolunun altındaki çelik levhalar sıcak gazdan korur.',
          'In 1947 the design bureaux were asked for a new single-engined, straight-winged jet fighter. Beside the aircraft that had been ordered, Yakovlev drew a second and much lighter one on his own initiative. To limit the risk he kept the layout of the earlier Yak-17, but built the fuselage anew with a load-carrying metal skin. The pilot sits right above the exhaust, and steel plates under the tail boom protect it from the hot gas.',
        ),
        t(
          'Deneme pilotları kısa kalkışını, tırmanışını ve çevikliğini övdü; ağır kumandalarından, ısıtılmayan ve basınçlandırılmayan kokpitinden yakındı. Üretim ancak Ekim 1949’da Tiflis’te başlayabildi. O sırada aynı fabrikaya MiG-15 de verilmişti ve Yak-23’ün üretimi 1951’de sona erdi.',
          'Test pilots praised its short take-off, its climb and its agility, and complained about the heavy controls and the unheated, unpressurised cockpit. Production only got going at Tbilisi in October 1949. By then the same factory had been given the MiG-15 as well, and Yak-23 production ended in 1951.',
        ),
      ],
    },
    {
      h: t('Müttefiklerin elinde', 'In allied hands'),
      p: [
        t(
          'Uçak Bulgaristan, Çekoslovakya, Polonya ve Romanya’da daha uzun yaşadı. Bir Romen Yak-23’ü 28 Ekim 1952 gecesi hava sahasına giren bir Il-28’i önledi; bu, Romanya hava kuvvetlerinin ilk önlemesi oldu. Romanya uçağı 1960’a dek kullandı.',
          'The aircraft lived longer in Bulgaria, Czechoslovakia, Poland and Romania. On the night of 28 October 1952 a Romanian Yak-23 intercepted an Il-28 that had entered the country’s airspace, the first interception by the Romanian Air Force. Romania kept the type until 1960.',
        ),
        t(
          'Kaçırılan bir Yak-23 1953’te gizlice ABD’ye götürüldü, Amerikan işaretleriyle ve yalnız sabahın erken saatlerinde uçuruldu; onu pistte görenlere uçağın Bell X-5 olduğu söylendi. Polonyalı pilot Andrzej Abłamowicz 21 Eylül 1957’de kendi ağırlık sınıfında iki tırmanış rekoru kırdı: 3.000 metreye 119, 6.000 metreye 197 saniyede çıktı.',
          'A Yak-23 flown out by a defector was secretly taken to the United States in 1953. It flew in American markings and only early in the morning, and people who saw it on the runway were told it was a Bell X-5. On 21 September 1957 the Polish pilot Andrzej Abłamowicz set two climb records in its weight class: 3,000 metres in 119 seconds and 6,000 metres in 197.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda erken jetlerin en hafifidir: kısa koşar, hızlı tırmanır ve F-80 ile F-84’ün içinden döner. Düz kanadı yüzünden azami hızı 925 km/sa’te kalır; MiG-15 ya da F-86 uzaklaşmak isterse yetişemez.',
      'In the game it is the lightest of the early jets: it takes off in a short run, climbs fast and turns inside the F-80 and the F-84. Its straight wing holds it to 925 km/h, so a MiG-15 or an F-86 that wants to leave cannot be caught.',
    ),
    t(
      'İki 23 mm topunun 90’ar mermisi vardır; kısa ve yakından ateş etmesi gerekir. Yakıtı azdır, uzak devriyede kanat ucu tankları takılır. Yer hedefine yalnız iki 50 kg’lık bomba taşır.',
      'Its two 23 mm cannon have 90 rounds each, so it has to fire short bursts from close in. It carries little fuel and needs the wingtip tanks for a distant patrol. Against ground targets it can only take two 50 kg bombs.',
    ),
  ],
};

export const MIG17F: Article = {
  id: 'mig17',
  summary: t(
    'MiG-15’in daha geri çekik kanatlı ardılı; F sürümünde Sovyetler Birliği’nin ilk seri art yakıcılı avcı motoru var.',
    'The MiG-15’s more sharply swept successor; the F version brought the first afterburner on a Soviet production fighter.',
  ),
  lead: t(
    'MiG-17, MiG-15’in ses hızına yakın uçarken gösterdiği kusurları gidermek için çizildi: kanadı daha ince ve daha geri çekik, gövdesi yaklaşık bir metre daha uzun. 1953’te üretime giren MiG-17F’in motoruna art yakıcı eklendi ve tırmanma hızı neredeyse iki katına çıktı. Ses hızını düz uçuşta aşamasa da çevikliği ve ağır toplarıyla, kendisinden çok daha yeni jetlerin karşısında yıllarca iş gördü.',
    'The MiG-17 was drawn to cure the faults the MiG-15 showed close to the speed of sound: its wing is thinner and swept back further, and the fuselage is about a metre longer. The MiG-17F, in production from 1953, added an afterburner that nearly doubled the rate of climb. It could not pass the speed of sound in level flight, but its agility and heavy cannon kept it useful for years against much newer jets.',
  ),
  facts: [
    { k: K.first, v: t('14 Ocak 1950 (ilk örnek)', '14 January 1950 (prototype)') },
    { k: K.service, v: t('Ekim 1952; MiG-17F 1953', 'October 1952; MiG-17F in 1953') },
    { k: K.designer, v: MIG },
    { k: K.maker, v: t('Sovyet devlet fabrikaları; Polonya ve Çin’de lisansla', 'Soviet state factories; under licence in Poland and China') },
    { k: K.built, v: t('SSCB’de 1.685 MiG-17F (bütün sürümler 8.000’den fazla)', '1,685 MiG-17Fs in the USSR (over 8,000 of all versions)') },
    { k: K.engine, v: t('Klimov VK-1F, 26,5 kN, art yakıcıyla 33,8 kN', 'Klimov VK-1F, 26.5 kN, 33.8 kN with afterburner') },
    { k: K.speed, v: t('1.145 km/sa, 3.000 metrede', '1,145 km/h at 3,000 m') },
    { k: K.guns, v: t('1 × 37 mm N-37, 2 × 23 mm NR-23; iki dış tank ya da 500 kg’a dek bomba', '1 × 37 mm N-37, 2 × 23 mm NR-23; two drop tanks or up to 500 kg of bombs') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('9,63 m / 11,26 m', '9.63 m / 11.26 m') },
  ],
  sections: [
    {
      h: t('MiG-15’in kusurlarını düzeltmek', 'Putting the MiG-15 right'),
      p: [
        t(
          'MiG-15 Mach 0,92’yi güvenle aşamıyordu; hız frenleri o sınırda kendiliğinden açılırdı. Yeni kanat kökte 45, uçta 42 derece geri çekildi, inceltildi ve sertleştirildi. Her kanadın üstündeki akım çitleri ikiden üçe çıktı, gövdenin altına bir yüzgeç eklendi. Uçağın önü, takımı ve topları ise neredeyse aynı kaldı.',
          'The MiG-15 could not safely go beyond Mach 0.92; its airbrakes opened by themselves at that limit. The new wing was swept 45 degrees at the root and 42 further out, and made thinner and stiffer. The fences on each wing went from two to three, and a fin was added under the fuselage. The nose, landing gear and guns stayed almost the same.',
        ),
        t(
          'İlk örnek 14 Ocak 1950’de İvan İvaşçenko ile uçtu. İvaşçenko 17 Mart’ta, yatay kuyruğu titreşimden kopan uçakta öldü; yapı güçlendirildi ve uçak Eylül 1951’de üretime alındı. MiG-15 üretimine öncelik verildiği için birliklere ancak Ekim 1952’de ulaşabildi.',
          'The prototype first flew on 14 January 1950 with Ivan Ivashchenko at the controls. He was killed on 17 March when flutter tore off the tailplane; the structure was strengthened and the aircraft was accepted for production in September 1951. Because the MiG-15 had priority, it only reached units in October 1952.',
        ),
      ],
    },
    {
      h: t('Art yakıcı', 'The afterburner'),
      p: [
        t(
          'F harfi art yakıcılı motoru anlatır: egzoz borusuna püskürtülen ek yakıt itkiyi 26,5’ten 33,8 kN’a çıkarır. Arka gövde yeni egzoz ağzı ve büyütülen hız frenleriyle yeniden çizildi. MiG-17F uçağın en çok yapılan ve en çok satılan sürümü oldu; Polonya’da Lim-5, Çin’de J-5 adıyla da üretildi.',
          'The F stands for the engine with an afterburner: extra fuel sprayed into the jet pipe raises the thrust from 26.5 to 33.8 kN. The rear fuselage was redrawn with a new nozzle and larger airbrakes. The MiG-17F became the version most widely used abroad, and was also built in Poland as the Lim-5 and in China as the J-5.',
        ),
        t(
          'İlk kez 1958’de Tayvan Boğazı’nda F-86’larla karşılaştı. Vietnam’da ise kendisinden neredeyse iki kat hızlı uçaklarla dövüştü: hız kaybetmeden sıkı dönebildiği ve topu olduğu için, yakın dövüşe çekebildiği rakiplerine karşı tehlikeliydi.',
          'It first met F-86s over the Taiwan Strait in 1958. In Vietnam it fought aircraft nearly twice as fast: because it could turn tightly and carried cannon, it was dangerous to any opponent it could draw into a close fight.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda art yakıcısıyla MiG-15’ten ve F-86’dan hızlı tırmanır, onlardan sıkı döner. Ses hızının hemen altında 1.145 km/sa’e çıkar; ses üstü jetleri kovalayamaz ama dönüşe girenleri yakalar.',
      'In the game its afterburner makes it climb faster than the MiG-15 and the F-86, and it turns more tightly than either. It tops out at 1,145 km/h, just under the speed of sound: it cannot chase supersonic jets, but it catches those that stay to turn.',
    ),
    t(
      '37 mm’lik topunun tek isabeti bir avcıyı düşürebilir; ama yavaş atar ve 40 mermisi vardır. Yanındaki iki 23 mm topun 80’er mermisi olur. Güdümlü füze ve aldatıcı taşımaz: ısı güdümlü füze atan uçakların önünde kalmamalıdır. Kanat altına iki tank, iki FAB-250 ya da sekizer roketlik iki gondol alır.',
      'A single hit from its 37 mm cannon can bring down a fighter, but the gun fires slowly and has only 40 rounds. The two 23 mm cannon beside it have 80 rounds each. It carries no guided missiles and no decoys, so it should not stay in front of aircraft with heat-seeking missiles. Under the wings it takes two tanks, two FAB-250 bombs or two pods of eight rockets each.',
    ),
  ],
};

export const MIG19PT: Article = {
  id: 'mig19pt',
  summary: t(
    'Radarlı MiG-19P’nin ısı güdümlü füze taşıyacak biçimde değiştirilmiş deneme uçağı; yalnız bir tane yapıldı.',
    'A radar-equipped MiG-19P converted to carry heat-seeking missiles; only one was made.',
  ),
  lead: t(
    'MiG-19PT, her havada uçabilen radarlı önleyici MiG-19P’den çevrilen tek bir deneme uçağıdır. Kanatlarının altına, Amerikan Sidewinder’ının kopyası olan K-13 füzesi için iki ray takıldı. Uçak seriye girmedi: aynı füzeyi çok daha hızlı olan MiG-21 taşıyacaktı.',
    'The MiG-19PT was a single test aircraft converted from the MiG-19P, the radar-equipped all-weather interceptor. It was given two underwing rails for the K-13 missile, a copy of the American Sidewinder. It never went into production, because the much faster MiG-21 was about to carry the same missile.',
  ),
  facts: [
    { k: K.first, v: t('28 Ağustos 1954 (radarlı ilk örnek SM-7/1)', '28 August 1954 (SM-7/1, the first radar-equipped prototype)') },
    { k: K.service, v: t('Hizmete girmedi (deneme uçağı)', 'Never entered service (test aircraft)') },
    { k: K.designer, v: MIG },
    { k: K.maker, v: t('Gorki’deki devlet fabrikası (MiG-19P)', 'State factory at Gorky (MiG-19P)') },
    { k: K.built, v: t('1 (bir MiG-19P’den çevrildi)', '1 (converted from a MiG-19P)') },
    { k: K.engine, v: t('2 × Tumanski RD-9B; her biri 25,5 kN, art yakıcıyla 31,8 kN', '2 × Tumansky RD-9B; 25.5 kN each, 31.8 kN with afterburner') },
    { k: K.speed, v: t('Yaklaşık 1.430 km/sa, 10.000 metrede (MiG-19P)', 'About 1,430 km/h at 10,000 m (MiG-19P)') },
    { k: K.guns, v: t('Kanat köklerinde iki top; iki K-13 (R-3S) ısı güdümlü füze', 'Two cannon in the wing roots; two K-13 (R-3S) heat-seeking missiles') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('9,0 m / 13,0 m', '9.0 m / 13.0 m') },
  ],
  sections: [
    {
      h: t('Burnunda radar olan MiG-19', 'The MiG-19 with a radar in its nose'),
      p: [
        t(
          'Gündüz avcısı MiG-19 geliştirilirken bir yandan da gece ve bulutta hedef bulabilen bir sürüm hazırlandı. Radarlı ilk örnek SM-7/1 28 Ağustos 1954’te uçtu. Izumrud radarının iki anteni hava girişinin ortasına ve üst dudağına kondu; yer açmak için burundaki top çıkarıldı, yalnız kanat köklerindeki iki top kaldı. Hız borusu da burnun altından kanat ucuna taşındı.',
          'While the MiG-19 day fighter was being developed, a version that could find its target at night and in cloud was prepared alongside it. The first radar-equipped prototype, SM-7/1, flew on 28 August 1954. The two antennas of the Izumrud radar went into the middle and the upper lip of the air intake; the nose cannon was removed to make room, leaving only the two in the wing roots. The air-data boom moved from under the nose to the wing.',
        ),
        t(
          'Üretilen MiG-19P’yi, topları çıkarılıp yerine radar demetini izleyen dört füze takılan MiG-19PM izledi. Bu füzeyi vurana dek radarla hedefte tutmak gerekiyordu; yakın dövüşte işe yaramadı.',
          'The production MiG-19P was followed by the MiG-19PM, which lost its cannon for four missiles that rode along the radar beam. The radar had to be held on the target until they hit, and they were of little use in a close fight.',
        ),
      ],
    },
    {
      h: t('Bulunan Sidewinder', 'The Sidewinder that was found'),
      p: [
        t(
          '1958’de Tayvan Boğazı’ndaki çatışmalarda bir Amerikan AIM-9 füzesi, bir Çin MiG-17’sine patlamadan saplandı. Çinliler füzeyi Sovyetler Birliği’ne verdi; mühendisler onu parça parça kopyaladı. K-13 yalnız iki yıl sonra, 1960’ta sınırlı sayıda hizmete girdi.',
          'During the fighting over the Taiwan Strait in 1958, an American AIM-9 missile lodged in a Chinese MiG-17 without exploding. China passed it on to the Soviet Union, where engineers copied it part by part. The K-13 entered limited service only two years later, in 1960.',
        ),
        t(
          'Yeni füze MiG-19’da da denendi: gündüz avcısından çevrilen SM-9/3T ile radarlı MiG-19PT bu işin uçaklarıydı. Ama füzenin asıl taşıyıcısı ses hızının iki katına çıkan MiG-21 oldu ve MiG-19PT tek kaldı.',
          'The new missile was tried on the MiG-19 too: the SM-9/3T, converted from the day fighter, and the radar-equipped MiG-19PT were made for the purpose. But its real carrier was the Mach 2 MiG-21, and the MiG-19PT remained the only one of its kind.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda MiG-19’un iki art yakıcılı motorunu ve çevikliğini iki R-3S füzesiyle birleştirir. Füze yalnız hedefin sıcak egzozunu arkadan görür; düşmanın arkasına geçip ses gelince atılır. Radarı önündeki hedefi yakından izleyip nişangâha uzaklığı verir.',
      'In the game it joins the MiG-19’s two afterburning engines and agility with two R-3S missiles. The missile only sees the target’s hot exhaust from behind, so it is fired once the aircraft is on the enemy’s tail and the seeker growls. The radar tracks a target close ahead and gives the gunsight its range.',
    ),
    t(
      'Kanat köklerindeki iki 30 mm topun toplam 140 mermisi vardır. Yakıtı azdır: art yakıcıyla çabuk biter, uzak görevde iki dış tank gerekir. Füzelerin yerine iki FAB-250 bombası ya da sekizer roketlik iki gondol da takılabilir.',
      'The two 30 mm cannon in the wing roots share 140 rounds. Fuel is short: the afterburners drain it quickly, and a distant mission needs the two drop tanks. In place of the missiles it can carry two FAB-250 bombs or two pods of eight rockets each.',
    ),
  ],
};

export const MIG21F13: Article = {
  id: 'mig21',
  summary: t(
    'Dünyanın en çok üretilen ses üstü jetinin füze taşıyan ilk büyük seri sürümü.',
    'The first missile-armed, mass-produced version of the most-built supersonic jet in the world.',
  ),
  lead: t(
    'MiG-21, ses hızının iki katına çıkan küçük ve hafif bir avcıdır: ince bir gövde, üçgen bir kanat ve burnunda hareketli bir koni. 1960’ta üretime giren MiG-21F-13, ısı güdümlü füze taşıyan ilk sürümüydü. MiG-21 ailesinden yalnız Sovyetler Birliği’nde 10.645 uçak yapıldı ve yaklaşık altmış ülke bu uçağı kullandı.',
    'The MiG-21 is a small, light fighter that reaches twice the speed of sound: a slim fuselage, a triangular wing and a moving cone in the nose. The MiG-21F-13, in production from 1960, was the first version to carry heat-seeking missiles. The Soviet Union alone built 10,645 MiG-21s, and about sixty countries have flown the type.',
  ),
  facts: [
    { k: K.first, v: t('16 Haziran 1955 (üçgen kanatlı ilk örnek Ye-4)', '16 June 1955 (Ye-4, the first with the delta wing)') },
    { k: K.service, v: t('1960', '1960') },
    { k: K.designer, v: MIG },
    { k: K.maker, v: t('Gorki ve Moskova’daki devlet fabrikaları; Çekoslovakya’da lisansla 194 uçak', 'State factories at Gorky and Moscow; 194 under licence in Czechoslovakia') },
    { k: K.built, v: t('SSCB’de bütün sürümlerden 10.645', '10,645 of all versions in the USSR') },
    { k: K.engine, v: t('Tumanski R-11F-300, 38,3 kN, art yakıcıyla 56,4 kN', 'Tumansky R-11F-300, 38.3 kN, 56.4 kN with afterburner') },
    { k: K.speed, v: t('2.125 km/sa (yaklaşık Mach 2), yüksek irtifada', '2,125 km/h (about Mach 2) at high altitude') },
    { k: K.guns, v: t('1 × 30 mm NR-30; iki R-3S (K-13) füzesi, iki roket gondolu ya da iki bomba', '1 × 30 mm NR-30; two R-3S (K-13) missiles, two rocket pods or two bombs') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('7,15 m / 13,46 m (burun borusu hariç)', '7.15 m / 13.46 m (without the nose boom)') },
  ],
  sections: [
    {
      h: t('Geri çekik mi, üçgen mi?', 'Swept or triangular?'),
      p: [
        t(
          '1950’lerin başında Mikoyan’ın bürosu Mach 2 hızında uçacak hafif bir avcı için iki kanadı yan yana denedi: dik geri çekik bir kanat ve üçgen bir kanat. Üçgen kanatlı Ye-4 16 Haziran 1955’te uçtu ve bir yıl sonra Moskova’daki hava gösterisinde halka gösterildi. İnce ama yakıt alacak kadar derin olan üçgen kanat seçildi.',
          'In the early 1950s Mikoyan’s bureau tried two wings side by side for a light Mach 2 fighter: a sharply swept one and a triangular one. The delta-winged Ye-4 flew on 16 June 1955 and was shown to the public at the Moscow air display a year later. The delta, thin yet deep enough to hold fuel, was chosen.',
        ),
        t(
          'Burundaki koni hız arttıkça öne çıkar ve şok dalgasını hava girişinin dudağında tutar; motor böylece ses üstünde de düzgün hava alır. Küçük radarı yalnız hedefin uzaklığını ölçer: pilotu hedefe yerdeki radarlar götürürdü.',
          'The cone in the nose slides forward as the speed rises and holds the shock wave at the lip of the intake, so the engine breathes evenly beyond the speed of sound. The small radar only measures the distance to the target: it was radar stations on the ground that led the pilot to it.',
        ),
      ],
    },
    {
      h: t('F-13', 'The F-13'),
      p: [
        t(
          'Adındaki 13, taşıdığı K-13 füzesinden gelir. İki füzeye yer açmak için iki topundan biri çıkarıldı; sağdaki tek 30 mm topun yalnız 60 mermisi kaldı. Uçağın önü arkaya menteşeli tek parça bir camla kapanır: koltuk fırlatıldığında bu cam pilotla birlikte gider ve onu rüzgârdan korurdu.',
          'The 13 in the name comes from the K-13 missile. To make room for two of them one of its two cannon was removed, leaving a single 30 mm gun on the right with just 60 rounds. The cockpit closes with a one-piece canopy hinged at the front: when the seat was fired the canopy went with the pilot and shielded him from the wind.',
        ),
        t(
          'Kısa menzili ve az mermisi sonraki sürümlerde giderilmeye çalışıldı; onlar daha çok yakıt, daha güçlü radar ve daha çok silah aldı ama her biri bir öncekinden ağırdı. Pek çok pilot en hafif ve en iyi uçan MiG-21’in F-13 olduğunu söyler. Çin’in J-7’si de bu sürümden doğdu.',
          'Later versions tried to cure its short range and scant ammunition with more fuel, stronger radar and more weapons, but each was heavier than the last. Many pilots say the F-13 was the lightest and best-flying MiG-21 of all. China’s J-7 grew out of this version too.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda art yakıcısıyla çok hızlı tırmanır ve yüksekte 2.125 km/sa’e çıkar. Üçgen kanadı sert dönüşte hızı çabuk yer: tek geçişte vurup uzaklaşan bir önleyicidir, uzun dönüş savaşına girmemelidir.',
      'In the game it climbs very fast with its afterburner and reaches 2,125 km/h high up. Its triangular wing loses speed quickly in a hard turn: it is an interceptor that strikes in one pass and leaves, and it should stay out of long turning fights.',
    ),
    t(
      'İki R-3S füzesini hedefin arkasından atar. Tek topunun 60 mermisi dört saniyede biter. Gövde altı tankı menzilini uzatır. Kanat altına füze yerine iki UB-16 roket gondolu ya da 500 kg’a dek iki bomba takılabilir. Flare ve chaff taşımaz.',
      'It fires its two R-3S missiles from behind the target. The 60 rounds of its single cannon are gone in four seconds. A tank under the fuselage extends its range. In place of missiles the wings can carry two UB-16 rocket pods or two bombs of up to 500 kg. It has no flares or chaff.',
    ),
  ],
};

export const SU7B: Article = {
  id: 'su7b',
  summary: t(
    '1960’ların başlıca Sovyet avcı-bombardımanı: dev bir motor, 60 derece geri çekik kanat ve alçakta bile ses üstü hız.',
    'The main Soviet fighter-bomber of the 1960s: a huge engine, a wing swept 60 degrees and supersonic speed even down low.',
  ),
  lead: t(
    'Su-7 önce cephe avcısı olarak çizildi, ama o görevi daha küçük ve ucuz olan MiG-21 aldı. Güçlü motoru ve sağlam yapısı onu yer hedeflerine saldıracak hızlı bir uçak için uygun kılıyordu: güçlendirilen Su-7B 1960’ta birliklere girdi ve 1960’lar boyunca Sovyet avcı-bombardıman alaylarının belkemiği oldu. Çok yakıt yakıyor, uzun pist istiyordu; pilotlar ise onu uysal, dayanıklı ve alçakta çok hızlı bulurdu.',
    'The Su-7 was first drawn as a front-line fighter, but the smaller and cheaper MiG-21 took that job. Its powerful engine and sturdy structure suited a fast aircraft for attacking ground targets: the strengthened Su-7B reached units in 1960 and was the backbone of the Soviet fighter-bomber regiments through the 1960s. It burned a great deal of fuel and needed long runways, yet pilots found it docile, tough and very fast at low level.',
  ),
  facts: [
    { k: K.first, v: t('7 Eylül 1955 (S-1); Mart 1959 (Su-7B’nin ilk örneği S-22)', '7 September 1955 (S-1); March 1959 (S-22, prototype of the Su-7B)') },
    { k: K.service, v: t('Haziran 1960', 'June 1960') },
    { k: K.designer, v: t('Pavel Suhoy’un tasarım bürosu', 'Pavel Sukhoi’s design bureau') },
    { k: K.maker, v: t('Komsomolsk-na-Amure’deki devlet fabrikası', 'State factory at Komsomolsk-on-Amur') },
    { k: K.built, v: t('431 Su-7B (bütün Su-7’ler 1.847)', '431 Su-7Bs (1,847 of all Su-7s)') },
    { k: K.engine, v: t('Lyulka AL-7F-1, 66,7 kN, art yakıcıyla 94,1 kN', 'Lyulka AL-7F-1, 66.7 kN, 94.1 kN with afterburner') },
    { k: K.speed, v: t('2.120 km/sa, yüksek irtifada', '2,120 km/h at high altitude') },
    { k: K.guns, v: t('2 × 30 mm NR-30 (70’er mermi); 2.000 kg’a dek bomba ya da roket', '2 × 30 mm NR-30 (70 rounds each); up to 2,000 kg of bombs or rockets') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('9,31 m / 16,8 m', '9.31 m / 16.8 m') },
  ],
  sections: [
    {
      h: t('Kapanan büronun dönüşü', 'A bureau reopened'),
      p: [
        t(
          'Suhoy’un bürosu 1953’te yeniden açıldı ve ilk işi yeni bir ses üstü avcı oldu. S-1 adlı örnek 7 Eylül 1955’te uçtu: kanadı 60 derece geri çekikti, yatay kuyruğunun tamamı dönüyordu, burnundaki koni hıza göre öne arkaya kayıyordu. Nisan 1956’da 2.170 km/sa’e çıkarak Sovyet hız rekorunu kırdı.',
          'Sukhoi’s bureau was reopened in 1953, and its first task was a new supersonic fighter. The prototype, S-1, flew on 7 September 1955: its wing was swept 60 degrees, the whole tailplane moved, and the cone in the nose slid back and forth with speed. In April 1956 it reached 2,170 km/h, a Soviet speed record.',
        ),
        t(
          'Avcı Su-7’den yalnız 133 tane yapıldı; 1959’da öncelik MiG-21’e verildi. Uçağı kurtaran yeni bir görevdi: hava kuvvetleri alçaktan ve hızla vuracak, vurduktan sonra kendini koruyabilecek bir avcı-bombardıman istiyordu.',
          'Only 133 of the fighter version were made; in 1959 priority went to the MiG-21. A new role saved the aircraft: the air force wanted a fighter-bomber that could strike fast and low, and look after itself afterwards.',
        ),
      ],
    },
    {
      h: t('Alçakta hızlı, pistte ağır', 'Fast down low, heavy on the runway'),
      p: [
        t(
          'Su-7B alçaktan hızlı uçuşa göre güçlendirildi. Ama geri çekik kanadı yavaş uçmaya elvermiyordu: 340–360 km/sa ile iniyor ve bir fren paraşütü kullanıyordu. Art yakıcı depoları dakikalar içinde boşalttığı için askılarından ikisi çoğu kez tanka ayrılır, bombaya az yer kalırdı.',
          'The Su-7B was strengthened for fast flight at low level. But its swept wing would not fly slowly: it landed at 340–360 km/h with the help of a braking parachute. Because the afterburner emptied the tanks in minutes, two of its pylons usually went to drop tanks, which left little room for bombs.',
        ),
        t(
          'Kısa ve bozuk pistlere uygun sürümler, yeni takım, kalkış roketleri ve daha çok yakıtla bunları azaltmaya çalıştı. Çözümü uçları açılıp kapanan kanadıyla Su-17 getirdi. Su-7 Mısır, Suriye, Hindistan ve başka ülkelerin savaşlarında da uçtu; ağır hasarla üssüne dönebilmesiyle tanındı.',
          'Later versions tried to ease this with new landing gear, take-off rockets and more fuel for short and rough airfields. The real answer was the Su-17, whose outer wings could swing forward. The Su-7 also saw combat with Egypt, Syria, India and others, and was known for getting home with heavy damage.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda hızlı bir taarruz uçağıdır: hedefe alçaktan ve yüksek hızla girer, sığ dalışla bırakıp uzaklaşır. Alçakta da ses hızını aşar; ağır olduğu için dönüş savaşına uygun değildir.',
      'In the game it is a fast attacker: it comes in low and at high speed, releases in a shallow dive and leaves. It passes the speed of sound even at low level; being heavy, it is not made for turning fights.',
    ),
    t(
      'Dört askısına dört FAB-500 bombası, iki UB-16 roket gondolu ile iki bomba ya da gövde altına iki tank takılır. Kanat köklerindeki iki 30 mm topun 70’er mermisi vardır. Çok yakıt yakar: uzak hedefte tank gerekir ve kalkış koşusu uzundur. Güdümlü füze, flare ve chaff taşımaz.',
      'Its four pylons take four FAB-500 bombs, two UB-16 rocket pods with two bombs, or two tanks under the fuselage. The two 30 mm cannon in the wing roots have 70 rounds each. It burns a great deal of fuel: distant targets need the tanks, and its take-off run is long. It carries no guided missiles, flares or chaff.',
    ),
  ],
};

export const YAK28B: Article = {
  id: 'yak28b',
  summary: t(
    'Ses hızını aşan ilk seri Sovyet cephe bombardıman uçağı: iki kişilik, art yakıcılı iki motorlu, tekerleri gövdenin altında art arda.',
    'The first mass-produced Soviet tactical bomber to pass the speed of sound: a crew of two, two afterburning engines and wheels one behind the other under the fuselage.',
  ),
  lead: t(
    'Yak-28, Yakovlev’in iki motorlu jet ailesinin en çok yapılan üyesidir. Geri çekik kanadının altındaki iki motor, MiG-21’inkiyle aynı aileden art yakıcılı R-11’lerdir. Bombardıman sürümünde navigatör camlı burunda, pilot onun arkasındaki kabarcık kanopinin altında oturur; bombalar gövdenin ortasındaki bölmede taşınır. 1960’tan 1971’e dek bütün sürümlerinden 1.180 tane yapıldı ve hiçbiri dışarıya satılmadı.',
    'The Yak-28 was the most widely built of Yakovlev’s twin-engined jets. The two engines under its swept wing are afterburning R-11s, from the same family as the engine of the MiG-21. In the bomber version the navigator sits in the glazed nose and the pilot behind, under a bubble canopy; the bombs are carried in a bay in the middle of the fuselage. From 1960 to 1971 a total of 1,180 of all versions were built, and none was sold abroad.',
  ),
  facts: [
    { k: K.first, v: t('5 Mart 1958', '5 March 1958') },
    { k: K.service, v: t('1960’ların başı (seri üretim 1960’ta başladı)', 'Early 1960s (production began in 1960)') },
    { k: K.designer, v: t('Aleksandr Yakovlev’in tasarım bürosu', 'Alexander Yakovlev’s design bureau') },
    { k: K.maker, v: t('İrkutsk’taki uçak fabrikası', 'Aircraft factory in Irkutsk') },
    { k: K.built, v: t('Bütün sürümler 1.180 (1960–1971)', '1,180 of all versions (1960–1971)') },
    { k: K.engine, v: t('2 × Tumansky R-11AF2-300, her biri 46,0 kN, art yakıcıyla 59,8 kN', '2 × Tumansky R-11AF2-300, 46.0 kN each, 59.8 kN with afterburner') },
    { k: K.speed, v: t('1.830 km/sa, yüksek irtifada', '1,830 km/h at high altitude') },
    { k: K.guns, v: t('1 × 23 mm NR-23 (50 mermi); bölmede genellikle 1.200, en çok 3.000 kg bomba', '1 × 23 mm NR-23 (50 rounds); usually 1,200 kg and at most 3,000 kg of bombs in the bay') },
    { k: K.crew, v: t('2', '2') },
    { k: K.size, v: t('11,78 m / 20,02 m', '11.78 m / 20.02 m') },
  ],
  sections: [
    {
      h: t('Bisiklet gibi bir takım', 'Landing gear like a bicycle'),
      p: [
        t(
          'İnce kanatta tekerlere, gövdede ise iki takımın arasında bomba bölmesine yer gerekiyordu. Yakovlev çözümü art arda dizilen iki ayakta buldu: biri burnun arkasında, öteki bölmenin arkasında, ikisi de çift tekerli. Uçağı yana devrilmekten kanat uçlarındaki kılıflara katlanan iki ince destek koruyordu; aralarındaki uzaklık 10,7 metreydi.',
          'The thin wing had no room for wheels, and the fuselage needed space for a bomb bay. Yakovlev’s answer was two legs in line: one behind the nose and one behind the bay, each with a pair of wheels. Two slim outriggers, folding into fairings at the wingtips and standing 10.7 m apart, kept the aircraft from tipping over.',
        ),
        t(
          'Arka ayak önden kısa olduğu için uçak yerde burnu 6 derece yukarıda dururdu, böylece kalkışta burnu ayrıca kaldırmaya pek gerek kalmazdı. İnince kuyruktan açılan fren paraşütü koşuyu kısaltırdı.',
          'The rear leg was shorter than the front one, so the aircraft stood with its nose 6 degrees up and hardly had to be rotated for take-off. After landing, a braking parachute from the tail shortened the roll.',
        ),
      ],
    },
    {
      h: t('Bir uçak, birçok görev', 'One aircraft, many jobs'),
      p: [
        t(
          'Yak-28B Batı’da ilk kez 1961’de Tuşino’daki hava geçidinde görüldü ve önce avcı sanıldı. Onu yer vericilerinin yönlendirdiği Yak-28L ile haritalama radarlı Yak-28I izledi. Ailede keşif, radar karıştırma ve eğitim sürümleri de vardı; en çok yapılan ise füzeli önleme uçağı Yak-28P oldu.',
          'The West first saw the Yak-28B at the 1961 Tushino air display and took it for a fighter. It was followed by the Yak-28L, guided by transmitters on the ground, and the Yak-28I with a mapping radar. The family also had reconnaissance, radar-jamming and training versions, but the most numerous was the missile-armed Yak-28P interceptor.',
        ),
        t(
          '6 Nisan 1966’da motorları arızalanan bir Yak-28 Berlin’in üstünde düştü. Mürettebatı Boris Kapustin ile Yuri Yanov, atlamak yerine uçağı evlerin ötesindeki göle yöneltti ve ikisi de öldü. Bombardıman ve keşif sürümlerinin yerini zamanla Su-24 aldı; son Yak-28’ler 1990’ların başına dek uçtu.',
          'On 6 April 1966 a Yak-28 with failed engines came down over Berlin. Its crew, Boris Kapustin and Yuri Yanov, stayed with the aircraft and steered it past the houses into a lake; both were killed. The Su-24 gradually replaced the bomber and reconnaissance versions, and the last Yak-28s flew until the early 1990s.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Sovyetler Birliği’nin en hızlı bombardıman uçağıdır: yüksekte art yakıcısıyla 1.800 km/sa’i aşar, ses altı avcılar ona yetişemez. Bölmesinde en çok 3 ton taşır: sekiz FAB-250, altı FAB-500, iki FAB-1500 ya da tek FAB-3000. Bomba koşusunda bölmenin kapakları açılır, sonra kapanır.',
      'In the game it is the fastest Soviet bomber: up high with its afterburners it passes 1,800 km/h, and subsonic fighters cannot catch it. The bay takes up to 3 tonnes: eight FAB-250s, six FAB-500s, two FAB-1500s or a single FAB-3000. Its doors open for the bomb run and close again afterwards.',
    ),
    t(
      'Savunma tareti yoktur; tek silahı öne bakan, 50 mermili 23 mm toptur. Onu hızı korur, o yüzden yüksekten girip oyalanmadan çıkması iyidir. Art yakıcı yakıtı çabuk bitirir. Chaff atabilir, güdümlü füze taşımaz.',
      'It has no defensive turret; its only gun is a single forward-firing 23 mm cannon with 50 rounds. Speed is its protection, so it does best coming in high and leaving without delay. The afterburners empty the tanks quickly. It can drop chaff but carries no guided missiles.',
    ),
  ],
};

export const TU4: Article = {
  id: 'tu4',
  summary: t(
    'Sibirya’ya inen B-29’lardan parça parça kopyalanan, 23 mm toplu Sovyet stratejik bombardıman uçağı.',
    'The Soviet strategic bomber copied part by part from B-29s that landed in the Soviet Far East, armed with 23 mm cannon.',
  ),
  lead: t(
    'Tu-4, Boeing B-29’un Sovyet kopyasıdır. 1944’te Japonya akınlarından dönemeyen birkaç B-29 Sovyet topraklarına indi; uçaklar geri verilmedi ve Stalin, Tupolev’e birinin aynısını yapmasını buyurdu. Ölçüleri inçten milimetreye çevirmek, yeni alaşımlar ve yüzlerce cihaz üretmek gerekti. Yaklaşık üç yıl sonra uçan Tu-4, Sovyet havacılık sanayiini bir kuşak ileri taşıdı. 1952’ye dek 847 tane yapıldı.',
    'The Tu-4 was the Soviet copy of the Boeing B-29. In 1944 several B-29s that could not get home from raids on Japan came down on Soviet territory; they were not handed back, and Stalin ordered Tupolev to build an exact copy. Dimensions had to be turned from inches into millimetres, and new alloys and hundreds of instruments put into production. The Tu-4 flew about three years later and carried the Soviet aircraft industry forward by a generation. By 1952 a total of 847 had been built.',
  ),
  facts: [
    { k: K.first, v: t('19 Mayıs 1947', '19 May 1947') },
    { k: K.service, v: t('1949', '1949') },
    { k: K.designer, v: t('Andrey Tupolev’in tasarım bürosu (B-29’dan)', 'Andrei Tupolev’s design bureau (from the B-29)') },
    { k: K.built, v: t('847 (1947–1952)', '847 (1947–1952)') },
    { k: K.engine, v: t('4 × Shvetsov ASh-73TK, 18 silindirli, turbo kompresörlü, her biri 2.400 bg', '4 × Shvetsov ASh-73TK, 18-cylinder, turbo-supercharged, 2,400 hp each') },
    { k: K.speed, v: t('558 km/sa, 10.250 m’de', '558 km/h at 10,250 m') },
    { k: K.guns, v: t('Uzaktan kumandalı beş tarette 10 × 23 mm top (ilk serilerde 20 mm); 6.000 kg bomba', '10 × 23 mm cannon in five remotely controlled turrets (20 mm in the first series); 6,000 kg of bombs') },
    { k: K.crew, v: t('11', '11') },
    { k: K.size, v: t('43,05 m / 30,18 m', '43.05 m / 30.18 m') },
  ],
  sections: [
    {
      h: t('Bir uçağı sökmek', 'Taking an aircraft apart'),
      p: [
        t(
          'Moskova’ya uçurulan üç B-29’dan biri sökülüp ölçüldü, ikincisiyle deneme ve eğitim uçuşları yapıldı, üçüncüsü örnek olarak kenarda bekletildi. Aynısını yapma buyruğu sıkıydı: Sovyet paraşütü kullanmak için bile yüksek rütbeli bir generalden izin almak gerekiyordu.',
          'Of the three B-29s flown to Moscow, one was taken apart and measured, the second was used for test and training flights, and the third was kept as the pattern. The order to copy exactly was strict: even using Soviet parachutes needed permission from a high-ranking general.',
        ),
        t(
          'Yine de her şey aynı değildi. Motor Amerikan R-3350 değil, Shvetsov’un ASh-73TK’sıydı; saclar metrik ölçülerde yapıldığı için kalınlıkları biraz farklıydı; makineli tüfeklerin yerini toplar, telsizin yerini başka bir telsiz aldı.',
          'Not everything was the same, though. The engine was not the American R-3350 but Shvetsov’s ASh-73TK; the sheet metal came in metric gauges, so its thickness differed slightly; cannon took the place of the machine guns, and a different radio was fitted.',
        ),
      ],
    },
    {
      h: t('Dördüncü uçak', 'The fourth aircraft'),
      p: [
        t(
          '3 Ağustos 1947’de Tuşino’daki geçitte önce üç uçak göründü. Yabancı gözlemciler bunları el konulan B-29’lar sandı; arkadan dördüncü uçak gelince kopyanın yapıldığını anladılar. Tu-4 tek yönlü bir uçuşla Amerikan şehirlerine varabiliyordu, bu da ABD’nin hava savunmasına bakışını değiştirdi.',
          'At the Tushino parade on 3 August 1947 three aircraft appeared first. Foreign observers took them for the interned B-29s; when a fourth followed, they understood that the copy had been built. On a one-way flight the Tu-4 could reach American cities, and that changed how the United States looked at its air defence.',
        ),
        t(
          'Bir Tu-4A, Sovyetler Birliği’nin uçaktan attığı ilk atom bombasını bıraktı. Jet avcıların çağında ömrü kısa oldu: 1954’ten sonra yerini Tu-16’ya, ardından Tu-95’e bıraktı. Kalanlar 1960’larda yük taşıdı ve motor denemelerinde kullanıldı; bir bölümü Çin’e verildi.',
          'A Tu-4A dropped the first Soviet nuclear weapon to be released from an aircraft. In the age of jet fighters its career was short: from 1954 it gave way to the Tu-16 and then to the Tu-95. The remaining aircraft carried cargo and tested engines into the 1960s, and some went to China.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Sovyetler Birliği’nin en büyük bombardıman uçağıdır. İki bölmesinde 6 tona kadar bomba taşır: kırk FAB-100, on iki FAB-500, altı FAB-1000 ya da iki FAB-3000. Bomba koşusunda bölmelerin kapakları açılır, son bombadan sonra kapanır. Yavaş tırmanır ve uzun pist koşusu ister.',
      'In the game it is the largest Soviet bomber. Its two bays take up to 6 tonnes of bombs: forty FAB-100s, twelve FAB-500s, six FAB-1000s or two FAB-3000s. The bay doors open for the bomb run and close after the last bomb. It climbs slowly and needs a long take-off run.',
    ),
    t(
      'Sırtındaki ve karnındaki dört taretle kuyruk taretinde ikişer 23 mm top vardır; taretler nişancının hedefine döner. Topları B-29’un makineli tüfeklerinden ağır vurur, yine de jet avcılara karşı eskortla uçması iyidir.',
      'The four turrets above and below the fuselage and the one in the tail have two 23 mm cannon each, and they swing towards the gunner’s target. The cannon hit harder than the machine guns of the B-29, but against jet fighters it is still best flown with an escort.',
    ),
  ],
};
