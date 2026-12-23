// Ansiklopedi makaleleri: uçaksavar araçları (kendinden yürüyen uçaksavarlar). Biçim topların makaleleriyle aynı (GunArticle);
// sayfa, taşıyıcının verilerini (yürüyen takım, zırh, ağırlık, hız, üretim) silah tablosundan (aaWeapons.ts `vehicle`) kendisi ekler.
// Tarih ve sayılar yaygın kaynaklarla uyuşmalı; emin olunmayan bilgi yazılmaz, aralıkla ya da "yaklaşık" ile verilir.
// Adresler liste.ts AA_ENCYCLOPEDIA'da: makalesi yazılmayan aracın adresi de olmaz (hangardaki bağlantı 404'e gitmesin).

import { t } from '../tur';
import type { GunArticle } from './hava-savunmasi';

export const KV = {
  country: t('Ülke', 'Country'),
  maker: t('Tasarım ve üretim', 'Design and manufacture'),
  service: t('Hizmete giriş', 'Entered service'),
  chassis: t('Şasi', 'Chassis'),
  gun: t('Silah', 'Armament'),
  round: t('Fişek', 'Cartridge'),
  shell: t('Mermi', 'Projectile'),
  mv: t('Namlu hızı', 'Muzzle velocity'),
  rate: t('Atış hızı', 'Rate of fire'),
  ammo: t('Cephane', 'Ammunition carried'),
  engine: t('Motor', 'Engine'),
  crew: t('Mürettebat', 'Crew'),
  built: t('Üretim', 'Number built'),
  sight: t('Nişan', 'Fire control'),
};

// M3 yarı paletlileri (M13, M16): TM 9-710 (23 Şubat 1944; ölçü tablosu, §3i–k, §183, §185), AFV Database (M13, M16, M3), İngilizce
// Vikipedi (M13 ve M16 MGMC, M45 Quadmount; yalnız ondan gelen bilgi az ve yaygın olan). Ayrıntılı kaynak listesi modelcinin veri dosyalarında.
const M3_HULL = t(
  'Gövde M3 yarı paletlisininkidir: önde iki tekerlek, arkada kauçuk bantlı palet; yolda 72 km/sa’e çıkar. Zırhı ince çelik levhadır: yanlar ve arka 6,35 mm, ön camın kapağı 12,7 mm; tüfek mermisine ve küçük parçalara karşı korur.',
  'The hull is the M3 half-track’s: two wheels at the front and a rubber band track at the rear; it reaches 72 km/h on roads. Its armour is thin steel plate, 6.35 mm on the sides and rear and 12.7 mm on the windscreen cover, enough against rifle bullets and small splinters.',
);
const M3_ENGINE = t('White 160AX, 6 silindirli benzinli (128–147 bg)', 'White 160AX six-cylinder petrol engine (128–147 hp)');
const M50_ROUND = t('12,7 × 99 mm (.50 BMG)', '12.7 × 99 mm (.50 BMG)');
const M50_MV = t('Yaklaşık 860–890 m/sn', 'About 860–890 m/s');
// İkiz Bofors araçları (M19A1, M42A1): FM 44-62, TM 9-729, afvdatabase (TM 9-757/761/761A/7218 özetleri), inetres, ABD donanmasının 40 mm verisi.
const BOFORS_SHELL = t('Yaklaşık 0,9 kg izli, kendini imha eden', 'About 0.9 kg tracer, self-destroying');
const BOFORS_MV = t('Yaklaşık 880 m/sn', 'About 880 m/s');
const BOFORS_RATE = t('Namlu başına dakikada 120, ikisinde 240 (seri)', '120 rounds per minute per barrel, 240 from both (cyclic)');
const MAXSON_SIGHT = t('Yansıtmalı nişangâh (Mk 9 ya da M18); radar ve hesaplayıcı yok', 'Reflector sight (Mk 9 or M18); no radar or predictor');

// Panzer IV uçaksavarları (Wirbelwind, Kugelblitz): historyofwar.org (J. Rickard), tankarchives.com (P. Samsonov), tank-afv.com,
// panzerworld.com, achtungpanzer.com, armedconflicts.com (valka.cz); Flakvierling 38 için TM E9-228 ve MIS Special Series No. 10.
const PZ4_ENGINE = t('Maybach HL 120 TRM, V12 benzinli (300 PS)', 'Maybach HL 120 TRM V12 petrol engine (300 PS)');

export const VEHICLE_ARTICLES: GunArticle[] = [
  {
    id: 'm13',
    name: t('M13 ikiz 12,7 mm', 'M13 Twin .50'),
    summary: t(
      'M3 yarı paletlisinin arka bölmesinde iki 12,7 mm’lik makineli tüfekli elektrikli bir taret taşıyan ABD uçaksavar aracı; 1942–1943’te üretildi.',
      'A US anti-aircraft half-track that carries an electric turret with two 12.7 mm machine guns in its rear compartment; built in 1942–1943.',
    ),
    lead: t(
      'M13, ABD ordusunun M3 yarı paletli zırhlı aracının arka bölmesine Maxson şirketinin M33 taretini yerleştirdiği uçaksavar aracıdır. Tarette iki yanda birer M2 makineli tüfek bulunur; tek nişancı ortadaki koltuktan ikisini birden kullanır. White Motor şirketi 1.103 tane yaptı; bunların yaklaşık yarısı daha orduya verilmeden dört tüfekli M16’ya çevrildi. Mürettebat beş kişidir: komutan, sürücü, nişancı ve iki doldurucu.',
      'The M13 is a US Army anti-aircraft vehicle made by fitting the Maxson company’s M33 turret into the rear compartment of the M3 armoured half-track. The turret carries one M2 machine gun on each side, and a single gunner in the central seat fires both. White Motor Company built 1,103, and about half of them were converted to the four-gun M16 before they reached the Army. The crew is five: commander, driver, gunner and two loaders.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('White Motor Company (araç), Maxson (taret)', 'White Motor Company (vehicle), Maxson (turret)') },
      { k: KV.service, v: t('1943–1944', '1943–1944') },
      { k: KV.gun, v: t('2 × 12,7 mm M2 Browning (ağır namlulu), M33 taretinde', '2 × 12.7 mm M2 Browning (heavy barrel) in an M33 turret') },
      { k: KV.round, v: M50_ROUND },
      { k: KV.mv, v: M50_MV },
      { k: KV.rate, v: t('Tüfek başına dakikada 400–500, ikisinde 800–1.000 (seri)', '400–500 rounds per minute per gun, 800–1,000 from both (cyclic)') },
      { k: KV.ammo, v: t('5.000 mermi; her tüfeğe 200’lük kutu', '5,000 rounds; a 200-round chest for each gun') },
      { k: KV.engine, v: M3_ENGINE },
      { k: KV.sight, v: MAXSON_SIGHT },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('1.103 (1942–1943); yaklaşık yarısı M16’ya çevrildi', '1,103 (1942–1943); about half were converted to M16s') },
    ],
    sections: [
      {
        h: t('Yarı paletli gövde', 'The half-track hull'),
        p: [
          M3_HULL,
          t(
            'Arka bölmenin arka kapısı yoktur; yakıt depoları sürücü bölmesinin hemen arkasında, iki yandadır. Yan ve arka duvarların üst levhaları menteşelidir: yürüyüşte kalkık durur, taret alçağa ateş edeceğinde dışarı indirilir. Kimi araçlarda tamponda vinç yerine hendekten çıkmaya yarayan bir silindir bulunurdu.',
            'The rear compartment has no rear door, and the fuel tanks sit on each side just behind the driver’s compartment. The upper plates of the side and rear walls are hinged: they stand up on the march and are folded down outwards when the turret must fire low. Some vehicles carried an unditching roller on the bumper instead of a winch.',
          ),
        ],
      },
      {
        h: t('Maxson tareti', 'The Maxson turret'),
        p: [
          t(
            'M33 tareti 1 beygirlik, 12 voltluk bir elektrik motoruyla döner ve yükselir; nişancı iki tutamakla saniyede 55°’ye dek hız verir. Güç iki 6 voltluk aküden gelir, aküleri taretin arkasındaki küçük benzinli şarj grubu doldurur. Tüfekler −10° ile +90° arasında yükselir, taret sınırsız döner.',
            'The M33 turret is traversed and elevated by a 1 hp, 12-volt electric motor; the gunner controls the speed, up to 55° a second, with two handles. Power comes from two 6-volt batteries, charged by a small petrol-engined charger at the back of the turret. The guns elevate from −10° to +90° and the turret turns without limit.',
          ),
          t(
            'Tüfekler büyük, kollu yükseliş yaylarının taşıdığı beşiklerde durur; her birinin dışında 200 mermilik bir kutu vardır. Nişancının önünde ince bir zırh levhası bulunur; nişancı yansıtmalı bir nişangâhla, gözüyle nişan alır. Aynı taret M5 yarı paletlisinde M14 adıyla da kullanıldı; bunların çoğu İngiltere’ye verildi.',
            'The guns sit in cradles carried by large spoked elevating sectors, each with a 200-round chest on its outer side. A thin armour plate stands in front of the gunner, who aims by eye through a reflector sight. The same turret was also used on the M5 half-track as the M14, most of which went to Britain.',
          ),
        ],
      },
      {
        h: t('Sahada', 'In the field'),
        p: [
          t(
            'M13’ler 1943’te birliklere verilmeye başlandı. Ocak 1944’te İtalya’da, Anzio çıkarmasında çıkarma bölgesini uçaklara karşı korudular, sonra piyadeyi de desteklediler. 1944’te yerlerini dört tüfekli M16’lar aldı.',
            'M13s began to reach units in 1943. At the Anzio landing in Italy in January 1944 they protected the beachhead against aircraft and later supported the infantry as well. In 1944 the four-gun M16 took their place.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur; iki tüfek 400 mermilik bir seriyle ateş eder, sonra doldurucular kutuları değiştirir. Taret akülerle çabuk döner. Yan ve arka paneller kalkık olduğu için tüfekler yanlara ve arkaya yataydan ancak 5–8° aşağıya iner; ileride kabinin üstünden yataydan 2,5° aşağısına ateş edemez.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm; the two guns fire a 400-round burst, then the loaders change the chests. The battery-driven turret swings quickly. Because the side and rear panels are raised, the guns depress only 5–8° below the horizontal to the sides and rear, and ahead they cannot fire lower than 2.5° below the horizontal over the cab.',
      ),
    ],
  },
  {
    id: 'm16',
    name: t('M16 dörtlü 12,7 mm', 'M16 Quad .50'),
    summary: t(
      'M3 yarı paletlisinin arka bölmesinde dört 12,7 mm’lik makineli tüfekli elektrikli bir taret taşıyan ABD uçaksavar aracı; 1943’ten üretildi.',
      'A US anti-aircraft half-track that carries an electric turret with four 12.7 mm machine guns in its rear compartment; built from 1943.',
    ),
    lead: t(
      'M16, ABD ordusunun M3 yarı paletli zırhlı aracının arka bölmesine M45 taretini yerleştirdiği uçaksavar aracıdır. Maxson şirketinin geliştirdiği tarette iki yanda ikişer M2 makineli tüfek bulunur; tek nişancı ortadaki koltuktan dördünü birden kullanır. White Motor şirketi Mayıs 1943 ile Mart 1944 arasında 2.877 tane üretti; iki tüfekli M13’lerin ve T10’ların yüzlercesi de sonradan M16’ya çevrildi. Mürettebat beş kişidir. Alçaktan saldıran uçaklara karşı yapılan araç, ateş gücü yüzünden piyadeyi desteklemekte de çok kullanıldı.',
      'The M16 is a US Army anti-aircraft vehicle made by fitting the M45 turret into the rear compartment of the M3 armoured half-track. The turret, developed by the Maxson company, carries two M2 machine guns on each side, and a single gunner in the central seat fires all four. White Motor Company built 2,877 between May 1943 and March 1944, and several hundred twin-gun M13s and T10s were later converted to M16s. The crew is five. Built against low-flying attack aircraft, it was also much used to support the infantry because of its firepower.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('White Motor Company (araç), Maxson (taret)', 'White Motor Company (vehicle), Maxson (turret)') },
      { k: KV.service, v: t('1943’ten (ilk teslim Mayıs 1943)', 'From 1943 (first delivered in May 1943)') },
      { k: KV.gun, v: t('4 × 12,7 mm M2 Browning (ağır namlulu), M45 taretinde', '4 × 12.7 mm M2 Browning (heavy barrel) in an M45 turret') },
      { k: KV.round, v: M50_ROUND },
      { k: KV.mv, v: M50_MV },
      { k: KV.rate, v: t('Tüfek başına dakikada 400–500, dördünde 1.600–2.000 (seri)', '400–500 rounds per minute per gun, 1,600–2,000 from all four (cyclic)') },
      { k: KV.ammo, v: t('5.000 mermi: tarette dört, bölmede altı yedek 200’lük kutu ve kayışlar', '5,000 rounds: four 200-round chests on the turret, six spares in the compartment, and belts') },
      { k: KV.engine, v: M3_ENGINE },
      { k: KV.sight, v: MAXSON_SIGHT },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('2.877 yeni (1943–1944); M13 ve T10’lardan dönüştürülenler ayrıca', '2,877 new (1943–1944), plus vehicles converted from M13s and T10s') },
    ],
    sections: [
      {
        h: t('Yarı paletli gövde', 'The half-track hull'),
        p: [
          M3_HULL,
          t(
            'Arka bölmenin yan ve arka duvarlarının üst levhaları menteşelidir: taret alçağa ateş edeceğinde dışarı indirilir. M16’nın levhalarının üst kenarında tüfeklerin daha çok alçalabilmesi için bir oyuk vardır; arka kapı yoktur, arka levhada iki eşya sandığı ve bir kova taşınır.',
            'The upper plates of the rear compartment’s side and rear walls are hinged and are folded down outwards when the turret must fire low. On the M16 their upper edges have a cut-out so that the guns can depress further; there is no rear door, and the rear plate carries two stowage boxes and a bucket.',
          ),
        ],
      },
      {
        h: t('Maxson tareti', 'The Maxson turret'),
        p: [
          t(
            'Taret 1 beygirlik, 12 voltluk bir elektrik motoruyla döner ve yükselir; nişancı iki tutamakla saniyede 60°’ye dek hız verir. Güç iki 6 voltluk aküden gelir, aküleri taretin arkasındaki küçük benzinli şarj grubu doldurur. Tüfekler −10° ile +90° arasında yükselir, taret sınırsız döner.',
            'The turret is traversed and elevated by a 1 hp, 12-volt electric motor; the gunner controls the speed, up to 60° a second, with two handles. Power comes from two 6-volt batteries, charged by a small petrol-engined charger at the back of the turret. The guns elevate from −10° to +90° and the turret turns without limit.',
          ),
          t(
            'Her tüfeğin yanında 200 mermilik bir kutu durur; araç 5.000 mermi taşır ve kutuları iki doldurucu değiştirir. Nişancı yansıtmalı bir nişangâhla, gözüyle nişan alır.',
            'Each gun has a 200-round chest beside it; the vehicle carries 5,000 rounds, and two loaders change the chests. The gunner aims by eye through a reflector sight.',
          ),
        ],
      },
      {
        h: t('Sahada', 'In the field'),
        p: [
          t(
            'M16’lar 1944’ten itibaren İtalya’da ve Normandiya’dan Ardennes’e Batı Avrupa’da kullanıldı. Dört tüfeğin yoğun ateşi alçaktan gelen uçakları caydırırdı; araç piyadeye karşı da çok etkiliydi ve askerler ona “meat chopper” (et kıyıcı) adını taktı. Kore’de (1950–1953) ABD ordusu, deniz piyadeleri ve Güney Kore ordusu M16’yı yine çok kullandı.',
            'M16s were used from 1944 in Italy and in western Europe from Normandy to the Ardennes. The dense fire of four guns deterred low-flying aircraft; it was also very effective against infantry, and soldiers called it the “meat chopper”. In Korea (1950–1953) the US Army, the Marine Corps and the South Korean army again used it widely.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur; dört tüfek 800 mermilik bir seriyle ateş eder, sonra doldurucular kutuları değiştirir. Silah verisi sabit M45 ile aynıdır, ama paneller katlı olduğu için yanlara ve arkaya yataydan 10° aşağıya dek ateş eder; yalnız ileride alt tüfeklerin mermi yolu ön cam zırhına çarptığından kabinin üstünden yataydan ancak 1° aşağıya iner.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm; the four guns fire an 800-round burst, then the loaders change the chests. Its weapon data is the same as the fixed M45’s, but with the panels folded it can fire down to 10° below the horizontal to the sides and rear; only ahead, where the lower guns’ bullets would strike the windscreen armour, it depresses just 1° below the horizontal over the cab.',
      ),
    ],
  },
  {
    id: 'm19a1',
    name: t('M19A1 çift 40 mm', 'M19A1 Twin 40 mm'),
    summary: t(
      'M24 Chaffee hafif tankının parçalarıyla kurulan ABD uçaksavarı: arkadaki üstü açık lafetinde iki Bofors 40 mm topu taşır; M19 1944’te kabul edildi, A1’e yardımcı motor-jeneratör eklendi.',
      'A US anti-aircraft vehicle built from M24 Chaffee light tank parts, carrying two 40 mm Bofors guns in an open-topped mount at the rear; the M19 was accepted in 1944 and the A1 gained an auxiliary engine-generator.',
    ),
    lead: t(
      'M19, ABD ordusunun M24 Chaffee hafif tankının motorlarını, dişli kutularını ve yürüyüş takımını kullanan kundağı motorlu uçaksavarıdır. Deneme aracı T65E1, M24’ün öncülü T24’ün parçalarıyla kuruldu ve Mayıs 1944’te M19 olarak kabul edildi. Cadillac’a 904 araç sipariş edildi, ancak savaşın sonuna dek 285 kadarı tamamlandı. Motorlar gövdenin ortasına alındı; arkadaki üstü açık M4 lafetinde iki 40 mm M2 topu durur ve mürettebat altı kişidir. 1950’lerde yenilenen M19A1’de topları ana motorlar çalışmadan döndürebilmek için sağ çamurluğa yardımcı bir motor-jeneratör eklendi.',
      'The M19 is a US Army self-propelled anti-aircraft gun that uses the engines, transmissions and running gear of the M24 Chaffee light tank. Its trial vehicle, the T65E1, was built from parts of the T24, the M24’s forerunner, and was accepted as the M19 in May 1944. Cadillac was given an order for 904, but only about 285 were completed by the end of the war. The engines were moved to the middle of the hull; the open-topped M4 mount at the rear carries two 40 mm M2 guns, and the crew is six. In the M19A1, rebuilt in the 1950s, an auxiliary engine-generator was added on the right fender so that the guns could be laid without running the main engines.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('Cadillac (General Motors)', 'Cadillac (General Motors)') },
      { k: KV.service, v: t('Mayıs 1944’te kabul edildi (M19); M19A1 1950’lerde', 'Accepted in May 1944 (M19); M19A1 in the 1950s') },
      { k: KV.gun, v: t('2 × 40 mm M2 (ABD yapımı Bofors L/60), M4 ikiz lafetinde', '2 × 40 mm M2 (US-built Bofors L/60) on an M4 twin mount') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('352 mermi (4’lük taraklar); M28 römorkunda 320 daha', '352 rounds (4-round clips); 320 more in the M28 trailer') },
      { k: KV.engine, v: t('2 × Cadillac 44T24 V8, toplam 220 bg', '2 × Cadillac 44T24 V8, 220 hp in all') },
      { k: KV.sight, v: t('M13 hesaplayıcı nişangâh ve iki yansıtmalı nişangâh; radar yok', 'M13 computing sight and two reflex sights; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Yaklaşık 285 (1944–1945)', 'About 285 (1944–1945)') },
    ],
    sections: [
      {
        h: t('Chaffee’nin parçalarıyla', 'From Chaffee parts'),
        p: [
          t(
            'Gövde M24’ünkinden uzundur: yanda beş çift yol tekeri, dört çift dönüş makarası, önde çeker dişli ve arkada gergi tekeri vardır. İki Cadillac V8 motoru 220 beygir verir; araç yolda 50 km/sa’e yaklaşır. Zırhı yalnız 12,7 mm’dir: tüfek mermisine ve küçük parçalara karşı korur. Sürücü ve yanındaki kısım lideri öndeki iki yuvarlak kapaktan girer; arkadaki lafetin çevresinde on iki cephane sandığı bir halka oluşturur.',
            'The hull is longer than the M24’s: it has five pairs of road wheels a side, four pairs of return rollers, the drive sprocket at the front and the idler at the rear. Two Cadillac V8s give 220 hp and take the vehicle to about 50 km/h on roads. Its armour is only 12.7 mm, enough against rifle bullets and small splinters. The driver and the section leader beside him enter through two round hatches at the front; at the rear, twelve ammunition containers form a ring round the mount.',
          ),
        ],
      },
      {
        h: t('İki Bofors, bir hesaplayıcı nişangâh', 'Two Bofors guns and a computing sight'),
        p: [
          t(
            'Lafet yağ basınçlı motorlarla saniyede 40° döner ve 25° yükselir; nişancı iki kollu kumandayla namluları yönlendirir, takım lideri hedefin hızını ve rotasını M13 hesaplayıcı nişangâhına girer. İki dolduran 4’lük tarakları otomatik doldurucuların üstüne sürdükçe iki top dakikada 240 mermi atabilir. Radar yoktu; araç gündüz ve görerek ateş ederdi.',
            'The mount is driven by oil-gear motors at up to 40° a second in traverse and 25° in elevation; the gun pointer lays the guns with a two-handled controller while the squad leader sets the target’s speed and course on the M13 computing sight. As long as the two loaders keep dropping 4-round clips onto the automatic loaders, the two guns can fire 240 rounds a minute. There was no radar; the vehicle fired by day and by sight.',
          ),
        ],
      },
      {
        h: t('Kore’de', 'In Korea'),
        p: [
          t(
            'Araç savaşta çatışmaya yetişmedi; ilk kez 1950’de Kore’de kullanıldı. Düşman uçağı az olduğu için çoğunlukla piyadeyi destekledi; 40 mm’lik topları kalabalık piyade saldırılarına karşı çok etkili oldu. ABD ordusundaki yerini 1950’lerde M41 tankının parçalarıyla kurulan M42 aldı; Hollanda 1951’de, Japonya 1954’te M19 aldı.',
            'The vehicle arrived too late for combat in the war and was first used in Korea in 1950. With few enemy aircraft about, it mostly supported the infantry, and its 40 mm guns proved very effective against massed infantry attacks. In the US Army it was replaced in the 1950s by the M42, built from M41 tank parts; the Netherlands received M19s in 1951 and Japan in 1954.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top 4’lük taraklarla sürekli beslenir ve sabit Bofors’un iki katı ateş eder; lafet her yöne döner ve namlular her yönde yataydan 5° aşağıya iner.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns are fed continuously with 4-round clips and fire twice as much as a single Bofors; the mount turns in every direction and the barrels depress 5° below the horizontal all round.',
      ),
    ],
  },
  {
    id: 'm42',
    name: t('M42A1 Duster', 'M42A1 Duster'),
    summary: t(
      'M41 hafif tankının şasisine kurulan ABD uçaksavarı: üstü açık kulesinde iki Bofors 40 mm topu taşır; M42 1953’te hizmete girdi, 1956’dan M42A1’in motoru yakıt püskürtmelidir.',
      'A US anti-aircraft vehicle built on the M41 light tank chassis, carrying two 40 mm Bofors guns in an open-topped turret; the M42 entered service in 1953, and from 1956 the M42A1 had a fuel-injected engine.',
    ),
    lead: t(
      'M42, ABD ordusunun M19’un yerine geliştirdiği kundağı motorlu uçaksavarıdır. M41 hafif tankının motorunu, dişli kutusunu ve yürüyüş takımını kullanır; motor arkada, üstü açık M4E1 kulesi gövdenin ortasındadır ve iki 40 mm M2A1 topu taşır. İlk araç Ağustos 1951’de teslim alındı, araç 1953 sonunda hizmete girdi. Cadillac ve ACF yaklaşık 3.700 araç yaptı; 1956’dan sonra üretilen ve dönüştürülen araçlar, yakıt püskürtmeli motorlarıyla M42A1 adını aldı. Mürettebat altı kişidir: sürücü ve komutan önde, nişancı, nişangâh ayarcısı ve iki dolduran kulede.',
      'The M42 is a self-propelled anti-aircraft gun the US Army developed to replace the M19. It uses the engine, transmission and running gear of the M41 light tank; the engine is at the rear, and the open-topped M4E1 turret in the middle of the hull carries two 40 mm M2A1 guns. The first vehicle was accepted in August 1951 and the type entered service at the end of 1953. Cadillac and ACF built about 3,700; vehicles built or converted from 1956 received a fuel-injected engine and the designation M42A1. The crew is six: the driver and commander at the front, and the gunner, sight setter and two loaders in the turret.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('Cadillac (General Motors) ve ACF Industries', 'Cadillac (General Motors) and ACF Industries') },
      { k: KV.service, v: t('1953 (M42); M42A1 1956’dan', '1953 (M42); M42A1 from 1956') },
      { k: KV.gun, v: t('2 × 40 mm M2A1 (ABD yapımı Bofors L/60), M4E1 kulesinde', '2 × 40 mm M2A1 (US-built Bofors L/60) in an M4E1 turret') },
      { k: KV.shell, v: BOFORS_SHELL },
      { k: KV.mv, v: BOFORS_MV },
      { k: KV.rate, v: BOFORS_RATE },
      { k: KV.ammo, v: t('480 mermi (4’lük taraklar)', '480 rounds (4-round clips)') },
      { k: KV.engine, v: t('Continental AOSI-895-5, 6 silindirli, hava soğutmalı, yakıt püskürtmeli (500 bg)', 'Continental AOSI-895-5 six-cylinder, air-cooled, fuel-injected engine (500 hp)') },
      { k: KV.sight, v: t('M38 hesaplayıcı nişangâh (geç araçlarda kaldırıldı) ve M24C yansıtmalı nişangâh; radar yok', 'M38 computing sight (removed on late vehicles) and M24C reflex sight; no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('Yaklaşık 3.700 (1951–1959)', 'About 3,700 (1951–1959)') },
    ],
    sections: [
      {
        h: t('Walker Bulldog’un şasisinde', 'On the Walker Bulldog chassis'),
        p: [
          t(
            'Yürüyüş takımı M41’inkidir: yanda beş çift yol tekeri, üç çift dönüş makarası, arkada çeker dişli ve önde gergi tekeri vardır; paletlerin lastik yastıkları yolu korur. 500 beygirlik altı silindirli hava soğutmalı motor aracı yolda 72 km/sa’e çıkarır. Zırh ince levhalardır: gövdenin önünde 13–25 mm, kulenin yanlarında 8 mm; tüfek mermisine ve küçük parçalara karşı korur. Çamurlukların üstündeki sandıklar hazır mermiyi, yedek namluları ve aletleri taşır.',
            'The running gear is the M41’s: five pairs of road wheels a side, three pairs of return rollers, the drive sprocket at the rear and the idler at the front; rubber pads on the tracks spare the roads. A 500 hp six-cylinder air-cooled engine takes the vehicle to 72 km/h on roads. The armour is thin plate, 13–25 mm at the front of the hull and 8 mm on the turret sides, enough against rifle bullets and small splinters. Boxes on the fenders carry ready ammunition, spare barrels and tools.',
          ),
        ],
      },
      {
        h: t('İki Bofors, bir hesaplayıcı nişangâh', 'Two Bofors guns and a computing sight'),
        p: [
          t(
            'Kule yağ basınçlı sürmeyle saniyede 40° döner ve namlular saniyede 25° yükselir; nişancı M24C yansıtmalı nişangâhla güçle nişan alır, sağdaki nişangâh ayarcısı hedefin hızını ve yönünü M38 hesaplayıcı nişangâhına girer. İki dolduran 4’lük tarakları otomatik doldurucuların üstüne sürdükçe iki top dakikada 240 mermi atar. Radarı yoktu; geç üretim araçlarda hesaplayıcı nişangâh da kaldırıldı ve nişancılar yansıtmalı ve halkalı nişangâhlarla ateş etti.',
            'Oil-gear drives turn the turret at 40° a second and raise the guns at 25° a second; the gunner lays them under power with the M24C reflex sight, while the sight setter on the right feeds the target’s speed and course into the M38 computing sight. As long as the two loaders keep dropping 4-round clips onto the automatic loaders, the two guns fire 240 rounds a minute. It had no radar, and late production vehicles even lost the computing sight, their gunners firing with the reflex and ring sights.',
          ),
        ],
      },
      {
        h: t('Vietnam’da', 'In Vietnam'),
        p: [
          t(
            '1950’lerin sonunda ordu, jet uçaklarına karşı topların yetersiz kaldığına karar verip füzelere geçti; M42’ler 1963’e dek düzenli ordudan çekildi. Alçak irtifayı korumak için 1966 sonbaharında M42A1’ler yeniden göreve çağrıldı ve üç tabur Vietnam’a gitti. Hava tehdidi gerçekleşmeyince araçlar çoğunlukla üs çevresinin savunmasında ve konvoy korumasında kullanıldı; iki 40 mm’lik top kalabalık piyade saldırılarına karşı çok etkiliydi. Taburlar Aralık 1971’de döndü; Ulusal Muhafız M42’yi 1988’e dek kullandı.',
            'At the end of the 1950s the army decided that guns could no longer cope with jet aircraft and turned to missiles, and by 1963 the M42s had left the regular army. To cover the low altitudes, M42A1s were recalled to service in the autumn of 1966 and three battalions went to Vietnam. When the air threat never came, the vehicles were mostly used for base perimeter defence and convoy escort, where the two 40 mm guns were very effective against massed infantry attacks. The battalions came home in December 1971; the National Guard kept the M42 until 1988.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top 4’lük taraklarla sürekli beslenir; kule her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Hesaplayıcı nişangâhı yüzünden mermileri M19A1’inkinden biraz daha az dağılır.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns are fed continuously with 4-round clips; the turret turns in every direction and the barrels depress 5° below the horizontal all round. Thanks to its computing sight its shells scatter a little less than the M19A1’s.',
      ),
    ],
  },
  {
    id: 'wirbelwind',
    name: t('Flakpanzer IV Wirbelwind', 'Flakpanzer IV Wirbelwind'),
    summary: t(
      'Onarılmış Panzer IV gövdesinde, üstü açık dokuz köşeli kulesinde dört 2 cm’lik topu taşıyan Alman uçaksavar tankı: 1944’te birliklere verildi.',
      'A German anti-aircraft tank with four 2 cm guns in an open-topped nine-sided turret on a rebuilt Panzer IV hull: it was issued to units in 1944.',
    ),
    lead: t(
      'Flakpanzer IV “Wirbelwind” (kasırga), dört 2 cm Flak 38 topunu tek lafette birleştiren Flakvierling 38’i Panzer IV tankının gövdesinde, dönen ve üstü açık dokuz köşeli bir kuleye yerleştiren Alman uçaksavar tankıdır. Panzer birlikleri, alçaktan saldıran avcı-bombardıman uçaklarına karşı tanklarla birlikte ilerleyebilen ve zırhla korunan bir uçaksavar istiyordu; ilk örnek Mayıs 1944’ün sonunda Guderian’a gösterildi. Araçlar, cepheden onarıma dönen Panzer IV gövdelerinden Silezya’daki Sagan’da dönüştürüldü; 1944 yazından 1945 başına dek yaklaşık 105 adet yapıldı (kaynaklar 86 ile 105 arasında sayı verir).',
      'The Flakpanzer IV “Wirbelwind” (whirlwind) is a German anti-aircraft tank that places the Flakvierling 38, four 2 cm Flak 38 guns on a single mount, in a rotating, open-topped nine-sided turret on the hull of the Panzer IV tank. Armoured units wanted an anti-aircraft vehicle that could advance with the tanks under armour against low-flying fighter-bombers; the first example was shown to Guderian at the end of May 1944. The vehicles were converted at Sagan in Silesia from Panzer IV hulls returned from the front for repair; about 105 were built from the summer of 1944 to early 1945 (sources give between 86 and 105).',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.maker, v: t('Kommando Ostbau, Sagan (Silezya): onarılmış Panzer IV gövdelerinin dönüşümü', 'Kommando Ostbau, Sagan (Silesia): conversion of rebuilt Panzer IV hulls') },
      { k: KV.service, v: t('1944', '1944') },
      { k: KV.gun, v: t('2 cm Flakvierling 38 (dört 2 cm Flak 38), dokuz köşeli açık kulede', 'A 2 cm Flakvierling 38 (four 2 cm Flak 38) in a nine-sided open turret') },
      { k: KV.round, v: t('20 × 138 mm B', '20 × 138 mm B') },
      { k: KV.shell, v: t('Yaklaşık 115–132 g patlayıcı-yakıcı izli, kendini imha eden', 'About 115–132 g high-explosive incendiary tracer, self-destroying') },
      { k: KV.mv, v: t('Yaklaşık 900 m/sn', 'About 900 m/s') },
      { k: KV.rate, v: t('Dört namluda dakikada 1.680–1.920 (seri), 700–800 (pratik)', '1,680–1,920 rounds per minute from four barrels (cyclic), 700–800 (practical)') },
      { k: KV.ammo, v: t('3.200 mermi (20’lik şarjörler)', '3,200 rounds (20-round magazines)') },
      { k: KV.engine, v: PZ4_ENGINE },
      { k: KV.crew, v: t('5 (bazı kaynaklarda 6)', '5 (6 in some sources)') },
      { k: KV.built, v: t('Yaklaşık 105 (1944–1945)', 'About 105 (1944–1945)') },
    ],
    sections: [
      {
        h: t('Panzer IV’ün gövdesinde açık kule', 'An open turret on a Panzer IV hull'),
        p: [
          t(
            'Gövdeler cepheden dönen ve onarılan Panzer IV’lerden alındı; çoğu Ausf. G ve H, sonrakiler Ausf. J gövdesiydi. Tankın kulesi kaldırıldı, yerine aynı kule yatağına oturan, 16 mm’lik levhalardan kaynaklı, dokuz köşeli ve üstü açık bir kule kondu. Kule yalnız tüfek mermisine ve parçalara karşı korur; üstü açık olduğu için nişancı ve dolduranlar gökyüzünü görebilirdi. Gövdenin 80 mm’lik ön zırhı, 300 beygirlik Maybach motoru ve yürüyüş takımı tankınkiyle aynı kaldı.',
            'The hulls came from Panzer IVs returned from the front and repaired; most were Ausf. G and H hulls, later ones Ausf. J. The tank turret was removed and replaced by an open-topped nine-sided turret welded from 16 mm plates and seated on the same turret ring. The turret protects only against rifle bullets and splinters; being open, it let the gunner and loaders see the sky. The hull’s 80 mm front armour, its 300 hp Maybach engine and the running gear stayed as on the tank.',
          ),
        ],
      },
      {
        h: t('Dört namlu, iki dolduran', 'Four barrels, two loaders'),
        p: [
          t(
            'Flakvierling 38 kulenin tabanına kuruldu ve kuleyle birlikte döner. Nişancı topların arkasındaki koltukta oturur ve el çarklarıyla nişan alır; sağda ve solda birer dolduran, kendi tarafındaki iki topun 20’lik şarjörlerini değiştirir. Dört namlu birlikte dakikada 1.800’e yakın seri hızla atar; pratikte dakikada 700–800 mermi atılabiliyordu. Araç 3.200 mermi taşıyordu; etkili tavan yaklaşık 2,2 km’ydi.',
            'The Flakvierling 38 was mounted on the turret floor and turns with the turret. The gunner sits behind the guns and aims with handwheels; a loader on each side changes the 20-round magazines of the two guns on his side. The four barrels together fire at a cyclic rate of nearly 1,800 rounds a minute; in practice 700–800 rounds a minute could be fired. The vehicle carried 3,200 rounds, and its effective ceiling was about 2.2 km.',
          ),
        ],
      },
      {
        h: t('Birliklerde', 'In service'),
        p: [
          t(
            'Wirbelwind’ler Panzer alaylarının uçaksavar takımlarına verildi ve 1944 sonbaharından 1945 baharına dek batıda ve doğuda kullanıldı. Alçaktan gelen uçağa karşı yoğun ateşi etkiliydi, ama 2 cm’lik mermi giderek daha sağlam yapılan avcı-bombardıman uçaklarına karşı yetersiz kalmaya başladı; aynı gövdede 3,7 cm’lik topu taşıyan Ostwind bu yüzden geliştirildi. Kanada’daki CFB Borden’da bir örneği korunmaktadır.',
            'Wirbelwinds were issued to the anti-aircraft platoons of panzer regiments and served in the west and the east from the autumn of 1944 to the spring of 1945. Their dense fire was effective against low-flying aircraft, but the 2 cm shell was becoming inadequate against ever sturdier fighter-bombers, which is why the Ostwind, with a 3.7 cm gun on the same hull, was developed. One example is preserved at CFB Borden in Canada.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Dört top 20’lik şarjörlerle ateş eder; 80 mermide bir, şarjörler değişirken yaklaşık 3 saniye susar. Kule her yöne döner ve namlular her yönde yataydan 4° aşağıya iner.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The four guns fire from 20-round magazines; every 80 rounds they fall silent for about 3 seconds while the magazines are changed. The turret turns in every direction and the barrels depress 4° below the horizontal all round.',
      ),
    ],
  },
  {
    id: 'kugelblitz',
    name: t('Flakpanzer IV Kugelblitz', 'Flakpanzer IV Kugelblitz'),
    summary: t(
      'Panzer IV gövdesinde, iki 3 cm’lik topu bütünüyle kapalı ve toplarla birlikte yükselen küre biçimli bir tarette taşıyan Alman uçaksavar tankı: 1945’te yalnız birkaç örneği tamamlandı.',
      'A German anti-aircraft tank on the Panzer IV hull that carried two 3 cm guns in a fully enclosed ball-shaped turret elevating with the guns: only a few were completed in 1945.',
    ),
    lead: t(
      'Flakpanzer IV “Kugelblitz” (yıldırım topu), Panzer IV tankının gövdesine iki 3 cm’lik topu taşıyan küre biçimli bir taret oturtan Alman uçaksavar tankıdır. Wirbelwind ve Ostwind’in üstü açık kulelerinin tersine taret bütünüyle kapalıydı ve mürettebatı yukarıdan gelen ateşe ve parçalara karşı da korurdu. Tasarım, Panzer Birlikleri Müfettişliğinden Oberleutnant Josef von Glatter-Götz’ündür. Seri üretim başlayamadı; 1945’in başında iki ile beş arasında örnek tamamlandı (kaynaklar ayrışır).',
      'The Flakpanzer IV “Kugelblitz” (ball lightning) is a German anti-aircraft tank that sets a ball-shaped turret with two 3 cm guns on the hull of the Panzer IV tank. Unlike the open turrets of the Wirbelwind and the Ostwind, the turret was fully enclosed and also protected the crew from fire and splinters from above. The design was by Oberleutnant Josef von Glatter-Götz of the Inspectorate of Panzer Troops. Series production never began; between two and five examples were completed in early 1945 (sources differ).',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.maker, v: t('Josef von Glatter-Götz (tasarım); Daimler-Benz ve Stahlindustrie (gövdeler); Rheinmetall-Borsig (toplar)', 'Josef von Glatter-Götz (design); Daimler-Benz and Stahlindustrie (hulls); Rheinmetall-Borsig (guns)') },
      { k: KV.service, v: t('1945 (deneme örnekleri)', '1945 (prototypes)') },
      { k: KV.gun, v: t('2 × 3 cm Flak 103/38 (MK 103 uçak topundan), kapalı küre tarette', '2 × 3 cm Flak 103/38 (from the MK 103 aircraft cannon) in an enclosed ball turret') },
      { k: KV.round, v: t('30 × 184 mm B', '30 × 184 mm B') },
      { k: KV.shell, v: t('330 g patlayıcılı mayın mermisi (Minengeschoss)', '330 g high-explosive mine shell (Minengeschoss)') },
      { k: KV.mv, v: t('Yaklaşık 860 m/sn', 'About 860 m/s') },
      { k: KV.rate, v: t('Namlu başına dakikada yaklaşık 400–450 (seri)', 'About 400–450 rounds per minute per barrel (cyclic)') },
      { k: KV.ammo, v: t('1.200 mermi (kayışla)', '1,200 rounds (belt-fed)') },
      { k: KV.engine, v: PZ4_ENGINE },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('2–5 (1945)', '2–5 (1945)') },
    ],
    sections: [
      {
        h: t('Yükselen bir küre', 'A ball that elevates'),
        p: [
          t(
            'Toplar, nişancılarıyla birlikte zırhlı bir kürenin içindeydi; küre yanlarından taşınır ve toplarla birlikte −7° ile +80° arasında yükselirdi. Kürenin çevresinde, gövdenin tavanına oturan ve taretle birlikte dönen 30 mm’lik, kesik koni biçiminde bir yaka vardı; namlu kovanları yakanın önündeki iki oyuktan çıkardı. Taret, Tiger’ın 1.900 mm’lik taret yatağında hidrolik olarak dönerdi. Komutan ve iki nişancı tarette, sürücü ve telsizci gövdede otururdu.',
            'The guns sat with their gunners inside an armoured ball, which was carried at its sides and elevated with the guns from −7° to +80°. Around the ball, a 30 mm collar shaped like a truncated cone sat on the hull roof and turned with the turret; the gun sleeves came out through two slots in its front. The turret traversed hydraulically on the 1,900 mm turret ring of the Tiger. The commander and the two gunners sat in the turret, the driver and the radio operator in the hull.',
          ),
        ],
      },
      {
        h: t('İki uçak topu', 'Two aircraft cannon'),
        p: [
          t(
            'Silah, uçaklar için geliştirilmiş 3 cm’lik MK 103 topunun ikiz uçaksavar biçimiydi (3 cm Flak 103/38). Toplar kayışla beslenir, namlu başına dakikada yaklaşık 400–450 mermi atardı; araç 1.200 mermi taşırdı. Asıl mermisi, ince cidarlı gövdesinde büyük bir patlayıcı dolgu taşıyan 330 g’lık mayın mermisiydi (Minengeschoss).',
            'The weapon was a twin anti-aircraft version of the 3 cm MK 103 gun developed for aircraft (3 cm Flak 103/38). The guns were belt-fed and fired about 400–450 rounds a minute per barrel; the vehicle carried 1,200 rounds. The main round was the 330 g mine shell (Minengeschoss), which carried a large explosive filling in a thin-walled body.',
          ),
        ],
      },
      {
        h: t('Yalnız birkaç örnek', 'Only a few examples'),
        p: [
          t(
            'Tahta maketi Temmuz 1944’te fotoğraflandı; Ekim 1944’te Kummersdorf’ta gösterildi. Seri üretimin Mart 1945’te ayda 30 araçla başlaması planlanmıştı, ama bu gerçekleşmedi; 1945’in ilk aylarında tamamlanan birkaç araç Ohrdruf’taki uçaksavar tankı eğitim taburuna verildi. Biri Nisan 1945’in başında yok edildi. Tam bir taret ABD birliklerinin eline geçti ve bugün Almanya’da korunmaktadır.',
            'Its wooden mock-up was photographed in July 1944, and it was presented at Kummersdorf in October 1944. Series production was planned to start in March 1945 at 30 vehicles a month, but it never happened; the few vehicles completed in the first months of 1945 were issued to the anti-aircraft tank training battalion at Ohrdruf. One was destroyed at the beginning of April 1945. A complete turret was captured by US troops and is preserved in Germany today.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top kayışla beslenir; 80 mermide bir, kayış yenilenirken 5 saniye susar. Kapalı kule Wirbelwind’inkinden yavaş döner (saniyede 25°). Namlular önde ve yanlarda yataydan 7° aşağıya iner; ön köşelerde kapaklar ve far, arkada motor güvertesi yüzünden ancak 4,5–6°.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns are belt-fed; every 80 rounds they fall silent for 5 seconds while the belt is renewed. The enclosed turret turns more slowly than the Wirbelwind’s (25° a second). The barrels depress 7° below the horizontal ahead and to the sides, but only 4.5–6° over the front corners, where the hatches and the headlight are in the way, and over the engine deck at the rear.',
      ),
    ],
  },
  {
    id: 'sdkfz62',
    name: t('Sd.Kfz. 6/2', 'Sd.Kfz. 6/2'),
    summary: t(
      'Büssing-NAG’ın 5 tonluk yarı paletli çekicisinin platformunda 3,7 cm Flak 36: 1939–1941 arasında, çoğu Luftwaffe’nin hafif uçaksavar birlikleri için yapılan zırhsız kendinden yürüyen top.',
      'A 3.7 cm Flak 36 on the platform of Büssing-NAG’s 5-tonne half-track prime mover: an unarmoured self-propelled gun built from 1939 to 1941, mostly for the Luftwaffe’s light anti-aircraft units.',
    ),
    lead: t(
      'Sd.Kfz. 6/2, 5 tonluk orta çekici Sd.Kfz. 6’nın (Büssing-NAG BN 9) şasisine kurulan uçaksavar biçimidir. Kabinin arkasındaki düz platformda, kendi zemin ayağı olmadan cıvatalanmış bir 3,7 cm Flak 36 durur; platformun iki yanındaki tel kafesli kapaklar atışta dışa yatırılır ve mürettebata yürüme yolu olur. Üst yapıyı Ammendorf’taki Gottfried Lindner AG yaptı; Temmuz 1939 ile Aralık 1941 arasında yaklaşık 200 araç çıktı.',
      'The Sd.Kfz. 6/2 is the anti-aircraft version of the Sd.Kfz. 6 5-tonne medium prime mover (Büssing-NAG BN 9). A 3.7 cm Flak 36, bolted down without its own ground mounting, stands on a flat platform behind the cab; the wire-mesh boards along both sides of the platform fold down in action and become a walkway for the crew. Gottfried Lindner AG of Ammendorf built the superstructure; about 200 vehicles were completed between July 1939 and December 1941.',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.maker, v: t('Büssing-NAG (şasi), Gottfried Lindner AG (üst yapı)', 'Büssing-NAG (chassis), Gottfried Lindner AG (superstructure)') },
      { k: KV.service, v: t('1939', '1939') },
      { k: KV.gun, v: t('3,7 cm Flak 36, zemin ayağı olmadan platforma cıvatalı', '3.7 cm Flak 36, bolted to the platform without its ground mounting') },
      { k: KV.round, v: t('37 × 263 mm B', '37 × 263 mm B') },
      { k: KV.shell, v: t('0,64 kg tahrip-izli', '0.64 kg high-explosive tracer') },
      { k: KV.mv, v: t('820 m/sn', '820 m/s') },
      { k: KV.rate, v: t('Dakikada 160 (seri), 80 (pratik)', '160 rounds per minute (cyclic), 80 (practical)') },
      { k: KV.ammo, v: t('6 mermilik taraklar', 'Six-round clips') },
      { k: KV.engine, v: t('Maybach HL 54 TUKRM, 6 silindirli benzinli (115 PS)', 'Maybach HL 54 TUKRM six-cylinder petrol engine (115 PS)') },
      { k: KV.sight, v: t('Flakvisier 36 (rota ve hız nişangâhı); radar yok', 'Flakvisier 36 course-and-speed sight; no radar') },
      { k: KV.crew, v: t('7', '7') },
      { k: KV.built, v: t('Yaklaşık 200 (1939–1941)', 'About 200 (1939–1941)') },
    ],
    sections: [
      {
        h: t('Çekiciden uçaksavara', 'From prime mover to anti-aircraft gun'),
        p: [
          t(
            'Sd.Kfz. 6, ağır sahra toplarını ve köprü malzemesini çeken 5 tonluk bir yarı paletliydi: önde lastik tekerli yönlendirme aksı, arkada iç içe geçmiş tekerlekli paletler ve 115 PS’lik Maybach HL 54 motoru. 6/2’de kabinin arkasındaki çekici gövdesinin yerinde alçak, düz bir platform vardır. Mürettebat platformun önündeki iki sırada oturur; ön cam kaputun üstüne yatırılabilir, branda arka arkalığın üstüne katlanır. Aracın zırhı yoktur.',
            'The Sd.Kfz. 6 was a 5-tonne half-track that towed heavy field guns and bridging equipment: a steering axle with rubber tyres at the front, tracks with interleaved road wheels behind, and a 115 PS Maybach HL 54 engine. On the 6/2 the tractor body behind the cab gives way to a low, flat platform. The crew sit on two benches at its front; the windscreen folds flat onto the bonnet and the canvas top folds onto the rear backrest. The vehicle has no armour.',
          ),
        ],
      },
      {
        h: t('Platformdaki top', 'The gun on the platform'),
        p: [
          t(
            'Flak 36, üç kolu platforma cıvatalı bir ayakta tam tur döner ve −8° ile +85° arasında yükselir. Nişancı sağda oturur, topu iki paralel el çarkıyla çevirip yükseltir ve ayak pedalıyla ateşler; dolduran altı mermilik tarakları soldan besler. Nişangâh, sağ arkadaki kolda duran Flakvisier 36’dır: hedefin rotasını ve hızını hesaba katar. 0,64 kg’lık tahrip mermisi namludan 820 m/sn ile çıkar; top uçaklara en çok 4.800 m’ye, etkili olarak 2.000 m’ye dek ateş eder.',
            'The Flak 36 traverses through a full circle on a three-armed base bolted to the platform and elevates from −8° to +85°. The layer sits on the right, traverses and elevates the gun with two parallel handwheels and fires it with a foot pedal; the loader feeds six-round clips from the left. The sight, a Flakvisier 36 on the arm at the right rear, allows for the target’s course and speed. The 0.64 kg high-explosive shell leaves the muzzle at 820 m/s; the gun engages aircraft up to 4,800 m, effectively up to 2,000 m.',
          ),
        ],
      },
      {
        h: t('Kalkan ve kapaklar', 'Shield and boards'),
        p: [
          t(
            'İlk araçlarda kalkan yoktu. 1941’den başlayan fotoğraflarda topun dönen kısmında iki parçalı bir kalkan görülür; kimi araçlar kalkansız kaldı. İlk 63 aracın yan kapaklarında altıgen, sonrakilerde kare tel örgü vardı. Araçların çoğu Luftwaffe’nin hafif uçaksavar taburlarına verildi ve 1941–1942’de Balkanlar’da ve Rusya’da kullanıldı.',
            'The first vehicles had no shield. Photographs from 1941 onwards show a two-part shield on the traversing part of the gun, though some vehicles went without. The side boards of the first 63 vehicles had hexagonal wire mesh, those of the later ones square mesh. Most vehicles went to the Luftwaffe’s light anti-aircraft battalions and served in the Balkans and Russia in 1941–1942.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Top altı mermilik taraklarla beslenir; her taraktan sonra dolduran yenisini sürerken kısa bir ara olur. Top her yöne döner ve namlu her yönde yataydan 8° aşağıya iner. Zırhı olmadığı için hasar alan bataryada ilk susan silahlardandır.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The gun is fed with six-round clips, with a short pause after each clip while the loader drops in the next. It traverses in every direction and the barrel depresses 8° below the horizontal all round. Having no armour, it is among the first weapons to fall silent when its battery is hit.',
      ),
    ],
  },
];
