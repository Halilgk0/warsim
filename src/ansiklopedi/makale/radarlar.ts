// Ansiklopedi makaleleri: erken ihbar ve yer kontrollü önleme radarları, oyundaki sırayla (radarSets RADAR_SET_ORDER).
// Ülke, yıl ve "WarSimBox'ta" bölümünün sayıları radar tablosundan (sim/structures/radarSets.ts) gelir; burada yalnız elle yazılan
// metin durur. Kaynak: İngilizce Wikipedia sayfaları ("Freya radar", "Chain Home", "SCR-270", "AMES Type 7", "Wassermann radar",
// "AN/CPS-1"; 2026-11-21). Sayfanın kendi içinde çelişen sayılar (Opana'da uyarının dakikası, MEW'in üretim sayısı) yazılmadı.

import type { RadarSetId } from '../../sim/structures/radarSets';
import { t, type Tx } from '../tur';

export interface RadarArticle {
  id: RadarSetId;
  name: Tx;
  summary: Tx;
  lead: Tx;
  facts: { k: Tx; v: Tx }[];
  sections: { h: Tx; p: Tx[] }[];
  inGame: Tx[];
}

const K = {
  country: t('Ülke', 'Country'),
  maker: t('Tasarım ve üretim', 'Design and manufacture'),
  service: t('Hizmete giriş', 'Entered service'),
  freq: t('Frekans', 'Frequency'),
  power: t('Tepe gücü', 'Peak power'),
  range: t('Menzil', 'Range'),
  antenna: t('Anten', 'Antenna'),
  built: t('Üretim', 'Number built'),
};

export const RADAR_ARTICLES: RadarArticle[] = [
  {
    id: 'freya',
    name: t('FuMG 80 Freya', 'FuMG 80 Freya'),
    summary: t(
      'Alman erken ihbar radarı: Aralık 1939’da Wilhelmshaven’a gelen İngiliz akınını 113 km’den gördü; binden fazla istasyon kuruldu.',
      'The German early-warning radar: in December 1939 it saw a British raid on Wilhelmshaven from 113 km away; more than a thousand stations were built.',
    ),
    lead: t(
      'Freya, GEMA şirketinin Alman donanması için geliştirdiği erken ihbar radarıdır; ilk denemeleri Temmuz 1938’de yapıldı. Dönen bir kabinin üstündeki iki dipol dizisiyle (altta verici, üstte alıcı) çalışır. Uzağı görür ama yüksekliği ölçemez; bu yüzden bulduğu hedefi izlemesi için daha kısa menzilli Würzburg radarlarına devrederdi.',
      'Freya is the early-warning radar that the GEMA company developed for the German navy; its first trials were held in July 1938. It works with two dipole arrays (transmitter below, receiver above) on a rotating cabin. It sees far but cannot measure height, so it handed the targets it found over to the shorter-ranged Würzburg radars for tracking.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('GEMA', 'GEMA') },
      { k: K.service, v: t('1939', '1939') },
      { k: K.freq, v: t('İlk sürüm 1,2 m (250 MHz); sonra 2,3–2,5 m (120–130 MHz)', 'First version 1.2 m (250 MHz); later 2.3–2.5 m (120–130 MHz)') },
      { k: K.power, v: t('15–20 kW', '15–20 kW') },
      { k: K.range, v: t('120 km; sonraki sürümde en çok 160 km', '120 km; up to 160 km in the later version') },
      { k: K.built, v: t('1.000’den fazla', 'More than 1,000') },
    ],
    sections: [
      {
        h: t('Heligoland Körfezi', 'The Heligoland Bight'),
        p: [
          t(
            'Wolfgang Martini, Eylül 1938’de, Çekoslovakya’nın işgalinden önce, Geisinger Berg ve Großer Schneeberg tepelerine Freya istasyonları kurdurdu. Savaş başladığında sekiz istasyon çalışıyordu.',
            'In September 1938, before the occupation of Czechoslovakia, Wolfgang Martini had Freya stations set up on the Geisinger Berg and the Großer Schneeberg. When the war began, eight stations were in operation.',
          ),
          t(
            '18 Aralık 1939’da iki istasyon, Wilhelmshaven’a gelen 22 Vickers Wellington’lık gündüz akınını 113 km’den gördü ve avcıları telsizle yönlendirdi. Wellington’ların yalnız yarısı hasarsız döndü. 1940 baharında batı sınırını on bir istasyon koruyordu; Fransa’nın işgalinden sonra Atlas kıyısı boyunca ve Kammhuber Hattı’nda yenileri kuruldu.',
            'On 18 December 1939 two stations saw a daylight raid of 22 Vickers Wellingtons heading for Wilhelmshaven from 113 km away and guided fighters to it by radio. Only half of the Wellingtons returned undamaged. By the spring of 1940 eleven stations guarded the western border, and after the invasion of France more were built along the Atlantic coast and in the Kammhuber Line.',
          ),
        ],
      },
      {
        h: t('Karıştırma ve sonrası', 'Jamming and after'),
        p: [
          t(
            'İngilizler Freya’yı aldatmayı öğrendi: “Moonshine” düzeneği taşıyan sekiz Boulton Paul Defiant, Freya’nın sinyalini geri yayınlayarak 100 bombardıman uçaklık bir kol gibi görünebiliyordu. 100. Grup’un “Mandrel” karıştırıcıları ve sonra şerit (Window) de geldi. Freya erken ihbarda kaldı ama avcı yönlendirme görevini yitirdi.',
            'The British learned to deceive Freya: eight Boulton Paul Defiants carrying the “Moonshine” device could re-broadcast its signal and pass for a force of 100 bombers. No. 100 Group’s “Mandrel” jammers followed, and later chaff (Window). Freya stayed in early-warning use but lost its fighter-guidance role.',
          ),
          t(
            'Savaştan sonra bir FuMG 80, 1957–58’de Çekoslovakya’daki Ondřejov Gözlemevi’ne kuruldu ve 2006’ya kadar göktaşı izlemede kullanıldı.',
            'After the war one FuMG 80 was installed at the Ondřejov Observatory in Czechoslovakia in 1957–58 and used to track meteors until 2006.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda radar istasyonunu açan ilk radardır. Kabini anteniyle birlikte döner; uçağı ancak hüzme üstünden geçerken görür. Anteni yere yakın olduğundan alçak uçağı ancak yakından fark eder. Yükseklik ölçemediği için yer kontrollü önlemede avcıyı bilinen son ya da varsayılan yüksekliğe yollar.',
        'In the game it is the first radar and opens the radar station. Its cabin turns with the antenna, so it sees an aircraft only while the beam sweeps past it. With its antenna close to the ground it notices low flyers only up close. Since it cannot measure height, ground-controlled interception sends fighters to the last known or an assumed altitude.',
      ),
    ],
  },
  {
    id: 'chainhome',
    name: t('Chain Home', 'Chain Home'),
    summary: t(
      'Dünyanın ilk erken ihbar radar ağı: Britanya Muharebesi’nde Alman kollarını daha Fransa üzerinde toplanırken gördü.',
      'The world’s first early-warning radar network: in the Battle of Britain it saw German formations while they were still assembling over France.',
    ),
    lead: t(
      'Chain Home, Robert Watson-Watt’ın ekibinin 1935’te başlattığı çalışmalardan doğan Britanya kıyı radar ağıdır (AMES Type 1). Dönmez: 110 m’lik çelik kulelere gerilmiş verici antenler önlerindeki geniş bir alanı ışıklandırır, 73 m’lik ahşap kulelerdeki alıcılar yankının yönünü ve yüksekliğini ölçerdi. Kaba ama uzun menzilli bu sistem, 1940’ta Britanya’nın hava savunmasının gözü oldu.',
      'Chain Home is the British coastal radar network (AMES Type 1) that grew out of the work Robert Watson-Watt’s team began in 1935. It does not rotate: transmitting aerials strung on 110 m steel towers floodlit a wide area in front of them, and receivers on 73 m wooden towers measured the bearing and height of the echo. Crude but long-ranged, it became the eyes of Britain’s air defence in 1940.',
    ),
    facts: [
      { k: K.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: K.maker, v: t('Watson-Watt’ın ekibi (AMES); Metropolitan-Vickers ve A. C. Cossor', 'Watson-Watt’s team (AMES); Metropolitan-Vickers and A. C. Cossor') },
      { k: K.service, v: t('1938', '1938') },
      { k: K.freq, v: t('Genelde 20–30 MHz (yaklaşık 12 m)', 'Typically 20–30 MHz (about 12 m)') },
      { k: K.power, v: t('350 kW; savaşta 750 kW', '350 kW; 750 kW during the war') },
      { k: K.range, v: t('Genelde 190 km (120 mil)', 'Typically 190 km (120 miles)') },
      { k: K.antenna, v: t('Dört (sonra üç) 110 m çelik verici kulesi, dört 73 m ahşap alıcı kulesi', 'Four (later three) 110 m steel transmitter towers, four 73 m wooden receiver towers') },
      { k: K.built, v: t('Savaş sonunda 40’tan fazla istasyon', 'More than 40 stations by the end of the war') },
    ],
    sections: [
      {
        h: t('Orfordness’ten kıyı zincirine', 'From Orfordness to a coastal chain'),
        p: [
          t(
            'Ekip ilk darbeli yankıyı 17 Haziran 1935’te Orfordness’te, 27 km uzaktaki bir hedeften aldı. Menzil Temmuz 1935’te 64 km’ye, yıl sonunda 130 km’ye, 1936 başında 160 km’nin üstüne çıktı. Kasım 1937’de 20 setlik ilk üretim sözleşmesi imzalandı.',
            'The team received its first pulsed echo at Orfordness on 17 June 1935, from a target 27 km away. The range grew to 64 km by July 1935, 130 km by the end of the year and more than 160 km by early 1936. The first production contract, for 20 sets, was signed in November 1937.',
          ),
          t(
            'İlk beş istasyon Ağustos 1938’de hizmete girdi ve Münih bunalımıyla Eylül 1938’den itibaren sürekli çalıştı. Savaş başladığında 21 istasyon vardı. Uzun dalgalı ve yerde sıfır kazançlı anten deseni yüzünden alçaktan uçan uçak görülmeden geçebiliyordu; bu açığı kapatmak için Chain Home Low eklendi.',
            'The first five stations entered service in August 1938 and ran full time from September 1938, during the Munich crisis. When the war began there were 21 stations. Because of its long wavelength and an aerial pattern with zero gain at ground level, a low-flying aircraft could pass undetected; Chain Home Low was added to close that gap.',
          ),
        ],
      },
      {
        h: t('Britanya Muharebesi', 'The Battle of Britain'),
        p: [
          t(
            'İstasyonlar Alman kollarını Fransa üzerinde toplanırken görüyor, raporlar telefonla merkezdeki ayıklama odasına gidiyordu. Ventnor başta olmak üzere istasyonlar 12–18 Ağustos 1940 arasında bombalandı; kuleler ayakta kaldı ve Luftwaffe savaşın geri kalanında onlara dokunmadı.',
            'The stations saw German formations assembling over France, and their reports went by telephone to a central filter room. The stations, Ventnor above all, were bombed between 12 and 18 August 1940; the towers survived and the Luftwaffe left them alone for the rest of the war.',
          ),
          t(
            'Almanlar Temmuz 1940’tan başlayarak Fransa kıyısından karıştırma yaptı. 1942’den sonra yer kontrollü önleme görevini AMES Type 7 aldı, Chain Home erken ihbarda kaldı. Son Chain Home Type 1 sistemleri 1955’te emekliye ayrıldı.',
            'From July 1940 the Germans jammed it from the French coast. After 1942 the AMES Type 7 took over ground-controlled interception and Chain Home remained the early-warning element. The last Chain Home Type 1 systems were retired in 1955.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dönmez: yalnız yapının önüne doğru yaklaşık 100°’lik yelpazeyi görür, bu yüzden istasyonu tehdidin geleceği yöne çevirerek kurmak gerekir. Yüksekliği kabaca ölçer, 8 km’den yakını göremez. Uzun dalgası yüzünden alçak uçak altından geçer; yüksekten gelen akını çok uzaktan görür. Kuleleri uzaktan seçilir.',
        'In the game it does not rotate: it sees only the roughly 100° fan in front of the station, so it has to be built facing where the threat will come from. It measures height roughly and cannot see closer than 8 km. Because of its long wavelength low flyers slip underneath, while a high raid is seen from very far away. Its towers stand out from a distance.',
      ),
    ],
  },
  {
    id: 'scr270',
    name: t('SCR-270', 'SCR-270'),
    summary: t(
      'ABD Ordusunun uzun menzilli radarı: 7 Aralık 1941 sabahı Opana Point’teki set Pearl Harbor’a gelen Japon uçaklarını gördü.',
      'The US Army’s long-range radar: on the morning of 7 December 1941 the set at Opana Point saw the Japanese aircraft heading for Pearl Harbor.',
    ),
    lead: t(
      'SCR-270, ABD Ordusu Sinyal Birliği’nin uzun menzilli erken ihbar radarıdır. Römorka kurulan dönen dipol dizisi, operasyon ve güç kamyonlarıyla taşınabilir bir istasyondu; sabit sürümüne SCR-271 denir. 7 Aralık 1941’de Oahu’daki Opana Point setini kullanan iki er, yaklaşık 210 km uzaktan gelen büyük bir uçak kümesini gördü; uyarı beklenen B-17’ler sanılarak geçiştirildi.',
      'The SCR-270 is the US Army Signal Corps’ long-range early-warning radar. A rotating dipole array mounted on a trailer, with operating and power trucks, made it a transportable station; the fixed version is called the SCR-271. On 7 December 1941 two privates manning the Opana Point set on Oahu saw a large group of aircraft about 210 km away; the warning was brushed aside as a flight of expected B-17s.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.maker, v: t('ABD Ordusu Sinyal Birliği; lambalar Westinghouse', 'US Army Signal Corps; tubes by Westinghouse') },
      { k: K.service, v: t('1940 (SCR-271, Panama); SCR-270 Temmuz 1941’de Hawaii’de', '1940 (SCR-271, Panama); the SCR-270 in Hawaii from July 1941') },
      { k: K.freq, v: t('106 MHz (yaklaşık 2,8 m)', '106 MHz (about 2.8 m)') },
      { k: K.power, v: t('100 kW', '100 kW') },
      { k: K.range, v: t('240 km (150 mil)', '240 km (150 miles)') },
      { k: K.antenna, v: t('32 dipollü dizi (taşınabilir sürümde 4 × 8), dakikada en çok bir tur', '32-dipole array (4 × 8 on the mobile version), at most one turn a minute') },
    ],
    sections: [
      {
        h: t('Sandy Hook’tan Hawaii’ye', 'From Sandy Hook to Hawaii'),
        p: [
          t(
            'Sinyal Birliği’nin ilk deneme seti Aralık 1936’da hazırdı. 1938’de Hap Arnold’a yapılan gösteride rotasından sapmış bir Martin B-10’u buldu. Set 1940’ta SCR-270 adını aldı. Panama’daki Fort Sherman’da Ekim 1940’ta çalışmaya başlayan sabit SCR-271, yolcu uçaklarını 188 km’den görüyordu.',
            'The Signal Corps’ first trial set was ready in December 1936. At a demonstration for Hap Arnold in 1938 it found a Martin B-10 that had drifted off course. The set was named the SCR-270 in 1940. The fixed SCR-271, which began operating at Fort Sherman in Panama in October 1940, picked up airliners at 188 km.',
          ),
          t(
            'İlk SCR-270’ler Temmuz 1941’de Hawaii’de çalışmaya başladı. Dört set Oahu’yu çevreledi (Haleiwa, Opana, Kaala Dağı, Koko Head), ama emirle günde yalnız dört saat açık tutuluyordu.',
            'The first SCR-270s began operating in Hawaii in July 1941. Four sets ringed Oahu (Haleiwa, Opana, Mount Kaala and Koko Head), but by order they ran only four hours a day.',
          ),
        ],
      },
      {
        h: t('Opana Point', 'Opana Point'),
        p: [
          t(
            '7 Aralık 1941 sabahı 7.02’de Opana setindeki erler yaklaşık 210 km kuzeyden gelen büyük bir kümeyi gördü ve Fort Shafter’daki bilgi merkezine telefon etti. Nöbetçi subay bunun beklenen B-17 kolu olduğunu düşündü; kuzey yönü zamanında iletilmedi. Japon uçakları bir saatten kısa süre sonra Pearl Harbor’a saldırdı.',
            'At 7:02 on the morning of 7 December 1941 the privates at the Opana set saw a large group approaching from about 210 km to the north and telephoned the information center at Fort Shafter. The duty officer thought it was an expected flight of B-17s, and the northerly bearing was not passed on in time. The Japanese aircraft attacked Pearl Harbor less than an hour later.',
          ),
          t(
            'Haziran 1942’de Midway’deki Sand Island’da bir SCR-270 avcı önlemesini yönetti; Guadalcanal’da Deniz Piyadeleri’nin erken ihbar birliği de bu radarı kullandı. Savaşın sonuna doğru yerini mikrodalga radarlar aldı.',
            'In June 1942 an SCR-270 on Sand Island at Midway directed fighter interceptions, and the Marines’ early-warning detachment on Guadalcanal used it too. Towards the end of the war it gave way to microwave radars.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda yüksekten gelen bombardıman uçağını çok uzaktan görür ama dakikada bir döndüğü için temas seyrek tazelenir; isabeti kabadır ve yükseklik ölçemez. Römorklu, taşınabilir bir istasyon olarak çizilir.',
        'In the game it sees a high bomber from very far away, but since it turns once a minute its contacts refresh slowly; its accuracy is coarse and it cannot measure height. It is drawn as a transportable, trailer-mounted station.',
      ),
    ],
  },
  {
    id: 'type7',
    name: t('AMES Type 7', 'AMES Type 7'),
    summary: t(
      'Britanya’nın yer kontrollü önleme radarı: dönen “şilte” anteni ve harita ekranıyla gece avcılarını Alman bombardıman uçaklarına götürdü.',
      'Britain’s ground-controlled interception radar: with its rotating “mattress” antenna and map display it led night fighters to German bombers.',
    ),
    lead: t(
      'AMES Type 7, Kraliyet Hava Kuvvetleri’nin yer kontrollü önleme (GCI) radarıdır. 1,5 m dalga boyunda çalışır; motorla dönen büyük bir dipol dizisi çevresinin 360°’lik haritasını ekranda gösterir ve hedefin yüksekliğini de ölçer. Böylece yerdeki kontrolör, radarlı gece avcısını düşman bombardıman uçağına yakın bir noktaya kadar götürebildi.',
      'The AMES Type 7 is the Royal Air Force’s ground-controlled interception (GCI) radar. It works on a 1.5 m wavelength; a large motor-driven dipole array shows a 360° map of its surroundings on a screen and also measures a target’s height. A controller on the ground could thus lead a radar-equipped night fighter close to an enemy bomber.',
    ),
    facts: [
      { k: K.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: K.maker, v: t('Marconi', 'Marconi') },
      { k: K.service, v: t('1941', '1941') },
      { k: K.freq, v: t('209 MHz (1,5 m); sonra 193 ve 200 MHz', '209 MHz (1.5 m); later 193 and 200 MHz') },
      { k: K.power, v: t('80–100 kW', '80–100 kW') },
      { k: K.range, v: t('Pratikte yaklaşık 140 km (90 mil)', 'About 140 km (90 miles) in practice') },
      { k: K.antenna, v: t('9,1 × 7,6 m dizi, dakikada 0,5–8 tur', '9.1 × 7.6 m array, 0.5–8 turns a minute') },
      { k: K.built, v: t('Yaklaşık 33 istasyon', 'About 33 stations') },
    ],
    sections: [
      {
        h: t('Sopley’den Durrington’a', 'From Sopley to Durrington'),
        p: [
          t(
            'Öncül Type 8 seti, 1940 Noel’inde RAF Sopley’de 10 deneme önlemesinin 9’unu başarıyla yönetti. Mayıs 1941’de gece önlemelerinin başarı oranı yükselirken Luftwaffe Blitz’i bitirdi.',
            'Its forerunner, the Type 8 set at RAF Sopley, successfully directed 9 out of 10 trial interceptions on Christmas Day 1940. The Luftwaffe called off the Blitz at the end of May 1941, just as the night interception rate was rising.',
          ),
          t(
            'Type 7 ilk kez 9/10 Haziran 1942 gecesi RAF Durrington’da hizmete girdi; ertesi gece Wight Adası açıklarında mayın döşeyen uçaklar düşürüldü. Ağ 1944’te 33 istasyonla tamamlandı.',
            'The Type 7 first went into service at RAF Durrington on the night of 9/10 June 1942, and the next night aircraft laying mines off the Isle of Wight were shot down. The network was completed with 33 stations in 1944.',
          ),
        ],
      },
      {
        h: t('Şerit ve sonrası', 'Chaff and after'),
        p: [
          t(
            'Almanlar şeridi (Düppel) ilk kez 7/8 Ekim 1943 gecesi Neatishead’e karşı kullandı: ekranda 200 uçaklık bir akın toplanıyor gibi görünüyordu. Operatörler zamanla bu deseni tanımayı öğrendi.',
            'The Germans first used chaff (Düppel) against Neatishead on the night of 7/8 October 1943: a raid of 200 aircraft seemed to be forming on the screen. In time the operators learned to recognise the pattern.',
          ),
          t(
            'Savaştan sonra ROTOR ağında yerini çok daha güçlü AMES Type 80 aldı; birkaç Type 7, 1960’lardaki Linesman/Mediator programına dek yedek olarak kaldı.',
            'After the war the much more capable AMES Type 80 replaced it in the ROTOR network; a few Type 7s stayed on as backups until the Linesman/Mediator programme of the 1960s.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda sık döner ve yüksekliği isabetle ölçer: yer kontrollü önlemede avcılar hedefin irtifasına yönlendirilir. Anteni alçak olduğundan alçak uçağı ancak yakından görür; menzili uzun menzilli radarlardan kısadır.',
        'In the game it turns often and measures height accurately, so ground-controlled interception sends fighters to the target’s altitude. With its antenna low, it sees low flyers only up close, and its range is shorter than the long-range radars’.',
      ),
    ],
  },
  {
    id: 'wassermann',
    name: t('FuMG 402 Wassermann', 'FuMG 402 Wassermann'),
    summary: t(
      'Freya’nın elektroniğini dev bir antenle dönen direğe taşıyan Alman uzun menzilli radarı: 6 km’deki uçağı 190 km’den gördü.',
      'The German long-range radar that put Freya’s electronics behind a huge antenna on a rotating mast: it saw an aircraft at 6 km height from 190 km.',
    ),
    lead: t(
      'Wassermann, Theodor Schultes yönetiminde 1942’de geliştirilmeye başlanan Alman uzun menzilli erken ihbar radarıdır. Freya’nın elektroniği değiştirilmeden kullanıldı; menzil, kerteriz ve yükseklik ölçümü yeni ve çok büyük bir anten dizisinden geldi. En yaygın iki sürümden Wassermann L dört Freya dizisini 40 m’lik dönen bir kafes direğe, Wassermann S ise sekiz diziyi 60 m’lik boru direğe yerleştirdi.',
      'Wassermann is the German long-range early-warning radar whose development began in 1942 under Theodor Schultes. Freya’s electronics were used unchanged; the range, bearing and height finding came from a new and very large antenna array. Of the two main versions, the Wassermann L put four Freya arrays on a 40 m rotating lattice mast and the Wassermann S eight arrays on a 60 m tubular mast.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Theodor Schultes yönetiminde geliştirildi', 'Developed under Theodor Schultes') },
      { k: K.service, v: t('1942 (geliştirme)', '1942 (development)') },
      { k: K.freq, v: t('120–150 MHz', '120–150 MHz') },
      { k: K.power, v: t('100 kW', '100 kW') },
      { k: K.range, v: t('En çok 300 km; 6.000 m’deki uçak 190 km, 50 m’deki 35 km', 'Up to 300 km; an aircraft at 6,000 m from 190 km, one at 50 m from 35 km') },
      { k: K.antenna, v: t('L: 40 m kafes direkte dört Freya dizisi; S: 60 m boru direkte sekiz dizi; 30–60 t', 'L: four Freya arrays on a 40 m lattice mast; S: eight arrays on a 60 m tubular mast; 30–60 t') },
    ],
    sections: [
      {
        h: t('Freya’dan Wassermann’a', 'From Freya to Wassermann'),
        p: [
          t(
            'Freya uzağı görüyordu ama hedefin yüksekliğini veremiyordu. Wassermann aynı vericiyi ve alıcıyı korudu; Freya dizilerini üst üste dizip yüksek bir direğe çıkarmak hem menzili artırdı hem de yükseklik ölçümünü mümkün kıldı. Yedi sürümü geliştirildi.',
            'Freya saw far but could not give a target’s height. Wassermann kept the same transmitter and receiver; stacking Freya arrays on a tall mast both extended the range and made height finding possible. Seven versions were developed.',
          ),
          t(
            'Ölçümleri Freya’dan çok daha isabetliydi: menzilde ±300 m, kerterizde ±¼°, yükseklik açısında ±¾°. Karıştırmaya karşı üç ayrı frekans bandında çalışabiliyordu. Hollanda’da Bergen aan Zee’deki istasyon 1943’te fotoğraflandı.',
            'Its measurements were far more accurate than Freya’s: ±300 m in range, ±¼° in bearing and ±¾° in elevation. To resist jamming it could work in three separate frequency bands. The station at Bergen aan Zee in the Netherlands was photographed in 1943.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda anteni yerden yaklaşık 22 m yüksekte olduğu için alçak uçağı Freya’dan çok daha uzaktan görür; menzil, kerteriz ve yüksekliği isabetle ölçer. Direği dört gergi teliyle uzaktan seçilir.',
        'In the game its antenna is about 22 m above the ground, so it sees low flyers from much farther than Freya; it measures range, bearing and height accurately. Its mast and four guy wires stand out from a distance.',
      ),
    ],
  },
  {
    id: 'mew',
    name: t('AN/CPS-1 MEW', 'AN/CPS-1 MEW'),
    summary: t(
      'MIT Radyasyon Laboratuvarı’nın mikrodalga erken ihbar radarı: Normandiya’da, V-1 uçan bombalarına karşı ve Saipan’da kullanıldı.',
      'The MIT Radiation Laboratory’s microwave early-warning radar: used in Normandy, against V-1 flying bombs and on Saipan.',
    ),
    lead: t(
      'AN/CPS-1, kısaca MEW (Microwave Early Warning), Luis W. Alvarez yönetimindeki MIT Radyasyon Laboratuvarı ekibinin geliştirdiği mikrodalga erken ihbar radarıdır. 3.200 MHz’te (yaklaşık 10 cm) çalışır; yarıklı dalga kılavuzunun önündeki silindirik yansıtıcı yatayda çok dar bir hüzme verir. İlk set 1943 yazında tamamlandı ve Ocak 1944’te İngiltere’ye gönderildi.',
      'The AN/CPS-1, MEW for short (Microwave Early Warning), is the microwave early-warning radar developed by the MIT Radiation Laboratory team led by Luis W. Alvarez. It works at 3,200 MHz (about 10 cm); a cylindrical reflector in front of a slotted waveguide gives a very narrow beam in the horizontal. The first set was completed in the summer of 1943 and shipped to England in January 1944.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.maker, v: t('MIT Radyasyon Laboratuvarı (Luis W. Alvarez)', 'MIT Radiation Laboratory (Luis W. Alvarez)') },
      { k: K.service, v: t('1944 (ilk set 1943 yazı)', '1944 (first set summer 1943)') },
      { k: K.freq, v: t('3.200 MHz (S bandı)', '3,200 MHz (S band)') },
      { k: K.range, v: t('320 km (200 mil)', '320 km (200 miles)') },
      { k: K.antenna, v: t('Yarıklı dalga kılavuzu ve silindirik yansıtıcı, dakikada 10 tur', 'Slotted waveguide and cylindrical reflector, 10 turns a minute') },
    ],
    sections: [
      {
        h: t('Normandiya ve V-1’ler', 'Normandy and the V-1s'),
        p: [
          t(
            '5 Haziran 1944 akşamı operatörler Normandiya çıkarmasını radar ekranının zaman atlamalı fotoğraflarıyla kaydetti. İkinci bir set 12 Haziran 1944’te Omaha Plajı’na çıkarıldı ve AMES Type 13 yükseklik ölçerleriyle birlikte avcı yönlendirme ve önlemede kullanıldı.',
            'On the evening of 5 June 1944 its operators recorded the Normandy landings with time-lapse photographs of the radar screen. A second set was landed on Omaha Beach on 12 June 1944 and used for fighter control and interception together with AMES Type 13 height finders.',
          ),
          t(
            'Temmuz 1944 başında Hastings’e taşınıp V-1 uçan bombalarını izledi. Bombalar hep alçaktan uçtuğu için radarın yükseklik ölçememesi sorun olmadı.',
            'In early July 1944 it was moved to Hastings to track V-1 flying bombs. Since the bombs always flew low, the radar’s lack of height finding did not matter.',
          ),
        ],
      },
      {
        h: t('Pasifik ve sonrası', 'The Pacific and after'),
        p: [
          t(
            'Bir set 21 Eylül 1944’te Saipan’a gönderildi ve 1945 yılbaşına dek Tapochau Dağı’na taşındı; 3 Ocak 1945’te 200 km’den bir akını gördü ve akın önlendi.',
            'One set was sent to Saipan on 21 September 1944 and moved up Mount Tapochau by New Year 1945; on 3 January 1945 it detected a raid at 200 km, and the raid was intercepted.',
          ),
          t(
            'Savaştan sonra Güney Kore’ye kuruldu; ABD sivil havacılığı da onu benimsedi ve MEW, ABD sivil hava yollarında uçak izleyen ilk radar oldu.',
            'After the war it was deployed to South Korea, and US civil aviation adopted it: the MEW became the first radar to track aircraft on US civil airways.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda en uzağı gören ve en sık dönen radardır. Mikrodalga hüzmesi ufka çok yakın taradığı için alçak uçağı da ufka kadar görür. Yükseklik ölçemez; çevirmesi en pahalı sistemdir.',
        'In the game it sees farthest and turns most often. Its microwave beam scans very close to the horizon, so it sees low flyers right out to the horizon. It cannot measure height, and it is the most expensive system to install.',
      ),
    ],
  },
];
