// Ansiklopedi makaleleri, 1944 uçakları (katalog yılına göre).

import { K, t, type Article } from '../tur';

export const A1944: Article[] = [
  {
    id: 'p51d',
    summary: t(
      'Bombardıman uçaklarına Berlin’e kadar eşlik eden uzun menzilli avcı.',
      'The long-range fighter that escorted the bombers all the way to Berlin.',
    ),
    lead: t(
      'North American P-51 Mustang, İngilizlerin isteğiyle tasarlandı, Rolls-Royce Merlin motoruyla savaşın en iyi avcılarından biri oldu. Laminer akış kanadı ve büyük yakıt kapasitesiyle 1944’ten itibaren ABD bombardıman uçaklarına Almanya’nın içlerine kadar eşlik etti ve Luftwaffe’nin gündüz avcı gücünü yıprattı. D sürümü kabarcık kokpitiyle tanınır.',
      'The North American P-51 Mustang was designed at British request and, with the Rolls-Royce Merlin, became one of the best fighters of the war. With its laminar-flow wing and large fuel capacity, from 1944 it escorted American bombers deep into Germany and wore down the Luftwaffe’s daylight fighter force. The D is recognisable by its bubble canopy.',
    ),
    facts: [
      { k: K.first, v: t('26 Ekim 1940 (NA-73X)', '26 October 1940 (NA-73X)') },
      { k: K.service, v: t('1942 (Allison motorlu); P-51D 1944', '1942 (Allison-engined); the P-51D in 1944') },
      { k: K.designer, v: t('Edgar Schmued (North American)', 'Edgar Schmued (North American)') },
      { k: K.maker, v: t('North American Aviation', 'North American Aviation') },
      { k: K.built, v: t('15.000’i aşkın (bütün sürümler); yaklaşık 8.000’i D', 'More than 15,000 (all variants), about 8,000 of them Ds') },
      { k: K.engine, v: t('Packard V-1650-7 (lisanslı Merlin), V12, iki kademeli kompresör, yaklaşık 1.500 bg; acil güçte daha fazla', 'Packard V-1650-7 (licence-built Merlin), V12 with two-stage supercharger, about 1,500 hp; more with emergency power') },
      { k: K.speed, v: t('Yaklaşık 700 km/sa, 7.600 m’de', 'About 700 km/h at 7,600 m') },
      { k: K.guns, v: t('Kanatlarda 6 × 12,7 mm M2 Browning; bomba ya da HVAR roket', '6 × .50 in M2 Browning in the wings; bombs or HVAR rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,28 m / 9,83 m', '11.28 m / 9.83 m') },
    ],
    sections: [
      {
        h: t('İngilizler için bir avcı', 'A fighter for the British'),
        p: [
          t(
            '1940’ta İngiliz satın alma heyeti North American’dan Curtiss P-40 üretmesini istedi. Şirket bunun yerine yeni bir avcı tasarlamayı önerdi; Edgar Schmued’in ekibinin çizdiği prototip birkaç ay içinde hazırdı. NACA’nın laminer akış kanadı sürüklemeyi azalttı; gövdenin altındaki radyatör, ısınan havayı geriye doğru iterek neredeyse kendi sürüklemesini karşılıyordu.',
            'In 1940 the British purchasing commission asked North American to build Curtiss P-40s. The company proposed designing a new fighter instead; the prototype drawn by Edgar Schmued’s team was ready within months. The NACA laminar-flow wing reduced drag, and the radiator under the fuselage, by pushing the heated air out backwards, almost paid for its own drag.',
          ),
          t(
            'İlk Mustang’lar Allison motorluydu ve yüksek irtifada zayıftı. 1942’de İngilizler uçağa Merlin taktı; sonuç olağanüstüydü. Packard’ın lisansla yaptığı iki kademeli Merlin’le P-51B ve C, sonra kabarcık kokpitli P-51D geldi.',
            'The first Mustangs had Allison engines and were weak at high altitude. In 1942 the British fitted a Merlin, with outstanding results. With the two-stage Merlin built under licence by Packard came the P-51B and C, then the bubble-canopied P-51D.',
          ),
        ],
      },
      {
        h: t('Berlin’e kadar', 'All the way to Berlin'),
        p: [
          t(
            'Atılabilir tanklarla Mustang’ın menzili, İngiltere’den kalkan bombardıman uçaklarına Berlin’e kadar eşlik etmeye yetiyordu. 1944 başından itibaren refakat avcıları bombardıman kollarının çevresinde kalmak yerine Alman avcılarını avlamaya serbest bırakıldı; Luftwaffe birkaç ayda deneyimli pilotlarının büyük kısmını kaybetti.',
            'With drop tanks the Mustang had the range to escort bombers from England all the way to Berlin. From early 1944 the escort fighters were freed to hunt German fighters rather than stay close to the bombers, and within months the Luftwaffe lost most of its experienced pilots.',
          ),
          t(
            'Siyah Amerikalı pilotlardan oluşan Tuskegee birlikleri de kuyrukları kırmızı boyalı P-51’lerle refakat görevleri yaptı. Mustang Kore Savaşı’nda yeniden savaştı ve birçok ülkede 1950’lere, hatta daha sonrasına kadar uçtu.',
            'The Tuskegee Airmen, units of Black American pilots, also flew escort missions in P-51s with red-painted tails. The Mustang fought again in the Korean War and flew with many countries into the 1950s and beyond.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır: iki kademeli kompresörü sayesinde yüksekte çok hızlıdır, menzili çok uzundur ve kabarcık kokpiti arkayı iyi gösterir. Altı 12,7 mm makinelisi vardır; araştırmayla HVAR roketleri de taşıyabilir. Bombardıman kollarına refakat için en uygun avcılardan biridir.',
        'In the game it is an energy fighter: its two-stage supercharger makes it very fast high up, its range is very long and its bubble canopy gives a good view behind. It has six .50 in guns and, once researched, can carry HVAR rockets. It is one of the best fighters for escorting bomber formations.',
      ),
    ],
  },
  {
    id: 'me262',
    summary: t(
      'Savaşa giren ilk jet avcısı: dört 30 mm topla bombardıman avcısı.',
      'The first jet fighter in combat: a bomber hunter with four 30 mm cannon.',
    ),
    lead: t(
      'Messerschmitt Me 262 Schwalbe, muharebeye giren ilk jet avcısıdır. Müttefik avcılarından 150 km/sa’ten fazla hızlıydı ve dört 30 mm topuyla bir bombardıman uçağını birkaç isabetle düşürebiliyordu. Ama Jumo 004 motorlarının ömrü kısaydı ve gaz kolu ağır tepki veriyordu; uçak en savunmasız anını kalkış ve inişte yaşıyordu.',
      'The Messerschmitt Me 262 Schwalbe was the first jet fighter to see combat. It was more than 150 km/h faster than Allied fighters, and with its four 30 mm cannon it could bring down a bomber with a few hits. But its Jumo 004 engines had a short life and responded sluggishly to the throttle, and the aircraft was most vulnerable on take-off and landing.',
    ),
    facts: [
      { k: K.first, v: t('18 Nisan 1941 (pervane motoruyla); jetle 18 Temmuz 1942', '18 April 1941 (with a piston engine); on jet power 18 July 1942') },
      { k: K.service, v: t('1944', '1944') },
      { k: K.designer, v: t('Messerschmitt AG (Woldemar Voigt’un ekibi)', 'Messerschmitt AG (Woldemar Voigt’s team)') },
      { k: K.maker, v: t('Messerschmitt AG', 'Messerschmitt AG') },
      { k: K.built, v: t('Yaklaşık 1.400', 'About 1,400') },
      { k: K.engine, v: t('2 × Junkers Jumo 004B, eksenel akışlı turbojet, her biri 8,8 kN', '2 × Junkers Jumo 004B axial-flow turbojets, 8.8 kN each') },
      { k: K.speed, v: t('Yaklaşık 870 km/sa', 'About 870 km/h') },
      { k: K.guns, v: t('Burunda 4 × 30 mm MK 108; bazılarında kanat altında R4M roketleri', '4 × 30 mm MK 108 in the nose; R4M rockets under the wings on some') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,65 m / 10,6 m', '12.65 m / 10.6 m') },
    ],
    sections: [
      {
        h: t('Motor bekleyen bir gövde', 'An airframe waiting for engines'),
        p: [
          t(
            'Me 262’nin gövdesi jet motorlarından önce hazırdı; ilk uçuşlarını burnuna takılan bir pervane motoruyla yaptı. Kanatlarına verilen hafif ok açısı aslında aerodinamik için değil, beklenenden ağır çıkan motorlar yüzünden ağırlık merkezini düzeltmek içindi. Jetle ilk uçuş Temmuz 1942’de oldu.',
            'The Me 262’s airframe was ready before its jet engines; it made its first flights with a piston engine in the nose. The slight sweep of its wings was in fact not for aerodynamics but to correct the centre of gravity for engines that turned out heavier than expected. The first flight on jet power came in July 1942.',
          ),
          t(
            'Isıya dayanıklı alaşımlar için gereken nikel ve krom Almanya’da kıttı. Bu yüzden Jumo 004’ler genellikle birkaç on saatte bir değiştirilmek zorundaydı; gaz kolu hızlı açılırsa motor alev alabilir ya da sönebilirdi.',
            'The nickel and chromium needed for heat-resistant alloys were scarce in Germany. As a result the Jumo 004s usually had to be replaced after a few tens of hours, and if the throttle was opened quickly the engine could catch fire or flame out.',
          ),
        ],
      },
      {
        h: t('Muharebede', 'In combat'),
        p: [
          t(
            'Me 262 1944 yazında muharebeye girdi. Hitler’in uçağın hızlı bombardıman uçağı olarak da kullanılmasını istemesi, avcı birliklerinin kuruluşunu ne kadar geciktirdi, hâlâ tartışılır. Savaşın son aylarında Me 262’ler Amerikan bombardıman kollarına ağır darbeler vurdu, ama sayıları azdı, yakıt ve deneyimli pilot kıttı.',
            'The Me 262 entered combat in the summer of 1944. How far Hitler’s insistence on also using it as a fast bomber delayed the fighter units is still debated. In the last months of the war Me 262s dealt American bomber formations heavy blows, but they were few, and fuel and experienced pilots were scarce.',
          ),
          t(
            'Müttefik pilotlar Me 262’yi havada yakalayamıyordu; onu kalkış ve iniş sırasında, yavaşken, üslerinin çevresinde bekleyerek avladılar.',
            'Allied pilots could not catch the Me 262 in the air; they hunted it around its airfields, waiting for it while it was slow on take-off and landing.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır ve araştırma ağacındaki ilk jet avcısıdır: pervanelilerden çok hızlıdır, dört 30 mm topu bombardıman uçaklarını tek geçişte parçalar. Jumo 004’ler gaz koluna çok geç tepki verir; yavaşken, kalkışta ve inişte savunmasızdır. “Sturmvogel” yüküyle 2 × 250 kg bomba da taşıyabilir.',
        'In the game it is an energy fighter and the first jet fighter in the research tree: much faster than the piston aircraft, its four 30 mm cannon tear bombers apart in a single pass. The Jumo 004s respond very slowly to the throttle, and it is vulnerable when slow, on take-off and on landing. With the “Sturmvogel” load it can also carry 2 × 250 kg bombs.',
      ),
    ],
  },
  {
    id: 'p47d',
    summary: t(
      '“Jug”: dev motorlu, sekiz makineli, son derece dayanıklı avcı-bombardıman.',
      'The “Jug”: a huge-engined, eight-gun, extremely tough fighter-bomber.',
    ),
    lead: t(
      'Republic P-47 Thunderbolt, savaşın en ağır tek motorlu avcısıdır. Dev, turbo kompresörlü yıldız motoru onu yüksekte çok hızlı yaptı, ağırlığı dalışta yakalanamaz kıldı. Sekiz 12,7 mm makinelisi ve inanılmaz dayanıklılığıyla önce refakat avcısı, sonra savaşın en etkili avcı-bombardımanlarından biri oldu. 15.000’i aşkın üretildi.',
      'The Republic P-47 Thunderbolt was the heaviest single-engined fighter of the war. Its huge turbo-supercharged radial made it very fast high up, and its weight made it uncatchable in a dive. With eight .50 in guns and incredible toughness it was first an escort fighter and then one of the most effective fighter-bombers of the war. More than 15,000 were built.',
    ),
    facts: [
      { k: K.first, v: t('6 Mayıs 1941 (XP-47B)', '6 May 1941 (XP-47B)') },
      { k: K.service, v: t('1942; P-47D 1943', '1942; the P-47D in 1943') },
      { k: K.designer, v: t('Alexander Kartveli', 'Alexander Kartveli') },
      { k: K.maker, v: t('Republic Aviation; lisansla Curtiss', 'Republic Aviation; under licence by Curtiss') },
      { k: K.built, v: t('Yaklaşık 15.600 (bütün sürümler)', 'About 15,600 (all variants)') },
      { k: K.engine, v: t('Pratt & Whitney R-2800 Double Wasp, 18 silindirli çift sıralı yıldız, turbo kompresörlü, yaklaşık 2.000 bg', 'Pratt & Whitney R-2800 Double Wasp, 18-cylinder twin-row radial with turbo-supercharger, about 2,000 hp') },
      { k: K.speed, v: t('Yaklaşık 700 km/sa, 9.100 m’de', 'About 700 km/h at 9,100 m') },
      { k: K.guns, v: t('Kanatlarda 8 × 12,7 mm M2 Browning; bomba ve HVAR roket', '8 × .50 in M2 Browning in the wings; bombs and HVAR rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,42 m / 11,0 m', '12.42 m / 11.0 m') },
    ],
    sections: [
      {
        h: t('Turbo kompresörün etrafında', 'Built around the turbo-supercharger'),
        p: [
          t(
            'Gürcü asıllı tasarımcı Alexander Kartveli, uçağı bir motorun ve onun turbo kompresörünün çevresine kurdu: turbo kompresör gövdenin arkasındaydı ve hava ile egzoz gazları uzun borularla ona taşınıyordu. Ortaya devasa bir gövde çıktı; pilotlar ona süt şişesine benzediği için “Jug” dedi.',
            'Georgian-born designer Alexander Kartveli built the aircraft around an engine and its turbo-supercharger: the turbo sat in the rear fuselage, with air and exhaust gases ducted to it through long pipes. The result was a massive fuselage, which pilots nicknamed the “Jug” for its milk-bottle shape.',
          ),
        ],
      },
      {
        h: t('Refakatten kara desteğine', 'From escort to ground attack'),
        p: [
          t(
            'P-47 1943’te Avrupa’da ilk uzun menzilli refakat avcılarından biri oldu; yüksekte hızlıydı ve dalışta hiçbir Alman avcısı ona yetişemiyordu. 1944’te refakat görevini büyük ölçüde P-51 üstlenince P-47 avcı-bombardıman olarak öne çıktı: bombalar, roketler ve sekiz makinelisiyle tanklara, trenlere ve kollara saldırdı.',
            'In 1943 the P-47 became one of the first long-range escort fighters in Europe; it was fast high up and no German fighter could follow it in a dive. When the P-51 largely took over the escort role in 1944, the P-47 came into its own as a fighter-bomber, attacking tanks, trains and columns with bombs, rockets and its eight guns.',
          ),
          t(
            'Yıldız motoru ve sağlam yapısı, ağır hasar almış P-47’lerin bile üslerine dönebilmesini sağladı. Brezilya ve Meksika birlikleri de P-47 ile savaştı; savaştan sonra Türk Hava Kuvvetleri dahil birçok hava kuvveti onu kullandı.',
            'Its radial engine and rugged structure let even badly damaged P-47s get home. Brazilian and Mexican squadrons also fought in P-47s, and after the war many air forces, the Turkish Air Force among them, flew it.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır avcıdır ve enerji taktiğiyle savaşır: turbo kompresörü onu yüksekte çok hızlı yapar, dalışta yakalanmaz ve yüksek hızda iyi yuvarlanır. Sekiz 12,7 mm makinelisi güçlüdür ve çok dayanıklıdır. Alçakta ve dönüşte ağırdır. Araştırmayla 10 HVAR roketi ve iki bomba taşır.',
        'In the game it is a heavy fighter that fights with energy tactics: its turbo-supercharger makes it very fast high up, it cannot be caught in a dive and it rolls well at high speed. Its eight .50 in guns are powerful and it is very tough. It is heavy low down and in the turn. Once researched, it carries 10 HVAR rockets and two bombs.',
      ),
    ],
  },
  {
    id: 'il10',
    summary: t(
      'Il-2’nin daha hızlı, tamamen metal halefi.',
      'The faster, all-metal successor to the Il-2.',
    ),
    lead: t(
      'Ilyushin Il-10, Il-2’nin deneyimiyle tasarlanan yeni bir taarruz uçağıdır. Zırhlı kabuk fikri korundu, ama uçak tamamen metal yapıldı, daha temiz bir gövde ve daha güçlü AM-42 motoru aldı. Il-2’den çok daha hızlıydı; savaşın son aylarında cepheye ulaştı ve Kore Savaşı’nda da kullanıldı.',
      'The Ilyushin Il-10 was a new attack aircraft designed with the experience of the Il-2. The idea of an armoured shell was kept, but the aircraft was built entirely of metal, with a cleaner airframe and the more powerful AM-42 engine. It was much faster than the Il-2; it reached the front in the last months of the war and was also used in the Korean War.',
    ),
    facts: [
      { k: K.first, v: t('1944', '1944') },
      { k: K.service, v: t('1944 sonu; muharebede 1945', 'Late 1944; in combat in 1945') },
      { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
      { k: K.maker, v: t('Sovyet devlet fabrikaları; Çekoslovakya’da lisansla Avia B-33', 'Soviet state factories; in Czechoslovakia under licence as the Avia B-33') },
      { k: K.built, v: t('Sovyetler Birliği’nde yaklaşık 4.600; ayrıca Avia B-33’ler', 'About 4,600 in the Soviet Union, plus the Avia B-33s') },
      { k: K.engine, v: t('Mikulin AM-42, V12, yaklaşık 2.000 bg', 'Mikulin AM-42, V12, about 2,000 hp') },
      { k: K.speed, v: t('Yaklaşık 550 km/sa', 'About 550 km/h') },
      { k: K.guns, v: t('Kanatlarda 2 × 23 mm top ve 2 × 7,62 mm ShKAS, arkada 1 × 12,7 mm UBT; roket ve 400–600 kg bomba', '2 × 23 mm cannon and 2 × 7.62 mm ShKAS in the wings, 1 × 12.7 mm UBT in the rear; rockets and 400–600 kg of bombs') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('13,4 m / 11,12 m', '13.4 m / 11.12 m') },
    ],
    sections: [
      {
        h: t('Il-2’nin dersleri', 'The lessons of the Il-2'),
        p: [
          t(
            'Il-10, Il-2’nin yapısını değil fikrini aldı: motor, pilot, nişancı ve yakıt yine zırhlı bir kabuğun içindeydi, ama gövde tamamen metaldi ve çok daha temizdi. İniş takımı Il-2’deki gibi kanat altındaki çıkıntılara değil kanadın içine, tekerlekler dönerek geriye katlanıyordu. Daha güçlü motorla birlikte bu değişiklikler hızı belirgin biçimde artırdı.',
            'The Il-10 took the Il-2’s idea rather than its structure: the engine, pilot, gunner and fuel were still inside an armoured shell, but the airframe was all metal and much cleaner. The undercarriage retracted backwards into the wing, the wheels turning as they went, instead of into fairings under the wing as on the Il-2. Together with the stronger engine, these changes raised the speed markedly.',
          ),
        ],
      },
      {
        h: t('Savaşın sonu ve Kore', 'The end of the war and Korea'),
        p: [
          t(
            'Il-10 1945 başında muharebeye girdi ve savaşın son aylarında Almanya’ya karşı ve Ağustos 1945’te Japonlara karşı kullanıldı. Savaştan sonra Doğu Bloku ülkelerinin ve Çin’in hava kuvvetlerinde uçtu; Kore Savaşı’nda Kuzey Kore Il-10’ları savaştı.',
            'The Il-10 entered combat in early 1945 and was used against Germany in the last months of the war and against Japan in August 1945. After the war it flew with the air forces of the Eastern Bloc and China; North Korean Il-10s fought in the Korean War.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz uçağıdır: Il-2’den çok daha hızlıdır, ağır zırhını korur ve arkasında 12,7 mm’lik bir nişancı taşır. İki 23 mm topu, bombaları ve araştırmayla gelen roketleriyle kara hedeflerine saldırır.',
        'In the game it is a ground-attack aircraft: much faster than the Il-2, it keeps the heavy armour and carries a 12.7 mm rear gunner. It attacks ground targets with its two 23 mm cannon, bombs and, once researched, rockets.',
      ),
    ],
  },
  {
    id: 'sb2c',
    summary: t(
      'Zor doğan ama savaşın sonunda Japon donanmasını vuran büyük pike bombardıman uçağı.',
      'A large dive bomber with a troubled birth that struck the Japanese fleet at the end of the war.',
    ),
    lead: t(
      'Curtiss SB2C Helldiver, SBD Dauntless’ın yerini almak için tasarlanan büyük ve güçlü bir pike bombardıman uçağıdır. Gelişimi uzun ve sorunlu geçti, ekipler başta ondan hiç hoşlanmadı. Sorunları giderilen sonraki sürümler ise 1944–45’te Pasifik’teki büyük deniz muharebelerinde ABD Donanması’nın ana pike bombardıman uçağı oldu.',
      'The Curtiss SB2C Helldiver was a large, powerful dive bomber designed to replace the SBD Dauntless. Its development was long and troubled, and crews disliked it at first. Once its problems were sorted out, the later versions became the US Navy’s main dive bomber in the great naval battles of the Pacific in 1944–45.',
    ),
    facts: [
      { k: K.first, v: t('18 Aralık 1940', '18 December 1940') },
      { k: K.service, v: t('1943 sonu; SB2C-4 1944', 'Late 1943; the SB2C-4 in 1944') },
      { k: K.maker, v: t('Curtiss-Wright; Kanada’da Fairchild ve Canadian Car & Foundry', 'Curtiss-Wright; in Canada by Fairchild and Canadian Car & Foundry') },
      { k: K.built, v: t('7.000’i aşkın (bütün sürümler)', 'More than 7,000 (all variants)') },
      { k: K.engine, v: t('Wright R-2600-20 Cyclone 14, çift sıralı yıldız, yaklaşık 1.900 bg', 'Wright R-2600-20 Cyclone 14, twin-row radial, about 1,900 hp') },
      { k: K.speed, v: t('Yaklaşık 475 km/sa', 'About 475 km/h') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm top, arkada çift 7,62 mm; iç bölmede 1.000 lb (454 kg), kanat altında ek bomba ya da roket', '2 × 20 mm cannon in the wings, twin .30 in in the rear; 1,000 lb (454 kg) in the internal bay, plus bombs or rockets under the wings') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('15,17 m / 11,18 m', '15.17 m / 11.18 m') },
    ],
    sections: [
      {
        h: t('Zor bir doğum', 'A troubled birth'),
        p: [
          t(
            'Helldiver, uçak gemisi asansörlerine sığması için kısa tutulmuş bir gövdeye büyük bir motor ve iç bomba bölmesi sığdırmak zorundaydı. Bu kısa gövde uçuş sorunlarına yol açtı; üretim sırasında yapılan sayısız değişiklik ise teslimatları geciktirdi. İlk sürümler ağır, dengesiz ve bakımı zordu; ekipler ona ağır lakaplar taktı.',
            'The Helldiver had to fit a large engine and an internal bomb bay into a fuselage kept short to fit aircraft carrier lifts. The short fuselage caused handling problems, and countless changes made during production delayed deliveries. The first versions were heavy, unstable and hard to maintain, and crews gave it harsh nicknames.',
          ),
        ],
      },
      {
        h: t('Pasifik’in son yılları', 'The last years in the Pacific'),
        p: [
          t(
            'Helldiver Kasım 1943’te Rabaul’a yapılan saldırıyla muharebeye girdi. Haziran 1944’teki Filipin Denizi Muharebesi’nde, Ekim 1944’teki Leyte Körfezi’nde ve Nisan 1945’te dev Japon zırhlısı Yamato’nun batırılmasında ABD uçak gemilerinden kalkan Helldiver’lar da vardı.',
            'The Helldiver went into combat with the raid on Rabaul in November 1943. Helldivers from American carriers were in action at the Battle of the Philippine Sea in June 1944, at Leyte Gulf in October 1944 and in the sinking of the giant Japanese battleship Yamato in April 1945.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır: hava frenleriyle yaklaşık 70 derece dalar ve bombasını yaklaşık 700 m’de bırakır. Daha büyük ve güçlüdür; kanatlarındaki iki 20 mm top ve arkadaki çift makineli onu SBD’den iyi silahlandırır, ama ağır bir uçaktır.',
        'In the game it is a dive bomber: it dives at about 70 degrees with its dive brakes open and releases at about 700 m. It is bigger and more powerful; the two 20 mm wing cannon and the twin rear guns arm it better than the SBD, but it is a heavy aircraft.',
      ),
    ],
  },
  {
    id: 'yak3',
    summary: t(
      'Savaşın en hafif ve en çevik avcılarından: alçakta Bf 109 ve Fw 190’ı geride bıraktı.',
      'One of the lightest and most agile fighters of the war: down low it outclassed the Bf 109 and Fw 190.',
    ),
    lead: t(
      'Yakovlev Yak-3, savaşın en hafif ve en çevik avcılarından biridir. Alçak ve orta irtifada Bf 109 G ve Fw 190’dan daha iyi dönüyor ve tırmanıyordu; Luftwaffe’nin pilotlarını belli bir irtifanın altında onunla dalaşa girmemeleri için uyardığı anlatılır. Özgür Fransız Normandie-Niemen alayı Doğu Cephesi’nde Yak-3 uçurdu.',
      'The Yakovlev Yak-3 was one of the lightest and most agile fighters of the war. At low and medium altitude it out-turned and out-climbed the Bf 109 G and the Fw 190; the Luftwaffe is said to have warned its pilots not to dogfight it below a certain altitude. The Free French Normandie-Niemen regiment flew Yak-3s on the Eastern Front.',
    ),
    facts: [
      { k: K.first, v: t('1943', '1943') },
      { k: K.service, v: t('1944 ortası', 'Mid-1944') },
      { k: K.designer, v: t('Aleksandr Yakovlev', 'Alexander Yakovlev') },
      { k: K.maker, v: t('Sovyet devlet uçak fabrikaları', 'Soviet state aircraft factories') },
      { k: K.built, v: t('Yaklaşık 4.800', 'About 4,800') },
      { k: K.engine, v: t('Klimov VK-105PF2, V12, yaklaşık 1.300 bg', 'Klimov VK-105PF2, V12, about 1,300 hp') },
      { k: K.speed, v: t('Yaklaşık 645 km/sa, 4.100 m’de', 'About 645 km/h at 4,100 m') },
      { k: K.guns, v: t('Pervane göbeğinden 1 × 20 mm ShVAK, motor kaputunda 2 × 12,7 mm UBS', '1 × 20 mm ShVAK through the propeller hub, 2 × 12.7 mm UBS above the engine') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,2 m / 8,5 m', '9.2 m / 8.5 m') },
    ],
    sections: [
      {
        h: t('Her gramdan kısarak', 'Saving every gram'),
        p: [
          t(
            'Yak-3, Yak-1’in daha kısa kanatlı, hafifletilmiş ve aerodinamik olarak temizlenmiş bir hâliydi: yağ soğutucusu kanat köklerine taşındı, gövde ve kanat sadeleştirildi. Sonuç, daha güçlü bir motoru olmamasına rağmen çok hafif, çabuk tırmanan ve dar dönen bir avcıydı. Bunun bedeli kısa menzil ve hafif silahlardı.',
            'The Yak-3 was a shorter-winged, lightened and aerodynamically cleaned-up development of the Yak-1: the oil cooler moved to the wing roots and the fuselage and wing were simplified. The result, without a more powerful engine, was a very light fighter that climbed quickly and turned tightly. The price was short range and light armament.',
          ),
        ],
      },
      {
        h: t('Doğu Cephesi’nde', 'On the Eastern Front'),
        p: [
          t(
            'Sovyet pilotları Yak-3’ü alçak ve orta irtifada, kara birliklerinin üzerinde savaşırken çok etkili buldu; Doğu Cephesi’ndeki hava muharebelerinin çoğu zaten bu irtifalarda geçiyordu. Normandie-Niemen alayının Fransız pilotları da Yak-3’ü seçti; savaştan sonra Sovyetler Birliği uçakları onlara hediye etti ve pilotlar Yak-3’lerle Fransa’ya döndü.',
            'Soviet pilots found the Yak-3 very effective at low and medium altitude, fighting over the ground forces, where most air combat on the Eastern Front took place anyway. The French pilots of the Normandie-Niemen regiment chose the Yak-3 too; after the war the Soviet Union gave them the aircraft, and the pilots flew their Yak-3s home to France.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dönüş avcısıdır: alçak ve orta irtifada çok hafif, çevik ve çabuk tırmanır; bu irtifalarda Bf 109 G ve Fw 190 ile dönüşte boy ölçüşür. Silahları hafif, menzili kısadır. Yüksekte gücü düşer ve karbüratörlü motoru eksi G’de bir an kesilir.',
        'In the game it is a turn fighter: very light, agile and quick to climb at low and medium altitude, where it out-turns the Bf 109 G and Fw 190. Its guns are light and its range short. It loses power high up, and its carburetted engine cuts out for a moment under negative g.',
      ),
    ],
  },
  {
    id: 'la7',
    summary: t(
      'Kozhedub’un uçağı: alçakta çok hızlı, yıldız motorlu Sovyet avcısı.',
      'Kozhedub’s aircraft: a radial-engined Soviet fighter, very fast at low level.',
    ),
    lead: t(
      'Lavochkin La-7, savaşın en iyi Sovyet avcılarından biridir. Güçlü yıldız motoru onu alçak ve orta irtifada çok hızlı ve çabuk tırmanır yaptı. Müttefiklerin en çok düşürme kaydeden pilotu Ivan Kozhedub savaşın son aylarında La-7 uçurdu ve onunla bir Me 262 jetini de düşürdü.',
      'The Lavochkin La-7 was one of the best Soviet fighters of the war. Its powerful radial engine made it very fast and a quick climber at low and medium altitude. Ivan Kozhedub, the highest-scoring Allied fighter pilot, flew the La-7 in the last months of the war and shot down an Me 262 jet with it.',
    ),
    facts: [
      { k: K.first, v: t('1944 başı', 'Early 1944') },
      { k: K.service, v: t('1944', '1944') },
      { k: K.designer, v: t('Semyon Lavochkin', 'Semyon Lavochkin') },
      { k: K.maker, v: t('Sovyet devlet uçak fabrikaları', 'Soviet state aircraft factories') },
      { k: K.built, v: t('Yaklaşık 5.750', 'About 5,750') },
      { k: K.engine, v: t('Shvetsov ASh-82FN, 14 silindirli çift sıralı yıldız, doğrudan yakıt püskürtmeli, yaklaşık 1.850 bg', 'Shvetsov ASh-82FN, 14-cylinder twin-row radial with direct fuel injection, about 1,850 hp') },
      { k: K.speed, v: t('Yaklaşık 660 km/sa, 6.000 m’de', 'About 660 km/h at 6,000 m') },
      { k: K.guns, v: t('Motor kaputunda 2 × 20 mm ShVAK (bazılarında 3 × 20 mm B-20)', '2 × 20 mm ShVAK above the engine (3 × 20 mm B-20 on some)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('9,8 m / 8,6 m', '9.8 m / 8.6 m') },
    ],
    sections: [
      {
        h: t('LaGG-3’ten La-7’ye', 'From the LaGG-3 to the La-7'),
        p: [
          t(
            'La-7’nin kökü, başarısız sayılan ahşap LaGG-3’e dayanır. Lavochkin bu gövdeye sıvı soğutmalı motor yerine güçlü bir yıldız motor takarak La-5’i yarattı; La-7 de La-5’in aerodinamik olarak temizlenmiş, hafifletilmiş ve daha iyi silahlanmış sürümüdür. Kanat kirişleri ahşaptan metale geçirildi.',
            'The La-7’s roots go back to the wooden LaGG-3, regarded as a failure. By fitting a powerful radial in place of the liquid-cooled engine, Lavochkin created the La-5; the La-7 was the La-5 cleaned up aerodynamically, lightened and better armed. The wing spars changed from wood to metal.',
          ),
        ],
      },
      {
        h: t('Asların uçağı', 'An aircraft of aces'),
        p: [
          t(
            'La-7 1944–45’te en iyi Sovyet avcı birliklerine verildi. Ivan Kozhedub, toplam 62 düşürmesinin son bölümünü La-7 ile yaptı; Şubat 1945’te bir Me 262’yi düşürdü. Savaştan sonra Çekoslovakya ve başka ülkeler de La-7 kullandı.',
            'The La-7 went to the best Soviet fighter units in 1944–45. Ivan Kozhedub made the last part of his 62 victories in the La-7 and shot down an Me 262 in February 1945. After the war Czechoslovakia and other countries also flew the La-7.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda enerji avcısıdır: alçakta ve orta irtifada çok hızlıdır, çabuk tırmanır ve kısa süreli acil güç kullanabilir. İki 20 mm topu motor kaputunda toplanmıştır. Yüksekte gücü düşer.',
        'In the game it is an energy fighter: very fast at low and medium altitude, a quick climber, with a short burst of emergency power. Its two 20 mm cannon are grouped above the engine. It loses power high up.',
      ),
    ],
  },
  {
    id: 'd4y3',
    summary: t(
      '“Kuyruklu yıldız”: avcı kadar hızlı, küçük ve temiz hatlı pike bombardıman uçağı.',
      'The “Comet”: a small, clean dive bomber as fast as a fighter.',
    ),
    lead: t(
      'Yokosuka D4Y Suisei (“kuyruklu yıldız”), Japon donanmasının D3A’nın yerine geçen gemi pike bombardıman uçağıydı; Müttefikler ona “Judy” kod adını verdi. Bombasını gövdesinin içinde taşıyan küçük ve çok temiz bir uçaktı; savaşın en hızlı pike bombardıman uçaklarından biri oldu. Ama zırhı ve depo koruması yoktu, hizmete girdiğinde de Japon uçak gemilerinin çoğu artık kaybedilmişti.',
      'The Yokosuka D4Y Suisei (“comet”) was the Japanese Navy’s carrier dive bomber that replaced the D3A; the Allies gave it the code name “Judy”. It was a small and very clean aircraft that carried its bomb inside the fuselage, and it became one of the fastest dive bombers of the war. But it had no armour and no tank protection, and by the time it entered service most of Japan’s carriers had already been lost.',
    ),
    facts: [
      { k: K.first, v: t('Aralık 1940 (prototip)', 'December 1940 (prototype)') },
      { k: K.service, v: t('1942 (keşif uçağı olarak); D4Y3 1944', '1942 (as a reconnaissance aircraft); the D4Y3 in 1944') },
      { k: K.designer, v: t('Masao Yamana (Yokosuka Donanma Hava Teknik Cephaneliği)', 'Masao Yamana (Yokosuka Naval Air Technical Arsenal)') },
      { k: K.maker, v: t('Aichi; ayrıca Hiro Donanma Cephaneliği', 'Aichi; also the Hiro Naval Arsenal') },
      { k: K.built, v: t('Yaklaşık 2.000 (bütün sürümler)', 'About 2,000 (all variants)') },
      { k: K.engine, v: t('Mitsubishi Kinsei 62, 14 silindirli çift sıralı yıldız, 1.560 bg', 'Mitsubishi Kinsei 62, 14-cylinder twin-row radial, 1,560 hp') },
      { k: K.speed, v: t('Yaklaşık 575 km/sa, 6.050 m’de', 'About 575 km/h at 6,050 m') },
      { k: K.guns, v: t('Motor kaputunda 2 × 7,7 mm Tip 97, arkada 1 × 13 mm Tip 2; gövde içinde 500 kg bomba', '2 × 7.7 mm Type 97 above the engine, 1 × 13 mm Type 2 in the rear cockpit; a 500 kg bomb inside the fuselage') },
      { k: K.crew, v: t('2 (pilot ve arka nişancı)', '2 (pilot and rear gunner)') },
      { k: K.size, v: t('11,50 m / 10,22 m', '11.50 m / 10.22 m') },
    ],
    sections: [
      {
        h: t('Küçük ve hızlı', 'Small and fast'),
        p: [
          t(
            'Donanma 1938’de D3A’nın yerine, avcılar kadar hızlı bir gemi pike bombardıman uçağı istedi. Yokosuka’daki ekip uçağı olabildiğince küçük tuttu: kanat o kadar kısaydı ki uçak gemisi asansörlerine katlanmadan sığıyordu. Bomba gövdenin içindeki bölmeye alındı, iniş takımı toplanır yapıldı. İlk sürümlerin motoru, Alman DB 601’in lisansla üretilen sıra motoru Aichi Atsuta’ydı.',
            'In 1938 the Navy asked for a carrier dive bomber as fast as the fighters to replace the D3A. The team at Yokosuka kept the aircraft as small as possible: the wing was so short that it fitted the carriers’ lifts without folding. The bomb went into a bay inside the fuselage and the undercarriage retracted. The first versions were powered by the Aichi Atsuta, a licence-built version of the German DB 601 inline engine.',
          ),
          t(
            'Prototip Aralık 1940’ta uçtu. Dalış denemelerinde kanat titreşimi görülünce uçak önce keşif uçağı olarak hizmete alındı; hızı sayesinde bu işte çok başarılı oldu. Kanadı güçlendirilen pike bombardıman sürümü 1943’te kabul edildi.',
            'The prototype flew in December 1940. When wing flutter appeared in diving trials, the aircraft was first put into service as a reconnaissance aircraft; its speed made it very successful in that role. The dive-bomber version, with a strengthened wing, was accepted in 1943.',
          ),
        ],
      },
      {
        h: t('Yıldız motorlu D4Y3', 'The radial-engined D4Y3'),
        p: [
          t(
            'Atsuta motoru cephede güvenilmez ve bakımı zor çıktı. 1944’te gelen D4Y3’te onun yerini Mitsubishi’nin Kinsei 62 yıldız motoru aldı: ince gövdenin önüne geniş bir kaporta oturtuldu, hız neredeyse aynı kaldı, güvenilirlik arttı.',
            'The Atsuta engine proved unreliable at the front and hard to maintain. In the D4Y3, which arrived in 1944, it was replaced by Mitsubishi’s Kinsei 62 radial: a wide cowling was fitted to the front of the slim fuselage, speed stayed almost the same and reliability improved.',
          ),
          t(
            'Suisei, Haziran 1944’teki Filipin Denizi Muharebesi’nde büyük sayılarla savaşa girdi ve ağır kayıp verdi. 24 Ekim 1944’te Leyte Körfezi açıklarında tek bir D4Y, bombasıyla hafif uçak gemisi USS Princeton’ı batırdı.',
            'The Suisei went into battle in large numbers at the Battle of the Philippine Sea in June 1944 and suffered heavy losses. On 24 October 1944, off Leyte Gulf, a single D4Y sank the light carrier USS Princeton with its bomb.',
          ),
        ],
      },
      {
        h: t('Son görevler', 'The last missions'),
        p: [
          t(
            'Uçak gemileri kaybedildikçe Suisei kara üslerinden uçtu. Bir sürümü gece avcısına çevrildi; tek kişilik D4Y4 ise kamikaze saldırıları için yapıldı. 15 Ağustos 1945’te, teslim bildirisinden sonra Koramiral Matome Ugaki son kamikaze uçuşuna bir D4Y ile çıktı.',
            'As the carriers were lost the Suisei flew from land bases. One version was converted into a night fighter, and the single-seat D4Y4 was built for kamikaze attacks. On 15 August 1945, after the surrender broadcast, Vice Admiral Matome Ugaki took off on the last kamikaze flight in a D4Y.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda pike bombardıman uçağıdır: hava frenleriyle yaklaşık 65 derece dalar ve bombasını yaklaşık 650 m’de bırakır. Gövde içindeki bölmede 500 kg’lık bir bomba, kanat altında iki 60 kg’lık bomba taşır. Pike bombardıman uçakları arasında çok hızlıdır ve iyi tırmanır. Kendini iki 7,7 mm makineli ve arka nişancının 13 mm tüfeğiyle savunur. Zırhı ve depo koruması yoktur: birkaç isabet yeter.',
        'In the game it is a dive bomber: with its dive brakes open it dives at about 65 degrees and releases at about 650 m. It carries a 500 kg bomb in the bay inside the fuselage and two 60 kg bombs under the wings. Among dive bombers it is very fast and climbs well. It defends itself with two 7.7 mm machine guns and the rear gunner’s 13 mm gun. It has no armour and no tank protection, so a few hits are enough.',
      ),
    ],
  },
  {
    id: 'ki84',
    summary: t(
      'Japon ordusunun savaştaki en iyi avcısı: hızlı, çevik ve iyi silahlı; onu yarı yolda bırakan motoru ve işçiliğiydi.',
      'The Japanese Army’s best fighter of the war: fast, agile and well armed; what let it down was its engine and workmanship.',
    ),
    lead: t(
      'Nakajima Ki-84 Hayate (“bora”), Japon İmparatorluk Ordusu’nun savaşın son yılında çok sayıda kullandığı avcıdır; Müttefikler ona “Frank” kod adını verdi. Hayabusa’nın çevikliğini hız, zırh ve top ile birleştiriyordu. İyi çalışan bir Hayate en iyi Amerikan avcılarıyla boy ölçüşebiliyordu; ama motoru ve üretim kalitesi çoğu zaman buna izin vermedi.',
      'The Nakajima Ki-84 Hayate (“gale”) was the fighter the Imperial Japanese Army used in large numbers in the last year of the war; the Allies gave it the code name “Frank”. It combined the Hayabusa’s agility with speed, armour and cannon. A Hayate in good order could match the best American fighters, but its engine and build quality often did not allow it.',
    ),
    facts: [
      { k: K.first, v: t('Nisan 1943 (prototip)', 'April 1943 (prototype)') },
      { k: K.service, v: t('1944', '1944') },
      { k: K.designer, v: t('Yasushi Koyama', 'Yasushi Koyama') },
      { k: K.maker, v: t('Nakajima', 'Nakajima') },
      { k: K.built, v: t('Yaklaşık 3.500', 'About 3,500') },
      { k: K.engine, v: t('Nakajima Ha-45 Homare, 18 silindirli çift sıralı yıldız, yaklaşık 1.900–1.990 bg', 'Nakajima Ha-45 Homare, 18-cylinder twin-row radial, about 1,900–1,990 hp') },
      { k: K.speed, v: t('Yaklaşık 631 km/sa, 6.120 m’de', 'About 631 km/h at 6,120 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm Ho-5 top, motor kaputunda 2 × 12,7 mm Ho-103 makineli (Ki-84-Ia)', '2 × 20 mm Ho-5 cannon in the wings, 2 × 12.7 mm Ho-103 machine guns above the engine (Ki-84-Ia)') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,24 m / 9,92 m', '11.24 m / 9.92 m') },
    ],
    sections: [
      {
        h: t('Hayabusa’nın yerine', 'Replacing the Hayabusa'),
        p: [
          t(
            'Ordu 1942’de Hayabusa’nın yerini alacak, ama onun eksiklerini taşımayacak bir avcı istedi: çevik kalacak, bunun yanında hızlı olacak, pilotunu zırhla, depolarını sızdırmaz kaplamayla koruyacak, top taşıyacaktı. Nakajima’da Yasushi Koyama’nın ekibi uçağı küçük çaplı ama çok güçlü 18 silindirli Homare motorunun çevresine kurdu; prototip Nisan 1943’te uçtu.',
            'In 1942 the Army asked for a fighter to replace the Hayabusa without its shortcomings: it was to stay agile but also be fast, protect its pilot with armour and its tanks with self-sealing lining, and carry cannon. At Nakajima, Yasushi Koyama’s team built the aircraft around the Homare, a compact but very powerful 18-cylinder engine; the prototype flew in April 1943.',
          ),
        ],
      },
      {
        h: t('Çin ve Filipinler', 'China and the Philippines'),
        p: [
          t(
            'Hayate 1944 yazında Çin’de savaşa girdi, yıl sonunda Filipinler’deki büyük hava muharebelerinin baş Japon avcısı oldu. Alçak ve orta irtifada hızı, tırmanışı ve dönüşüyle Amerikan pilotlarını şaşırttı. Savaştan sonra ele geçirilen bir uçak, yüksek oktanlı Amerikan yakıtıyla denendiğinde yaklaşık 687 km/sa hıza ulaştı.',
            'The Hayate went into action in China in the summer of 1944, and by the end of the year it was the main Japanese fighter in the great air battles over the Philippines. At low and medium altitude its speed, climb and turn surprised American pilots. A captured aircraft tested after the war on high-octane American fuel reached about 687 km/h.',
          ),
        ],
      },
      {
        h: t('Motor ve işçilik', 'Engine and workmanship'),
        p: [
          t(
            'Kâğıt üzerindeki bu başarım cephede çoğu zaman elde edilemedi. Homare hassas bir motordu; düşük oktanlı yakıt, kötüleşen malzeme ve deneyimsiz işçilikle gücünü veremiyor, sık arıza yapıyordu. İniş takımı bacakları da kötü ısıl işlem yüzünden kırılabiliyordu. Bombardıman altındaki fabrikalarda üretim kalitesi savaşın sonuna doğru daha da düştü.',
            'This paper performance was often not achieved at the front. The Homare was a delicate engine; on low-octane fuel, with worsening materials and inexperienced labour, it failed to deliver its power and broke down often. The undercarriage legs, poorly heat-treated, could also snap. In factories under bombing, build quality fell further towards the end of the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hem hızlı hem çevik bir enerji avcısıdır: iyi tırmanır, pilot zırhı ve sızdırmaz deposu vardır. Kanatta iki 20 mm top ve burunda iki 12,7 mm makineliyle Japon avcılarının en iyi silahlısıdır. Motoru deniz seviyesinde belgelenen kalkış gücünü vermez (cephedeki yakıt ve işçilik). Kanat altına iki atılabilir yakıt tankı alır.',
        'In the game it is an energy fighter that is both fast and agile: it climbs well and has pilot armour and self-sealing tanks. With two 20 mm cannon in the wings and two 12.7 mm machine guns in the nose it is the best armed of the Japanese fighters. Its engine does not give its documented take-off power at sea level (front-line fuel and workmanship). It carries two drop tanks under the wings.',
      ),
    ],
  },
  {
    id: 'n1k2',
    summary: t(
      'Donanmanın savaşın sonundaki en iyi avcısı: deniz uçağından türeyen Shiden’in alçak kanatlı, sadeleştirilmiş yeniden tasarımı.',
      'The Navy’s best fighter at the end of the war: a simplified, low-wing redesign of the Shiden, itself derived from a floatplane.',
    ),
    lead: t(
      'Kawanishi N1K2-J Shiden-Kai (“geliştirilmiş mor şimşek”), Japon İmparatorluk Donanması’nın kara üslerinden uçan önleme avcısıdır; Müttefikler ona “George” kod adını verdi. Ki-84 ile aynı Homare motorunu taşır, kanadında dört 20 mm top vardır. Kendiliğinden açılan muharebe flaplarıyla dönüşte de iyiydi; savaşın son aylarında Japonya üzerinde Amerikan avcılarıyla denk dövüşebilen az sayıdaki uçaktan biriydi.',
      'The Kawanishi N1K2-J Shiden-Kai (“violet lightning, modified”) was a land-based interceptor of the Imperial Japanese Navy; the Allies gave it the code name “George”. It used the same Homare engine as the Ki-84 and carried four 20 mm cannon in its wings. Its automatic combat flaps also made it good in a turn; in the last months of the war it was one of the few aircraft that could fight American fighters on equal terms over Japan.',
    ),
    facts: [
      { k: K.first, v: t('31 Aralık 1943', '31 December 1943') },
      { k: K.service, v: t('1945', '1945') },
      { k: K.designer, v: t('Shizuo Kikuhara', 'Shizuo Kikuhara') },
      { k: K.maker, v: t('Kawanishi', 'Kawanishi') },
      { k: K.built, v: t('Yaklaşık 420', 'About 420') },
      { k: K.engine, v: t('Nakajima NK9H Homare 21, 18 silindirli çift sıralı yıldız, kalkışta yaklaşık 1.990 bg', 'Nakajima NK9H Homare 21, 18-cylinder twin-row radial, about 1,990 hp for take-off') },
      { k: K.speed, v: t('Yaklaşık 594 km/sa, 5.600 m’de', 'About 594 km/h at 5,600 m') },
      { k: K.guns, v: t('Kanatlarda 4 × 20 mm Tip 99 Model 2 top; 2 × 250 kg bomba', '4 × 20 mm Type 99 Model 2 cannon in the wings; 2 × 250 kg bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,99 m / 9,35 m', '11.99 m / 9.35 m') },
    ],
    sections: [
      {
        h: t('Deniz uçağından kara avcısına', 'From floatplane to land fighter'),
        p: [
          t(
            'Kawanishi’nin N1K1 Kyōfū’su şamandıralı bir deniz avcısıydı. Şirket ondan kara üslü bir avcı, N1K1-J Shiden’i türetti; uçak hızlı ve güçlüydü ama orta kanadı yüzünden uzun, karmaşık ve sorunlu bir iniş takımı gerektiriyordu. N1K2-J’de kanat gövdenin altına indirildi: takım kısaldı ve sadeleşti, gövde uzadı, kuyruk yeniden çizildi, yapı daha az parçayla üretilebilir oldu. Yeni uçak 31 Aralık 1943’te uçtu.',
            'Kawanishi’s N1K1 Kyōfū was a floatplane fighter. The company derived a land-based fighter from it, the N1K1-J Shiden; the aircraft was fast and powerful, but its mid-mounted wing called for a long, complex and troublesome undercarriage. In the N1K2-J the wing was moved to the bottom of the fuselage: the undercarriage became shorter and simpler, the fuselage was lengthened, the tail was redrawn and the structure could be built with fewer parts. The new aircraft flew on 31 December 1943.',
          ),
        ],
      },
      {
        h: t('Muharebe flapları', 'Combat flaps'),
        p: [
          t(
            'Shiden ailesinin flapları dönüşte kendiliğinden açılıyordu: cıvalı bir düzenek uçağın yüküne ve hızına göre flapları ayarlıyor, pilot elle uğraşmadan kanadın taşıması artıyordu. Ağır ve güçlü bir avcı olmasına karşın N1K2-J bu sayede sıkı dönebiliyordu. Homare motoru ise Ki-84’te olduğu gibi düşük oktanlı yakıtla ve savaş sonunun işçiliğiyle sık arıza yaptı.',
            'The flaps of the Shiden family extended by themselves in a turn: a mercury-based device set the flaps according to the aircraft’s load and speed, so the wing gave more lift without any work from the pilot. Thanks to this the N1K2-J could turn tightly although it was a heavy and powerful fighter. The Homare engine, as in the Ki-84, broke down often on low-octane fuel and with late-war workmanship.',
          ),
        ],
      },
      {
        h: t('343. Hava Grubu', 'The 343rd Air Group'),
        p: [
          t(
            'Shiden-Kai’lerin en ünlüsü, 1945 başında Matsuyama’da deneyimli pilotlarla kurulan 343. Hava Grubu’nunkilerdi. Grup 19 Mart 1945’te Kure ve Matsuyama üzerinde Amerikan uçak gemisi uçaklarıyla büyük bir hava muharebesine girdi; iki tarafın kayıp iddiaları birbirini tutmaz. Üretim bombardıman ve malzeme kıtlığı yüzünden birkaç yüz uçakta kaldı. Bugün ABD’de üç, Japonya’da denizden çıkarılmış bir N1K2 sergileniyor.',
            'The best-known Shiden-Kais were those of the 343rd Air Group, formed at Matsuyama in early 1945 with experienced pilots. On 19 March 1945 the group fought a large air battle with American carrier aircraft over Kure and Matsuyama; the two sides’ loss claims do not agree. Because of bombing and shortages of materials, production stopped at a few hundred aircraft. Today three N1K2s are on display in the United States and one, recovered from the sea, in Japan.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hızlı ve iyi silahlı bir enerji avcısıdır: kanatta dört 20 mm top taşır, pilot zırhı ve sızdırmaz deposu vardır. Muharebe flapları yüksek azami taşıma katsayısıyla modellenir. Ki-84’ten ağır ve biraz yavaştır. Motoru Ki-84’tekiyle aynıdır ve deniz seviyesinde belgelenen kalkış gücünü vermez. Kanat altına iki 250 kg bomba ya da gövde altına atılabilir yakıt tankı alır.',
        'In the game it is a fast, well-armed energy fighter: it carries four 20 mm cannon in the wings and has pilot armour and self-sealing tanks. Its combat flaps are modelled as a high maximum lift coefficient. It is heavier and a little slower than the Ki-84. Its engine is the same as the Ki-84’s and does not give its documented take-off power at sea level. It carries two 250 kg bombs under the wings or a drop tank under the fuselage.',
      ),
    ],
  },
  {
    id: 'j2m3',
    summary: t(
      'Donanmanın bombardıman önleme avcısı: Sıfır’ın tasarımcısının büyük motorlu, hızlı tırmanan uçağı.',
      'The Navy’s bomber interceptor: a big-engined, fast-climbing fighter from the designer of the Zero.',
    ),
    lead: t(
      'Mitsubishi J2M Raiden (“gök gürültüsü”), Japon İmparatorluk Donanması’nın kara üslerinden uçan önleme avcısıdır; Müttefikler ona “Jack” kod adını verdi. Sıfır’ı tasarlayan Jiro Horikoshi’nin ekibi, uçak gemisi avcısının tersine hızı ve tırmanışı öne alan bir uçak çizdi: bombardıman uçaklarında kullanılan büyük Kasei motoru, kısa ve geniş bir gövde, küçük bir kanat. En çok yapılan J2M3 (Model 21) kanatlarında dört 20 mm top taşıyordu ve savaşın son yılında Japonya’yı B-29’lara karşı savundu.',
      'The Mitsubishi J2M Raiden (“thunderbolt”) was a land-based interceptor of the Imperial Japanese Navy; the Allies gave it the code name “Jack”. The team of Jiro Horikoshi, designer of the Zero, drew an aircraft that, unlike the carrier fighter, put speed and climb first: the large Kasei engine used in bombers, a short, wide fuselage and a small wing. The most-built J2M3 (Model 21) carried four 20 mm cannon in its wings and defended Japan against the B-29s in the last year of the war.',
    ),
    facts: [
      { k: K.first, v: t('20 Mart 1942 (J2M1 prototipi)', '20 March 1942 (J2M1 prototype)') },
      { k: K.service, v: t('Aralık 1943 (J2M2); J2M3 1944 başından', 'December 1943 (J2M2); J2M3 from early 1944') },
      { k: K.designer, v: t('Jiro Horikoshi (Mitsubishi)', 'Jiro Horikoshi (Mitsubishi)') },
      { k: K.maker, v: t('Mitsubishi (Nagoya); az sayıda Kōza’da', 'Mitsubishi (Nagoya); a few at Kōza') },
      { k: K.built, v: t('Bütün sürümlerden 621', '621 of all versions') },
      { k: K.engine, v: t('Mitsubishi Kasei 23a (MK4R-A), 14 silindirli çift sıralı yıldız, su-metanol püskürtmeli, kalkışta yaklaşık 1.800 bg', 'Mitsubishi Kasei 23a (MK4R-A), 14-cylinder twin-row radial with water-methanol injection, about 1,800 hp for take-off') },
      { k: K.speed, v: t('587 km/sa, 5.300 m’de', '587 km/h at 5,300 m') },
      { k: K.guns, v: t('Kanatlarda 2 × 20 mm Tip 99 Model 2 (içte) ve 2 × 20 mm Tip 99 Model 1 (dışta); 2 × 60 kg bomba', '2 × 20 mm Type 99 Model 2 (inboard) and 2 × 20 mm Type 99 Model 1 (outboard) in the wings; 2 × 60 kg bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,80 m / 9,70 m', '10.80 m / 9.70 m') },
    ],
    sections: [
      {
        h: t('Bombardıman avcısı', 'A bomber interceptor'),
        p: [
          t(
            'Donanma 1939’da üslerini ve tesislerini bombardıman uçaklarına karşı koruyacak yeni bir avcı istedi; asıl istek hızlı tırmanmak ve yüksek hız yapmaktı, dönüş ikinci plandaydı. Horikoshi’nin ekibi en güçlü hazır motor olan Kasei’yi seçti. Bu kalın motoru akıcı bir burnun içine sığdırmak için motor geriye alındı, pervaneye uzatma miliyle bağlandı, önüne de dar ağızdan hava çeken bir soğutma fanı kondu. J2M1 prototipi 20 Mart 1942’de uçtu.',
            'In 1939 the Navy asked for a new fighter to protect its bases and installations against bombers; what it wanted most was a fast climb and a high top speed, with turning in second place. Horikoshi’s team chose the most powerful engine at hand, the Kasei. To fit this bulky engine inside a streamlined nose, it was set back and connected to the propeller by an extension shaft, with a cooling fan in front drawing air through a narrow inlet. The J2M1 prototype flew on 20 March 1942.',
          ),
        ],
      },
      {
        h: t('Uzun bir gelişim', 'A long development'),
        p: [
          t(
            'Uçağın hizmete girmesi bir buçuk yıldan fazla sürdü. Motor soğutması ve ana iniş takımı sorun çıkardı; Kasei 23 ve dört palalı pervaneyle gelen J2M2’de ise uçak tehlikeli biçimde titredi. Bir deneme pilotu Haziran 1943’te bir deneme uçuşunda öldü; titreşimin kaynağı sonunda pervane palalarının yetersiz sertliği olarak bulundu. Pilotlar öne ve aşağıya görüşün kötülüğünden de yakınıyordu: J2M2’de kapak yükseltildi, burun kısaltıldı. J2M3’te gövdedeki makineliler kaldırıldı, kanattaki iki top dörde çıktı.',
            'It took more than a year and a half for the aircraft to enter service. The engine cooling and the main undercarriage caused trouble, and the J2M2, with the Kasei 23 and a four-bladed propeller, vibrated dangerously. A test pilot was killed on a test flight in June 1943; the source of the vibration was eventually traced to propeller blades that were not stiff enough. Pilots also complained of poor forward and downward view: in the J2M2 the canopy was raised and the nose shortened. In the J2M3 the fuselage machine guns were removed and the two wing cannon became four.',
          ),
        ],
      },
      {
        h: t('B-29’lara karşı', 'Against the B-29s'),
        p: [
          t(
            'İlk Raiden’ler Aralık 1943’te birliklere ulaştı; uçak Haziran 1944’te Filipin Denizi Muharebesi sırasında Guam ve Saipan’dan çarpışmaya girdi. Asıl görevi ise anayurdu B-29’lara karşı savunmaktı: Atsugi’deki 302., Iwakuni’deki 332. ve Ōmura’daki 352. Hava Grupları onunla uçtu. Turbo kompresörü olmadığı için çok yüksekte zorlanıyordu; Amerikalılar Mart 1945’te gece bombardımanına geçince etkisi daha da azaldı. Savaştan sonra Amerikalıların Amerikan yakıtıyla denediği bir J2M3 5.100 m’de 671 km/sa yaptı. Bugün ABD’de, Kaliforniya’daki Planes of Fame müzesinde bir J2M3 sergileniyor.',
            'The first Raidens reached units in December 1943, and the aircraft went into combat from Guam and Saipan during the Battle of the Philippine Sea in June 1944. Its main task, however, was defending the home islands against the B-29s: the 302nd Air Group at Atsugi, the 332nd at Iwakuni and the 352nd at Ōmura flew it. Without a turbocharger it struggled at very high altitude, and when the Americans switched to night bombing in March 1945 it became even less effective. After the war a J2M3 tested by the Americans on American fuel reached 671 km/h at 5,100 m. Today a J2M3 is on display at the Planes of Fame museum in California, USA.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda kanatlarında dört 20 mm top taşıyan bir önleme avcısıdır: içteki ikisi uzun namlulu Tip 99 Model 2, dıştaki ikisi Tip 99 Model 1. Çok hızlı tırmanır ve iyi dalar, ama kanat yüklemesi yüksek olduğu için Sıfır gibi dönemez; pilotları dalıp geçme saldırısı yapar. Kalın gövdesi yüzünden arkayı iyi göremez, arkadan gelen düşmanı geç fark eder. Kanat altına iki 60 kg bomba ya da gövde altına atılabilir yakıt tankı alır.',
        'In the game it is an interceptor with four 20 mm cannon in its wings: the inner two are long-barrelled Type 99 Model 2s, the outer two Type 99 Model 1s. It climbs very fast and dives well, but its high wing loading keeps it from turning like the Zero; its pilots make diving slashing attacks. Its fat fuselage gives a poor view to the rear, so it notices enemies behind it late. It carries two 60 kg bombs under the wings or a drop tank under the fuselage.',
      ),
    ],
  },
  {
    id: 'f6f5',
    summary: t(
      'Pasifik’te en çok düşürme yapan Amerikan uçağı: sağlam, güçlü, pilotunu koruyan.',
      'The American aircraft with the most kills in the Pacific: rugged, powerful and protective of its pilot.',
    ),
    lead: t(
      'Grumman F6F Hellcat, 1943’ten savaşın sonuna kadar ABD Donanması’nın ana uçak gemisi avcısıydı. Güçlü R-2800 motoru, büyük kanadı ve sağlam yapısıyla Japon Sıfır’ına karşı üstünlük kurdu. ABD Donanması ve Deniz Piyadeleri pilotları Hellcat ile 5.000’i aşkın düşürme kaydetti; bu, başka hiçbir Amerikan deniz uçağına nasip olmadı.',
      'The Grumman F6F Hellcat was the US Navy’s main carrier fighter from 1943 to the end of the war. With its powerful R-2800 engine, large wing and rugged structure, it gained the upper hand over the Japanese Zero. US Navy and Marine Corps pilots were credited with more than 5,000 kills in the Hellcat, more than any other American naval aircraft.',
    ),
    facts: [
      { k: K.first, v: t('26 Haziran 1942', '26 June 1942') },
      { k: K.service, v: t('1943; F6F-5 1944', '1943; the F6F-5 in 1944') },
      { k: K.maker, v: t('Grumman', 'Grumman') },
      { k: K.built, v: t('Yaklaşık 12.300', 'About 12,300') },
      { k: K.engine, v: t('Pratt & Whitney R-2800-10W Double Wasp, 18 silindirli çift sıralı yıldız, su enjeksiyonlu, yaklaşık 2.000 bg', 'Pratt & Whitney R-2800-10W Double Wasp, 18-cylinder twin-row radial with water injection, about 2,000 hp') },
      { k: K.speed, v: t('Yaklaşık 630 km/sa, 7.100 m’de', 'About 630 km/h at 7,100 m') },
      { k: K.guns, v: t('Kanatlarda 6 × 12,7 mm M2 Browning; bomba ve roket', '6 × .50 in M2 Browning in the wings; bombs and rockets') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('13,06 m / 10,24 m', '13.06 m / 10.24 m') },
    ],
    sections: [
      {
        h: t('Wildcat’in ağabeyi', 'Big brother to the Wildcat'),
        p: [
          t(
            'Hellcat, Grumman’ın F4F Wildcat’inin yerini almak üzere tasarlandı; daha büyük, çok daha güçlü motorlu ve daha geniş kanatlıydı. Pilot zırhı, sızdırmaz depoları ve sağlam yapısıyla, ateş altında dağılan Sıfır’ın tam tersiydi. İki yılda 12.000’i aşkın Hellcat üretildi.',
            'The Hellcat was designed to replace Grumman’s F4F Wildcat: bigger, with a much more powerful engine and a broader wing. With pilot armour, self-sealing tanks and a rugged structure, it was the opposite of the Zero, which came apart under fire. More than 12,000 Hellcats were built in two years.',
          ),
        ],
      },
      {
        h: t('“Marianalar hindi avı”', 'The “Marianas Turkey Shoot”'),
        p: [
          t(
            'Haziran 1944’teki Filipin Denizi Muharebesi’nde ABD uçak gemilerinden kalkan Hellcat’ler, saldırıya gelen Japon uçak gemisi uçaklarının çok büyük bölümünü düşürdü; pilotlar bu muharebeye “Büyük Marianalar hindi avı” dedi. Japon deniz havacılığı bu kayıptan sonra bir daha toparlanamadı.',
            'At the Battle of the Philippine Sea in June 1944, Hellcats from American carriers shot down a very large part of the attacking Japanese carrier aircraft; pilots called it the “Great Marianas Turkey Shoot”. Japanese naval aviation never recovered from the loss.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır hattaki bir dönüş avcısıdır: büyük kanadı sayesinde ağırlığına göre iyi döner, çok dayanıklıdır ve pilotunu korur. İki kademeli kompresörü yüksekte de güç verir. Altı 12,7 mm makinelisi vardır; bomba ve roket de taşıyabilir.',
        'In the game it is a turn fighter in the heavy line: its large wing lets it turn well for its weight, it is very tough and it protects its pilot. Its two-stage supercharger gives it power high up too. It has six .50 in guns and can also carry bombs and rockets.',
      ),
    ],
  },
  {
    id: 'a26b',
    summary: t(
      'Burnunda sekiz makineli taşıyan hızlı taarruz bombardıman uçağı; üç savaşta uçtu.',
      'A fast attack bomber with eight guns in its nose that flew in three wars.',
    ),
    lead: t(
      'Douglas A-26 Invader, iki motorlu, hızlı bir taarruz bombardıman uçağıdır. B sürümünün burnunda sekiz 12,7 mm makineli vardı ve uzaktan kumandalı taretlerle savunuluyordu. 1944’te savaşa girdi; savaştan sonra B-26 adıyla Kore’de ve Vietnam’da da savaştı.',
      'The Douglas A-26 Invader was a fast twin-engined attack bomber. The B version had eight .50 in guns in its nose and was defended by remotely controlled turrets. It entered the war in 1944, and afterwards, as the B-26, fought in Korea and Vietnam too.',
    ),
    facts: [
      { k: K.first, v: t('10 Temmuz 1942', '10 July 1942') },
      { k: K.service, v: t('1944', '1944') },
      { k: K.designer, v: t('Ed Heinemann, Robert Donovan ve Ted Smith (Douglas)', 'Ed Heinemann, Robert Donovan and Ted Smith (Douglas)') },
      { k: K.maker, v: t('Douglas Aircraft', 'Douglas Aircraft') },
      { k: K.built, v: t('Yaklaşık 2.500', 'About 2,500') },
      { k: K.engine, v: t('2 × Pratt & Whitney R-2800-79, 18 silindirli çift sıralı yıldız, her biri yaklaşık 2.000 bg', '2 × Pratt & Whitney R-2800-79, 18-cylinder twin-row radial, about 2,000 hp each') },
      { k: K.speed, v: t('Yaklaşık 570 km/sa', 'About 570 km/h') },
      { k: K.guns, v: t('Burunda 6–8 × 12,7 mm; uzaktan kumandalı sırt ve karın taretlerinde 2’şer × 12,7 mm; iç bölmede 1.800 kg’a kadar bomba', '6–8 × .50 in in the nose; 2 × .50 in each in remotely controlled dorsal and ventral turrets; up to 1,800 kg of bombs internally') },
      { k: K.crew, v: t('3', '3') },
      { k: K.size, v: t('21,34 m / 15,24 m', '21.34 m / 15.24 m') },
    ],
    sections: [
      {
        h: t('Hızlı ve ağır silahlı', 'Fast and heavily armed'),
        p: [
          t(
            'A-26, Douglas’ta SBD’yi de tasarlayan Ed Heinemann’ın ekibince, A-20 Havoc ve B-25 gibi uçakların yerini alacak bir taarruz bombardıman uçağı olarak tasarlandı. Laminer akış kanadı ve güçlü motorlarıyla zamanının çoğu avcısına yakın hızdaydı. Sırt ve karın taretleri gövdedeki bir nişancının periskopla yönettiği uzaktan kumandalı taretlerdi.',
            'The A-26 was designed by the team of Ed Heinemann, who also designed the SBD at Douglas, as an attack bomber to replace aircraft such as the A-20 Havoc and the B-25. With a laminar-flow wing and powerful engines it was nearly as fast as many fighters of its day. Its dorsal and ventral turrets were remotely controlled, aimed through a periscope by a gunner in the fuselage.',
          ),
        ],
      },
      {
        h: t('Üç savaş', 'Three wars'),
        p: [
          t(
            'A-26 1944 yazında Pasifik’te, sonbaharda Avrupa’da muharebeye girdi. 1948’de ABD Hava Kuvvetleri onu B-26 diye yeniden adlandırdı. Kore Savaşı’nda gece saldırılarında yoğun kullanıldı; Vietnam Savaşı’nda da gece taarruz uçağı olarak uçtu. Birçok ülkenin hava kuvvetlerinde 1970’lere kadar hizmet verdi.',
            'The A-26 went into combat in the Pacific in the summer of 1944 and in Europe that autumn. In 1948 the US Air Force redesignated it the B-26. It was used heavily for night attacks in the Korean War and flew as a night attack aircraft in the Vietnam War. It served with many air forces into the 1970s.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz hattındadır ve araştırma ağacının ikinci aşamasındadır. Burnundaki sekiz 12,7 mm makineli kara hedeflerine ve uçaklara çok ağır ateş açar; iç bölmesinde bomba, kanat altında roket taşır. Uzaktan kumandalı sırt ve karın taretleri onu savunur. Hızlıdır ama büyük bir hedeftir.',
        'In the game it sits in the attack line, in the second stage of the research tree. The eight .50 in guns in its nose pour very heavy fire on ground targets and aircraft; it carries bombs internally and rockets under the wings. Remotely controlled dorsal and ventral turrets defend it. It is fast but a large target.',
      ),
    ],
  },
  {
    id: 'ki67',
    summary: t(
      'Japon Ordusunun savaş sonundaki hızlı ağır bombardıman uçağı: çevik, zırhlı ve sızdırmaz depolu.',
      'The Japanese Army’s fast heavy bomber of the late war: agile, armoured and fitted with self-sealing tanks.',
    ),
    lead: t(
      'Mitsubishi Ki-67 Hiryū (“uçan ejderha”), Japon İmparatorluk Ordusu’nun Tip 4 ağır bombardıman uçağıdır; Müttefikler ona “Peggy” kod adını verdi. İki 1.900 bg’lik Ha-104 motoruyla kendinden önceki Japon bombardıman uçaklarından çok daha hızlıydı. Zırhı ve sızdırmaz depoları vardı, savunması da güçlüydü. Ekim 1944’te hizmete girdi; hem Ordu hem Donanma birlikleri onu bombardıman ve torpido uçağı olarak kullandı.',
      'The Mitsubishi Ki-67 Hiryū (“flying dragon”) was the Imperial Japanese Army’s Type 4 heavy bomber; the Allies gave it the code name “Peggy”. With two 1,900 hp Ha-104 engines it was much faster than the Japanese bombers before it. It had armour and self-sealing tanks, and strong defensive armament. It entered service in October 1944; both Army and Navy units used it as a bomber and as a torpedo bomber.',
    ),
    facts: [
      { k: K.first, v: t('27 Aralık 1942', '27 December 1942') },
      { k: K.service, v: t('Ekim 1944', 'October 1944') },
      { k: K.designer, v: t('Kyūnojō Ozawa’nın ekibi (Mitsubishi)', 'A team led by Kyūnojō Ozawa (Mitsubishi)') },
      { k: K.maker, v: t('Mitsubishi (Kawasaki de üretti)', 'Mitsubishi (also built by Kawasaki)') },
      { k: K.built, v: t('767 (kimi kaynaklara göre 698)', '767 (698 according to some sources)') },
      { k: K.engine, v: t('2 × Mitsubishi Ha-104, 18 silindirli çift sıralı yıldız, kalkışta her biri 1.900 bg', '2 × Mitsubishi Ha-104, 18-cylinder twin-row radial, 1,900 hp each for take-off') },
      { k: K.speed, v: t('537 km/sa, 6.090 m’de', '537 km/h at 6,090 m') },
      { k: K.guns, v: t('Sırt taretinde 20 mm Ho-5 top; burunda, yanlarda ve kuyrukta 12,7 mm Ho-103 makineliler; bölmede 800 kg bomba ya da gövde altında bir torpido', '20 mm Ho-5 cannon in the dorsal turret; 12.7 mm Ho-103 machine guns in the nose, at the sides and in the tail; 800 kg of bombs in the bay or one torpedo under the fuselage') },
      { k: K.crew, v: t('6–8', '6–8') },
      { k: K.size, v: t('22,5 m / 18,7 m', '22.5 m / 18.7 m') },
    ],
    sections: [
      {
        h: t('Hızlı bir ağır bombardıman uçağı', 'A fast heavy bomber'),
        p: [
          t(
            'Ordu, 1941’de Nakajima Ki-49’un yerine hızlı, iki motorlu bir ağır bombardıman uçağı istedi. Uçak, Mançurya–Sibirya sınırında Sovyetler Birliği’yle olası bir savaş için düşünülmüştü: iyi savunma silahları taşıyacak, ağır hasara dayanacaktı. Mitsubishi’de Kyūnojō Ozawa’nın ekibi tasarladı; ilk prototip 27 Aralık 1942’de uçtu. Ordu onu “ağır” bombardıman uçağı sayıyordu ama başlıca değerleri dönemin orta bombardıman uçaklarına denkti.',
            'In 1941 the Army asked for a fast, twin-engined heavy bomber to replace the Nakajima Ki-49. It was meant for a possible war with the Soviet Union on the Manchuria–Siberia border: it was to carry good defensive armament and survive heavy battle damage. A team led by Kyūnojō Ozawa designed it at Mitsubishi; the first prototype flew on 27 December 1942. The Army counted it as a “heavy” bomber, but its main figures matched those of contemporary medium bombers.',
          ),
        ],
      },
      {
        h: t('Çeviklik ve koruma', 'Agility and protection'),
        p: [
          t(
            'Pike bombardımanı yapabilmesi ve alçaktan kaçabilmesi için çok çevik olması istendi; dalışta 644 km/sa’e kadar dayanıyordu. Depoları sızdırmazdı ve mürettebatı zırhla korunuyordu. Bunlar önceki Japon bombardıman uçaklarının çoğunda yoktu: Ki-21 ve G4M birkaç isabetle tutuşabiliyordu.',
            'It was required to be highly manoeuvrable, so that it could dive-bomb and escape at low level; it could dive at up to 644 km/h. Its tanks were self-sealing and its crew was protected by armour. Most earlier Japanese bombers had neither: the Ki-21 and the G4M could catch fire after a few hits.',
          ),
        ],
      },
      {
        h: t('Savaşta', 'In combat'),
        p: [
          t(
            'Ki-67, ABD Üçüncü Filosu Formoza’ya ve Ryukyu Adaları’na saldırırken Ordu ve Donanma birlikleriyle ona karşı uçtu; gövdesinin altına bir torpido alabiliyordu. Ordudan Donanma’ya devredilen uçaklar torpido uçağı olarak kullanıldı. Ardından Okinawa’da, Çin’de, Fransız Hindiçini’sinde, Karafuto’da ve Saipan ile Tinian’daki B-29 üslerine karşı kullanıldı. Savaşın son aylarında özel saldırı (kamikaze) sürümleri yapıldı; burnunda 75 mm top taşıyan ağır avcı sürümü Ki-109 de az sayıda üretildi.',
            'The Ki-67 flew with Army and Navy units against the US Third Fleet during its strikes on Formosa and the Ryukyu Islands; it could carry a torpedo under the fuselage. Aircraft transferred from the Army to the Navy were used as torpedo bombers. It was then used at Okinawa, in China, in French Indochina, on Karafuto and against the B-29 airfields on Saipan and Tinian. In the last months of the war special-attack (kamikaze) versions were built, and a small number of the Ki-109, a heavy fighter version with a 75 mm gun in the nose, were produced.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yatay bombardıman uçağıdır: bölmesinde sekiz 100 kg’lık ya da iki 250 kg’lık bomba, ağır bomba araştırmasıyla tek bir 800 kg’lık bomba taşır. Bombardıman uçaklarının hızlılarındandır, iyi tırmanır ve boyuna göre çabuk yatar. Sırt taretindeki 20 mm top ile burundaki, iki yandaki ve kuyruktaki 12,7 mm makineliler onu savunur; zırhı ve sızdırmaz depoları onu G4M2’den çok daha dayanıklı kılar. Bomba yükü ise küçüktür.',
        'In the game it is a level bomber: its bay holds eight 100 kg or two 250 kg bombs, or a single 800 kg bomb once heavy bombs are researched. It is one of the faster bombers, climbs well and rolls quickly for its size. A 20 mm cannon in the dorsal turret and 12.7 mm machine guns in the nose, at both sides and in the tail defend it; its armour and self-sealing tanks make it much tougher than the G4M2. Its bomb load, however, is small.',
      ),
    ],
  },
  {
    id: 'ki102',
    summary: t(
      'Ordunun burnunda 57 mm top taşıyan çift motorlu saldırı uçağı; çoğu anayurt savunması için saklandı.',
      'The Army’s twin-engined attack aircraft with a 57 mm cannon in the nose; most were held back to defend the home islands.',
    ),
    lead: t(
      'Kawasaki Ki-102, Japon İmparatorluk Ordusu’nun iki motorlu, iki kişilik saldırı uçağıdır; Müttefikler ona “Randy” kod adını verdi. Ki-45 Toryū’nun geliştirilmiş hâli Ki-96’nın gövdesinden türetildi. En çok yapılan Otsu (Ki-102b) sürümünün burnunda 57 mm Ho-401 top, karnında iki 20 mm Ho-5 top vardı. Ordu bu uçakların çoğunu beklenen Müttefik çıkarmasına karşı anayurt savunması için yedekte tuttu; yalnız bir kısmı çarpışmaya girdi.',
      'The Kawasaki Ki-102 was a twin-engined, two-seat attack aircraft of the Imperial Japanese Army; the Allies gave it the code name “Randy”. It was derived from the airframe of the Ki-96, an improved Ki-45 Toryū. The most-built Otsu (Ki-102b) version carried a 57 mm Ho-401 cannon in the nose and two 20 mm Ho-5 cannon in the belly. The Army kept most of them in reserve to defend the home islands against the expected Allied invasion; only some saw combat.',
    ),
    facts: [
      { k: K.first, v: t('Mart 1944 (ilk prototip)', 'March 1944 (first prototype)') },
      { k: K.service, v: t('1944 (seri üretim Temmuz 1944’ten)', '1944 (series production from July 1944)') },
      { k: K.designer, v: t('Takeo Doi’nin ekibi (Kawasaki)', 'Takeo Doi’s team (Kawasaki)') },
      { k: K.maker, v: t('Kawasaki', 'Kawasaki') },
      { k: K.built, v: t('Otsu sürümünden ~207–215 (kaynağa göre); bütün sürümlerle ~238', 'About 207–215 of the Otsu version (depending on the source); about 238 of all versions') },
      { k: K.engine, v: t('2 × Mitsubishi Ha-112-II, 14 silindirli çift sıralı yıldız, kalkışta her biri 1.500 bg (kimi kaynakta 1.400)', '2 × Mitsubishi Ha-112-II, 14-cylinder twin-row radial, 1,500 hp each for take-off (1,400 in some sources)') },
      { k: K.speed, v: t('580 km/sa, 6.000 m’de', '580 km/h at 6,000 m') },
      { k: K.guns, v: t('Burunda 57 mm Ho-401 top (16 mermi), karında iki 20 mm Ho-5 top (200’er mermi), arkada 12,7 mm Ho-103 makineli (200 mermi); 2 × 250 kg ya da 4 × 50 kg bomba', '57 mm Ho-401 cannon in the nose (16 rounds), two 20 mm Ho-5 cannon in the belly (200 rounds each), a 12.7 mm Ho-103 machine gun in the rear (200 rounds); 2 × 250 kg or 4 × 50 kg bombs') },
      { k: K.crew, v: t('2', '2') },
      { k: K.size, v: t('15,57 m / 11,45 m', '15.57 m / 11.45 m') },
    ],
    sections: [
      {
        h: t('Ki-96’dan saldırı uçağına', 'From the Ki-96 to an attack aircraft'),
        p: [
          t(
            'Nisan 1943’te Ordu, Ki-45’in geliştirilmiş hâli Ki-96’yı yapmakta olan Kawasaki’den bu uçağa dayanan iki kişilik bir saldırı uçağı istedi. Takeo Doi’nin yönettiği tasarım temelde Ki-96’nın gövdesini iki kişilik yapıyor, motor nasellerini inceltiyordu. Otsu’nun tasarımı Ocak 1944’te bitti, ilk prototip Mart 1944’te tamamlandı ve seri üretim Temmuz 1944’te Akashi fabrikasında başladı.',
            'In April 1943 the Army asked Kawasaki, which was then building the Ki-96, an improved Ki-45, for a two-seat attack aircraft based on it. The design, led by Takeo Doi, essentially made the Ki-96 airframe a two-seater and slimmed its engine nacelles. The Otsu design was completed in January 1944, the first prototype was finished in March 1944 and series production began at the Akashi plant in July 1944.',
          ),
          t(
            'Haziran 1943’te Ordu aynı gövdeden bir yüksek irtifa avcısı da istedi. Bu Kō (Ki-102a) sürümü egzoz türbinli motorlar ve 57 mm top yerine 37 mm top aldı; 25–26 tanesi Otsu’dan dönüştürüldü. Ki-102a, denemeleri sırasında B-29 önlemelerine katıldı ama türbin arızaları kullanılmasını kısıtladı.',
            'In June 1943 the Army also asked for a high-altitude fighter from the same airframe. This Kō (Ki-102a) version received turbocharged engines and a 37 mm cannon in place of the 57 mm gun; 25–26 were converted from Otsu airframes. The Ki-102a took part in B-29 interceptions during its trials, but turbocharger faults limited its use.',
          ),
        ],
      },
      {
        h: t('Anayurt için saklanan uçak', 'Kept back for the home islands'),
        p: [
          t(
            'Ki-102b’lerin çoğu üst komutanlığın emriyle anayurtta beklenen son savaşa ayrıldı; yalnız bir kısmı çarpışmaya girdi, kimi kaynaklara göre Okinawa’da sınırlı görev yaptı. Uçağın çıkarma sırasında Ki-148 güdümlü füzesini taşıması da düşünülüyordu. 1945 yazında hava savunma avcısı olarak da kullanıldı.',
            'Most Ki-102bs were set aside on higher orders for the expected final battle for the home islands; only some saw combat, and according to some sources it saw limited duty at Okinawa. It was also intended to carry the Ki-148 guided missile against the invasion. In the summer of 1945 it was also used as an air-defence fighter.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda taarruz hattındadır, Ki-51’in ardından gelir. Burnundaki 57 mm top yavaş ateş eder ve az mermisi vardır ama tek isabeti ağır hasar verir; karnındaki iki 20 mm top ve kanat altındaki iki 250 kg ya da dört 50 kg bomba yer hedeflerine karşıdır. Arkadaki nişancı 12,7 mm makineliyle onu korur. Ki-45’ten hızlıdır ve iyi tırmanır, ama tek motorlu avcılarla dönüşe girmemelidir.',
        'In the game it is in the attack line, after the Ki-51. The 57 mm cannon in its nose fires slowly and carries few rounds, but a single hit does heavy damage; the two 20 mm cannon in the belly and two 250 kg or four 50 kg bombs under the wings are for ground targets. The rear gunner protects it with a 12.7 mm machine gun. It is faster than the Ki-45 and climbs well, but it should not turn with single-engined fighters.',
      ),
    ],
  },
  {
    id: 'ar234',
    summary: t(
      'Dünyanın ilk jet bombardıman ve keşif uçağı: savunma silahı yok, hızı yeter.',
      'The world’s first jet bomber and reconnaissance aircraft: no defensive guns, its speed was enough.',
    ),
    lead: t(
      'Arado Ar 234 Blitz, dünyanın ilk muharebede kullanılan jet bombardıman uçağıdır. Tek pilotluydu ve savunma silahı taşımazdı: pervaneli avcıların yetişemeyeceği hızına güvenirdi. Önce keşif uçağı olarak, Müttefiklerin Normandiya’daki yığınaklarını kimse engelleyemeden fotoğrafladı; savaşın sonunda Remagen köprüsüne saldırdı.',
      'The Arado Ar 234 Blitz was the world’s first jet bomber to see combat. It had a single pilot and carried no defensive guns, relying on a speed that piston-engined fighters could not match. First as a reconnaissance aircraft, it photographed the Allied build-up in Normandy unopposed; at the end of the war it attacked the bridge at Remagen.',
    ),
    facts: [
      { k: K.first, v: t('30 Temmuz 1943 (prototip; kalkış arabası ve iniş kızağıyla)', '30 July 1943 (prototype, with a take-off trolley and landing skid)') },
      { k: K.service, v: t('1944 yazı (keşif); bombardıman sürümü 1944 sonu', 'Summer 1944 (reconnaissance); bomber version late 1944') },
      { k: K.designer, v: t('Rüdiger Kosin’in Arado ekibi', 'Rüdiger Kosin’s Arado team') },
      { k: K.maker, v: t('Arado', 'Arado') },
      { k: K.built, v: t('Yaklaşık 210', 'About 210') },
      { k: K.engine, v: t('2 × Junkers Jumo 004B turbojet, her biri 8,8 kN', '2 × Junkers Jumo 004B turbojets, 8.8 kN each') },
      { k: K.speed, v: t('Yaklaşık 740 km/sa', 'About 740 km/h') },
      { k: K.guns, v: t('Savunma silahı yok; 1.500 kg’a kadar bomba', 'No defensive guns; up to 1,500 kg of bombs') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('14,41 m / 12,64 m', '14.41 m / 12.64 m') },
    ],
    sections: [
      {
        h: t('Arabayla kalkan uçak', 'An aircraft that took off from a trolley'),
        p: [
          t(
            'İlk Ar 234’lerin gövdesinde iniş takımına yer yoktu: uçak, kalkışta bırakılan tekerlekli bir arabadan havalanıyor ve gövdesinin altındaki kızakla iniyordu. Seri üretim B sürümü normal iniş takımı aldı. Pilot camlı burunda tek başına oturur; bombardımanda otomatik pilotu açıp nişangâha eğilirdi.',
            'The first Ar 234s had no room for an undercarriage in the fuselage: the aircraft took off from a wheeled trolley that was dropped on take-off and landed on a skid under its fuselage. The production B version got a normal undercarriage. The pilot sat alone in the glazed nose; when bombing he switched on the autopilot and leaned over the bombsight.',
          ),
        ],
      },
      {
        h: t('Görünmez keşif ve Remagen', 'Untouchable reconnaissance and Remagen'),
        p: [
          t(
            'Temmuz–Ağustos 1944’te Ar 234’ler Normandiya’daki Müttefik çıkarma bölgesini yüksekten ve hızla fotoğrafladı; aylardır bu bölgeyi göremeyen Alman komutanlığı ilk kez net keşif fotoğrafları aldı. Mart 1945’te Ar 234 bombardıman uçakları, Müttefiklerin Remagen’de sağlam ele geçirdiği Ren köprüsünü vurmaya çalıştı.',
            'In July and August 1944, Ar 234s photographed the Allied landing area in Normandy from high altitude at high speed, giving the German command, which had been unable to see the area for months, its first clear reconnaissance photographs. In March 1945, Ar 234 bombers tried to destroy the Rhine bridge the Allies had captured intact at Remagen.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda jet bombardıman uçağıdır: tek pilotludur ve savunma silahı yoktur; pervanelilerin yetişemeyeceği hızda ve yükseklikte kaçar. 1.500 kg’a kadar bomba taşır. Jumo 004’ler gaz koluna geç tepki verir; yavaşken savunmasızdır.',
        'In the game it is a jet bomber: it has a single pilot and no defensive guns, and escapes at a speed and altitude that piston aircraft cannot match. It carries up to 1,500 kg of bombs. The Jumo 004s respond slowly to the throttle, and it is vulnerable when slow.',
      ),
    ],
  },
  {
    id: 'fw190d9',
    summary: t(
      '“Dora”: Jumo 213 sıra motorlu, uzun burunlu Fw 190. Burnundaki halka radyatör onu yıldız motorlu gibi gösterir.',
      'The “Dora”: the long-nosed Fw 190 with the Jumo 213 inline engine. The annular radiator in its nose makes it look radial-engined.',
    ),
    lead: t(
      'Fw 190 A, BMW 801 motorunun kompresörü yüzünden 6–7 km’nin üstünde zayıf kalıyordu. Focke-Wulf bu sorunu motoru değiştirerek çözdü: D serisinde sıvı soğutmalı Junkers Jumo 213 kullanıldı. Motorun radyatörü burnun önünde halka biçiminde olduğundan uçak yine yıldız motorlu gibi görünüyordu, ama burnu belirgin biçimde uzamıştı. Asıl üretim sürümü D-9 1944 sonbaharında birliklere girdi.',
      'The Fw 190 A was weak above 6–7 km because of the BMW 801’s supercharger. Focke-Wulf solved the problem by changing the engine: the D series used the liquid-cooled Junkers Jumo 213. Because the engine’s radiator was an annular ring at the front of the nose, the aircraft still looked radial-engined, but its nose was clearly longer. The main production version, the D-9, reached the units in the autumn of 1944.',
    ),
    facts: [
      { k: K.service, v: t('Eylül 1944, III./JG 54', 'September 1944, III./JG 54') },
      { k: K.designer, v: t('Kurt Tank', 'Kurt Tank') },
      { k: K.maker, v: t('Focke-Wulf (ilk uçak Cottbus fabrikasında)', 'Focke-Wulf (the first aircraft at the Cottbus plant)') },
      { k: K.engine, v: t('Junkers Jumo 213 A-1, ters V12, kalkışta 1.750 PS; MW 50 enjeksiyonuyla 2.100 PS', 'Junkers Jumo 213 A-1, inverted V12, 1,750 PS for take-off; 2,100 PS with MW 50 injection') },
      { k: K.speed, v: t('Yaklaşık 685 km/sa, 6.600 m’de', 'About 685 km/h at 6,600 m') },
      { k: K.guns, v: t('Kanat köklerinde 2 × 20 mm MG 151/20, motorun üstünde 2 × 13 mm MG 131; gövde altında SC 500 bomba ya da 300 litrelik tank', '2 × 20 mm MG 151/20 in the wing roots, 2 × 13 mm MG 131 above the engine; an SC 500 bomb or a 300-litre tank under the fuselage') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('10,50 m / 10,20 m', '10.50 m / 10.20 m') },
    ],
    sections: [
      {
        h: t('Uzun burun', 'The long nose'),
        p: [
          t(
            'Jumo 213 aslında bombardıman uçakları için yapılmış bir motordu ve BMW 801’den uzundu. Burun öne uzayınca ağırlık merkezi kaydı; dengeyi korumak için arka gövdeye bir parça eklendi ve dikey kuyruk büyütüldü. Böylece uçak A serisinden bir metreyi aşkın uzun oldu. Kanat ve iniş takımı A serisiyle aynı kaldı; kanattaki dış toplar kaldırıldı, silahlar kanat köklerindeki iki MG 151/20 ile motorun üstündeki iki MG 131’e indi.',
            'The Jumo 213 had really been built for bombers and was longer than the BMW 801. With the nose moved forward the centre of gravity shifted; to restore the balance a section was added to the rear fuselage and the fin was enlarged. The aircraft ended up more than a metre longer than the A series. The wing and undercarriage stayed the same as on the A; the outer wing cannon were removed, leaving the two MG 151/20 in the wing roots and the two MG 131 above the engine.',
          ),
        ],
      },
      {
        h: t('MW 50', 'MW 50'),
        p: [
          t(
            'Motora su ve metanol karışımı püskürten MW 50 düzeneği kısa süreliğine gücü 1.750 PS’ten 2.100 PS’e çıkarıyordu. Ama ilk D-9’ların çoğunda yoktu: ekim sonunda III./JG 54’ün 68 uçağından yalnız birinde MW 50 takılıydı. Düzenek sonradan eklendi ve uçağın alçak ve orta irtifadaki üstünlüğünün kaynağı oldu.',
            'The MW 50 system, which sprayed a water and methanol mixture into the engine, raised the power for a short time from 1,750 PS to 2,100 PS. But most early D-9s lacked it: at the end of October only one of III./JG 54’s 68 aircraft had MW 50 fitted. The system was added later and became the source of the aircraft’s advantage at low and medium altitude.',
          ),
        ],
      },
      {
        h: t('Jet üslerinin bekçisi', 'Guarding the jet bases'),
        p: [
          t(
            'Me 262 jet avcıları kalkış ve inişte yavaş ve savunmasızdı; Müttefik avcıları onları üslerinin üstünde bekliyordu. Nisan 1945’te Adolf Galland’ın isteğiyle JV 44’e bağlı bir koruma filosu kuruldu. Uzun burunlu Fw 190 D’lerle uçan bu filo jetlerden önce kalkıyor, ikişerli kollar hâlinde üssün üstünde dönüyor ve jetlerin kalkışını ve inişini koruyordu.',
            'Me 262 jet fighters were slow and vulnerable during take-off and landing, and Allied fighters waited for them over their bases. In April 1945, at Adolf Galland’s request, a protection squadron was formed within JV 44. Flying long-nosed Fw 190 Ds, it took off before the jets, circled the airfield in pairs and covered the jets as they took off and landed.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda bir enerji avcısıdır. MW 50 acil gücüyle alçak ve orta irtifada A-5’ten belirgin biçimde hızlıdır ve daha iyi tırmanır; yüksekte gücü A-5 kadar çabuk düşmez. A-5’in dört topu yerine iki 20 mm top ve iki 13 mm makineli taşır. Gövde altına bir bomba ya da atılabilir tank alır.',
        'In the game it is an energy fighter. With MW 50 emergency power it is clearly faster than the A-5 at low and medium altitude and climbs better; high up its power does not fall off as quickly as the A-5’s. Instead of the A-5’s four cannon it carries two 20 mm cannon and two 13 mm machine guns. It takes one bomb or a drop tank under the fuselage.',
      ),
    ],
  },
  {
    id: 'tu2',
    summary: t(
      'Tupolev’in hızlı orta bombardıman uçağı: bir hapishane tasarım bürosunda doğdu, savaşın son yıllarında Sovyet bombardıman birliklerinin en iyi uçaklarından biri oldu.',
      'Tupolev’s fast medium bomber: born in a prison design bureau, it became one of the best aircraft of the Soviet bomber units in the last years of the war.',
    ),
    lead: t(
      'Tu-2, Andrey Tupolev’in ekibinin tutukluyken tasarladığı çift motorlu bir bombardıman uçağıdır. Hızlıydı, sağlamdı ve Pe-2’den daha ağır bomba taşırdı: navigatör camlı burunda nişan alır, kabinin arkasında geriye bakan UBT’yi kullanırdı. İlk uçaklar 1942’de cepheye çıktı; ASh-82FN motorlu ve üretimi kolaylaştırılmış Tu-2S 1944’ten sonra çok sayıda kullanıldı. Savaştan sonra da yıllarca hizmette kaldı.',
      'The Tu-2 is a twin-engined bomber that Andrei Tupolev’s team designed while under arrest. It was fast and sturdy and carried heavier bombs than the Pe-2: the navigator aimed from the glazed nose and manned the rearward-facing UBT at the back of the cabin. The first aircraft reached the front in 1942; the Tu-2S, with ASh-82FN engines and simplified for production, was used in large numbers from 1944. It stayed in service for years after the war.',
    ),
    facts: [
      { k: K.first, v: t('29 Ocak 1941 (“103” prototipi)', '29 January 1941 (“103” prototype)') },
      { k: K.service, v: t('1942; Tu-2S 1944', '1942; Tu-2S in 1944') },
      { k: K.designer, v: t('Andrey Tupolev', 'Andrei Tupolev') },
      { k: K.built, v: t('2.000’i aşkın', 'More than 2,000') },
      { k: K.engine, v: t('2 × Shvetsov ASh-82FN, 14 silindirli çift sıra yıldız motor', '2 × Shvetsov ASh-82FN, 14-cylinder twin-row radial') },
      { k: K.speed, v: t('Yaklaşık 547 km/sa, 5.400 m’de', 'About 547 km/h at 5,400 m') },
      { k: K.guns, v: t('Kanat köklerinde 2 × 20 mm ShVAK; navigatör, telsizci ve karın nişancısında birer 12,7 mm UBT; 3.000 kg’a kadar bomba (bölmede 1.500 kg)', '2 × 20 mm ShVAK in the wing roots; a 12.7 mm UBT each for the navigator, the radio operator and the ventral gunner; up to 3,000 kg of bombs (1,500 kg in the bay)') },
      { k: K.crew, v: t('4', '4') },
      { k: K.size, v: t('13,8 m / 18,86 m', '13.8 m / 18.86 m') },
    ],
    sections: [
      {
        h: t('Hapishanede tasarlanan bombardıman', 'A bomber designed in prison'),
        p: [
          t(
            'Tupolev 1937’de tutuklandı ve NKVD’nin yönettiği, mahkûm mühendislerin çalıştığı bir tasarım bürosuna (TsKB-29) kondu. Ekibi orada “103” adıyla hızlı, çift motorlu, pike bombardımanına da uygun bir bombardıman uçağı tasarladı. İlk prototipler AM-37 sıra motorlarıyla uçtu; bu motorun üretimi durdurulunca seri uçaklara ASh-82 yıldız motorları takıldı. Tupolev 1941’de serbest bırakıldı.',
            'Tupolev was arrested in 1937 and put into a design bureau run by the NKVD in which imprisoned engineers worked (TsKB-29). There his team designed the “103”, a fast twin-engined bomber that was also suited to dive bombing. The first prototypes flew with AM-37 inline engines; when production of that engine was stopped, production aircraft were fitted with ASh-82 radials. Tupolev was released in 1941.',
          ),
          t(
            'Seri üretim 1942’de başladı, ama aynı yıl fabrika avcı uçağı yapmak için bu işi bıraktı. Cepheden gelen olumlu raporlar üzerine üretim 1943’te yeniden açıldı. Tu-2S’te daha güçlü ASh-82FN motorları vardı ve yapı, savaş yıllarının fabrikalarına göre kolaylaştırılmıştı.',
            'Production began in 1942, but the same year the factory dropped the work to build fighters. After favourable reports from the front, production was restarted in 1943. The Tu-2S had the more powerful ASh-82FN engines, and its structure was simplified for the wartime factories.',
          ),
        ],
      },
      {
        h: t('Basamaklı kabin ve uzun naseller', 'Stepped cabin and long nacelles'),
        p: [
          t(
            'Pilot ve navigatör uzun bir kabini paylaşırdı: pilot önde oturur, arkasındaki navigatör geriye bakar ve kabinin arkasından çıkan UBT ile üst yarım küreyi korurdu; bomba atarken sık çerçeveli camlı buruna geçerdi. Kanadın arkasında telsizcinin sırttaki camlı kapağı, karında da basamaklı nişancı yeri vardı; ikisi de arkaya bakan birer UBT taşırdı. İleri ateş eden iki ShVAK topu kanat köklerindeydi.',
            'The pilot and navigator shared a long cabin: the pilot sat in front, and the navigator, seated behind, faced aft and covered the upper hemisphere with the UBT at the back of the cabin; for bombing the navigator moved into the densely framed glazed nose. Behind the wing were the radio operator’s glazed dorsal hatch and the stepped ventral gunner’s position, each with a rearward-facing UBT. Two forward-firing ShVAK cannon sat in the wing roots.',
          ),
          t(
            'Yıldız motorlar uzun nasellerdeydi: nasel kanadın üstünde kamburlaşır, firar kenarının arkasına uzanırdı; ana takım geriye, bu naselin içine toplanırdı. Yatay kuyruğun dihedralli uçlarında oval iki dikey kuyruk vardı.',
            'The radials sat in long nacelles: each nacelle formed a hump over the wing and extended beyond the trailing edge, and the main gear retracted rearward into it. Two oval fins stood at the ends of the tailplane, which had dihedral.',
          ),
        ],
      },
      {
        h: t('Savaştan sonra', 'After the war'),
        p: [
          t(
            'Tu-2 savaştan sonra da Sovyet bombardıman birliklerinde kaldı; jet bombardıman uçakları gelene dek kullanıldı. Doğu Avrupa ülkelerine ve Çin’e de verildi; Çin’in Tu-2’leri Kore Savaşı’nda kullanıldı.',
            'The Tu-2 remained with Soviet bomber units after the war and was used until jet bombers arrived. It was also supplied to Eastern European countries and to China; Chinese Tu-2s were used in the Korean War.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hızlı bir yatay bombardıman uçağıdır: Pe-8’den daha az bomba taşır ama çok daha hızlı tırmanır ve kaçar. Bölmesinde dokuz FAB-100, dört FAB-250 ya da üç FAB-500 taşır; orta kanadın altındaki iki askıya FAB-500, ağır bomba askısı araştırılınca FAB-1000 takılır. Kanat köklerinde ileri ateş eden iki 20 mm ShVAK, navigatörün, telsizcinin ve karın nişancısının elinde birer 12,7 mm UBT vardır.',
        'In the game it is a fast level bomber: it carries fewer bombs than the Pe-8 but climbs and gets away much faster. Its bay takes nine FAB-100s, four FAB-250s or three FAB-500s; the two racks under the centre section take FAB-500s, or FAB-1000s once the heavy bomb rack is researched. It has two forward-firing 20 mm ShVAK cannon in the wing roots and a 12.7 mm UBT each for the navigator, the radio operator and the ventral gunner.',
      ),
    ],
  },
  {
    id: 'spitfire14',
    summary: t(
      'Griffon motorlu Spitfire: iki kademeli kompresörü ve beş palalı pervanesiyle döneminin en hızlı tırmanan avcılarından.',
      'The Griffon-engined Spitfire: with its two-stage supercharger and five-blade propeller, one of the fastest-climbing fighters of its day.',
    ),
    lead: t(
      'Rolls-Royce Griffon, Merlin’den büyük ve güçlü bir V12 motordu; donanmanın alçak irtifada güçlü bir motor isteğiyle doğmuştu. İlk Griffon’lu Spitfire, Mk XII, tek kademeli kompresörü yüzünden yüksekte zayıftı. Rolls-Royce iki kademeli kompresörlü Griffon 61 serisini geliştirince Supermarine altı Mk VIII gövdesine bu motorun biraz değiştirilmiş sürümü Griffon 65’i taktı; Jeffrey Quill ilkini 20 Ocak 1943’te uçurdu. Sonuç Mk XIV oldu: Mk IX’tan belirgin biçimde hızlı, çok daha iyi tırmanan bir avcı. Aralık 1943’te 610. Filo’da hizmete girdi.',
      'The Rolls-Royce Griffon was a bigger and more powerful V12 than the Merlin, born of the Navy’s wish for an engine with plenty of power at low altitude. The first Griffon Spitfire, the Mk XII, was weak high up because of its single-stage supercharger. When Rolls-Royce developed the two-stage Griffon 61 series, Supermarine fitted six Mk VIII airframes with a slightly modified version, the Griffon 65; Jeffrey Quill flew the first on 20 January 1943. The result was the Mk XIV: clearly faster than the Mk IX and a far better climber. It entered service with No. 610 Squadron in December 1943.',
    ),
    facts: [
      { k: K.first, v: t('20 Ocak 1943 (Mk VIII’den dönüştürülen JF316, pilot Jeffrey Quill)', '20 January 1943 (JF316, converted from a Mk VIII, flown by Jeffrey Quill)') },
      { k: K.service, v: t('Aralık 1943, 610. Filo', 'December 1943, No. 610 Squadron') },
      { k: K.maker, v: t('Supermarine', 'Supermarine') },
      { k: K.built, v: t('957 (430’dan fazlası keşif kameralı FR Mk XIV)', '957 (over 430 of them camera-equipped FR Mk XIVs)') },
      { k: K.engine, v: t('Rolls-Royce Griffon 65, 12 silindirli V, iki kademeli kompresör, 2.050 bg; beş palalı Rotol pervane (3,18 m)', 'Rolls-Royce Griffon 65, V-12 with a two-stage supercharger, 2,050 hp; five-blade Rotol propeller (3.18 m)') },
      { k: K.speed, v: t('8.990 m’de 710 km/sa; 1.680 m’de 629 km/sa', '710 km/h at 8,990 m; 629 km/h at 1,680 m') },
      { k: K.guns, v: t('F Mk XIV: 2 × 20 mm Hispano Mk II (120’şer mermi) ve 4 × 7,7 mm Browning (350’şer); sonrakilerde 7,7 mm’ler yerine 2 × 12,7 mm; gövde altında 500 lb bomba ya da yakıt tankı', 'F Mk XIV: 2 × 20 mm Hispano Mk II (120 rounds each) and 4 × 7.7 mm Browning (350 each); later aircraft had 2 × 12.7 mm instead of the 7.7 mm guns; a 500 lb bomb or a drop tank under the fuselage') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('11,23 m / 9,96 m', '11.23 m / 9.96 m') },
    ],
    sections: [
      {
        h: t('Büyük motora büyük kuyruk', 'A big engine needs a big tail'),
        p: [
          t(
            'Griffon 65, Mk XII’deki Griffon’dan uzundu ve 25 cm daha öne yerleştirildi. Pervane beş palalı, 3,18 m çaplı bir Rotol’du; egzozlar balık kuyruğu biçimli değil yuvarlak kesitliydi. Daha çok ısınan motor için kanat altındaki radyatörler büyüdü, kaportaları derinleşti. Motorun ağırlığını dengelemek için telsiz arka gövdeye taşındı; yeni VHF telsizi sayesinde anten direği kalktı, yerine sırtta daha geride kırbaç anten geldi.',
            'The Griffon 65 was longer than the Griffon of the Mk XII and was mounted 25 cm further forward. The propeller was a five-blade Rotol 3.18 m across, and the exhaust stubs were of round section instead of the earlier fishtail shape. The radiators under the wings grew larger and their housings deeper to cool the hotter engine. To balance the engine’s weight the radio was moved back into the rear fuselage; thanks to the new VHF set the aerial mast was removed and replaced by a whip aerial further aft on the spine.',
          ),
          t(
            'Quill’e göre Mk VIII’in kuyruğuyla uçan ilk dönüşümler aşırı güçlüydü, uçuş nitelikleri hizmete uygun değildi. Uzun burun ve büyük pervanenin hava akımı yön kararlılığını bozuyordu. Bu yüzden 0,69 m² daha geniş, daha yüksek bir dikey kuyruk ve çok daha büyük bir dümen çizildi. Yine de Griffon’un gücü kalkışta uçağı yana çekiyordu; Mk V’lerden gelen pilotların bir kısmı onu uçurması zor, azgın bir canavar olarak anlattı.',
            'According to Quill, the first conversions, which flew with the Mk VIII’s tail, were over-powered and their handling was unacceptable for service. The long nose and the slipstream of the big propeller spoiled directional stability, so a taller fin 0.69 m² larger and a much bigger rudder were drawn up. Even so, the Griffon’s power pulled the aircraft sideways on take-off, and some pilots coming from Mk Vs described it as a hairy beast to fly.',
          ),
        ],
      },
      {
        h: t('V-1 avından 2. Taktik Hava Kuvvetleri’ne', 'From V-1 hunting to the 2nd Tactical Air Force'),
        p: [
          t(
            'Mk XIV’ün ilk sınavı V-1 uçan bombalarını avlamak oldu ve bu işte en başarılı Spitfire oldu. 1944 ortasında 150 oktan yakıt gelince motor basıncı +25 lb’ye çıkarıldı; alçak irtifada hız yaklaşık 48 km/sa artarak 600 m’de 644 km/sa’e ulaştı. Aralık 1944’te 2. Taktik Hava Kuvvetleri’nin kuzey Avrupa’daki asıl yüksek irtifa hava üstünlüğü avcısıydı, altı filo bu uçağı kullanıyordu.',
            'The Mk XIV’s first test was hunting V-1 flying bombs, and it was the most successful Spitfire mark in that role. When 150-octane fuel arrived in mid-1944 the boost was raised to +25 lb, adding about 48 km/h at low level to reach 644 km/h at 600 m. By December 1944 it was the 2nd Tactical Air Force’s main high-altitude air superiority fighter in northern Europe, flown by six squadrons.',
          ),
          t(
            'Uçağın asıl üstünlüğü tırmanışıydı: kanat komutanı Peter Brothers, yukarıdan daldıklarını sanan düşman pilotlarının, tam gazla neredeyse dikine kendilerine doğru tırmanan bir Mk XIV görünce şaşkına döndüğünü anlattı. Zayıf yanı menzildi; Griffon, Merlin’den çok daha fazla yakıt yakıyordu. 1944 sonundan itibaren arka gövdeye ek bir depo kondu.',
            'Its real advantage was the climb: wing leader Peter Brothers recalled enemy pilots who thought they had bounced a Mk XIV from above being astonished to see it climbing almost vertically at them with the throttle wide open. Its weak point was range, since the Griffon burned much more fuel than the Merlin; from late 1944 an extra tank was fitted in the rear fuselage.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yüksekte de güçlü bir dönüş avcısıdır: 9.000 m yakınında 710 km/sa’e ulaşır ve IX’tan çok daha hızlı tırmanır; fazla gücü sayesinde sürekli dönüşte de IX’tan iyidir. Kanatlarında iki 20 mm top ve dört 7,7 mm makineli vardır; gövde altına 500 lb bomba ya da yakıt tankı, kanat altına iki 250 lb bomba takılabilir.',
        'In the game it is a turn fighter that stays strong high up: it reaches 710 km/h near 9,000 m and climbs far faster than the IX; with power to spare it also out-turns the IX in a sustained turn. Its wings carry two 20 mm cannon and four 7.7 mm machine guns; a 500 lb bomb or a drop tank fits under the fuselage and two 250 lb bombs under the wings.',
      ),
    ],
  },
  {
    id: 'tempest5',
    summary: t(
      'Typhoon’un ince kanatlı ardılı: alçak ve orta irtifada dönemin en hızlı pervaneli avcılarından, V-1 uçan bombalarına karşı da en başarılı avcılardan biri.',
      'The Typhoon’s thin-winged successor: one of the fastest piston-engined fighters of its day at low and medium altitude, and one of the most successful fighters against the V-1 flying bomb.',
    ),
    lead: t(
      'Hawker Typhoon güçlü bir avcıydı ama performansı yüksek irtifada beklenmedik biçimde düşüyordu. Sydney Camm’in ekibi ona daha ince, laminer akışlı bir kanat çizdi; yeni uçak başta Typhoon II adını taşıdı, sonra Tempest oldu. Farklı motorlu sürümler tasarlandı, ama Sabre IV motorunun bitmeyen sorunları yüzünden Mk I’den yalnız bir uçak yapıldı; Hawker, Typhoon’un Sabre II motorunu kullanan Mk V’i üretime aldı. Mk V prototipi HM595’i Philip Lucas 2 Eylül 1942’de uçurdu; Nisan 1944’te 3. Filo tamamen Tempest V’e geçmişti.',
      'The Hawker Typhoon was a powerful fighter, but its performance fell away unexpectedly at high altitude. Sydney Camm’s team drew it a thinner, laminar-flow wing; the new aircraft was first called the Typhoon II and later became the Tempest. Versions with different engines were designed, but because of continual problems with the Sabre IV only one Mk I was built, and Hawker put the Mk V, with the Typhoon’s Sabre II engine, into production instead. Philip Lucas flew the Mk V prototype, HM595, on 2 September 1942; by April 1944 No. 3 Squadron was fully equipped with the Tempest V.',
    ),
    facts: [
      { k: K.first, v: t('2 Eylül 1942 (Mk V prototipi HM595, pilot Philip Lucas)', '2 September 1942 (Mk V prototype HM595, flown by Philip Lucas)') },
      { k: K.service, v: t('Nisan 1944, 3. Filo (ilk tam donanımlı filo)', 'April 1944, No. 3 Squadron (the first fully equipped squadron)') },
      { k: K.maker, v: t('Hawker', 'Hawker') },
      { k: K.built, v: t('801 (uzun namlulu toplu ilk 100’üne “Seri 1” denir)', '801 (the first 100, with long-barrelled cannon, are known as “Series 1”)') },
      { k: K.engine, v: t('Napier Sabre IIB, 24 silindirli H, kovan supaplı; deniz seviyesinde 2.420 bg (5 dk); dört palalı de Havilland pervane (4,3 m)', 'Napier Sabre IIB, sleeve-valve H-24; 2,420 hp at sea level (5 min); four-blade de Havilland propeller (4.3 m)') },
      { k: K.speed, v: t('5.180 m’de 700 km/sa; deniz seviyesinde 628 km/sa', '700 km/h at 5,180 m; 628 km/h at sea level') },
      { k: K.guns, v: t('4 × 20 mm Hispano, top başına 200 mermi (Seri 1’de namlusu kanattan taşan Mk II, sonrakilerde kanadın içinde kalan kısa namlulu Mk V); kanat altında iki 500 ya da 1.000 lb bomba ya da iki yakıt tankı', '4 × 20 mm Hispano, 200 rounds per gun (on Series 1 the Mk II, whose barrels projected ahead of the wing; later the short-barrelled Mk V inside the wing); two 500 or 1,000 lb bombs or two drop tanks under the wings') },
      { k: K.crew, v: t('1', '1') },
      { k: K.size, v: t('12,50 m / 10,26 m', '12.50 m / 10.26 m') },
    ],
    sections: [
      {
        h: t('İnce kanat, uzun burun', 'A thin wing and a longer nose'),
        p: [
          t(
            'Typhoon’un kanadı kökte %19,5, uçta %12 kalınlığındaydı; Tempest’inki kökte %14,5, uçta %10’du ve en kalın yeri veterin %37,5’ine kaydırıldı (Typhoon’da %30). Planı neredeyse eliptikti; açıklık ilk çizimdeki 43 ft’ten (13,1 m) 41 ft’e (12,5 m) kırpıldı. İnce kanatta Typhoon’un depolarına yer kalmadı: motorla kokpit arasına 53 cm’lik yeni bir bölme açılıp 345 litrelik bir depo kondu; kanattaki iki küçük depo ve son uçaklarda sol kanat kökündeki bir depoyla iç yakıt yaklaşık 736 litreye çıktı.',
            'The Typhoon’s wing was 19.5 per cent thick at the root and 12 per cent at the tip; the Tempest’s was 14.5 per cent at the root and 10 per cent at the tip, with the thickest point moved back to 37.5 per cent of the chord (30 per cent on the Typhoon). The planform was nearly elliptical, and the span was clipped from the first design’s 43 ft (13.1 m) to 41 ft (12.5 m). The thin wing had no room for the Typhoon’s tanks: a new 53 cm bay was opened between the engine and the cockpit for a 345-litre tank, and with two small tanks in the wing and, on late aircraft, one in the port wing root, internal fuel came to about 736 litres.',
          ),
          t(
            'Uzayan burun yön kararlılığını azalttı; bu yüzden dikey kuyruk neredeyse iki kat alana büyütüldü. Radyatör Typhoon’daki gibi motorun altında, çenede kaldı. Sonuç, Typhoon’dan belirgin biçimde hızlı bir avcıydı: 5.180 m’de 700 km/sa, deniz seviyesinde 628 km/sa.',
            'The longer nose reduced directional stability, so the fin was enlarged to almost twice the area. The radiator stayed under the engine in the chin, as on the Typhoon. The result was a fighter clearly faster than the Typhoon: 700 km/h at 5,180 m and 628 km/h at sea level.',
          ),
        ],
      },
      {
        h: t('V-1 avından Volkel’e', 'From V-1 hunting to Volkel'),
        p: [
          t(
            '3. ve 486. (Yeni Zelanda) filolar 1944 baharında Newchurch’te, Roland Beamont komutasındaki 150. Kanat’ı kurdu. Haziranda V-1 uçan bombaları Londra’ya düşmeye başlayınca alçak irtifadaki hızları Tempest’leri bu işin başına geçirdi; ava 56. Filo da katıldı. Tempest’ler 638 V-1 düşürdü, Beamont tek başına otuzdan fazlasını.',
            'In the spring of 1944 Nos. 3 and 486 (NZ) Squadrons formed No. 150 Wing at Newchurch under Roland Beamont. When V-1 flying bombs began falling on London in June, their speed at low altitude put the Tempests in the front line of the defence, and No. 56 Squadron joined the hunt. Tempests shot down 638 V-1s, Beamont alone more than thirty.',
          ),
          t(
            '21 Eylül 1944’te Tempest filoları 2. Taktik Hava Kuvvetleri’ne geçti ve Ekim başından itibaren Hollanda’da Volkel’deki 122. Kanat’ta toplandı. 1944–45 kışında Hollanda ve Almanya üzerinde savaştılar; 1945’te Me 262 de dahil yeni Alman jetlerine karşı düşürmeler kazandılar.',
            'On 21 September 1944 the Tempest squadrons moved to the 2nd Tactical Air Force, and from early October they were gathered in No. 122 Wing at Volkel in the Netherlands. Through the winter of 1944–45 they fought over the Netherlands and Germany, and in 1945 they scored kills against the new German jets, the Me 262 among them.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ağır ama güçlü bir enerji avcısıdır. Alçak ve orta irtifada çok hızlıdır: deniz seviyesinde 630, 5.200 m yakınında 700 km/sa. Güçlü motoru sayesinde iyi tırmanır; sürekli dönüşte Bf 109 G’den biraz, Fw 190’lardan açıkça iyidir ama Spitfire’ların gerisinde kalır. Kanatlarında dört 20 mm top vardır; kanat altına iki yakıt tankı, iki 500 lb ya da iki 1.000 lb bomba takılabilir.',
        'In the game it is a heavy but powerful energy fighter. It is very fast at low and medium altitude: 630 km/h at sea level and 700 km/h near 5,200 m. Its powerful engine gives it a good climb; in a sustained turn it is slightly better than the Bf 109 G and clearly better than the Fw 190s, but falls behind the Spitfires. Its wings carry four 20 mm cannon; two drop tanks, two 500 lb or two 1,000 lb bombs fit under the wings.',
      ),
    ],
  },
];
