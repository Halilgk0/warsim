// Ansiklopedi makaleleri: hava savunma silahları (uçaksavar topları), oyundaki sırayla (airDefense AA_WEAPON_ORDER).
// Ülke, yıl, sınıf ve "Oyunda" bölümünün sayıları silah tablosundan (sim/structures/aaWeapons.ts) gelir; burada yalnız elle yazılan
// metin durur. Tarih ve sayılar yaygın kaynaklarla uyuşmalı; emin olunmayan bilgi yazılmaz, aralıkla ya da "yaklaşık" ile verilir.

import type { AAWeaponId } from '../../sim/structures/aaWeapons';
import { t, type Tx } from '../tur';

export interface GunArticle {
  id: AAWeaponId;
  /** Sayfa ve kart başlığı (Türkçede ondalık virgül: 8,8 cm). */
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
  round: t('Fişek', 'Cartridge'),
  shell: t('Mermi', 'Projectile'),
  mv: t('Namlu hızı', 'Muzzle velocity'),
  rate: t('Atış hızı', 'Rate of fire'),
  feed: t('Besleme', 'Feed'),
  ceiling: t('Tavan', 'Ceiling'),
  crew: t('Mürettebat', 'Crew'),
  built: t('Üretim', 'Number built'),
};

export const GUN_ARTICLES: GunArticle[] = [
  {
    id: 'mg',
    name: t('M2 Browning 12,7 mm', 'M2 Browning 12.7 mm'),
    summary: t(
      'Su soğutmalı .50 kalibre ağır makineli: savaşın başında ABD gemilerinin ve üslerinin yakın hava savunmasıydı.',
      'The water-cooled .50 calibre heavy machine gun: the close-in air defence of US ships and bases early in the war.',
    ),
    lead: t(
      'M2 Browning, John M. Browning’in Birinci Dünya Savaşı’nın sonunda geliştirdiği 12,7 mm’lik (.50 kalibre) ağır makinelinin 1933’te kabul edilen biçimidir. Aynı mekanizma su soğutmalı namluyla uçaksavar, ağır namluyla piyade ve araç, hafif namluyla uçak silahı olarak üretildi. Su soğutmalı uçaksavar biçimi kayışla beslenip uzun seriler atabildiği için savaşın başında ABD gemilerinin ve hava üslerinin yakın hava savunma silahıydı.',
      'The M2 Browning is the 1933 form of the 12.7 mm (.50 calibre) heavy machine gun that John M. Browning developed at the end of the First World War. The same mechanism was built with a water-cooled barrel as an anti-aircraft gun, with a heavy barrel for infantry and vehicles, and with a light barrel as an aircraft gun. Because the water-cooled anti-aircraft version was belt-fed and could fire long bursts, it was the close-in air defence weapon of US ships and air bases at the start of the war.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.maker, v: t('John M. Browning (M1921); 1933’te M2 olarak yeniden düzenlendi', 'John M. Browning (M1921); reworked as the M2 in 1933') },
      { k: K.round, v: t('12,7 × 99 mm (.50 BMG)', '12.7 × 99 mm (.50 BMG)') },
      { k: K.rate, v: t('Su soğutmalı uçaksavar biçiminde dakikada yaklaşık 450–600', 'About 450–600 rounds per minute in the water-cooled anti-aircraft form') },
      { k: K.feed, v: t('Kayış', 'Belt') },
    ],
    sections: [
      {
        h: t('Büyütülmüş bir Browning', 'A scaled-up Browning'),
        p: [
          t(
            'Birinci Dünya Savaşı’nda tanklar ve uçaklar ortaya çıkınca ABD ordusu tüfek mermisinden çok daha güçlü bir makineli istedi. Browning, kendi .30 kalibre makinelisinin mekanizmasını büyüttü; fişek de .30-06’nın büyütülmüş bir biçimiydi. İlk sürüm, su soğutmalı M1921 oldu.',
            'When tanks and aircraft appeared in the First World War, the US Army wanted a machine gun far more powerful than a rifle-calibre weapon. Browning scaled up the mechanism of his own .30 calibre machine gun, and the cartridge was a scaled-up form of the .30-06. The first version was the water-cooled M1921.',
          ),
          t(
            'Browning 1926’da öldü. Sonraki yıllarda tasarım, aynı gövdenin su soğutmalı, ağır namlulu ya da uçak silahı olarak kurulabileceği biçimde yeniden düzenlendi ve 1933’te M2 adıyla kabul edildi. Ağır namlulu M2HB bugün de dünyanın birçok ordusunda kullanılmaktadır.',
            'Browning died in 1926. In the following years the design was reworked so that the same receiver could be set up as a water-cooled gun, a heavy-barrel gun or an aircraft gun, and it was adopted as the M2 in 1933. The heavy-barrel M2HB is still in service with many armies today.',
          ),
        ],
      },
      {
        h: t('Gemilerde ve karada', 'At sea and on land'),
        p: [
          t(
            'Savaşın başında ABD donanmasının birçok gemisi yakın hava savunması için su soğutmalı .50 kalibre makineliler taşıyordu. 1942’deki çatışmalar bu makinelilerin menzilinin ve vuruş gücünün modern uçaklara yetmediğini gösterdi; gemilerde yerlerini büyük ölçüde Oerlikon 20 mm ve Bofors 40 mm toplar aldı.',
            'At the start of the war many US Navy ships carried water-cooled .50 calibre machine guns for close-in air defence. The fighting of 1942 showed that their range and hitting power were not enough against modern aircraft, and on ships they were largely replaced by Oerlikon 20 mm and Bofors 40 mm guns.',
          ),
          t(
            'Karada ise .50 kalibre savaş boyunca hafif hava savunmasının parçası kaldı. Dört ağır namlulu M2’yi elektrikli bir kulede birleştiren M45 dörtlü kule, M16 yarı paletli araçlara takıldı ve alçaktan saldıran uçaklara karşı kullanıldı; yer hedeflerine karşı da çok etkiliydi.',
            'On land the .50 calibre remained part of light air defence throughout the war. The M45 quad mount, which combined four heavy-barrel M2s in a powered turret, was fitted to M16 half-tracks and used against low-flying attackers; it was also very effective against ground targets.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda başlangıçtaki hafif silahtır. Kayışla beslendiği için hiç durmadan atar ve namlusu hızlı döner; ama küçük mermisi kendini imha etmez, yalnız doğrudan isabetle hasar verir ve zırhlı taarruz uçağına az işler.',
        'In the game it is the starting light weapon. Being belt-fed, it fires without pause and swings quickly, but its small bullet does not self-destruct, only damages with a direct hit and does little to an armoured attacker.',
      ),
    ],
  },
  {
    id: 'dshk',
    name: t('DŞK 12,7 mm', 'DShK 12.7 mm'),
    summary: t(
      'Sovyetlerin ağır makinelisi: uçaksavar mevzisinde tekerlekli lafeti üç ayaklı bir sehpaya dönüşür, nişancı omuz desteğine yaslanıp onu elle çevirir.',
      'The Soviet heavy machine gun: in an anti-aircraft position its wheeled mount becomes a three-legged tripod, and the gunner leans into a shoulder rest to swing it by hand.',
    ),
    lead: t(
      'DŞK, Vasiliy Degtyaryov’un 12,7 mm’lik makinelisine Georgiy Şpagin’in döner kayış besleyicisi eklenerek doğdu ve 26 Şubat 1939’da “1938 modeli” adıyla kabul edildi. Kolesnikov’un tekerlekli, kalkanlı lafetiyle bir piyade silahıydı; uçaksavar mevzisinde tekerlekler ve kalkan sökülür, ön ayaklar açılır ve lafet üç ayaklı bir sehpaya dönüşürdü. Kızıl Ordu’nun asıl ağır makinelisi oldu; 1946’da sadeleştirilen DŞKM biçimiyle onlarca yıl kullanıldı. Askerler arasında “Duşka” diye anılır.',
      'The DShK was born when Georgy Shpagin’s rotary belt feed was added to Vasily Degtyaryov’s 12.7 mm machine gun, and it was adopted on 26 February 1939 as the “model 1938”. On Kolesnikov’s wheeled, shielded mount it was an infantry weapon; in an anti-aircraft position the wheels and shield came off, the front legs swung out and the mount became a three-legged tripod. It became the Red Army’s main heavy machine gun and, in the simplified DShKM form of 1946, stayed in service for decades. Soldiers call it “Dushka”.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.maker, v: t('Vasiliy Degtyaryov (silah), Georgiy Şpagin (kayış besleyici)', 'Vasily Degtyaryov (gun), Georgy Shpagin (belt feed)') },
      { k: K.service, v: t('26 Şubat 1939’da “1938 modeli” olarak kabul edildi', 'Adopted on 26 February 1939 as the “model 1938”') },
      { k: K.round, v: t('12,7 × 108 mm', '12.7 × 108 mm') },
      { k: K.rate, v: t('Dakikada 540–600 (seri)', '540–600 rounds per minute (cyclic)') },
      { k: K.feed, v: t('50 mermilik kayış, kutuda', '50-round belt in a box') },
      { k: K.crew, v: t('Uçaksavar mevzisinde 3', '3 in an anti-aircraft position') },
      { k: K.built, v: t('1945’e dek yaklaşık 9.000', 'About 9,000 by 1945') },
    ],
    sections: [
      {
        h: t('Tamburdan kayışa', 'From drum to belt'),
        p: [
          t(
            'Degtyaryov’un 1930’ların başında geliştirdiği DK makinelisi 30 mermilik tamburla besleniyordu. Tamburlar ağırdı ve pratik atış hızı düşüktü; silah ancak az sayıda üretildi.',
            'Degtyaryov’s DK machine gun of the early 1930s was fed from a 30-round drum. The drums were heavy and the practical rate of fire was low, so only small numbers were built.',
          ),
          t(
            'Şpagin 1930’ların sonunda silahın üstüne oturan, kayıştaki mermileri dönen bir silindirle çekip namluya veren bir besleyici tasarladı. Silah böylece 50 mermilik kayışlarla uzun seri atabildi ve DŞK adıyla kabul edildi. Kayış, silaha takılan bir kutunun içinde durur.',
            'In the late 1930s Shpagin designed a feed unit that sat on top of the gun, its rotating cylinder pulling the rounds out of a belt and passing them to the chamber. The gun could now fire long bursts from 50-round belts and was adopted as the DShK. The belt sits in a box fitted to the gun.',
          ),
        ],
      },
      {
        h: t('Sehpada uçaksavar', 'Anti-aircraft on a tripod'),
        p: [
          t(
            'Uçaksavar mevzisinde silah tam tur döner ve 80° dolayına kadar yükselir. Ateşte kilitler açılır; nişancı tutamaklardan tutup omuz desteğine yaslanarak silahı serbestçe çevirir ve halka nişangâhla uçağın önüne nişan alır. El kitabı silahın uçaklara karşı etkili menzilini 1.600 m olarak verir. Mürettebat üç kişidir: nişancı, nişangâhı ayarlayan ikinci nişancı ve cephaneci.',
            'In an anti-aircraft position the gun turns through a full circle and elevates to about 80°. For firing the clamps are released; holding the grips and leaning into the shoulder rest, the gunner swings the gun freely and aims ahead of the aircraft with a ring sight. The manual gives its effective range against aircraft as 1,600 m. The crew is three: the gunner, a second number who sets the sight, and an ammunition number.',
          ),
          t(
            '1941’de her tüfek tümeninde uçaksavar olarak dokuz DŞK vardı; hava savunma tümenlerinde de 37 mm’lik ve 85 mm’lik topların yanında en alçak katmanı korurdu. Kamyonlara ikiz olarak, zırhlı trenlere ve gemilere kaidelerle de kuruldu. 1950’lerin başında da Sovyet ordusunun standart uçaksavar makinelisiydi ve özellikle dalış yapan ve alçaktan uçan uçaklara karşı kullanılıyordu.',
            'In 1941 every rifle division had nine DShKs as anti-aircraft weapons, and in the air defence divisions they covered the lowest layer alongside 37 mm and 85 mm guns. They were also mounted in pairs on lorries and on pedestal mounts on armoured trains and ships. In the early 1950s it was still the Soviet army’s standard anti-aircraft machine gun, used above all against diving and low-flying aircraft.',
          ),
        ],
      },
      {
        h: t('DŞKM', 'The DShKM'),
        p: [
          t(
            '1946’da kabul edilen DŞKM’de döner besleyicinin yerini daha küçük, kaydırmalı bir besleyici aldı ve namlunun bağlantısı değişti. Bu biçim Çin’de Type 54 adıyla kopyalandı ve kamyon kasalarından tank taretlerine kadar birçok yerde onlarca yıl kullanıldı.',
            'On the DShKM, adopted in 1946, the rotary feed was replaced by a smaller sliding feed and the barrel fastening was changed. This version was copied in China as the Type 54 and was used for decades on everything from lorry beds to tank turrets.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda hafif sınıfın en ucuz silahıdır. Nişancı onu elle çevirdiği için çok çabuk döner; ama 50’lik kayışı beş saniyede biter ve kutu değiştirilirken birkaç saniye susar, bu yüzden M2 kadar uzun seri atamaz. Küçük mermisi kendini imha etmez, yalnız doğrudan isabetle hasar verir ve zırhlı taarruz uçağına az işler.',
        'In the game it is the cheapest weapon of the light class. The gunner swings it by hand, so it turns very quickly, but its 50-round belt runs out in about five seconds and it falls silent for a few seconds while the box is changed, so it cannot fire bursts as long as the M2’s. Its small bullet does not self-destruct, damages only with a direct hit and does little to an armoured attacker.',
      ),
    ],
  },
  {
    id: 'aa20',
    name: t('2 cm Flak 38', '2 cm Flak 38'),
    summary: t(
      'Almanların en çok kullandığı hafif uçaksavar topu: 20’lik şarjörü üç saniyede boşaltır.',
      'Germany’s most widely used light anti-aircraft gun: it empties its 20-round magazine in three seconds.',
    ),
    lead: t(
      '2 cm Flak 38, Mauser’in geliştirdiği 20 mm’lik Alman hafif uçaksavar topudur. Daha yavaş atan 2 cm Flak 30’un yerine geçti; aynı mermiyi ve şarjörü kullanırken atış hızı neredeyse iki katına çıktı. Savaş boyunca Alman kara ordusunun, Luftwaffe’nin ve donanmanın en yaygın hafif uçaksavar silahı oldu; dörtlü biçimi Flakvierling 38 de bu topun dört namlusudur.',
      'The 2 cm Flak 38 is the 20 mm German light anti-aircraft gun developed by Mauser. It replaced the slower-firing 2 cm Flak 30; using the same ammunition and magazine, it almost doubled the rate of fire. Throughout the war it was the most common light anti-aircraft weapon of the German army, the Luftwaffe and the navy, and its quadruple form, the Flakvierling 38, is four of these guns.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Mauser', 'Mauser') },
      { k: K.service, v: t('1939’dan itibaren', 'From 1939') },
      { k: K.round, v: t('20 × 138 mm B', '20 × 138 mm B') },
      { k: K.rate, v: t('Dakikada 420–480 (seri), yaklaşık 180–220 (pratik)', '420–480 rounds per minute (cyclic), about 180–220 (practical)') },
      { k: K.feed, v: t('20 mermilik şarjör', '20-round magazine') },
    ],
    sections: [
      {
        h: t('Flak 30’dan Flak 38’e', 'From Flak 30 to Flak 38'),
        p: [
          t(
            'Rheinmetall’in 2 cm Flak 30’u 1930’ların ortasında hizmete girmiş ve İspanya İç Savaşı’nda Kondor Lejyonu’yla kullanılmıştı. Güvenilirdi ama dakikada 300 dolayındaki atış hızı, giderek hızlanan uçaklara karşı yetersiz kalıyordu.',
            'Rheinmetall’s 2 cm Flak 30 entered service in the mid-1930s and was used by the Condor Legion in the Spanish Civil War. It was reliable, but its rate of fire of about 300 rounds a minute was too low against ever faster aircraft.',
          ),
          t(
            'Mauser’in Flak 38’i aynı fişeği, aynı 20’lik şarjörü ve benzer bir lafeti kullanırken mekanizması daha hafif ve hızlıydı. Böylece ordunun elindeki mühimmat ve eğitim değişmeden ateş gücü arttı.',
            'Mauser’s Flak 38 used the same cartridge, the same 20-round magazine and a similar mount, but its mechanism was lighter and faster. Firepower rose without changing the army’s ammunition or training.',
          ),
        ],
      },
      {
        h: t('Her yerde bir 20 mm', 'A 20 mm everywhere'),
        p: [
          t(
            'Flak 38 çekili lafetiyle taşındı; yarı paletli araçlara, kamyonlara, demiryolu vagonlarına, gemilere ve sabit mevzilere de kuruldu. Alçaktan gelen avcı ve taarruz uçaklarına karşı ilk savunma hattıydı; çoğu zaman yer hedeflerine karşı da kullanıldı.',
            'The Flak 38 was moved on a towed mount and was also fitted to half-tracks, lorries, railway wagons, ships and fixed positions. It was the first line of defence against low-flying fighters and attack aircraft, and it was often turned on ground targets too.',
          ),
          t(
            'Savaş ilerledikçe 20 mm’lik merminin, Il-2 gibi zırhlı taarruz uçaklarına ve ağırlaşan avcı-bombardıman uçaklarına karşı gücü yetersiz kaldı. Almanlar bu yüzden dörtlü Flakvierling’e ve 3,7 cm’lik toplara daha çok yaslandı.',
            'As the war went on, the 20 mm shell proved too weak against armoured attackers such as the Il-2 and ever heavier fighter-bombers. The Germans therefore leaned more on the quadruple Flakvierling and on 3.7 cm guns.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 20’lik şarjörünü üç saniyeden kısa sürede boşaltır, sonra mürettebat şarjör değiştirirken ateş durur. İzli mermisi 6 saniyede, yaklaşık 2,2 km’de kendini imha eder; yalnız doğrudan isabetle hasar verir.',
        'In the game it empties its 20-round magazine in under three seconds, then stops firing while the crew changes it. Its tracer self-destructs after 6 seconds, at about 2.2 km, and only damages with a direct hit.',
      ),
    ],
  },
  {
    id: 'oerlikon',
    name: t('Oerlikon 20 mm', 'Oerlikon 20 mm'),
    summary: t(
      'İsviçre tasarımı 20 mm: İngiliz ve Amerikan donanmalarının standart yakın savunma topu oldu.',
      'The Swiss-designed 20 mm that became the standard close-in gun of the British and American navies.',
    ),
    lead: t(
      'Oerlikon 20 mm, kökeni Birinci Dünya Savaşı’ndaki Alman Becker topuna dayanan ve İsviçreli Oerlikon şirketinin geliştirdiği otomatik toptur. İkinci Dünya Savaşı’nda İngiliz Kraliyet Donanması’nın ve ABD donanmasının standart yakın hava savunma topu oldu; ABD’de ve Birleşik Krallık’ta lisansla on binlercesi üretildi. Dış güç gerektirmeden neredeyse her güverteye kurulabiliyordu.',
      'The Oerlikon 20 mm is an automatic cannon developed by the Swiss firm Oerlikon, with roots in the German Becker cannon of the First World War. In the Second World War it became the standard close-in air defence gun of the Royal Navy and the US Navy, and tens of thousands were built under licence in the United States and Britain. Needing no external power, it could be mounted on almost any deck.',
    ),
    facts: [
      { k: K.country, v: t('İsviçre (tasarım); lisansla ABD ve Birleşik Krallık', 'Switzerland (design); under licence in the USA and Britain') },
      { k: K.maker, v: t('Oerlikon (Becker topundan geliştirildi)', 'Oerlikon (developed from the Becker cannon)') },
      { k: K.round, v: t('20 × 110 mm RB', '20 × 110 mm RB') },
      { k: K.rate, v: t('Dakikada yaklaşık 450 (seri)', 'About 450 rounds per minute (cyclic)') },
      { k: K.feed, v: t('60 mermilik tambur', '60-round drum') },
    ],
    sections: [
      {
        h: t('Becker’den Oerlikon’a', 'From Becker to Oerlikon'),
        p: [
          t(
            'Almanya’da Reinhold Becker’in tasarladığı 20 mm’lik top Birinci Dünya Savaşı’nın sonunda bazı uçaklarda kullanıldı. Savaştan sonra Versay Antlaşması Almanya’nın bu tür silah üretmesini kısıtlayınca haklar İsviçre’ye geçti ve tasarım Oerlikon’da geliştirildi.',
            'The 20 mm cannon designed by Reinhold Becker in Germany was used in some aircraft at the end of the First World War. After the war, when the Treaty of Versailles restricted German production of such weapons, the rights passed to Switzerland and the design was developed further at Oerlikon.',
          ),
          t(
            'Silah, geri tepen kütlenin mermiyi ateşleyip mekanizmayı çalıştırdığı basit bir düzenle çalışıyordu. Hafifti, az parçalıydı ve elektrik ya da hidrolik güç istemiyordu.',
            'The gun worked on a simple blowback principle, in which the recoiling mass fired the round and cycled the mechanism. It was light, had few parts and needed no electric or hydraulic power.',
          ),
        ],
      },
      {
        h: t('Donanmaların topu', 'The navies’ gun'),
        p: [
          t(
            'Kraliyet Donanması savaşın başında Oerlikon’u benimsedi; ABD donanması da 1941’den itibaren gemilerindeki .50 kalibre makinelilerin yerine bu topu takmaya başladı. Nişancı omuz desteklerine yaslanır, topu gövdesiyle çevirir ve doğrudan nişangâhtan bakarak ateş ederdi.',
            'The Royal Navy adopted the Oerlikon early in the war, and from 1941 the US Navy began fitting it to its ships in place of .50 calibre machine guns. The gunner leaned into the shoulder rests, swung the gun with his body and fired looking straight through the sight.',
          ),
          t(
            'Savaşın sonlarında, özellikle kamikaze saldırılarına karşı, 20 mm’lik merminin dalışa geçmiş bir uçağı durdurmaya yetmediği görüldü; gemilerde ağırlık giderek Bofors 40 mm’ye kaydı. Oerlikon yine de savaş boyunca en kalabalık gemi uçaksavar silahlarından biri olarak kaldı.',
            'Late in the war, especially against kamikaze attacks, the 20 mm shell proved unable to stop an aircraft already in its dive, and ships increasingly relied on the Bofors 40 mm. Even so, the Oerlikon remained one of the most numerous shipboard anti-aircraft weapons throughout the war.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda nişancı topu elle çevirdiği için çabuk döner. 60’lık tamburu Flak 38’in şarjöründen uzun seri attırır; ama izli mermisi daha yakında, yaklaşık 1,9 km’ye kadar işe yarar ve yalnız doğrudan isabetle hasar verir.',
        'In the game the gunner swings it by hand, so it turns quickly. Its 60-round drum gives longer bursts than the Flak 38 magazine, but its tracer is useful only to about 1.9 km and it only damages with a direct hit.',
      ),
    ],
  },
  {
    id: 'mg4',
    name: t('M45 Quadmount', 'M45 Quadmount'),
    summary: t(
      'Dört M2 Browning’i elektrikli bir tarette birleştiren Amerikan uçaksavarı: kısa menzilde yoğun bir ateş perdesi.',
      'An American mount that joined four M2 Brownings in an electric turret: a dense curtain of fire at short range.',
    ),
    lead: t(
      'M45 Quadmount, ABD ordusunun İkinci Dünya Savaşı’ndaki dört namlulu ağır makineli uçaksavarıdır. Maxson şirketinin geliştirdiği elektrikli tarette iki yanda ikişer M2 Browning bulunur; nişancı ortada oturur. 1943’te hizmete girdi, M16 yarı paletli aracında ve römork lafetlerde kullanıldı. Alçaktan gelen uçaklara ve yer hedeflerine karşı etkiliydi; Kore Savaşı’nda da hizmet verdi.',
      'The M45 Quadmount was the US Army’s four-barrelled heavy machine gun anti-aircraft mount of the Second World War. The electric turret developed by the Maxson company carries two M2 Brownings on each side, with the gunner sitting in the middle. It entered service in 1943 on the M16 half-track and on towed trailer mounts. It was effective against low-flying aircraft and ground targets, and also served in the Korean War.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.service, v: t('1943', '1943') },
      { k: K.round, v: t('12,7 × 99 mm (.50 BMG)', '12.7 × 99 mm (.50 BMG)') },
      { k: K.rate, v: t('Namlu başına dakikada 450–575', '450–575 rounds per minute per barrel') },
      { k: K.feed, v: t('Her topa 200’lük mermi kutusu', 'A 200-round chest for each gun') },
      { k: K.crew, v: t('Nişancı ve iki doldurucu', 'A gunner and two loaders') },
    ],
    sections: [
      {
        h: t('Elektrikli taret', 'An electric turret'),
        p: [
          t(
            'Taret iki adet 6 voltluk aküyle çalışan elektrik motorlarıyla döner ve yükselir. Nişancı iki tutamakla kumanda eder ve yansıtmalı nişangâhla nişan alır; taret tam tur döner, namlular dikey konuma kadar kalkar. Elle çevrilen topların izleyemediği hızlı ve alçak uçaklara bu sayede yetişebiliyordu.',
            'The turret is traversed and elevated by electric motors running from two 6-volt batteries. The gunner controls it with two handles and aims through a reflector sight; the turret turns through a full circle and the barrels rise to the vertical. This let it keep up with fast, low aircraft that hand-cranked guns could not follow.',
          ),
          t(
            'Dört makineli birlikte dakikada 2.000’i aşan mermi atar. Her topun yanında 200 mermilik bir kutu durur; kutular boşalınca iki doldurucu onları değiştirir.',
            'Together the four guns fire well over 2,000 rounds a minute. Each gun has a 200-round chest beside it; when the chests run dry the two loaders change them.',
          ),
        ],
      },
      {
        h: t('Hızlı ama kısa menzilli', 'Fast but short-ranged'),
        p: [
          t(
            '12,7 mm’lik mermi küçüktür: etkili uçaksavar menzili yaklaşık 1,5 km’dir. Bu yüzden M45, yüksekten geçen bombardıman uçaklarına değil, alçaktan saldıran avcı-bombardıman ve taarruz uçaklarına karşı kullanıldı. Ateş gücü yer hedeflerine karşı da çok etkili olduğu için piyadeyi desteklemekte de kullanıldı.',
            'The 12.7 mm bullet is small: its effective anti-aircraft range is about 1.5 km. So the M45 was used not against bombers passing high overhead but against fighter-bombers and attack aircraft coming in low. Its firepower was also very effective against ground targets, so it was used to support infantry too.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört namlu birlikte, kesintisiz kayışla ateş eder; 800 mermi bitince doldurucular kutuları değiştirir. Taret çok çabuk döndüğü için alçaktan geçen uçağı iyi izler, ama mermisi küçük ve menzili kısadır: zırhlı taarruz uçağına 20 mm kadar işlemez.',
        'In the game the four barrels fire together from belts; when the 800 rounds are spent the loaders change the chests. The turret swings very quickly, so it follows a low pass well, but its bullet is small and its range short: it does far less to an armoured attack aircraft than a 20 mm.',
      ),
    ],
  },
  {
    id: 'aa20j',
    name: t('Type 98 20 mm', 'Type 98 20 mm'),
    summary: t(
      'Japon ordusunun başlıca hafif uçaksavar topu: nişancı omzuyla çevirir, gerektiğinde tanka karşı da ateş eder.',
      'The Japanese army’s main light anti-aircraft gun: swung by the gunner’s shoulder, and fired at tanks when needed.',
    ),
    lead: t(
      'Type 98 20 mm, Japon ordusunun 1945’e dek kullandığı başlıca hafif uçaksavar topudur; adı imparatorluk takviminin 2598 yılından (1938) gelir. Hotchkiss geleneğinden gelen, gaz basıncıyla çalışan bir otomatik toptur. İki ahşap tekerlek üstünde çekilir, atışta tekerlekleri çıkarılınca üç kolunun üstünde her yöne döner. 2.600 kadar üretildi ve ilk kez 1939’da Nomonhan’da çarpıştı.',
      'The Type 98 20 mm was the main light anti-aircraft gun of the Japanese army until 1945; its name comes from the imperial calendar year 2598 (1938). It is a gas-operated automatic cannon in the Hotchkiss tradition. It is towed on two wooden wheels, and with the wheels removed it stands on three legs and turns in every direction. About 2,600 were built, and it first saw action at Nomonhan in 1939.',
    ),
    facts: [
      { k: K.country, v: t('Japonya', 'Japan') },
      { k: K.service, v: t('1938 (1939’da resmen kabul edildi)', '1938 (formally adopted in 1939)') },
      { k: K.round, v: t('20 × 142 mm', '20 × 142 mm') },
      { k: K.shell, v: t('Yaklaşık 0,13 kg (izli parça tesirli mermi)', 'About 0.13 kg (high-explosive tracer)') },
      { k: K.mv, v: t('950 m/sn (ABD belgelerinde yaklaşık 830)', '950 m/s (about 830 in US documents)') },
      { k: K.rate, v: t('Dakikada 300 (seri), 120 (pratik)', '300 rounds per minute (cyclic), 120 (practical)') },
      { k: K.feed, v: t('20 mermilik şarjör', '20-round magazine') },
      { k: K.ceiling, v: t('En büyük yükseklik yaklaşık 3,5 km', 'Maximum height about 3.5 km') },
      { k: K.built, v: t('Yaklaşık 2.600 (kaynaklar 2.500–3.241)', 'About 2,600 (sources give 2,500–3,241)') },
    ],
    sections: [
      {
        h: t('Uçağa ve tanka karşı tek top', 'One gun against aircraft and tanks'),
        p: [
          t(
            'Ordu 1933’te 2 km ve altındaki uçaklara karşı etkili olacak hafif bir top istedi. İlk örnekler 1936’da denendi, tasarım 1938’de yenilendi. Mermisi küçük olduğu için uçağa doğrudan isabet etmesi gerekir; izli mermi hedefi bulamazsa izi söndüğünde kendini imha eder. Zırh delici mermisiyle hafif tanklara karşı da kullanıldı.',
            'In 1933 the army asked for a light gun that would be effective against aircraft at 2 km and below. The first examples were tried in 1936 and the design was revised in 1938. Because its shell is small it has to hit the aircraft directly; if the tracer shell misses, it destroys itself when the tracer burns out. With its armour-piercing round the gun was also used against light tanks.',
          ),
          t(
            'Nişancı kıvrık bir kolun ucundaki koltukta oturur, namluyu küçük bir el çarkıyla yükseltir ve topu omuz desteğiyle iterek çevirir. Dişli kutusu olmadığı için top çabuk döner. Eğitimli bir mürettebat topu üç dakikadan kısa sürede atışa hazırlardı.',
            'The gunner sits on a seat at the end of a curved arm, elevates the barrel with a small handwheel and swings the gun by pushing on a shoulder rest. With no traversing gear in the way it turns quickly. A trained crew could bring the gun into action in under three minutes.',
          ),
        ],
      },
      {
        h: t('Makineli top bölükleri', 'Machine cannon companies'),
        p: [
          t(
            'Toplar dört ya da altı toplu bölüklerde kullanıldı. Bir metrelik telemetreyle ölçülen mesafe topçulara bağırarak bildirilirdi. Mevziler genellikle 4–5 metre çapında, kütük, mercan taşı ya da kum torbasıyla örülmüş alçak çukurlardı.',
            'The guns served in companies of four or six. The range, measured with a one-metre rangefinder, was called out to the gunners. Their positions were usually shallow pits four to five metres across, lined with logs, coral or sandbags.',
          ),
          t(
            'Top savaş boyunca geliştirildi: 1942’de Almanların Flak 30 lafetinden yararlanan Type 2, 1944’te de sabit ayaklı ikiz Type 4 geldi.',
            'The gun was developed throughout the war: the Type 2 of 1942 used a mount based on the German Flak 30, and a twin on a fixed pedestal, the Type 4, followed in 1944.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Japonya’nın ilk topudur. 2 km’ye kadar etkilidir ve nişancı omzuyla çevirdiği için namlusu çabuk döner: alçaktan geçen uçağı Type 96’dan iyi izler. Ama 20’lik şarjörü dört saniyede biter, sonra top altı saniye susar; mermi yalnız doğrudan isabetle hasar verir.',
        'In the game it is Japan’s first gun. It is effective to 2 km, and because the gunner swings it with his shoulder the barrel turns quickly: it follows a low pass better than the Type 96. But its 20-round magazine is empty in four seconds and the gun then falls silent for six; its shell only damages with a direct hit.',
      ),
    ],
  },
  {
    id: 'aa25j',
    name: t('Type 96 25 mm', 'Type 96 25 mm'),
    summary: t(
      'Japon donanmasının standart hafif uçaksavar topu: tekli, ikiz ve üçlü lafetlerle gemilerde ve havaalanlarında kullanıldı.',
      'The Japanese navy’s standard light anti-aircraft gun, used on single, twin and triple mounts on ships and at airfields.',
    ),
    lead: t(
      'Type 96 25 mm, Japon donanmasının 1935’te Fransız Hotchkiss firmasından satın aldığı 25 mm’lik topun Japonya’da üretilen biçimidir; adı imparatorluk takviminin 2596 yılından (1936) gelir. İkiz lafeti 1936’dan, üçlü lafeti 1941’den, tekli lafeti 1943’ten itibaren yapıldı. Japon gemilerinin ve kara üslerinin standart hafif uçaksavar topu oldu; 33.000 kadar üretildi. Karada çoğunlukla havaalanlarının çevresinde, beton kaideli ikiz ve üçlü mevziler hâlinde kullanıldı.',
      'The Type 96 25 mm is the Japanese-built form of the 25 mm gun that the Japanese navy bought from the French firm Hotchkiss in 1935; its name comes from the imperial calendar year 2596 (1936). The twin mount was built from 1936, the triple from 1941 and the single from 1943. It became the standard light anti-aircraft gun of Japanese ships and shore bases, and about 33,000 were made. Ashore it was used mostly around airfields, in twin and triple mounts on concrete bases.',
    ),
    facts: [
      { k: K.country, v: t('Japonya', 'Japan') },
      { k: K.maker, v: t('Hotchkiss 25 mm’den geliştirildi; Japonya’da üretildi', 'Developed from the Hotchkiss 25 mm; built in Japan') },
      { k: K.service, v: t('1936 (ikiz lafet)', '1936 (twin mount)') },
      { k: K.round, v: t('25 × 163 mm', '25 × 163 mm') },
      { k: K.mv, v: t('Yaklaşık 900 m/sn', 'About 900 m/s') },
      { k: K.rate, v: t('Namlu başına dakikada 200–260 (seri), yaklaşık 110 (pratik)', '200–260 rounds per minute per barrel (cyclic), about 110 (practical)') },
      { k: K.feed, v: t('15 mermilik şarjör', '15-round magazine') },
      { k: K.crew, v: t('İkiz lafette 7 (kaynaklar ayrışıyor)', '7 on the twin mount (sources differ)') },
      { k: K.built, v: t('Yaklaşık 33.000', 'About 33,000') },
    ],
    sections: [
      {
        h: t('Hotchkiss’ten Type 96’ya', 'From Hotchkiss to Type 96'),
        p: [
          t(
            'Japon donanması 1930’ların ortasında makinelilerden güçlü bir hafif uçaksavar silahı arıyordu. 1935’te Hotchkiss’in 25 mm’lik topunu satın aldı, onu geliştirerek Type 96 adıyla üretmeye başladı. Top gaz basıncıyla çalışır ve üstten takılan 15 mermilik bir şarjörle beslenir.',
            'In the mid-1930s the Japanese navy was looking for a light anti-aircraft weapon more powerful than machine guns. In 1935 it bought Hotchkiss’s 25 mm gun and developed it into the Type 96. The gun is gas-operated and fed from a 15-round magazine fitted from above.',
          ),
          t(
            'İkiz lafetin iki yanında birer nişancı oturur: soldaki el çarkıyla namluları yükseltir ve ayak pedalıyla ateş eder, sağdaki lafeti çevirir. Her namlunun iki doldurucusu vardır. İki namlu sırayla ateş ettiği için birinin şarjörü değişirken öbürü ateşe devam edebilirdi; yine de 15’lik şarjör pratik atış hızını namlu başına dakikada 110 dolayına düşürüyordu.',
            'On the twin mount a layer sits on each side: the one on the left elevates the barrels with a handwheel and fires with a foot pedal, while the one on the right traverses the mount. Each barrel has two loaders. Because the two barrels fired alternately, one could keep firing while the other’s magazine was changed; even so, the 15-round magazine cut the practical rate to about 110 rounds a minute per barrel.',
          ),
        ],
      },
      {
        h: t('Gemilerde ve havaalanlarında', 'On ships and airfields'),
        p: [
          t(
            'Gemilere giderek daha çok 25 mm’lik namlu eklendi; üretimin üçte ikisine yakını 1944’te yapıldı. Ama lafetler hızlı uçakları izleyecek kadar çabuk dönemiyor, 15’lik şarjör de sık değişiyordu: bir kruvazör Ekim 1944’teki raporunda 25 mermilik şarjör istiyordu.',
            'More and more 25 mm barrels were added to ships, and nearly two thirds of all production came in 1944. But the mounts could not turn fast enough to follow fast aircraft, and the 15-round magazine needed frequent changing: in October 1944 one cruiser’s report asked for 25-round magazines.',
          ),
          t(
            'Karada asıl görevi havaalanlarını korumaktı: ABD belgeleri bu topu havaalanı savunmasının büyük bölümü olarak anlatır ve beton kaideli ikiz ve üçlü mevzilerin genellikle pistlerin çevresinde bulunduğunu yazar. Kara ordusu da bu toplardan bir kısmını kendi birliklerine aldı.',
            'Ashore its main task was guarding airfields: US documents describe it as a major part of airfield defence and note that the twin and triple mounts on concrete bases were usually emplaced around the airstrips. The army also took some of these guns into its own units.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda ikiz lafetiyle yer alır. Mermisi 20 mm’ninkinin iki katı ağırlığındadır ve 3 km’ye kadar ulaşır, sonra kendini imha eder. Ama 15’lik şarjörler sık değişir ve lafet elle çevrildiği için namlular yavaş döner: yakından hızla geçen uçağa yetişemez. Mermi yalnız doğrudan isabetle hasar verir.',
        'In the game it appears on its twin mount. Its shell weighs twice as much as a 20 mm one and reaches 3 km before it self-destructs. But the 15-round magazines need frequent changes and, since the mount is laid by hand, the barrels turn slowly: it cannot keep up with an aircraft crossing close by. The shell only damages with a direct hit.',
      ),
    ],
  },
  {
    id: 'aa20q',
    name: t('2 cm Flakvierling 38', '2 cm Flakvierling 38'),
    summary: t(
      'Tek lafette dört Flak 38: alçaktan gelen taarruz uçağına karşı Almanların en tehlikeli hafif silahı.',
      'Four Flak 38s on one mount: Germany’s most dangerous light weapon against low-flying attackers.',
    ),
    lead: t(
      '2 cm Flakvierling 38, dört 2 cm Flak 38 topunu tek bir lafette birleştiren Alman dörtlü uçaksavar silahıdır. Mauser’in tasarımıdır ve 1940’ta hizmete girdi. Dört namlu birlikte dakikada 1.800’e yakın seri hızla atar; kısa bir seride tek topun dört katı mermiyi havaya gönderir. Alçaktan saldıran avcı-bombardıman ve taarruz uçaklarına karşı Almanların en etkili hafif silahlarından biriydi.',
      'The 2 cm Flakvierling 38 is a German quadruple anti-aircraft weapon that combines four 2 cm Flak 38 guns on a single mount. It was designed by Mauser and entered service in 1940. The four barrels together reach a cyclic rate of nearly 1,800 rounds a minute, sending four times as many shells into the air in a short burst as a single gun. It was one of Germany’s most effective light weapons against low-flying fighter-bombers and attack aircraft.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Mauser', 'Mauser') },
      { k: K.service, v: t('1940', '1940') },
      { k: K.round, v: t('20 × 138 mm B', '20 × 138 mm B') },
      { k: K.rate, v: t('Dakikada yaklaşık 1.800 (dört namlu, seri), 700–800 (pratik)', 'About 1,800 rounds per minute (four barrels, cyclic), 700–800 (practical)') },
      { k: K.feed, v: t('Namlu başına 20 mermilik şarjör', 'A 20-round magazine per barrel') },
    ],
    sections: [
      {
        h: t('Dört namlu, bir nişancı', 'Four barrels, one gunner'),
        p: [
          t(
            'Tek bir 20 mm’nin bir uçağı düşürecek kadar isabet alması zordu; çözüm, aynı nişancının dört topu birlikte yönetmesiydi. Flakvierling’de toplar ikişer ikişer üst üste dizilir, nişancı ortadaki koltuktan hepsini birlikte çevirir ve ateşler. Her top kendi şarjörüyle beslendiği için mürettebat şarjörleri sırayla değiştirerek ateşi sürdürebilirdi.',
            'It was hard for a single 20 mm to score enough hits to bring down an aircraft; the answer was for one gunner to control four guns at once. On the Flakvierling the guns are arranged in pairs, one above the other, and the gunner traverses and fires them all from the central seat. Since each gun had its own magazine, the crew could keep firing by changing magazines in turn.',
          ),
        ],
      },
      {
        h: t('Araçlarda ve gemilerde', 'On vehicles and ships'),
        p: [
          t(
            'Flakvierling çekili lafetinin yanı sıra yarı paletli araçlara, demiryolu uçaksavar vagonlarına, gemilere ve denizaltıların kulelerine kuruldu. 1944’te Panzer IV gövdesi üzerine açık tepeli bir kuleyle yerleştirilerek Flakpanzer IV “Wirbelwind” (kasırga) yapıldı.',
            'Besides its towed mount, the Flakvierling was fitted to half-tracks, railway flak wagons, ships and submarine conning towers. In 1944 it was placed in an open-topped turret on a Panzer IV hull to create the Flakpanzer IV “Wirbelwind” (whirlwind).',
          ),
          t(
            'Müttefik pilotları alçak irtifada en çok bu tür hafif silahlardan kayıp verdi: ağır flakın yetişemediği yükseklikte, birkaç saniyelik yoğun ateş bir taarruz uçağını düşürmeye yetebiliyordu.',
            'Allied pilots suffered many of their low-level losses to light weapons like this: at heights the heavy flak could not cover, a few seconds of dense fire could be enough to bring down an attack aircraft.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört namlu birlikte atar: birkaç saniyelik seride tek Flak 38’in dört katı mermi gönderir. Alçaktan gelen taarruz uçağına karşı en tehlikeli hafif silahtır; izli mermisi Flak 38’inki gibi yaklaşık 2,2 km’de kendini imha eder.',
        'In the game all four barrels fire together, sending four times as many shells as a single Flak 38 in a burst of a few seconds. It is the most dangerous light weapon against low attackers; like the Flak 38, its tracer self-destructs at about 2.2 km.',
      ),
    ],
  },
  {
    id: 'aa37',
    name: t('3,7 cm Flak 36', '3.7 cm Flak 36'),
    summary: t(
      'Alman orta uçaksavar topu: 20 mm’nin yetişemediği, ağır topların hızlı izleyemediği yüksekliği kapatır.',
      'The German medium anti-aircraft gun, covering heights the 20 mm cannot reach and heavy guns cannot track quickly.',
    ),
    lead: t(
      '3,7 cm Flak 36, Rheinmetall’in 37 mm’lik orta uçaksavar topudur. 1935’te hizmete giren Flak 18’in taşıyıcısı ve lafeti yenilenmiş biçimidir. 20 mm’lik topların menzilinin bittiği, ağır topların ise alçakta hızlı geçen uçağı izlemekte zorlandığı orta yükseklik için kullanıldı. Tek bir 37 mm’lik isabet küçük bir uçağı ağır yaralayabiliyordu.',
      'The 3.7 cm Flak 36 is Rheinmetall’s 37 mm medium anti-aircraft gun, a version of the Flak 18 of 1935 with a new carriage and mount. It was used at medium heights, where the range of 20 mm guns ran out and heavy guns struggled to track aircraft passing quickly at low level. A single 37 mm hit could badly damage a small aircraft.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Rheinmetall-Borsig', 'Rheinmetall-Borsig') },
      { k: K.service, v: t('1936 (Flak 18: 1935)', '1936 (Flak 18: 1935)') },
      { k: K.round, v: t('37 × 263 mm B', '37 × 263 mm B') },
      { k: K.rate, v: t('Dakikada yaklaşık 160 (seri), pratikte 80–120', 'About 160 rounds per minute (cyclic), 80–120 in practice') },
      { k: K.feed, v: t('6 mermilik tarak, elle', '6-round clip, hand-fed') },
    ],
    sections: [
      {
        h: t('Orta yükseklik boşluğu', 'The medium-height gap'),
        p: [
          t(
            'Hafif toplar birkaç kilometreden sonra etkisizleşir, ağır toplar ise ağır döner ve zaman tapası ayarlamak için zaman ister. Arada, birkaç yüz metreyle üç-dört kilometre arasında uçan dalış bombardıman ve taarruz uçakları için daha büyük mermili ama yine hızlı atan bir top gerekiyordu.',
            'Light guns become ineffective after a few kilometres, while heavy guns traverse slowly and need time to set their time fuzes. In between, against dive bombers and attack aircraft flying from a few hundred metres to three or four kilometres up, a gun with a bigger shell that still fired quickly was needed.',
          ),
          t(
            'Rheinmetall’in 3,7 cm Flak 18’i bu işi gördü; Flak 36 aynı topu daha yeni bir taşıyıcı ve lafetle, Flak 37 de yeni bir nişangâhla getirdi. Mermiler altışarlık taraklarla elle doldurulurdu; izli mermi belli bir sürenin sonunda kendini imha ederek dost mevzilere düşmezdi.',
            'Rheinmetall’s 3.7 cm Flak 18 filled this role; the Flak 36 brought the same gun with a newer carriage and mount, and the Flak 37 added a new sight. Rounds were hand-loaded in clips of six, and the tracer self-destructed after a set time so that it did not fall on friendly positions.',
          ),
        ],
      },
      {
        h: t('Kullanımı', 'In service'),
        p: [
          t(
            'Flak 36 çekili olarak, yarı paletli araçların üstünde, gemilerde ve sabit mevzilerde kullanıldı. Savaşın sonlarına doğru daha hızlı atan 3,7 cm Flak 43 geldi; ama Flak 36 ve 37 savaşın sonuna kadar hizmette kaldı.',
            'The Flak 36 was used towed, mounted on half-tracks, aboard ships and in fixed positions. Towards the end of the war the faster-firing 3.7 cm Flak 43 arrived, but the Flak 36 and 37 stayed in service until the end.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 6’lık taraklarla elle beslenir. İzli mermisi 4,2 km’de kendini imha eder ve patladığı yerde parça saçar. Orta top olduğu için atış hesaplayıcıdan ve yakınlık tapasından da yararlanır.',
        'In the game it is hand-fed in 6-round clips. Its tracer self-destructs at 4.2 km and scatters splinters where it bursts. As a medium gun it also benefits from the predictor and the proximity fuze.',
      ),
    ],
  },
  {
    id: 'aa37m',
    name: t('37 mm M1A2', '37 mm M1A2'),
    summary: t(
      'ABD ordusunun Bofors’tan önceki orta uçaksavar topu: 10’luk taraklarla ateş kesilmeden beslenir, İngiliz Kerrison hesaplayıcısıyla yönetilirdi.',
      'The US Army’s medium anti-aircraft gun before the Bofors: fed with 10-round clips without a pause in fire and directed by the British Kerrison predictor.',
    ),
    lead: t(
      '37 mm M1A2, ABD ordusunun 1930’ların sonundaki orta uçaksavar topudur. Önce John Browning’in, sonra Colt firmasının katkısıyla geliştirildi; ilk biçimi 1927’de kabul edildi. Oyundaki M3A1 lafetinde, 1940’ın sonundan itibaren İngiliz Kerrison hesaplayıcısı ve namluyu ondan gelen bilgiyle çeviren yağ basınçlı sürme motorları vardı. Daha güçlü Bofors 40 mm 1943 yazında yeterli sayıda üretilince yerini ona bıraktı.',
      'The 37 mm M1A2 was the US Army’s medium anti-aircraft gun of the late 1930s. It was developed with help first from John Browning and then from the Colt company, and its first form was standardized in 1927. The M3A1 carriage modelled in the game carried, from the end of 1940, the British Kerrison predictor and oil-gear drives that laid the gun from its data. Once the more powerful 40 mm Bofors was being built in quantity in the summer of 1943, it took the 37 mm’s place.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.maker, v: t('Watervliet Arsenal (namlu), Colt (mekanizma), Watertown Arsenal (lafet)', 'Watervliet Arsenal (barrels), Colt (mechanisms), Watertown Arsenal (carriages)') },
      { k: K.service, v: t('İlk biçimi 1927’de; M3A1 lafeti 1940’ın sonundan', 'First form 1927; M3A1 carriage from late 1940') },
      { k: K.shell, v: t('0,61 kg (M54 yüksek patlayıcı)', '0.61 kg (M54 high explosive)') },
      { k: K.mv, v: t('Yaklaşık 790 m/sn (2.600 ft/sn)', 'About 790 m/s (2,600 ft/s)') },
      { k: K.rate, v: t('Dakikada 120 (seri)', '120 rounds per minute (cyclic)') },
      { k: K.feed, v: t('10 mermilik tarak', '10-round clip') },
      { k: K.crew, v: t('7; hesaplayıcıda ayrıca 3', '7, plus 3 on the director') },
    ],
    sections: [
      {
        h: t('Yavaş bir geliştirme', 'A slow development'),
        p: [
          t(
            'Top, M3 lafeti, nişan sistemi ve atış kontrol takımıyla birlikte ancak 1938 sonbaharında üretime girdi. Aynı sıralarda kendini imha eden yeni izli mermi geldi; bu mermi namludan erken patlamasın ve namlu daha az aşınsın diye namlu hızı düşürüldü.',
            'The gun went into production with the M3 carriage, its sighting system and its fire-control set only in the autumn of 1938. The new self-destroying tracer ammunition came in at about the same time, and the muzzle velocity was lowered so that it would not burst prematurely and the barrel would wear less.',
          ),
          t(
            '1940’ın sonunda Amerikan nişan ve kontrol sistemi bırakıldı; yerine İngiliz Kerrison hesaplayıcısı ve namluyu ondan gelen bilgiyle çeviren yağ basınçlı sürme motorları kondu. Bu lafetin adı M3A1 oldu. Top iki ayak pedalıyla ateşlenir; bir değiştirme koluyla tam otomatik ya da tek tek atar.',
            'At the end of 1940 the American sighting and control system was dropped in favour of the British Kerrison predictor and oil-gear drives that laid the gun from its data. This carriage became the M3A1. The gun is fired with two foot pedals, and a change lever selects fully automatic or single shots.',
          ),
        ],
      },
      {
        h: t('Kesintisiz besleme', 'Continuous feed'),
        p: [
          t(
            'Mermiler 10’luk taraklarla besleme kutusunun solundan sürülür; boş tarak sağdan çıkar, boş kovanlar aşağı düşer. Yeni tarak ateş kesilmeden sürülebildiği için top uzun seri atabilirdi; asıl sınır namlunun ısınmasıydı: sürekli atışta 50–60 mermiden sonra soğuması gerekiyordu.',
            'Rounds are fed in 10-round clips into the left of the feed box; the empty clip leaves on the right and the spent cases drop below. Because a new clip could be fed without stopping the fire, the gun could fire long bursts; the real limit was barrel heat, as it had to cool after 50–60 rounds of continuous fire.',
          ),
          t(
            'Bir 37 mm ve iki .50 kalibre makineli taşıyan M42 lafeti M15 yarı paletli aracına da kuruldu. Ordu Nisan 1941’de, seri üretime geçince 37 mm’nin yerini alması için Bofors 40 mm’yi benimsedi; bu, 1943 yazında gerçekleşti.',
            'The M42 mount, carrying one 37 mm gun and two .50 calibre machine guns, was also fitted to the M15 half-track. In April 1941 the army adopted the 40 mm Bofors to replace the 37 mm once it was in quantity production, which happened in the summer of 1943.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 10’luk taraklarla beslenir ve dakikada 90 kadar pratik atış yapar. İzli mermisi kendini imha ettiği yerde parça saçar; bir isabeti küçük bir uçağı ağır yaralar. Namlusu 3,7 cm Flak 36’dan yavaş döner. Orta top olarak hesaplayıcıdan ve yakınlık tapasından yararlanır.',
        'In the game it is fed with 10-round clips and fires about 90 aimed rounds a minute. Its tracer scatters splinters where it self-destructs, and one hit badly damages a small aircraft. Its barrel turns more slowly than the 3.7 cm Flak 36’s. As a medium gun it benefits from the predictor and the proximity fuze.',
      ),
    ],
  },
  {
    id: 'aa61k',
    name: t('37 mm 61-K', '37 mm 61-K'),
    summary: t(
      'Bofors’tan türetilen Sovyet orta uçaksavar topu: Kızıl Ordu’nun savaş boyunca en çok kullandığı uçaksavar topu.',
      'A Soviet medium anti-aircraft gun derived from the Bofors: the Red Army’s most widely used anti-aircraft gun of the war.',
    ),
    lead: t(
      '37 mm’lik 61-K (resmî adıyla M1939 37 mm otomatik uçaksavar topu), İsveç’in Bofors 40 mm topu örnek alınarak geliştirilen Sovyet orta uçaksavar topudur. 1939’da kabul edildi ve Sovyetler Birliği’nde 20.000 kadar üretildi. Savaş boyunca Kızıl Ordu’nun ana orta uçaksavarıydı; savaştan sonra da Kore ve Vietnam’da kullanıldı.',
      'The 37 mm 61-K (officially the 37 mm automatic air defense gun M1939) is a Soviet medium anti-aircraft gun developed from Sweden’s Bofors 40 mm. It was adopted in 1939 and about 20,000 were built in the Soviet Union. It was the Red Army’s main medium anti-aircraft gun throughout the war, and was used after the war in Korea and Vietnam.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.service, v: t('1939’da kabul edildi', 'Adopted in 1939') },
      { k: K.shell, v: t('Yaklaşık 0,73 kg parçalı-izli', 'About 0.73 kg fragmentation-tracer') },
      { k: K.mv, v: t('Yaklaşık 880 m/sn', 'About 880 m/s') },
      { k: K.rate, v: t('Dakikada 160–170 seri, pratikte 80', '160–170 rounds per minute cyclic, 80 in practice') },
      { k: K.feed, v: t('5’lik tarak', '5-round clips') },
      { k: K.crew, v: t('8', '8') },
      { k: K.built, v: t('Yaklaşık 20.000 (SSCB)', 'About 20,000 (USSR)') },
    ],
    sections: [
      {
        h: t('Bofors’un izinde', 'Following the Bofors'),
        p: [
          t(
            'Sovyet ordusu 1930’larda hızlı ateş eden bir orta uçaksavar topu arıyordu. Bofors 40 mm’nin başarısı görülünce onun düzeni temel alındı ve kalibre 37 mm’ye indirildi. Top dört tekerlekli bir lafete oturur; mevziye girince lafet yere indirilir ve iki yana açılan kollarla dengelenir.',
            'In the 1930s the Soviet army wanted a fast-firing medium anti-aircraft gun. Seeing the success of the Bofors 40 mm, it took that layout as the basis and reduced the calibre to 37 mm. The gun sits on a four-wheeled carriage; in action the carriage is lowered and steadied by outriggers folded out to the sides.',
          ),
          t(
            'Mermiler 5’lik taraklarla üstten doldurulur. Seri hızı dakikada 160–170 olsa da tarak değiştirme ve nişan düzeltme yüzünden pratik hız dakikada 80 civarındaydı.',
            'Rounds are loaded from above in 5-round clips. Its cyclic rate is 160–170 a minute, but with clip changes and aim corrections the practical rate was about 80 a minute.',
          ),
        ],
      },
      {
        h: t('Savaşın yükü', 'The weight of the war'),
        p: [
          t(
            'Alman pike ve taarruz uçakları cephe hattına alçaktan saldırdığından 61-K bu uçaklara karşı en önemli silahlardan biri oldu. Gerektiğinde yer hedeflerine ve hafif zırhlı araçlara karşı da kullanıldı.',
            'Because German dive bombers and attack aircraft struck the front line from low altitude, the 61-K became one of the most important weapons against them. When needed it was also used against ground targets and lightly armoured vehicles.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 5’lik taraklarla atar; dakikada 80 kadar pratik atış yapar ve izli mermisi 4 km’ye kadar etkilidir. Bofors’a yakın bir orta toptur: biraz daha hafif mermi atar, namlusu biraz daha yavaş döner.',
        'In the game it fires 5-round clips at a practical rate of about 80 a minute, and its tracer is effective up to 4 km. It is a medium gun close to the Bofors: its shell is a little lighter and its barrel swings a little more slowly.',
      ),
    ],
  },
  {
    id: 'aa40',
    name: t('Bofors 40 mm L/60', 'Bofors 40 mm L/60'),
    summary: t(
      'İsveç tasarımı 40 mm: savaşın iki tarafında da kullanılan, en yaygın orta uçaksavar topu.',
      'The Swedish-designed 40 mm: the most widespread medium anti-aircraft gun, used by both sides in the war.',
    ),
    lead: t(
      'Bofors 40 mm L/60, İsveçli AB Bofors’un 1930’ların başında geliştirdiği otomatik uçaksavar topudur. Adındaki L/60, namlunun kalibresinin 60 katı uzunlukta olduğunu söyler. Hızlı atışı, ağır mermisi ve sağlamlığıyla İkinci Dünya Savaşı’nın en yaygın orta uçaksavar topu oldu: Müttefikler de Mihver devletleri de kullandı, birçok ülkede lisansla üretildi. Geliştirilmiş biçimleri bugün de kullanılmaktadır.',
      'The Bofors 40 mm L/60 is an automatic anti-aircraft gun developed by the Swedish company AB Bofors in the early 1930s. The L/60 in its name means the barrel is 60 calibres long. With its high rate of fire, heavy shell and robustness it became the most widespread medium anti-aircraft gun of the Second World War: both the Allies and the Axis used it, and it was built under licence in many countries. Improved versions are still in use today.',
    ),
    facts: [
      { k: K.country, v: t('İsveç (tasarım); lisansla Birleşik Krallık, ABD ve başka ülkeler', 'Sweden (design); under licence in Britain, the USA and other countries') },
      { k: K.maker, v: t('AB Bofors', 'AB Bofors') },
      { k: K.service, v: t('1934', '1934') },
      { k: K.round, v: t('40 × 311 mm R', '40 × 311 mm R') },
      { k: K.shell, v: t('Yaklaşık 0,9 kg', 'About 0.9 kg') },
      { k: K.rate, v: t('Dakikada yaklaşık 120', 'About 120 rounds per minute') },
      { k: K.feed, v: t('4 mermilik tarak, sürekli beslenir', '4-round clips, fed continuously') },
    ],
    sections: [
      {
        h: t('İsveç’ten dünyaya', 'From Sweden to the world'),
        p: [
          t(
            'İsveç donanması, uçaklara karşı hızlı atan ve tek mermisi etkili olan bir top istedi. Bofors’un 40 mm’lik topu mermileri dört mermilik taraklarla üstten alır; yükleyiciler tarakları arka arkaya koydukça top durmadan atabilir.',
            'The Swedish navy wanted a fast-firing gun whose single shell would be effective against aircraft. The Bofors 40 mm takes its rounds from above in four-round clips; as long as the loaders keep dropping clips in, the gun can keep firing.',
          ),
          t(
            'Savaştan önce Polonya, Macaristan, Finlandiya ve Birleşik Krallık bu topu satın aldı ya da lisansla üretti. ABD 1940–41’de benimsedi ve büyük ölçekte üretti. Almanya, Polonya ve Norveç’te ele geçirdiği Bofors’ları 4 cm Flak 28 adıyla kullandı. Japonya da Singapur ve Cava’da aldığı 60 topu kullandı; kopyası Type 5’ten savaş bitene dek ancak birkaç on tane yapabildi.',
            'Before the war Poland, Hungary, Finland and Britain bought the gun or built it under licence. The United States adopted it in 1940–41 and produced it on a huge scale. Germany used Bofors guns captured in Poland and Norway under the name 4 cm Flak 28. Japan used 60 guns taken at Singapore and on Java, but managed to build only a few dozen of its own copy, the Type 5, before the war ended.',
          ),
        ],
      },
      {
        h: t('Karada ve denizde', 'On land and at sea'),
        p: [
          t(
            'İngiliz ordusunun hafif uçaksavar alayları Bofors’la donatıldı; çekili lafeti hızla mevziye girer, namlusu çabuk döner. ABD donanması ise topu ikili ve dörtlü kulelerde uçak gemilerine, zırhlılara ve muhriplere yerleştirdi.',
            'The British Army’s light anti-aircraft regiments were equipped with the Bofors; its towed mount came into action quickly and its barrel swung fast. The US Navy fitted the gun in twin and quadruple mounts to carriers, battleships and destroyers.',
          ),
          t(
            'Pasifik’te, özellikle kamikaze saldırılarına karşı, 40 mm’lik merminin dalıştaki bir uçağı parçalayabilmesi Bofors’u gemilerin en değerli yakın savunma toplarından biri yaptı.',
            'In the Pacific, especially against kamikaze attacks, the 40 mm shell’s ability to break up an aircraft in its dive made the Bofors one of the most valued close-in guns on ships.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 4’lük taraklarla sürekli beslenir ve namlusu hızlı döner; 0,9 kg’lık mermisiyle alçaktan geçen uçağı izleyebilir. İzli mermisi kendini imha ettiği yerde parça saçar; orta top olarak hesaplayıcı ve yakınlık tapasından yararlanır.',
        'In the game it is fed continuously with 4-round clips and its barrel swings fast; with its 0.9 kg shell it can follow a low aircraft. Its tracer scatters splinters where it self-destructs, and as a medium gun it benefits from the predictor and the proximity fuze.',
      ),
    ],
  },
  {
    id: 'aa57',
    name: t('57 mm S-60', '57 mm S-60'),
    summary: t(
      'Grabin’in tasarım bürosundan çıkan Sovyet orta uçaksavar topu: 1950’de kabul edildi, 37 mm’lik 61-K’nın yerini aldı.',
      'The Soviet medium anti-aircraft gun from Grabin’s design bureau: adopted in 1950, it replaced the 37 mm 61-K.',
    ),
    lead: t(
      '57 mm S-60, Vasiliy Grabin’in yönettiği tasarım bürosunda 1944’te başlayan çalışmanın ürünüdür. Denemeler uzun sürdü; top Ocak 1950’de AZP-57 adıyla kabul edildi ve aynı yıl Krasnoyarsk’ta seri üretime girdi. 2,8 kg’lık mermisini 1.000 m/sn ile atar ve dörtlü taraklarla beslenir. 37 mm’lik 61-K’nın yerini aldı ve namlusu batarya hesaplayıcısından gelen bilgiyle elektrikli motorlarla yönlendirilebilen ilk Sovyet sahra uçaksavar topu oldu.',
      'The 57 mm S-60 grew out of work begun in 1944 at the design bureau led by Vasily Grabin. Trials took a long time; the gun was adopted in January 1950 as the AZP-57 and went into series production in Krasnoyarsk the same year. It fires a 2.8 kg shell at 1,000 m/s and is fed with four-round clips. It replaced the 37 mm 61-K and was the first Soviet field anti-aircraft gun whose barrel could be laid by electric motors from the battery director’s data.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.maker, v: t('V. G. Grabin’in tasarım bürosu (TsAKB); 4 numaralı fabrika, Krasnoyarsk', 'V. G. Grabin’s design bureau (TsAKB); Plant No. 4, Krasnoyarsk') },
      { k: K.service, v: t('Ocak 1950’de kabul edildi', 'Adopted in January 1950') },
      { k: K.round, v: t('57 × 348 mm SR', '57 × 348 mm SR') },
      { k: K.shell, v: t('Yaklaşık 2,8 kg', 'About 2.8 kg') },
      { k: K.mv, v: t('Yaklaşık 1.000 m/sn', 'About 1,000 m/s') },
      { k: K.rate, v: t('Dakikada 105–120 (seri), yaklaşık 70 (pratik)', '105–120 rounds per minute (cyclic), about 70 (practical)') },
      { k: K.feed, v: t('4 mermilik tarak', '4-round clip') },
      { k: K.crew, v: t('7 (kaynaklar 6–8 arasında)', '7 (sources give 6–8)') },
    ],
    sections: [
      {
        h: t('Uzun bir geliştirme', 'A long development'),
        p: [
          t(
            'İlk örnek 1946’nın sonunda denendi; geliştirilmiş örnek 1949’da devlet denemelerini geçti. Top dört tekerlekli lafetiyle çekilir; mevzide lafet krikolarla düzlenir ve tekerlekler yerden kesilir. Mermiler dörtlü taraklarla, kamanın solundaki yatay besleme tablasına elle konur; yanındaki rafta dört tarak daha hazır durur.',
            'The first prototype was tried at the end of 1946, and an improved one passed state trials in 1949. The gun is towed on its four-wheeled carriage; in position the carriage is levelled on jacks and the wheels are lifted clear. Rounds are laid by hand in four-round clips on a horizontal feed table to the left of the breech, with four more clips ready in a rack beside it.',
          ),
          t(
            'Namlu el çarklarıyla, elektrikli motorlarla, yarı otomatik olarak ya da radar ve hesaplayıcıdan gelen bilgiyle kendiliğinden yönlendirilebilir. Top kendi otomatik nişangâhıyla 5,5 km’ye, batarya hesaplayıcısıyla 6 km’ye kadar ateş edebilir; ilk üretim toplarda nişangâhın sınırı 4,8 km’ydi.',
            'The barrel can be laid by handwheels, by electric motors, semi-automatically, or automatically from radar and director data. With its own automatic sight the gun can fire out to 5.5 km, and to 6 km with the battery director; on early production guns the sight’s limit was 4.8 km.',
          ),
        ],
      },
      {
        h: t('Altı toplu bataryalar', 'Six-gun batteries'),
        p: [
          t(
            'Batarya altı top, bir atış kontrol radarı ve bir hesaplayıcıdan oluşur. 1950’de topla birlikte SON-9 radarı ve PUAZO-5A hesaplayıcısı da denendi; ama radarın seri teslimatı ancak 1954’te başladı.',
            'A battery has six guns, a fire-control radar and a director. In 1950 the SON-9 radar and the PUAZO-5A director were tested with the gun, but series deliveries of the radar began only in 1954.',
          ),
          t(
            'S-60 yaygın bir top oldu: Çin’de Type 59 adıyla üretildi, ikiz biçimi S-68 de kendinden yürüyüşlü ZSU-57-2 uçaksavar aracına kondu.',
            'The S-60 became widespread: it was built in China as the Type 59, and its twin form, the S-68, went into the ZSU-57-2 self-propelled anti-aircraft gun.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda orta topların en güçlüsüdür: 2,8 kg’lık mermisi 4 km yüksekliğe 7 saniyede çıkar ve kendini imha ettiği yerde geniş bir alana parça saçar. 4’lük taraklarla dakikada 70 kadar atış yapar; namlusu Bofors’unkinden yavaş döner. Orta top olarak hesaplayıcıdan ve yakınlık tapasından yararlanır.',
        'In the game it is the most powerful medium gun: its 2.8 kg shell reaches 4 km in 7 seconds and scatters splinters over a wide area where it self-destructs. With 4-round clips it fires about 70 rounds a minute, and its barrel turns more slowly than the Bofors’. As a medium gun it benefits from the predictor and the proximity fuze.',
      ),
    ],
  },
  {
    id: 'aa75j',
    name: t('Type 88 75 mm', 'Type 88 75 mm'),
    summary: t(
      'Japon ordusunun standart ağır uçaksavar topu: beş kolunun üstünde elle yönetilir, havaalanlarının savunmasında her yerdeydi.',
      'The Japanese army’s standard heavy anti-aircraft gun: laid by hand on its five outriggers, it was everywhere in the defence of airfields.',
    ),
    lead: t(
      'Type 88 75 mm, Japon ordusunun 1928’de kabul ettiği seyyar ağır uçaksavar topudur; adı imparatorluk takviminin 2588 yılından gelir. Ateş ederken tekerlekleri sökülür ve top, her birinde bir düzeç krikosu bulunan beş kolun üstünde durur. Ordunun standart ağır uçaksavar topu oldu ve 2.000 kadar üretildi; ABD belgeleri, Japonlardan alınan bütün havaalanlarında bu toptan bulunduğunu yazar.',
      'The Type 88 75 mm is the mobile heavy anti-aircraft gun adopted by the Japanese army in 1928; its name comes from the imperial calendar year 2588. For firing, its wheels are removed and the gun stands on five outriggers, each with a levelling jack. It became the army’s standard heavy anti-aircraft gun and about 2,000 were built; US documents say specimens were found on every airfield captured from the Japanese.',
    ),
    facts: [
      { k: K.country, v: t('Japonya', 'Japan') },
      { k: K.service, v: t('1928’de kabul edildi', 'Adopted in 1928') },
      { k: K.shell, v: t('Yaklaşık 6,5 kg (Type 90 yüksek patlayıcı mermi, Type 89 zaman tapası)', 'About 6.5 kg (Type 90 high-explosive shell, Type 89 time fuze)') },
      { k: K.mv, v: t('Yaklaşık 720 m/sn', 'About 720 m/s') },
      { k: K.rate, v: t('Dakikada 15–20', '15–20 rounds per minute') },
      { k: K.ceiling, v: t('En büyük yükseklik yaklaşık 9,1 km; Japon ordusuna göre etkili yükseklik 7 km', 'Maximum height about 9.1 km; effective height 7 km according to the Japanese army') },
      { k: K.built, v: t('Yaklaşık 2.000', 'About 2,000') },
    ],
    sections: [
      {
        h: t('Beş kol ve el çarkları', 'Five outriggers and handwheels'),
        p: [
          t(
            'Top tamamen elle yönetilir: sağdaki büyük el çarkı lafeti çevirir, soldaki el çarkı namluyu yükseltir; tapa da lafetin üstündeki yatay bir el çarkıyla ayarlanır. Yürüyüşte namlu geriye, beşik uzantısına indirilir ve kolların ikisinin ucuna bağlanır; top lastik tekerlekleriyle traktör ya da kamyon arkasında çekilir.',
            'The gun is laid entirely by hand: the large handwheel on the right traverses the mount and the one on the left elevates the barrel, while the fuze is set with a horizontal handwheel on the carriage. For travel the barrel is lowered back onto a cradle extension and secured to the ends of two outriggers, and the gun is towed on rubber-tyred wheels behind a tractor or lorry.',
          ),
          t(
            'Mesafe ve yükseklik ayrı bir ölçerle, hedefin hızı ve rotası bir hesaplayıcıyla bulunur ve değerler çoğu zaman topa bağırarak bildirilirdi. 1939’da elektrikli Type 97 atış hesaplayıcısı kabul edildi. 1934’te sabit mevziler için bir biçimi daha geldi: yürüyüş takımı kaldırılan top beton bir platforma oturtuldu.',
            'Range and height were found with a separate rangefinder, and the target’s speed and course with a calculator; the results were often shouted to the gun crew. The electric Type 97 director was adopted in 1939. A version for fixed positions came in 1934: with its travelling gear removed, the gun was set on a concrete platform.',
          ),
        ],
      },
      {
        h: t('Yükseğe yetişmeyen top', 'A gun that could not reach high enough'),
        p: [
          t(
            'Japon ordusunun 1946’daki kendi değerlendirmesine göre topun etkili yüksekliği 7 km, en büyük yüksekliği 9 km’ydi. Bu, 1930’ların bombardıman uçaklarına yetiyordu; ama 1944’ten itibaren Japonya’nın üstüne çok daha yüksekten gelen B-29’lara karşı yetersiz kaldı. Daha güçlü toplar ancak az sayıda üretilebildiği için Type 88 1945’e dek ordunun başlıca ağır uçaksavar topu olarak kaldı.',
            'According to the Japanese army’s own assessment of 1946, the gun’s effective height was 7 km and its maximum 9 km. That was enough for the bombers of the 1930s, but from 1944 it fell short against the B-29s that came over Japan much higher. Because more powerful guns could be built only in small numbers, the Type 88 remained the army’s main heavy anti-aircraft gun until 1945.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 7 km’ye kadar etkili ateş eder ve bu yüksekliğe yaklaşık 19 saniyede çıkar. Mermisi 8,8 cm’inkinden hafiftir ve daha dar bir alana parça saçar; ama ağır topların en ucuzudur.',
        'In the game it fires time-fuzed shells effectively up to 7 km and reaches that height in about 19 seconds. Its shell is lighter than the 8.8 cm’s and scatters splinters over a smaller area, but it is the cheapest of the heavy guns.',
      ),
    ],
  },
  {
    id: 'aa88j',
    name: t('Type 99 88 mm', 'Type 99 88 mm'),
    summary: t(
      'Çin’de ele geçirilen bir Alman deniz topundan kopyalanan Japon ağır topu: beton platformlarda şehirleri korudu.',
      'The Japanese heavy gun copied from a German naval gun captured in China: it defended cities from concrete platforms.',
    ),
    lead: t(
      'Type 99 88 mm (Japonca adıyla 8 cm’lik uçaksavar topu), Japon ordusunun anayurt savunması için ürettiği sabit ağır toptur; adı imparatorluk takviminin 2599 yılından (1939) gelir. Kalibresi yüzünden çoğu zaman Alman Flak 36’sının kopyası sanılır. Oysa aslı, 1937’de Nanjing yakınındaki kalelerde ele geçirilen Krupp yapımı 8,8 cm SK C/30 deniz topudur. Seri üretimi 1942’de başladı ve 900’den fazla üretildi; Type 88’den sonra ordunun en yaygın ağır uçaksavar topu oldu.',
      'The Type 99 88 mm (the “8 cm anti-aircraft gun” in Japanese) is a fixed heavy gun that the Japanese army built for home defence; its name comes from the imperial calendar year 2599 (1939). Because of its calibre it is often taken for a copy of the German Flak 36. In fact its original is the Krupp-built 8.8 cm SK C/30 naval gun, captured in the forts near Nanjing in 1937. Series production began in 1942 and more than 900 were made; after the Type 88 it was the army’s most numerous heavy anti-aircraft gun.',
    ),
    facts: [
      { k: K.country, v: t('Japonya (Alman Krupp deniz topundan)', 'Japan (from a German Krupp naval gun)') },
      { k: K.service, v: t('1941’de geçici olarak kabul edildi; üretim 1942’den', 'Provisionally adopted in 1941; produced from 1942') },
      { k: K.shell, v: t('Yaklaşık 9 kg (Type 100 uçaksavar mermisi)', 'About 9 kg (Type 100 anti-aircraft shell)') },
      { k: K.mv, v: t('Yaklaşık 800 m/sn', 'About 800 m/s') },
      { k: K.rate, v: t('Dakikada yaklaşık 15 (kaynaklar zayıf)', 'About 15 rounds per minute (weakly sourced)') },
      { k: K.ceiling, v: t('En büyük yükseklik yaklaşık 10,4 km; Japon ordusuna göre etkili yükseklik 8 km', 'Maximum height about 10.4 km; effective height 8 km according to the Japanese army') },
      { k: t('Ağırlık', 'Weight'), v: t('Kalkanlı 6,5 ton, kalkansız yaklaşık 5 ton', '6.5 tonnes with its shield, about 5 without') },
      { k: K.built, v: t('919–946', '919–946') },
    ],
    sections: [
      {
        h: t('Ele geçirilen toptan üretime', 'From captured gun to production'),
        p: [
          t(
            'Japon ordusu Çin’de ele geçirdiği Krupp toplarını önce kendisi kullandı, sonra örnek aldı. Üç kopya 1939’da denendi ve benimsendi. Namlu, Almanların geçme namlusunun yerine tek parça yapıldı; nişangâh da Japon yapımıydı.',
            'The Japanese army first used the Krupp guns it had captured in China itself and then took them as a pattern. Three copies were tested in 1939 and accepted. The barrel was made in one piece instead of the Germans’ built-up one, and the sight was Japanese.',
          ),
          t(
            'İlk toplar 1,6 tonluk kutu biçiminde bir kalkan taşıyordu. Kalkan mürettebatı sıkıştırdığı ve çelik harcadığı için kaldırıldı; yerine topla birlikte dönen asma bir basamak geldi.',
            'The first guns carried a box-shaped shield weighing 1.6 tonnes. It cramped the crew and used up steel, so it was dropped and replaced by hanging footboards that turned with the gun.',
          ),
        ],
      },
      {
        h: t('Beton platformda', 'On a concrete platform'),
        p: [
          t(
            'Top bir tekerlekli lafette değil, on iki cıvatayla yuvarlak bir beton platforma bağlı kaidede durur. Taşınması gerekince altı parçaya ayrılırdı. Bataryada altı top 22–23 metre arayla dizilir, nişan bilgisi platformun ortasından gelen kabloyla her topun kadranlarına ulaşırdı.',
            'The gun has no wheeled carriage: its pedestal is held by twelve bolts to a round concrete platform. To be moved it was taken apart into six loads. Six guns stood in a battery, 22–23 metres apart, and the laying data reached the dials of each gun through a cable in the middle of the platform.',
          ),
          t(
            'Osaka, Kobe ve Muroran gibi şehir ve sanayi bölgelerini korudu. En büyük yüksekliği 10 km’yi geçse de etkili yüksekliği 8 km’de kalıyordu; çok yüksekten gelen B-29’lara ordunun yalnız 12 cm’lik Type 3 topu yetişebiliyordu, ondan da ancak 120–160 adet üretildi.',
            'It guarded cities and industrial areas such as Osaka, Kobe and Muroran. Although its shell could climb past 10 km, its effective height was 8 km; of the army’s guns only the 12 cm Type 3 could reach the B-29s flying very high, and just 120–160 of those were built.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Japon ağır toplarının ortancasıdır: 9 kg’lık mermisi 8 km’ye kadar etkilidir ve Type 88’inkinden geniş bir alana parça saçar. Dakikada 15 atış yapar, namlusu elle çevrildiği için yavaş döner. Telemetre ve nişan hesaplayıcı isabetini artırır.',
        'In the game it is the middle one of Japan’s heavy guns: its 9 kg shell is effective up to 8 km and scatters splinters over a wider area than the Type 88’s. It fires 15 rounds a minute and, laid by hand, turns slowly. The rangefinder and the predictor improve its accuracy.',
      ),
    ],
  },
  {
    id: 'aa76',
    name: t('76 mm 3-K', '76 mm 3-K'),
    summary: t(
      'Rheinmetall tasarımından geliştirilen Sovyet ağır uçaksavar topu: haç biçimli platformuyla yere oturur, 1941’de Kızıl Ordu’da 3.800’den fazlası vardı.',
      'The Soviet heavy anti-aircraft gun developed from a Rheinmetall design: it rests on a cross-shaped platform, and in 1941 the Red Army had more than 3,800 of them.',
    ),
    lead: t(
      '76 mm 3-K (resmî adıyla 1931 modeli 76 mm uçaksavar topu), Sovyetler Birliği’nin 1930’lardaki ağır uçaksavar topudur. 1930’da Alman Rheinmetall firmasından satın alınan 7,5 cm’lik bir uçaksavar topunun örnekleri ve üretim bilgisiyle geliştirildi ve 1932’de kabul edildi. Yürüyüşte iki tekerlekli bir takıma bağlanır; mevzide takım çıkarılır ve top, dört kolu haç biçiminde açılan platformunun üstünde durur. 1940’ın başına kadar 4.700’den fazla üretildi.',
      'The 76 mm 3-K (officially the 76 mm anti-aircraft gun model 1931) was the Soviet Union’s heavy anti-aircraft gun of the 1930s. It was developed from samples and production know-how of a 7.5 cm anti-aircraft gun bought from the German firm Rheinmetall in 1930, and was adopted in 1932. For travel it is coupled to a two-wheeled running gear; in position the running gear is removed and the gun stands on its platform with four arms spread in a cross. More than 4,700 were built by early 1940.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.maker, v: t('Rheinmetall’in 7,5 cm’lik uçaksavar topundan geliştirildi', 'Developed from Rheinmetall’s 7.5 cm anti-aircraft gun') },
      { k: K.service, v: t('1932’de “1931 modeli” olarak kabul edildi', 'Adopted in 1932 as the “model 1931”') },
      { k: K.shell, v: t('Yaklaşık 6,6 kg', 'About 6.6 kg') },
      { k: K.mv, v: t('Yaklaşık 813 m/sn', 'About 813 m/s') },
      { k: K.rate, v: t('Dakikada 15, en çok 20', '15 rounds per minute, 20 at most') },
      { k: K.ceiling, v: t('En büyük yükseklik yaklaşık 9,5 km; etkili atış yüksekliği 8,5 km', 'Maximum height about 9.5 km; height of effective fire 8.5 km') },
      { k: K.crew, v: t('7', '7') },
      { k: K.built, v: t('4.700’den fazla', 'More than 4,700') },
    ],
    sections: [
      {
        h: t('Almanya’dan gelen tasarım', 'A design from Germany'),
        p: [
          t(
            'Sovyetler Birliği 1930’da Rheinmetall’den dört örnek top ve üretim bilgisini satın aldı. Seri üretim 1932’de başladı, ama ilk teslimat ancak kırk dört tasarım değişikliğinden sonra, 1933’te yapılabildi. Üretim 1938–1939’da hızlandı: yalnız 1939’da 1.700’den fazla top teslim edildi.',
            'In 1930 the Soviet Union bought four sample guns and the production know-how from Rheinmetall. Series production began in 1932, but the first deliveries could be made only in 1933, after forty-four design changes. Production picked up in 1938–1939: more than 1,700 guns were delivered in 1939 alone.',
          ),
          t(
            'Top yarı otomatik kamalıdır: atıştan sonra kama kendiliğinden açılıp boş kovanı atar, doldurucu yeni mermiyi elle sürer. Mürettebat yedi kişidir: komutan, yön ve yükseklik nişancıları, doldurucu, tapa okuyucusu ve iki tapa ayarlayıcısı. Nişancılar el çarklarıyla topun göstergelerini, PUAZO atış hesaplayıcısından elektrikle gelen göstergelerle çakıştırırdı.',
            'The gun has a semi-automatic breech: after firing it opens by itself and ejects the spent case, and the loader rams the next round by hand. The crew is seven: the commander, the traverse and elevation layers, the loader, a fuze reader and two fuze setters. The layers used handwheels to match the gun’s pointers to those driven electrically from the PUAZO director.',
          ),
        ],
      },
      {
        h: t('3-K’dan 52-K’ya', 'From the 3-K to the 52-K'),
        p: [
          t(
            '1937’de İspanya’ya 32 top kendi atış kontrol aletleriyle gönderildi. 1938 modelinde aynı top dört tekerlekli yeni bir lafete kondu; bu lafete daha büyük bir namlu takılınca 85 mm’lik 52-K doğdu ve 3-K’nın üretimi 1940’ın başında bitti.',
            'In 1937, 32 guns were sent to Spain with their own fire-control instruments. In the model 1938 the same gun was put on a new four-wheeled carriage; fitting a bigger barrel to that carriage produced the 85 mm 52-K, and 3-K production ended in early 1940.',
          ),
          t(
            'Ele geçirilen toplar Almanya’da 7,62 cm Flak M31(r) adıyla kullanıldı, bir kısmının namlusu 88 mm’ye büyütüldü. Finlandiya da bu toplardan kullandı.',
            'Captured guns were used in Germany as the 7.62 cm Flak M31(r), and some were re-bored to 88 mm. Finland used them too.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 8,5 km’ye kadar etkili ateş eder, dakikada 15 kadar atış yapar. Mermisi 85 mm’lik 52-K’nınkinden hafiftir ve daha dar bir alana parça saçar; ama tavanı ona yakındır ve daha ucuzdur.',
        'In the game it fires time-fuzed shells effectively up to 8.5 km at about 15 rounds a minute. Its shell is lighter than the 85 mm 52-K’s and scatters splinters over a smaller area, but its ceiling is close to the 52-K’s and it is cheaper.',
      ),
    ],
  },
  {
    id: 'aa88',
    name: t('8,8 cm Flak 36', '8.8 cm Flak 36'),
    summary: t(
      'Ünlü “Flak 88”: Alman ağır uçaksavar savunmasının temeli, aynı zamanda savaşın en bilinen tanksavar toplarından biri.',
      'The famous “Flak 88”: the backbone of German heavy anti-aircraft defence and one of the best-known anti-tank guns of the war.',
    ),
    lead: t(
      '8,8 cm Flak 36, Almanların “Acht-acht” (sekiz-sekiz) dediği, Türkçede çoğu zaman “88’lik” ya da “Flak 88” diye anılan ağır uçaksavar toplarının en yaygın biçimidir. Krupp’un 1933’te hizmete giren Flak 18’inin geliştirilmiş sürümüdür. Almanya’nın ağır uçaksavar savunmasının temeliydi; yüksek namlu hızı ve düz yörüngesi sayesinde savaşın en ünlü tanksavar toplarından biri olarak da kullanıldı.',
      'The 8.8 cm Flak 36 is the most common form of the heavy anti-aircraft guns the Germans called the “Acht-acht” (eight-eight) and that are widely known as the “88” or “Flak 88”. It is an improved version of Krupp’s Flak 18, which entered service in 1933. It was the backbone of German heavy anti-aircraft defence, and thanks to its high muzzle velocity and flat trajectory it was also used as one of the most famous anti-tank guns of the war.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Krupp', 'Krupp') },
      { k: K.service, v: t('1936 (Flak 18: 1933)', '1936 (Flak 18: 1933)') },
      { k: K.shell, v: t('Yaklaşık 9 kg, zaman tapalı', 'About 9 kg, time-fuzed') },
      { k: K.mv, v: t('Yaklaşık 820 m/sn', 'About 820 m/s') },
      { k: K.rate, v: t('Dakikada 15–20', '15–20 rounds per minute') },
      { k: K.ceiling, v: t('Etkili yaklaşık 8.000 m', 'Effective about 8,000 m') },
      { k: K.crew, v: t('10', '10') },
    ],
    sections: [
      {
        h: t('Krupp’un 88’liği', 'Krupp’s 88'),
        p: [
          t(
            'Versay Antlaşması Almanya’nın ağır silah geliştirmesini kısıtladığı yıllarda Krupp’un tasarımcılarından bir kısmı İsveç’te Bofors’la birlikte çalıştı. Bu çalışmalardan çıkan 88 mm’lik uçaksavar topu, Almanya yeniden silahlanmaya başlayınca 1933’te Flak 18 adıyla hizmete girdi.',
            'In the years when the Treaty of Versailles restricted German heavy weapons development, some of Krupp’s designers worked with Bofors in Sweden. The 88 mm anti-aircraft gun that came out of this work entered service in 1933 as the Flak 18, once Germany began to rearm.',
          ),
          t(
            'Flak 36 1936’da geldi. En önemli farkı birkaç parçalı namlusuydu: en çabuk aşınan ön parça tek başına değiştirilebiliyordu. Flak 37 ise bataryanın atış kontrol cihazından gelen bilgileri gösteren yeni göstergelerle donatıldı.',
            'The Flak 36 arrived in 1936. Its main difference was a barrel made in several sections: the front section, which wore fastest, could be replaced on its own. The Flak 37 was fitted with new dials showing data from the battery’s fire-control director.',
          ),
        ],
      },
      {
        h: t('Batarya ateşi', 'Battery fire'),
        p: [
          t(
            'Ağır uçaksavar topları tek tek değil bataryalar hâlinde kullanılırdı. Bataryanın atış kontrol cihazı (Kommandogerät) hedefin yüksekliğini, hızını ve yönünü ölçer, merminin hedefe varacağı noktayı ve tapa süresini hesaplayıp toplara iletirdi. Mermi 8 km yüksekliğe 20 saniye kadar sürede çıktığı için, bu sürede rota değiştiren uçak kaçabiliyordu.',
            'Heavy anti-aircraft guns were used not singly but in batteries. The battery’s fire-control director (Kommandogerät) measured the target’s height, speed and heading, calculated where the shell would meet it and the fuze time, and passed the results to the guns. Because the shell took around 20 seconds to climb to 8 km, an aircraft that changed course in that time could escape.',
          ),
          t(
            'Bu yüzden düşürme başına harcanan mermi çok yüksekti; bazı kaynaklara göre savaşın sonlarında bir ağır bombardıman uçağı için ortalama 16.000 dolayında 88 mm’lik mermi atılıyordu. Flak’ın asıl etkisi bombardıman uçaklarını daha yükseğe çıkmaya ve dağınık bombalamaya zorlamasıydı; isabet alan uçaklar da çoğu zaman hasarla dönüyordu.',
            'The number of shells fired per kill was therefore very high; according to some sources, late in the war about 16,000 88 mm shells were fired on average for each heavy bomber brought down. Flak’s main effect was to force bombers higher and spoil their aim, and many of the aircraft it hit came home damaged.',
          ),
        ],
      },
      {
        h: t('Tanksavar topu olarak', 'As an anti-tank gun'),
        p: [
          t(
            '88’liğin yüksek namlu hızı onu yer hedeflerine karşı da korkunç bir silah yaptı. İspanya İç Savaşı’nda Kondor Lejyonu’yla denendi; 1940’ta Fransa’da ve sonra Kuzey Afrika’da, sıradan tanksavar toplarının işlemediği ağır zırhlı Müttefik tanklarına karşı kullanıldı. Tiger tankının topu da bu silahtan geliştirildi.',
            'The 88’s high muzzle velocity also made it a terrible weapon against ground targets. It was tried out with the Condor Legion in the Spanish Civil War, and in France in 1940 and later in North Africa it was used against heavily armoured Allied tanks that ordinary anti-tank guns could not stop. The Tiger tank’s gun was developed from this weapon.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermisi 8 km’ye yaklaşık 20 saniyede çıkar; bu sürede rota değiştiren uçağı kaçırır. Tek topla isabet nadirdir; etkisi bataryaların çokluğundan ve telemetre, hesaplayıcı, radar gibi nişan aletlerinden gelir.',
        'In the game its time-fuzed shell takes about 20 seconds to reach 8 km and misses an aircraft that changes course in that time. Hits from a single gun are rare; its effect comes from massed batteries and from sights such as the rangefinder, predictor and radar.',
      ),
    ],
  },
  {
    id: 'aa85',
    name: t('85 mm 52-K', '85 mm 52-K'),
    summary: t(
      'Sovyetlerin savaş boyunca kullandığı ağır uçaksavar topu; tank topu olarak da ünlendi.',
      'The Soviet heavy anti-aircraft gun used throughout the war, also famous as the basis of a tank gun.',
    ),
    lead: t(
      '85 mm’lik 52-K (resmî adıyla M1939 85 mm uçaksavar topu), Sovyetler Birliği’nin İkinci Dünya Savaşı’ndaki ağır uçaksavar topudur. 76 mm’lik uçaksavar topunun lafeti üzerine daha büyük bir namlu konarak geliştirildi ve 1939’da kabul edildi. 1941–1942’de Alman tanklarına karşı da kullanıldı; aynı mermiyi kullanan 85 mm tank topları T-34-85’e girdi.',
      'The 85 mm 52-K (officially the 85 mm air defense gun M1939) was the Soviet Union’s heavy anti-aircraft gun of the Second World War. It was developed by fitting a larger barrel to the carriage of the 76 mm anti-aircraft gun, and was adopted in 1939. In 1941–1942 it was also used against German tanks, and 85 mm tank guns using the same ammunition went into the T-34-85.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.service, v: t('1939’da kabul edildi', 'Adopted in 1939') },
      { k: K.shell, v: t('Yaklaşık 9,2 kg', 'About 9.2 kg') },
      { k: K.mv, v: t('Yaklaşık 790 m/sn', 'About 790 m/s') },
      { k: K.rate, v: t('Pratikte dakikada 10–12, en çok 15–20 (kaynaklar ayrışıyor)', '10–12 aimed rounds per minute, 15–20 at most (sources differ)') },
      { k: K.ceiling, v: t('Dikey menzil yaklaşık 10,5 km', 'Vertical range about 10.5 km') },
      { k: K.crew, v: t('7', '7') },
    ],
    sections: [
      {
        h: t('Daha büyük bir namlu', 'A bigger barrel'),
        p: [
          t(
            '1930’ların sonunda bombardıman uçakları daha yükseğe ve hızlı uçmaya başlayınca 76 mm’lik Sovyet uçaksavar topu yetersiz kaldı. Çözüm olarak aynı lafete 85 mm’lik bir namlu kondu. Top dört tekerlekli lafetiyle çekilir; mevzide tekerlekler kaldırılır ve top artı biçimli kolların üstünde durur.',
            'When bombers began flying higher and faster in the late 1930s, the Soviet 76 mm anti-aircraft gun was no longer enough. The answer was to fit an 85 mm barrel to the same carriage. The gun is towed on its four-wheeled carriage; in position the wheels are lifted and the gun rests on cross-shaped outriggers.',
          ),
        ],
      },
      {
        h: t('Uçaksavardan tanksavara', 'From anti-aircraft to anti-tank'),
        p: [
          t(
            'Yüksek namlu hızı ve ağır mermisi 52-K’yı 1941’de en güçlü Sovyet tanksavar silahlarından biri yaptı; tankların durdurulması gereken yerlerde doğrudan atışla kullanıldı. Aynı balistikle geliştirilen 85 mm tank topları 1944’te T-34-85 tankına ve SU-85 tank avcısına girdi.',
            'Its high muzzle velocity and heavy shell made the 52-K one of the strongest Soviet anti-tank weapons in 1941, used in direct fire wherever tanks had to be stopped. The 85 mm tank guns developed with the same ballistics went into the T-34-85 tank and the SU-85 tank destroyer in 1944.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 8,7 km’ye kadar etkili ateş eder. Mermisi 8,8 cm Flak 36’nınki kadar ağırdır ama dakikada 13 atış yapar; daha ucuzdur.',
        'In the game it fires time-fuzed shells effectively up to 8.7 km. Its shell is as heavy as the 8.8 cm Flak 36’s, but it fires 13 rounds a minute; it is cheaper.',
      ),
    ],
  },
  {
    id: 'aa94',
    name: t('QF 3,7 inç', 'QF 3.7-inch'),
    summary: t(
      'Britanya’nın ağır uçaksavar topu: Blitz’te Londra’yı, 1944’te V-1 uçan bombalarına karşı güney kıyısını savundu.',
      'Britain’s heavy anti-aircraft gun: it defended London in the Blitz and the south coast against V-1 flying bombs in 1944.',
    ),
    lead: t(
      'QF 3,7 inç (94 mm), İngiliz ordusunun İkinci Dünya Savaşı’ndaki ağır uçaksavar topudur. 1937’de üretime girdi; hem dört tekerlekli seyyar lafette hem sabit kaidede kullanıldı. 1940–1941’de Blitz sırasında Londra’yı savunan bataryaların çoğunda bu top vardı. 1944’te radar ve yakınlık tapasıyla birlikte V-1 uçan bombalarına karşı büyük başarı gösterdi.',
      'The QF 3.7-inch (94 mm) was the British Army’s heavy anti-aircraft gun of the Second World War. It went into production in 1937 and was used both on a four-wheeled mobile carriage and on static mountings. Most of the batteries defending London during the Blitz of 1940–1941 had it. In 1944, with radar and the proximity fuze, it had great success against V-1 flying bombs.',
    ),
    facts: [
      { k: K.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: K.service, v: t('1937’de üretime girdi', 'Entered production in 1937') },
      { k: K.shell, v: t('28 libre (yaklaşık 12,7 kg)', '28 lb (about 12.7 kg)') },
      { k: K.mv, v: t('Mk I: yaklaşık 790 m/sn; Mk VI: yaklaşık 1.040 m/sn', 'Mk I: about 790 m/s; Mk VI: about 1,040 m/s') },
      { k: K.rate, v: t('Dakikada 10–20 (otomatik tapa ayarlayıcıyla 20)', '10–20 rounds per minute (20 with the automatic fuze setter)') },
      { k: K.ceiling, v: t('Mk I: en çok yaklaşık 9 km', 'Mk I: about 9 km at most') },
      { k: K.crew, v: t('7', '7') },
    ],
    sections: [
      {
        h: t('Blitz’in topu', 'The gun of the Blitz'),
        p: [
          t(
            '3,7 inç, 1930’ların ortasında eski 3 inçlik topun yerine geliştirildi. Ağır ve karmaşık bulunsa da yüksek tavanı ve güçlü mermisiyle Britanya’nın ağır uçaksavar savunmasının temeli oldu. 1942’de gelen otomatik tapa ayarlayıcısı mermiyi doldurmadan hemen önce ayarlayarak atış hızını dakikada 20’ye çıkardı.',
            'The 3.7-inch was developed in the mid-1930s to replace the old 3-inch gun. Although it was thought heavy and complicated, its high ceiling and powerful shell made it the backbone of Britain’s heavy anti-aircraft defence. The automatic fuze setter that came in 1942 set the fuze just before loading and raised the rate of fire to 20 rounds a minute.',
          ),
        ],
      },
      {
        h: t('V-1’e karşı', 'Against the V-1'),
        p: [
          t(
            '1944 yazında V-1 uçan bombaları Londra’ya yöneldiğinde ağır uçaksavar topları güney kıyısına taşındı. Amerikan SCR-584 radarı, elektrikli atış hesaplayıcıları ve yakınlık tapasıyla 3,7 inçlik ve 90 mm’lik bataryalar uçan bombaların büyük bölümünü kıyıyı geçmeden düşürdü. Savaşın sonuna doğru gelen daha uzun namlulu Mk VI çok daha yükseğe atabiliyordu.',
            'When V-1 flying bombs were aimed at London in the summer of 1944, the heavy anti-aircraft guns were moved to the south coast. With the American SCR-584 radar, electrical predictors and the proximity fuze, the 3.7-inch and 90 mm batteries brought down a large share of the flying bombs before they crossed the coast. The longer-barrelled Mk VI that arrived late in the war could fire much higher.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda Mk I–III biçimiyle yer alır: zaman tapalı mermiyle 7,2 km’ye kadar etkili ateş eder, dakikada 15 atış yapar. Mermisi ağırdır, parça yarıçapı 8,8 cm’den biraz geniştir.',
        'In the game it appears in its Mk I–III form: it fires time-fuzed shells effectively up to 7.2 km at 15 rounds a minute. Its shell is heavy and its splinter radius a little wider than the 8.8 cm’s.',
      ),
    ],
  },
  {
    id: 'aa90',
    name: t('90 mm M1', '90 mm M1'),
    summary: t(
      'ABD’nin ağır uçaksavar topu: radar ve yakınlık tapasıyla V-1 uçan bombalarına karşı başarılı oldu.',
      'The US heavy anti-aircraft gun that, with radar and proximity fuzes, did well against V-1 flying bombs.',
    ),
    lead: t(
      '90 mm M1, ABD ordusunun İkinci Dünya Savaşı’ndaki ağır uçaksavar topudur. 1940’ta kabul edildi; geliştirilmiş M1A1 ve M2 biçimleriyle savaş boyunca kullanıldı. 1944’te SCR-584 atış kontrol radarı, elektrikli atış hesaplayıcısı ve yakınlık tapasıyla birlikte kullanılınca savaşın en etkili ağır uçaksavar sistemlerinden biri oldu; İngiltere’nin güney kıyısında ve Anvers çevresinde V-1 uçan bombalarına karşı büyük başarı gösterdi.',
      'The 90 mm M1 was the US Army’s heavy anti-aircraft gun of the Second World War. It was adopted in 1940 and served throughout the war in its improved M1A1 and M2 forms. Used in 1944 with the SCR-584 fire-control radar, an electrical director and the proximity fuze, it became one of the most effective heavy anti-aircraft systems of the war, with great success against V-1 flying bombs on the south coast of England and around Antwerp.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.service, v: t('Mart 1940’ta kabul edildi', 'Adopted in March 1940') },
      { k: K.shell, v: t('Yaklaşık 10,6 kg', 'About 10.6 kg') },
      { k: K.mv, v: t('Yaklaşık 820 m/sn', 'About 820 m/s') },
      { k: K.rate, v: t('Dakikada yaklaşık 20 (M1A1)', 'About 20 rounds per minute (M1A1)') },
    ],
    sections: [
      {
        h: t('Daha büyük bir top', 'A bigger gun'),
        p: [
          t(
            'ABD ordusunun 1930’lardaki ağır uçaksavar topu 3 inçlik (76 mm) M3’tü. Bombardıman uçakları hızlanıp yükseldikçe daha güçlü bir top gerekti ve 90 mm’lik M1 1940’ta kabul edildi. Top dört açılır kollu, yuvarlak platformlu bir lafete oturur; mevziye girince tekerlekler kaldırılır ve top kolların üstünde durur.',
            'The US Army’s heavy anti-aircraft gun in the 1930s was the 3-inch (76 mm) M3. As bombers grew faster and flew higher a more powerful gun was needed, and the 90 mm M1 was adopted in 1940. The gun sits on a mount with four folding outriggers and a round platform; when it goes into action the wheels are lifted and the gun rests on the outriggers.',
          ),
          t(
            'M1A1’e yaylı bir mermi itici ve uzaktan kumandayla çevrilebilen bir lafet eklendi; böylece toplar atış hesaplayıcısından gelen bilgiyle kendiliğinden yönlendirilebildi. Savaşın sonlarında gelen M2 lafeti topu ayrıca yer hedeflerine de ateş edebilir hâle getirdi.',
            'The M1A1 added a spring rammer and a mount that could be driven by remote control, so the guns could be laid automatically from the director’s data. The M2 mount that came late in the war also allowed the gun to fire at ground targets.',
          ),
        ],
      },
      {
        h: t('Radar ve yakınlık tapası', 'Radar and the proximity fuze'),
        p: [
          t(
            '1944 yazında Almanya V-1 uçan bombalarını Londra’ya ve sonra Anvers’e göndermeye başladı. Mikrodalga SCR-584 radarı hedefi izliyor, M9 elektrikli hesaplayıcı topları yönlendiriyor, yakınlık tapası da merminin hedefin yanından geçerken patlamasını sağlıyordu. Bu sistemle 90 mm’lik bataryaların düşürme oranı büyük ölçüde arttı.',
            'In the summer of 1944 Germany began launching V-1 flying bombs at London and later at Antwerp. The microwave SCR-584 radar tracked the target, the M9 electrical director laid the guns, and the proximity fuze made the shell burst as it passed near the target. With this system the kill rate of the 90 mm batteries rose sharply.',
          ),
          t(
            'Topun kendisi de başka silahlara temel oldu: M26 Pershing tankının ve M36 tank avcısının 90 mm’lik topu bu uçaksavar topundan geliştirildi.',
            'The gun itself also became the basis for other weapons: the 90 mm gun of the M26 Pershing tank and the M36 tank destroyer was developed from this anti-aircraft gun.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dakikada 20 atış yapar ve zaman tapalı mermiyle ateş eder. Ağır toplar arasında nişan aletlerinden en çok yararlananlardandır: atış kontrol radarı ve yakınlık tapasıyla isabeti belirgin biçimde artar.',
        'In the game it fires 20 rounds a minute with time-fuzed shells. It is among the heavy guns that gain most from sights: the gun-laying radar and the proximity fuze raise its hit rate markedly.',
      ),
    ],
  },
  {
    id: 'aa41',
    name: t('8,8 cm Flak 41', '8.8 cm Flak 41'),
    summary: t(
      '88’liğin yeni nesli: 1.000 m/sn namlu hızı, 11 km’yi aşan etkili tavan; ama yalnız 556 adet üretildi.',
      'The new generation of the 88: 1,000 m/s muzzle velocity and an effective ceiling above 11 km, but only 556 were built.',
    ),
    lead: t(
      '8,8 cm Flak 41, Rheinmetall-Borsig’in Flak 36’nın yerini alması için geliştirdiği yeni nesil 88 mm’lik uçaksavar topudur. Daha uzun kovanlı fişeği ve uzun namlusuyla 1.000 m/sn namlu hızına ulaşır; mermisi daha yükseğe ve daha kısa sürede çıkar. Ama karmaşık ve pahalıydı: ilk toplar 1943’te teslim edildi ve yalnız 556 adet üretildi, çoğu Almanya’nın kendi hava savunmasında kullanıldı.',
      'The 8.8 cm Flak 41 is the new-generation 88 mm anti-aircraft gun that Rheinmetall-Borsig developed to replace the Flak 36. With a longer-cased cartridge and a long barrel it reaches a muzzle velocity of 1,000 m/s, and its shell climbs higher in less time. But it was complex and expensive: the first guns were delivered in 1943, only 556 were built, and most served in the air defence of Germany itself.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Rheinmetall-Borsig', 'Rheinmetall-Borsig') },
      { k: K.service, v: t('1943 (ilk teslimat)', '1943 (first deliveries)') },
      { k: K.mv, v: t('Yaklaşık 1.000 m/sn', 'About 1,000 m/s') },
      { k: K.rate, v: t('Dakikada 20–25', '20–25 rounds per minute') },
      { k: K.ceiling, v: t('Etkili yaklaşık 11.300 m', 'Effective about 11,300 m') },
      { k: K.built, v: t('556', '556') },
    ],
    sections: [
      {
        h: t('Daha yükseğe, daha çabuk', 'Higher and faster'),
        p: [
          t(
            'Luftwaffe, 1939’da daha yükseğe ulaşan bir ağır uçaksavar topu istedi. Flak 36’nın etkili tavanı yaklaşık 8 km’ydi ve mermi bu yüksekliğe çıkana kadar uçak birkaç kilometre yol alıyordu. Flak 41’in daha güçlü fişeği, merminin hem daha yükseğe çıkmasını hem de hedefe daha çabuk varmasını sağladı; böylece hesaplanan noktadan sapma azaldı.',
            'In 1939 the Luftwaffe asked for a heavy anti-aircraft gun that reached higher. The Flak 36 had an effective ceiling of about 8 km, and by the time its shell got there an aircraft had flown several kilometres. The Flak 41’s more powerful cartridge let the shell climb higher and reach the target sooner, reducing the error from the calculated point.',
          ),
          t(
            'Top, alçak bir döner tabla üstüne oturur ve yüksek bir kalkan taşır; bu yüzden Flak 36’dan kolay ayırt edilir.',
            'The gun sits on a low turntable and carries a tall shield, which makes it easy to tell apart from the Flak 36.',
          ),
        ],
      },
      {
        h: t('Az ve geç', 'Too few, too late'),
        p: [
          t(
            'Geliştirme uzun sürdü ve ilk toplarda boş kovanların çıkarılmasında sorunlar yaşandı. Üretim pahalıydı ve sınırlı kaldı; 556 adetle Flak 36’nın yerini alamadı. Toplar daha çok Müttefik bombardıman uçaklarının yöneldiği Almanya’nın sanayi bölgelerinin savunmasına verildi.',
            'Development took a long time and the early guns had trouble extracting spent cases. Production was expensive and stayed limited; with 556 built it could not replace the Flak 36. The guns went mostly to the defence of Germany’s industrial regions, which Allied bombers were targeting.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 1.000 m/sn’lik namlu hızıyla mermisi tavana Flak 36’nınkinden çok daha çabuk çıkar; etkili tavanı 11,3 km’dir. Gerçekte olduğu gibi pahalı bir toptur ve araştırma ağacının sonlarında açılır.',
        'In the game its 1,000 m/s muzzle velocity gets the shell to altitude much sooner than the Flak 36, and its effective ceiling is 11.3 km. As in reality it is an expensive gun, unlocked late in the research tree.',
      ),
    ],
  },
  {
    id: 'aa105',
    name: t('10,5 cm Flak 38', '10.5 cm Flak 38'),
    summary: t(
      'Almanya’yı savunan sabit bataryaların ağır topu: 8,8 cm ile 12,8 cm arasında, elektrikli nişan ve doldurma düzenli.',
      'The heavy gun of the fixed batteries defending Germany: between the 8.8 cm and the 12.8 cm, with electric laying and loading.',
    ),
    lead: t(
      '10,5 cm Flak 38, Alman hava kuvvetlerinin ağır uçaksavar topudur. 1930’ların başında 8,8 cm’in yerini alacak daha güçlü bir top için Rheinmetall ve Krupp tasarımları denendi; Rheinmetall’in topu 1937’de Flak 38 olarak hizmete girdi. Geliştirilmiş biçimi Flak 39 ile birlikte 4.200 kadar üretildi. Çoğu Almanya’daki sabit mevzilerde ve demiryolu flak trenlerinde kullanıldı.',
      'The 10.5 cm Flak 38 was the German air force’s heavy anti-aircraft gun. In the early 1930s Rheinmetall and Krupp designs were tried for a more powerful gun to replace the 8.8 cm; Rheinmetall’s gun entered service in 1937 as the Flak 38. Together with its improved form, the Flak 39, about 4,200 were built. Most were used in fixed positions in Germany and on railway flak trains.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.service, v: t('1937', '1937') },
      { k: K.shell, v: t('Yaklaşık 15,1 kg', 'About 15.1 kg') },
      { k: K.mv, v: t('Yaklaşık 880 m/sn', 'About 880 m/s') },
      { k: K.rate, v: t('Dakikada 10–15', '10–15 rounds per minute') },
      { k: K.ceiling, v: t('Etkili yaklaşık 9,5 km, en çok 11,4 km', 'About 9.5 km effective, 11.4 km at most') },
      { k: K.crew, v: t('10', '10') },
      { k: K.built, v: t('Yaklaşık 4.200 (Flak 38 ve 39)', 'About 4,200 (Flak 38 and 39)') },
    ],
    sections: [
      {
        h: t('Ağır ve elektrikli', 'Heavy and electric'),
        p: [
          t(
            'Top 15 kg’lık mermisiyle 8,8 cm’den daha yükseğe ve daha güçlü ateş eder. Ağırlığı 10 tonu bulduğu için elle kolay yönlendirilemezdi: Flak 38’de nişan ve doldurma elektrikle yapılır, atış hesaplayıcısından gelen bilgiyle top yönlendirilirdi. Flak 39’da elektrik ve nişan düzeni yeniden düzenlendi.',
            'With its 15 kg shell the gun fires higher and harder than the 8.8 cm. At around 10 tonnes it could not easily be laid by hand: on the Flak 38 laying and loading were electric, and the gun was laid from the predictor’s data. On the Flak 39 the electrical and laying arrangements were reworked.',
          ),
        ],
      },
      {
        h: t('Reich savunmasında', 'In the defence of the Reich'),
        p: [
          t(
            'Ağırlığı yüzünden cephede az kullanıldı; asıl görevi Alman şehirlerini ve sanayi bölgelerini gece ve gündüz bombardımanlarına karşı savunmaktı. Bir kısmı demiryolu vagonlarına kondu ve tehdit altındaki bölgeye trenle taşındı.',
            'Because of its weight it saw little use at the front; its main task was defending German cities and industrial areas against night and day bombing. Some were mounted on railway wagons and moved by train to threatened areas.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda 8,8 cm ile 12,8 cm arasında bir ağır toptur: zaman tapalı mermiyle 9,5 km’ye kadar etkili ateş eder, dakikada 13 atış yapar. Ağır mermisi geniş bir alana parça saçar; pahalıdır ve namlusu yavaş döner.',
        'In the game it is a heavy gun between the 8.8 cm and the 12.8 cm: it fires time-fuzed shells effectively up to 9.5 km at 13 rounds a minute. Its heavy shell scatters splinters over a wide area; it is expensive and its barrel turns slowly.',
      ),
    ],
  },
  {
    id: 'aa100',
    name: t('100 mm KS-19', '100 mm KS-19'),
    summary: t(
      '1948’de kabul edilen Sovyet ağır uçaksavar topu: 1955’e dek 10.000’den fazla üretildi, bataryaları radar ve hesaplayıcıyla yönetildi.',
      'The Soviet heavy anti-aircraft gun adopted in 1948: more than 10,000 were built by 1955, and its batteries were directed by radar and a director.',
    ),
    lead: t(
      '100 mm KS-19 (resmî adıyla 1947 modeli 100 mm uçaksavar topu), 8 numaralı fabrikanın tasarım bürosunda L. V. Lyulyev’in yönetiminde geliştirildi ve 1948’de kabul edildi. 15,6 kg’lık mermisini 900 m/sn ile atar; VM-30 zaman tapasıyla 12,7 km yüksekliğe ulaşır. 1951’de birliklere giren KS-19M’de namluyu batarya hesaplayıcısına bağlı hidrolik bir sürme düzeni çevirir, mermi ise yine elle doldurulur. 1948–1955 arasında bütün biçimleriyle 10.151 adet üretildi.',
      'The 100 mm KS-19 (officially the 100 mm anti-aircraft gun model 1947) was developed at the Plant No. 8 design bureau under L. V. Lyulyev and adopted in 1948. It fires a 15.6 kg shell at 900 m/s and reaches 12.7 km with the VM-30 time fuze. On the KS-19M, which reached the units in 1951, a hydraulic drive linked to the battery director lays the barrel, while the rounds are still loaded by hand. 10,151 of all versions were built between 1948 and 1955.',
    ),
    facts: [
      { k: K.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: K.maker, v: t('8 numaralı fabrikanın tasarım bürosu; baş tasarımcı L. V. Lyulyev', 'Plant No. 8 design bureau; chief designer L. V. Lyulyev') },
      { k: K.service, v: t('1948', '1948') },
      { k: K.shell, v: t('15,6 kg (O-415 parçalanma mermisi)', '15.6 kg (O-415 fragmentation shell)') },
      { k: K.mv, v: t('Yaklaşık 900 m/sn', 'About 900 m/s') },
      { k: K.rate, v: t('Dakikada 14–15', '14–15 rounds per minute') },
      { k: K.ceiling, v: t('VM-30 zaman tapasıyla en çok 12,7 km', 'Up to 12.7 km with the VM-30 time fuze') },
      { k: K.crew, v: t('7', '7') },
      { k: K.built, v: t('10.151 (bütün biçimleri, 1948–1955)', '10,151 (all versions, 1948–1955)') },
    ],
    sections: [
      {
        h: t('Ağır mermi, elle doldurma', 'A heavy shell, loaded by hand'),
        p: [
          t(
            'Topun kökeni M. N. Loginov’un 1940’ta denenen 100 mm’lik topuna dayanır; KS-19’un tasarımı Temmuz 1947’de tamamlandı. Top dört tekerlekli bir platformla çekilir. Fişekler tek parçadır ve 30 kg’ı bulur; 1955’ten önceki toplarda tokmak yoktu, mermiyi doldurucular elle sürerdi.',
            'The gun goes back to M. N. Loginov’s 100 mm gun, test-fired in 1940; the KS-19 design was finished in July 1947. It is towed on a four-wheeled platform. The rounds are one-piece and weigh about 30 kg; guns built before 1955 had no rammer, and the loaders rammed the rounds by hand.',
          ),
          t(
            '1950’de kararlaştırılan iyileştirmeyle gelen KS-19M’de namlu, PUAZO atış hesaplayıcısından gelen bilgiyle GSP-100 hidrolik sürme düzeniyle yönlendirilir; el çarkları yedekte kalır. 1955’teki KS-19M2’de tapa ayarlama, sürme, kamanın kapanması ve ateşleme de makineleşti.',
            'On the KS-19M, the result of an upgrade decided in 1950, the barrel is laid from the PUAZO director’s data by the GSP-100 hydraulic drive, with the handwheels kept as a back-up. On the KS-19M2 of 1955, fuze setting, ramming, breech closing and firing were mechanised as well.',
          ),
        ],
      },
      {
        h: t('Radarla yönetilen bataryalar', 'Radar-directed batteries'),
        p: [
          t(
            'Bataryanın asıl atış yöntemi, SON-4 atış kontrol radarının verisiyle PUAZO-6 hesaplayıcısının yönettiği atıştı. ABD’nin SCR-584 radarının parçalarından uyarlanan SON-4 1951’de hizmete girdi; aynı yıl bataryalara D-49 stereo mesafe ölçeri de verildi.',
            'The battery’s main method of fire was fire directed by the PUAZO-6 director on data from the SON-4 fire-control radar. The SON-4, adapted from components of the American SCR-584 radar, entered service in 1951; the same year the batteries were also given the D-49 stereo rangefinder.',
          ),
          t(
            'ABD istihbaratı topu 1952’de “M1949” adıyla tanıyordu ve en önemli bölgelerin hava savunma birliklerine yeni verildiğini yazıyordu. KS-19 1955’te Çin’e de ulaştı ve orada Type 59 adıyla kopyalandı.',
            'In 1952 US intelligence knew the gun as the “M1949” and reported that it had just been issued to the air defence units of the most important areas. The KS-19 reached China in 1955 and was copied there as the Type 59.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 10,9 km’ye kadar etkili ateş eder ve dakikada 15 atış yapar. 15,6 kg’lık mermisi 10,5 cm Flak 38’inki kadar ağırdır ve aynı genişlikte parça saçar; ondan daha yükseğe çıkar ve daha ucuzdur.',
        'In the game it fires time-fuzed shells effectively up to 10.9 km at 15 rounds a minute. Its 15.6 kg shell is as heavy as the 10.5 cm Flak 38’s and scatters splinters as widely; it reaches higher than the Flak 38 and is cheaper.',
      ),
    ],
  },
  {
    id: 'aa113',
    name: t('QF 4,5 inç', 'QF 4.5-inch'),
    summary: t(
      'Kraliyet Donanması’nın topundan alınan İngiliz sabit ağır uçaksavar topu: betona bağlı ayağı ve arkası açık kalkanıyla şehirleri ve limanları korudu.',
      'A British static heavy anti-aircraft gun taken from a Royal Navy design: on a pedestal bolted to concrete, inside an open-backed shield, it guarded cities and ports.',
    ),
    lead: t(
      'QF 4,5 inç Mk II, Kraliyet Donanması’nın 4,5 inçlik (gerçek çapı 4,45 inç, 113 mm) topunun kara ordusu için yapılmış sabit uçaksavar biçimidir. 1938’de kara hizmetine kabul edildi; ilk top Şubat 1939’da mevziye girdi. Betona gömülü bir bağlantıya cıvatalanan tek bir ayağın üstünde, arkası açık çelik bir kalkanın içinde durur; 15 tonu bulan ağırlığı yüzünden yalnız sabit mevzilerde kullanıldı. Haziran 1940’ta Britanya’nın uçaksavar tümenlerinde 344 tane vardı.',
      'The QF 4.5-inch Mk II is the static anti-aircraft form, made for the army, of the Royal Navy’s 4.5-inch gun (actual bore 4.45 in, 113 mm). It was approved for land service in 1938, and the first gun was emplaced in February 1939. It stands on a single pedestal bolted to a holdfast set in concrete, inside an open-backed steel shield; at around 15 tonnes it was used only in fixed positions. In June 1940 Britain’s anti-aircraft divisions had 344 of them.',
    ),
    facts: [
      { k: K.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: K.service, v: t('1938’de kara hizmetine kabul edildi; ilk top Şubat 1939’da mevzide', 'Approved for land service in 1938; first gun emplaced in February 1939') },
      { k: K.shell, v: t('Yaklaşık 24,7 kg (54 libre 7 ons)', 'About 24.7 kg (54 lb 7 oz)') },
      { k: K.mv, v: t('Yaklaşık 732 m/sn (2.400 ft/sn)', 'About 732 m/s (2,400 ft/s)') },
      { k: K.rate, v: t('Dakikada 8–10', '8–10 rounds per minute') },
      { k: K.ceiling, v: t('En çok yaklaşık 13,4 km; etkili yaklaşık 10,5 km', 'About 13.4 km at most; about 10.5 km effective') },
    ],
    sections: [
      {
        h: t('Donanmanın topu karada', 'A naval gun ashore'),
        p: [
          t(
            'Kara ordusu 1920’lerde ve 1930’ların başında 4,7 inçlik bir uçaksavar topu üzerinde çalışmıştı; sonunda onun yerine donanmanın 4,5 inçlik topunu benimsedi. Top 1936’da denendi ve Ekim 1937’de üretimdeydi. Ağırlığı yüzünden seyyar bir lafete konmadı; her top bir top çukurundaki beton bağlantıya cıvatalandı.',
            'In the 1920s and early 1930s the army had worked on a 4.7-inch anti-aircraft gun; in the end it adopted the navy’s 4.5-inch gun instead. The gun was tried in 1936 and was in production by October 1937. Because of its weight it was never put on a mobile carriage; each gun was bolted to a concrete holdfast in a gun pit.',
          ),
          t(
            'Elle doldurulan 24,7 kg’lık mermiler için 1940’ta elektrikli bir tokmak eklendi ve top dakikada 8 atışa ulaştı; sonradan gelen makineli tapa ayarlayıcısı bunu 10’a çıkardı. Top ve tapa, hesaplayıcıdan Magslip alıcılarıyla gelen bilgiye göre göstergeler çakıştırılarak ayarlanırdı.',
            'For the 24.7 kg shells, at first loaded by hand, an electric rammer was added in 1940 and the gun reached 8 rounds a minute; the machine fuze setter that came later raised this to 10. The gun was laid and the fuzes set by matching pointers to the data sent from the predictor to Magslip receivers.',
          ),
        ],
      },
      {
        h: t('Şehirlerin ve limanların savunmasında', 'Defending cities and ports'),
        p: [
          t(
            'Toplar çoğunlukla dört toplu bataryalar hâlinde kuruldu, Londra’da kimi mevzilerde sekiz top vardı; Haziran 1942’de 4,5 inçlik topların bulunduğu 98 mevzi vardı. Kıyıya yakın mevzilere, top gemilere karşı da kullanılabilsin diye −9,5°’ye kadar inebilen Mk IA ayağı ve yarı zırh delici mermiler verildi. Bazı toplar Malta, Singapur ve Aden gibi üslere de gönderildi.',
            'The guns were mostly set up in four-gun batteries, and some London sites had eight; in June 1942 there were 98 sites with 4.5-inch guns. Positions near the coast were given the Mk IA mounting, which could depress to −9.5°, and semi-armour-piercing shells so that the gun could also be used against ships. Some guns were also sent to bases such as Malta, Singapore and Aden.',
          ),
          t(
            'Ağustos 1943’ten itibaren birçoğu yerinde 3,7 inç Mk VI’ya dönüştürüldü: aynı ayağa 3,7 inçlik bir namlu takıldı. Top 1951’de hizmet dışı ilan edildi.',
            'From August 1943 many were converted in place to the 3.7-inch Mk VI by fitting a 3.7-inch barrel to the same mounting. The gun was declared obsolete in 1951.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 10,5 km’ye kadar etkili ateş eder. 24,7 kg’lık mermisi neredeyse 12,8 cm Flak 40’ınki kadar geniş bir alana parça saçar; ama dakikada ancak 9 kadar atış yapar ve namlusu yavaş döner.',
        'In the game it fires time-fuzed shells effectively up to 10.5 km. Its 24.7 kg shell scatters splinters over almost as wide an area as the 12.8 cm Flak 40’s, but it fires only about 9 rounds a minute and its barrel turns slowly.',
      ),
    ],
  },
  {
    id: 'aa120',
    name: t('120 mm M1', '120 mm M1'),
    summary: t(
      'ABD’nin çok yüksekten gelen bombardıman uçaklarına karşı geliştirdiği ağır uçaksavar topu: “stratosfer topu” diye anıldı, yalnız 550 adet üretildi.',
      'The US heavy anti-aircraft gun developed against very high-flying bombers: called the “Stratosphere” gun, only 550 were built.',
    ),
    lead: t(
      '120 mm M1, ABD ordusunun 30.000 fit (9 km) dolayında uçan hızlı bombardıman uçaklarına karşı geliştirdiği ağır uçaksavar topudur. Geliştirmesi Haziran 1939’da onaylandı: top 50 libre (22,7 kg) mermiyi 3.100 ft/sn (945 m/sn) ile atacak ve 56.000 fit (17 km) yüksekliğe çıkaracaktı. Bu kadar ağır bir mermi elle doldurulamayacağı için güçle çalışan bir doldurma tablası ve tokmak gerekti; tokmağa bağlı otomatik tapa ayarlayıcısıyla top dakikada 10 atış yapabildi. 1944’te standart kabul edildi, ama yalnız 550 adet üretildi.',
      'The 120 mm M1 is the heavy anti-aircraft gun the US Army developed against fast bombers flying at around 30,000 ft (9 km). Its development was approved in June 1939: it was to fire a 50 lb (22.7 kg) shell at 3,100 ft/s (945 m/s) to an altitude of 56,000 ft (17 km). Because so heavy a round could not be loaded by hand, it needed a power-operated loading tray and rammer, and with an automatic fuze setter geared to the rammer it could fire 10 rounds a minute. It was standardized in 1944, but only 550 were built.',
    ),
    facts: [
      { k: K.country, v: t('ABD', 'USA') },
      { k: K.service, v: t('1944’te standart kabul edildi (geliştirme 1939’da onaylandı)', 'Standardized in 1944 (development approved in 1939)') },
      { k: K.shell, v: t('22,7 kg (50 libre, M73 yüksek patlayıcı)', '22.7 kg (50 lb, M73 high explosive)') },
      { k: K.mv, v: t('945 m/sn (3.100 ft/sn)', '945 m/s (3,100 ft/s)') },
      { k: K.rate, v: t('Dakikada 10', '10 rounds per minute') },
      { k: K.feed, v: t('Mermi ve kovan birlikte tablaya konur; elektrikli tokmak', 'Projectile and case placed together on the tray; power rammer') },
      { k: K.ceiling, v: t('En büyük dikey menzil yaklaşık 17,5 km; tapanın sınırladığı etkili eğik menzil yaklaşık 14,6 km', 'Maximum vertical range about 17.5 km; fuze-limited effective slant range about 14.6 km') },
      { k: K.built, v: t('550', '550') },
    ],
    sections: [
      {
        h: t('Stratosfer topu', 'The “Stratosphere” gun'),
        p: [
          t(
            'ABD ordusu 1918’de de 120 mm’lik bir uçaksavar topu denemiş, sonuç alamayınca çalışmayı 1921’de bırakmıştı. 1930’ların sonunda bombardıman uçaklarının uçuş yüksekliği 30.000 fiti aşınca proje Haziran 1939’da yeniden başladı. Amaç, geniş arka bölgeleri yüksekten gelen hızlı bombardıman uçaklarına karşı korumaktı.',
            'The US Army had tried a 120 mm anti-aircraft gun in 1918 and, finding it unsatisfactory, dropped the work in 1921. When bombing altitudes passed 30,000 ft in the late 1930s, the project was revived in June 1939. Its aim was to protect large rear areas against fast bombers flying high.',
          ),
          t(
            'Mermi ve kovan birlikte doldurma tablasına konur; kamla çalışan tokmak kovanı, kovan da mermiyi içeri iter. Namluyu uzaktan kumandalı hidrolik motorlar çevirir, el çarkları yedektedir. Topun doğrudan atış nişangâhı yoktur: yalnız hesaplayıcıdan gelen bilgiyle ateş eder.',
            'The projectile and the cartridge case are placed together on the loading tray; the cam-driven rammer pushes the case, and the case pushes the shell home. Remote-controlled hydraulic motors lay the barrel, with handwheels as a back-up. The gun has no direct-fire sights: it fires only on data from the director.',
          ),
        ],
      },
      {
        h: t('Ağır, karmaşık ve geç', 'Heavy, complex and late'),
        p: [
          t(
            'Yürüyüş ağırlığı 28 tonu bulan top taşınması zor bir silahtı ve geliştirmesi ile üretimi 90 mm’nin bir yıldan fazla gerisinde kaldı. Bu yüzden 550 adetle sınırlı kaldı ve Avrupa’ya hiç gönderilmedi; Şubat 1945’te Filipinler’e giden bir tabur düşman uçağına hiç ateş etmedi. Ordunun silah tasarımcıları onu yine de Müttefik ordularının yüksekten gelen uçakları düşürmek için sahip olduğu en iyi top sayıyordu.',
            'Weighing about 28 tonnes in travelling order, the gun was hard to move, and its development and production lagged more than a year behind the 90 mm’s. It was therefore limited to 550 and never shipped to Europe; a battalion sent to the Philippines in February 1945 never fired at an enemy aircraft. Even so, Ordnance designers regarded it as the best gun the Allied armies had for bringing down aircraft at high altitudes.',
          ),
          t(
            'Asıl hizmetini 1945’ten sonra gördü: ABD’nin şehirlerini ve sanayi bölgelerini koruyan uçaksavar taburlarında kullanıldı, 1954’ten itibaren yerini Nike Ajax füzelerine bıraktı.',
            'It saw its main service after 1945, with the anti-aircraft battalions that guarded US cities and industrial areas, and from 1954 it gave way to Nike Ajax missiles.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda zaman tapalı mermiyle 12,8 km’ye kadar etkili ateş eder; 945 m/sn’lik namlu hızıyla mermisi bu yüksekliğe yaklaşık 35 saniyede çıkar. Dakikada 10 atış yapar, namlusu yavaş döner ve pahalıdır.',
        'In the game it fires time-fuzed shells effectively up to 12.8 km; with its 945 m/s muzzle velocity the shell reaches that height in about 35 seconds. It fires 10 rounds a minute, its barrel turns slowly, and it is expensive.',
      ),
    ],
  },
  {
    id: 'aa120j',
    name: t('Type 3 12 cm', 'Type 3 12 cm'),
    summary: t(
      'Japon ordusunun 1943’te kabul ettiği sabit ağır uçaksavar topu: Tokyo, Osaka ve Kobe’yi koruyan bataryalarda B-29’lara karşı kullanıldı.',
      'The fixed heavy anti-aircraft gun adopted by the Japanese army in 1943, used against B-29s in the batteries guarding Tokyo, Osaka and Kobe.',
    ),
    lead: t(
      'Type 3 12 cm, Japon ordusunun 1943’te kabul ettiği ağır uçaksavar topudur. Donanmanın 12,7 cm’lik Type 89 çift amaçlı topundan geliştirildi, ama çapı 120 mm’dir ve iki topun parçaları birbirine uymaz. Baştan sabit mevzi için tasarlandı: beton kaideye oturur, büyük bir çelik kalkan kamayı ve mürettebatın çoğunu örter. 14 km yüksekliğe ulaşabildiği için önemli şehirlerin ve sanayi bölgelerinin savunmasına verildi; 120 ile 160 arasında üretildi.',
      'The Type 3 12 cm is the heavy anti-aircraft gun adopted by the Japanese army in 1943. It was developed from the navy’s 12.7 cm Type 89 dual-purpose gun, but its bore is 120 mm and the two guns’ parts are not interchangeable. It was designed from the start for fixed positions: it sits on a concrete base, and a large steel housing covers the breech and most of the crew. Because it could reach 14 km, it went to the defence of key cities and industrial areas; between 120 and 160 were built.',
    ),
    facts: [
      { k: K.country, v: t('Japonya', 'Japan') },
      { k: K.service, v: t('1943', '1943') },
      { k: K.mv, v: t('Yaklaşık 855–860 m/sn', 'About 855–860 m/s') },
      { k: K.rate, v: t('Dakikada 15 (ABD incelemesi; bataryadakiler 30 diyordu)', '15 rounds per minute (US inspection; battery personnel claimed 30)') },
      { k: K.ceiling, v: t('En büyük yükseklik yaklaşık 14 km; etkili yükseklik 12 km', 'Maximum height about 14 km; effective height 12 km') },
      { k: K.built, v: t('Yaklaşık 120–160 (kaynaklar ayrışıyor)', 'About 120–160 (sources differ)') },
    ],
    sections: [
      {
        h: t('Betonun üstünde, kalkanın altında', 'On concrete, under a steel housing'),
        p: [
          t(
            'ABD’li uzmanlar Kyushu’da inceledikleri topları, hiç hareket kabiliyeti olmayan, “beton kaidelere kalıcı olarak yerleştirilmiş” toplar olarak anlattı. Namlu 6,7 m uzunluğundadır; top −8° ile +90° arasında yükselir ve tam tur döner.',
            'US investigators described the guns they examined in Kyushu as “permanently emplaced in concrete mountings”, with no tactical mobility. The barrel is 6.7 m long; the gun elevates from −8° to +90° and traverses through a full circle.',
          ),
          t(
            'Mermi bir doldurma tablasından güçle çalışan tokmakla sürülür; tapa, tabla yerine dönerken dişli bir kremayerle kendiliğinden ayarlanır. Yön, yükseklik ve tapa bilgisi atış hesaplayıcısından elektrikle gelir; nişancılar bir göstergeyi sıfırlayarak topu ayarlar. Top elektrik motoruyla çalışan hidrolik bir sürme düzeniyle çevrilir.',
            'The round is rammed from a loading tray by a power rammer, and the fuze is set automatically by a toothed rack as the tray swings into place. Azimuth, elevation and fuze data come electrically from the director, and the layers set the gun by zeroing a meter. The gun is turned by a hydraulic drive powered by an electric motor.',
          ),
        ],
      },
      {
        h: t('B-29’lara karşı', 'Against the B-29'),
        p: [
          t(
            'Toplar Tokyo, Osaka, Kobe, Yawata ve Sumatra’daki Palembang’ın çevresine kuruldu. 12 km’lik etkili yüksekliğiyle, 1944–1945’te Japonya’ya yüksekten gelen B-29’lara erişebilen ender Japon toplarındandı; Tokyo üstünde 10’dan fazla B-29 düşürdüğü kabul edilir. Ama 120–160 adetlik üretim bütün ülkeyi korumaya yetmekten çok uzaktı.',
            'The guns were set up around Tokyo, Osaka, Kobe, Yawata and Palembang on Sumatra. With an effective height of 12 km, it was one of the few Japanese guns that could reach the B-29s flying high over Japan in 1944–1945, and it is credited with more than 10 B-29s over Tokyo. But a production of 120–160 guns was nowhere near enough to protect the whole country.',
          ),
          t(
            'Topun iki parçası bugün Japonya’da, Shimoshizu’daki hava savunma okulunda sergilenir: 2008’de Yokohama’da toprak altından çıkarılan bir namlu ve 2021’de Tokyo’nun Adachi semtinde bulunan bir top gövdesi.',
            'Two pieces of the gun are on display today at the air defence school at Shimoshizu in Japan: a barrel dug up in Yokohama in 2008 and a gun body found in Tokyo’s Adachi ward in 2021.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda en yükseğe etkili ateş eden toplardandır: zaman tapalı mermiyle 12 km’ye kadar etkilidir ve dakikada 15 atış yapar. 23,4 kg’lık mermisi geniş bir alana parça saçar; ama oyundaki en pahalı toptur ve namlusu yavaş döner.',
        'In the game it is among the guns that fire effectively highest: with time-fuzed shells it is effective up to 12 km, and it fires 15 rounds a minute. Its 23.4 kg shell scatters splinters over a wide area, but it is the most expensive gun in the game and its barrel turns slowly.',
      ),
    ],
  },
  {
    id: 'aa128',
    name: t('12,8 cm Flak 40', '12.8 cm Flak 40'),
    summary: t(
      'Almanya’nın en ağır uçaksavar topu: flak kulelerinin tepesinde ikiz kuleler hâlinde kullanıldı.',
      'Germany’s heaviest anti-aircraft gun, used in twin mounts on top of the flak towers.',
    ),
    lead: t(
      '12,8 cm Flak 40, Almanya’nın savaşta yaygın olarak kullandığı en ağır uçaksavar topudur. 26 kg’lık mermisini çok yükseğe atabiliyordu ve geniş bir alana parça saçıyordu. Ama taşınması zor olduğu için çoğunlukla sabit mevzilerde, demiryolu vagonlarında ve Berlin, Hamburg ve Viyana’daki dev beton flak kulelerinin tepesinde, ikiz toplu kuleler (Flakzwilling 40) hâlinde kullanıldı.',
      'The 12.8 cm Flak 40 is the heaviest anti-aircraft gun Germany used in numbers during the war. It could throw its 26 kg shell very high and spread splinters over a wide area. Because it was hard to move, however, it was used mostly in fixed positions, on railway wagons and, as twin-gun mounts (Flakzwilling 40), on top of the huge concrete flak towers of Berlin, Hamburg and Vienna.',
    ),
    facts: [
      { k: K.country, v: t('Almanya', 'Germany') },
      { k: K.maker, v: t('Rheinmetall-Borsig', 'Rheinmetall-Borsig') },
      { k: K.service, v: t('1942', '1942') },
      { k: K.shell, v: t('Yaklaşık 26 kg', 'About 26 kg') },
      { k: K.mv, v: t('Yaklaşık 880 m/sn', 'About 880 m/s') },
      { k: K.rate, v: t('Dakikada 10–12', '10–12 rounds per minute') },
    ],
    sections: [
      {
        h: t('Çok ağır bir top', 'A very heavy gun'),
        p: [
          t(
            '12,8 cm’lik top başlangıçta çekili bir silah olarak düşünüldü; ama ağırlığı yüzünden bu biçim pratik olmadı. Toplar sabit beton mevzilere ve demiryolu vagonlarına yerleştirildi. Bu büyüklükte bir topun mermisi ve namlusu elle kolayca yönetilemediği için doldurma ve nişan almada güç tahrikinden yararlanılırdı.',
            'The 12.8 cm gun was first conceived as a towed weapon, but its weight made that impractical. The guns were placed in fixed concrete emplacements and on railway wagons. Because the shell and barrel of a gun this size could not easily be handled by hand, powered drives were used for loading and laying.',
          ),
        ],
      },
      {
        h: t('Flak kuleleri', 'The flak towers'),
        p: [
          t(
            'Berlin, Hamburg ve Viyana’da savaş sırasında dev beton flak kuleleri (Flaktürme) yapıldı. Kulelerin tepesindeki ikiz 12,8 cm’lik toplar şehirlerin üstüne gelen bombardıman uçaklarına ateş ederken, kulelerin içi binlerce sivil için sığınak oldu. Kulelerin birçoğu bugün de ayaktadır.',
            'Huge concrete flak towers (Flaktürme) were built in Berlin, Hamburg and Vienna during the war. While the twin 12.8 cm guns on top fired at the bombers over the cities, the interiors sheltered thousands of civilians. Many of the towers still stand today.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda en ağır toptur: 26 kg’lık mermisi çok yükseğe çıkar ve parça yarıçapı geniştir. Ama dakikada ancak 10–12 atış yapar ve namlusu çok yavaş döner; hızla geçen uçağı izleyemez.',
        'In the game it is the heaviest gun: its 26 kg shell climbs very high with a wide splinter radius. But it fires only 10–12 rounds a minute and its barrel turns very slowly, so it cannot follow a fast-crossing aircraft.',
      ),
    ],
  },
];
