// Japonya'nın ses üstü jetleri (2027-01-02): ansiklopedi makaleleri (biçim ../tur.ts).
// Kaynaklar: ja.wikipedia (F-104, T-2, F-1), en.wikipedia (Lockheed F-104 variants, Mitsubishi T-2, Mitsubishi F-1), fas.org (F-1).

import { K, t, type Article } from '../tur';

export const F104J: Article = {
  id: 'f104j',
  summary: t(
    'Starfighter’ın Japonya için yalnız önlemeye ayrılan sürümü: bombası yok, hızı Mach 2.',
    'The Starfighter Japan kept for interception alone: no bombs, and a speed of Mach 2.',
  ),
  lead: t(
    'F-104J, Starfighter’ın Japon hava savunması için yapılan sürümüdür. Almanya’nın F-104G’sinden türedi, ama taarruz donanımı çıkarıldı: bu uçağın tek işi, ülkeye yaklaşan uçağı olabildiğince çabuk karşılamaktı. Japonlar ona “şan” anlamına gelen Eikō adını verdi. 210 uçağın çoğunu Mitsubishi lisansla yaptı.',
    'The F-104J is the Starfighter built for Japan’s air defence. It grew out of Germany’s F-104G, but the ground-attack equipment was taken out: its only job was to meet an approaching aircraft as quickly as possible. The Japanese called it Eikō, which means glory. Mitsubishi built most of the 210 aircraft under licence.',
  ),
  facts: [
    { k: K.first, v: t('30 Haziran 1961 (Lockheed’in yaptığı ilk J)', '30 June 1961 (the first J, built by Lockheed)') },
    { k: K.service, v: t('1962’den 1986’ya dek cephe alaylarında', 'Front-line squadrons until 1986, from 1962') },
    { k: K.designer, v: t('Lockheed (Clarence “Kelly” Johnson’ın ekibi)', 'Lockheed (Clarence “Kelly” Johnson’s team)') },
    { k: K.maker, v: t('Mitsubishi, Lockheed lisansıyla', 'Mitsubishi, under licence from Lockheed') },
    { k: K.built, v: t('210 (3’ü hazır geldi, 29’u parçalardan kuruldu, 178’i Japonya’da yapıldı)', '210 (3 delivered complete, 29 assembled from parts, 178 built in Japan)') },
    { k: K.engine, v: t('IHI J79-IHI-11A (lisansla General Electric J79), art yakıcılı turbojet', 'IHI J79-IHI-11A (licence-built General Electric J79), afterburning turbojet') },
    { k: K.speed, v: t('Mach 2, yüksek irtifada', 'Mach 2 at high altitude') },
    { k: K.guns, v: t('Altı namlulu 20 mm M61 Vulcan (ilk uçaklarda yoktu); dört Sidewinder', 'A six-barrel 20 mm M61 Vulcan (missing from the first aircraft); four Sidewinders') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('6,7 m / 16,7 m', '6.7 m / 16.7 m') },
  ],
  sections: [
    {
      h: t('İki kez seçilen uçak', 'An aircraft chosen twice'),
      p: [
        t(
          'Japonya 1957’de Sabre’ların yerine ses üstü bir önleyici aramaya başladı ve 1958’de Grumman’ın G-98J-11 tasarımında karar kıldı. Bu karar 1959’da geri alındı. Eski donanma pilotu Minoru Genda’nın başında olduğu bir kurul Amerika’ya gidip adayları yeniden denedi ve Starfighter’ın Japonya’ya uyarlanmasını önerdi.',
          'In 1957 Japan began looking for a supersonic interceptor to follow its Sabres, and in 1958 it settled on Grumman’s G-98J-11 design. That decision was withdrawn in 1959. A mission led by the former naval pilot Minoru Genda travelled to America, tried the candidates again and recommended a Starfighter adapted for Japan.',
        ),
        t(
          'İlk üç uçağı Lockheed hazır gönderdi, sonraki 29’u Japonya’da gelen parçalardan kuruldu, kalan 178’inin parçaları da Mitsubishi’de yapıldı. Ayrıca 20 tane iki koltuklu F-104DJ alındı. İlk uçaklarda top yoktu; boş kalan top yuvası ek yakıt deposu olarak kullanıldı, top sonradan takıldı.',
          'Lockheed delivered the first three aircraft complete, the next 29 were assembled in Japan from parts sent over, and the remaining 178 were made by Mitsubishi, parts and all. Japan also bought 20 two-seat F-104DJs. The first aircraft had no gun; the empty gun bay served as an extra fuel tank, and the gun was fitted later.',
        ),
      ],
    },
    {
      h: t('Yedi alay ve uzun bir veda', 'Seven squadrons and a long farewell'),
      p: [
        t(
          'F-104J yedi önleme alayında uçtu, 201’den 207’ye. Ona “son insanlı savaş uçağı” da denirdi: o yıllarda birçok kişi gelecekte bu işi yalnız füzelerin yapacağını düşünüyordu. Öyle olmadı; yerini başka insanlı uçaklar, Phantom ve Eagle aldı. Son alay 1986’da Okinawa’daki Naha üssünde kapandı.',
          'The F-104J flew with seven interceptor squadrons, numbered 201 to 207. It was also called “the last manned fighter”: in those years many people thought that missiles alone would do this work in future. It turned out otherwise, and other manned aircraft, the Phantom and the Eagle, took its place. The last squadron was disbanded at Naha on Okinawa in 1986.',
        ),
        t(
          'Emekli uçakların bir bölümü uzaktan kumandayla uçan hedefe çevrildi. UF-104 adını alan bu pilotsuz Starfighter’lar 1997’ye kadar uçtu.',
          'Some of the retired aircraft were turned into targets flown by remote control. Under the name UF-104, these pilotless Starfighters kept flying until 1997.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Japonya’nın en hızlı uçağı ve en çabuk tırmanan önleyicisidir: art yakıcıyla yüksekte 2.125 km/sa’e çıkar. Dönüşü çok geniştir; pilot dönüş savaşına girmez, hızla dalar, tek geçişte vurur ve yeniden tırmanır. Bomba ve roket taşımaz, yer hedefine gönderilmez.',
      'In the game it is Japan’s fastest aircraft and its quickest-climbing interceptor: with the afterburner lit it reaches 2,125 km/h high up. It turns very wide, so the pilot keeps out of turning fights, dives fast, strikes in a single pass and climbs again. It carries no bombs or rockets and is not sent against ground targets.',
    ),
    t(
      'Burnundaki NASARR radarı uzaktaki düşmanı pilotun gözünden önce görür. Altı namlulu Vulcan’ın 725 mermisi vardır. Sidewinder’lar araştırılınca kanat uçlarında ve gövde altında dört füze taşır. Flare ve chaff atıcısı yoktur: üzerine gelen füzeden hızıyla ve dönüşüyle kurtulmaya çalışır.',
      'The NASARR radar in its nose finds a distant enemy before the pilot can see it. Its six-barrel Vulcan has 725 rounds. Once the Sidewinders have been researched it carries four of them, on the wing tips and under the fuselage. It has no flare or chaff dispensers: it has only its speed and its turns to escape an incoming missile.',
    ),
  ],
};

export const T2: Article = {
  id: 't2',
  summary: t(
    'Japonya’nın kendi yaptığı ilk ses üstü uçak: iki koltuklu eğitim jeti ve hafif avcı.',
    'The first supersonic aircraft Japan built itself: a two-seat trainer and light fighter.',
  ),
  lead: t(
    'T-2, pilotları Starfighter ve Phantom’a hazırlamak için yapılan iki koltuklu, çift motorlu bir ileri eğitim uçağıdır. 19 Kasım 1971’de ses hızını aştığında Japonya, kendi ses üstü uçağını yapan altıncı ülke oldu. 96 uçağın 62’si radar, top ve Sidewinder taşıyan silahlı sürümdü; oyundaki de odur.',
    'The T-2 is a two-seat, twin-engined advanced trainer made to prepare pilots for the Starfighter and the Phantom. When it broke the sound barrier on 19 November 1971, Japan became the sixth country to build a supersonic aircraft of its own. Of the 96 built, 62 were the armed version with radar, gun and Sidewinders, which is the one in the game.',
  ),
  facts: [
    { k: K.first, v: t('20 Temmuz 1971', '20 July 1971') },
    { k: K.service, v: t('1975 (son uçuş 2006)', '1975 (last flight in 2006)') },
    { k: K.designer, v: t('Kenji Ikeda’nın ekibi', 'Kenji Ikeda’s team') },
    { k: K.maker, v: t('Mitsubishi', 'Mitsubishi') },
    { k: K.built, v: t('96 (4 ilk örnek, 30 silahsız, 62 silahlı)', '96 (4 prototypes, 30 unarmed, 62 armed)') },
    { k: K.engine, v: t('2 × IHI TF40-IHI-801A (lisansla Rolls-Royce/Turbomeca Adour); 22,8 kN, art yakıcıyla 32,5 kN', '2 × IHI TF40-IHI-801A (licence-built Rolls-Royce/Turbomeca Adour); 22.8 kN, 32.5 kN with afterburner') },
    { k: K.speed, v: t('Mach 1,6, 11.000 metrede', 'Mach 1.6 at 11,000 m') },
    { k: K.guns, v: t('Burnun solunda altı namlulu 20 mm JM61A1; kanat uçlarında iki Sidewinder', 'A six-barrel 20 mm JM61A1 in the left side of the nose; two Sidewinders on the wing tips') },
    { k: K.crew, v: t('2', '2') },
    { k: K.size, v: t('7,88 m / 17,85 m', '7.88 m / 17.85 m') },
  ],
  sections: [
    {
      h: t('“Şimdi ya da hiç”', '“Now or never”'),
      p: [
        t(
          '1960’ların ortasında Japon pilotlar Sabre’dan Starfighter’a geçerken çok büyük bir adım atıyordu. Arada bir ses üstü eğitim uçağı gerekiyordu ve ilk düşünülen, Amerikan T-38’ini satın almaktı. Mitsubishi’den Tomijirō Moriya, Japonya’nın ses üstü bir uçak yapmayı şimdi öğrenmezse bir daha öğrenemeyeceğini savundu. Tasarım yarışmasını 1967’de Mitsubishi kazandı.',
          'In the mid-1960s Japanese pilots had to take a very big step from the Sabre to the Starfighter. A supersonic trainer was needed in between, and the first idea was to buy the American T-38. Tomijirō Moriya of Mitsubishi argued that Japan had to learn to build a supersonic aircraft now or never. Mitsubishi won the design contest in 1967.',
        ),
        t(
          'Ortaya çıkan uçağın kanadı küçük ve ince, gövdesi uzun, kokpitinde öğretmen öğrencinin arkasında ve biraz yukarısında oturuyordu. Motoru, İngiliz-Fransız Jaguar’ınkiyle aynı olan Adour’un Japonya’da yapılan hâliydi. İlk uçuş 20 Temmuz 1971’de yapıldı; uçak dört ay sonra, otuzuncu uçuşunda sesi aştı.',
          'The result had a small, thin wing and a long fuselage, with the instructor sitting behind and slightly above the student. Its engine was the Adour of the Anglo-French Jaguar, built in Japan. It first flew on 20 July 1971 and went supersonic four months later, on its thirtieth flight.',
        ),
      ],
    },
    {
      h: t('Matsushima’nın uçağı', 'The aircraft of Matsushima'),
      p: [
        t(
          'T-2’ler Matsushima üssündeki iki eğitim alayında toplandı ve otuz yıla yakın bir süre Japonya’nın savaş pilotlarını yetiştirdi. Tek koltuklu taarruz uçağı F-1 de bu gövdeden doğdu. Bir T-2 ise burnunun yanlarına ve altına eklenen küçük kanatlarla bilgisayar destekli uçuş denemelerinde kullanıldı.',
          'The T-2s were gathered in two training squadrons at Matsushima and taught Japan’s fighter pilots for almost thirty years. The single-seat F-1 attack aircraft grew out of the same airframe. One T-2 received small extra wings on the sides and underside of its nose and was used for trials of computer-assisted flight.',
        ),
        t(
          'Hava kuvvetlerinin gösteri ekibi Blue Impulse 1982’den 1995’e kadar T-2 uçurdu. Koyu mavi, açık mavi ve beyaz boyası bir halk yarışmasından çıktı: kazanan tasarım, Tokyo’daki bir lisenin dört kız öğrencisinindi.',
          'The air force’s display team, Blue Impulse, flew the T-2 from 1982 to 1995. Its dark blue, light blue and white paint came out of a public contest: the winning design was by four girls from a Tokyo high school.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda F-104J’den daha yavaş ama daha çevik bir hafif avcıdır: art yakıcıyla yüksekte 1.700 km/sa’e çıkar, ona göre daha dar döner ve daha rahat iner. İki kişilik mürettebat ister. Küçük kanadı yüzünden yine de hızlı iner ve uzun pist koşusu yapar.',
      'In the game it is a light fighter, slower than the F-104J but more agile: with its afterburners lit it reaches 1,700 km/h high up, turns tighter and lands more easily. It needs a crew of two. Its small wing still makes it land fast and take a long run on the runway.',
    ),
    t(
      'Burnundaki J/AWG-11 radarı düşmanı uzaktan gösterir, altı namlulu topunun 750 mermisi vardır. Sidewinder’lar araştırılınca kanat uçlarında iki füze taşır; karnına ve kanat altına yakıt tankı takılır. Flare ve chaff atıcısı yoktur. Blue Impulse boyası ayrı bir görünümdür.',
      'The J/AWG-11 radar in its nose shows the enemy from afar, and its six-barrel gun has 750 rounds. Once the Sidewinders have been researched it carries two on its wing tips; fuel tanks hang under the belly and the wings. It has no flare or chaff dispensers. The Blue Impulse paint is a look of its own.',
    ),
  ],
};

export const F1: Article = {
  id: 'f1',
  summary: t(
    'T-2’den türeyen tek koltuklu taarruz jeti; Japonya’nın 1945’ten sonra kendi yaptığı ilk savaş uçağı.',
    'A single-seat attack jet developed from the T-2, and the first combat aircraft Japan designed itself after 1945.',
  ),
  lead: t(
    'F-1, Japonya’yı denizden gelebilecek bir çıkarmaya karşı korumak için yapıldı. T-2’nin gövdesini, kanadını ve motorlarını kullanır; arka koltuğun yerine seyrüsefer ve nişan aletleri konmuş, camın yerini düz bir metal kapak almıştır. 77 uçak 1977’den 2006’ya kadar Japonya’nın taarruz alaylarında uçtu.',
    'The F-1 was built to defend Japan against a landing from the sea. It uses the fuselage, wing and engines of the T-2; navigation and aiming equipment took the place of the rear seat, and a plain metal cover that of the glass. The 77 aircraft flew with Japan’s attack squadrons from 1977 to 2006.',
  ),
  facts: [
    { k: K.first, v: t('3 Haziran 1975 (T-2’den çevrilen ilk örnek)', '3 June 1975 (prototype converted from a T-2)') },
    { k: K.service, v: t('Eylül 1977; son uçuş 9 Mart 2006', 'September 1977; last flight 9 March 2006') },
    { k: K.designer, v: t('Mitsubishi (T-2’nin ekibi)', 'Mitsubishi (the T-2 team)') },
    { k: K.maker, v: t('Mitsubishi', 'Mitsubishi') },
    { k: K.built, v: t('77', '77') },
    { k: K.engine, v: t('2 × IHI TF40-IHI-801A; 22,8 kN, art yakıcıyla 32,5 kN', '2 × IHI TF40-IHI-801A; 22.8 kN, 32.5 kN with afterburner') },
    { k: K.speed, v: t('Mach 1,6, 11.000 metrede (yüksüz)', 'Mach 1.6 at 11,000 m (without stores)') },
    {
      k: K.guns,
      v: t(
        '750 mermili 20 mm JM61A1; yedi askıda en çok 2.720 kg: bombalar, roket gondolları, Sidewinder’lar, yakıt tankları',
        'A 20 mm JM61A1 with 750 rounds; up to 2,720 kg on seven pylons: bombs, rocket pods, Sidewinders, fuel tanks',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('7,88 m / 17,85 m', '7.88 m / 17.85 m') },
  ],
  sections: [
    {
      h: t('Arka koltuğu dolduran aletler', 'The equipment that filled the rear seat'),
      p: [
        t(
          'Japon hava kuvvetleri 1970’lerin başında, yaşlanan Sabre’ların taarruz işini alacak bir uçak arıyordu. T-2 zaten ses üstüydü ve sınanmıştı; iki T-2’nin arka kokpiti kapatılıp içine bilgisayar, seyrüsefer ve nişan donanımı kondu. Değiştirilen uçaklar 1975’in haziranında dört gün arayla uçtu, Kasım 1976’da tasarım F-1 adını aldı.',
          'In the early 1970s the Japanese air force was looking for an aircraft to take over the attack work of its ageing Sabres. The T-2 was already supersonic and proven, so the rear cockpits of two T-2s were closed and filled with a computer and with navigation and aiming equipment. The converted aircraft flew four days apart in June 1975, and in November 1976 the design received the name F-1.',
        ),
        t(
          'Üstü iki ton yeşil ve kum rengi, altı açık gri boyandı: alçaktan uçarken yukarıdan bakan avcı onu zor seçsin diye.',
          'It was painted in two greens and tan above and light grey below, so that a fighter looking down would find it hard to pick out as it flew low.',
        ),
      ],
    },
    {
      h: t('Kıyıların bekçisi', 'Guarding the coast'),
      p: [
        t(
          'F-1’ler üç alaya dağıtıldı: kuzeydeki Misawa’da 3. ve 8. alay, güneybatıdaki Tsuiki’de 6. alay. Görevleri, çıkarma yapan gemileri ve kıyıya inen birlikleri durdurmaktı; bunun için bomba, roket ve Japon yapımı gemisavar füzesi taşıyorlardı.',
          'The F-1s went to three squadrons: the 3rd and 8th at Misawa in the north and the 6th at Tsuiki in the south-west. Their task was to stop landing ships and the troops they put ashore, and for that they carried bombs, rockets and a Japanese-made anti-ship missile.',
        ),
        t(
          'Son altı F-1, 9 Mart 2006’da Tsuiki’den son kez havalandı. Yerlerini Mitsubishi’nin F-2’si aldı; son T-2 de aynı ay emekli oldu.',
          'The last six F-1s took off from Tsuiki for the final time on 9 March 2006. Mitsubishi’s F-2 took their place, and the last T-2 retired in the same month.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Japonya’nın ağır yüklü taarruz jetidir: 750 ve 500 librelik bombaları karnında ve kanat altında taşır, ya da dört gondolda 76 roket götürür. Hedefe alçaktan gelip sığ bir dalışla vurur, istenirse 45 derecelik dalışla bombalar. Yüksüzken 1.700 km/sa’e çıkar; tam yükte belirgin biçimde ağırlaşır.',
      'In the game it is Japan’s attack jet with a heavy load: it carries 750 lb and 500 lb bombs under its belly and wings, or 76 rockets in four pods. It comes in low and strikes in a shallow dive, or bombs in a 45-degree dive if you ask it to. Without stores it reaches 1,700 km/h; fully loaded it becomes noticeably heavier.',
    ),
    t(
      'Burnundaki 20 mm topun 750 mermisi vardır. Sidewinder’lar araştırılınca kanat uçlarında kendini korumak için füze taşır. Gemisavar füzesi, flare ve chaff oyunda yoktur.',
      'The 20 mm gun in its nose has 750 rounds. Once the Sidewinders have been researched it carries missiles on its wing tips to defend itself. The anti-ship missile, flares and chaff are not in the game.',
    ),
  ],
};
