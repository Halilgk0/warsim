// Ansiklopedi makaleleri, 1945–1954 uçakları (katalog yılına göre): savaşın son pervanelileri ve ilk jetler.

import { K, t, type Article } from '../tur';

export const A1945_1952: Article[] = [
  {
    id: 'meteor3',
    summary: t(
      'Müttefiklerin savaşta kullandığı tek jet avcısı; ilk işi V-1 uçan bombalarını avlamaktı.',
      'The only Allied jet fighter used in the war; its first job was hunting V-1 flying bombs.',
    ),
    lead: t(
      'Gloster Meteor, İngiltere’nin ilk jet avcısı ve İkinci Dünya Savaşı’nda muharebeye giren tek Müttefik jetidir. Düz kanatlı, iki motorlu Meteor 1944 yazında V-1 uçan bombalarına karşı kullanıldı. Savaştan sonra hız rekorları kırdı ve onlarca hava kuvvetinde uçtu.',
      'The Gloster Meteor was Britain’s first jet fighter and the only Allied jet to see combat in the Second World War. The straight-winged, twin-engined Meteor was used against V-1 flying bombs in the summer of 1944. After the war it set speed records and flew with dozens of air forces.',
    ),
    facts: [
      { k: K.first, v: t('5 Mart 1943', '5 March 1943') },
      { k: K.service, v: t('Temmuz 1944 (F.1); F.3 1944 sonu', 'July 1944 (F.1); the F.3 at the end of 1944') },
      { k: K.designer, v: t('George Carter (Gloster)', 'George Carter (Gloster)') },
      { k: K.maker, v: t('Gloster; sonra Armstrong Whitworth da', 'Gloster; later Armstrong Whitworth as well') },
      { k: K.built, v: t('Yaklaşık 3.900 (bütün sürümler)', 'About 3,900 (all variants)') },
      { k: K.engine, v: t('2 × Rolls-Royce Derwent I, santrifüj akışlı turbojet, her biri 8,9 kN', '2 × Rolls-Royce Derwent I centrifugal-flow turbojets, 8.9 kN each') },
      { k: K.speed, v: t('Yaklaşık 790 km/sa', 'About 790 km/h') },
      { k: K.guns, v: t('Burunda 4 × 20 mm Hispano', '4 × 20 mm Hispano in the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('13,11 m / 12,57 m', '13.11 m / 12.57 m') },
    ],
    sections: [
      {
        h: t('V-1 avcısı', 'V-1 hunter'),
        p: [
          t(
            'Meteor’un ilk birliği, Temmuz 1944’te Londra’ya fırlatılan V-1 uçan bombalarına karşı görevlendirildi. Ağustos 1944’te topları tutukluk yapan bir Meteor pilotu, kanat ucunu bir V-1’in kanadının altına sokup onu devirerek düşürdü. Savaşın son aylarında Meteor’lar Avrupa’ya da gönderildi, ama bir Me 262 ile hiç karşılaşmadılar.',
            'The Meteor’s first squadron was sent against the V-1 flying bombs launched at London in July 1944. In August 1944 a Meteor pilot whose guns had jammed brought down a V-1 by sliding his wingtip under its wing and tipping it over. In the last months of the war Meteors were sent to Europe too, but they never met an Me 262.',
          ),
        ],
      },
      {
        h: t('Savaştan sonra', 'After the war'),
        p: [
          t(
            'Kasım 1945’te özel hazırlanmış bir Meteor dünya hız rekorunu kırdı. Meteor sonraki on yılda RAF’ın ve birçok hava kuvvetinin ana jet avcısı oldu; Kore’de Avustralya birlikleriyle savaştı, ama ok kanatlı MiG-15 karşısında geride kaldı ve kara saldırısına kaydırıldı.',
            'In November 1945 a specially prepared Meteor set a world speed record. Over the next decade the Meteor was the main jet fighter of the RAF and many other air forces; it fought in Korea with Australian squadrons, but was outclassed by the swept-wing MiG-15 and moved to ground attack.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ilk İngiliz jetidir: pervanelilerden çok hızlıdır ve burnunda dört 20 mm top taşır. Erken jet motorları gaz koluna geç tepki verir; yavaşken hantaldır, hızını kaybetmemek gerekir.',
        'In the game it is the first British jet: much faster than the piston aircraft, with four 20 mm cannon in the nose. Its early jet engines respond slowly to the throttle; it is sluggish when slow, so it must keep its speed up.',
      ),
    ],
  },
  {
    id: 'meteor8',
    summary: t(
      'Meteor’un en çok yapılan sürümü: uzatılmış gövde, yeni kuyruk, damla kanopi; 1950’lerin başında RAF Avcı Komutanlığı’nın bel kemiği.',
      'The most-built Meteor: a stretched fuselage, a new tail and a teardrop canopy; the backbone of RAF Fighter Command in the early 1950s.',
    ),
    lead: t(
      '1940’ların sonunda Meteor F.4 yeni tasarımların gerisinde kalmaya başlamıştı. Gloster onu daha güçlü Derwent 8 motorları, uzatılmış bir gövde, yeni bir kuyruk, fırlatma koltuğu ve görüşü açan bir damla kanopiyle yeniledi. Değişiklikler önce bir F.4’te denendi; asıl prototip VT150 ilk kez 12 Ekim 1948’de Moreton Valence’ta uçtu. RAF’a teslimatlar Ağustos 1949’da başladı. F.8, 1950–55 arasında Hunter ve Swift gelene dek RAF Avcı Komutanlığı’nın ana avcısıydı ve birçok ülkeye satıldı.',
      'By the late 1940s the Meteor F.4 was falling behind newer designs. Gloster updated it with more powerful Derwent 8 engines, a stretched fuselage, a new tail, an ejection seat and a teardrop canopy with a much better view. The changes were first tried on a modified F.4; the true prototype, VT150, first flew at Moreton Valence on 12 October 1948, and deliveries to the RAF began in August 1949. From 1950 to 1955, until the Hunter and the Swift arrived, the F.8 was the main fighter of RAF Fighter Command, and it was sold to many countries.',
    ),
    facts: [
      { k: K.first, v: t('12 Ekim 1948 (asıl prototip VT150)', '12 October 1948 (the true prototype, VT150)') },
      { k: K.service, v: t('Ağustos 1949 (RAF’a ilk teslimatlar)', 'August 1949 (first deliveries to the RAF)') },
      { k: K.maker, v: t('Gloster ve Armstrong Whitworth; Hollanda’da Fokker, Belçika’da Fairey lisansla', 'Gloster and Armstrong Whitworth; under licence by Fokker in the Netherlands and Fairey in Belgium') },
      { k: K.built, v: t('Bütün Meteor’larla yaklaşık 3.900; en çok yapılan sürüm F.8', 'About 3,900 Meteors of all variants; the F.8 was the most-built') },
      { k: K.engine, v: t('2 × Rolls-Royce Derwent 8, santrifüj akışlı turbojet, her biri 16 kN (3.600 lbf)', '2 × Rolls-Royce Derwent 8 centrifugal-flow turbojets, 16 kN (3,600 lbf) each') },
      { k: K.speed, v: t('3.050 m’de 965 km/sa (600 mph); tavan 13.100 m', '965 km/h (600 mph) at 3,050 m; ceiling 13,100 m') },
      { k: K.guns, v: t('Burunda 4 × 20 mm Hispano Mk V; kanat altında roket ya da iki 1.000 lb bomba', '4 × 20 mm Hispano Mk V in the nose; rockets or two 1,000 lb bombs under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,33 m / 13,59 m', '11.33 m / 13.59 m') },
    ],
    sections: [
      {
        h: t('Uzayan gövde, yeni kuyruk', 'A longer fuselage and a new tail'),
        p: [
          t(
            'F.8’in gövdesi, ağırlık merkezini kaydırmak için 76 cm uzatıldı. Deneme uçuşlarında mermiler bitince uçağın kuyruk ağır kalıp yunuslama ekseninde kararsızlaştığı görüldü; Gloster sorunu, yarıda kalan tek motorlu G 42 (E.1/44) jet avcısının kuyruğunu Meteor’a takarak çözdü. Yeni kuyruk daha uzun ve düz kenarlıydı.',
            'The F.8’s fuselage was stretched by 76 cm to shift the centre of gravity. Flight trials showed that once the ammunition was spent the aircraft became tail-heavy and unstable in pitch; Gloster cured it by fitting the tail of the abandoned single-engined G 42 (E.1/44) jet fighter. The new tail was taller and straighter-edged.',
          ),
          t(
            'Derwent 8 motorları her biri 3.600 lbf (16 kN) itki veriyordu. Pilot artık bir Martin-Baker fırlatma koltuğunda oturuyordu ve “şişirilmiş” damla kanopi pilotun görüşünü çok iyileştirdi. Kanat, F.4’ten gelen kısa açıklıklı kanattı (11,33 m).',
            'The Derwent 8 engines gave 3,600 lbf (16 kN) of thrust each. The pilot now sat on a Martin-Baker ejection seat, and the “blown” teardrop canopy greatly improved the pilot’s view. The wing was the clipped wing inherited from the F.4 (11.33 m).',
          ),
        ],
      },
      {
        h: t('Kore’de 77. Filo', 'No. 77 Squadron in Korea'),
        p: [
          t(
            'Kore Savaşı’nda Avustralya Kraliyet Hava Kuvvetleri’nin 77. Filosu, Nisan–Temmuz 1951’de Mustang’lerinden Meteor F.8’e geçti ve 29 Temmuz 1951’de Meteor’la harekâta başladı. Ok kanatlı MiG-15 daha hızlıydı, yüksekte açıkça üstündü; Meteor’lar hava muharebesinden çekilip çoğunlukla eskorta ve yerel hava savunmasına verildi, Ocak 1952’den itibaren de yere saldırıya kaydırıldı. RAF, Meteor’a roket takılmasına henüz izin vermemişti; filo izni ve donanımı kendisi hazırlayıp kanat altına sekiz 60 lb başlıklı roket taktı. Filonun pilotlarına kaynağa göre üç ile beş arasında MiG düşürmesi sayılır.',
            'In the Korean War, No. 77 Squadron of the Royal Australian Air Force converted from its Mustangs to Meteor F.8s between April and July 1951 and began operations with the Meteor on 29 July 1951. The swept-wing MiG-15 was faster and clearly superior high up; the Meteors were taken out of air combat and given mainly escort and local air defence, and from January 1952 they were moved to ground attack. The RAF had not yet cleared the Meteor for rockets; the squadron cleared and fitted them itself, with eight rockets with 60 lb heads under the wings. Depending on the source, the squadron’s pilots are credited with between three and five MiGs.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda F.3’ten çok daha hızlı ve çok daha iyi tırmanan bir enerji avcısıdır: deniz seviyesinde 965 km/sa, 6.000 m’ye 3 dakikadan biraz fazla sürede çıkar. Yükseldikçe Mach sınırına takılır; 9.000 m’de hızı 890 km/sa’e iner. Alçakta sürekli dönüşte MiG-15’e denktir, ama MiG-15 yüksekte hem daha hızlı hem daha iyi tırmanır. Burnunda dört 20 mm top vardır; karın tankı, sekiz RP-3 roketi ya da iki 1.000 lb bomba taşıyabilir.',
        'In the game it is an energy fighter far faster than the F.3 and a far better climber: 965 km/h at sea level and a little over 3 minutes to 6,000 m. As it climbs it runs into its Mach limit; at 9,000 m its speed falls to 890 km/h. At low level it matches the MiG-15 in a sustained turn, but up high the MiG-15 is both faster and the better climber. Its nose carries four 20 mm cannon; it can take a ventral tank, eight RP-3 rockets or two 1,000 lb bombs.',
      ),
    ],
  },
  {
    id: 'attacker',
    summary: t(
      'Fleet Air Arm’da hizmete giren ilk jet avcısı: Spiteful’un laminer akışlı kanadı, tek Nene motoru ve hâlâ kuyruk tekeri.',
      'The first jet fighter to enter service with the Fleet Air Arm: the Spiteful’s laminar-flow wing, a single Nene and still a tailwheel.',
    ),
    lead: t(
      'Savaş sürerken Supermarine, en gelişmiş pervaneli avcısı Spiteful için tasarladığı laminer akışlı kanadı bir jet avcısında kullanmayı önerdi. Baş tasarımcı Joseph Smith’in Type 392’si, Spiteful’un kanadını ve kuyruk tekerli iniş takımını Rolls-Royce Nene motorlu yeni bir gövdeyle birleştiriyordu. Kara uçağı olarak yapılan ilk prototip TS409 27 Temmuz 1946’da Jeffrey Quill’in elinde uçtu; denizci prototip TS413 17 Haziran 1947’de Mike Lithgow’la havalandı. Attacker Ağustos 1951’de RNAS Ford’daki 800. Deniz Hava Filosu’yla hizmete girdi ve Fleet Air Arm’da hizmete giren ilk jet avcısı oldu.',
      'While the war was still on, Supermarine proposed using the laminar-flow wing designed for its most advanced piston fighter, the Spiteful, on a jet fighter. Chief designer Joseph Smith’s Type 392 married the Spiteful’s wing and tailwheel undercarriage to a new fuselage built around a Rolls-Royce Nene. The first prototype, TS409, built as a land plane, was flown by Jeffrey Quill on 27 July 1946; the naval prototype, TS413, followed on 17 June 1947 with Mike Lithgow at the controls. The Attacker entered service in August 1951 with 800 Naval Air Squadron at RNAS Ford, the first jet fighter to enter service with the Fleet Air Arm.',
    ),
    facts: [
      { k: K.first, v: t('27 Temmuz 1946 (kara prototipi TS409)', '27 July 1946 (the land-based prototype, TS409)') },
      { k: K.service, v: t('Ağustos 1951 (800. Deniz Hava Filosu, RNAS Ford)', 'August 1951 (800 Naval Air Squadron, RNAS Ford)') },
      { k: K.designer, v: t('Joseph Smith', 'Joseph Smith') },
      { k: K.maker, v: t('Vickers-Supermarine', 'Vickers-Supermarine') },
      { k: K.built, v: t('Üç prototipin dışında 182: 146’sı Fleet Air Arm’a, 36’sı Pakistan’a', '182 plus three prototypes: 146 for the Fleet Air Arm and 36 for Pakistan') },
      { k: K.engine, v: t('Rolls-Royce Nene, santrifüj akışlı turbojet, 22 kN (5.000 lbf)', 'Rolls-Royce Nene centrifugal-flow turbojet, 22 kN (5,000 lbf)') },
      { k: K.speed, v: t('Deniz seviyesinde 950 km/sa (590 mph); tavan 13.700 m', '950 km/h (590 mph) at sea level; ceiling 13,700 m') },
      { k: K.guns, v: t('Kanatlarda 4 × 20 mm Hispano Mk V; kanat altında roket ya da iki 1.000 lb bomba', '4 × 20 mm Hispano Mk V in the wings; rockets or two 1,000 lb bombs under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,25 m / 11,43 m', '11.25 m / 11.43 m') },
    ],
    sections: [
      {
        h: t('Pervanelinin kanadı, jetin motoru', 'A piston fighter’s wing, a jet engine'),
        p: [
          t(
            'Attacker’ın kanadı, Spiteful için tasarlanmış laminer akışlı kanattı ve ondan yalnız biraz büyütülmüştü. İniş takımı da Spiteful’dan geldi: burun tekeri yerine kuyruk tekeri. Bu düzen uçağı uçak gemisine indirmeyi epey zorlaştırıyordu. Denizci sürüm için karna büyük bir harici yakıt tankı, uzatılmış bir sırt yüzgeci ve katlanır kanat uçları eklendi.',
            'The Attacker’s wing was the laminar-flow wing designed for the Spiteful, only slightly enlarged. The undercarriage came from the Spiteful too: a tailwheel rather than a nosewheel, a layout that made the aircraft considerably harder to land on a carrier. For the naval version a large external ventral fuel tank, an extended dorsal fin and folding wingtips were added.',
          ),
          t(
            'Silahı dört 20 mm Hispano Mk V toptu: içtekilerde 167’şer, dıştakilerde 145’er mermi. FB.1, F.1’den çok az farklıydı; yere saldırı için kanat altında roket ya da bomba taşıyacak biçimde değiştirilmişti. Nene 102 motorlu FB.2’den South Marston’da 84 tane yapıldı; kanat altında sekiz askı noktası vardı.',
            'It was armed with four 20 mm Hispano Mk V cannon, the inboard guns with 167 rounds each and the outboard ones with 145. The FB.1 differed little from the F.1; it had been modified to carry rockets or bombs under the wings for ground attack. The FB.2, powered by the Nene 102, was built at South Marston, 84 of them, with eight underwing hardpoints.',
          ),
        ],
      },
      {
        h: t('Kısa bir cephe hizmeti', 'A short front-line career'),
        p: [
          t(
            'Fleet Air Arm’daki hizmeti boyunca hiçbir sürümü çatışmaya girmedi. Hawker Sea Hawk ve de Havilland Sea Venom gibi daha yetenekli avcılar gelince 1954’te cephe filolarından çekildi; yedek (RNVR) filolarda 1957’nin başına dek uçtu. Pakistan Kraliyet Hava Kuvvetleri, denizci donanımı çıkarılmış ve Nene 4 motorlu kara sürümünden 36 tane aldı ve onları 1964’e dek kullandı.',
            'None of its variants saw action in Fleet Air Arm service. As more capable fighters such as the Hawker Sea Hawk and the de Havilland Sea Venom arrived, it was taken out of front-line squadrons in 1954; it flew with the reserve (RNVR) squadrons until early 1957. The Royal Pakistan Air Force received 36 of a de-navalised, land-based version powered by the Nene 4 and used them until 1964.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda alçakta hızlı, yükseldikçe Mach sınırına takılan bir enerji avcısıdır: deniz seviyesinde 950 km/sa, 9.000 m’de 870 km/sa; 6.000 m’ye 4 dakikada çıkar. Kanat yükü yüksek olduğu için sürekli dönüşte Meteor F.8’in ve Vampire’ın gerisinde kalır; ok kanatlı MiG-15 ve F-86 her irtifada ondan hem daha hızlı hem daha iyi tırmanır. Kanatlarında dört 20 mm top vardır; karın tankıyla birlikte sekiz RP-3 roketi ya da tanksız iki 1.000 lb bomba taşıyabilir. Kuyruk tekerli bir jettir: yerde burnu havada durur.',
        'In the game it is an energy fighter, fast low down and running into its Mach limit as it climbs: 950 km/h at sea level, 870 km/h at 9,000 m, and 4 minutes to 6,000 m. With its high wing loading it trails the Meteor F.8 and the Vampire in a sustained turn, and the swept-wing MiG-15 and F-86 are both faster and better climbers at every altitude. Its wings carry four 20 mm cannon; it can carry eight RP-3 rockets together with a ventral tank, or two 1,000 lb bombs without one. It is a tailwheel jet: on the ground it sits nose-up.',
      ),
    ],
  },
  {
    id: 'f8f',
    summary: t(
      'En küçük gövdeye en büyük motor: tırmanışta ilk jetlerle yarışan son Grumman pervanelisi.',
      'The biggest engine in the smallest airframe: the last Grumman piston fighter, climbing like the early jets.',
    ),
    lead: t(
      'Grumman F8F Bearcat, olabildiğince küçük ve hafif bir gövdeye Hellcat’in dev R-2800 motorunu takarak yapılmış bir uçak gemisi avcısıdır. Tırmanışı ilk jetlerle yarışacak kadar iyiydi. Savaşa yetişmedi, ama pervaneli avcıların en iyilerinden biri sayılır; değiştirilmiş bir Bearcat 1989’da pervaneli uçaklar için dünya hız rekorunu kırdı.',
      'The Grumman F8F Bearcat was a carrier fighter made by fitting the Hellcat’s huge R-2800 engine into the smallest, lightest airframe possible. It climbed well enough to rival the early jets. It arrived too late for the war, but is counted among the best piston fighters; a modified Bearcat set the world speed record for piston-engined aircraft in 1989.',
    ),
    facts: [
      { k: K.first, v: t('21 Ağustos 1944', '21 August 1944') },
      { k: K.service, v: t('Mayıs 1945', 'May 1945') },
      { k: K.maker, v: t('Grumman', 'Grumman') },
      { k: K.built, v: t('Yaklaşık 1.265', 'About 1,265') },
      { k: K.engine, v: t('Pratt & Whitney R-2800-34W Double Wasp, 18 silindirli çift sıralı yıldız, yaklaşık 2.100 bg', 'Pratt & Whitney R-2800-34W Double Wasp, 18-cylinder twin-row radial, about 2,100 hp') },
      { k: K.speed, v: t('Yaklaşık 680 km/sa', 'About 680 km/h') },
      { k: K.guns, v: t('Kanatlarda 4 × 12,7 mm M2 Browning', '4 × .50 in M2 Browning in the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,92 m / 8,61 m', '10.92 m / 8.61 m') },
    ],
    sections: [
      {
        h: t('Kamikazelere karşı', 'Against the kamikazes'),
        p: [
          t(
            'ABD Donanması, kamikaze saldırılarına karşı küçük uçak gemilerinden de kalkabilecek, çok hızlı tırmanan bir önleme avcısı istiyordu. Grumman, Hellcat’in motorunu çok daha küçük bir gövdeye taktı; kabarcık kokpit ve hafif yapı Bearcat’i hem çevik hem de çok hızlı tırmanır yaptı. İlk birlik 1945 baharında hazırdı, ama savaş biterken henüz muharebeye girmemişti.',
            'The US Navy wanted an interceptor that climbed very fast and could also fly from small carriers, to counter the kamikaze attacks. Grumman fitted the Hellcat’s engine into a much smaller airframe; the bubble canopy and light structure made the Bearcat both agile and an outstanding climber. The first squadron was ready in the spring of 1945, but had not yet seen combat when the war ended.',
          ),
        ],
      },
      {
        h: t('Rekorlar ve Çinhindi', 'Records and Indochina'),
        p: [
          t(
            'Bearcat, ABD Donanması’nın gösteri takımı Blue Angels’ın ilk uçaklarından biriydi. Fransa onu Çinhindi Savaşı’nda kullandı; Tayland’ın hava kuvvetlerinde de uçtu. Yarış için değiştirilen “Rare Bear” adlı Bearcat, 1989’da pervaneli uçaklar için dünya hız rekorunu kırdı.',
            'The Bearcat was one of the first aircraft of the US Navy’s display team, the Blue Angels. France used it in the Indochina War, and it also flew with the Thai air force. A Bearcat modified for racing, “Rare Bear”, set the world speed record for piston-engined aircraft in 1989.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır ve araştırma ağacının ikinci aşamasındadır: tırmanışı çok güçlüdür, çok çeviktir ve acil güç kullanabilir. Dört 12,7 mm makinelisi vardır; menzili kısadır.',
        'In the game it is an energy fighter in the second stage of the research tree: it climbs very strongly, is very agile and has emergency power. It has four .50 in guns and a short range.',
      ),
    ],
  },
  {
    id: 'f4u4',
    summary: t(
      'Ters martı kanatlı Corsair: Pasifik’ten Kore’ye uzanan uzun bir hizmet.',
      'The gull-winged Corsair: a long career from the Pacific to Korea.',
    ),
    lead: t(
      'Vought F4U Corsair, ters martı kanadı ve upuzun burnuyla kolayca tanınan bir avcı ve avcı-bombardıman uçağıdır. Saatte 400 milin üstüne çıkan ilk Amerikan tek motorlu avcısıydı. Pasifik’te önce Deniz Piyadeleri’nin kara üslerinden savaştı; savaştan sonra Kore’de yakın hava desteğinin belkemiği oldu ve üretimi 1953’e kadar sürdü.',
      'The Vought F4U Corsair, instantly recognisable by its inverted gull wing and very long nose, was a fighter and fighter-bomber. It was the first American single-engined fighter to exceed 400 mph. In the Pacific it fought first from Marine Corps land bases; after the war it was the backbone of close air support in Korea, and production continued until 1953.',
    ),
    facts: [
      { k: K.first, v: t('29 Mayıs 1940 (XF4U-1)', '29 May 1940 (XF4U-1)') },
      { k: K.service, v: t('1942; F4U-4 1945', '1942; the F4U-4 in 1945') },
      { k: K.designer, v: t('Rex Beisel (Vought)', 'Rex Beisel (Vought)') },
      { k: K.maker, v: t('Vought; lisansla Goodyear ve Brewster', 'Vought; under licence by Goodyear and Brewster') },
      { k: K.built, v: t('Yaklaşık 12.500 (bütün sürümler)', 'About 12,500 (all variants)') },
      { k: K.engine, v: t('Pratt & Whitney R-2800-18W, 18 silindirli çift sıralı yıldız, yaklaşık 2.100 bg', 'Pratt & Whitney R-2800-18W, 18-cylinder twin-row radial, about 2,100 hp') },
      { k: K.speed, v: t('Yaklaşık 720 km/sa', 'About 720 km/h') },
      { k: K.guns, v: t('Kanatlarda 6 × 12,7 mm M2 Browning; bomba ve HVAR roket', '6 × .50 in M2 Browning in the wings; bombs and HVAR rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,5 m / 10,27 m', '12.5 m / 10.27 m') },
    ],
    sections: [
      {
        h: t('Ters martı kanat', 'The inverted gull wing'),
        p: [
          t(
            'Corsair’in dev R-2800 motoru çok büyük bir pervane döndürüyordu. Pervanenin yere değmemesi için iniş takımı uzun olmalıydı; ters martı kanat, iniş takımını kısa ve sağlam tutarken pervaneye yer açtı. Uzun burun ise iniş sırasında pilotun önünü görmesini zorlaştırıyordu; uçak bu yüzden uçak gemilerinde kullanılmaya ancak sonradan alındı.',
            'The Corsair’s huge R-2800 engine turned a very large propeller. To keep it clear of the ground, the undercarriage had to be long; the inverted gull wing made room for the propeller while keeping the undercarriage short and strong. The long nose made it hard for the pilot to see ahead when landing, which is why the aircraft was only later cleared for carrier operations.',
          ),
        ],
      },
      {
        h: t('Pasifik, Kore ve son dalaşlar', 'The Pacific, Korea and the last dogfights'),
        p: [
          t(
            'Deniz Piyadeleri Corsair’le Solomon Adaları’nda savaştı; Gregory “Pappy” Boyington’ın “Kara Koyun” filosu bunların en ünlüsüdür. Kore’de Corsair’ler kara birliklerine yakın destek verdi. 1969’da Honduras ile El Salvador arasındaki kısa savaşta Corsair’ler Mustang’lerle karşılaştı: bunlar pervaneli avcılar arasındaki son hava muharebeleriydi.',
            'The Marines fought with the Corsair in the Solomon Islands; Gregory “Pappy” Boyington’s “Black Sheep” squadron is the most famous. In Korea, Corsairs flew close support for the ground troops. In the short war between Honduras and El Salvador in 1969, Corsairs met Mustangs in what were the last air battles between piston-engined fighters.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır hattadır ve araştırma ağacının ikinci aşamasındadır. Hızlıdır, dayanıklıdır ve çok yük taşır; iki kademeli kompresörü yüksekte de güç verir. Altı 12,7 mm makinelisi vardır; bomba ve roketle kara hedeflerine gönderilebilir.',
        'In the game it is in the heavy line, in the second stage of the research tree. It is fast, tough and carries a large load; its two-stage supercharger gives it power high up too. It has six .50 in guns and can be sent against ground targets with bombs and rockets.',
      ),
    ],
  },
  {
    id: 'b29',
    summary: t(
      'Basınçlı kabinli dev stratejik bombardıman: pervaneli dönemin zirvesi.',
      'The giant pressurised strategic bomber: the peak of the piston era.',
    ),
    lead: t(
      'Boeing B-29 Superfortress, İkinci Dünya Savaşı’nın en gelişmiş bombardıman uçağıdır: basınçlı kabin, uzaktan kumandalı taretler ve dev Wright R-3350 motorları. Geliştirilmesi Manhattan Projesi’nden de pahalıya mal oldu. Japonya’ya karşı stratejik bombardımanı yürüttü; Hiroşima ve Nagazaki’ye atom bombalarını B-29’lar attı.',
      'The Boeing B-29 Superfortress was the most advanced bomber of the Second World War: a pressurised cabin, remotely controlled turrets and huge Wright R-3350 engines. Its development cost more than the Manhattan Project. It carried out the strategic bombing of Japan, and B-29s dropped the atomic bombs on Hiroshima and Nagasaki.',
    ),
    facts: [
      { k: K.first, v: t('21 Eylül 1942', '21 September 1942') },
      { k: K.service, v: t('1944', '1944') },
      { k: K.maker, v: t('Boeing; lisansla Bell ve Martin', 'Boeing; under licence by Bell and Martin') },
      { k: K.built, v: t('Yaklaşık 3.970', 'About 3,970') },
      { k: K.engine, v: t('4 × Wright R-3350 Duplex-Cyclone, 18 silindirli, turbo kompresörlü, her biri yaklaşık 2.200 bg', '4 × Wright R-3350 Duplex-Cyclone, 18-cylinder, turbo-supercharged, about 2,200 hp each') },
      { k: K.speed, v: t('Yaklaşık 575 km/sa, 7.600 m’de', 'About 575 km/h at 7,600 m') },
      { k: K.guns, v: t('Merkezi atış kontrollü, uzaktan kumandalı taretlerde 10–12 × 12,7 mm; 9.000 kg’a kadar bomba', '10–12 × .50 in in remotely controlled turrets with central fire control; up to 9,000 kg of bombs') },
      { k: K.crew, v: t('11', '11') },
      { k: K.size, v: t('43,1 m / 30,18 m', '43.1 m / 30.18 m') },
    ],
    sections: [
      {
        h: t('Zamanının ötesinde', 'Ahead of its time'),
        p: [
          t(
            'B-29’un mürettebat bölümleri basınçlıydı ve birbirine bir tünelle bağlıydı: ekip 9 km’nin üstünde oksijen maskesi ve kalın giysiler olmadan çalışabiliyordu. Taretler uzaktan kumandalıydı ve nişancılar, menzili ve hızı hesaba katan bir atış kontrol bilgisayarıyla nişan alıyordu. Yeni R-3350 motorları ise uzun süre sorun çıkardı; motor yangınları ilk yılların en büyük tehlikesiydi.',
            'The B-29’s crew compartments were pressurised and joined by a tunnel, so the crew could work above 9 km without oxygen masks and heavy clothing. The turrets were remotely controlled, and the gunners aimed through a fire-control computer that allowed for range and speed. The new R-3350 engines gave trouble for a long time; engine fires were the greatest danger of the early years.',
          ),
        ],
      },
      {
        h: t('Japonya üzerinde', 'Over Japan'),
        p: [
          t(
            'B-29’lar 1944’te Çin’den, sonra Mariana Adaları’ndan Japonya’ya akın etmeye başladı. Yüksek irtifadaki güçlü rüzgârlar isabeti bozunca General Curtis LeMay taktiği değiştirdi: B-29’lar geceleri alçaktan yangın bombası attı. Mart 1945’te Tokyo’ya yapılan akında on binlerce sivil öldü. Ağustos 1945’te “Enola Gay” Hiroşima’ya, “Bockscar” Nagazaki’ye atom bombası attı.',
            'B-29s began raiding Japan in 1944 from China, then from the Mariana Islands. When strong winds at high altitude spoiled their accuracy, General Curtis LeMay changed tactics: the B-29s dropped incendiaries from low level at night. The raid on Tokyo in March 1945 killed tens of thousands of civilians. In August 1945 “Enola Gay” dropped an atomic bomb on Hiroshima and “Bockscar” on Nagasaki.',
          ),
          t(
            'Sovyetler Birliği, Sibirya’ya zorunlu iniş yapan B-29’ları kopyalayarak Tu-4’ü yaptı. B-29 Kore Savaşı’nda da kullanıldı, ama MiG-15’ler karşısında gündüz akınlarından vazgeçildi.',
            'The Soviet Union built the Tu-4 by copying B-29s that had made forced landings in Siberia. The B-29 was also used in the Korean War, but daylight raids had to be abandoned in the face of the MiG-15.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda en ağır bombardıman uçağıdır ve araştırma ağacının ikinci aşamasındadır: çok yüksekten uçar, en büyük yüklerden birini taşır ve beş uzaktan kumandalı çift makineli taretle her yönü savunur. Çok dayanıklıdır, ama yavaş ve büyüktür; jet avcılarına karşı zorlanır.',
        'In the game it is the heaviest bomber, in the second stage of the research tree: it flies very high, carries one of the largest loads and defends every direction with five remotely controlled twin-gun turrets. It is very tough, but slow and large, and struggles against jet fighters.',
      ),
    ],
  },
  {
    id: 'me262u4',
    summary: t(
      'Burnunda tek 50 mm top taşıyan Me 262: bombardıman kollarına menzil dışından ateş etme denemesi.',
      'A Me 262 with a single 50 mm cannon in its nose: a trial at shooting bomber formations from out of range.',
    ),
    lead: t(
      'Messerschmitt Me 262 A-1a/U4, Me 262’nin burnundaki dört 30 mm topun yerine tek bir 50 mm Mauser MK 214 A takılmış deneme sürümüdür. Amaç, Amerikan bombardıman kollarına nişancıların menzili dışından ateş edip tek isabetle uçak düşürmekti. 1945 ilkbaharında iki uçak dönüştürülüp denendi; sürüm üretime alınmadı.',
      'The Messerschmitt Me 262 A-1a/U4 was a trial version of the Me 262 with a single 50 mm Mauser MK 214 A in place of the four 30 mm cannon in the nose. The aim was to fire on American bomber formations from beyond the reach of their gunners and bring an aircraft down with one hit. Two aircraft were converted and tested in the spring of 1945; the version was not put into production.',
    ),
    facts: [
      { k: K.first, v: t('1945 ilkbaharı (50 mm topla)', 'Spring 1945 (with the 50 mm cannon)') },
      { k: K.service, v: t('Hizmete girmedi; yalnız deneme uçakları', 'Never entered service; trial aircraft only') },
      { k: K.designer, v: t('Messerschmitt AG; top Mauser', 'Messerschmitt AG; cannon by Mauser') },
      { k: K.maker, v: t('Messerschmitt AG (Lechfeld’de dönüştürüldü)', 'Messerschmitt AG (converted at Lechfeld)') },
      { k: K.built, v: t('2 (Me 262 A-1a’dan dönüştürme)', '2 (converted from Me 262 A-1a)') },
      { k: K.engine, v: t('2 × Junkers Jumo 004B, eksenel akışlı turbojet, her biri 8,8 kN', '2 × Junkers Jumo 004B axial-flow turbojets, 8.8 kN each') },
      { k: K.speed, v: t('Bu sürüm için belgelenmiş değer yok; Me 262 A-1a yaklaşık 870 km/sa', 'No documented figure for this version; the Me 262 A-1a about 870 km/h') },
      { k: K.guns, v: t('Burunda 1 × 50 mm MK 214 A: dakikada 150 mermi, 920 m/sn, yaklaşık 30 mermi', '1 × 50 mm MK 214 A in the nose: 150 rounds a minute, 920 m/s, about 30 rounds') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,65 m / 10,6 m (namlu hariç)', '12.65 m / 10.6 m (without the barrel)') },
    ],
    sections: [
      {
        h: t('Nişancıların menzili dışından', 'From beyond the gunners’ reach'),
        p: [
          t(
            'Sıkı düzende uçan bombardıman uçaklarının onlarca makinelisi, yaklaşan avcı için en büyük tehlikeydi. Alman çözümlerinden biri, bu makinelilerin etkili menzilinin dışından ateş edebilecek kadar büyük bir toptu. 50 mm’lik toplar 5 cm Pak 38 tanksavar topundan türetildi: Rheinmetall’in BK 5’i Me 410’da kullanıldı, Mauser’in MK 214 A’sı ise Me 262 için düşünüldü.',
            'The dozens of machine guns of bombers flying in tight formation were the greatest danger to an approaching fighter. One German answer was a cannon big enough to fire from outside the effective range of those guns. The 50 mm weapons were derived from the 5 cm Pak 38 anti-tank gun: Rheinmetall’s BK 5 was used in the Me 410, while Mauser’s MK 214 A was meant for the Me 262.',
          ),
          t(
            'MK 214 A otomatik doldurmalıydı ve dakikada yaklaşık 150 mermi atıyordu; yaklaşık 1,5 kg’lık mermisi namludan 920 m/sn hızla çıkıyordu. Top dört metreden uzundu: Me 262’nin burnundaki dört MK 108 sökülüp yerine takıldığında namlusu burun ucundan yaklaşık iki metre dışarı taşıyordu.',
            'The MK 214 A was automatically loaded and fired about 150 rounds a minute; its shell of about 1.5 kg left the muzzle at 920 m/s. The gun was more than four metres long: when the four MK 108s in the Me 262’s nose were removed and it was fitted in their place, its barrel stuck out about two metres beyond the tip of the nose.',
          ),
        ],
      },
      {
        h: t('İki deneme uçağı', 'Two trial aircraft'),
        p: [
          t(
            'İki Me 262 A-1a (seri numaraları 111899 ve 170083) Lechfeld’de bu topla donatıldı ve Mart ile Nisan 1945’te denendi. Yer ve hava atışları yapıldı, ama sürüm üretime kabul edilmedi ve savaş birkaç hafta sonra bitti. Uçağın muharebede sonuç aldığına dair güvenilir bir kayıt yoktur.',
            'Two Me 262 A-1as (serial numbers 111899 and 170083) were fitted with the gun at Lechfeld and tested in March and April 1945. Ground and air firing trials were carried out, but the version was not accepted for production and the war ended a few weeks later. There is no reliable record of the aircraft achieving anything in combat.',
          ),
          t(
            '170083 numaralı uçak Lechfeld’de Amerikalıların eline geçti ve ele geçirilen Alman uçaklarını toplayan ekibe katıldı. Savaştan kısa süre sonra Cherbourg’a götürülürken motoru yandı; pilotu paraşütle atladı, uçak kayboldu.',
            'Aircraft 170083 fell into American hands at Lechfeld and joined the team collecting captured German aircraft. Shortly after the war, while being ferried to Cherbourg, it suffered an engine fire; its pilot bailed out and the aircraft was lost.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda bir bombardıman avcısıdır: gövdesi ve motorları Me 262 ile aynıdır, top yüzünden biraz daha ağırdır. Tek 50 mm topu saniyede 2,5 mermi atar ve 30 mermi taşır. Bombardıman kollarına arkadan yaklaşır, nişancıların menzili dışından, yaklaşık 1,3 kilometreden ateş açar ve nişancı menziline girmeden yana kırıp yeniden arkaya geçer; tek isabeti ağır hasar verir. Yavaş atışı yüzünden avcıları vurması zordur; bomba taşımaz.',
        'In the game it is a bomber destroyer: its airframe and engines are those of the Me 262, and the gun makes it a little heavier. Its single 50 mm cannon fires 2.5 rounds a second and carries 30. It closes on bomber formations from astern, opens fire from beyond the reach of their gunners at about 1.3 kilometres, then breaks away to the side before coming within their range and gets behind again; a single hit does heavy damage. Its slow fire makes fighters hard to hit, and it carries no bombs.',
      ),
    ],
  },
  {
    id: 'kikka',
    summary: t(
      'Japonya’nın ilk jet uçağı: savaşın bitmesinden bir hafta önce uçan küçük, çift motorlu taarruz uçağı.',
      'Japan’s first jet aircraft: a small twin-engined attack aircraft that flew a week before the war ended.',
    ),
    lead: t(
      'Nakajima Kikka (“portakal çiçeği”), Japon İmparatorluk Donanması için yapılan ilk jet uçağıdır. Görünüşü Me 262’ye benzer, ama ondan küçüktür ve iki zayıf Ne-20 motoruyla uçar. Gövdesinin altında tek bir bomba taşıyan bir taarruz uçağı olarak tasarlandı. İlk örnek 7 Ağustos 1945’te uçtu; savaş birkaç gün sonra bitti ve uçak hiç hizmete girmedi.',
      'The Nakajima Kikka (“orange blossom”) was the first jet aircraft built for the Imperial Japanese Navy. It looks like the Me 262, but it is smaller and flies on two weak Ne-20 engines. It was designed as an attack aircraft carrying a single bomb under its fuselage. The first example flew on 7 August 1945; the war ended a few days later and the aircraft never entered service.',
    ),
    facts: [
      { k: K.first, v: t('7 Ağustos 1945', '7 August 1945') },
      { k: K.service, v: t('Hizmete girmedi', 'Never entered service') },
      { k: K.designer, v: t('Kenichi Matsumura ve Kazuo Ohno (Nakajima)', 'Kenichi Matsumura and Kazuo Ohno (Nakajima)') },
      { k: K.maker, v: t('Nakajima', 'Nakajima') },
      { k: K.built, v: t('1 uçtu; savaş bittiğinde 20’yi aşkın uçak yapım aşamasındaydı', '1 flew; more than 20 were under construction when the war ended') },
      { k: K.engine, v: t('2 × Ishikawajima Ne-20, eksenel akışlı turbojet, her biri 4,66 kN (475 kgf)', '2 × Ishikawajima Ne-20 axial-flow turbojets, 4.66 kN (475 kgf) each') },
      { k: K.speed, v: t('696 km/sa (hesaplanan; denemelerde ulaşılmadı)', '696 km/h (estimated; not reached in testing)') },
      { k: K.guns, v: t('İlk örnek silahsızdı; gövde altında 500 ya da 800 kg bomba. Avcı sürümüne burunda 2 × 30 mm Tip 5 top planlandı', 'The first example was unarmed; a 500 or 800 kg bomb under the fuselage. Two 30 mm Type 5 cannon in the nose were planned for a fighter version') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10 m / 9,25 m', '10 m / 9.25 m') },
    ],
    sections: [
      {
        h: t('Elde kalan birkaç belgeden bir motor', 'An engine from a handful of documents'),
        p: [
          t(
            'Donanma 1944’te Nakajima’dan, Me 262’den esinlenen küçük, çift motorlu bir jet taarruz uçağı istedi. Uçak az malzemeyle yapılabilmeli, saklanabilmesi için kanatları katlanabilmeliydi. Kenichi Matsumura ve Kazuo Ohno’nun tasarımı bu yüzden basit tutuldu; ana iniş takımı Sıfır avcısından, burun tekerleği P1Y Ginga bombardıman uçağının kuyruk tekerleğinden alındı.',
            'In 1944 the Navy asked Nakajima for a small twin-engined jet attack aircraft inspired by the Me 262. It had to be buildable from few materials, and its wings had to fold so that it could be hidden. Kenichi Matsumura and Kazuo Ohno therefore kept the design simple; the main undercarriage came from the Zero fighter, and the nose wheel from the tail wheel of the P1Y Ginga bomber.',
          ),
          t(
            'Asıl güçlük motordu. Almanya’dan denizaltıyla gönderilen Jumo 004 ve BMW 003 çizimlerinin çoğu yolda kayboldu. Japon mühendisler BMW 003’ü elde kalan birkaç belge ve fotoğraftan yeniden tasarladı; ortaya çıkan Ne-20, Me 262’nin motorlarının yarısından biraz fazla itki veriyordu.',
            'The real difficulty was the engine. Most of the Jumo 004 and BMW 003 drawings sent from Germany by submarine were lost on the way. Japanese engineers redesigned the BMW 003 from the few documents and photographs that did arrive; the resulting Ne-20 gave a little more than half the thrust of the Me 262’s engines.',
          ),
        ],
      },
      {
        h: t('İki uçuş', 'Two flights'),
        p: [
          t(
            'İlk Kikka, Binbaşı Susumu Takaoka’nın kumandasında 7 Ağustos 1945’te Kisarazu’dan kalktı ve yaklaşık 20 dakikalık uçuşu sorunsuz geçti. Dört gün sonraki ikinci denemede kalkışı kısaltmak için roket takıldı; kalkış yarıda kesildi ve uçak pistin sonundaki hendeğe girip hasar gördü. Onarılmadan savaş bitti.',
            'The first Kikka took off from Kisarazu on 7 August 1945 with Lieutenant Commander Susumu Takaoka at the controls, and its flight of about 20 minutes went without trouble. On the second attempt four days later, rockets were fitted to shorten the take-off run; the take-off was abandoned and the aircraft ran into a ditch at the end of the runway and was damaged. The war ended before it could be repaired.',
          ),
          t(
            'Savaştan sonra yarım kalmış Kikkalardan biri Amerika Birleşik Devletleri’ne götürüldü; bugün Ulusal Hava ve Uzay Müzesi’nin koleksiyonundadır.',
            'After the war one of the unfinished Kikkas was taken to the United States; it is now in the collection of the National Air and Space Museum.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır hatta bir jet avcı-bombardımandır: gövdesinin altında 500 kg ya da ağır bomba askısıyla 800 kg bomba taşır, burnunda planlanan avcı sürümünün iki 30 mm topu vardır. Düz uçuşta hızlıdır (yaklaşık 690 km/sa), ama Ne-20 motorları zayıftır ve gaz koluna geç tepki verir: tırmanışı ve ivmesi son pervanelilerden geridir. Avcılarla dönüşe girmemeli, hızını korumalıdır.',
        'In the game it is a jet fighter-bomber in the heavy line: it carries a 500 kg bomb under its fuselage, or 800 kg with the heavy bomb rack, and has in its nose the two 30 mm cannon planned for the fighter version. It is fast in level flight (about 690 km/h), but its Ne-20 engines are weak and slow to respond to the throttle: its climb and acceleration fall short of the last piston fighters. It should not turn with fighters and should keep its speed up.',
      ),
    ],
  },
  {
    id: 'he162',
    summary: t(
      '“Halk avcısı”: 90 günde tasarlanıp uçurulan, sırtında motoru olan küçük jet.',
      'The “People’s Fighter”: a small jet with its engine on its back, designed and flown in 90 days.',
    ),
    lead: t(
      'Heinkel He 162 Salamander, savaşın son aylarında az malzemeyle çok sayıda üretilebilecek ucuz bir jet avcısı istenince doğdu: “Volksjäger”, yani halk avcısı. Tasarımdan ilk uçuşa yalnız 90 gün geçti. Hızlı ve çevikti, ama uçurması zordu ve yakıtı yarım saat kadar yetiyordu.',
      'The Heinkel He 162 Salamander was born when, in the last months of the war, a cheap jet fighter was wanted that could be built in large numbers from scarce materials: the “Volksjäger”, the People’s Fighter. Only 90 days passed from design to first flight. It was fast and agile, but hard to fly, and its fuel lasted about half an hour.',
    ),
    facts: [
      { k: K.first, v: t('6 Aralık 1944', '6 December 1944') },
      { k: K.service, v: t('1945 başı', 'Early 1945') },
      { k: K.designer, v: t('Siegfried Günter (Heinkel)', 'Siegfried Günter (Heinkel)') },
      { k: K.maker, v: t('Heinkel ve yeraltı fabrikaları', 'Heinkel and underground factories') },
      { k: K.built, v: t('Yaklaşık 320', 'About 320') },
      { k: K.engine, v: t('BMW 003E-1, eksenel akışlı turbojet, 7,8 kN (gövdenin üstünde)', 'BMW 003E-1 axial-flow turbojet, 7.8 kN (on top of the fuselage)') },
      { k: K.speed, v: t('Yaklaşık 790–900 km/sa (kaynağa ve irtifaya göre)', 'About 790–900 km/h (depending on source and altitude)') },
      { k: K.guns, v: t('Burunda 2 × 20 mm MG 151/20', '2 × 20 mm MG 151/20 in the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('7,2 m / 9,05 m', '7.2 m / 9.05 m') },
    ],
    sections: [
      {
        h: t('90 günde bir jet', 'A jet in 90 days'),
        p: [
          t(
            'Eylül 1944’te açılan yarışmayı Heinkel kazandı. Siegfried Günter’in tasarladığı küçük uçağın motoru gövdenin sırtına oturtuldu, kanatları kıt alüminyum yerine ahşaptan yapıldı. Pilot için fırlatma koltuğu vardı. Planlara göre uçağı kısa bir planör eğitiminden geçmiş genç pilotlar uçuracaktı; ama He 162 deneyimli pilotlar için bile affetmeyen bir uçaktı.',
            'Heinkel won the competition opened in September 1944. Siegfried Günter’s small design had its engine mounted on the back of the fuselage and wings made of wood instead of scarce aluminium. The pilot had an ejection seat. The plan was for young pilots with only brief glider training to fly it, but the He 162 was unforgiving even for experienced pilots.',
          ),
          t(
            'Ahşap kanatlarda kullanılan yapıştırıcı sorun çıkardı: asıl yapıştırıcının fabrikası bombalanınca kullanılan yedeği ahşabı zayıflattı ve uçuşta parçalanan uçaklar oldu.',
            'The glue used in the wooden wings caused problems: when the factory making the original glue was bombed, the substitute weakened the wood, and some aircraft broke up in flight.',
          ),
        ],
      },
      {
        h: t('Savaşın son haftaları', 'The last weeks of the war'),
        p: [
          t(
            'He 162’ler Nisan 1945’te tek bir avcı alayına verildi ve birkaç hava muharebesine girdi. Savaş bittiğinde birçoğu sağlam olarak Müttefiklerin eline geçti ve incelendi.',
            'He 162s went to a single fighter wing in April 1945 and took part in a few air battles. When the war ended many were captured intact by the Allies and studied.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji hattında bir jet avcısıdır: hızlı ve çeviktir, iki 20 mm topu vardır. Yakıtı yarım saat kadar yeter, motoru gaz koluna geç tepki verir ve tutunma kaybında sert biçimde vrilleye girer; dikkatli uçurulmalıdır.',
        'In the game it is a jet fighter in the energy line: fast and agile, with two 20 mm cannon. Its fuel lasts about half an hour, its engine responds slowly to the throttle and it snaps into a spin when it stalls, so it needs careful flying.',
      ),
    ],
  },
  {
    id: 'hornet3',
    summary: t(
      'Mosquito’nun yapım yöntemiyle kurulmuş tek kişilik, çift motorlu avcı: pervaneleri ters yönde dönen iki Merlin ve 760 km/sa.',
      'A single-seat twin-engined fighter built the Mosquito way: two Merlins turning their propellers in opposite directions, and 760 km/h.',
    ),
    lead: t(
      'de Havilland, DH.103 Hornet’i şirket girişimi olarak, başta Japonya’nın tek kişilik avcılarıyla çarpışacak uzun menzilli bir avcı olarak tasarladı. Prototip RR915 28 Temmuz 1944’te Hatfield’da, şirketin baş deneme pilotu Geoffrey de Havilland Jr.’ın elinde uçtu ve denemelerde yatay uçuşta 780 km/sa’e (485 mph) ulaştı. Savaş, Hornet filolara ulaşmadan bitti; uçak 1946’da RAF’ın 64. Filosu’yla hizmete girdi.',
      'de Havilland designed the DH.103 Hornet as a private venture: a long-range fighter meant to take on other single-seat fighters, above all those flown by Japan. The prototype, RR915, flew at Hatfield on 28 July 1944 in the hands of the company’s chief test pilot, Geoffrey de Havilland Jr., and in trials reached 780 km/h (485 mph) in level flight. The war ended before the Hornet reached the squadrons; it entered service with No. 64 Squadron RAF in 1946.',
    ),
    facts: [
      { k: K.first, v: t('28 Temmuz 1944 (RR915, Hatfield)', '28 July 1944 (RR915, Hatfield)') },
      { k: K.service, v: t('1946 (RAF, 64. Filo)', '1946 (No. 64 Squadron RAF)') },
      { k: K.maker, v: t('de Havilland', 'de Havilland') },
      { k: K.built, v: t('Sea Hornet’lerle birlikte 383; bunların 132’si F.3', '383 including the Sea Hornets; 132 of them F.3s') },
      { k: K.engine, v: t('2 × Rolls-Royce Merlin 130/131, her biri 2.070 hp; pervaneler ters yönde döner', '2 × Rolls-Royce Merlin 130/131, 2,070 hp each; the propellers turn in opposite directions') },
      { k: K.speed, v: t('6.700 m’de 760 km/sa (22.000 ft’te 472 mph)', '760 km/h at 6,700 m (472 mph at 22,000 ft)') },
      { k: K.guns, v: t('Burnun altında 4 × 20 mm Hispano V; kanat altında iki 1.000 lb bomba ya da sekiz RP-3 roketi', '4 × 20 mm Hispano V under the nose; two 1,000 lb bombs or eight RP-3 rockets under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('13,72 m / 11,18 m', '13.72 m / 11.18 m') },
    ],
    sections: [
      {
        h: t('Ahşap gövde, yapıştırılmış kanat', 'A wooden fuselage and a bonded wing'),
        p: [
          t(
            'Gövde Mosquito’nunkiyle aynı yöntemle yapılmıştı: çapraz levhalar hâlinde döşenmiş iki kontrplak katmanının arasında balsa dolgu. Kanatta ise ahşap üst yapıya, yeni Redux yapıştırıcısıyla gerilmeli Alclad alt kaplamalar yapıştırıldı. Kanat profili Mustang’in ve Tempest’inkine benzer laminer akışlı bir profildi; kirişler 8 yerine 10 yük katsayısına göre yeniden tasarlandı. Yatay kuyruk tümüyle metaldi, dikey kuyruk ise arka gövdeyle tek parçaydı.',
            'The fuselage was built exactly like the Mosquito’s: balsa sandwiched between plywood skins laid in diagonal panels. On the wing, stressed Alclad lower skins were bonded to the wooden upper structure with the new Redux adhesive. The wing used a laminar-flow section similar to those of the Mustang and the Tempest, and its spars were redesigned for a load factor of 10 instead of 8. The tailplane was all-metal, while the fin was integral with the rear fuselage.',
          ),
          t(
            'Motorlar, yardımcı donanımı ön kesiti ve sürüklemeyi en aza indirecek biçimde yeniden yerleştirilmiş “ince” Merlin 130 ve 131’lerdi. Pervaneleri ters yönde dönüyordu; bu bir İngiliz tasarımı için alışılmadıktı ve iki pervanenin tork etkisini ortadan kaldırıyordu. Kanatçıklar kırpık kanat uçlarına yakın dek uzanıyor, çok iyi yatış denetimi sağlıyordu; uçak özellikle yüksek yatış hızıyla övüldü.',
            'The engines were “slimline” Merlin 130s and 131s whose ancillaries had been repositioned to minimise frontal area and drag. The propellers turned in opposite directions, unusual for a British design, which did away with the torque of the two propellers. The ailerons ran out close to the clipped wingtips and gave excellent roll control; the aircraft was praised above all for its high rate of roll.',
          ),
        ],
      },
      {
        h: t('F.3', 'The F.3'),
        p: [
          t(
            '60 F.1’in ardından geliştirilmiş F.3 üretildi. İç yakıt 360 galondan (1.636 l) 432 galona (1.964 l) çıkarıldı, yatay kuyruk büyütüldü ve irtifa dümenlerinin denge boynuzları genişletildi; son F.1’lerden başlayarak dikey kuyruğun dibine bir sırt yüzgeci eklendi. F.3’ün kanadı dış yükler için güçlendirildi: kanat altına iki 200 galonluk tank, iki 1.000 lb bomba ya da sekiz RP-3 roketi takılabiliyordu. 132 F.3 yapıldı; Sea Hornet’lerle birlikte toplam 383 Hornet üretildi.',
            'The 60 F.1s were followed by the improved F.3. Internal fuel went up from 360 gallons (1,636 l) to 432 gallons (1,964 l), the tailplane was enlarged and the elevator horn balances grew; from the late F.1s onwards a fillet was added at the base of the fin. The F.3’s wing was stressed for external stores: two 200-gallon drop tanks, two 1,000 lb bombs or eight RP-3 rockets could be carried under the wings. 132 F.3s were built; with the Sea Hornets, 383 Hornets were produced in all.',
          ),
        ],
      },
      {
        h: t('Malaya', 'Malaya'),
        p: [
          t(
            'Hornet Uzak Doğu’da, Malaya Olağanüstü Hali sırasında taarruz avcısı olarak çarpıştı; orada Bristol Beaufighter’ların ve Supermarine Spitfire’ların yerini aldı. RAF’ta harekâta katılan son Hornet sürümü F.3’tü. Vampire gibi menzili artan jet avcıları geldikçe Hornet çabuk eskidi, ama jetlerden uzun menzili sayesinde Malaya’da 1955’e dek uçtu; 1956’da hizmetten çekildi.',
            'The Hornet saw combat in the Far East as a strike fighter during the Malayan Emergency, where it replaced Bristol Beaufighters and Supermarine Spitfires. The F.3 was the last Hornet variant to see operational RAF service. As longer-range jet fighters such as the Vampire evolved, the Hornet became obsolete fairly quickly, but its greater range than the jets kept it flying in Malaya until 1955; it was retired in 1956.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pervanelilerin en hızlılarındandır: deniz seviyesinde 617 km/sa, 7.000 m dolayında 750 km/sa; 5.000 m’ye 4,3 dakikada çıkar. Çift motorlu, ağır bir avcıdır: sürekli dönüşte Spitfire XIV, Tempest V ve P-51D gibi tek motorlu avcıların gerisinde kalır; hızını ve tırmanışını kullanarak dalıp vurmalıdır. Dört 20 mm topu burnun altında olduğu için mermileri kanat silahlarınınki gibi bir yakınsama mesafesine bağlı değildir. Kanat altında iki tank, iki 1.000 lb bomba ya da sekiz RP-3 roketi taşıyabilir.',
        'In the game it is among the fastest piston aircraft: 617 km/h at sea level and about 750 km/h around 7,000 m, reaching 5,000 m in 4.3 minutes. It is a heavy twin-engined fighter: in a sustained turn it trails single-engined fighters such as the Spitfire XIV, the Tempest V and the P-51D, so it should use its speed and climb to dive and strike. Its four 20 mm cannon sit under the nose, so their fire does not depend on a convergence distance the way wing guns do. It can carry two drop tanks, two 1,000 lb bombs or eight RP-3 rockets under the wings.',
      ),
    ],
  },
  {
    id: 'seafury',
    summary: t(
      'Pervaneli avcıların son ve en hızlılarından: Kore’de bir MiG-15 bile düşürdü.',
      'One of the last and fastest piston fighters: in Korea it even shot down a MiG-15.',
    ),
    lead: t(
      'Hawker Sea Fury, İngiliz donanmasının son pervaneli avcısıdır ve hizmete girmiş en hızlı pervaneli uçaklardan biridir. 2.480 bg’lik Bristol Centaurus motoru, dört 20 mm topu ve roketleriyle Kore Savaşı’nda uçak gemilerinden kalkıp kara hedeflerine saldırdı; bir Sea Fury pilotu bir MiG-15 jetini düşürdü.',
      'The Hawker Sea Fury was the Royal Navy’s last piston-engined fighter and one of the fastest piston aircraft ever to enter service. With its 2,480 hp Bristol Centaurus engine, four 20 mm cannon and rockets, it flew from carriers in the Korean War to attack ground targets; one Sea Fury pilot shot down a MiG-15 jet.',
    ),
    facts: [
      { k: K.first, v: t('21 Şubat 1945 (Sea Fury prototipi)', '21 February 1945 (Sea Fury prototype)') },
      { k: K.service, v: t('1947', '1947') },
      { k: K.designer, v: t('Sydney Camm', 'Sydney Camm') },
      { k: K.maker, v: t('Hawker', 'Hawker') },
      { k: K.built, v: t('Yaklaşık 860', 'About 860') },
      { k: K.engine, v: t('Bristol Centaurus XVIII, 18 silindirli kovan valfli yıldız, 2.480 bg', 'Bristol Centaurus XVIII, 18-cylinder sleeve-valve radial, 2,480 hp') },
      { k: K.speed, v: t('Yaklaşık 740 km/sa', 'About 740 km/h') },
      { k: K.guns, v: t('Kanatlarda 4 × 20 mm Hispano; 12 × RP-3 roket ya da 2 × 1.000 lb bomba', '4 × 20 mm Hispano in the wings; 12 × RP-3 rockets or 2 × 1,000 lb bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,7 m / 10,57 m', '11.7 m / 10.57 m') },
    ],
    sections: [
      {
        h: t('Tempest’in küçük kardeşi', 'The Tempest’s little brother'),
        p: [
          t(
            'Sea Fury, Hawker Tempest’in daha küçük ve hafif bir gövdeye indirgenmiş hâlinden doğdu. Savaşın sonunda RAF ilgisini kaybedince proje donanmaya kaldı. Dev Centaurus motoru beş palalı bir pervane döndürüyordu; Sea Fury ses hızına yaklaşan jetlerin geldiği yıllarda pervaneli avcının zirvesiydi.',
            'The Sea Fury grew out of a smaller, lighter version of the Hawker Tempest. When the RAF lost interest at the end of the war, the project went on for the Navy. The huge Centaurus engine turned a five-bladed propeller; at a time when jets approaching the speed of sound were arriving, the Sea Fury was the peak of the piston fighter.',
          ),
        ],
      },
      {
        h: t('Kore ve sonrası', 'Korea and after'),
        p: [
          t(
            'Kore Savaşı’nda İngiliz ve Avustralya uçak gemilerinden kalkan Sea Fury’ler köprülere, demiryollarına ve birliklere saldırdı. Ağustos 1952’de Teğmen Peter Carmichael’ın da içinde olduğu bir Sea Fury kolu, saldırıya uğradığı MiG-15’lerden birini düşürdü. Sea Fury Hollanda, Kanada, Avustralya, Pakistan ve Küba gibi ülkelerde de uçtu; bugün hava yarışlarının sevilen uçaklarındandır.',
            'In the Korean War, Sea Furies from British and Australian carriers attacked bridges, railways and troops. In August 1952 a flight of Sea Furies that included Lieutenant Peter Carmichael shot down one of the MiG-15s attacking it. The Sea Fury also flew with the Netherlands, Canada, Australia, Pakistan and Cuba, among others, and is a favourite at air races today.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araştırma ağacının ikinci aşamasında, hafif hatta bir pervaneli avcıdır: çok hızlıdır, dört 20 mm topu güçlüdür ve iki kademeli kompresörüyle yüksekte de güçlüdür. Bomba ya da 12 roketle avcı-bombardıman olarak da kullanılır.',
        'In the game it is a piston fighter in the light line, in the second stage of the research tree: very fast, with four powerful 20 mm cannon, and strong high up thanks to its two-stage supercharger. With bombs or 12 rockets it also serves as a fighter-bomber.',
      ),
    ],
  },
  {
    id: 'yak9p',
    summary: t(
      'Yak-9 ailesinin son ve en güçlü üyesi: VK-107A motorlu, tümüyle metal kanatlı, üç toplu.',
      'The last and most powerful member of the Yak-9 family: VK-107A engine, all-metal wing, three cannons.',
    ),
    lead: t(
      'Yak-9P, Aleksandr Yakovlev’in bürosunun Yak-9 ailesinden gelen son seri avcıdır. Yak-9U’nun güçlü VK-107A motorlu gövdesini tümüyle metal bir kanatla birleştirdi ve üç 20 mm B-20 topuyla silahlandı: biri pervane göbeğinden, ikisi kaportanın üstünden ateş eder. Sovyet hava kuvvetlerinde kısa sürede yerini jetlere bıraktı ama birçok müttefik ülkenin hava kuvvetlerinde yıllarca uçtu.',
      'The Yak-9P is the last production fighter of the Yak-9 family from Aleksandr Yakovlev’s bureau. It combined the Yak-9U’s airframe with its powerful VK-107A engine and an all-metal wing, and was armed with three 20 mm B-20 cannons: one fires through the propeller hub, two over the cowling. In the Soviet air force it soon gave way to jets, but it flew for years in the air forces of several allied countries.',
    ),
    facts: [
      { k: K.first, v: t('1942 (Yak-9)', '1942 (Yak-9)') },
      { k: K.service, v: t('1946 (Yak-9P)', '1946 (Yak-9P)') },
      { k: K.designer, v: t('Aleksandr Yakovlev', 'Aleksandr Yakovlev') },
      { k: K.built, v: t('Yak-9 ailesi bütün sürümleriyle 16.000’i aşkın', 'More than 16,000 for the whole Yak-9 family') },
      { k: K.engine, v: t('Klimov VK-107A, 12 silindirli V sıra motor, kalkışta 1.650 bg', 'Klimov VK-107A, 12-cylinder V inline, 1,650 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 650–670 km/sa, 5.000 m dolaylarında', 'About 650–670 km/h at around 5,000 m') },
      { k: K.guns, v: t('3 × 20 mm B-20: göbekte bir, kaportada iki', '3 × 20 mm B-20: one in the hub, two in the cowling') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,74 m / 8,55 m', '9.74 m / 8.55 m') },
    ],
    sections: [
      {
        h: t('Yak-9 ailesi', 'The Yak-9 family'),
        p: [
          t(
            'Yak-9, Yak-1’den ve onun iki kişilik eğitim sürümünden avcıya dönüştürülen Yak-7’den doğdu. Kanat kirişlerinde ahşap yerine metal kullanılınca kazanılan ağırlık daha çok yakıta ayrıldı; uçak 1942’nin sonunda Yak-9 adıyla birliklere girdi. Sonraki yıllarda uzun menzilli, ağır toplu ve bombardıman eskortu sürümleri yapıldı. Bütün sürümleriyle en çok üretilen Sovyet avcılarından biri oldu.',
            'The Yak-9 grew out of the Yak-1 and the Yak-7, a two-seat trainer version of it turned into a fighter. When metal replaced wood in the wing spars, the weight saved went into more fuel; the aircraft reached the units as the Yak-9 at the end of 1942. Long-range, heavy-cannon and bomber-escort versions followed in the next years. Counting all its versions, it became one of the most-produced Soviet fighters.',
          ),
        ],
      },
      {
        h: t('VK-107A ve Yak-9P', 'The VK-107A and the Yak-9P'),
        p: [
          t(
            'Daha güçlü VK-107A motoruyla Yak-9U geldi: yağ soğutucuları burnun altından kanat köklerinin hücum kenarına alındı, radyatör teknesi geriye kaydı, kapağın arkasındaki sırta cam bir bitiş eklendi. Yak-9P bu gövdeyi tümüyle metal bir kanatla birleştirdi ve iki makineli yerine kaportaya iki 20 mm top kondu.',
            'The Yak-9U came with the more powerful VK-107A engine: the oil coolers moved from under the nose to the leading edges of the wing roots, the radiator bath moved aft and a glazed fairing was added to the spine behind the canopy. The Yak-9P combined this airframe with an all-metal wing, and two 20 mm cannons replaced the machine guns in the cowling.',
          ),
          t(
            'Uçak Polonya, Macaristan, Bulgaristan ve Arnavutluk gibi ülkelerin hava kuvvetlerine verildi. Kore Savaşı’nın başında Kuzey Kore’nin hava kuvvetlerinde de Yak-9’lar vardı.',
            'The aircraft went to the air forces of countries such as Poland, Hungary, Bulgaria and Albania. At the start of the Korean War there were Yak-9s in the North Korean air force too.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dönüş avcısıdır: alçak ve orta irtifada hızlıdır, iyi tırmanır ve iyi döner. Göbekte bir, kaportada iki 20 mm B-20 topu taşır; dış yük taşımaz.',
        'In the game it is a turn fighter: fast at low and medium altitude, it climbs and turns well. It carries one 20 mm B-20 cannon in the hub and two in the cowling; it carries no external stores.',
      ),
    ],
  },
  {
    id: 'mig9',
    summary: t(
      'Mikoyan ve Gureviç bürosunun ilk jet avcısı: 1946’da uçtu, iki motoru gövdenin altında yan yanaydı. 610 tane yapıldı.',
      'The Mikoyan and Gurevich bureau’s first jet fighter: it flew in 1946 with its two engines side by side in the lower fuselage. 610 were built.',
    ),
    lead: t(
      'MiG-9, Artyom Mikoyan ile Mihail Gureviç’in bürosunun tasarladığı ilk jet avcısıdır. İki turbojet motoru gövdenin altında yan yana durur, burundaki büyük girişten hava alır ve lüleleri kanadın arkasında gövdenin altından çıkar. Burnunda bir 37 mm ve iki 23 mm top taşır. 24 Nisan 1946’da, Yak-15 ile aynı gün uçtu; 1946–48 arasında 610 tane yapıldı ve Sovyet hava kuvvetlerinin ilk seri üretilen jet avcılarından oldu.',
      'The MiG-9 is the first jet fighter designed by the bureau of Artem Mikoyan and Mikhail Gurevich. Its two turbojets sit side by side in the lower fuselage, breathe through the large intake in the nose and exhaust under the fuselage behind the wing. It carries one 37 mm and two 23 mm cannons in its nose. It flew on 24 April 1946, the same day as the Yak-15; 610 were built in 1946–48, and it became one of the Soviet air force’s first series-built jet fighters.',
    ),
    facts: [
      { k: K.first, v: t('24 Nisan 1946', '24 April 1946') },
      { k: K.service, v: t('1948', '1948') },
      { k: K.designer, v: t('Artyom Mikoyan, Mihail Gureviç', 'Artem Mikoyan, Mikhail Gurevich') },
      { k: K.built, v: t('610 (1946–48)', '610 (1946–48)') },
      { k: K.engine, v: t('2 × RD-20 (BMW 003A’nın Sovyet kopyası), eksenel akışlı turbojet, her biri 7,8 kN', '2 × RD-20 (a Soviet copy of the BMW 003A) axial-flow turbojets, 7.8 kN each') },
      { k: K.speed, v: t('910 km/sa (4.500 m’de), deniz seviyesinde 864 km/sa', '910 km/h (at 4,500 m), 864 km/h at sea level') },
      { k: K.guns, v: t('1 × 37 mm N-37 (40 mermi), 2 × 23 mm NS-23 (80’er mermi)', '1 × 37 mm N-37 (40 rounds), 2 × 23 mm NS-23 (80 rounds each)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10 m / 9,75 m', '10 m / 9.75 m') },
    ],
    sections: [
      {
        h: t('Alman motorlarıyla', 'With German engines'),
        p: [
          t(
            'Sovyet turbojetleri henüz hazır değildi; büro, ele geçirilen BMW 003 motorlarının çevresinde bir avcı tasarladı. Motorlar gövdenin altına yan yana yerleştirildi, böylece burun girişi kısa ve düz bir kanalla motorlara ulaşıyordu. Bunun bedeli kuyruk kirişinin altıydı: sıcak gaz oraya çarptığı için kirişin altı çelik bir ısı kalkanıyla kaplandı. Seri uçaklarda motorlar, BMW 003A’nın Sovyet kopyası RD-20’lerdi.',
            'Soviet turbojets were not yet ready, so the bureau designed a fighter around captured BMW 003 engines. The engines were placed side by side in the lower fuselage, so the nose intake reached them through a short, straight duct. The price was paid under the tail boom: the hot exhaust struck it, so its underside was covered with a steel heat shield. In series aircraft the engines were RD-20s, the Soviet copy of the BMW 003A.',
          ),
          t(
            'İlk örnek I-300 adıyla 24 Nisan 1946’da uçtu; aynı gün Yakovlev’in Yak-15’i de uçtu. Hangisinin önce kalkacağına yazı tura atılarak karar verildiği anlatılır ve önce MiG kalktı.',
            'The first prototype flew as the I-300 on 24 April 1946; Yakovlev’s Yak-15 flew the same day. It is said that a coin toss decided which would take off first, and the MiG went first.',
          ),
        ],
      },
      {
        h: t('Topların gazı', 'Gun gases'),
        p: [
          t(
            'Silahlar giriş ağzının hemen yanındaydı: 37 mm top girişin ortasındaki ayırıcıda, iki 23 mm top girişin alt köşelerinde. Yüksekte ateş edilince topların gazı motorlara girip onları söndürebiliyordu. Namlular ve girişin çevresi defalarca değiştirildi, sorun tam çözülemedi. MiG-9 1948’de hizmete girdi, ama kısa süre sonra yerini MiG-15’e bıraktı; 1950’de birkaç yüzü Çin’e verildi.',
            'The guns sat right beside the intake mouth: the 37 mm cannon in the splitter in the middle of the intake, the two 23 mm cannons at its lower corners. When they were fired at altitude, the gun gases could be swallowed by the engines and put them out. The barrels and the area around the intake were changed again and again, but the problem was never fully solved. The MiG-9 entered service in 1948 but soon gave way to the MiG-15; in 1950 several hundred were handed over to China.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Sovyetlerin ilk jetlerindendir. Orta irtifada hızlıdır (4.500 m’de 910 km/sa), ama RD-20 motorları gaz koluna geç tepki verir; avcılarla dönüşe girmemeli, hızını korumalıdır. Burnundaki 37 mm ve iki 23 mm topla bombardıman uçaklarını birkaç isabetle düşürür. Bomba taşımaz.',
        'In the game it is one of the first Soviet jets. It is fast at medium altitude (910 km/h at 4,500 m), but its RD-20 engines respond slowly to the throttle; it should not turn with fighters and should keep its speed up. With the 37 mm and two 23 mm cannons in its nose it brings bombers down in a few hits. It carries no bombs.',
      ),
    ],
  },
  {
    id: 'su9',
    summary: t(
      'Suhoy bürosunun ilk jet avcısı: 1946’da uçan, Me 262’ye benzeyen ama düz kanatlı bir deneme uçağı. Seriye girmedi.',
      'The Sukhoi bureau’s first jet fighter: a test aircraft that flew in 1946, resembling the Me 262 but with a straight wing. It never entered production.',
    ),
    lead: t(
      'Su-9, Pavel Suhoy’un bürosunun tasarladığı ilk jet avcısıdır. Kanatların altına asılı iki turbojet motoruyla Alman Me 262’yi andırır, ama düz kanatlıdır ve ondan ayrı bir tasarımdır. Burnunda bir 37 mm ve iki 23 mm top taşır. 13 Kasım 1946’da uçtu ve devlet denemelerini geçti, fakat MiG-9 ile Yak-15 seçildiği için seri üretime alınmadı. Yalnız deneme uçağı olarak kaldı.',
      'The Su-9 is the first jet fighter designed by Pavel Sukhoi’s bureau. With two turbojets hung under its wings it recalls the German Me 262, but it has a straight wing and is a design of its own. It carries one 37 mm and two 23 mm cannons in its nose. It flew on 13 November 1946 and passed its state trials, but it was not put into production because the MiG-9 and the Yak-15 were chosen. It remained a test aircraft.',
    ),
    facts: [
      { k: K.first, v: t('13 Kasım 1946', '13 November 1946') },
      { k: K.service, v: t('Hizmete girmedi (deneme uçağı)', 'Never entered service (test aircraft)') },
      { k: K.designer, v: t('Pavel Suhoy', 'Pavel Sukhoi') },
      { k: K.built, v: t('Yalnız deneme uçağı olarak yapıldı', 'Built only as a test aircraft') },
      { k: K.engine, v: t('2 × RD-10 (Jumo 004B’nin Sovyet kopyası), eksenel akışlı turbojet, her biri yaklaşık 8,8 kN', '2 × RD-10 (a Soviet copy of the Jumo 004B) axial-flow turbojets, about 8.8 kN each') },
      { k: K.speed, v: t('885 km/sa (yüksekte), deniz seviyesinde 847 km/sa', '885 km/h (at altitude), 847 km/h at sea level') },
      { k: K.guns, v: t('1 × 37 mm N-37, 2 × 23 mm NS-23; burun altında 2 × 250 kg ya da 1 × 500 kg bomba (o zaman 37 mm top sökülür)', '1 × 37 mm N-37, 2 × 23 mm NS-23; two 250 kg or one 500 kg bomb under the nose (the 37 mm cannon is then removed)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,2 m / 10,55 m', '11.2 m / 10.55 m') },
    ],
    sections: [
      {
        h: t('Me 262’nin izinde, kendi yolunda', 'Following the Me 262, in its own way'),
        p: [
          t(
            'Büro 1944’te Sovyet turbojetleriyle uçacak çift motorlu bir avcı üzerinde çalışmaya başladı. Ele geçirilen Me 262’ler tasarımı büyük olasılıkla etkiledi, ama Su-9 bir kopya değildi: gövdesi oval kesitli tek parçaydı, kanadı düzdü, pilot kabarcık bir kapağın altında oturuyordu. Sovyet motorları zamanında hazır olmayınca uçak, Jumo 004B’nin Sovyet kopyası RD-10’larla tamamlandı.',
            'In 1944 the bureau began work on a twin-engined fighter that was to fly on Soviet turbojets. Captured Me 262s very probably influenced the design, but the Su-9 was not a copy: its fuselage was a one-piece oval shell, its wing was straight, and the pilot sat under a bubble canopy. When the Soviet engines were not ready in time, the aircraft was completed with RD-10s, the Soviet copy of the Jumo 004B.',
          ),
          t(
            'Su-9 birçok yeniliği bir arada taşıyordu: pilot için He 162’ninkinden kopya edilen fırlatma koltuğu, hidrolik destekli kumandalar, hava freni olarak da açılan dış flaplar, kısa pistler için kalkış roketleri ve frenleme paraşütü.',
            'The Su-9 brought several novelties together: an ejection seat copied from that of the He 162, hydraulically boosted controls, outer flaps that also opened as air brakes, take-off rockets for short runways and a braking parachute.',
          ),
        ],
      },
      {
        h: t('Denemeler', 'Trials'),
        p: [
          t(
            'Deneme pilotları uçağı kolay uçurulur buldu, ama yüksek hızda kumandalar ağırdı ve yön kararlılığı yetersizdi; dikey kuyruk büyütüldü. Su-9, Ağustos 1947’de Tuşino hava gösterisinde halka gösterildi ve devlet denemelerini 1948 baharında tamamladı. Tek motorla da uysal uçuyordu; yine de daha hızlı bulunan MiG-9 ve Yak-15 seçildi ve program kapatıldı.',
            'The test pilots found the aircraft easy to fly, but the controls were heavy at high speed and directional stability was lacking; the fin was enlarged. The Su-9 was shown to the public at the Tushino air display in August 1947 and completed its state trials in the spring of 1948. It handled docilely on one engine too; even so, the MiG-9 and Yak-15, judged faster, were chosen and the programme was closed.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Sovyetlerin ilk jetlerindendir. Yüksekte hızlıdır (5.000–6.000 m dolaylarında 885 km/sa), ama RD-10 motorları gaz koluna geç tepki verir; avcılarla dönüşe girmemeli, hızını korumalıdır. Burnundaki 37 mm ve iki 23 mm topla bombardıman uçaklarını birkaç isabetle düşürür. Bomba yüklenince 37 mm top sökülür.',
        'In the game it is one of the first Soviet jets. It is fast at altitude (885 km/h around 5,000–6,000 m), but its RD-10 engines respond slowly to the throttle; it should not turn with fighters and should keep its speed up. With the 37 mm and two 23 mm cannons in its nose it brings bombers down in a few hits. When bombs are loaded, the 37 mm cannon is removed.',
      ),
    ],
  },
  {
    id: 'f80c',
    summary: t(
      'ABD’nin ilk hizmete giren jet avcısı; Kore’de avcı-bombardıman oldu.',
      'America’s first operational jet fighter, which became a fighter-bomber in Korea.',
    ),
    lead: t(
      'Lockheed P-80 (sonra F-80) Shooting Star, ABD’nin ilk hizmete giren jet avcısıdır. Kelly Johnson’ın ekibi onu yalnız 143 günde tasarlayıp yaptı; bu ekip sonradan Lockheed’in ünlü “Skunk Works” bürosu oldu. Kore Savaşı’nda ilk jet-jet muharebelerine girdi, ama MiG-15 karşısında geride kalınca avcı-bombardıman olarak kullanıldı.',
      'The Lockheed P-80 (later F-80) Shooting Star was America’s first operational jet fighter. Kelly Johnson’s team designed and built it in just 143 days; that team later became Lockheed’s famous “Skunk Works”. It took part in the first jet-versus-jet battles of the Korean War, but once outclassed by the MiG-15 it was used as a fighter-bomber.',
    ),
    facts: [
      { k: K.first, v: t('8 Ocak 1944 (XP-80)', '8 January 1944 (XP-80)') },
      { k: K.service, v: t('1945; F-80C 1948', '1945; the F-80C in 1948') },
      { k: K.designer, v: t('Clarence “Kelly” Johnson (Lockheed)', 'Clarence “Kelly” Johnson (Lockheed)') },
      { k: K.maker, v: t('Lockheed', 'Lockheed') },
      { k: K.built, v: t('Yaklaşık 1.700 (eğitim sürümü T-33 hariç)', 'About 1,700 (not counting the T-33 trainer)') },
      { k: K.engine, v: t('Allison J33-A-35, santrifüj akışlı turbojet, yaklaşık 20–24 kN (su enjeksiyonuyla)', 'Allison J33-A-35 centrifugal-flow turbojet, about 20–24 kN (with water injection)') },
      { k: K.speed, v: t('Yaklaşık 965 km/sa, deniz seviyesine yakın', 'About 965 km/h, near sea level') },
      { k: K.guns, v: t('Burunda 6 × 12,7 mm M3 Browning; kanat ucu tankları, bomba ve roket', '6 × .50 in M3 Browning in the nose; wingtip tanks, bombs and rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,81 m / 10,49 m', '11.81 m / 10.49 m') },
    ],
    sections: [
      {
        h: t('143 gün', '143 days'),
        p: [
          t(
            '1943’te Me 262 haberleri ABD’yi telaşlandırınca Lockheed’e hızlıca bir jet avcısı yapması istendi. Kelly Johnson’ın küçük ekibi gizlilik içinde, ayrı bir çadır-atölyede çalışarak prototipi 143 günde bitirdi. Birkaç P-80 savaşın sonunda İtalya’ya gönderildi ama muharebeye girmedi.',
            'In 1943, when news of the Me 262 alarmed the United States, Lockheed was asked to build a jet fighter quickly. Kelly Johnson’s small team, working in secrecy in a separate tent-workshop, finished the prototype in 143 days. A few P-80s were sent to Italy at the end of the war but did not see combat.',
          ),
        ],
      },
      {
        h: t('Kore’de', 'In Korea'),
        p: [
          t(
            'Kore Savaşı başladığında F-80’ler bölgedeki ana ABD jet avcılarıydı ve Kasım 1950’de ilk jet-jet muharebelerine girdiler. Ok kanatlı MiG-15’in gelişiyle düz kanatlı F-80’ler hava üstünlüğü görevini F-86’ya bıraktı ve kanat ucu tankları, bombaları ve roketleriyle kara birliklerini destekledi. Gövdesi uzatılmış iki kişilik eğitim sürümü T-33, binlerce adet üretilip onlarca ülkede jet pilotlarını yetiştirdi.',
            'When the Korean War began, F-80s were the main American jet fighters in the theatre, and in November 1950 they took part in the first jet-versus-jet battles. With the arrival of the swept-wing MiG-15, the straight-winged F-80s handed air superiority to the F-86 and supported the ground troops with their tip tanks, bombs and rockets. The stretched two-seat trainer version, the T-33, was built in thousands and trained jet pilots in dozens of countries.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır hatta bir jet avcısıdır: alçakta çok hızlıdır ve burnundaki altı 12,7 mm makineli isabetlidir. Kanat ucu tanklarıyla menzili uzar; bomba ve roketle kara hedeflerine saldırabilir.',
        'In the game it is a jet fighter in the heavy line: very fast down low, with six accurate .50 in guns in the nose. Wingtip tanks extend its range, and it can attack ground targets with bombs and rockets.',
      ),
    ],
  },
  {
    id: 'ad4',
    summary: t(
      'Jet çağında doğan pervaneli taarruz uçağı: saatlerce hedefin üstünde kalan “Spad”.',
      'A piston attack aircraft born in the jet age: the “Spad” that could loiter over the target for hours.',
    ),
    lead: t(
      'Douglas AD Skyraider, jetlerin geldiği yıllarda tasarlanmış pervaneli bir taarruz uçağıdır. Tek motoruna rağmen bir B-17’nin taşıdığı kadar bomba taşıyabiliyor ve saatlerce hedefin üstünde kalabiliyordu. Kore’de ve Vietnam’da savaştı; jetlerin yapamadığını, yavaş, alçak ve uzun süre uçmayı iyi yapıyordu.',
      'The Douglas AD Skyraider was a piston-engined attack aircraft designed just as the jets were arriving. Despite its single engine it could carry as many bombs as a B-17 and stay over the target for hours. It fought in Korea and Vietnam, doing well what jets could not: flying slow, low and long.',
    ),
    facts: [
      { k: K.first, v: t('18 Mart 1945 (XBT2D-1)', '18 March 1945 (XBT2D-1)') },
      { k: K.service, v: t('1946; AD-4 1949', '1946; the AD-4 in 1949') },
      { k: K.designer, v: t('Ed Heinemann (Douglas)', 'Ed Heinemann (Douglas)') },
      { k: K.maker, v: t('Douglas Aircraft', 'Douglas Aircraft') },
      { k: K.built, v: t('Yaklaşık 3.180 (bütün sürümler)', 'About 3,180 (all variants)') },
      { k: K.engine, v: t('Wright R-3350-26WA, 18 silindirli yıldız, yaklaşık 2.700 bg', 'Wright R-3350-26WA, 18-cylinder radial, about 2,700 hp') },
      { k: K.speed, v: t('Yaklaşık 520 km/sa', 'About 520 km/h') },
      { k: K.guns, v: t('Kanatlarda 4 × 20 mm top; 15 askı noktasında 3.600 kg’a kadar bomba, roket ya da torpido', '4 × 20 mm cannon in the wings; up to 3,600 kg of bombs, rockets or torpedoes on 15 hardpoints') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('15,25 m / 11,84 m', '15.25 m / 11.84 m') },
    ],
    sections: [
      {
        h: t('Bir otel odasında', 'In a hotel room'),
        p: [
          t(
            'Anlatıya göre Ed Heinemann ve ekibi, ABD Donanması’nın yeni bir pike ve torpido bombardıman uçağı isteğine yanıt olarak Skyraider’ı Haziran 1944’te Washington’daki bir otel odasında bir gecede çizdi. Uçak 1945’te uçtu, ama savaş bitmişti. Basit, sağlam ve bakımı kolay yapısıyla jetlerin yanında yıllarca hizmet verdi.',
            'As the story goes, Ed Heinemann and his team drew the Skyraider overnight in a Washington hotel room in June 1944, in answer to the US Navy’s call for a new dive and torpedo bomber. It flew in 1945, but the war was over. Simple, rugged and easy to maintain, it served for years alongside the jets.',
          ),
        ],
      },
      {
        h: t('Kore ve Vietnam', 'Korea and Vietnam'),
        p: [
          t(
            'Kore’de Skyraider’lar köprülere ve barajlara saldırdı; Mayıs 1951’de torpidolarla Hwacheon Barajı’nın kapaklarını vurdular. Vietnam’da A-1 adıyla düşmüş pilotları kurtaran helikopterlere eşlik etti ve kara birliklerini destekledi; 1966’da bir Skyraider kolu bir MiG-17 jetini düşürdü.',
            'In Korea Skyraiders attacked bridges and dams; in May 1951 they hit the floodgates of the Hwacheon Dam with torpedoes. In Vietnam, as the A-1, they escorted the helicopters rescuing downed pilots and supported ground troops; in 1966 a flight of Skyraiders shot down a MiG-17 jet.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike hattının ikinci aşamasındaki uçağıdır: yavaştır ama çok dayanıklıdır, 15 askısında 3.600 kg’a kadar yük taşır ve dört 20 mm topu vardır. Uzun süre hedef üstünde kalabilir.',
        'In the game it is the dive-bomber line’s second-stage aircraft: slow but very tough, it carries up to 3,600 kg on 15 hardpoints and has four 20 mm cannon. It can stay over the target for a long time.',
      ),
    ],
  },
  {
    id: 'vampire',
    summary: t(
      'Çift kuyruk kirişli küçük jet: uçak gemisine inen ilk jet.',
      'The small twin-boom jet that was the first jet to land on an aircraft carrier.',
    ),
    lead: t(
      'de Havilland Vampire, İngiltere’nin ikinci jet avcısıdır: tek motorlu, çift kuyruk kirişli ve küçük. Kısa egzoz borusu motorun gücünü az kayıpla kullanmasını sağladı. Aralık 1945’te uçak gemisine inen ilk jet uçak oldu ve 30’dan fazla ülkede hizmet verdi.',
      'The de Havilland Vampire was Britain’s second jet fighter: single-engined, twin-boomed and small. Its short exhaust pipe let the engine use its power with little loss. In December 1945 it became the first jet aircraft to land on an aircraft carrier, and it served in more than 30 countries.',
    ),
    facts: [
      { k: K.first, v: t('20 Eylül 1943', '20 September 1943') },
      { k: K.service, v: t('1946; FB.5 1949', '1946; the FB.5 in 1949') },
      { k: K.maker, v: t('de Havilland; lisansla İsviçre, Fransa, Hindistan ve Avustralya’da', 'de Havilland; under licence in Switzerland, France, India and Australia') },
      { k: K.built, v: t('3.000’i aşkın (bütün sürümler)', 'More than 3,000 (all variants)') },
      { k: K.engine, v: t('de Havilland Goblin 2, santrifüj akışlı turbojet, 13,8 kN', 'de Havilland Goblin 2 centrifugal-flow turbojet, 13.8 kN') },
      { k: K.speed, v: t('Yaklaşık 860 km/sa', 'About 860 km/h') },
      { k: K.guns, v: t('Burunda 4 × 20 mm Hispano; bomba ya da roket', '4 × 20 mm Hispano in the nose; bombs or rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,58 m / 9,37 m', '11.58 m / 9.37 m') },
    ],
    sections: [
      {
        h: t('Kısa egzoz, çift kiriş', 'Short exhaust, twin booms'),
        p: [
          t(
            'Erken jet motorları güçsüzdü; uzun bir egzoz borusu gücün bir kısmını yiyordu. Vampire’da motor, pilotun arkasındaki kısa gövdenin içindeydi ve egzozu doğrudan geriye, iki kuyruk kirişinin arasından çıkıyordu. Gövde Mosquito’daki gibi kontrplak ve balsadan yapılmıştı.',
            'Early jet engines were weak, and a long exhaust pipe ate up part of their power. In the Vampire the engine sat in the short nacelle behind the pilot and exhausted straight back between the two tail booms. The nacelle was built of plywood and balsa, like the Mosquito.',
          ),
        ],
      },
      {
        h: t('İlkler', 'Firsts'),
        p: [
          t(
            '3 Aralık 1945’te deneme pilotu Eric “Winkle” Brown, bir Sea Vampire ile HMS Ocean uçak gemisine indi: bu, bir uçak gemisine inen ilk jet uçağıydı. 1948’de RAF Vampire’ları Atlantik’i geçen ilk jetler oldu. Vampire birçok hava kuvvetinin ilk jet avcısıydı; İsviçre onu 1990’a kadar kullandı.',
            'On 3 December 1945 test pilot Eric “Winkle” Brown landed a Sea Vampire on the carrier HMS Ocean, the first jet aircraft to land on an aircraft carrier. In 1948 RAF Vampires became the first jets to fly across the Atlantic. The Vampire was the first jet fighter of many air forces; Switzerland flew it until 1990.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hafif hatta bir jet avcısıdır: küçük ve çok çeviktir, burnunda dört 20 mm top taşır. Düz kanadı yüksek hızda Mach sınırına erken ulaşır; dalışta hızına dikkat etmek gerekir.',
        'In the game it is a jet fighter in the light line: small and very agile, with four 20 mm cannon in the nose. Its straight wing reaches its Mach limit early at high speed, so its speed needs watching in a dive.',
      ),
    ],
  },
  {
    id: 'mig15',
    summary: t(
      'Ok kanatlı Sovyet jeti: Kore’de ortaya çıkışıyla Batı’yı şaşırttı.',
      'The swept-wing Soviet jet whose appearance over Korea stunned the West.',
    ),
    lead: t(
      'Mikoyan-Gurevich MiG-15, ok kanatlı ilk başarılı jet avcılarından biridir. Kasım 1950’de Kore üzerinde ortaya çıktığında Birleşmiş Milletler’in elindeki her uçaktan üstündü; ancak F-86 Sabre ona denk gelebildi. Motoru, İngiltere’nin Sovyetler Birliği’ne sattığı Rolls-Royce Nene’nin kopyasıydı. 18.000’i aşkın üretildi.',
      'The Mikoyan-Gurevich MiG-15 was one of the first successful swept-wing jet fighters. When it appeared over Korea in November 1950 it outclassed every aircraft the United Nations had; only the F-86 Sabre could match it. Its engine was a copy of the Rolls-Royce Nene that Britain had sold to the Soviet Union. More than 18,000 were built.',
    ),
    facts: [
      { k: K.first, v: t('30 Aralık 1947', '30 December 1947') },
      { k: K.service, v: t('1949; MiG-15bis 1950', '1949; the MiG-15bis in 1950') },
      { k: K.designer, v: t('Artem Mikoyan ve Mihail Gureviç', 'Artem Mikoyan and Mikhail Gurevich') },
      { k: K.maker, v: t('Sovyet fabrikaları; lisansla Polonya, Çekoslovakya ve Çin’de', 'Soviet factories; under licence in Poland, Czechoslovakia and China') },
      { k: K.built, v: t('18.000’i aşkın (bütün sürümler)', 'More than 18,000 (all variants)') },
      { k: K.engine, v: t('Klimov VK-1, santrifüj akışlı turbojet, 26,5 kN', 'Klimov VK-1 centrifugal-flow turbojet, 26.5 kN') },
      { k: K.speed, v: t('Yaklaşık 1.060 km/sa, alçakta', 'About 1,060 km/h, at low level') },
      { k: K.guns, v: t('Burnun altında 1 × 37 mm N-37 ve 2 × 23 mm NR-23', '1 × 37 mm N-37 and 2 × 23 mm NR-23 under the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,08 m / 10,1 m', '10.08 m / 10.1 m') },
    ],
    sections: [
      {
        h: t('İngiliz motoru, Sovyet uçağı', 'A British engine, a Soviet aircraft'),
        p: [
          t(
            'Savaştan sonra Sovyet tasarımcıları ok kanat konusunda Alman araştırmalarından yararlandı, ama güçlü bir jet motoru yoktu. 1946–47’de İngiliz hükümeti Sovyetler Birliği’ne Rolls-Royce Nene motorları sattı; Sovyetler bunu kopyalayıp geliştirerek MiG-15’in motorunu yaptı. Uçak hafif, basit ve çabuk tırmanan bir bombardıman önleyicisiydi; toplarının ağırlığı B-29 gibi büyük hedefler içindi.',
            'After the war Soviet designers drew on German research into swept wings, but they had no powerful jet engine. In 1946–47 the British government sold Rolls-Royce Nene engines to the Soviet Union, which copied and developed it into the MiG-15’s engine. The aircraft was a light, simple bomber interceptor that climbed quickly; its heavy cannon were meant for large targets such as the B-29.',
          ),
        ],
      },
      {
        h: t('MiG Koridoru', 'MiG Alley'),
        p: [
          t(
            'Kore’de MiG-15’ler Yalu Nehri boyunca, Amerikalıların “MiG Koridoru” dediği bölgede F-86’larla savaştı; uçakların bir kısmını gizlice Sovyet pilotları uçuruyordu. Ekim 1951’de gündüz akınına gelen B-29’lara ağır kayıplar verdirince ABD gündüz B-29 akınlarını durdurdu. Savaş bittikten sonra bir Kuzey Koreli pilot MiG-15’iyle Güney Kore’ye iltica etti ve uçak ABD’de baştan sona incelendi.',
            'In Korea, MiG-15s fought F-86s along the Yalu River, in what the Americans called “MiG Alley”; some of them were secretly flown by Soviet pilots. After they inflicted heavy losses on a daylight B-29 raid in October 1951, the US stopped daylight B-29 raids. After the war ended, a North Korean pilot defected to South Korea in his MiG-15, and the aircraft was studied from end to end in the United States.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji hattında bir jet avcısıdır: hafiftir, çok çabuk tırmanır ve 37 mm ile iki 23 mm topu bombardıman uçaklarına karşı çok güçlüdür, ama mermisi azdır. Ses hızına yaklaşınca kumandası zorlaşır ve tutunma kaybında sert biçimde vrilleye girer.',
        'In the game it is a jet fighter in the energy line: light, a very fast climber, with a 37 mm and two 23 mm cannon that are very powerful against bombers but carry little ammunition. Its controls become difficult near the speed of sound, and it snaps into a spin when it stalls.',
      ),
    ],
  },
  {
    id: 'il28',
    summary: t(
      'Düz kanatlı, ok kuyruklu Sovyet jet bombardıman uçağı: basit, sağlam, uzun ömürlü.',
      'The straight-winged, swept-tailed Soviet jet bomber: simple, rugged and long-lived.',
    ),
    lead: t(
      'Ilyushin Il-28, Sovyetler Birliği’nin ilk seri üretilen jet bombardıman uçağıdır. Düz kanatlı, ok kuyruklu ve üç kişilikti; basit ve sağlam yapısıyla 6.000’i aşkın üretildi ve onlarca ülkede uçtu. 1962’deki Küba Füze Krizi’nde Küba’daki Il-28’ler de krizin konularından biriydi.',
      'The Ilyushin Il-28 was the Soviet Union’s first mass-produced jet bomber. It had a straight wing, a swept tail and a crew of three; simple and rugged, it was built in more than 6,000 examples and flew in dozens of countries. In the Cuban Missile Crisis of 1962, the Il-28s in Cuba were also one of the issues.',
    ),
    facts: [
      { k: K.first, v: t('8 Temmuz 1948', '8 July 1948') },
      { k: K.service, v: t('1950', '1950') },
      { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
      { k: K.maker, v: t('Sovyet fabrikaları; Çin’de H-5 adıyla', 'Soviet factories; in China as the H-5') },
      { k: K.built, v: t('Sovyetler Birliği’nde 6.000’i aşkın', 'More than 6,000 in the Soviet Union') },
      { k: K.engine, v: t('2 × Klimov VK-1A, santrifüj akışlı turbojet, her biri 26,5 kN', '2 × Klimov VK-1A centrifugal-flow turbojets, 26.5 kN each') },
      { k: K.speed, v: t('Yaklaşık 900 km/sa', 'About 900 km/h') },
      { k: K.guns, v: t('Burunda 2 × 23 mm sabit top, kuyruk taretinde 2 × 23 mm; 3.000 kg’a kadar bomba', '2 × 23 mm fixed cannon in the nose, 2 × 23 mm in the tail turret; up to 3,000 kg of bombs') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('21,45 m / 17,65 m', '21.45 m / 17.65 m') },
    ],
    sections: [
      {
        h: t('Basit ve sağlam', 'Simple and rugged'),
        p: [
          t(
            'Il-28’in kanadı düzdü, ama yüksek hızda kumandayı korumak için kuyruğuna ok açısı verilmişti. Motorları MiG-15’inkiyle aynı aileden, kopyalanan Nene’den türemişti. Pilot, camlı burundaki seyrüseferci-bombacı ve kuyruktaki nişancıdan oluşan üç kişilik ekip, uçağı zorlu koşullarda da kolayca kullanabiliyordu. NATO kod adı “Beagle”dı.',
            'The Il-28’s wing was straight, but its tail was swept to keep control at high speed. Its engines came from the same family as the MiG-15’s, derived from the copied Nene. Its crew of three, a pilot, a navigator-bombardier in the glazed nose and a gunner in the tail, could operate it easily in harsh conditions. Its NATO code name was “Beagle”.',
          ),
        ],
      },
      {
        h: t('Uzun bir hizmet', 'A long service'),
        p: [
          t(
            'Il-28 Varşova Paktı ülkelerine, Çin’e, Ortadoğu’ya ve başka ülkelere verildi. 1962’de Sovyetler Birliği’nin Küba’ya gönderdiği Il-28’ler, füzelerle birlikte geri çekilmesi istenen silahlar arasındaydı. Çin’in H-5 adıyla ürettiği kopyalar onlarca yıl hizmette kaldı.',
            'The Il-28 went to the Warsaw Pact countries, China, the Middle East and elsewhere. In 1962 the Il-28s that the Soviet Union had sent to Cuba were among the weapons whose withdrawal was demanded along with the missiles. Copies built in China as the H-5 stayed in service for decades.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda jet bombardıman uçağıdır: hızlıdır, 3 tona kadar bomba taşır ve kuyruktaki motorlu taretin iki 23 mm topuyla arkasını savunur. Burnunda da iki sabit 23 mm top vardır.',
        'In the game it is a jet bomber: fast, carrying up to 3 tonnes of bombs, it defends its tail with the two 23 mm cannon of the powered tail turret. It also has two fixed 23 mm cannon in the nose.',
      ),
    ],
  },
  {
    id: 'f84g',
    summary: t(
      'Düz kanatlı jet avcı-bombardıman: Kore’nin ve NATO’nun iş atı.',
      'The straight-winged jet fighter-bomber: workhorse of Korea and NATO.',
    ),
    lead: t(
      'Republic F-84 Thunderjet, P-47’nin tasarımcısı Alexander Kartveli’nin ilk jetidir. Kore Savaşı’nda ABD’nin ana jet avcı-bombardımanıydı; köprülere, demiryollarına ve barajlara saldırdı. G sürümü havada yakıt ikmali yapabiliyordu ve 1950’lerde Türk Hava Kuvvetleri dahil birçok NATO hava kuvvetinin belkemiği oldu.',
      'The Republic F-84 Thunderjet was the first jet of Alexander Kartveli, designer of the P-47. In the Korean War it was the main American jet fighter-bomber, attacking bridges, railways and dams. The G version could refuel in flight, and in the 1950s it became the backbone of many NATO air forces, the Turkish Air Force among them.',
    ),
    facts: [
      { k: K.first, v: t('28 Şubat 1946 (XP-84)', '28 February 1946 (XP-84)') },
      { k: K.service, v: t('1947; F-84G 1951', '1947; the F-84G in 1951') },
      { k: K.designer, v: t('Alexander Kartveli (Republic)', 'Alexander Kartveli (Republic)') },
      { k: K.maker, v: t('Republic Aviation', 'Republic Aviation') },
      { k: K.built, v: t('Yaklaşık 7.500 düz kanatlı F-84; 3.000’i aşkını G', 'About 7,500 straight-winged F-84s, more than 3,000 of them Gs') },
      { k: K.engine, v: t('Allison J35-A-29, eksenel akışlı turbojet, yaklaşık 25 kN', 'Allison J35-A-29 axial-flow turbojet, about 25 kN') },
      { k: K.speed, v: t('Yaklaşık 1.000 km/sa', 'About 1,000 km/h') },
      { k: K.guns, v: t('6 × 12,7 mm M3 Browning; kanat ucu tankları, bomba ve roket', '6 × .50 in M3 Browning; wingtip tanks, bombs and rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,1 m / 11,6 m', '11.1 m / 11.6 m') },
    ],
    sections: [
      {
        h: t('Kore’nin avcı-bombardımanı', 'Korea’s fighter-bomber'),
        p: [
          t(
            'Düz kanatlı F-84 MiG-15 karşısında hava muharebesinde geride kalıyordu, ama ağır yük taşıyan sağlam bir avcı-bombardıman olarak çok değerliydi. Kore’de F-84’ler köprüleri, demiryollarını, hava üslerini ve 1953’te Kuzey Kore’nin sulama barajlarını vurdu.',
            'The straight-winged F-84 was outclassed by the MiG-15 in air combat, but as a rugged fighter-bomber with a heavy load it was very valuable. In Korea F-84s struck bridges, railways, airfields and, in 1953, North Korea’s irrigation dams.',
          ),
        ],
      },
      {
        h: t('NATO’nun iş atı', 'NATO’s workhorse'),
        p: [
          t(
            'F-84G havada yakıt ikmali yapabilen ve taktik nükleer silah taşıyabilen ilk tek kişilik avcılardandı. 1950’lerde ABD yardım programlarıyla Batı Avrupa’nın birçok hava kuvvetine verildi; Türk Hava Kuvvetleri’nin ilk jet avcılarından biri oldu. ABD Hava Kuvvetleri’nin gösteri takımı Thunderbirds’ün ilk uçağı da F-84G’ydi.',
            'The F-84G was one of the first single-seat fighters able to refuel in flight and to carry a tactical nuclear weapon. In the 1950s it was supplied under American aid programmes to many Western European air forces, and it was one of the Turkish Air Force’s first jet fighters. It was also the first aircraft of the US Air Force display team, the Thunderbirds.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır hatta bir jet avcı-bombardımandır: alçakta hızlıdır, kanat ucu tanklarıyla menzili uzundur ve altı 12,7 mm makinelisi vardır. Bomba ve araştırmayla gelen sekiz HVAR roketiyle kara hedeflerine dalar.',
        'In the game it is a jet fighter-bomber in the heavy line: fast down low, with a long range thanks to its wingtip tanks and six .50 in guns. It dives on ground targets with bombs and, once researched, eight HVAR rockets.',
      ),
    ],
  },
  {
    id: 'canberra',
    summary: t(
      'Savunma silahı olmayan, yüksek ve hızlı uçan ilk İngiliz jet bombardıman uçağı.',
      'Britain’s first jet bomber, with no defensive guns, flying high and fast.',
    ),
    lead: t(
      'English Electric Canberra, İngiltere’nin ilk jet bombardıman uçağıdır. Mosquito gibi savunma silahı taşımaz, avcıların ve uçaksavarın ulaşamayacağı yükseklik ve hıza güvenirdi. Çok başarılı oldu: ABD onu B-57 adıyla lisansla üretti ve keşif sürümleri RAF’ta 2006’ya kadar, 57 yıl uçtu.',
      'The English Electric Canberra was Britain’s first jet bomber. Like the Mosquito it carried no defensive guns, relying on an altitude and speed that fighters and anti-aircraft guns could not reach. It was very successful: the United States built it under licence as the B-57, and reconnaissance versions flew with the RAF until 2006, 57 years in all.',
    ),
    facts: [
      { k: K.first, v: t('13 Mayıs 1949', '13 May 1949') },
      { k: K.service, v: t('Mayıs 1951', 'May 1951') },
      { k: K.designer, v: t('W. E. W. “Teddy” Petter (English Electric)', 'W. E. W. “Teddy” Petter (English Electric)') },
      { k: K.maker, v: t('English Electric ve başka İngiliz fabrikaları; ABD’de Martin B-57, Avustralya’da lisansla', 'English Electric and other British factories; the Martin B-57 in the US, and under licence in Australia') },
      { k: K.built, v: t('Yaklaşık 1.300 (B-57 dahil)', 'About 1,300 (including the B-57)') },
      { k: K.engine, v: t('2 × Rolls-Royce Avon RA.3, eksenel akışlı turbojet, her biri 28,9 kN', '2 × Rolls-Royce Avon RA.3 axial-flow turbojets, 28.9 kN each') },
      { k: K.speed, v: t('Yaklaşık 920 km/sa, yüksekte', 'About 920 km/h, at altitude') },
      { k: K.guns, v: t('Savunma silahı yok; iç bölmede 2.700 kg’ı aşan bomba', 'No defensive guns; more than 2,700 kg of bombs internally') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('19,51 m / 19,96 m', '19.51 m / 19.96 m') },
    ],
    sections: [
      {
        h: t('Yükseklik ve hız', 'Height and speed'),
        p: [
          t(
            'Teddy Petter’in tasarladığı Canberra’nın geniş, kalın kanadı ona yüksek irtifada büyük çeviklik veriyordu; ilk yıllarında birçok avcı onu yakalamakta zorlandı. 1951’de Atlantik’i durmadan geçen ilk jet bombardıman uçağı oldu, 1957’de ise özel hazırlanmış bir Canberra 21 km’yi aşan bir irtifa rekoru kırdı.',
            'Designed by Teddy Petter, the Canberra had a broad, thick wing that made it very agile at high altitude; in its early years many fighters struggled to catch it. In 1951 it became the first jet bomber to fly the Atlantic non-stop, and in 1957 a specially prepared Canberra set an altitude record of more than 21 km.',
          ),
        ],
      },
      {
        h: t('Yarım asırlık hizmet', 'Half a century of service'),
        p: [
          t(
            'Canberra 1956’daki Süveyş krizinde kullanıldı; ABD’nin lisansla ürettiği B-57’ler Vietnam’da savaştı, Arjantin Canberra’ları 1982’de Falkland Savaşı’nda uçtu. Yüksek irtifa keşif sürümleri RAF’ta 2006’ya kadar görev yaptı; NASA’nın araştırma uçağı olarak kullandığı WB-57’ler ise bugün de uçmaktadır.',
            'The Canberra was used in the 1956 Suez Crisis; licence-built B-57s fought in Vietnam, and Argentine Canberras flew in the 1982 Falklands War. High-altitude reconnaissance versions served with the RAF until 2006, and the WB-57s that NASA uses as research aircraft still fly today.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda jet bombardıman uçağıdır: savunma silahı yoktur, 12 km’nin üstünde, pervaneli avcıların ve uçaksavarın ulaşamayacağı yükseklikte ve hızda uçar. İç bölmesinde ve kanat altında bomba taşır.',
        'In the game it is a jet bomber with no defensive guns: it flies above 12 km, at a height and speed that piston fighters and anti-aircraft guns cannot reach. It carries bombs internally and under the wings.',
      ),
    ],
  },
  {
    id: 'f86f',
    summary: t(
      'Kore’de MiG-15’e karşı savaşan ok kanatlı Amerikan avcısı.',
      'The swept-wing American fighter that fought the MiG-15 over Korea.',
    ),
    lead: t(
      'North American F-86 Sabre, ABD’nin ilk ok kanatlı jet avcısıdır. Kore Savaşı’nda MiG-15’e karşı Birleşmiş Milletler’in tek denk avcısıydı. Hidrolik kumandaları yüksek hızda bile çevik yuvarlanmasını sağladı, radar telemetreli nişangâhı ise uzaktan isabeti artırdı. Türk Hava Kuvvetleri dahil 30’u aşkın ülkede uçtu.',
      'The North American F-86 Sabre was America’s first swept-wing jet fighter. In the Korean War it was the United Nations’ only fighter able to match the MiG-15. Its hydraulic controls kept it agile in the roll even at high speed, and its radar-ranging gunsight improved accuracy at long range. It flew in more than 30 countries, Turkey among them.',
    ),
    facts: [
      { k: K.first, v: t('1 Ekim 1947 (XP-86)', '1 October 1947 (XP-86)') },
      { k: K.service, v: t('1949; F-86F 1952', '1949; the F-86F in 1952') },
      { k: K.designer, v: t('North American (Edgar Schmued’in ekibi)', 'North American (Edgar Schmued’s team)') },
      { k: K.maker, v: t('North American; lisansla Kanada’da Canadair, Avustralya, İtalya ve Japonya’da', 'North American; under licence by Canadair in Canada, and in Australia, Italy and Japan') },
      { k: K.built, v: t('9.800’ü aşkın (bütün sürümler)', 'More than 9,800 (all variants)') },
      { k: K.engine, v: t('General Electric J47-GE-27, eksenel akışlı turbojet, 26,3 kN', 'General Electric J47-GE-27 axial-flow turbojet, 26.3 kN') },
      { k: K.speed, v: t('Yaklaşık 1.100 km/sa, deniz seviyesinde', 'About 1,100 km/h at sea level') },
      { k: K.guns, v: t('Burnun yanlarında 6 × 12,7 mm M3 Browning; radar telemetreli nişangâh', '6 × .50 in M3 Browning beside the nose; radar-ranging gunsight') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,3 m / 11,4 m', '11.3 m / 11.4 m') },
    ],
    sections: [
      {
        h: t('Ok kanat', 'The swept wing'),
        p: [
          t(
            'F-86 başta düz kanatla tasarlanıyordu. Savaştan sonra ele geçen Alman araştırmaları, ok açılı kanadın ses hızına yaklaşırken sürüklemeyi çok azalttığını gösterdi ve tasarım 35 derece ok açılı kanatla yeniden yapıldı. Sonraki sürümlerde bütünüyle hareketli yatay kuyruk geldi; F sürümünün kanat hücum kenarı uzatıldı ve yüksek irtifada çevikliği arttı.',
            'The F-86 was first being designed with a straight wing. German research captured after the war showed that a swept wing greatly reduced drag near the speed of sound, and the design was redone with a 35-degree swept wing. Later versions got an all-moving tailplane; on the F the wing leading edge was extended, improving its agility at high altitude.',
          ),
        ],
      },
      {
        h: t('MiG Koridoru', 'MiG Alley'),
        p: [
          t(
            'Kore’de Sabre’lar Yalu Nehri boyunca MiG-15’lerle savaştı. MiG daha hızlı tırmanıyor ve yüksekte daha iyiydi; Sabre ise yüksek hızda daha çevikti, nişangâhı daha iyiydi ve dalışta daha iyi kalıyordu. İki tarafın düşürme iddiaları hâlâ tartışılır, ama Sabre pilotlarının eğitimi ve deneyimi belirleyici oldu.',
            'In Korea Sabres fought MiG-15s along the Yalu River. The MiG climbed faster and was better high up; the Sabre was more agile at high speed, had a better gunsight and held together better in a dive. Both sides’ kill claims are still debated, but the training and experience of the Sabre pilots proved decisive.',
          ),
          t(
            'Sabre 1950’lerde ve 1960’larda birçok hava kuvvetinin ana avcısı oldu; Türk Hava Kuvvetleri de F-86 kullandı. Pakistan Sabre’ları 1965 Hindistan-Pakistan Savaşı’nda savaştı.',
            'In the 1950s and 1960s the Sabre was the main fighter of many air forces; the Turkish Air Force flew F-86s too. Pakistani Sabres fought in the 1965 India–Pakistan war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hafif hattın jet avcısıdır: ses hızına yakın uçar ve hidrolik kumandaları sayesinde yüksek hızda bile çabuk yuvarlanır. Altı 12,7 mm makinelisi vardır; ek yakıt tankı ya da 2 × 1000 lb bomba taşıyabilir.',
        'In the game it is the light line’s jet fighter: it flies close to the speed of sound and, thanks to its hydraulic controls, rolls quickly even at high speed. It has six .50 in guns and can carry a drop tank or 2 × 1,000 lb bombs.',
      ),
    ],
  },
  {
    id: 'f86f40',
    summary: t(
      'Japon Hava Öz Savunma Kuvvetleri’nin ilk jet avcısı: uzun uçlu, yarıklı F-40 kanatlı Sabre.',
      'The first jet fighter of the Japan Air Self-Defense Force: the Sabre with the long-tipped, slatted F-40 wing.',
    ),
    lead: t(
      'F-86F-40, Sabre’ın F sürümünün son üretim serisidir. Kanadın uçları uzatıldı ve hücum kenarına yarıklar (slat) geri geldi: uçak yavaşken ve yüksekte daha iyi döndü, daha yavaş indi. Japonya 1954’te kurulan Hava Öz Savunma Kuvvetleri için 480 F-86F aldı; bunların 300’ü Mitsubishi’de lisansla yapıldı. Japonlar ona “Kyokkō” (doğan güneşin ışığı) adını verdi; uçak 1982’ye dek hizmette kaldı.',
      'The F-86F-40 was the last production series of the Sabre’s F model. The wingtips were extended and leading-edge slats returned: the aircraft turned better when slow and at altitude, and landed slower. Japan received 480 F-86Fs for the Air Self-Defense Force formed in 1954, 300 of them licence-built by Mitsubishi. The Japanese named it “Kyokkō” (the light of the rising sun), and it stayed in service until 1982.',
    ),
    facts: [
      { k: K.first, v: t('1 Ekim 1947 (XP-86); Japonya’da yapılan ilk uçak 9 Ağustos 1956', '1 October 1947 (XP-86); the first aircraft built in Japan on 9 August 1956') },
      { k: K.service, v: t('Japonya’da 1955–1982', 'In Japan 1955–1982') },
      { k: K.maker, v: t('North American; Japonya’da lisansla Mitsubishi', 'North American; under licence in Japan by Mitsubishi') },
      { k: K.built, v: t('Japonya’ya 480: 180’i ABD’den, 300’ü Mitsubishi’den', '480 for Japan: 180 from the United States, 300 from Mitsubishi') },
      { k: K.engine, v: t('General Electric J47-GE-27, eksenel akışlı turbojet, 26,3 kN', 'General Electric J47-GE-27 axial-flow turbojet, 26.3 kN') },
      { k: K.speed, v: t('1.106 km/sa, deniz seviyesinde', '1,106 km/h at sea level') },
      { k: K.guns, v: t('Burnun yanlarında 6 × 12,7 mm M3 Browning; kanat altında bomba ve roket', '6 × .50 in M3 Browning beside the nose; bombs and rockets under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,91 m / 11,4 m', '11.91 m / 11.4 m') },
    ],
    sections: [
      {
        h: t('F-40 kanadı', 'The F-40 wing'),
        p: [
          t(
            'Kore’de Sabre’ın yüksekte MiG-15’e karşı daha çevik olması için F sürümüne “6-3 kanadı” verildi: hücum kenarı kökte 6, uçta 3 inç uzatıldı ve yarıkların yerine bir sınır tabaka çiti kondu. Uçak hızlandı ve yüksekte daha iyi döndü, ama yavaşken tutunması sertleşti ve daha hızlı inmesi gerekti.',
            'To make the Sabre more agile against the MiG-15 at altitude over Korea, the F model was given the “6-3 wing”: the leading edge was extended by 6 inches at the root and 3 at the tip, and a boundary-layer fence replaced the slats. The aircraft became faster and turned better high up, but it stalled more abruptly when slow and had to land faster.',
          ),
          t(
            'F-40 serisinde yarıklar geliştirilmiş biçimde geri geldi ve her kanat ucu 12 inç uzatıldı; açıklık 11,91 m’ye çıktı. En yüksek hız biraz düştü, ama uçak hem yüksek hem düşük hızda daha çevik oldu ve iniş hızı yaklaşık 200 km/sa’e indi. ABD’nin 6-3 kanatlı uçaklarının birçoğu da sonradan bu kanada çevrildi.',
            'On the F-40 series the slats came back in an improved form and each wingtip was extended by 12 inches, bringing the span to 11.91 m. Top speed dropped slightly, but the aircraft became more agile at both high and low speed, and its landing speed fell to about 200 km/h. Many of the American 6-3-winged aircraft were later converted to this wing as well.',
          ),
        ],
      },
      {
        h: t('Japonya’nın ilk jet avcısı', 'Japan’s first jet fighter'),
        p: [
          t(
            'Hava Öz Savunma Kuvvetleri 1955’ten başlayarak ABD’den 180 F-86F aldı. Mitsubishi 1956–1961 arasında 300 uçak daha yaptı; Japonya’da yapılan ilk uçak 9 Ağustos 1956’da uçtu. Toplam 480 uçak on avcı filosunu donattı.',
            'From 1955 the Air Self-Defense Force received 180 F-86Fs from the United States. Mitsubishi built another 300 between 1956 and 1961; the first aircraft built in Japan flew on 9 August 1956. In all, the 480 aircraft equipped ten fighter squadrons.',
          ),
          t(
            '1962’den sonra F-104J yerlerini almaya başlayınca bazı F-86F filoları roket ve bombayla kara birliklerini destekleyen filolara dönüştü; on sekiz uçak da RF-86F keşif uçağına çevrildi. Gösteri takımı Blue Impulse’un ilk uçağı da F-86F’ydi: takım 1964 Tokyo Olimpiyatları’nın açılışında gökyüzüne beş halkayı çizdi. Son F-86F’ler 1982’de hizmetten çekildi; elden çıkarılan yaklaşık elli uçak ABD Donanması’nda hedef uçağı oldu.',
            'After 1962, when F-104Js began to replace them, some F-86F squadrons became support units that backed up ground forces with rockets and bombs, and eighteen aircraft were converted into RF-86F reconnaissance aircraft. The Blue Impulse display team’s first aircraft was also the F-86F: the team drew the five rings in the sky at the opening of the 1964 Tokyo Olympics. The last F-86Fs were retired in 1982; about fifty surplus aircraft became target drones for the US Navy.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Japonya’nın jet avcısıdır: gövdesi, motoru ve silahları F-86F’ninkiyle aynıdır, farkı kanattadır. Uzun uçlu, yarıklı kanadı sayesinde daha yavaş hızda tutunur ve F-86F’den daha sıkı döner; yarıklar yerde ve yavaş uçuşta öne açılır. Altı 12,7 mm makinelisi vardır; ek yakıt tankı ya da 2 × 1000 lb bomba taşıyabilir.',
        'In the game it is Japan’s jet fighter: its fuselage, engine and guns are those of the F-86F, and the difference is in the wing. Thanks to its long-tipped, slatted wing it stalls at a lower speed and turns tighter than the F-86F; the slats move forward on the ground and in slow flight. It has six .50 in guns and can carry a drop tank or 2 × 1,000 lb bombs.',
      ),
    ],
  },
  {
    id: 'mig15ddr',
    summary: t(
      'Doğu Almanya’nın ilk jet avcısı: Sovyetler Birliği’nin verdiği MiG-15bis, siyah-kırmızı-altın baklavayla.',
      'East Germany’s first jet fighter: the MiG-15bis supplied by the Soviet Union, wearing a black-red-gold rhombus.',
    ),
    lead: t(
      'Doğu Almanya’nın Ulusal Halk Ordusu 1956’da kuruldu; hava kuvvetleri (Luftstreitkräfte, LSK) aynı yıl altı avcı alayı oluşturdu. Bu alaylar 1956 sonbaharından başlayarak Sovyetler Birliği’nin verdiği MiG-15bis’lerle ve çoğu iki kişilik eğitim uçağı MiG-15UTI olmak üzere aynı ailenin uçaklarıyla donatıldı. Uçak Sovyet MiG-15bis’inin aynısıydı; onu ayıran, ilk yıllarda taşıdığı armasız siyah-kırmızı-altın baklavaydı.',
      'East Germany’s National People’s Army was founded in 1956, and its air force (Luftstreitkräfte, LSK) formed six fighter regiments the same year. From the autumn of 1956 these regiments were equipped with MiG-15bis supplied by the Soviet Union and with other members of the family, most of them MiG-15UTI two-seat trainers. The aircraft was identical to the Soviet MiG-15bis; what set it apart was the plain black-red-gold rhombus it carried in its first years.',
    ),
    facts: [
      { k: K.first, v: t('30 Aralık 1947 (MiG-15 prototipi)', '30 December 1947 (MiG-15 prototype)') },
      { k: K.service, v: t('Doğu Almanya’da 1956 sonbaharından', 'In East Germany from autumn 1956') },
      { k: K.designer, v: t('Artem Mikoyan ve Mihail Gureviç', 'Artem Mikoyan and Mikhail Gurevich') },
      { k: K.maker, v: t('Sovyet fabrikaları; Sovyetler Birliği’nden verildi', 'Soviet factories; supplied by the Soviet Union') },
      { k: K.built, v: t('Doğu Almanya’ya 57 MiG-15bis ve 120 MiG-15UTI', '57 MiG-15bis and 120 MiG-15UTI for East Germany') },
      { k: K.engine, v: t('Klimov VK-1, santrifüj akışlı turbojet, 26,5 kN', 'Klimov VK-1 centrifugal-flow turbojet, 26.5 kN') },
      { k: K.speed, v: t('Yaklaşık 1.060 km/sa, alçakta', 'About 1,060 km/h, at low level') },
      { k: K.guns, v: t('Burnun altında 1 × 37 mm N-37 ve 2 × 23 mm NR-23', '1 × 37 mm N-37 and 2 × 23 mm NR-23 under the nose') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,08 m / 10,1 m', '10.08 m / 10.1 m') },
    ],
    sections: [
      {
        h: t('Hava kuvvetlerinin ilk jetleri', 'The air force’s first jets'),
        p: [
          t(
            'Doğu Almanya’da jet eğitimi orduyla birlikte başlamadı. 1953’te, ordudan önceki silahlı polisin hava kolu için Cottbus’a MiG-15’ler getirildi; ama aynı yazın karışıklıklarında uçuş eğitimi durduruldu ve uçaklar geri götürüldü. Jetler, 1 Mart 1956’da Ulusal Halk Ordusu’nun kurulmasından sonra geri döndü.',
            'Jet training in East Germany did not begin with the army. In 1953 MiG-15s were brought to Cottbus for the air arm of the armed police that came before the army, but flight training was halted in the unrest of that summer and the aircraft were taken away. The jets returned after the National People’s Army was founded on 1 March 1956.',
          ),
          t(
            'Alaylar uçakları 1956 sonbaharından başlayarak aldı. Pilotların çoğu jetle ilk kez tanıştığı için filonun büyük kısmı iki kişilik MiG-15UTI’lerdi: kaynaklar Doğu Almanya’ya 57 MiG-15bis ve 120 MiG-15UTI verildiğini söyler. Avcı alaylarında yerlerini zamanla MiG-17 ve MiG-21 aldı; eğitim uçakları çok daha uzun süre uçtu.',
            'The regiments received their aircraft from the autumn of 1956. Since most pilots were meeting jets for the first time, the bulk of the fleet was two-seat MiG-15UTIs: sources say East Germany received 57 MiG-15bis and 120 MiG-15UTI. In the fighter regiments they were gradually replaced by the MiG-17 and the MiG-21; the trainers flew for much longer.',
          ),
        ],
      },
      {
        h: t('Armasız baklava', 'The plain rhombus'),
        p: [
          t(
            'Hava kuvvetlerinin uçakları Eylül 1956’dan başlayarak ulusal renklerde, siyah, kırmızı ve altın dikey şeritlere bölünmüş bir baklava taşıdı; ortasında henüz devlet arması yoktu. Arma 1959’da bayrağa eklenince uçakların baklavasının ortasına da kondu; yeni işaret 1960’ta uygulamaya girdi. Bu yüzden armasız baklava, ilk yılların MiG-15’lerini ayırt etmeye yarar.',
            'From September 1956 the air force’s aircraft carried a rhombus in the national colours, divided into vertical black, red and gold stripes; it did not yet have the state emblem in the middle. When the emblem was added to the flag in 1959 it was also placed in the centre of the aircraft rhombus, and the new marking came into use in 1960. The plain rhombus therefore marks out the MiG-15s of the early years.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ok kanatlı bir jet avcısıdır. Motoru, silahları ve uçuşu Sovyet MiG-15bis’iyle aynıdır: hafiftir, çok çabuk tırmanır, transonikte kumandası zorlaşır. Burnundaki 37 mm ve iki 23 mm topla bombardıman uçaklarını birkaç isabetle düşürür; ek yakıt tankı ya da 2 × FAB-250 taşıyabilir. Çıplak metal gövdesinde 1956–59’un armasız baklavası vardır.',
        'In the game it is a swept-wing jet fighter. Its engine, guns and flight are those of the Soviet MiG-15bis: it is light, climbs very fast and becomes hard to control near the speed of sound. With the 37 mm and two 23 mm cannons in its nose it brings bombers down in a few hits; it can carry drop tanks or 2 × FAB-250. Its bare-metal airframe carries the plain rhombus of 1956–59.',
      ),
    ],
  },
  {
    id: 'ar234c3',
    summary: t(
      'Blitz’in dört motorlu son sürümü: her kanadın altında yan yana iki BMW 003.',
      'The last, four-engined version of the Blitz: two BMW 003s side by side under each wing.',
    ),
    lead: t(
      'Arado Ar 234 C, dünyanın ilk jet bombardıman uçağının son üretim sürümüdür. İki Jumo 004’ün yerini dört hafif BMW 003 aldı; motorlar B serisinin bağlantılarına asılan iki çift nasele yerleştirildi, kanat değişmedi. Kabin yeniden çizildi, burnun altına iki top eklendi. Seri üretim 1945 Şubat’ının sonunda başladı, ama savaş bitene dek ancak bir avuç uçak tamamlanabildi.',
      'The Arado Ar 234 C was the last production version of the world’s first jet bomber. Four light BMW 003s replaced the two Jumo 004s; the engines went into two twin nacelles hung from the B series’ mountings, and the wing was left unchanged. The cockpit was redrawn and two cannon were added under the nose. Series production began at the end of February 1945, but only a handful of aircraft were finished before the war ended.',
    ),
    facts: [
      { k: K.first, v: t('Eylül–Ekim 1944 (V19, C serisinin ilk prototipi)', 'September–October 1944 (V19, the first C-series prototype)') },
      { k: K.service, v: t('Üretim Şubat 1945 sonunda başladı', 'Production began at the end of February 1945') },
      { k: K.designer, v: t('Walter Blume (Arado)', 'Walter Blume (Arado)') },
      { k: K.maker, v: t('Arado, Alt-Lönnewitz', 'Arado, Alt-Lönnewitz') },
      { k: K.built, v: t('14–19 (kaynaklar ayrışıyor)', '14–19 (sources differ)') },
      { k: K.engine, v: t('4 × BMW 003A-1, eksenel akışlı turbojet, her biri 7,85 kN (800 kp)', '4 × BMW 003A-1 axial-flow turbojets, 7.85 kN (800 kp) each') },
      { k: K.speed, v: t('873 km/sa, 6.000 m’de', '873 km/h at 6,000 m') },
      { k: K.guns, v: t('2 × 20 mm MG 151/20 burun altında; motorların ve gövdenin altında bomba', '2 × 20 mm MG 151/20 under the nose; bombs under the engines and fuselage') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('14,41 m / 12,84 m', '14.41 m / 12.84 m') },
    ],
    sections: [
      {
        h: t('Dört motor, iki nasel', 'Four engines, two nacelles'),
        p: [
          t(
            'Arado dört motoru önce ayrı ayrı nasellerde denedi (V6), sonra ikişer ikişer birleştirdi (V8). İkincisi kanadı değiştirmeden B serisinin motor bağlantılarına oturuyordu ve seçildi. BMW 003 Jumo 004’ten hafifti; dört motorun toplam itkisi iki Jumo’nunkini rahatça aşıyordu. Kaynaklara göre C-3 6.000 m’de 873 km/sa ile B-2’den saatte yüz kilometreden fazla hızlıydı ve 10.000 m’ye on dakikada tırmanıyordu.',
            'Arado first tried the four engines in separate nacelles (V6), then joined them in pairs (V8). The second layout fitted the B series’ engine mountings without changing the wing, and it was chosen. The BMW 003 was lighter than the Jumo 004, and the four engines together comfortably outpowered two Jumos. Sources give the C-3 873 km/h at 6,000 m, more than a hundred kilometres an hour faster than the B-2, and a climb to 10,000 m in ten minutes.',
          ),
        ],
      },
      {
        h: t('Yeni kabin', 'A new cockpit'),
        p: [
          t(
            'C serisinin kabininin üst çizgisi hafifçe kabarıktı; 13 parçalı cam 8 parçaya indi ve tepedeki periskopa geriye yatık bir kaporta eklendi. Pilot hâlâ tek başınaydı. Burnun altına öne bakan iki MG 151/20 kondu: uçak gerektiğinde avcı gibi de kullanılabilsin diye.',
            'The C series’ cockpit had a slightly bulged upper outline; the 13 glazed panels were cut to 8 and the roof periscope got a swept-back fairing. The pilot still flew alone. Two forward-firing MG 151/20s went under the nose, so the aircraft could double as a fighter when needed.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört motorlu jet bombardıman uçağıdır: Ar 234 B-2’den hızlı ve çabuk tırmanır, burun altındaki iki 20 mm topla kendini de savunabilir. Kalkışta kanat altındaki Walter roketleri yanar, yanma bitince atılır ve paraşütle düşer; uçak yere inip durunca yenisi takılır (yalnız görüntü).',
        'In the game it is a four-engined jet bomber: faster than the Ar 234 B-2 and quick to climb, and it can defend itself with the two 20 mm cannon under the nose. On take-off the Walter rockets under the wings burn, are dropped when spent and come down on parachutes; new ones are fitted once the aircraft lands and stops (visual only).',
      ),
    ],
  },
  {
    id: 'tu14',
    summary: t(
      'Sovyet Deniz Havacılığının düz kanatlı jet torpido bombardıman uçağı.',
      'The straight-winged jet torpedo bomber of Soviet Naval Aviation.',
    ),
    lead: t(
      'Tupolev Tu-14, Il-28 ile aynı görev için yarışan, daha ağır ve daha uzun menzilli bir jet bombardıman uçağıdır. Hava Kuvvetleri Il-28’i seçince Tu-14 Deniz Havacılığına torpido bombardıman uçağı olarak verildi. Navigatör camlı burunda, nişancı kuyruktaki ayrı basınçlı kabinde otururdu. 1959’a kadar mayın-torpido alaylarında uçtu.',
      'The Tupolev Tu-14 was a heavier, longer-ranged jet bomber that competed with the Il-28 for the same role. When the Air Force chose the Il-28, the Tu-14 went to Naval Aviation as a torpedo bomber. The navigator sat in the glazed nose, the gunner in a separate pressurised cabin in the tail. It served with the mine-torpedo regiments until 1959.',
    ),
    facts: [
      { k: K.first, v: t('13 Ekim 1949', '13 October 1949') },
      { k: K.service, v: t('1952 (Deniz Havacılığı)', '1952 (Naval Aviation)') },
      { k: K.designer, v: t('Tupolev tasarım bürosu', 'Tupolev design bureau') },
      { k: K.maker, v: t('İrkutsk uçak fabrikası', 'Irkutsk aircraft plant') },
      { k: K.built, v: t('87–150 (kaynaklar ayrışıyor)', '87–150 (sources differ)') },
      { k: K.engine, v: t('2 × Klimov VK-1, santrifüj akışlı turbojet, her biri 26,5 kN', '2 × Klimov VK-1 centrifugal-flow turbojets, 26.5 kN each') },
      { k: K.speed, v: t('845 km/sa, 5.000 m’de', '845 km/h at 5,000 m') },
      { k: K.guns, v: t('2 × 23 mm NR-23 burunda, 2 × 23 mm NR-23 KDU-81 kuyruk taretinde; 3.000 kg bomba, mayın ya da torpido', '2 × 23 mm NR-23 in the nose, 2 × 23 mm NR-23 in the KDU-81 tail turret; 3,000 kg of bombs, mines or torpedoes') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('21,69 m / 21,95 m', '21.69 m / 21.95 m') },
    ],
    sections: [
      {
        h: t('Il-28’e karşı', 'Against the Il-28'),
        p: [
          t(
            'Tupolev’in ilk prototipleri İngiliz Nene motorluydu. Tasarım sonra üç kişilik mürettebata indirildi: pilot, bombardıman nişancısı-navigatör ve kuyruk nişancısı. Sırt ve karın taretleri kaldırıldı, kuyrukta iki NR-23’lü KDU-81 tareti kaldı. Il-28 daha hafifti ve Hava Kuvvetleri onu seçti.',
            'Tupolev’s first prototypes had British Nene engines. The design was later cut to a crew of three: the pilot, the bombardier-navigator and the tail gunner. The dorsal and ventral turrets were dropped, leaving a KDU-81 turret with two NR-23s in the tail. The Il-28 was lighter, and the Air Force chose it.',
          ),
        ],
      },
      {
        h: t('Torpido bombardıman uçağı', 'Torpedo bomber'),
        p: [
          t(
            'Deniz Havacılığında bomba bölmesindeki 3 tonluk yük bomba, torpido ya da mayın olabiliyordu. Navigatörün fırlatma koltuğu deniz sürümünde eklendi. Uçak 1959’da hizmetten çekildi.',
            'With Naval Aviation the 3-ton load in its bomb bay could be bombs, torpedoes or mines. The navigator’s ejection seat was added for the naval version. The aircraft was withdrawn from service in 1959.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır jet bombardıman uçağıdır: 3 tona kadar bomba taşır, kuyruktaki iki 23 mm topun tareti nişancının hedefine döner, burunda iki sabit 23 mm vardır. Bomba koşusu başlayınca bölmenin iki uzun kapağı açılır, son bomba düşünce kapanır.',
        'In the game it is a heavy jet bomber: it carries up to 3 tons of bombs, its tail turret with two 23 mm cannon swings towards the gunner’s target, and it has two fixed 23 mm in the nose. When the bomb run begins the two long bay doors open, and they close after the last bomb falls.',
      ),
    ],
  },
  {
    id: 'b57b',
    summary: t(
      'Canberra’nın Amerika’da taarruza göre yeniden tasarlanmış sürümü; dönen bomba kapağıyla.',
      'The Canberra redesigned in America for attack, with a rotary bomb door.',
    ),
    lead: t(
      'Martin B-57B, İngiliz Canberra’nın ABD’de lisansla üretilip taarruz uçağına dönüştürülmüş sürümüdür. Camlı nişancı burnu kaldırıldı, pilot ve navigatör savaş uçağı kanopisi altında arka arkaya oturdu. Kanatlara toplar, dış kanada askılar eklendi; bomba bölmesine XB-51’den alınan dönen kapak kondu. Vietnam’da gece ve gündüz taarruzlarında kullanıldı.',
      'The Martin B-57B was the British Canberra, licence-built in the United States and turned into an attack aircraft. The glazed bomb-aimer’s nose went, and the pilot and navigator sat in tandem under a fighter canopy. Guns went into the wings and pylons onto the outer wings, and the bomb bay got a rotary door taken from the XB-51. It flew day and night attack missions in Vietnam.',
    ),
    facts: [
      { k: K.first, v: t('18 Haziran 1954', '18 June 1954') },
      { k: K.service, v: t('Ocak 1955 (461. Bombardıman Kanadı)', 'January 1955 (461st Bombardment Wing)') },
      { k: K.designer, v: t('Glenn L. Martin Company (English Electric Canberra’dan)', 'Glenn L. Martin Company (from the English Electric Canberra)') },
      { k: K.maker, v: t('Martin, Middle River (Baltimore)', 'Martin, Middle River (Baltimore)') },
      { k: K.built, v: t('ABD Hava Kuvvetleri için bütün sürümlerden 403 Canberra', '403 Canberras of all versions for the US Air Force') },
      { k: K.engine, v: t('2 × Wright J65-W-5 (lisanslı Sapphire), eksenel akışlı turbojet, her biri 32,1 kN', '2 × Wright J65-W-5 (licence-built Sapphire) axial-flow turbojets, 32.1 kN each') },
      { k: K.speed, v: t('960 km/sa, 760 m’de', '960 km/h at 760 m') },
      { k: K.guns, v: t('İlk 90 uçakta 8 × 12,7 mm, sonra 4 × 20 mm M39; bölmede 2.000 kg, dış kanadın dört askısında 1.300 kg', '8 × 12.7 mm on the first 90 aircraft, then 4 × 20 mm M39; 2,000 kg in the bay and 1,300 kg on four outer-wing pylons') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('19,51 m / 19,96 m', '19.51 m / 19.96 m') },
    ],
    sections: [
      {
        h: t('Dönen kapak', 'The rotary door'),
        p: [
          t(
            'B-57B’nin bombaları kapağın iç yüzüne asılıydı. Kapak boyuna ekseni etrafında yarım tur dönünce bombalar gövdenin altına çıkıyor, bölme hiç açık kalmıyordu: yüksek hızda açık bölmenin yaptığı sarsıntı ve sürükleme olmuyordu. Kapak Martin’in XB-51 deneme uçağı için tasarlanmıştı.',
            'The B-57B’s bombs hung on the inside of the door. When the door turned half a revolution about its long axis the bombs came out under the fuselage, and the bay was never left open: there was none of the buffeting and drag of an open bay at high speed. The door had been designed for Martin’s XB-51 test aircraft.',
          ),
        ],
      },
      {
        h: t('Vietnam', 'Vietnam'),
        p: [
          t(
            'B-57B’ler 1965’ten başlayarak Güney Vietnam’dan taarruz görevlerine çıktı; gece için alt yüzleri siyaha boyandı. Arka gövdedeki üçgen hava frenleri ve kanattaki parmak frenleri dalarak bombalamaya izin veriyordu.',
            'From 1965 B-57Bs flew attack missions from South Vietnam, their undersides painted black for night work. The triangular air brakes on the rear fuselage and the finger brakes in the wings allowed dive bombing.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki kişilik jet taarruz-bombardıman uçağıdır: kanatta dört 20 mm M39, dönen kapakta 8 bomba ve dış kanadın askılarında ek bomba taşır, hava frenleriyle dalarak da bombalar. Bomba koşusunda kapak yarım tur döner ve bombalar gövdenin altına çıkar; hava frenleri arka gövdenin iki yanında açılır, parmak frenleri kanattan dikilir.',
        'In the game it is a two-seat jet attack bomber: four 20 mm M39s in the wings, 8 bombs on the rotary door and more on the outer-wing pylons, and it can dive-bomb with its air brakes. On the bomb run the door turns half a revolution and the bombs come out under the fuselage; the air brakes open on both sides of the rear fuselage and the finger brakes rise from the wings.',
      ),
    ],
  },
];
