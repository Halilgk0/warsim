// Ilyushin Il-28 (Doğu Almanya): ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const IL28_DDR: Article = {
  id: 'il28ddr',
  summary: t(
    'Doğu Almanya’nın jet bombardıman uçağı: gerçekte hiç bomba atmadı, motor denedi ve hedef çekti.',
    'East Germany’s jet bomber: in reality it never dropped a bomb, but tested an engine and towed targets.',
  ),
  lead: t(
    'Doğu Almanya’nın Ulusal Halk Ordusu Sovyet Il-28’ini 1959’da aldı, ama onunla bir bombardıman birliği kurmadı. Sayısı onu geçmeyen uçaklar avcı pilotlarının, uçaksavar birliklerinin ve donanmanın atış talimleri için hedef çekti; ikisi daha önce Dresden’de yerli bir jet motorunu havada denemişti. Son Il-28 1982’de emekliye ayrıldı.',
    'East Germany’s National People’s Army received the Soviet Il-28 in 1959, but never formed a bomber unit with it. There were never more than ten, and they towed targets for the gunnery practice of fighter pilots, anti-aircraft units and the navy; two of them had earlier flight-tested a home-grown jet engine in Dresden. The last Il-28 was retired in 1982.',
  ),
  facts: [
    { k: K.first, v: t('8 Temmuz 1948', '8 July 1948') },
    { k: K.service, v: t('Doğu Almanya’da Haziran 1959', 'June 1959 in East Germany') },
    { k: K.designer, v: t('Sergey İlyuşin', 'Sergey Ilyushin') },
    { k: K.maker, v: t('Sovyet fabrikaları; Sovyetler Birliği’nden verildi', 'Soviet factories; supplied by the Soviet Union') },
    { k: K.built, v: t('Sovyetler Birliği’nde 6.000’i aşkın; Doğu Almanya’da en çok 10', 'More than 6,000 in the Soviet Union; at most 10 in East Germany') },
    { k: K.engine, v: t('2 × Klimov VK-1A, santrifüj akışlı turbojet, her biri 26,5 kN', '2 × Klimov VK-1A centrifugal-flow turbojets, 26.5 kN each') },
    { k: K.speed, v: t('Yaklaşık 900 km/sa', 'About 900 km/h') },
    { k: K.guns, v: t('Burunda 2 × 23 mm sabit top, kuyruk taretinde 2 × 23 mm; 3.000 kg’a kadar bomba', '2 × 23 mm fixed cannon in the nose, 2 × 23 mm in the tail turret; up to 3,000 kg of bombs') },
    { k: K.crew, v: t('3', '3') },
    { k: K.size, v: t('21,45 m / 17,65 m', '21.45 m / 17.65 m') },
  ],
  sections: [
    {
      h: t('Bir Alman jet motorunun altında', 'Test bed for a German jet engine'),
      p: [
        t(
          '1950’lerin sonunda Dresden’de Doğu Almanya’nın kendi yolcu jeti, 152 yapılıyordu. Motoru Pirna 014, Sovyetler Birliği’nden dönen eski Junkers mühendislerinin eseriydi. Motor ilk kez 11 Eylül 1959’da, bir Il-28’in gövdesinin altına asılı olarak havada denendi. Uçak programı 1961’de durdurulunca sivil kayıtlı iki deneme uçağı da orduya verildi.',
          'At the end of the 1950s East Germany’s own jet airliner, the 152, was being built in Dresden. Its engine, the Pirna 014, was the work of former Junkers engineers who had returned from the Soviet Union. It was tested in the air for the first time on 11 September 1959, slung under the fuselage of an Il-28. When the airliner programme was stopped in 1961, the two civil-registered test aircraft were handed to the army.',
        ),
      ],
    },
    {
      h: t('İki kilometrelik telin ucunda', 'At the end of a two-kilometre cable'),
      p: [
        t(
          'Ordunun ilk iki Il-28’i Haziran 1959’da Cottbus’ta kurulan küçük bir birliğe geldi. 1960 baharında bomba bölmesine bir tel makarası yerleştirildi: 2.000 metrelik çelik telin ucunda sekiz metrelik bir hedef torbası açılıyor, avcı pilotları, uçaksavar birlikleri ve donanma ona gerçek mermiyle ateş ediyordu. Birliğin uçakları 1961’de ona çıktı. Hiçbiri görevde bomba atmadı.',
          'The army’s first two Il-28s went in June 1959 to a small unit formed at Cottbus. In the spring of 1960 a cable drum was fitted in the bomb bay: at the end of a 2,000-metre steel cable an eight-metre target sleeve opened, and fighter pilots, anti-aircraft units and the navy fired live rounds at it. By 1961 the unit had ten aircraft. None of them was ever used to drop bombs.',
        ),
        t(
          '12 Ekim 1963’te bulutların içinde yolunu kaybeden bir Il-28 inişe gelirken düştü. Üç kişilik ekip paraşütle kurtuldu, ama kuyruk toplarının patlayıcı mermileri yerde büyük bir patlamaya yol açtı; ondan sonra uçaklar mermisiz uçtu, sonunda kuyruk topları söküldü. Son uçuş 13 Ekim 1982’de yapıldı ve Il-28’in yerini Çekoslovak L-39 aldı.',
          'On 12 October 1963 an Il-28 that had lost its way in cloud crashed on approach. The crew of three escaped by parachute, but the explosive shells of the tail guns set off a large blast on the ground; after that the aircraft flew without ammunition, and in the end the tail guns were removed. The last flight was made on 13 October 1982, and the Czechoslovak L-39 took the Il-28’s place.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Almanya’nın jet bombardıman uçağıdır; motoru, silahları ve uçuşu Sovyet Il-28’iyle aynıdır. Hızlıdır, 3 tona kadar bomba taşır ve kuyruktaki motorlu taretin iki 23 mm topuyla arkasını savunur; burnunda da iki sabit 23 mm top vardır. Bombaya gelince kapakları açılır, son bombadan sonra kapanır. Kuyruğunda ve kanatlarında Doğu Almanya’nın çekiç, pergel ve başak çelenkli baklavası durur.',
      'In the game it is Germany’s jet bomber; its engines, guns and flight are those of the Soviet Il-28. It is fast, carries up to 3 tonnes of bombs and defends its tail with the two 23 mm cannon of the powered tail turret; it also has two fixed 23 mm cannon in the nose. Its bay doors open for the bomb run and close after the last bomb. The fin and wings carry East Germany’s rhombus with the hammer, compass and wreath of grain.',
    ),
  ],
};
