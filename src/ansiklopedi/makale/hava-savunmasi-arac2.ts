// Ansiklopedi makaleleri: İngiltere'nin ve Japonya'nın uçaksavar araçları (2026-12-25). Biçim hava-savunmasi-arac.ts ile aynı.
// Adresler liste.ts AA_ENCYCLOPEDIA'da: makalesi yazılmayan aracın adresi de olmaz (hangardaki bağlantı 404'e gitmesin).
//
// JGSDF araçları (M16, M19A1, M42): sayılar ve yıllar Japonca Vikipedi (M16対空自走砲, M19対空自走砲, M42ダスター自走高射機関砲,
// 87式自走高射機関砲); boya Japon Savunma Bakanlığı DSP Z 8001 (NDS Z 8201 renk no 2314, 7.5Y 3/1) ve Tsuchiura garnizonundaki
// M42'nin fotoğrafı. Aracın kendisi için kaynaklar ABD sürümünün makalesindeki gibi.
import { t } from '../tur';
import type { GunArticle } from './hava-savunmasi';
import { KV, BOFORS_MV, BOFORS_RATE, BOFORS_SHELL, M3_ENGINE, M50_MV, M50_ROUND, MAXSON_SIGHT } from './hava-savunmasi-arac';

const JGSDF = t('Japonya (ABD yapımı)', 'Japan (US-built)');

export const VEHICLE_ARTICLES_2: GunArticle[] = [
  {
    // Kaynaklar: en.wikipedia "Crusader tank" (Bingham 1969; Chamberlain ve Ellis 1981); valka.cz "Crusader III AA Mk.II / Mk.III" (Milsom 1976; Baryatinskiy
    // 2005); Quartermaster Section; Panzerserra Bunker "Crusader Mk.III AA Mk.II/Mk.III"; top: NavWeaps, OP 911; Skink'in şarjör değişimi: Samsonov 2023;
    // boya: miniatures.de (A.C.I. 533). Tambur değişim süresi belgesiz.
    id: 'crusaderaa2',
    name: t('Crusader AA Mk II', 'Crusader AA Mk II'),
    summary: t(
      'Crusader tankının gövdesinde, güçle dönen çok köşeli bir kulede iki 20 mm Oerlikon taşıyan İngiliz uçaksavar tankı; 1943.',
      'A British anti-aircraft tank of 1943: two 20 mm Oerlikons in a power-driven, many-sided turret on the hull of the Crusader tank.',
    ),
    lead: t(
      'Crusader AA Mk II, İngiliz ordusunun 40 mm Bofors’lu AA Mk I’in denemelerinden sonra zırhlı birlikleri için seçtiği uçaksavar tankıdır. Tek ağır top yerine hızlı atan iki 20 mm Oerlikon kondu; üstü açık yüksek kalkanın yerini alçak, çok köşeli ve zırhlı bir kule aldı. Prototip 1943 yazında Morris Motors’tan çıktı. Kule çok hızlı dönebiliyordu, ama dardı: komutan hem nişan alıyor hem ateş ediyor hem de telsize bakıyordu. Bu yüzden kısa süre sonra telsizin gövdeye taşındığı Mk III yapıldı.',
      'The Crusader AA Mk II was the anti-aircraft tank the British army chose for its armoured units after trials of the AA Mk I with its 40 mm Bofors. Two fast-firing 20 mm Oerlikons replaced the single heavy gun, and a low, many-sided armoured turret replaced the tall open shield. The prototype came from Morris Motors in the summer of 1943. The turret could turn very quickly, but it was cramped: the commander aimed and fired the guns and also worked the radio. The Mk III, with its radio moved to the hull, soon followed.',
    ),
    facts: [
      { k: KV.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: KV.maker, v: t('Nuffield (tank), Morris Motors (uçaksavar dönüşümü)', 'Nuffield (tank), Morris Motors (anti-aircraft conversion)') },
      { k: KV.service, v: t('1943–1944', '1943–1944') },
      { k: KV.chassis, v: t('Crusader III gövdesi, 19,7 ton', 'Crusader III hull, 19.7 tonnes') },
      { k: KV.gun, v: t('2 × 20 mm Oerlikon', '2 × 20 mm Oerlikon') },
      { k: KV.round, v: t('20 × 110 mm RB', '20 × 110 mm RB') },
      { k: KV.shell, v: t('0,12 kg tahrip-yangın', '0.12 kg high-explosive incendiary') },
      { k: KV.mv, v: t('Yaklaşık 830 m/sn', 'About 830 m/s') },
      { k: KV.rate, v: t('İki namluda dakikada 900 (seri)', '900 rounds per minute from both barrels (cyclic)') },
      { k: KV.ammo, v: t('60 mermilik tamburlar, araçta 600 mermi', '60-round drums, 600 rounds on the vehicle') },
      { k: KV.engine, v: t('Nuffield Liberty, V12 benzinli (340 bg)', 'Nuffield Liberty V12 petrol (340 hp)') },
      { k: KV.sight, v: t('Halka nişangâh; radar yok', 'Ring sight; no radar') },
      { k: KV.crew, v: t('4', '4') },
      { k: KV.built, v: t('Mk II ve Mk III birlikte yaklaşık 600 (238 diyen kaynak da var)', 'About 600, Mk II and Mk III together (one source says 238)') },
    ],
    sections: [
      {
        h: t('Bofors yerine iki Oerlikon', 'Two Oerlikons instead of a Bofors'),
        p: [
          t(
            '40 mm Bofors güçlü bir toptu, ama tankın üstünde yüksek bir kalkan istiyor, iri mermisi de çok yer tutuyordu. 20 mm Oerlikon’un mermisi çok daha hafifti; buna karşılık iki namlu birlikte dakikada 900 mermi atıyordu. Alçaktan ve hızla geçen bir uçağa birkaç saniye ateş edilebildiği için bu yoğunluk önemliydi. Toplar 60 mermilik tamburlardan beslenir, bir tambur sekiz saniyede boşalırdı. Araçta on tambur vardı; dolu bir tambur yaklaşık 29 kilogram geldiğinden kulede iki doldurucu çalışırdı.',
            'The 40 mm Bofors was a powerful gun, but on a tank it needed a tall shield, and its large rounds took up a lot of space. The shell of the 20 mm Oerlikon was much lighter, but two barrels together fired 900 rounds per minute. That volume of fire mattered, because a low, fast aircraft stayed in reach for only a few seconds. The guns were fed from 60-round drums, and one drum was empty after eight seconds. The vehicle carried ten of them. A full drum weighed about 29 kilograms, so two loaders worked in the turret.',
          ),
        ],
      },
      {
        h: t('Hızlı ama dar bir kule', 'A fast but cramped turret'),
        p: [
          t(
            'Kulenin önü 30, yanları 14 milimetre zırhtı. Topların üstündeki açıklıktan yukarı bakan nişancı, çatıdaki boru çerçeveye asılı halka nişangâhı kullanırdı. Kuleyi, gücünü tankın motorundan alan yağ basınçlı bir düzen döndürürdü. Düzen o kadar hızlıydı ki ağır kule hedefi geçip gidiyordu; bu yüzden kullanımda dönüş hızının sınırlandığı anlatılır. Kule üç kişi için çok dardı, çevreyi görmek de zordu.',
            'The turret had 30 millimetres of armour at the front and 14 at the sides. The gunner looked up through the opening above the guns and used a ring sight that hung from a tube frame on the roof. A hydraulic drive, powered by the tank’s own engine, turned the turret. It was so quick that the heavy turret tended to swing past the target, and the traverse speed is said to have been limited in use. For three men the turret was very tight, and it was hard to see out.',
          ),
        ],
      },
      {
        h: t('Yerdeki hedefler', 'Targets on the ground'),
        p: [
          t(
            'Mk III’te telsiz gövdeye, sürücünün yanına alındı ve açıklığın çevresine nişancıyı koruyan zırhlı kenarlar eklendi. Haziran 1944’te Normandiya’da görülen araçlar bu biçimdeydi. Müttefikler havaya hâkim olduğu için Crusader uçaksavarları uçaklara az ateş etti; bazı birlikler, özellikle 1. Polonya Zırhlı Tümeni, iki Oerlikon’u yerdeki hedeflere karşı kullandı. Normandiya’dan sonra zırhlı alaylardaki uçaksavar takımları dağıtıldı. Bir Mk III bugün Fransa’da, Saumur’daki tank müzesinde durur.',
            'In the Mk III the radio moved into the hull next to the driver, and armoured edges were added around the opening to protect the gunner. The vehicles seen in Normandy in June 1944 were of this type. Because the Allies controlled the air, the Crusader anti-aircraft tanks fired little at aircraft; some units, notably the 1st Polish Armoured Division, used the twin Oerlikons against targets on the ground. The anti-aircraft troops of the armoured regiments were disbanded after Normandy. One Mk III survives in the tank museum at Saumur in France.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda çekili Oerlikon’la aynı menzile sahiptir, ama iki namluyla iki kat hızlı atar. 120 mermilik seri sekiz saniyede biter; iki doldurucunun ağır tamburları değiştirmesi yaklaşık on saniye sürer. Bu süre belgelenmemiştir; benzer bir kulesi olan Skink’in denemelerine bakılarak tahmin edildi. İki namlu her yönde yataydan 10° aşağıya iner, yalnız tam arkada motor güvertesi yüzünden ancak 3° kadar. En çok 70° yükseldiği için tam tepesindeki uçağa ateş edemez. Mürettebat kulede olduğu için hasar alan bataryada en geç susan silahlardandır. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game it has the same range as the towed Oerlikon but fires twice as fast with its two barrels. A 120-round burst takes eight seconds, and the two loaders need about ten more to change the heavy drums. That time is not documented; it is an estimate based on the trials of the Skink, which had a similar turret. The two barrels depress 10° below the horizontal in every direction except straight to the rear, where the engine deck limits them to about 3°. It elevates to 70° at most, so it cannot fire at aircraft directly overhead. With its crew inside the turret, it is among the last weapons to fall silent when its battery is hit. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: type61tank.la.coocan.jp "73式装甲車試作車" (PANZER dergisi, Nisan 1980 ve Ağustos 1986); ja.wikipedia 73式装甲車; army-guide.com "Type 73";
    // 20 mm'nin bu araca takılması: PANZER'e dayanan Japonca derleme (wikiwiki.jp); top: dieschyren.de (FlaRakGrp 34), weaponsystems.net, globalsecurity;
    // kalan araçlar: wrecks.hatenablog.com 2024; boya NDS Z 8201 no 2314. Bağın çizimi yok, ölçüler seri Type 73'ün.
    id: 'subi2',
    name: t('SUB I-2 (Type 73 prototipi)', 'SUB I-2 (Type 73 prototype)'),
    summary: t(
      'Japonya’nın Type 73 zırhlı personel taşıyıcısı için yapılan dört prototipten biri: Mitsubishi’nin alüminyum gövdeli aracı, açık kupolasında 20 mm Rheinmetall topuyla; 1970.',
      'One of the four prototypes for Japan’s Type 73 armoured personnel carrier: Mitsubishi’s aluminium-hulled vehicle, with a 20 mm Rheinmetall gun on its open cupola; 1970.',
    ),
    lead: t(
      'SUB I-2, Japonya Öz Savunma Kuvvetleri’nin yeni zırhlı personel taşıyıcısı için yapılan prototiplerden biridir. Ordu 1967’de hızlı, yüzebilen, alüminyum zırhlı ve 20 mm top taşıyabilen bir araç istedi. Mitsubishi ile Komatsu ikişer araç yaptı; her birinin biri çelik, biri alüminyum gövdeliydi. SUB I-2, Mitsubishi’nin alüminyum aracıdır; Japon kaynakları denemeler sırasında kupolasına 20 mm’lik bir Rheinmetall Rh 202 takıldığını yazar. Aralık 1972’de bu araç seçildi ve küçük değişikliklerle Type 73 oldu, ama top seri araca geçmedi.',
      'The SUB I-2 was one of the prototypes for a new armoured personnel carrier of the Japan Self-Defense Forces. In 1967 the army asked for a fast, amphibious vehicle with aluminium armour that could carry a 20 mm gun. Mitsubishi and Komatsu each built two vehicles, one with a steel hull and one with an aluminium hull. The SUB I-2 was Mitsubishi’s aluminium vehicle; Japanese sources report that a 20 mm Rheinmetall Rh 202 was fitted to its cupola during the trials. In December 1972 it was chosen for service and, after small changes, became the Type 73, but the gun was not carried over to production vehicles.',
    ),
    facts: [
      { k: KV.country, v: t('Japonya', 'Japan') },
      { k: KV.maker, v: t('Mitsubishi Ağır Sanayi', 'Mitsubishi Heavy Industries') },
      { k: KV.service, v: t('Denemeler 1970–1971; bu topla hizmete girmedi', 'Trials 1970–1971; not adopted with this gun') },
      { k: KV.chassis, v: t('Type 73 prototipi, alüminyum gövde, 13,3 ton', 'Type 73 prototype, aluminium hull, 13.3 tonnes') },
      { k: KV.gun, v: t('20 mm Rheinmetall Rh 202', '20 mm Rheinmetall Rh 202') },
      { k: KV.round, v: t('20 × 139 mm', '20 × 139 mm') },
      { k: KV.shell, v: t('0,13 kg tahrip-yangın', '0.13 kg high-explosive incendiary') },
      { k: KV.mv, v: t('1.050–1.150 m/sn', '1,050–1,150 m/s') },
      { k: KV.rate, v: t('Dakikada 880–1.030 (seri)', '880–1,030 rounds per minute (cyclic)') },
      { k: KV.ammo, v: t('Sağdan ve soldan iki şerit; mermi sayısı bilinmiyor', 'Two belts, from the left and the right; number of rounds not known') },
      { k: KV.engine, v: t('Mitsubishi 4ZF, hava soğutmalı V4 dizel (300 bg)', 'Mitsubishi 4ZF air-cooled V4 diesel (300 hp)') },
      { k: KV.sight, v: t('Halka nişangâh; radar yok', 'Ring sight; no radar') },
      { k: KV.crew, v: t('4, ayrıca 8 asker (seri araç)', '4, plus 8 soldiers (production vehicle)') },
      { k: KV.built, v: t('1', '1') },
    ],
    sections: [
      {
        h: t('İki yapımcı, dört araç', 'Two makers, four vehicles'),
        p: [
          t(
            'Geliştirme 1967’de parçalarla başladı: alüminyum levhayı Kobe Steel, vites kutusunu Hitachi, motoru ve süspansiyonu Mitsubishi, paleti Komatsu hazırladı. 1968’de bunlar “SUT” adlı bir deneme şasisinde birleştirildi. Ardından Mitsubishi SUB I-1 ve I-2’yi, Komatsu SUB II-1 ve II-2’yi yaptı. I-2’nin gövdesi kaynaklı alüminyumdu ve süspansiyonunun yüksekliği ayarlanabiliyordu. Dört araçtan üçü sonradan Japonya’daki garnizonlarda sergilendi; I-2’nin nerede olduğu bilinmiyor.',
            'Development began in 1967 with the components: Kobe Steel made the aluminium plate, Hitachi the transmission, Mitsubishi the engine and suspension, and Komatsu the tracks. In 1968 they were put together in a test chassis called the SUT. Mitsubishi then built the SUB I-1 and I-2, and Komatsu the SUB II-1 and II-2. The I-2 had a welded aluminium hull and a suspension whose height could be adjusted. Three of the four vehicles were later displayed at bases in Japan; the whereabouts of the I-2 are unknown.',
          ),
        ],
      },
      {
        h: t('Kupoladaki top', 'The gun on the cupola'),
        p: [
          t(
            'Rh 202, Rheinmetall’in Batı Alman ordusu için geliştirdiği 20 mm’lik toptur; Marder ve Luchs araçlarında, bir de çekili ikiz uçaksavarda kullanıldı. Dakikada bine yakın mermi atar ve iki ayrı şeritle beslenir. SUB I-2’de top, nişancının ayakta durduğu açık kupola halkasındadır. Bağın ölçülü bir çizimi yayımlanmadı: buradaki modelde şerit kutuları, halka nişangâh ve namlunun açıları tahmindir.',
            'The Rh 202 is a 20 mm gun that Rheinmetall developed for the West German army, which used it on the Marder and Luchs vehicles and on a towed twin anti-aircraft mounting. It fires close to a thousand rounds a minute and is fed by two separate belts. On the SUB I-2 it sits on an open cupola ring where the gunner stood. No measured drawing of the mount has been published: in the model shown here the belt boxes, the ring sight and the limits of the barrel are estimates.',
          ),
        ],
      },
      {
        h: t('Topsuz Type 73', 'The Type 73 without the gun'),
        p: [
          t(
            'Denemelerde top uçaklara karşı etkili bulundu, ama mermileri geniş bir alana dağılıyordu ve yapım lisansı pahalıydı. Seçilen araç bu yüzden kupolasında 12,7 mm’lik bir makineli tüfekle hizmete girdi. 1974’ten sonra 300’den çok Type 73 yapıldı; araç Japonya Kara Öz Savunma Kuvvetleri’nde onlarca yıl kullanıldı.',
            'In the trials the gun proved effective against aircraft, but its fire was widely dispersed and the production licence was expensive. The chosen vehicle therefore entered service with a 12.7 mm machine gun on its cupola. More than 300 Type 73s were built from 1974 onwards, and the vehicle served the Japan Ground Self-Defense Force for decades.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda tek namlusu saniyede yaklaşık 16 mermi atar: 100 mermi altı saniyede biter, sonra iki yandaki kutular değişir. Namlu her yönde yataydan 10° aşağıya iner; yalnız arka köşelerdeki iki telsiz anteninin üzerinde 3°’de kalır. Namlu en çok 60° yükseldiği için tam tepesindeki uçağa ateş edemez. Gövde zırhlıdır ama nişancı açıkta durur. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game its single barrel fires about 16 rounds a second: 100 rounds are gone in six seconds, then the boxes on both sides are changed. The barrel depresses 10° below the horizontal in every direction; only over the two radio aerials at the rear corners does it stop at about 3°. The barrel elevates to 60° at most, so it cannot fire at aircraft directly overhead. The hull is armoured, but the gunner stands in the open. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: en.wikipedia "Crusader tank" (Bingham 1969; Chamberlain ve Ellis 1981; Milsom ve ötekiler 1976); valka.cz "Crusader III AA Mk.I" (Milsom);
    // Imperial War Museum H 28356 (Lulworth, 25 Mart 1943); ra39-45.co.uk ve NavWeaps (İngiliz 40 mm Bofors'u); boya: miniatures.de (A.C.I. 533).
    id: 'crusaderaa1',
    name: t('Crusader AA Mk I', 'Crusader AA Mk I'),
    summary: t(
      'Crusader tankının gövdesinde, dört yanı kapalı ve üstü açık yüksek bir kalkanın içinde tek 40 mm Bofors taşıyan İngiliz uçaksavar tankı; 1943.',
      'A British anti-aircraft tank of 1943: a single 40 mm Bofors inside a tall, four-sided, open-topped shield on the hull of the Crusader tank.',
    ),
    lead: t(
      'Crusader AA Mk I, İngiliz ordusunun zırhlı birliklerini alçaktan saldıran uçaklara karşı korumak için kurduğu uçaksavar tankıdır. Crusader kruvazör tankı 1943’te ön safta yerini Sherman’a bırakıyordu; hızlı ve sağlam gövdesi ise başka işlere elverişliydi. Tankın kulesi kaldırıldı, kule halkasına güçle dönen bir lafet ve onu dört yandan saran, üstü açık yüksek bir kalkan kondu. İçinde orduların ortak orta uçaksavar topu olan 40 mm Bofors vardı. Aracı Morris Motors üretti; yerini kısa sürede iki 20 mm Oerlikon taşıyan AA Mk II aldı.',
      'The Crusader AA Mk I was an anti-aircraft tank built to protect the British army’s armoured units from low-flying aircraft. By 1943 the Crusader cruiser tank was giving way to the Sherman in the front line, but its fast and sturdy hull was still useful for other work. The turret was removed, and the turret ring received a powered mounting inside a tall shield, closed on four sides and open at the top. It carried the 40 mm Bofors, the medium anti-aircraft gun shared by many armies. Morris Motors built the vehicle, and it was soon followed by the AA Mk II with two 20 mm Oerlikons.',
    ),
    facts: [
      { k: KV.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: KV.maker, v: t('Nuffield (tank), Morris Motors (uçaksavar dönüşümü)', 'Nuffield (tank), Morris Motors (anti-aircraft conversion)') },
      { k: KV.service, v: t('1943', '1943') },
      { k: KV.chassis, v: t('Crusader III gövdesi, 18 ton', 'Crusader III hull, 18 tonnes') },
      { k: KV.gun, v: t('40 mm Bofors L/60 (QF Mk VI)', '40 mm Bofors L/60 (QF Mk VI)') },
      { k: KV.round, v: t('40 × 311 mm R', '40 × 311 mm R') },
      { k: KV.shell, v: t('0,89 kg tahrip', '0.89 kg high explosive') },
      { k: KV.mv, v: t('823–853 m/sn', '823–853 m/s') },
      { k: KV.rate, v: t('Dakikada 120 (seri), 80–90 (pratik)', '120 rounds per minute cyclic, 80–90 practical') },
      { k: KV.ammo, v: t('160 mermi, dörtlü taraklar', '160 rounds in clips of four') },
      { k: KV.engine, v: t('Nuffield Liberty, V12 benzinli (340 bg)', 'Nuffield Liberty V12 petrol (340 hp)') },
      { k: KV.sight, v: t('Halka nişangâh; radar yok', 'Ring sight; no radar') },
      { k: KV.crew, v: t('4', '4') },
      { k: KV.built, v: t('215', '215') },
    ],
    sections: [
      {
        h: t('Emekli tanktan uçaksavara', 'From retired tank to anti-aircraft vehicle'),
        p: [
          t(
            'Crusader, İngiltere’nin Kuzey Afrika’da en çok kullandığı kruvazör tankıydı; beş binden fazla yapıldı. Beş çift büyük yol tekeri ve uzun yaylı Christie askısı ona yüksek hız veriyordu. 1943’te daha iyi silahlı tanklar gelince Crusader’lar eğitime ayrıldı ya da top çekicisi ve buldozer gibi özel araçlara çevrildi. Uçaksavar biçiminde gövde, motor ve sürücünün yeri aynı kaldı; kulenin yerine topun kalkanı oturdu.',
            'The Crusader was the cruiser tank Britain used most in North Africa, and more than five thousand were built. Its five pairs of large road wheels and long-travel Christie suspension gave it high speed. When better-armed tanks arrived in 1943, Crusaders were kept for training or rebuilt for special work, for example as gun tractors and bulldozers. In the anti-aircraft version the hull, the engine and the driver’s position stayed the same, and the gun shield took the place of the turret.',
          ),
        ],
      },
      {
        h: t('Kalkanın içindeki Bofors', 'A Bofors behind a shield'),
        p: [
          t(
            'Sahra lafetindeki Bofors’u iki nişancı elle çevirir. Tankta ise tek nişancı, yağ basınçlı sürmeyi bir kumanda koluyla yöneterek topu hem döndürür hem kaldırır; doldurucu da dörtlü tarakları yukarıdan arka arkaya bırakır. Namlu −10 ile +70 derece arasında çalışır. Önü 25, yanları 13 mm kalınlığındaki kalkan mürettebatı kurşundan ve şarapnelden korur, ama üstü açıktır: nişancının ve komutanın gökyüzünü görmesi gerekir. Kalkanın önünde topun yarığı ve nişancının bakış penceresi vardır.',
            'The Bofors on its field carriage is turned by two layers with handwheels. In the tank a single gunner traverses and elevates the gun with one joystick that controls a hydraulic drive, while the loader drops in four-round clips from above, one after another. The barrel moves between −10 and +70 degrees. The shield, 25 mm thick at the front and 13 mm at the sides, protects the crew from bullets and splinters but is open at the top, because the gunner and the commander have to see the sky. The front plate has a slot for the gun and a window for the gunner’s sight.',
          ),
        ],
      },
      {
        h: t('Yerini alanlar', 'What came after it'),
        p: [
          t(
            'Denemelerden sonra ordu, zırhlı alaylar için daha hızlı atan iki 20 mm Oerlikon’lu, kapalı kuleli AA Mk II’yi ve telsizi gövdeye alınan Mk III’ü seçti. Topçu birlikleri ise Bofors’u kendi küçük kalkanıyla doğrudan Crusader gövdesine oturtan ayrı bir araç kullandı; bunlardan bir kısmı Haziran 1944’te Normandiya’ya çıktı. Müttefiklerin hava üstünlüğü yüzünden Crusader uçaksavarları uçaklara karşı az ateş etti; Normandiya’dan sonra zırhlı alaylardaki uçaksavar takımları dağıtıldı.',
            'After trials the army chose the AA Mk II for its armoured regiments, with a closed turret and two faster-firing 20 mm Oerlikons, and then the Mk III, which had its radio moved to the hull. Artillery units used a separate vehicle that carried the Bofors with its own small shield directly on the Crusader hull; some of these landed in Normandy in June 1944. Because the Allies controlled the air, the Crusader anti-aircraft vehicles fired little at aircraft, and the anti-aircraft troops of the armoured regiments were disbanded after Normandy.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda çekili Bofors’la aynı atış hızına ve menzile sahiptir; dörtlü taraklar ateş kesilmeden beslenir. Namlu her yönde yataydan 10° aşağıya iner, yalnız tam arkada motor güvertesi yüzünden ancak 5°. En çok 70° yükseldiği için tam tepesindeki uçağa ateş edemez. Kalkanının üstü açık olduğu için hasar alan bataryada kapalı kuleli araçlardan önce susar. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game it has the same rate of fire and range as the towed Bofors, and its four-round clips are fed without a pause. The barrel depresses 10° below the horizontal in every direction except straight to the rear, where the engine deck limits it to about 5°. It elevates to 70° at most, so it cannot fire at aircraft directly overhead. As its shield is open at the top, it falls silent before the vehicles with closed turrets when its battery is hit. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: resmî Ordnance çizimleri "Armored Car T17E2" (27 Temmuz 1944, D. R. Haugh koleksiyonu); AFV Database (Hunnicutt 2002, TM 9-2800); WarWheels
    // veri sayfası (Haugh, 2006); P. Brown, British Armoured Car Production Figures; TM 9-741. Boya: canadiansoldiers.com, A.C.I. 533.
    id: 'staghound',
    name: t('Staghound AA', 'Staghound AA'),
    summary: t(
      'Staghound zırhlı aracının uçaksavar sürümü: üstü açık, motorla dönen kulesinde iki 12,7 mm makineli tüfek taşır; 1943–1944’te ABD’de Britanya için 1.000 tane yapıldı.',
      'The anti-aircraft version of the Staghound armoured car: an open-topped power turret with two 12.7 mm machine guns; 1,000 were built in the United States for Britain in 1943–1944.',
    ),
    lead: t(
      'Staghound AA, Chevrolet’nin ABD’de Britanya için ürettiği dört tekerlekli T17E1 Staghound zırhlı aracının uçaksavar sürümüdür; ABD’deki adı T17E2’dir. 37 mm’lik toplu kulenin yerine üstü açık bir kule takıldı; içinde iki Browning M2 makineli tüfek vardır ve ikisini de ortadaki koltukta oturan nişancı kullanır. Mürettebat üç kişidir: sürücü, telsizci ve nişancı. Zırhlı araba alaylarını alçaktan saldıran uçaklara karşı koruması için tasarlandı.',
      'The Staghound AA is the anti-aircraft version of the T17E1 Staghound, a four-wheeled armoured car that Chevrolet built in the United States for Britain; its American name was T17E2. The turret with the 37 mm gun was replaced by an open-topped one with two Browning M2 machine guns, both fired by a gunner seated between them. The crew is three: driver, radio operator and gunner. It was designed to protect armoured car regiments against low-flying attack aircraft.',
    ),
    facts: [
      { k: KV.country, v: t('Birleşik Krallık (ABD yapımı)', 'United Kingdom (built in the United States)') },
      { k: KV.maker, v: t('Chevrolet (araç), Norge / Borg-Warner (kule)', 'Chevrolet (vehicle), Norge / Borg-Warner (turret)') },
      { k: KV.service, v: t('1944 (ilk kabul Ekim 1943)', '1944 (first accepted in October 1943)') },
      { k: KV.gun, v: t('2 × 12,7 mm M2 Browning (ağır namlulu)', '2 × 12.7 mm M2 Browning (heavy barrel)') },
      { k: KV.round, v: M50_ROUND },
      { k: KV.mv, v: M50_MV },
      { k: KV.rate, v: t('Tüfek başına dakikada 400–500, ikisinde 800–1.000 (seri)', '400–500 rounds per minute per gun, 800–1,000 from both (cyclic)') },
      { k: KV.ammo, v: t('2.610 mermi, güç destekli kayış', '2,610 rounds, power-assisted belts') },
      { k: KV.engine, v: t('İki GMC 270, 6 silindirli benzinli (2 × 97 bg)', 'Two GMC 270 six-cylinder petrol engines (2 × 97 hp)') },
      { k: KV.sight, v: t('Mk IX yansıtmalı nişangâh; radar yok', 'Mk IX reflector sight; no radar') },
      { k: KV.crew, v: t('3', '3') },
      { k: KV.built, v: t('1.000 (Ekim 1943 – Nisan 1944)', '1,000 (October 1943 – April 1944)') },
    ],
    sections: [
      {
        h: t('Dört tekerlekli gövde', 'The four-wheeled hull'),
        p: [
          t(
            'Gövde Staghound’unkidir: ayrı bir şasisi yoktur, yaylar ve dingiller doğrudan zırhlı gövdeye bağlanır. Arkada yan yana iki altı silindirli GMC motoru bulunur ve dört tekerleğin dördü de çekişlidir. 12 tonluk araç yolda 89 km/sa’e çıkar; yanlarındaki iki yakıt varili gerektiğinde araçtan atılabilir. Gövdenin yanları 19 mm, kulenin duvarı 32 mm kalınlığındadır.',
            'The hull is that of the Staghound: it has no separate chassis, and the springs and axles are attached directly to the armoured body. Two six-cylinder GMC engines sit side by side at the rear and drive all four wheels. The 12-tonne vehicle reaches 89 km/h on roads, and the two fuel drums on its sides can be dropped when needed. The hull sides are 19 mm thick and the turret wall 32 mm.',
          ),
        ],
      },
      {
        h: t('Hücumbottan gelen kule', 'A turret from motor torpedo boats'),
        p: [
          t(
            'Kule, ABD’de İngiliz hücumbotları için yapılan Frazer-Nash tasarımı kuleden geliştirildi; araca takılırken halkası, zırhı ve sepeti yeniden çizildi. Elektro-hidrolik düzenle sınırsız döner, tüfekler −10° ile +75° arasında yükselir. Denemelerde mermi kayışlarını çeken bir güç desteği ve daha iyi bir nişangâh gerektiği görüldü, ikisi de üretime eklendi. İlk araçların kulesinin yanları düzdü, sonrakilerinki yuvarlaktır.',
            'The turret was developed from a Frazer-Nash design that was being built in the United States for British motor torpedo boats; for the vehicle its ring, armour and basket were redesigned. It turns without limit by an electro-hydraulic drive, and the guns elevate from −10° to +75°. Trials showed the need for a power booster on the ammunition belts and a better sight, and both went into production. The first vehicles had flat-sided turrets, later ones rounded sides.',
          ),
        ],
      },
      {
        h: t('Sahada', 'In the field'),
        p: [
          t(
            'Araçlar önce İtalya’daki birliklere verildi, bir kısmı da Kuzeybatı Avrupa’da kullanıldı. Bir zırhlı araba alayının kadrosunda beş uçaksavar aracı vardı. O sırada gökyüzü büyük ölçüde Müttefiklerin elinde olduğu için uçaklara karşı az iş düştü; Kuzeybatı Avrupa’dakilerin birçoğu komuta aracı olarak kullanıldı. Aracı Britanya ve Commonwealth ordularının yanında Belçika da kullandı.',
            'The vehicles went first to units in Italy, and some were used in north-west Europe. An armoured car regiment had five anti-aircraft cars on its establishment. The Allies largely controlled the sky by then, so there was little work against aircraft, and many of those in north-west Europe served as command vehicles. Besides the British and Commonwealth armies, Belgium also used it.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki tüfek 700 mermilik uzun bir seriyle ateş eder, sonra kutular değişir. Kule her yöne döner ve tüfekler her yönde yataydan 10° aşağıya iner: çevresinde önünü kesen bir şey yoktur. Kulesinin üstü açık olduğu için hasar alan bataryada kapalı kuleli araçlardan önce susar. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game the two guns fire a long 700-round burst, then the ammunition boxes are changed. The turret turns in every direction and the guns depress 10° below the horizontal all round, with nothing on the hull in their way. As its turret is open-topped, it falls silent before the vehicles with closed turrets when its battery is hit. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: Mark Nash, "Vickers Falcon SPAAG" (Tank Encyclopedia, 2024; dayanakları Ogorkiewicz, Armor Eylül–Ekim 1971; Foss, Profile 51 ve 53, 1972;
    // Jane's Weapon Systems 1973–75); top: weaponsystems.net HS.831, NavWeaps 30 mm GCM; gövde: en.wikipedia Abbot, inetres FV432; boya: EMLRA, BS 381C.
    id: 'falcon',
    name: t('Vickers Falcon', 'Vickers Falcon'),
    summary: t(
      'Abbot kundağı motorlu topunun gövdesine kapalı bir taret ve iki 30 mm Hispano-Suiza topu oturtan İngiliz uçaksavarı; 1970’te tek prototipi yapıldı, hizmete girmedi.',
      'A British anti-aircraft vehicle that put a closed turret with two 30 mm Hispano-Suiza guns on the hull of the Abbot self-propelled gun; a single prototype was finished in 1970 and it never entered service.',
    ),
    lead: t(
      'Falcon, Vickers’ın silah bölümünün BMARC şirketiyle birlikte, ordudan sipariş almadan geliştirdiği uçaksavar aracıdır. Fransa ve Batı Almanya’nın radarlı ve pahalı araçlarına ucuz bir seçenek olarak düşünüldü: radarı yoktur, hedef gözle izlenir, önleme payını basit bir hesaplayıcı bulur. Tek prototip, 105 mm’lik Abbot’un ikinci prototipinin gövdesine kuruldu ve 1970’te bitti. Dönemin yayınları aracın birkaç yıl içinde hizmete gireceğini yazıyordu; İngiliz Ordusu almadı, dış satışı da olmadı.',
      'The Falcon was an anti-aircraft vehicle developed by the armament division of Vickers with the firm BMARC, without an order from the army. It was meant as a cheap alternative to the costly radar-guided vehicles of France and West Germany: it had no radar, the target was followed by eye, and a simple computer worked out the lead. The only prototype was built on the hull of the second prototype of the 105 mm Abbot and was finished in 1970. Publications of the time expected it in service within a few years, but the British Army did not buy it and there were no export sales.',
    ),
    facts: [
      { k: KV.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: KV.maker, v: t('Vickers ve BMARC', 'Vickers and BMARC') },
      { k: KV.service, v: t('Hizmete girmedi (denemeler 1970’lerin başında)', 'Never entered service (trials in the early 1970s)') },
      { k: KV.chassis, v: t('FV433 Abbot gövdesi, 15,8 ton', 'FV433 Abbot hull, 15.8 tonnes') },
      { k: KV.gun, v: t('2 × 30 mm Hispano-Suiza HSS 831L', '2 × 30 mm Hispano-Suiza HSS 831L') },
      { k: KV.round, v: t('30 × 170 mm', '30 × 170 mm') },
      { k: KV.shell, v: t('Yaklaşık 0,4 kg tahrip', 'About 0.4 kg high explosive') },
      { k: KV.mv, v: t('Yaklaşık 1.080 m/sn', 'About 1,080 m/s') },
      { k: KV.rate, v: t('İki namluda dakikada 1.300 (seri)', '1,300 rounds per minute from two barrels (cyclic)') },
      { k: KV.ammo, v: t('Top başına 310, toplam 620 mermi', '310 rounds per gun, 620 in all') },
      { k: KV.engine, v: t('Rolls-Royce K60, çok yakıtlı (240 bg)', 'Rolls-Royce K60 multi-fuel (240 hp)') },
      { k: KV.sight, v: t('Hesaplayıcılı periskop; radar yok', 'Lead-computing periscope sight; no radar') },
      { k: KV.crew, v: t('3', '3') },
      { k: KV.built, v: t('1 (1970)', '1 (1970)') },
    ],
    sections: [
      {
        h: t('Abbot’un gövdesinde yeni bir taret', 'A new turret on the Abbot hull'),
        p: [
          t(
            'Falcon’da Abbot’un gövdesi, motoru ve yürüyüş takımı hemen hiç değişmedi: motor önde, sürücü onun sağında, taret arkadadır. Vickers iki aracı aynı hatta yapabilecek, Abbot ya da FV432 kullanan ordular da aynı yedek parçalarla yetinecekti. BMARC’ın yaptığı taret 10–12 mm’lik kaynaklı çeliktendir; parçalara ve hafif silahlara karşı korur. Komutan sağda, nişancı solda oturur; ikisi toplardan ve cephaneden bir bölmeyle ayrılır, böylece gürültü ve barut dumanı içeri az girer.',
            'The Falcon kept the hull, engine and running gear of the Abbot almost unchanged: engine at the front, driver on its right, turret at the rear. Vickers could build both vehicles on one line, and armies with the Abbot or the FV432 would need no new spare parts. The turret, made by BMARC, was welded from 10–12 mm steel plate, enough against splinters and small arms. The commander sat on the right and the gunner on the left, separated from the guns and ammunition to keep out noise and fumes.',
          ),
        ],
      },
      {
        h: t('Radarsız nişan', 'Aiming without radar'),
        p: [
          t(
            'Taretin tavanındaki iki kutu nişancının ve komutanın periskoplarıdır. Nişancı uçağı geniş açılı görüşte bir kolla izler; hesaplayıcı, taretin dönüş hızından ve elle verilen uzaklıktan önleme payını bulur ve görüntüdeki çemberi kaydırır. Uzaklık bilinmediği için ateşe daha uzak bir değerle başlanır, hedef yaklaşıp o uzaklıktan geçene dek sürdürülürdü. Elektrikli sürme tareti saniyede 80°, topları saniyede 40° döndürür; namlular 85°’ye kadar kalkar.',
            'The two boxes on the turret roof are the periscopes of the gunner and the commander. The gunner followed the aircraft with a joystick in a wide field of view; the computer took the turret’s speed and a range set by hand, worked out the lead and moved a circle in the picture. As the range was not known, he opened fire with too long a setting and kept firing until the target had flown through it. The electric drive turned the turret at 80° a second and the guns at 40° a second, and the barrels rose to 85°.',
          ),
        ],
      },
      {
        h: t('Yarım dakikalık cephane', 'Half a minute of ammunition'),
        p: [
          t(
            'Larkhill ve Manorbier’deki denemeler iyi geçti; bir atışta Falcon yalnız çekilen hedefi düşürmekle kalmadı, onu çeken Canberra’nın kablosunu da kopardı. Zayıf yanı cephanesiydi: top başına 310 mermi yaklaşık yarım dakikalık ateşe yetiyordu. Doldurmak için taret arkaya çevriliyor, boş kutular arka kapıdan çekilip yerine dolusu itiliyordu; bunun için yanında ikinci bir araç gerekiyordu. İngiliz Ordusu’nun aracı almamasının bilinen nedenlerinden biri budur. Tek prototipin sonra ne olduğu bilinmiyor.',
            'The trials at Larkhill and Manorbier went well; on one occasion the Falcon not only shot down the towed target but also cut the cable of the Canberra that was towing it. Its weak point was ammunition: 310 rounds per gun lasted about half a minute of fire. To reload, the turret was turned to the rear, the empty bins were pulled out through the back door and full ones pushed in, which called for a second vehicle close by. This is one of the known reasons why the British Army did not buy it. What became of the only prototype is not known.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda iki top kısa serilerle ateş eder; 160 mermide bir 5 saniye ara verir. Kapalı taret hızlı döner (saniyede 80°) ve hafif uçaksavarların çoğundan uzağa, 2,8 km’ye yetişir. Hasar alan bataryada en geç susan silahlardandır. Radarı yoktur, hedefi ancak görüşte bulur. Prototip işaretsiz ve tek renktir; boyası, fabrikanın teslim ettiği o yılların parlak koyu yeşilidir.',
        'In the game the two guns fire short bursts, pausing for 5 seconds after every 160 rounds. The closed turret turns quickly (80° a second) and the guns reach 2.8 km, farther than most light anti-aircraft weapons. It is among the last weapons to fall silent when its battery is hit. It has no radar and finds targets only by sight. The prototype carries no markings and is painted a single colour, the glossy dark green the army used in those years.',
      ),
    ],
  },
  {
    // Kaynaklar: historyofwar.org (Light Tank AA Mark I ve II, Light Tank Mk VI); armedconflicts.com; Panzerserra (2023); IWM H 12049, H 20269, H 23425,
    // E 16822; Besa: Tank Encyclopedia (A. Hills, 2025), British Military Small Arms Ammunition (mermi ağırlığı, hız, iz). Boya: A.C.I. 96, M.T.P. 20.
    id: 'lightaa1',
    name: t('Light Tank AA Mk I', 'Light Tank AA Mk I'),
    summary: t(
      'Eskiyen Mk VI hafif tankının gövdesinde, üstü açık bir kulede yan yana dört 7,92 mm Besa makineli tüfeği taşıyan İngiliz uçaksavar aracı; 1940’ta geliştirildi.',
      'A British anti-aircraft tank developed in 1940: four 7.92 mm Besa machine guns side by side in an open-topped turret on the hull of the ageing Mk VI light tank.',
    ),
    lead: t(
      'Light Tank AA Mk I, Mayıs 1940’ta Fransa’da alçaktan saldıran uçakların kara birliklerine neler yapabildiğini gören İngiliz ordusunun geliştirdiği uçaksavar aracıdır. Artık tank olarak zayıf kalan Light Tank Mk VI’nın kulesi çıkarıldı; gövdenin üstüne dikdörtgen bir kutu, onun da üstüne köşeli ve üstü açık yeni bir kule kondu. Kulede yan yana dört 7,92 mm Besa makineli tüfeği vardı. Mürettebat iki kişiydi: sürücü ile hem komutan hem nişancı olan bir asker. Geliştirilmiş Mk II ile birlikte elli kadar tank bu işe çevrildi.',
      'The Light Tank AA Mk I is the anti-aircraft vehicle the British Army developed after seeing in France in May 1940 what low-flying aircraft could do to ground troops. The turret of the Light Tank Mk VI, by then too weak to serve as a tank, was removed; a rectangular box was built onto the hull, and a new faceted, open-topped turret was set on it with four 7.92 mm Besa machine guns side by side. The crew was two: a driver, and one man who was both commander and gunner. Together with the improved Mk II, about fifty tanks were converted.',
    ),
    facts: [
      { k: KV.country, v: t('Birleşik Krallık', 'United Kingdom') },
      { k: KV.maker, v: t('Vickers-Armstrongs (tank gövdesi), BSA (makineli tüfek)', 'Vickers-Armstrongs (tank hull), BSA (machine guns)') },
      { k: KV.service, v: t('1940–1941 (Temmuz 1941’de birliklerde)', '1940–1941 (with troops by July 1941)') },
      { k: KV.gun, v: t('4 × 7,92 mm Besa', '4 × 7.92 mm Besa') },
      { k: KV.round, v: t('7,92 × 57 mm', '7.92 × 57 mm') },
      { k: KV.shell, v: t('12,8 g', '12.8 g') },
      { k: KV.mv, v: t('Yaklaşık 780 m/sn', 'About 780 m/s') },
      { k: KV.rate, v: t('Tüfek başına dakikada 750–850 ya da 450–550 (seçilebilir)', '750–850 or 450–550 rounds per minute per gun (selectable)') },
      { k: KV.ammo, v: t('225 mermilik şeritler', '225-round belts') },
      { k: KV.engine, v: t('Meadows, 6 silindirli benzinli (88 bg)', 'Meadows six-cylinder petrol engine (88 hp)') },
      { k: KV.sight, v: t('Kafesli halka nişangâh', 'Cartwheel ring sight') },
      { k: KV.crew, v: t('2', '2') },
      { k: KV.built, v: t('Mk II ile birlikte elli kadar', 'About fifty together with the Mk II') },
    ],
    sections: [
      {
        h: t('Fransa’dan sonra', 'After France'),
        p: [
          t(
            'İşe 1940’ta, Alman uçaklarının Fransa’daki yakın desteğinin etkisi görülünce başlandı. İlk iki deneme aracı daha eski Mk V gövdelerindeydi: birinde iki 15 mm Besa, ötekinde Boulton Paul’ün uçaklar için yaptığı dört Browning’li kule vardı. İkisi de beğenilmedi; seri araç için dört 7,92 mm Besa’lı yeni bir kule tasarlandı.',
            'Work began in 1940, once the effect of German close air support in France had been seen. The first two trial vehicles used the older Mk V hull: one carried two 15 mm Besas, the other a four-Browning turret that Boulton Paul had made for aircraft. Neither was judged satisfactory, and a new turret with four 7.92 mm Besas was designed for the production vehicle.',
          ),
          t(
            'Gövde Mk VI’nınkidir: 88 beygirlik Meadows motoru sağ önde durur, sürücü solda oturur; her yanda eğik yaylı Horstmann askısına bağlı dört teker vardır. Beş tonluk araç yolda 56 km/sa’e çıkardı. Zırhı 4–15 mm’ydi, yani tüfek mermisine ve parçaya karşı korurdu; kulenin üstü açıktı.',
            'The hull is that of the Mk VI: the 88 hp Meadows engine is at the front right with the driver on the left, and each side has four wheels on Horstmann suspension with inclined springs. The five-tonne vehicle could reach 56 km/h on roads. Its armour was 4–15 mm thick, enough against rifle bullets and splinters, and the turret was open at the top.',
          ),
        ],
      },
      {
        h: t('Dört Besa', 'Four Besas'),
        p: [
          t(
            'Besa, Çekoslovak ZB vz.53 makineli tüfeğinin Birmingham Small Arms’ta üretilen biçimidir; İngiliz tanklarında yaygındı ve İngiliz .303 fişeğini değil, Alman ordusunun da kullandığı 7,92 mm’lik fişeği atardı. Atış hızı bir kolla seçilirdi. Dört tüfek hızlı ayarda birlikte dakikada 3.000’den çok mermi atabiliyordu; her birini 225 mermilik bir şerit beslerdi.',
            'The Besa was the Czechoslovak ZB vz.53 machine gun as made by Birmingham Small Arms. It was common on British tanks and fired not the British .303 cartridge but the 7.92 mm round that the German army also used. The rate of fire was chosen with a lever. At the high setting the four guns together could fire more than 3,000 rounds a minute, each fed by a 225-round belt.',
          ),
          t(
            'Nişancı kafesli bir halka nişangâhla, izli mermilere bakarak ateş ederdi. Merminin izi yaklaşık 730 metreye dek görünüyordu; ondan ötesinde atışı düzeltmek zordu. 12,8 gramlık mermide patlayıcı yoktu, bu yüzden uçağı düşürmek için motora, pilota ya da depoya isabet gerekiyordu.',
            'The gunner aimed through a cartwheel ring sight and watched his tracers. The trace could be seen to about 730 metres, and correcting fire beyond that was difficult. The 12.8 g bullet carried no explosive, so bringing down an aircraft meant hitting the engine, the pilot or a fuel tank.',
          ),
        ],
      },
      {
        h: t('Birliklerde', 'With the troops'),
        p: [
          t(
            'Araçlar Temmuz 1941’de İngiltere’nin güneyinde bir zırhlı tümenin denetiminde, Ağustos 1942’de 33. Tank Tugayı’nda görülüyor. Eylül 1942’de Batı Çölü’nde de fotoğrafları çekildi; El Alameyn çevresinde Avustralya birliklerinde de vardı. Her alayın karargâhına dörder araç verilmesi düşünülmüştü, ama üretilen sayı buna yetmedi. Mk II’nin kulesi daha genişti ve nişangâhı daha iyiydi; İngiliz ordusunun sonraki uçaksavar tankları 20 mm ve 40 mm’lik toplar taşıdı.',
            'The vehicles appear at the inspection of an armoured division in southern England in July 1941 and with the 33rd Tank Brigade in August 1942. They were also photographed in the Western Desert in September 1942, and Australian units had some around El Alamein. The plan was to give four to each regimental headquarters, but too few were made for that. The Mk II had a roomier turret and a better sight; the army’s later anti-aircraft tanks carried 20 mm and 40 mm guns.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört tüfek 900 mermilik bir seriyle (tüfek başına 225’lik bir şerit) ateş eder, sonra şeritler değişir. Kule her yöne döner ve önünde engel yoktur, ama namlular yatayın altına inmez. Hafif mermisi zırhlı taarruz uçaklarına az işler; menzili de öteki uçaksavarlardan kısadır, bu yüzden korunacak yapının hemen yanında işe yarar. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game the four guns fire a 900-round burst (one 225-round belt each), then the belts are changed. The turret turns in every direction with nothing in its way, but the barrels do not go below the horizontal. Its light bullets do little to armoured attackers and its range is shorter than that of other anti-aircraft weapons, so it is most useful right next to whatever it protects. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: Peter Samsonov, "Anti-Aircraft Lizard" (Tank Archives, 2023; Kanada arşivi RG 24, R. Lucy, Temmuz 1944 kule belgesi); Canadian Arms and
    // Armour "The M4A1 Grizzly"; Chris Johnson "Skink AA" (Steel Chariots, 1997); en.wikipedia "20 mm Polsten"; boya A.C.I. 533 (S.C.C. 15).
    id: 'skink',
    name: t('Skink', 'Skink'),
    summary: t(
      'Kanada’nın Grizzly tankının gövdesinde, döküm ve kapalı kulesinde dört 20 mm Polsten topu taşıyan uçaksavar tankı; 1944’te üç tane yapıldı.',
      'A Canadian anti-aircraft tank on the Grizzly hull, with four 20 mm Polsten guns in a closed cast turret; three were built in 1944.',
    ),
    lead: t(
      'Skink, Kanada ordusunun zırhlı birliklerini alçaktan saldıran uçaklara karşı korumak için geliştirdiği uçaksavar tankıdır. Gövdesi, Montreal’de yapılan ve Kanada’nın M4A1 Sherman’ı olan Grizzly I’dir; kulesi Hamilton’daki Dominion Foundries’in dökümüdür ve standart Sherman kule halkasına oturur. Kulede iki altta, iki üstte dört 20 mm Polsten topu vardır. Üç araç ve sekiz kule takımı bitmişken, düşman uçakları azaldığı için 1944 yazında bütün siparişler iptal edildi. Tek bir Skink 1945 başında Belçika ve Hollanda üzerinden cepheye gitti.',
      'The Skink was an anti-aircraft tank developed by the Canadian army to protect armoured units from low-flying aircraft. Its hull was the Grizzly I, the Canadian version of the M4A1 Sherman built in Montreal; its turret was cast by Dominion Foundries in Hamilton and fitted the standard Sherman turret ring. The turret held four 20 mm Polsten guns, two low and two high. With three vehicles and eight turret kits finished, all orders were cancelled in the summer of 1944 because enemy aircraft had become rare. A single Skink went to the front early in 1945, by way of Belgium and the Netherlands.',
    ),
    facts: [
      { k: KV.country, v: t('Kanada', 'Canada') },
      { k: KV.maker, v: t('Montreal Locomotive Works (gövde), Dominion Foundries (kule dökümü)', 'Montreal Locomotive Works (hull), Dominion Foundries (turret casting)') },
      { k: KV.service, v: t('1945 (cephede tek araç, Şubat–Mart)', '1945 (one vehicle at the front, February–March)') },
      { k: KV.gun, v: t('4 × 20 mm Polsten', '4 × 20 mm Polsten') },
      { k: KV.shell, v: t('0,12 kg tahrip-yangın', '0.12 kg high-explosive incendiary') },
      { k: KV.mv, v: t('Yaklaşık 830 m/sn', 'About 830 m/s') },
      { k: KV.rate, v: t('Dört namluda dakikada 1.800 (seri)', '1,800 rounds per minute from four barrels (cyclic)') },
      { k: KV.ammo, v: t('30 mermilik şarjörler, araçta 1.920 mermi', '30-round magazines, 1,920 rounds on the vehicle') },
      { k: KV.engine, v: t('Continental R-975, 9 silindirli yıldız benzinli (350 bg)', 'Continental R-975 nine-cylinder radial petrol engine (350 hp)') },
      { k: KV.sight, v: t('Mk IX nişangâh; radar yok', 'Mk IX sight; no radar') },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('3 (1944)', '3 (1944)') },
    ],
    sections: [
      {
        h: t('Sherman gövdesinde kapalı kule', 'A closed turret on a Sherman hull'),
        p: [
          t(
            'ABD’nin yarı paletli uçaksavarlarında mürettebat açıkta çalışırdı. Skink’te sürücü ve makineli tüfekçi gövdede, nişancı, komutan ve telsizci kulede, 25–57 mm döküm zırhın içindedir. Yağ basınçlı sürme kuleyi saniyede yaklaşık 50–60° döndürür, namlular saniyede 45° yükselir; nişancı iki kolla nişan alır ve her kolun düğmesi kendi yanındaki iki topu ateşler. Yüklü araç 28,6 tondur; palet, Kanada’nın lastik gerektirmeyen kuru pimli çelik paletidir.',
            'On the American half-track anti-aircraft vehicles the crew worked in the open. In the Skink the driver and hull gunner sat in the hull and the gunner, commander and radio operator in the turret, behind 25–57 mm of cast armour. An oil-gear drive turned the turret at about 50–60° a second and the guns rose at 45° a second; the gunner aimed with two joysticks, each with a button that fired the two guns on its own side. The loaded vehicle weighed 28.6 tonnes, and it ran on the Canadian dry-pin track, an all-steel design that needed no rubber.',
          ),
        ],
      },
      {
        h: t('Hispano’dan Polsten’e', 'From Hispano to Polsten'),
        p: [
          t(
            'İlk tasarımda dört Hispano topu 50’şer mermilik şeritlerle besleniyordu. Mühimmatı Oerlikon’la ortak olsun diye 1944’te, Kanada’da da yapılan ve çok daha az parçalı olan Polsten istendi. 60 mermilik tamburlar kuleye sığmadı; 30’luk şarjörlere geçildi ve üstteki iki top 40° yana yatırıldı. Dört top dakikada 1.800 mermi atıyordu, ama bir şarjör birkaç saniyede bitiyor, dördünü değiştirmek 14–17 saniye alıyordu. Nişangâh hızlı uçaklara yetmiyor, nişancı ateş ederken başını kapaktan çıkarmak zorunda kalıyordu.',
            'The first design had four Hispano guns fed by 50-round belts. To share its ammunition with the Oerlikon, the army asked in 1944 for the Polsten, a gun also made in Canada and built from far fewer parts. The 60-round drums did not fit the turret, so 30-round magazines were used and the two upper guns were turned 40° on their sides. The four guns fired 1,800 rounds a minute, but a magazine lasted only a few seconds and changing all four took 14–17 seconds. The sight could not cope with fast aircraft, and the gunner had to put his head out of the hatch to fire.',
          ),
        ],
      },
      {
        h: t('Cephede bir Skink', 'One Skink at the front'),
        p: [
          t(
            'Eylül 1944’te İngiltere’ye gönderilen araç, Chobham ve Lulworth’taki denemelerden sonra Ocak 1945’te Anvers’e geldi. Şubat ve Mart’ta 2. Kanada Zırhlı Tugayı’nın alaylarıyla dolaştı; mürettebat düşman uçağını yalnız bir kez gördü, ona da ateş edemedi. Skink bunun yerine öndeki tankların arkasından binalara ve siperlere ateş etti. 1. Kanada Ordusu her alaya altı Skink istedi, ama artık geçti. Bugüne yalnız işlenmemiş dört kule dökümü kaldı.',
            'The vehicle sent to Britain in September 1944 went through trials at Chobham and Lulworth and reached Antwerp in January 1945. In February and March it moved among the regiments of the 2nd Canadian Armoured Brigade; its crew saw an enemy aircraft only once and could not fire at it. Instead the Skink fired at buildings and trenches from behind the leading tanks. The First Canadian Army asked for six Skinks for each regiment, but it was too late. Only four unmachined turret castings survive today.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda dört namlu 120 mermilik bir seriyi dört saniyede bitirir, sonra iki dolduran şarjörlerin hepsini değiştirir; denemelerde ölçüldüğü gibi bu yaklaşık 15 saniye sürer. Kule her yöne döner ve toplar her yönde yataydan 5° aşağıya iner. Mürettebat kapalı kulede olduğu için hasar alan bataryada en geç susan silahlardandır. Radarı yoktur, hedefi ancak görüşte bulur.',
        'In the game the four barrels finish a 120-round burst in four seconds, then the two loaders change all the magazines; as measured in the trials, that takes about 15 seconds. The turret turns in every direction and the guns depress 5° below the horizontal all round. With its crew inside a closed turret, it is among the last weapons to fall silent when its battery is hit. It has no radar and finds targets only by sight.',
      ),
    ],
  },
  {
    // Kaynaklar: ja.wikipedia 九四式六輪自動貨車 (Ikebe 1979; JACAR), Taki'nin sayfaları (AAtruck, truck94), Australian War Memorial REL35046 (motor
    // levhası), Pacific Wrecks TU10; boya Harvey Low, Japanese Armour Colours (IPMS Toronto). Topun kaynakları aa20j makalesinde.
    id: 'type94',
    name: t('Type 94 (Type 98 20 mm)', 'Type 94 (Type 98 20 mm)'),
    summary: t(
      'Japon ordusunun altı tekerlekli Isuzu kamyonu, kasasında 20 mm’lik Type 98 uçaksavar topuyla: top kasadan da yerden de ateş ederdi.',
      'The Japanese army’s six-wheeled Isuzu lorry with the 20 mm Type 98 anti-aircraft gun on its bed: the gun could fire from the lorry or from the ground.',
    ),
    lead: t(
      'Type 94, Japon ordusunun 1930’ların ortasından 1945’e dek kullandığı altı tekerlekli kamyondur; bugünkü Isuzu’nun öncülü olan şirketle Tokyo Gas Denki üretti. Ordu, hafif uçaksavar topu Type 98 20 mm’yi hareketli kılmak için topu kamyon kasasına koydu. Bilinen ilk örnek Type 94’ün üstüne kuruldu, seri araçlarda Toyota ve Nissan kamyonları kullanıldı. Bu araçlar tank tümenlerinin hava savunma birliklerinde görev yaptı.',
      'The Type 94 is the six-wheeled lorry the Japanese army used from the mid-1930s until 1945, built by the company that later became Isuzu and by Tokyo Gas Denki. To make its light anti-aircraft gun, the Type 98 20 mm, mobile, the army placed the gun on a lorry bed. The first known example was made on the Type 94; the production vehicles used Toyota and Nissan lorries. They served in the anti-aircraft units of the tank divisions.',
    ),
    facts: [
      { k: KV.country, v: t('Japonya', 'Japan') },
      { k: KV.maker, v: t('Kamyon: Jidōsha Kōgyō (sonradan Isuzu) ve Tokyo Gas Denki', 'Lorry: Jidōsha Kōgyō (later Isuzu) and Tokyo Gas Denki') },
      { k: KV.service, v: t('Kamyon 1934, top 1938', 'Lorry 1934, gun 1938') },
      { k: KV.gun, v: t('1 × 20 mm Type 98', '1 × 20 mm Type 98') },
      { k: KV.round, v: t('20 × 142 mm', '20 × 142 mm') },
      { k: KV.shell, v: t('Yaklaşık 0,13 kg (izli parça tesirli mermi)', 'About 0.13 kg (high-explosive tracer)') },
      { k: KV.mv, v: t('950 m/sn (ABD belgelerinde yaklaşık 830)', '950 m/s (about 830 in US documents)') },
      { k: KV.rate, v: t('Dakikada 300 (seri), 120 (pratik)', '300 rounds per minute (cyclic), 120 (practical)') },
      { k: KV.ammo, v: t('20 mermilik şarjörler', '20-round magazines') },
      { k: KV.engine, v: t('Isuzu, 6 silindirli benzinli (en çok 68 bg)', 'Isuzu six-cylinder petrol engine (up to 68 hp)') },
      { k: KV.built, v: t('Kamyondan 5.000’den çok; top taşıyanların sayısı bilinmiyor', 'More than 5,000 lorries; the number carrying a gun is not known') },
    ],
    sections: [
      {
        h: t('Kasadaki top', 'A gun on the bed'),
        p: [
          t(
            'Tank tümenleri yolda ve molada alçaktan saldıran uçaklara karşı yanlarında gidebilen bir top istiyordu. Type 98’in kendi tekerlekleri vardı ama atışa hazırlanması zaman alırdı; kamyonun kasasında ise top, tekerlekleri sökülmüş ve ayakları açılmış hâlde ateşe hazır dururdu. Topu kasada gösteren dönem fotoğrafında yan ve arka kapaklar yatay yatırılmış, yere basan ince ayaklara dayanmıştır; sonraki bir 20 mm’lik topu taşıyan aynı tür kamyonda ise kasanın köşelerindeki kısa direklere asılıdır. Böylece ekibe çalışacak yer açılır ve top her yöne dönebilir. Topun iki tekerleği kabinin arkasında asılıdır, çünkü top gerektiğinde indirilip yerden de kullanılırdı.',
            'Tank divisions needed a gun that could travel with them and answer low-flying aircraft on the road and at halts. The Type 98 had wheels of its own, but it took time to prepare for firing; on a lorry bed it stood ready, its wheels removed and its legs spread. In the period photograph of the gun on its bed the side and tail boards are folded down level and rest on thin legs that reach the ground; on the same type of lorry with a later 20 mm gun they hang from short posts at the corners of the bed. This gives the crew room to work and lets the gun turn in every direction. The gun’s two wheels hang behind the cab, because the gun could also be unloaded and used on the ground.',
          ),
          t(
            'Nişancı kıvrık bir kolun ucundaki koltukta oturur, namluyu küçük bir el çarkıyla yükseltir, topu da omuz desteğiyle iterek çevirir. Top üstten takılan 20 mermilik şarjörle beslenir; şarjör değişimiyle pratik hızı dakikada 120 dolayındadır.',
            'The gunner sits on a seat at the end of a curved arm, elevates the barrel with a small handwheel and swings the gun by pushing on a shoulder rest. The gun is fed by a 20-round magazine from above; with magazine changes its practical rate is about 120 rounds a minute.',
          ),
        ],
      },
      {
        h: t('Ordunun kamyonu', 'The army’s lorry'),
        p: [
          t(
            'Ordu ithal kamyonların yerini alacak, bozuk arazide birliklere ayak uyduracak sağlam bir yerli kamyon istiyordu. Çalışma 1933’te başladı; ilk örnekler Kuzey Mançurya’nın kışında ve yazında, Gotemba’da, Nagano’da ve Tayvan’da denendi. Yandan subaplı altı silindirli motoru arkadaki dört tekeri çevirir; sonradan dizel biçimi de yapıldı. Kamyon boş 3,5 ton gelir, 1,5 ton yük taşır, yolda 60 km/sa’e çıkar. Arka dört tekerinin üstüne palet geçirilebilirdi.',
            'The army wanted a sturdy home-built lorry to replace imported ones and to keep up with its units over rough ground. Work began in 1933, and the first examples were tried in the winter and summer of northern Manchuria, at Gotemba, in Nagano and in Taiwan. The side-valve six-cylinder engine drives the four rear wheels; a diesel version followed. The lorry weighs 3.5 tonnes empty, carries 1.5 tonnes and reaches 60 km/h on roads. Tracks could be fitted over the four rear wheels.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi yerdeki Type 98 20 mm ile aynıdır: 20 mermilik şarjör dört saniyede boşalır, sonra yenisi takılır. Kasanın kapakları yatık durur. Namlu her yöne yataydan 5° aşağıya iner; yalnız önde, kabinin arkasındaki tente yaylarının üstünden geçebilmek için yaklaşık yatayda kalır. Zırhı olmadığı için hasar alan bataryada ilk susan silahlardandır; radarı da olmadığı için hedefi ancak görüşte bulur. Model, 1942’den sonra kullanılan ot yeşili boyayı taşır.',
        'In the game its weapon data is the same as the ground-mounted Type 98 20 mm: a 20-round magazine lasts four seconds, then a new one is fitted. The boards of the bed are folded down. The barrel depresses 5° below the horizontal in every direction except ahead, where it stays about level to clear the canopy bows behind the cab. Having no armour, it is among the first weapons to fall silent when its battery is hit, and having no radar, it finds targets only by sight. The model wears the grass green paint used from 1942.',
      ),
    ],
  },
  {
    // Kaynaklar: ja.wikipedia 試製対空戦車 ソキ (Tanaka 2006, Araki 2010, Sayama 2002), 九八式高射機関砲 (Sayama 2008), 九八式軽戦車; en.wikipedia
    // "Type 98 20 mm AAG tank" (Tomczyk 2007). Belgesi olmayan (kundak ölçüleri, renk) bilgiler dönem fotoğraflarından.
    id: 'soki',
    name: t('So-Ki deneme uçaksavar tankı', 'So-Ki experimental anti-aircraft tank'),
    summary: t(
      'Type 98 Ke-Ni hafif tankının taretsiz gövdesinde kalkanlı ikiz 20 mm: Japon ordusunun 1944’te denediği, tek örnekte kalan uçaksavar tankı.',
      'A shielded twin 20 mm mount on the turretless hull of the Type 98 Ke-Ni light tank: an anti-aircraft tank the Japanese army tried in 1944 and built only once.',
    ),
    lead: t(
      'So-Ki, Japon ordusunun tanklara eşlik edip uçaklara karşı koyacak bir araç arayışının son denemelerindendir. Type 98 Ke-Ni hafif tankının tareti sökülmüş, gövdesi yükseltilip genişletilmiş, ortasına kalkanlı bir ikiz 20 mm top konmuştur. Prototip 1944’te tamamlandı, atış ve kullanım denemelerinden geçti ama kabul edilmedi. Adı “ikiz makineli top” sözlerinin Japoncasından (sōren, kikanhō) gelir.',
      'The So-Ki was one of the Japanese army’s last attempts at a vehicle that could keep up with its tanks and fight off aircraft. The turret of the Type 98 Ke-Ni light tank was removed, the hull was raised and widened, and a shielded twin 20 mm gun was placed in the middle. The prototype was completed in 1944 and went through firing and service trials, but it was not adopted. Its name comes from the Japanese words for “twin machine cannon” (sōren, kikanhō).',
    ),
    facts: [
      { k: KV.country, v: t('Japonya', 'Japan') },
      { k: KV.service, v: t('1944 (deneme aracı, kabul edilmedi)', '1944 (experimental, not adopted)') },
      { k: KV.chassis, v: t('Type 98 Ke-Ni hafif tankı', 'Type 98 Ke-Ni light tank') },
      { k: KV.gun, v: t('2 × 20 mm (Type 2’nin ikiz sürümü)', '2 × 20 mm (twin version of the Type 2)') },
      { k: KV.round, v: t('20 × 142 mm', '20 × 142 mm') },
      { k: KV.shell, v: t('Yaklaşık 0,13 kg (izli tahrip mermisi)', 'About 0.13 kg (high-explosive tracer)') },
      { k: KV.mv, v: t('950 m/sn', '950 m/s') },
      { k: KV.rate, v: t('Namlu başına dakikada yaklaşık 300 (seri)', 'About 300 rounds per minute per barrel (cyclic)') },
      { k: KV.ammo, v: t('Namlu başına 15 mermilik şarjörler', '15-round magazines for each barrel') },
      { k: KV.engine, v: t('Type 100 hava soğutmalı 6 silindirli dizel (130 bg)', 'Type 100 air-cooled six-cylinder diesel (130 hp)') },
      { k: KV.crew, v: t('3–5 (kaynaklar ayrışıyor)', '3–5 (sources differ)') },
      { k: KV.built, v: t('1', '1') },
    ],
    sections: [
      {
        h: t('Tek namludan ikiz topa', 'From one barrel to two'),
        p: [
          t(
            'Ordu 1930’lardan beri uçaksavar topunu kamyonlara ve yarı paletli araçlara koymayı deniyordu. Mart 1941’de aynı Ke-Ni gövdesine tek namlulu 20 mm’lik bir topla Ta-Se kuruldu. Ama mermileri yere kurulu topunkinin iki katı dağılıyor, nişancı zorlanarak nişan alıyordu; Ta-Se kabul edilmedi.',
            'Since the 1930s the army had tried putting anti-aircraft guns on lorries and half-tracks. In March 1941 the Ta-Se was built on the same Ke-Ni hull with a single 20 mm gun. Its fire spread twice as wide as that of a gun on the ground, and the gunner had to aim in an awkward position, so the Ta-Se was not adopted.',
          ),
          t(
            'So-Ki’de çözüm daha çok mermi atmaktı. Topu, kundağı Çin’de ele geçirilen Alman yapımı Flak 30’a bakılarak yapılan Type 2 20 mm’nin ikiziydi. İlk değişiklikler Aralık 1943’te bitti, araç 1944’te tamamlandı. Aynı top daha sonra sabit bir ayak üstünde Type 4 olarak üretildi; tank üstündeki hâli tek örnekte kaldı.',
            'The So-Ki’s answer was to fire more shells. Its gun was a twin version of the Type 2 20 mm, whose mount was modelled on German-made Flak 30s captured in China. The first round of changes was finished in December 1943 and the vehicle was completed in 1944. The same gun was later produced on a fixed pedestal as the Type 4; on a tank it never went beyond one example.',
          ),
        ],
      },
      {
        h: t('Taretin yerinde açık bir savaş bölmesi', 'An open fighting compartment in place of the turret'),
        p: [
          t(
            'Sürücünün önündeki zırh yukarı uzatıldı, gövdenin yanları çamurlukların üstüne dek genişletildi. Ortadaki ikiz top her yöne dönüyor, nişancı topların hemen arkasındaki koltukta onlarla birlikte dönüyordu. Kalkanın bir bölümü, namlular kalkıp inerken yol versin diye menteşeliydi.',
            'The armour in front of the driver was carried upwards and the sides of the hull were widened over the mudguards. The twin gun in the middle turned in every direction, and the gunner turned with it on a seat directly behind the barrels. Part of the shield was hinged so that it made room as the guns were raised and lowered.',
          ),
          t(
            'Yan zırhın bir bölümü dışa indirilebiliyor, mürettebat açık levhaların üstünde çalışıyordu. Arkada, motorun üstüne taşan korkuluklu oturağın altında cephane dururdu. Gövde, Ke-Ni’nin altı küçük tekerlekli yürüyüş takımını ve 130 beygirlik hava soğutmalı dizel motorunu koruyordu; en kalın zırhı 16 mm’ydi.',
            'Part of the side armour could be folded outwards, and the crew worked standing on the open plates. At the back a seat with handrails reached out over the engine, with ammunition stored under it. The hull kept the Ke-Ni’s running gear with six small wheels on each side and its 130 hp air-cooled diesel; the thickest armour was 16 mm.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, yan levhaları inik durur. İki namlu 30 mermilik bir seriyle ateş eder, sonra doldurucular iki şarjörü değiştirir. Namlular önde ve yanlarda yataydan 11–15° aşağıya iner; arkada korkulukların üstünden geçebilmek için 3–7° yukarıda kalır. Radarı yoktur, hedefi ancak görüşte bulur. Aracın rengini yazan bir belge kalmadığı için ordunun o yıllarda kullandığı toprak kahvesi seçildi; kundağın ölçüleri dönem fotoğraflarından çıkarıldı.',
        'In the game the vehicle sits in a battery’s gun pit with its side plates folded down. The two barrels fire a 30-round burst, then the loaders change both magazines. The guns depress 11–15° below the horizontal to the front and sides; to the rear they stay 3–7° above it to clear the handrails. It has no radar and finds targets only by sight. No document records the vehicle’s colour, so the army’s earth brown of those years was chosen, and the dimensions of the mount were taken from period photographs.',
      ),
    ],
  },
  {
    id: 'm16j',
    name: t('M16 dörtlü 12,7 mm (JGSDF)', 'M16 Quad .50 (JGSDF)'),
    summary: t(
      'ABD’nin 1952’den başlayarak Japonya’ya verdiği M16: M3 yarı paletlisinin arka bölmesinde dört 12,7 mm’lik makineli tüfekli elektrikli taret taşır; Japon kara kuvvetleri 1974’e dek kullandı.',
      'The M16 that the United States supplied to Japan from 1952: it carries an electric turret with four 12.7 mm machine guns in the rear compartment of an M3 half-track, and Japan’s ground forces used it until 1974.',
    ),
    lead: t(
      'M16, ABD ordusunun M3 yarı paletlisine M45 dörtlü taretini yerleştirerek yaptığı uçaksavar aracıdır. ABD, yeni kurulan Japon kuvvetlerine 1952’den başlayarak bu araçtan 168 tane verdi. Araçlar önce Ulusal Güvenlik Kuvveti’nde, 1954’ten sonra da onun yerini alan Japon Kara Öz Savunma Kuvvetleri’nde (JGSDF) kullanıldı ve 1974’te emekliye ayrıldı. ABD’deki araçla aynıdır; boyası Japon ordusunun koyu zeytin rengidir ve üstünde ABD yıldızı yoktur.',
      'The M16 is an anti-aircraft vehicle the US Army made by fitting the M45 quad turret to the M3 half-track. From 1952 the United States supplied 168 of them to Japan’s newly formed forces. They served first with the National Safety Force and, from 1954, with its successor, the Japan Ground Self-Defense Force (JGSDF), and were retired in 1974. The vehicle is the same as the American one; it is painted in the Japanese army’s dark olive drab and carries no US star.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('White Motor Company (araç), Maxson (taret)', 'White Motor Company (vehicle), Maxson (turret)') },
      { k: KV.service, v: t('Japonya’da 1952–1974', 'In Japan 1952–1974') },
      { k: KV.gun, v: t('4 × 12,7 mm M2 Browning (ağır namlulu), M45 taretinde', '4 × 12.7 mm M2 Browning (heavy barrel) in an M45 turret') },
      { k: KV.round, v: M50_ROUND },
      { k: KV.mv, v: M50_MV },
      { k: KV.rate, v: t('Tüfek başına dakikada 400–500, dördünde 1.600–2.000 (seri)', '400–500 rounds per minute per gun, 1,600–2,000 from all four (cyclic)') },
      { k: KV.ammo, v: t('5.000 mermi, 200’lük kutularda', '5,000 rounds in 200-round chests') },
      { k: KV.engine, v: M3_ENGINE },
      { k: KV.sight, v: MAXSON_SIGHT },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('Japonya’ya 168 araç verildi', '168 vehicles supplied to Japan') },
    ],
    sections: [
      {
        h: t('Yeni bir ordunun ilk uçaksavarları', 'First anti-aircraft vehicles of a new army'),
        p: [
          t(
            '15 Ekim 1952’de Ulusal Güvenlik Kuvveti’nin kuruluş töreninde M16’lar, tek 37 mm’lik topla iki 12,7 mm’lik makineli tüfek taşıyan M15 yarı paletlileriyle birlikte geçti. Dört tüfekli taret alçaktan gelen uçaklara karşı yoğun ateş açar; tek nişancı ortadaki koltuktan dördünü birden kullanır.',
            'M16s took part in the ceremony marking the founding of the National Safety Force on 15 October 1952, alongside M15 half-tracks, which carried one 37 mm gun and two 12.7 mm machine guns. The four-gun turret puts up dense fire against low-flying aircraft; a single gunner in the central seat fires all four.',
          ),
        ],
      },
      {
        h: t('Araçtan üs savunmasına', 'From vehicle to base defence'),
        p: [
          t(
            'Yarı paletliler 1974’te emekli olunca taretler atılmadı: M45 kaidesi araçtan sökülüp üslerin korunması için yerde kullanılmaya devam etti.',
            'When the half-tracks were retired in 1974 the turrets were not thrown away: the M45 mounts were taken off the vehicles and kept in use on the ground to guard bases.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M16’sıyla aynıdır: dört tüfek 800 mermilik bir seriyle ateş eder, sonra doldurucular kutuları değiştirir. Yanlara ve arkaya yataydan 10° aşağıya dek ateş eder; ileride kabinin üstünden ancak 1° aşağıya iner.',
        'In the game its weapon data is the same as the American M16’s: the four guns fire an 800-round burst, then the loaders change the chests. It can fire down to 10° below the horizontal to the sides and rear, but only 1° below it ahead, over the cab.',
      ),
    ],
  },
  {
    id: 'm19a1j',
    name: t('M19A1 çift 40 mm (JGSDF)', 'M19A1 Twin 40 mm (JGSDF)'),
    summary: t(
      'ABD’nin 1950’lerin başında Japonya’ya verdiği M19: M24 Chaffee’nin parçalarıyla kurulan gövdede üstü açık ikiz Bofors 40 mm; 1979’a dek kullanıldı.',
      'The M19 the United States supplied to Japan in the early 1950s: twin 40 mm Bofors guns in an open-topped mount on a hull built from M24 Chaffee parts; it served until 1979.',
    ),
    lead: t(
      'M19, ABD ordusunun M24 Chaffee hafif tankının motorlarını ve yürüyüş takımını kullanan ikiz 40 mm’lik uçaksavarıdır. ABD 1950’lerin başında Japonya’ya 35 tane verdi; araçlar Japon Kara Öz Savunma Kuvvetleri’nde (JGSDF) 1979’a dek kaldı. Aynı yıllarda Japon birlikleri M24 Chaffee tankını da kullanıyordu: iki aracın yedek parçaları büyük ölçüde ortaktı.',
      'The M19 is a twin 40 mm anti-aircraft vehicle of the US Army that uses the engines and running gear of the M24 Chaffee light tank. The United States supplied 35 to Japan in the early 1950s, and they stayed with the Japan Ground Self-Defense Force (JGSDF) until 1979. Japanese units used the M24 Chaffee tank in the same years, so the two shared many of their spare parts.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('Cadillac (General Motors)', 'Cadillac (General Motors)') },
      { k: KV.service, v: t('Japonya’da 1950’lerin başından 1979’a dek', 'In Japan from the early 1950s until 1979') },
      { k: KV.gun, v: t('2 × 40 mm M2 (ABD yapımı Bofors L/60), M4 ikiz lafetinde', '2 × 40 mm M2 (US-built Bofors L/60) on an M4 twin mount') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('352 mermi (4’lük taraklar)', '352 rounds (4-round clips)') },
      { k: KV.engine, v: t('2 × Cadillac 44T24 V8, toplam 220 bg', '2 × Cadillac 44T24 V8, 220 hp in all') },
      { k: KV.sight, v: t('Hesaplayıcı nişangâh ve iki yansıtmalı nişangâh; radar yok', 'Computing sight and two reflex sights; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Japonya’ya 35 araç verildi', '35 vehicles supplied to Japan') },
    ],
    sections: [
      {
        h: t('İki Bofors, güçle dönen lafet', 'Two Bofors guns on a powered mount'),
        p: [
          t(
            'Lafet yağ basınçlı motorlarla saniyede 40° döner. İki dolduran 4’lük tarakları otomatik doldurucuların üstüne sürdükçe iki top dakikada 240 mermi atabilir. Radarı yoktur; mürettebat gündüz ve görerek ateş eder.',
            'Oil-gear motors turn the mount at up to 40° a second. As long as the two loaders keep dropping 4-round clips onto the automatic loaders, the two guns can fire 240 rounds a minute. There is no radar; the crew fires by day and by sight.',
          ),
        ],
      },
      {
        h: t('Yerini M42 aldı', 'Replaced by the M42'),
        p: [
          t(
            'Japonya 1960’tan başlayarak M19’ların yerine 22 M42 satın aldı. İki aracın topu aynıdır; M42 daha yeni M41 tankının parçalarıyla yapıldığı için daha hızlıydı.',
            'From 1960 Japan bought 22 M42s to replace the M19s. Both vehicles carry the same guns; the M42, made from parts of the newer M41 tank, was faster.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M19A1’iyle aynıdır: iki top 4’lük taraklarla sürekli beslenir ve sabit Bofors’un iki katı ateş eder; lafet her yöne döner ve namlular her yönde yataydan 5° aşağıya iner.',
        'In the game its weapon data is the same as the American M19A1’s: the two guns are fed continuously with 4-round clips and fire twice as much as a single Bofors; the mount turns in every direction and the barrels depress 5° below the horizontal all round.',
      ),
    ],
  },
  {
    id: 'm42j',
    name: t('M42 Duster (JGSDF)', 'M42 Duster (JGSDF)'),
    summary: t(
      'Japonya’nın 1960’tan başlayarak satın aldığı 22 M42: M41 tankının parçalarıyla kurulan gövdede üstü açık kulede iki Bofors 40 mm; hepsi 7. Tümen’de toplandı ve 1994’te emekli oldu.',
      'The 22 M42s Japan bought from 1960: two 40 mm Bofors guns in an open-topped turret on a hull built from M41 tank parts; all were grouped in the 7th Division and were retired in 1994.',
    ),
    lead: t(
      'M42, ABD ordusunun M41 hafif tankının motorunu ve yürüyüş takımını kullanan ikiz 40 mm’lik uçaksavarıdır. Japonya, elindeki 35 M19’un yerine 1960’tan başlayarak 22 tane satın aldı. Araçların hepsi 7. Tümen’in topçu alayının 5. taburunda toplandı. Yerlerini radarlı Type 87 aldı; son M42’ler Mart 1994’te ABD’ye geri verildi. Tsuchiura garnizonunda ve Chiba’daki uçaksavar okulunda birer M42 sergilenir.',
      'The M42 is a twin 40 mm anti-aircraft vehicle of the US Army that uses the engine and running gear of the M41 light tank. From 1960 Japan bought 22 of them to replace its 35 M19s, and all were grouped in the 5th battalion of the 7th Division’s artillery regiment. The radar-equipped Type 87 took their place, and the last M42s were returned to the United States in March 1994. M42s are on display at the Tsuchiura garrison and at the anti-aircraft school in Chiba.',
    ),
    facts: [
      { k: KV.country, v: JGSDF },
      { k: KV.maker, v: t('Cadillac (General Motors) ve ACF Industries', 'Cadillac (General Motors) and ACF Industries') },
      { k: KV.service, v: t('Japonya’da 1960–1994', 'In Japan 1960–1994') },
      { k: KV.gun, v: t('2 × 40 mm M2A1 (ABD yapımı Bofors L/60), M4E1 kulesinde', '2 × 40 mm M2A1 (US-built Bofors L/60) in an M4E1 turret') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('480 mermi (4’lük taraklar)', '480 rounds (4-round clips)') },
      { k: KV.engine, v: t('Continental, 6 silindirli, hava soğutmalı benzinli (500 bg)', 'Continental six-cylinder air-cooled petrol engine (500 hp)') },
      { k: KV.sight, v: t('Hesaplayıcı ve yansıtmalı nişangâh; radar yok', 'Computing sight and reflex sight; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Japonya 22 araç satın aldı', '22 vehicles bought by Japan') },
    ],
    sections: [
      {
        h: t('Walker Bulldog’un parçalarıyla', 'From Walker Bulldog parts'),
        p: [
          t(
            '500 beygirlik motor aracı yolda 72 km/sa’e çıkarır. Kule yağ basınçlı sürmeyle saniyede 40° döner; iki dolduran 4’lük tarakları sürdükçe iki top dakikada 240 mermi atar. Zırhı ince levhalardır: tüfek mermisine ve küçük parçalara karşı korur.',
            'The 500 hp engine takes the vehicle to 72 km/h on roads. Oil-gear drives turn the turret at 40° a second, and as long as the two loaders keep feeding 4-round clips the two guns fire 240 rounds a minute. The armour is thin plate, enough against rifle bullets and small splinters.',
          ),
        ],
      },
      {
        h: t('Otuz yılı aşan hizmet', 'More than thirty years in service'),
        p: [
          t(
            'Araçlar otuz yılı aşkın süre Hokkaido’daki 7. Tümen’de kaldı. 1987’de kabul edilen Type 87, iki 35 mm’lik topu ve radarıyla onların ve eski M15A1 yarı paletlilerinin yerine geçti.',
            'For more than thirty years the vehicles stayed with the 7th Division on Hokkaido. The Type 87, adopted in 1987 with two 35 mm guns and radar, replaced them and the old M15A1 half-tracks.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda silah verisi ABD’nin M42’siyle aynıdır: iki top 4’lük taraklarla sürekli beslenir, kule her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Mermileri M19A1’inkinden biraz daha az dağılır.',
        'In the game its weapon data is the same as the American M42’s: the two guns are fed continuously with 4-round clips, the turret turns in every direction and the barrels depress 5° below the horizontal all round. Its shells scatter a little less than the M19A1’s.',
      ),
    ],
  },
];
