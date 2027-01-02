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
  missile: t('Füze', 'Missile'),
  seeker: t('Güdüm', 'Guidance'),
  warhead: t('Savaş başlığı', 'Warhead'),
  zone: t('Atış bölgesi', 'Engagement zone'),
  launcher: t('Rampa', 'Launcher'),
};

// M3 yarı paletlileri (M13, M16): TM 9-710 (23 Şubat 1944; ölçü tablosu, §3i–k, §183, §185), AFV Database (M13, M16, M3), İngilizce
// Vikipedi (M13 ve M16 MGMC, M45 Quadmount; yalnız ondan gelen bilgi az ve yaygın olan). Ayrıntılı kaynak listesi modelcinin veri dosyalarında.
const M3_HULL = t(
  'Gövde M3 yarı paletlisininkidir: önde iki tekerlek, arkada kauçuk bantlı palet; yolda 72 km/sa’e çıkar. Zırhı ince çelik levhadır: yanlar ve arka 6,35 mm, ön camın kapağı 12,7 mm; tüfek mermisine ve küçük parçalara karşı korur.',
  'The hull is the M3 half-track’s: two wheels at the front and a rubber band track at the rear; it reaches 72 km/h on roads. Its armour is thin steel plate, 6.35 mm on the sides and rear and 12.7 mm on the windscreen cover, enough against rifle bullets and small splinters.',
);
export const M3_ENGINE = t('White 160AX, 6 silindirli benzinli (128–147 bg)', 'White 160AX six-cylinder petrol engine (128–147 hp)');
export const M50_ROUND = t('12,7 × 99 mm (.50 BMG)', '12.7 × 99 mm (.50 BMG)');
export const M50_MV = t('Yaklaşık 860–890 m/sn', 'About 860–890 m/s');
// İkiz Bofors araçları (M19A1, M42A1): FM 44-62, TM 9-729, afvdatabase (TM 9-757/761/761A/7218 özetleri), inetres, ABD donanmasının 40 mm verisi.
export const BOFORS_SHELL = t('Yaklaşık 0,9 kg izli, kendini imha eden', 'About 0.9 kg tracer, self-destroying');
export const BOFORS_MV = t('Yaklaşık 880 m/sn', 'About 880 m/s');
export const BOFORS_RATE = t('Namlu başına dakikada 120, ikisinde 240 (seri)', '120 rounds per minute per barrel, 240 from both (cyclic)');
export const MAXSON_SIGHT = t('Yansıtmalı nişangâh (Mk 9 ya da M18); radar ve hesaplayıcı yok', 'Reflector sight (Mk 9 or M18); no radar or predictor');

// Panzer IV uçaksavarları (Wirbelwind, Kugelblitz): historyofwar.org (J. Rickard), tankarchives.com (P. Samsonov), tank-afv.com,
// panzerworld.com, achtungpanzer.com, armedconflicts.com (valka.cz); Flakvierling 38 için TM E9-228 ve MIS Special Series No. 10.
const PZ4_ENGINE = t('Maybach HL 120 TRM, V12 benzinli (300 PS)', 'Maybach HL 120 TRM V12 petrol engine (300 PS)');

// Sovyet araçları (ZSU-57-2, ZSU-23-4M2, BTR-ZD): Rusça Vikipedi (Şirokorad, Tihonov ve teknik betimlemelere dayanarak), Kubinka Tank
// Müzesi levhası, pvo.guns.ru (ZU-23-2), Military Balance 2024; yalnız İngilizce Vikipedi'den gelen sayılar yazılmadı ya da yumuşatıldı.
const SOV_23_ROUND = t('23 × 152 mm B', '23 × 152 mm B');
const SOV_23_SHELL = t('23 mm parçalı-tahrip-yakıcı ve zırh delici-yakıcı, izli', '23 mm high-explosive incendiary and armour-piercing incendiary, tracer');
// BTR-152 ve KPV: Rusça Vikipedi (БТР-152, KPV, 14,5 × 114 mm), Kochnev ("Avtomobili Sovetskoy Armii 1946–1991"), weaponsystems.net (BTR-152A),
// "Bronetankovaya tekhnika. Fotoal'bom, chast' 2" (ZPTU-4). Ayrıntılı kaynak listesi modelcinin veri dosyalarında.
const KPV_ROUND = t('14,5 × 114 mm', '14.5 × 114 mm');
const KPV_SHELL = t('64 g zırh delici-yakıcı (B-32)', '64 g armour-piercing incendiary (B-32)');
const KPV_MV = t('Yaklaşık 1.000 m/sn', 'About 1,000 m/s');
const BTR152_ENGINE = t('ZiS-123, 6 silindirli benzinli (110 bg)', 'ZiS-123 six-cylinder petrol engine (110 hp)');
const BTR152_MAKER = t('Stalin adlı Moskova fabrikası (ZiS)', 'Stalin Plant (ZiS), Moscow');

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
            'Araç savaşta çatışmaya yetişmedi; ilk kez 1950’de Kore’de kullanıldı. Düşman uçağı az olduğu için çoğunlukla piyadeyi destekledi; 40 mm’lik topları kalabalık piyade saldırılarına karşı çok etkili oldu. ABD ordusundaki yerini 1950’lerde M41 tankının parçalarıyla kurulan M42 aldı; Hollanda 1951’de, Japonya 1950’lerin başında M19 aldı.',
            'The vehicle arrived too late for combat in the war and was first used in Korea in 1950. With few enemy aircraft about, it mostly supported the infantry, and its 40 mm guns proved very effective against massed infantry attacks. In the US Army it was replaced in the 1950s by the M42, built from M41 tank parts; the Netherlands received M19s in 1951 and Japan in the early 1950s.',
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
  // M163 VADS: afvdatabase (TM özeti), İngilizce Vikipedi (M163 VADS, M113), FAS; ayrıntılı kaynak listesi modelcinin veri dosyasında.
  {
    id: 'm163',
    name: t('M163 VADS', 'M163 VADS'),
    summary: t(
      'M113 zırhlı personel taşıyıcısının yüzer M741 sürümüne kurulan ABD uçaksavarı: üstü açık kulesinde altı namlulu 20 mm Vulcan topu ve küçük bir menzil radarı taşır; 1969’da kabul edildi, ABD ordusunda 1994’e dek kaldı.',
      'A US anti-aircraft vehicle built on the M741, an amphibious version of the M113 armoured personnel carrier, with a six-barrelled 20 mm Vulcan gun and a small ranging radar in an open-topped turret; accepted in 1969, it stayed in US Army service until 1994.',
    ),
    lead: t(
      'M163, Vulcan Hava Savunma Sistemi’nin (VADS) kendinden yürüyen sürümüdür; aynı topun çekili sürümü M167’dir. ABD ordusu onu 1960’larda alçak irtifa savunması için geliştirdi. Silah ve kule General Electric’in işidir; taşıyıcı M741, M113A1’in yanlarına yüzdürme kutuları ve önüne büyük bir denge kanadı eklenmiş biçimidir. İlk araçlar 1968–1969’da teslim edildi, yaklaşık 650 araç yapıldı. Mürettebat dört kişidir.',
      'The M163 is the self-propelled version of the Vulcan Air Defense System (VADS); the towed version of the same gun is the M167. The US Army developed it in the 1960s for low-altitude defence. The gun and turret are General Electric’s work; the M741 carrier is an M113A1 with flotation pods on its sides and a large trim vane at the front. The first vehicles were delivered in 1968–1969, and about 650 were built. The crew is four.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('General Electric (silah ve kule)', 'General Electric (gun and turret)') },
      { k: KV.service, v: t('1969; ABD ordusunda 1994’e dek', '1969; in US Army service until 1994') },
      { k: KV.chassis, v: t('M741 (yüzdürme kutulu M113A1)', 'M741 (M113A1 with flotation pods)') },
      { k: KV.gun, v: t('20 mm M168 Vulcan, altı namlulu, M157 kulesinde', 'Six-barrelled 20 mm M168 Vulcan in an M157 turret') },
      { k: KV.round, v: t('20 × 102 mm', '20 × 102 mm') },
      { k: KV.shell, v: t('M246, 102 g, izli', 'M246, 102 g, tracer') },
      { k: KV.mv, v: t('Yaklaşık 1.030 m/sn', 'About 1,030 m/s') },
      { k: KV.rate, v: t('Dakikada 3.000 ya da 1.000 (iki kademe)', '3,000 or 1,000 rounds per minute (two settings)') },
      { k: KV.ammo, v: t('2.000–2.100 mermi (kaynaklar ayrışıyor)', '2,000–2,100 rounds (sources differ)') },
      { k: KV.engine, v: t('Detroit Diesel 6V53, V6 dizel (212 bg)', 'Detroit Diesel 6V53 V6 diesel (212 hp)') },
      { k: KV.sight, v: t('AN/VPS-2 menzil radarı (yalnız uzaklık) ve M61 hesaplayıcı nişangâh', 'AN/VPS-2 range-only radar and M61 lead-computing sight') },
      { k: KV.crew, v: t('4', '4') },
      { k: KV.built, v: t('Yaklaşık 650', 'About 650') },
    ],
    sections: [
      {
        h: t('Yüzen bir M113', 'A floating M113'),
        p: [
          t(
            'Taşıyıcı M741, M113A1’in alüminyum gövdesini, dizel motorunu ve yürüyüş takımını kullanır: yanda beş yol tekeri, önde çeker dişli, arkada gergi tekeri. Yanlardaki yüzdürme kutuları kulenin ağırlığına karşın aracı suda tutar; araç paletleriyle saatte yaklaşık 6 km yüzer, önündeki denge kanadı burnun suya gömülmesini önler. Atışta süspansiyon kilitlenir ve gövde sarsılmaz. Zırh alüminyum levhadır (önde 38 mm); tüfek mermisine ve küçük parçalara karşı korur.',
            'The M741 carrier uses the M113A1’s aluminium hull, diesel engine and running gear: five road wheels a side, the drive sprocket at the front and the idler at the rear. The flotation pods on the sides keep it afloat despite the turret’s weight; it swims at about 6 km/h with its tracks, and the trim vane at the front keeps the nose from ploughing under. For firing the suspension is locked so the hull stays steady. The armour is aluminium plate (38 mm at the front), enough against rifle bullets and small splinters.',
          ),
        ],
      },
      {
        h: t('Uçak topundan uçaksavara', 'From aircraft gun to anti-aircraft gun'),
        p: [
          t(
            'M168, avcı uçaklarındaki M61 Vulcan’ın yere uyarlanmış sürümüdür. Altı namlusu döner; topun iki atış hızı vardır: dakikada 1.000 ve 3.000 mermi. Kulenin sağındaki küçük AN/VPS-2 radarı yalnız hedefin uzaklığını ölçer; hedefi nişancı gözüyle izler ve M61 hesaplayıcı nişangâhı kullanır.',
            'The M168 is a ground version of the M61 Vulcan carried by fighter aircraft. Its six barrels rotate, and the gun has two rates of fire: 1,000 and 3,000 rounds a minute. The small AN/VPS-2 radar on the right of the turret measures only the target’s range; the gunner follows the target by eye with the M61 computing sight.',
          ),
        ],
      },
      {
        h: t('Sonraki yıllar', 'Later years'),
        p: [
          t(
            '1980’lerde nişan düzeni yenilendi (PIVADS). Yerine düşünülen M247 Sergeant York 1985’te iptal edilince M163 hizmette kaldı; ABD ordusu onu 1994’te bıraktı. Araç başka ülkelerin ordularında da kullanıldı.',
            'In the 1980s its fire control was improved (PIVADS). When the M247 Sergeant York meant to replace it was cancelled in 1985, the M163 stayed in service; the US Army retired it in 1994. It also served in the armies of other countries.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Kendi radarı olduğu için hedefi gözle görmesi gerekmez ve nişanı radarsız hafif toplarınkinden daha az şaşar. Kule her yöne döner; namlular her yönde yataydan 5° aşağıya iner, yalnız tam önde yürüyüş kilidinin dikmesi yüzünden yataydan 0,5–2° yukarıda kalır.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. With its own radar it needs no sight of its target, and its aim wanders less than that of light guns without radar. The turret turns in every direction and the barrels depress 5° below the horizontal all round, except straight ahead, where the travel lock’s upright keeps them 0.5–2° above it.',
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
  {
    id: 'zsu57',
    name: t('ZSU-57-2', 'ZSU-57-2'),
    summary: t(
      'T-54’ten türetilen şasi üstünde, üstü açık büyük taretinde iki 57 mm’lik S-68 topu taşıyan Sovyet kundağı motorlu uçaksavarı: 1955’te kabul edildi.',
      'A Soviet self-propelled anti-aircraft gun with two 57 mm S-68 guns in a large open-topped turret on a chassis derived from the T-54: adopted in 1955.',
    ),
    lead: t(
      'ZSU-57-2 (fabrika adı Obyekt 500), Omsk’taki 174 numaralı fabrikanın tasarım bürosunda I. S. Buşnev’in yönetiminde T-54 tankından türetilen kundağı motorlu uçaksavardır. Şubat 1955’te kabul edildi ve 1960’a dek Omsk’ta üretildi; Kubinka Tank Müzesi’ndeki levhaya göre 857 adet yapıldı. Üstü açık taretinde, S-60 topunun otomatiğini kullanan iki 57 mm’lik S-68 topu vardır; mürettebat altı kişidir. Radarı olmadığı için yalnız gündüz ve iyi görüşte etkiliydi; 1960’ların ortasından sonra Sovyet ordusunda yerini radarlı ZSU-23-4 Şilka aldı.',
      'The ZSU-57-2 (factory name Object 500) is a self-propelled anti-aircraft gun derived from the T-54 tank by the design bureau of Plant No. 174 in Omsk under I. S. Bushnev. It was adopted in February 1955 and built in Omsk until 1960; according to the plaque at the Kubinka Tank Museum, 857 were made. Its open-topped turret holds two 57 mm S-68 guns that use the automatic mechanism of the S-60 gun, and its crew is six. Having no radar, it was effective only by day and in good visibility; from the mid-1960s the Soviet army replaced it with the radar-equipped ZSU-23-4 Shilka.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('174 numaralı fabrikanın tasarım bürosu, Omsk (baş tasarımcı I. S. Buşnev); toplar: NII-58', 'Design bureau of Plant No. 174, Omsk (chief designer I. S. Bushnev); guns: NII-58') },
      { k: KV.service, v: t('14 Şubat 1955’te kabul edildi', 'Adopted on 14 February 1955') },
      { k: KV.gun, v: t('2 × 57 mm S-68 (S-60’ın otomatiğiyle), üstü açık tarette', '2 × 57 mm S-68 (with the S-60’s automatic mechanism) in an open-topped turret') },
      { k: KV.shell, v: t('Yaklaşık 2,8 kg parçalı-izli, kendini imha eden', 'About 2.8 kg fragmentation-tracer, self-destroying') },
      { k: KV.mv, v: t('Yaklaşık 1.000 m/sn', 'About 1,000 m/s') },
      { k: KV.rate, v: t('İki namluda dakikada 200–240 (seri)', '200–240 rounds per minute from both barrels (cyclic)') },
      { k: KV.ammo, v: t('300 mermi (4’lük taraklar)', '300 rounds (4-round clips)') },
      { k: KV.engine, v: t('V-54, V12 dizel (520 bg)', 'V-54 V12 diesel engine (520 hp)') },
      { k: KV.sight, v: t('Önlemeyi hesaplayan otomatik uçaksavar nişangâhı (5,5 km’ye dek); radar yok', 'Automatic lead-computing anti-aircraft sight (to 5.5 km); no radar') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.built, v: t('857 (Omsk, 1955–1960)', '857 (Omsk, 1955–1960)') },
    ],
    sections: [
      {
        h: t('T-54’ün gövdesinde', 'On a T-54 hull'),
        p: [
          t(
            'Gövde T-54’ün hafifletilmiş bir biçimidir: yanda beş yerine dört yürüyüş tekeri vardır ve zırh 8–15 mm’ye inmiştir; bu kalınlık tüfek mermisine ve küçük parçalara karşı korur. 520 beygirlik V-54 dizel motoru 28 tonluk aracı yolda 50 km/sa’e çıkarır. Taret ince levhalardan kaynaklı, üstü açık büyük bir kutudur; arka duvarı topları değiştirmek için sökülebilir.',
            'The hull is a lightened form of the T-54’s: it has four road wheels a side instead of five, and its armour is reduced to 8–15 mm, enough against rifle bullets and small splinters. The 520 hp V-54 diesel takes the 28-tonne vehicle to 50 km/h on roads. The turret is a large open-topped box welded from thin plates; its rear wall can be removed to change the guns.',
          ),
        ],
      },
      {
        h: t('İki 57 mm, elle dolum', 'Two 57 mm guns, loaded by hand'),
        p: [
          t(
            'İki S-68 topu, S-60’ın otomatiğinin ayna simetrik iki biçimidir ve iki namludan dakikada 200–240 mermi atar. İki dolduran mermileri 4’lük taraklarla elle sürer; boş kovanlar ve taraklar taretin arkasındaki bir ağızdan, taşıyıcıyla dışarıdaki tel sepete düşer. Araç 300 mermi taşır; bu, iki-üç dakikalık sürekli ateşe yeter.',
            'The two S-68 guns are mirror-image forms of the S-60’s automatic mechanism and fire 200–240 rounds a minute from both barrels. Two loaders feed the rounds by hand in 4-round clips; spent cases and empty clips leave through a port in the turret rear and drop by conveyor into an outside wire basket. The vehicle carries 300 rounds, enough for two to three minutes of continuous fire.',
          ),
          t(
            'Nişancı, hedefin hızına ve dalış açısına göre önleme açısını kendisi hesaplayan otomatik bir nişangâhla nişan alır; nişangâh 5,5 km eğik menzile dek çalışır. Radar ve hesaplayıcı olmadığı için gece ve bulutlu havada etkisi azdı.',
            'The gunner aims with an automatic sight that works out the lead from the target’s speed and dive angle; it works out to 5.5 km slant range. With no radar or director, the vehicle was of little use at night or in cloud.',
          ),
        ],
      },
      {
        h: t('Kullananlar', 'Users'),
        p: [
          t(
            'Sovyet ordusunda tank alaylarının uçaksavar bataryalarına dörder araç olarak verildi. Doğu Almanya, Polonya, Macaristan, Romanya, Bulgaristan, Finlandiya, Yugoslavya, Mısır, Suriye, Irak, İran ve Kuzey Vietnam da kullandı; çatışmalarda çoğu kez yer hedeflerine karşı da ateş etti.',
            'In the Soviet army it was issued in fours to the anti-aircraft batteries of tank regiments. East Germany, Poland, Hungary, Romania, Bulgaria, Finland, Yugoslavia, Egypt, Syria, Iraq, Iran and North Vietnam also used it, and in combat it often fired at ground targets as well.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top 4’lük taraklarla beslenir; sekiz mermide bir, dolduranlar yeni tarakları sürerken kısa bir ara olur. Taret her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Radarı olmadığı için hedefi ancak görüşte bulur.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns are fed with 4-round clips, with a short pause every eight rounds while the loaders drop in fresh clips. The turret turns in every direction and the barrels depress 5° below the horizontal all round. Having no radar, it finds targets only by sight.',
      ),
    ],
  },
  {
    id: 'zsu234',
    name: t('ZSU-23-4M2 Şilka', 'ZSU-23-4M2 Shilka'),
    summary: t(
      'Döner taretinde dört 23 mm’lik 2A7 topu taşıyan Sovyet kundağı motorlu uçaksavarı; M2, Afganistan’daki dağ savaşı için radarı sökülüp mermisi artırılan biçimdir.',
      'A Soviet self-propelled anti-aircraft gun with four 23 mm 2A7 guns in a rotating turret; the M2 is the version adapted for mountain warfare in Afghanistan, with its radar removed and more ammunition.',
    ),
    lead: t(
      'ZSU-23-4 Şilka, Mıtişçi’deki OKB-40’ta N. A. Astrov’un yönetiminde geliştirildi ve 5 Eylül 1962’de kabul edildi; adını Şilka ırmağından alır. 1964–1982 arasında yaklaşık 6.500 adet yapıldı. Hafif zırhlı GM-575 şasisi üstündeki kapalı taretinde dört 23 mm’lik sıvı soğutmalı 2A7 topu, RPK-2 Tobol radarı ve nişan hesaplayıcısı vardı; dört namludan dakikada en az 3.400 mermi atıyordu. M2 biçimi Afganistan’daki savaş sırasında dağlık arazide kullanılmak üzere değiştirildi: radar ve hesaplayıcı söküldü, yerlerine fazladan mermi kondu, zırh güçlendirildi ve gece yer hedeflerine ateş için gece görüş aygıtı eklendi.',
      'The ZSU-23-4 Shilka was developed at OKB-40 in Mytishchi under N. A. Astrov and adopted on 5 September 1962; it is named after the Shilka river. About 6,500 were built between 1964 and 1982. Its enclosed turret on the lightly armoured GM-575 chassis held four liquid-cooled 23 mm 2A7 guns, an RPK-2 Tobol radar and a fire-control computer, and the four barrels fired at least 3,400 rounds a minute. The M2 version was modified during the war in Afghanistan for use in mountain terrain: the radar and computer were removed and extra ammunition took their place, the armour was reinforced, and night-vision equipment was added for firing at ground targets at night.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('OKB-40, Mıtişçi (baş tasarımcı N. A. Astrov); toplar: TsKB-14, Tula (N. M. Afanasyev)', 'OKB-40, Mytishchi (chief designer N. A. Astrov); guns: TsKB-14, Tula (N. M. Afanasyev)') },
      { k: KV.service, v: t('5 Eylül 1962’de kabul edildi (temel araç)', 'Adopted on 5 September 1962 (base vehicle)') },
      { k: KV.gun, v: t('4 × 23 mm 2A7, AZP-23 “Amur” dörtlü düzeninde, kapalı tarette', '4 × 23 mm 2A7 in the AZP-23 “Amur” quad mount, in an enclosed turret') },
      { k: KV.round, v: SOV_23_ROUND },
      { k: KV.shell, v: SOV_23_SHELL },
      { k: KV.mv, v: t('Yaklaşık 950–980 m/sn', 'About 950–980 m/s') },
      { k: KV.rate, v: t('Dört namluda dakikada en az 3.400', 'At least 3,400 rounds per minute from four barrels') },
      { k: KV.ammo, v: t('Bantla 2.000 mermi (M2’de 3.000–4.000)', '2,000 rounds in belts (3,000–4,000 in the M2)') },
      { k: KV.engine, v: t('V-6R, 6 silindirli dizel (280 bg); ayrıca gaz türbinli jeneratör', 'V-6R six-cylinder diesel (280 hp), plus a gas-turbine generator') },
      { k: KV.sight, v: t('M2: optik nişangâh ve gece görüş aygıtı; radar ve hesaplayıcı söküldü', 'M2: optical sight and night-vision equipment; radar and computer removed') },
      { k: KV.crew, v: t('4', '4') },
      { k: KV.built, v: t('Yaklaşık 6.500 Şilka (1964–1982)', 'About 6,500 Shilkas (1964–1982)') },
    ],
    sections: [
      {
        h: t('GM-575 şasisinde', 'On the GM-575 chassis'),
        p: [
          t(
            'Gövde 9–15 mm’lik çelik levhalardan kaynaklıdır; tüfek mermisine ve küçük parçalara karşı korur. Yanda altı yürüyüş tekeri burulma çubuklarına bağlıdır, zincir dişlisi arkadadır. 280 beygirlik V-6R dizel motoru aracı yolda 50 km/sa’e çıkarır; taretin aygıtlarını gaz türbinli bir jeneratör besler.',
            'The hull is welded from 9–15 mm steel plates, enough against rifle bullets and small splinters. Six road wheels a side are carried on torsion bars, and the drive sprocket is at the rear. The 280 hp V-6R diesel takes the vehicle to 50 km/h on roads, and a gas-turbine generator powers the turret’s equipment.',
          ),
        ],
      },
      {
        h: t('Dört top', 'Four guns'),
        p: [
          t(
            'Dört 2A7 topu birlikte, çift çift ya da tek tek ateş edebilir. Hızlı uçaklara namlu başına 3–5 mermilik, helikopterlere 5–10 mermilik kısa seriler atılır; seriler arasında 2–3 saniye ara verilir. Bantlarda üç parçalı-tahrip mermisine bir zırh delici mermi düşer; temel araç 2.000 mermi taşır.',
            'The four 2A7 guns can fire together, in pairs or singly. Fast aircraft are engaged with short bursts of 3–5 rounds per barrel and helicopters with 5–10, with 2–3 seconds between bursts. The belts hold one armour-piercing round for every three high-explosive rounds, and the base vehicle carries 2,000 rounds.',
          ),
        ],
      },
      {
        h: t('M2: dağlar için', 'M2: for the mountains'),
        p: [
          t(
            'Afganistan’daki savaşta Şilka çoğu kez piyadeyi desteklemek için yer hedeflerine karşı kullanıldı; topları açıktaki askerlere ve kerpiç yapılara etkiliydi. M2’de radar ve hesaplayıcı söküldü, radarın yeri yuvarlak bir kapakla kapatıldı; boşalan yere fazladan mermi kondu, zırh güçlendirildi, gece ateşi için gece görüş aygıtı eklendi. Böylece araç uçaklara karşı yalnız optik nişangâhla ateş edebiliyordu.',
            'In the war in Afghanistan the Shilka was often used to support infantry against ground targets; its guns were effective against troops in the open and mud-brick buildings. In the M2 the radar and computer were removed and the radar’s place was closed with a round cover; extra ammunition took the freed space, the armour was reinforced, and night-vision equipment was added for night firing. Against aircraft the vehicle could then fire only with its optical sight.',
          ),
        ],
      },
      {
        h: t('Kullananlar', 'Users'),
        p: [
          t(
            'Sovyet ordusunda kara kuvvetlerinin alay hava savunmasında kullanıldı; yaklaşık 2.500’ü 23 ülkeye satıldı. Yerini sonradan top ve füzeli 2K22 Tunguska aldı, ama birçok orduda hâlâ kullanılıyor.',
            'In the Soviet army it served in regimental air defence of the ground forces, and about 2,500 were exported to 23 countries. It was later succeeded by the gun-and-missile 2K22 Tunguska, but many armies still use it.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Dört top kısa serilerle ateş eder; 200 mermide bir 4 saniye ara verir. Kapalı taret hızlı döner (saniyede 70°) ve namlular her yönde yataydan 4° aşağıya iner. Radarı söküldüğü için hedefi ancak görüşte bulur; bataryada atış radarı yoksa mermileri radarla nişan alan silahlarınkinden daha çok dağılır.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The four guns fire in short bursts, pausing for 4 seconds every 200 rounds. The enclosed turret turns fast (70° a second) and the barrels depress 4° below the horizontal all round. With its radar removed it finds targets only by sight, and unless the battery has a gun-laying radar its shells scatter more than those of radar-aimed weapons.',
      ),
    ],
  },
  {
    id: 'btrzd',
    name: t('BTR-ZD Skrejet', 'BTR-ZD Skrezhet'),
    summary: t(
      'Hava indirme birliklerinin BTR-D zırhlı taşıyıcısının tavanına kurulmuş, iki 23 mm’lik topu olan ZU-23-2: paraşütçülerle birlikte giden hafif uçaksavar.',
      'A ZU-23-2 twin 23 mm gun mounted on the roof of the airborne forces’ BTR-D armoured carrier: light anti-aircraft cover that travels with paratroopers.',
    ),
    lead: t(
      'BTR-D, Volgograd Traktör Fabrikası’nın BMD-1 hava indirme savaş aracından türettiği taretsiz zırhlı taşıyıcıdır: gövdesi bir teker çifti uzatıldı, alüminyum zırhlıdır, yüzer ve paraşütle atılabilir; 1974’ten yapıldı ve ihraç edilmedi. Düz tavanına ZU-23-2 kurulan araçlara BTR-ZD denir. Top kendi alt arabasıyla, tekerlekleri sökülüp üç krikosuyla tavandaki ayaklara oturtulur ve gergi çubuklarıyla gövdeye bağlanır. 1960’ta kabul edilen ZU-23-2’nin iki 2A14 topu dakikada 2.000 mermi atabilir; iki nişancı tepede açıkta oturur.',
      'The BTR-D is a turretless armoured carrier that the Volgograd Tractor Plant derived from the BMD-1 airborne fighting vehicle: its hull was lengthened by one pair of road wheels, it has aluminium armour, it floats and it can be dropped by parachute; it was built from 1974 and never exported. Vehicles with a ZU-23-2 on their flat roof are called BTR-ZD. The gun sits on its own lower carriage with the wheels removed, resting on its three jacks on pads on the roof and tied to the hull with tension rods. The ZU-23-2, adopted in 1960, has two 2A14 guns that can fire 2,000 rounds a minute; its two gunners sit in the open on top.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('Volgograd Traktör Fabrikası (BTR-D); top: TsKB-14, Tula', 'Volgograd Tractor Plant (BTR-D); gun: TsKB-14, Tula') },
      { k: KV.service, v: t('BTR-D 1974’ten; ZU-23-2 22 Mart 1960’ta kabul edildi', 'BTR-D from 1974; ZU-23-2 adopted on 22 March 1960') },
      { k: KV.gun, v: t('ZU-23-2 (2 × 23 mm 2A14), tavanda tekerleksiz', 'ZU-23-2 (2 × 23 mm 2A14), on the roof without its wheels') },
      { k: KV.round, v: SOV_23_ROUND },
      { k: KV.shell, v: SOV_23_SHELL },
      { k: KV.mv, v: t('980 m/sn', '980 m/s') },
      { k: KV.rate, v: t('İki namluda dakikada 2.000 (seri), 400 (pratik)', '2,000 rounds per minute from two barrels (cyclic), 400 (practical)') },
      { k: KV.ammo, v: t('50 mermilik kutularda bantla', 'Belts in 50-round boxes') },
      { k: KV.engine, v: t('5D20, V6 dizel (240 bg)', '5D20 V6 diesel engine (240 hp)') },
      { k: KV.sight, v: t('ZAP-23 uçaksavar nişangâhı ve yer hedefleri için T-3 dürbünü; radar yok', 'ZAP-23 anti-aircraft sight and a T-3 telescope for ground targets; no radar') },
      { k: KV.crew, v: t('Araçta 3 kişi; topu iki nişancı kullanır', '3 crew in the vehicle; two gunners work the gun') },
      { k: KV.built, v: t('Rusya’da 2024’te 150 (Military Balance)', '150 in Russian service in 2024 (Military Balance)') },
    ],
    sections: [
      {
        h: t('Paraşütçülerin taşıyıcısı', 'The paratroopers’ carrier'),
        p: [
          t(
            'BTR-D, BMD-1’in gövdesinin 483 mm uzatılmış ve taretsiz bırakılmış biçimidir; yanda altı yürüyüş tekeri ve ayarlanabilir hidropnömatik süspansiyonu vardır, yerden yüksekliği 100 ile 450 mm arasında değiştirilebilir. 240 beygirlik 5D20 dizel motoru 8 tonluk aracı yolda 60 km/sa’e çıkarır; suda iki su jetiyle yüzer. Zırhı ince alüminyumdur ve yalnız tüfek mermisine ve küçük parçalara karşı korur.',
            'The BTR-D is the BMD-1’s hull lengthened by 483 mm and left without a turret; it has six road wheels a side on adjustable hydropneumatic suspension, so its ground clearance can be set between 100 and 450 mm. The 240 hp 5D20 diesel takes the 8-tonne vehicle to 60 km/h on roads, and it swims with two water jets. Its thin aluminium armour stops only rifle bullets and small splinters.',
          ),
        ],
      },
      {
        h: t('Tavanda ZU-23-2', 'A ZU-23-2 on the roof'),
        p: [
          t(
            'ZU-23-2 tavana tekerlekleri sökülmüş olarak kurulur: alt arabanın üç krikosu tavandaki ayaklara oturur, gergi çubukları gövdedeki kulaklara bağlanır. İki nişancı topun arkasındaki oturaklarda açıkta oturur; soldaki nişancı ZAP-23 nişangâhıyla uçaklara, üstündeki T-3 dürbünüyle yer hedeflerine nişan alır. Her top 50 mermilik bir kutudan beslenir; dolu kutu 35,5 kg’dır ve birkaç saniyede değiştirilir.',
            'The ZU-23-2 is mounted on the roof with its wheels removed: the three jacks of the lower carriage rest on pads on the roof and tension rods tie it to lugs on the hull. The two gunners sit in the open on seats behind the guns; the left one aims at aircraft with the ZAP-23 sight and at ground targets with the T-3 telescope fitted on top of it. Each gun feeds from a 50-round box; a full box weighs 35.5 kg and is changed in a few seconds.',
          ),
        ],
      },
      {
        h: t('Kullananlar', 'Users'),
        p: [
          t(
            'BTR-ZD’ler Sovyet, sonra Rus hava indirme birliklerinde kullanıldı; uçaklara karşı olduğu kadar yer hedeflerine ateş desteğinde de yararlı oldu. Rusya’nın 2024’te 150 BTR-ZD’si vardı.',
            'BTR-ZDs served with the Soviet and then Russian airborne forces, and proved useful as much for fire support against ground targets as against aircraft. Russia had 150 BTR-ZDs in 2024.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top 50’lik kutulardan beslenir; 100 mermide bir, kutular değişirken 9 saniye susar. Top her yöne döner ve namlular her yönde yataydan 10° aşağıya iner. Nişancılar tavanda kalkansız oturduğu için hasar alan bataryada ilk susan silahlardandır.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns feed from 50-round boxes and fall silent for 9 seconds every 100 rounds while the boxes are changed. The gun turns in every direction and the barrels depress 10° below the horizontal all round. With its gunners sitting unshielded on the roof, it is among the first weapons to fall silent when its battery is hit.',
      ),
    ],
  },
  {
    id: 'btr152a',
    name: t('BTR-152A', 'BTR-152A'),
    summary: t(
      'Altı tekerli BTR-152 zırhlı taşıyıcısının açık bölmesinde iki 14,5 mm’lik KPV taşıyan Sovyet uçaksavarı: nişancı kaideyi iki el çarkıyla çevirir.',
      'A Soviet anti-aircraft vehicle carrying two 14.5 mm KPVs in the open compartment of the six-wheeled BTR-152 armoured personnel carrier: the gunner turns the mount with two handwheels.',
    ),
    lead: t(
      'BTR-152A, ZiS-151 kamyonunun aksları ve motoruyla kurulan altı tekerli BTR-152 zırhlı taşıyıcısının uçaksavar biçimidir. Asker bölmesine, Semyon Vladimirov’un iki 14,5 mm’lik KPV ağır makinelisini taşıyan ZTPU-2 kaidesi kondu. 1951’de kabul edildi ve 1952–1955 arasında Moskova’daki Stalin fabrikasında (ZiS) 719 adet üretildi. Kaide tam tur döner; nişancı onu iki el çarkıyla çevirip yükseltir, cephaneciler 150 mermilik kayış kutularını değiştirir.',
      'The BTR-152A is the anti-aircraft version of the six-wheeled BTR-152 armoured personnel carrier, which was built with the axles and engine of the ZiS-151 lorry. Its troop compartment holds the ZTPU-2 mount with two of Semyon Vladimirov’s 14.5 mm KPV heavy machine guns. It was adopted in 1951, and 719 were built at the Stalin Plant (ZiS) in Moscow between 1952 and 1955. The mount turns through a full circle; the gunner traverses and elevates it with two handwheels, and the loaders change the 150-round belt boxes.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: BTR152_MAKER },
      { k: KV.service, v: t('1951’de kabul edildi', 'Adopted in 1951') },
      { k: KV.gun, v: t('2 × 14,5 mm KPV, ZTPU-2 kaidesinde, açık bölmede', '2 × 14.5 mm KPV on the ZTPU-2 mount, in the open compartment') },
      { k: KV.round, v: KPV_ROUND },
      { k: KV.shell, v: KPV_SHELL },
      { k: KV.mv, v: KPV_MV },
      { k: KV.rate, v: t('Namlu başına dakikada 550–600; iki namluda 1.100–1.200 (seri)', '550–600 rounds per minute per barrel; 1,100–1,200 from both (cyclic)') },
      { k: KV.ammo, v: t('150 mermilik kayışlar; araçta 1.200 mermi', '150-round belts; 1,200 rounds carried') },
      { k: KV.engine, v: BTR152_ENGINE },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('719 (1952–1955)', '719 (1952–1955)') },
    ],
    sections: [
      {
        h: t('Zırhlı taşıyıcıdan uçaksavara', 'From personnel carrier to anti-aircraft vehicle'),
        p: [
          t(
            'BTR-152, 1950’de kabul edilen altı tekerli zırhlı taşıyıcıdır: ZiS-151 kamyonunun şasisi, aksları ve 110 beygirlik benzinli motoru 13 mm’ye kadar kalınlıkta kaynaklı bir zırh gövdeyle örtüldü. Asker bölmesinin üstü açıktır; araç yolda 65 km/sa’e çıkar. Yürüyüşteki birlikleri alçaktan saldıran uçaklara karşı korumak için bölmeye ikiz bir ağır makineli kaidesi kondu; aynı kaide dört tekerli BTR-40’a da takıldı (BTR-40A).',
            'The BTR-152 is a six-wheeled armoured personnel carrier adopted in 1950: the chassis, axles and 110 hp petrol engine of the ZiS-151 lorry were covered with a welded armoured body up to 13 mm thick. The troop compartment is open-topped, and the vehicle reaches 65 km/h on roads. To protect columns on the move against low-flying attackers, a twin heavy machine gun mount was fitted in the compartment; the same mount also went on the four-wheeled BTR-40 (BTR-40A).',
          ),
        ],
      },
      {
        h: t('İki KPV', 'Two KPVs'),
        p: [
          t(
            'KPV, 1949’da kabul edilen 14,5 mm’lik ağır makinelidir. Fişeği tanksavar tüfeklerinden alınmıştır; 64 gramlık zırh delici-yakıcı mermisini saniyede yaklaşık 1.000 metreyle atar. ZTPU-2’de iki KPV yan yana tek bir beşikte durur ve her biri yanındaki kutudan 150 mermilik kayışla beslenir; iki namlu birlikte dakikada 1.100–1.200 mermi atar. Uçaklara karşı etkili menzil 1.500 m dolayındadır.',
            'The KPV is a 14.5 mm heavy machine gun adopted in 1949. Its cartridge came from the anti-tank rifles, and it fires a 64-gram armour-piercing incendiary bullet at about 1,000 m/s. On the ZTPU-2 the two KPVs sit side by side in one cradle, each fed by a 150-round belt from the box beside it; together the two barrels fire 1,100–1,200 rounds a minute. The effective range against aircraft is about 1,500 m.',
          ),
          t(
            'Kaide elle çalışır: nişancı silahların arkasındaki oturakta oturur, iki el çarkıyla döndürüp yükseltir ve nişangâhla nişan alır. Silahlar −5°’ye iner, 80°’ye kadar yükselir (bazı kaynaklar 89° yazar). Araç 1.200 mermi taşır.',
            'The mount is worked by hand: the gunner sits behind the guns, traverses and elevates them with two handwheels and aims through a sight. The guns depress to −5° and elevate to 80° (some sources give 89°). The vehicle carries 1,200 rounds.',
          ),
        ],
      },
      {
        h: t('Sonraki biçimler', 'Later versions'),
        p: [
          t(
            '1955’te BTR-152’nin lastik basıncını yolda ayarlayan düzene sahip yeni gövdesi geldi. Aynı ZTPU-2 kaidesiyle 1955–1957 arasında BTR-152E adıyla 160 araç daha yapıldı. 1955’te dört KPV’li ZPTU-4 kaidesiyle birkaç deneme aracı da kuruldu (BTR-152D).',
            'In 1955 the BTR-152 received a new hull with a system for adjusting tyre pressure on the move. A further 160 vehicles with the same ZTPU-2 mount were built as the BTR-152E between 1955 and 1957. In 1955 a few trial vehicles were also built with the four-KPV ZPTU-4 mount (BTR-152D).',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki KPV 150’lik kayışlarla beslenir; 300 mermide bir, kutular değişirken 8 saniye susar. Kaide her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Radarı olmadığı için hedefi ancak görüşte bulur.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two KPVs are fed by 150-round belts and fall silent for 8 seconds every 300 rounds while the boxes are changed. The mount turns in every direction and the barrels depress 5° below the horizontal all round. Having no radar, it finds targets only by sight.',
      ),
    ],
  },
  {
    id: 'btr152d',
    name: t('BTR-152D', 'BTR-152D'),
    summary: t(
      'BTR-152 zırhlı taşıyıcısının dört 14,5 mm’lik KPV taşıyan Sovyet uçaksavar denemesi: iki namlu önde alçakta, iki namlu arkada yüksekte, dördü birlikte yükselir.',
      'A Soviet anti-aircraft trial version of the BTR-152 armoured personnel carrier with four 14.5 mm KPVs: two barrels low at the front, two high at the rear, all four elevating together.',
    ),
    lead: t(
      'BTR-152D, altı tekerli BTR-152 zırhlı taşıyıcısının asker bölmesine dört KPV ağır makineli taşıyan ZPTU-4 kaidesinin konduğu uçaksavar denemesidir; Rusça kaynaklar onu ZPTU-4’lü deneme BTR-152A’sı diye anar. 1955’te, iki KPV’li BTR-152A’nın ateş gücünü ikiye katlamak için geliştirildi ve birkaç deneme aracı yapıldı. Araç 2.000 mermi taşır, silahlar −5° ile +89° arasında yükselir; havaya kolimatör, yere optik nişangâhla nişan alınır. Kabul edilmedi.',
      'The BTR-152D is an anti-aircraft trial vehicle in which the ZPTU-4 mount with four KPV heavy machine guns was fitted to the troop compartment of the six-wheeled BTR-152 armoured personnel carrier; Russian sources call it a trial BTR-152A with the ZPTU-4. It was developed in 1955 to double the firepower of the twin-gun BTR-152A, and a few trial vehicles were built. The vehicle carries 2,000 rounds, and the guns elevate from −5° to +89°; a collimator sight is used against aircraft and an optical sight against ground targets. It was not adopted.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('Gövde: Stalin adlı Moskova fabrikası (ZiS)', 'Hull: Stalin Plant (ZiS), Moscow') },
      { k: KV.service, v: t('1955’te denendi, kabul edilmedi', 'Tested in 1955, not adopted') },
      { k: KV.gun, v: t('4 × 14,5 mm KPV, ZPTU-4 kaidesinde iki sıra hâlinde', '4 × 14.5 mm KPV on the ZPTU-4 mount, in two rows') },
      { k: KV.round, v: KPV_ROUND },
      { k: KV.shell, v: KPV_SHELL },
      { k: KV.mv, v: KPV_MV },
      { k: KV.rate, v: t('Namlu başına dakikada 550–600; dört namluda 2.200–2.400 (seri)', '550–600 rounds per minute per barrel; 2,200–2,400 from all four (cyclic)') },
      { k: KV.ammo, v: t('150 mermilik kayışlar; araçta 2.000 mermi', '150-round belts; 2,000 rounds carried') },
      { k: KV.engine, v: BTR152_ENGINE },
      { k: KV.sight, v: t('Havaya kolimatör, yere optik nişangâh; radar yok', 'Collimator sight against aircraft, optical sight against ground targets; no radar') },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('Birkaç deneme aracı (1955)', 'A few trial vehicles (1955)') },
    ],
    sections: [
      {
        h: t('Dört namlu, iki beşik', 'Four barrels, two cradles'),
        p: [
          t(
            'Dört KPV iki sıra hâlinde durur. İç çift önde, alçakta tek bir beşikte; dış çift arkada, daha yüksekte iki ayrı beşikte. Arka beşikler iki yandaki bağlantı çubuklarıyla ön beşiğe bağlıdır, böylece dört namlu hep aynı açıda kalır ve tek nişangâhla nişan alınır. Dış namlular öndeki iki kalın levhanın oyuklarından ateş eder; her KPV yanındaki kutudan 150 mermilik kayışla beslenir.',
            'The four KPVs are set in two rows. The inner pair sits low at the front in a single cradle; the outer pair sits higher at the rear in two separate cradles. The rear cradles are joined to the front one by coupling rods on both sides, so all four barrels always stay at the same angle and are aimed with one sight. The outer barrels fire through notches in the two thick front plates, and each KPV is fed by a 150-round belt from the box beside it.',
          ),
          t(
            'Kaide elle çalışır: nişancı iki arka beşiğin arasında oturur, iki el çarkıyla kaideyi çevirip yükseltir. Dört namlu birlikte dakikada 2.200–2.400 mermi atar; bu, BTR-152A’nın iki katıdır.',
            'The mount is worked by hand: the gunner sits between the two rear cradles and traverses and elevates the mount with two handwheels. Together the four barrels fire 2,200–2,400 rounds a minute, twice as many as the BTR-152A.',
          ),
        ],
      },
      {
        h: t('Deneme', 'Trials'),
        p: [
          t(
            '1955’te birkaç BTR-152A’ya ZPTU-4 kaidesi takılarak denendi. Kaynağa göre araç 8,6 t ağırlığında ve 2,71 m yüksekliğindeydi, beş kişilik mürettebatı vardı. Kaide kabul edilmedi; aynı dört KPV’yi taşıyan çekili ZPU-4 hizmette kaldı. Bir örneği Kubinka’daki tank müzesinde sergilendi.',
            'In 1955 several BTR-152As were fitted with the ZPTU-4 mount for trials. According to the source, the vehicle weighed 8.6 t, was 2.71 m high and had a crew of five. The mount was not adopted; the towed ZPU-4, with the same four KPVs, remained in service. One example was displayed at the tank museum at Kubinka.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Dört KPV 150’lik kayışlarla beslenir; 600 mermide bir, kutular değişirken 10 saniye susar. Arka beşikler bağlantı çubuklarıyla ön beşiği izler. Kaide her yöne döner ve namlular her yönde yataydan 5° aşağıya iner. Radarı olmadığı için hedefi ancak görüşte bulur.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The four KPVs are fed by 150-round belts and fall silent for 10 seconds every 600 rounds while the boxes are changed. The rear cradles follow the front one through the coupling rods. The mount turns in every direction and the barrels depress 5° below the horizontal all round. Having no radar, it finds targets only by sight.',
      ),
    ],
  },
  {
    id: 'ostwind2',
    name: t('Flakpanzer IV “Ostwind II”', 'Flakpanzer IV “Ostwind II”'),
    summary: t(
      'Panzer IV gövdesinde, üstü açık altı köşeli kulede yan yana iki 3,7 cm Flak 43 taşıyan Alman uçaksavar tankı denemesi: kaynakların çoğuna göre 1945’in başında tek örneği yapıldı.',
      'A German anti-aircraft tank prototype with two 3.7 cm Flak 43 guns side by side in an open-topped six-sided turret on a Panzer IV hull: according to most sources a single example was built in early 1945.',
    ),
    lead: t(
      'Flakpanzer IV (3,7 cm Flakzwilling 44) “Ostwind II” (doğu rüzgârı), tek bir 3,7 cm Flak 43 taşıyan Ostwind uçaksavar tankının ateş gücünü iki katına çıkarmak için geliştirildi. İkiz kundağı Flakzwilling 44, iki Flak 43’ü Flakzwilling 43’teki gibi üst üste değil yan yana birleştiriyordu; bu yüzden kule büyütüldü ve mürettebata bir dolduran daha eklendi. Kaynakların çoğuna göre Sagan’daki Ostbau atölyesi Ocak–Şubat 1945’te tek bir deneme aracı yaptı (bir kaynak iki der); araç seri üretime girmedi.',
      'The Flakpanzer IV (3.7 cm Flakzwilling 44) “Ostwind II” (east wind) was developed to double the firepower of the Ostwind anti-aircraft tank, which carried a single 3.7 cm Flak 43. Its twin mount, the Flakzwilling 44, joined two Flak 43 guns side by side rather than one above the other as in the Flakzwilling 43; the turret was therefore enlarged and a second loader was added to the crew. According to most sources the Ostbau workshop at Sagan built a single prototype in January–February 1945 (one source says two); the vehicle never entered production.',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.maker, v: t('Ostbau, Sagan (dönüşüm); ikiz kundak: Gustloff-Werke', 'Ostbau, Sagan (conversion); twin mount: Gustloff-Werke') },
      { k: KV.service, v: t('Deneme aracı, 1945', 'Prototype, 1945') },
      { k: KV.gun, v: t('2 × 3,7 cm Flak 43, yan yana (Flakzwilling 44), üstü açık tarette', '2 × 3.7 cm Flak 43 side by side (Flakzwilling 44) in an open-topped turret') },
      { k: KV.round, v: t('37 × 263 mm B', '37 × 263 mm B') },
      { k: KV.shell, v: t('Yaklaşık 640 g yüksek patlayıcılı izli', 'About 640 g high-explosive tracer') },
      { k: KV.mv, v: t('Yaklaşık 820 m/sn', 'About 820 m/s') },
      { k: KV.rate, v: t('İki namluda dakikada 500 (seri), 300–360 (pratik)', '500 rounds per minute from two barrels (cyclic), 300–360 (practical)') },
      { k: KV.ammo, v: t('Namlu başına 8’lik şarjör', 'An 8-round clip per barrel') },
      { k: KV.engine, v: PZ4_ENGINE },
      { k: KV.crew, v: t('6 (tahmin)', '6 (estimated)') },
      { k: KV.built, v: t('1 deneme aracı (bir kaynakta 2)', '1 prototype (2 in one source)') },
    ],
    sections: [
      {
        h: t('İki top yan yana', 'Two guns side by side'),
        p: [
          t(
            'Ostwind’in tek 3,7 cm Flak 43’ü dakikada 250 mermi atabiliyordu; hızlı avcı-bombardıman uçaklarına karşı bu az kalıyordu. Ordunun ikiz Flakzwilling 43’ünde iki top üst üste duruyordu ve kundak hantal, üstü ağırdı. Ostwind II’nin ikiz kundağı Flakzwilling 44’te iki Flak 43 yan yana kondu; ikiz takım Gustloff-Werke’ye bağlanır. Her top 8’lik şarjörlerle yatay bir tabladan beslenir; iki namlu birlikte dakikada yaklaşık 500 mermi atabilirdi. Flak 43’ün en yüksek atış yüksekliği 4.800 m dolayındadır.',
            'The Ostwind’s single 3.7 cm Flak 43 fired 250 rounds a minute, too few against fast fighter-bombers. In the Army’s twin Flakzwilling 43 the two guns sat one above the other, and the mount was bulky and top-heavy. In the Ostwind II’s twin mount, the Flakzwilling 44, the two Flak 43s were placed side by side; the twin set is attributed to Gustloff-Werke. Each gun is fed with 8-round clips from a horizontal tray, and together the two barrels could fire about 500 rounds a minute. The Flak 43’s maximum ceiling is about 4,800 m.',
          ),
        ],
      },
      {
        h: t('Büyütülmüş kule', 'An enlarged turret'),
        p: [
          t(
            'Gövde ve yürüyüş takımı Panzer IV’ünkiydi; Ostbau, cepheden onarıma dönen Panzer IV gövdelerini kullanıyordu. Tankın kulesinin yerine, Ostwind’deki gibi zırh levhalarından kaynaklı, altı köşeli ve üstü açık bir kule kondu. İkiz kundak ve ikinci dolduran için bu kule Ostwind’inkinden büyük yapıldı; içinde nişancı ve iki dolduran çalışırdı. Açık kule yalnız parçalara ve hafif silahlara karşı korur.',
            'The hull and running gear were those of the Panzer IV; Ostbau used Panzer IV hulls returned from the front for repair. The tank turret was replaced, as on the Ostwind, by an open-topped six-sided turret welded from armour plates. For the twin mount and the second loader this turret was made larger than the Ostwind’s; the gunner and two loaders worked in it. The open turret protects only against splinters and small-arms fire.',
          ),
        ],
      },
      {
        h: t('Yalnız bir deneme aracı', 'Only a prototype'),
        p: [
          t(
            'Deneme aracının Ohrdruf’taki tank uçaksavarı eğitim biriminde atış denemelerine çıktığı yazılır. Seri üretime geçilmedi; araçtan bilinen bir fotoğraf ya da çizim kalmadı ve akıbeti bilinmiyor. Aynı araca 3,7 cm Flak 44 ya da 3 cm MK 103 takılması da düşünülmüştü. Ekim 1947 tarihli bir Çekoslovak raporu, Panzer IV gövdesinde ikiz 3,7 cm’lik bir uçaksavar tankından söz eder; bunun Ostwind II olup olmadığı bilinmiyor.',
            'The prototype is said to have undergone firing trials with the armoured anti-aircraft training unit at Ohrdruf. It never entered production; no photograph or drawing of it is known, and its fate is unknown. Re-arming the vehicle with the 3.7 cm Flak 44 or the 3 cm MK 103 was also considered. A Czechoslovak report of October 1947 mentions a twin 3.7 cm anti-aircraft tank on a Panzer IV hull; whether it was the Ostwind II is not known.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. İki top 8’lik şarjörlerle beslenir; 16 mermide bir, dolduranlar yeni şarjörleri koyarken 2 saniyelik ara olur. Kule her yöne döner ve namlular yataydan 10° aşağıya iner; yalnız sol arkada, anten ayağının üstünden 7°. Radarı olmadığı için hedefi ancak görüşte bulur. Araçtan fotoğraf ya da çizim kalmadığı için kulesi Ostwind’inkinden büyütülerek kuruldu.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. The two guns are fed with 8-round clips, with a 2-second pause every 16 rounds while the loaders insert fresh clips. The turret turns in every direction and the barrels depress 10° below the horizontal, except at the left rear, where they clear the aerial mount at 7°. Having no radar, it finds targets only by sight. As no photograph or drawing of the vehicle survives, its turret was modelled as an enlarged Ostwind turret.',
      ),
    ],
  },
  {
    id: 'sdkfz251',
    name: t('Sd.Kfz. 251/21 Drilling', 'Sd.Kfz. 251/21 Drilling'),
    summary: t(
      'Orta zırhlı yarım paletli Sd.Kfz. 251’in açık bölmesinde, tek nişancının elle çevirdiği üç uçak topu: 1944’te alçaktan saldıran uçaklara karşı yapıldı.',
      'Three aircraft cannon on a hand-worked mount in the open compartment of the Sd.Kfz. 251 medium half-track, built in 1944 against low-flying attack aircraft.',
    ),
    lead: t(
      'Sd.Kfz. 251/21, Sd.Kfz. 251 orta zırhlı yarım paletlisinin Ausf. D gövdesine kurulan uçaksavar biçimidir. Savaş bölmesinin ortasındaki koni biçimli kaidede, uçaklar için yapılmış üç MG 151 topu tek bir beşikte yan yana durur; nişancı kaideyi iki tutamakla elle çevirir ve yükseltir. Araç Ağustos 1944’te gösterildi; Eylül 1944’ten başlayarak Bad Oeynhausen’deki Eisenwerk Weserhütte ve Görlitz’teki Wumag en az 387 adet yaptı. İlk 50 araçta 15 mm’lik MG 151/15, sonrakilerde 20 mm’lik MG 151/20 vardı.',
      'The Sd.Kfz. 251/21 is the anti-aircraft version of the Ausf. D hull of the Sd.Kfz. 251 medium armoured half-track. On a cone-shaped pedestal in the middle of the fighting compartment, three MG 151 aircraft cannon sit side by side in one cradle; the gunner traverses and elevates the mount by hand with two grips. It was shown in August 1944, and from September 1944 Eisenwerk Weserhütte in Bad Oeynhausen and Wumag in Görlitz built at least 387. The first 50 had the 15 mm MG 151/15, the rest the 20 mm MG 151/20.',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.maker, v: t('Eisenwerk Weserhütte (Bad Oeynhausen), Wumag (Görlitz)', 'Eisenwerk Weserhütte (Bad Oeynhausen), Wumag (Görlitz)') },
      { k: KV.service, v: t('Eylül 1944 (Ağustos 1944’te gösterildi)', 'September 1944 (shown in August 1944)') },
      { k: KV.chassis, v: t('Sd.Kfz. 251 Ausf. D orta zırhlı yarım paletli', 'Sd.Kfz. 251 Ausf. D medium armoured half-track') },
      { k: KV.gun, v: t('3 × MG 151/15 (ilk 50 araç) ya da 3 × MG 151/20, tek beşikte yan yana', '3 × MG 151/15 (first 50 vehicles) or 3 × MG 151/20, side by side in one cradle') },
      { k: KV.round, v: t('15 × 96 mm (ilk 50 araç); 20 × 82 mm', '15 × 96 mm (first 50 vehicles); 20 × 82 mm') },
      { k: KV.shell, v: t('15 mm: 57 g yakıcı-izli tahrip; 20 mm: 115 g yakıcı-izli tahrip, 92 g mayın mermisi', '15 mm: 57 g high-explosive incendiary tracer; 20 mm: 115 g high-explosive incendiary tracer, 92 g mine shell') },
      { k: KV.mv, v: t('15 mm: 960 m/sn; 20 mm: 705 m/sn (115 g), 785 m/sn (92 g)', '15 mm: 960 m/s; 20 mm: 705 m/s (115 g), 785 m/s (92 g)') },
      { k: KV.rate, v: t('Silah başına dakikada ~700; üç silah en çok 2.100', 'About 700 rounds per minute per gun; at most 2,100 for all three') },
      { k: KV.ammo, v: t('Kayış; dış silahlara 250’şer, ortadakine 500 hazır mermi; araçta 3.000', 'Belt; 250 ready rounds each for the outer guns and 500 for the centre gun; 3,000 in the vehicle') },
      { k: KV.engine, v: t('Maybach HL 42 TUKRRM, 6 silindirli benzinli (100 PS)', 'Maybach HL 42 TUKRRM six-cylinder petrol engine (100 PS)') },
      { k: KV.crew, v: t('4', '4') },
      { k: KV.sight, v: t('Uçaklara halka nişangâh; yer hedeflerine 3 kat büyüten dürbün; radar yok', 'Ring sight against aircraft; 3× telescope for ground targets; no radar') },
      { k: KV.built, v: t('En az 387', 'At least 387') },
    ],
    sections: [
      {
        h: t('Uçak topları yere iniyor', 'Aircraft cannon on the ground'),
        p: [
          t(
            'MG 151 uçaklar için yapılmış, kayışla beslenen bir toptur. Uçaklarda 15 mm’lik MG 151/15’in yerini 20 mm’lik MG 151/20 almıştı. Yarım paletlinin üçlü kaidesinde iki çap da kullanıldı; ABD ordusunun Mart 1945 el kitabı ikisinin yalnız namlusu değişen aynı silah olmadığını yazar. Yerde silahlar elle kurulur ve mekanik tetikle ateşlenir: uçaktaki elektrikli kurma ve ateşleme kullanılmaz.',
            'The MG 151 is a belt-fed cannon built for aircraft. In aircraft the 15 mm MG 151/15 had given way to the 20 mm MG 151/20. Both calibres were used on the half-track’s triple mount; the US Army handbook of March 1945 notes that the two are not the same gun with a different barrel. On the ground the guns are cocked by hand and fired by a mechanical trigger: the electric cocking and firing of the aircraft installation are not used.',
          ),
        ],
      },
      {
        h: t('Kaide ve nişancı', 'The mount and the gunner'),
        p: [
          t(
            'Dıştaki iki silah, besleme ve atım yanları ortadakinden uzak dursun diye namlu eksenleri çevresinde dışa yatıktır. Kaide tam tur döner ve −5° ile +49° arasında yükselir. Nişancı silahların arkasındaki selede oturur; yer hedeflerine 3 kat büyüten, 0–2.000 m ölçekli bir dürbünle, uçaklara halka nişangâhla nişan alır. Hazır mermi kaidedeki kutularda, dış silahlara 250’şer, ortadakine 500’dür; araç toplam 3.000 mermi taşır. Kısa seriler (3–5 mermi) atılır; ağır atışta 150 mermide bir namlu değiştirilir.',
            'The two outer guns are rolled outward about their bore axes, so that their feed and ejection sides stay clear of the centre gun. The mount traverses through a full circle and elevates from −5° to +49°. The gunner sits on a saddle behind the guns and aims at ground targets through a 3× telescope graduated from 0 to 2,000 m, and at aircraft with a ring sight. The ready rounds are in boxes on the mount, 250 each for the outer guns and 500 for the centre gun; the vehicle carries 3,000 rounds in all. The guns fire short bursts of 3–5 rounds, and after 150 rounds of heavy firing a barrel is changed.',
          ),
        ],
      },
      {
        h: t('İlk araçlar', 'The first vehicles'),
        p: [
          t(
            'Ağustos 1944’te gösterilen ilk araçlarda alçak, üç yüzlü bir kalkan (düz bir ön levha ve iki uzun yan kanat) ve savaş bölmesinin üstünü bir kutu gibi çeviren ek zırh levhaları vardı. Seri araçlarda kalkan yükseldi ve köşeli oldu; ek levhalar yalnız ilk yüz araçta kaldı. 15 mm’lik araçlarda dış namluların ağzı eğik kesikti. 15 mm’lik yakıcı-izli tahrip mermisinin izi 1,7 saniye yanar, mermi aşağı yukarı 1.000 m’de kendini imha eder.',
            'The first vehicles, shown in August 1944, had a low three-sided shield (a flat front plate and two long side wings) and extra armour plates that boxed in the top of the fighting compartment. On the series vehicles the shield became taller and faceted, and the extra plates were kept only on the first hundred. On the 15 mm vehicles the outer barrels had an oblique-cut muzzle. The tracer of the 15 mm high-explosive incendiary shell burns for 1.7 seconds, and the shell destroys itself at about 1,000 m.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyundaki araç, Ağustos 1944’te gösterilen ilk araçlardan biridir: alçak üç yüzlü kalkan, ek zırh levhaları ve üç MG 151/15. Bataryanın bir yuvasında, toprak setin içinde durur; kaide tam tur döner ama 49°’den dik yükselemez, tepeden geçen uçağa ateş edemez. Mermiler yaklaşık 1.000 m’de kendini imha ettiği için uçağı ancak yakından vurur; seriler arasında nişanını düzeltip kutu değiştirdiğinden dakikada ortalama 1.000 mermi dolayında atar. Radarı yoktur, hedefi görüşte bulur.',
        'The vehicle in the game is one of the first, shown in August 1944: a low three-sided shield, extra armour plates and three MG 151/15s. It sits in a battery’s gun pit behind an earth berm; the mount traverses through a full circle but cannot elevate past 49°, so it cannot fire at an aircraft passing overhead. As its shells destroy themselves at about 1,000 m, it can only hit aircraft at close range; pausing between bursts to correct its aim and change boxes, it fires about 1,000 rounds a minute on average. It has no radar and finds targets by sight.',
      ),
    ],
  },
  {
    id: 'flakpz1',
    name: t('Flakpanzer I', 'Flakpanzer I'),
    summary: t(
      'Panzer I’in taretsiz cephane taşıyıcısının üstünde kalkanlı bir 2 cm Flak 38: 1941’de yalnız 24 adet çevrilen, tank şasisi üstünde uçaksavar için erken bir Alman denemesi.',
      'A shielded 2 cm Flak 38 on top of the Panzer I’s turretless ammunition carrier: only 24 were converted in 1941, an early German attempt at an anti-aircraft gun on a tank chassis.',
    ),
    lead: t(
      'Flakpanzer I, Pz.Kpfw. I Ausf. A şasisine kurulan 2 cm Flak 38’dir; o dönemki adı “2 cm Flak 38 auf Sfl. Pz.Kpfw. I Ausf. A” idi. Çevrilen araçlar top tankları değil, taretsiz cephane taşıyıcılarıydı. Sürücünün önündeki zırh levhası korundu, onun gerisinde açık bir savaş bölmesinin ortasındaki platforma standart kalkanıyla bir Flak 38 kondu. 1941 baharında 24 araç çevrildi ve hepsi tek bir taburda, Fla.-Btl. (mot.) 614’te kullanıldı.',
      'The Flakpanzer I is a 2 cm Flak 38 fitted to the Pz.Kpfw. I Ausf. A chassis; its contemporary name was “2 cm Flak 38 auf Sfl. Pz.Kpfw. I Ausf. A”. The vehicles converted were not gun tanks but turretless ammunition carriers. The armour plate in front of the driver was kept, and behind it a Flak 38 with its standard shield stood on a platform in the middle of an open fighting compartment. Twenty-four vehicles were converted in spring 1941, all for a single battalion, Fla.-Btl. (mot.) 614.',
    ),
    facts: [
      { k: KV.country, v: t('Almanya', 'Germany') },
      { k: KV.service, v: t('1941', '1941') },
      { k: KV.chassis, v: t('Taretsiz Pz.Kpfw. I Ausf. A cephane taşıyıcısı', 'Turretless Pz.Kpfw. I Ausf. A ammunition carrier') },
      { k: KV.gun, v: t('2 cm Flak 38, standart kalkanıyla', '2 cm Flak 38 with its standard shield') },
      { k: KV.round, v: t('20 × 138 mm B', '20 × 138 mm B') },
      { k: KV.shell, v: t('0,12 kg tahrip-izli', '0.12 kg high-explosive tracer') },
      { k: KV.mv, v: t('900 m/sn', '900 m/s') },
      { k: KV.rate, v: t('Dakikada 420–480; pratikte 180–220', '420–480 rounds per minute; 180–220 in practice') },
      { k: KV.ammo, v: t('20 mermilik eğri şarjör; araçta yaklaşık 250 mermi', '20-round curved magazine; about 250 rounds in the vehicle') },
      { k: KV.engine, v: t('Krupp M 305, 4 silindirli hava soğutmalı benzinli (57–60 PS)', 'Krupp M 305 four-cylinder air-cooled petrol engine (57–60 PS)') },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.sight, v: t('Flakvisier 38 hesaplayan nişangâh; radar yok', 'Flakvisier 38 computing sight; no radar') },
      { k: KV.built, v: t('24', '24') },
    ],
    sections: [
      {
        h: t('Cephane taşıyıcısından uçaksavara', 'From ammunition carrier to anti-aircraft gun'),
        p: [
          t(
            '27 Mart 1941 tarihli bir emirle 610. Cephane Taşıma Taburu, motorlu 614. Uçaksavar Taburu’na çevrildi. Taburun taretsiz Panzer I’lerinin üst yapı tavanı kaldırıldı. Sürücünün gözetleme bloğu olan ön levha ile iki yan gözetleme yeri yerinde kaldı, ön levhanın üstüne yaklaşık 18 cm’lik bir zırh levhası kaynaklandı. Gövdenin ortasında, taretin yerinde, kare bir platform yapıldı. İki yandaki menteşeli sac levhalar yolda dik durur, atışta dışa yatırılarak mürettebata çalışma yeri olur.',
            'An order of 27 March 1941 turned Munitions-Transport-Abteilung 610 into the motorised Flak battalion 614. The superstructure roof of the battalion’s turretless Panzer Is was removed. The front plate with the driver’s vision block and the two side vision ports were kept, and an armour plate about 18 cm high was welded on top of the front plate. A square platform was built in the middle of the hull, where the turret would have been. The hinged sheet-metal plates on both sides stood upright on the march and were folded out in action to give the crew room to work.',
          ),
        ],
      },
      {
        h: t('Küçük bir gövdede Flak 38', 'A Flak 38 on a small hull'),
        p: [
          t(
            'Flak 38 tam tur döner ve −20° ile +90° arasında yükselir. Nişancı topun arkasındaki selede oturur, iki el çarkıyla çevirip yükseltir ve ayak pedalıyla ateşler. Dolduran 20 mermilik eğri şarjörleri soldan takar; top dakikada 420–480 mermi atar, pratikte 180–220. 0,12 kg’lık tahrip mermisi namludan 900 m/sn ile çıkar ve yaklaşık 2.000 m’de kendini imha eder. Araçta beş kişi vardı: sürücü ile telsizci gövdenin önünde, nişancı, dolduran ve komutan topun başında. Gövdede yalnız 250 kadar mermi taşınabildiği için birçok araç arkasında tek akslı bir cephane römorku çekti.',
            'The Flak 38 traverses through a full circle and elevates from −20° to +90°. The layer sits on the seat behind the gun, traverses and elevates it with two handwheels and fires it with a foot pedal. The loader fits the curved 20-round magazines from the left; the gun fires 420–480 rounds a minute, 180–220 in practice. The 0.12 kg high-explosive shell leaves the muzzle at 900 m/s and destroys itself at about 2,000 m. Five men rode on the vehicle: the driver and the radio operator at the front of the hull, the layer, the loader and the commander at the gun. The hull held only about 250 rounds, so many vehicles towed a single-axle ammunition trailer.',
          ),
        ],
      },
      {
        h: t('Tek tabur', 'A single battalion'),
        p: [
          t(
            '614. Tabur’un sekizer toplu üç bölüğü Pomeranya’da eğitildi, Ağustos 1941’den sonra demiryoluyla Romanya’ya gönderildi ve 6. Ordu’yla Sovyetler Birliği’nin güneyinde savaştı. Son Flakpanzer I 1942–43 kışında Stalingrad’da kaybedildi. Bugüne hiçbiri kalmadı.',
            'The three companies of Battalion 614, eight guns each, trained in Pomerania, went by rail to Romania after August 1941 and fought with the 6th Army in the south of the Soviet Union. The last Flakpanzer I was lost at Stalingrad in the winter of 1942–43. None survives.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur; yan levhaları atıştaki gibi dışa yatırılmıştır. Top 20’lik şarjörlerle ateş eder; her şarjörden sonra dolduran yenisini takarken yaklaşık 3 saniye susar. Top her yöne döner ve namlu her yönde yataydan 20° aşağıya iner. Radarı olmadığı için hedefi ancak görüşte bulur.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm, its side plates folded out as in action. The gun fires from 20-round magazines and falls silent for about 3 seconds after each one while the loader fits the next. It traverses in every direction and the barrel depresses 20° below the horizontal all round. Having no radar, it finds targets only by sight.',
      ),
    ],
  },
  {
    id: 'gazmm',
    name: t('GAZ-MM (72-K)', 'GAZ-MM (72-K)'),
    summary: t(
      'GAZ-MM kamyonunun kasasında 25 mm 72-K otomatik topu: 1941’de topun arabaları yetişmeyince kamyonlara kurulan, yaklaşık 200 tanelik kendinden yürüyen uçaksavar.',
      'A 25 mm 72-K automatic gun on the bed of a GAZ-MM truck: about 200 of these self-propelled anti-aircraft guns were mounted on trucks in 1941, when the gun’s carriages were not ready.',
    ),
    lead: t(
      '72-K, Sovyetlerin 1940’ta kabul ettiği 25 mm otomatik uçaksavar topudur. İlk toplar 1941’de yapıldığında onları taşıyacak dört tekerli arabalar henüz hazır değildi; toplar bunun yerine kamyonlara kuruldu ve hareketliliği kamyon sağladı. 1941’de 1,5 tonluk GAZ-MM kamyonlarına yaklaşık 200 top kuruldu: topun dönen kısmı, yani tablası, yanakları, beşiği ve namlusu, kasanın tabanına oturtuldu.',
      'The 72-K is a 25 mm automatic anti-aircraft gun adopted by the Soviet Union in 1940. When the first guns were made in 1941, the four-wheeled carriages meant to carry them were not ready, so the guns were mounted on trucks instead, which gave them their mobility. In 1941 about 200 guns went onto 1.5-tonne GAZ-MM trucks: the rotating part of the gun, its turntable, side frames, cradle and barrel, was set on the floor of the cargo bed.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('Kurulum: Kolomna lokomotif fabrikası; kamyon: Gorki Otomobil Fabrikası (GAZ)', 'Installation: Kolomna locomotive works; truck: Gorky Automobile Plant (GAZ)') },
      { k: KV.service, v: t('1941', '1941') },
      { k: KV.chassis, v: t('GAZ-MM 1,5 tonluk kamyon (4×2)', 'GAZ-MM 1.5-tonne truck (4×2)') },
      { k: KV.gun, v: t('25 mm 72-K (1940 modeli) otomatik top', '25 mm 72-K (model 1940) automatic gun') },
      { k: KV.round, v: t('25 × 218 mm SR', '25 × 218 mm SR') },
      { k: KV.shell, v: t('0,288 kg parçalı-yakıcı izli (OZR-132)', '0.288 kg fragmentation-incendiary tracer (OZR-132)') },
      { k: KV.mv, v: t('910 m/sn', '910 m/s') },
      { k: KV.rate, v: t('Dakikada 240', '240 rounds per minute') },
      { k: KV.ammo, v: t('7 mermilik tarak, üstten', '7-round clips, fed from above') },
      { k: KV.engine, v: t('GAZ-MM, 4 silindirli benzinli (50 bg)', 'GAZ-MM four-cylinder petrol engine (50 hp)') },
      { k: KV.crew, v: t('6', '6') },
      { k: KV.sight, v: t('Otomatik nişangâh; radar yok', 'Automatic sight; no radar') },
      { k: KV.built, v: t('Yaklaşık 200 (1941)', 'About 200 (1941)') },
    ],
    sections: [
      {
        h: t('Arabası olmayan top', 'A gun without a carriage'),
        p: [
          t(
            '72-K 1940 ortasında “25 mm otomatik uçaksavar topu, 1940 modeli” adıyla kabul edildi ve 1941’de Kızıl Ordu’da hizmete girdi; o yıl 328 top yapıldı. Topun kendi dört tekerli arabası yetişmeyince topların dönen kısımları kamyonların kasasına ve zırhlı trenlere kondu. GAZ-MM’li biçim 1941’in ikinci yarısında denendi ve Kolomna lokomotif fabrikasında seriye girdi; fabrika taşınınca, Aralık 1941’de yaklaşık 200 araçla bitti. 1943’e gelindiğinde arabalar kullanılıyordu ve toplara bir kalkan eklenmişti; 1941’in kamyondaki toplarında kalkan yoktu.',
            'The 72-K was adopted in mid-1940 as the “25 mm automatic anti-aircraft gun, model 1940” and entered Red Army service in 1941; 328 were made that year. As the gun’s own four-wheeled carriage was not ready, the rotating parts of the guns were put on truck beds and armoured trains. The GAZ-MM version was tried in the second half of 1941 and went into production at the Kolomna locomotive works; production ended in December 1941, when the works was evacuated, after about 200 vehicles. By 1943 the carriages were in use and the guns had gained a shield; the truck-mounted guns of 1941 had none.',
          ),
        ],
      },
      {
        h: t('Kasadaki top', 'The gun on the bed'),
        p: [
          t(
            'Top tam tur döner ve −10° ile +85° arasında yükselir; nişancılar topun arkasındaki iki oturakta, el çarklarıyla çevirip yükseltir. Top yedi mermilik taraklarla üstten beslenir ve dakikada 240 mermi atar. 0,288 kg’lık OZR-132 parçalı-yakıcı izli mermisi namludan 910 m/sn ile çıkar. Alçak uçan uçaklara 2.400 m uzaklığa ve 2.000 m yüksekliğe dek atmak için yapılmıştır; otomatik nişangâhı saniyede 200 m’ye dek hızla uçan hedefler için ayarlanabilir. Topun başında altı kişi çalışır.',
            'The gun traverses through a full circle and elevates from −10° to +85°; the layers sit on two seats behind the gun and traverse and elevate it with handwheels. It is fed from above with seven-round clips and fires 240 rounds a minute. The 0.288 kg OZR-132 fragmentation-incendiary tracer leaves the muzzle at 910 m/s. It was designed to engage low-flying aircraft at ranges up to 2,400 m and heights up to 2,000 m; its automatic sight can be set for targets flying at up to 200 m/s. A crew of six serves the gun.',
          ),
        ],
      },
      {
        h: t('GAZ-MM', 'The GAZ-MM'),
        p: [
          t(
            'GAZ-MM, Ford AA’nın lisanslı kopyası GAZ-AA kamyonunun 50 beygirlik motorla güçlendirilmiş sürümüdür; Gorki Otomobil Fabrikası’nda 1938’den 1946’ya dek yapıldı. 1,5 ton yük taşır ve yolda 70 km/sa hıza çıkar. Zırhı yoktur: kasadaki topçular da kabindeki sürücü de açıktadır.',
            'The GAZ-MM is an uprated version of the GAZ-AA, the licensed copy of the Ford AA, with a 50 hp engine; the Gorky Automobile Plant built it from 1938 to 1946. It carries 1.5 tonnes and reaches 70 km/h on roads. It has no armour: the gunners on the bed and the driver in the cab are all exposed.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur; kasanın yan kapakları açık, yatık durur. Top yedi mermilik taraklarla beslenir; her taraktan sonra dolduran yenisini koyarken kısa bir ara olur. Top her yöne döner ve namlu yataydan 10° aşağıya iner; yalnız önde kabinin üstünden daha az iner, tam önde tavandaki namlu desteğine oturur (7°). Zırhı olmadığı için hasar alan bataryada ilk susan silahlardandır; radarı da olmadığı için hedefi ancak görüşte bulur. Kurulumun çizimi kalmadığı için kasadaki masa ve topun yeri savaş fotoğraflarından çıkarılarak kuruldu.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm, with the side boards of its bed folded down. The gun is fed with seven-round clips, with a short pause after each clip while the loader puts in the next. It traverses in every direction and the barrel depresses 10° below the horizontal, less over the cab: straight ahead it rests on the barrel support on the roof (7°). Having no armour, it is among the first weapons to fall silent when its battery is hit, and having no radar, it finds targets only by sight. As no drawing of the installation survives, the stand in the bed and the gun’s place on it were worked out from wartime photographs.',
      ),
    ],
  },
  // Gepard: Almanca Vikipedi (Flugabwehrkanonenpanzer Gepard; üretici ve Bundeswehr kaynaklarıyla), İngilizce Vikipedi (Flakpanzer Gepard, Oerlikon KDA)
  {
    id: 'gepard',
    name: t('Flakpanzer Gepard', 'Flakpanzer Gepard'),
    summary: t(
      'Leopard 1 tankının gövdesinde iki 35 mm Oerlikon topu ve iki radar taşıyan Alman uçaksavar tankı: 1976’dan 2012’ye dek Alman ordusunda kaldı.',
      'A German anti-aircraft tank with two 35 mm Oerlikon cannons and two radars on the hull of the Leopard 1: it served with the German Army from 1976 to 2012.',
    ),
    lead: t(
      'Gepard, tank birliklerini alçaktan gelen uçaklara ve helikopterlere karşı korumak için yapılmış bir uçaksavar tankıdır. Arama radarı, izleme radarı, hesaplayıcısı ve topları aynı kulededir; gece ve kötü havada dışarıdan yardım almadan ateş edebilir. Batı Alman ordusu 1965’te Leopard 1 gövdesini seçti. İki tasarım yarıştı; 30 mm toplu olanı 1970’te bırakılınca İsviçreli Oerlikon-Contraves’in 35 mm’lik tasarımı üretime girdi. İlk araç Aralık 1976’da birliğe verildi, ordu 1980’e dek 420 araç aldı.',
      'The Gepard is an anti-aircraft tank built to protect armoured units from low-flying aircraft and helicopters. Its search radar, tracking radar, computer and guns are all in one turret, so it can fight at night and in bad weather without outside help. The West German army chose the Leopard 1 hull in 1965. Two designs competed; when the one with 30 mm guns was dropped in 1970, the 35 mm design of the Swiss firm Oerlikon-Contraves went into production. The first vehicle was handed over in December 1976, and the army had received 420 by 1980.',
    ),
    facts: [
      { k: KV.country, v: t('Batı Almanya', 'West Germany') },
      { k: KV.maker, v: t('Krauss-Maffei (ana yüklenici), Oerlikon-Contraves (toplar), Siemens (radarlar)', 'Krauss-Maffei (main contractor), Oerlikon-Contraves (guns), Siemens (radars)') },
      { k: KV.service, v: t('Aralık 1976; Alman ordusunda 2012’ye dek', 'December 1976; in German service until 2012') },
      { k: KV.chassis, v: t('Uyarlanmış Leopard 1', 'Modified Leopard 1') },
      { k: KV.gun, v: t('İki 35 mm Oerlikon KDA L/90', 'Two 35 mm Oerlikon KDA L/90 cannons') },
      { k: KV.round, v: t('35 × 228 mm', '35 × 228 mm') },
      { k: KV.shell, v: t('Yaklaşık 550 g, tahrip-yakıcı', 'About 550 g, high-explosive incendiary') },
      { k: KV.mv, v: t('Yaklaşık 1.175 m/sn', 'About 1,175 m/s') },
      { k: KV.rate, v: t('Top başına dakikada 550, ikisinde 1.100', '550 rounds per minute per gun, 1,100 from both') },
      { k: KV.ammo, v: t('Uçaklara karşı 640, zırhlı hedeflere karşı 40 mermi', '640 rounds against aircraft, 40 against armoured targets') },
      { k: KV.engine, v: t('MTU MB 838, V10 (830 bg)', 'MTU MB 838 V10 (830 hp)') },
      { k: KV.sight, v: t('MPDR-12 arama radarı, izleme radarı, hesaplayıcı ve iki periskop', 'MPDR-12 search radar, tracking radar, computer and two periscopes') },
      { k: KV.crew, v: t('3', '3') },
      { k: KV.built, v: t('Almanya 420, Hollanda 95, Belçika 55', '420 for Germany, 95 for the Netherlands, 55 for Belgium') },
    ],
    sections: [
      {
        h: t('İki radar', 'Two radars'),
        p: [
          t(
            'Kulenin arkasındaki arama radarı saniyede bir tur döner ve yaklaşık 15 km çevreyi tarar. Araç yürürken de çalışır, kullanılmadığında arkaya yatırılır. Nişancı hedefi seçince kulenin önündeki izleme radarı ona döner. Hesaplayıcı uçağın hızından, yolundan ve uzaklığından önlemeyi bulur ve topları çevirir. Namlu uçlarındaki ölçücü her merminin çıkış hızını ölçer, çünkü namlu ısındıkça bu hız değişir. Radar bozulursa ya da susması gerekirse hedef iki periskopla izlenir.',
            'The search radar at the rear of the turret turns once a second and sweeps about 15 km around the vehicle. It works on the move too, and folds down when it is not needed. When the gunner picks a target, the tracking radar at the front of the turret turns to it. The computer works out the lead from the aircraft’s speed, course and range and lays the guns. Gauges at the muzzles measure the speed of every shell, because it changes as the barrels heat up. If the radar fails or has to stay silent, the target is followed through two periscopes.',
          ),
        ],
      },
      {
        h: t('Topların yeri', 'Where the guns sit'),
        p: [
          t(
            'Toplar kulenin içinde değil, iki yanındadır. Her birinin 320 mermisi, kulenin gövdenin içinde kalan alt bölümündeki kendi deposunda durur; depoyu mürettebattan contalı kapaklar ayırır. Zırhlı hedefler için ayrılan 20 mermi topun dış yanındaki zırhsız kutudadır, nişancı bir düğmeyle birinden ötekine geçer. Alışkın bir mürettebat aracı yaklaşık 15 dakikada doldurur, acemilerin işi bir saati bulur.',
            'The guns are not inside the turret but on its two sides. The 320 rounds of each sit in a magazine of its own in the lower part of the turret, down inside the hull, and sealed covers separate it from the crew. The 20 rounds kept for armoured targets are in an unarmoured box on the outer side of the gun, and the gunner changes from one kind to the other with a switch. A practised crew reloads the vehicle in about 15 minutes; beginners may need an hour.',
          ),
        ],
      },
      {
        h: t('Kısa diziler', 'Short bursts'),
        p: [
          t(
            'İki top sırayla ateş eder; böylece mermiler hedefin çevresinde sıklaşır. Uçağa karşı olağan dizi top başına en çok 12 mermidir. 640 mermi genellikle 25’ten fazla hedefe yeter; hiç durmadan atılsa 40 saniyeden kısa sürede biterdi. Kule 4 saniyede tam tur döner, toplar 2 saniyede 90° kalkar ve −10° ile +85° arasında hareket eder.',
            'The two guns fire in turn, which packs the shells more closely around the target. The normal burst against an aircraft is at most 12 rounds per gun. The 640 rounds are usually enough for more than 25 targets; fired without a pause they would be gone in under 40 seconds. The turret makes a full turn in 4 seconds, and the guns rise through 90° in 2 seconds, moving between −10° and +85°.',
          ),
        ],
      },
      {
        h: t('Sonraki yıllar', 'Later years'),
        p: [
          t(
            'Hollanda’nın araçlarında başka radarlar vardı; Belçika Alman sürümünü aldı. Almanya’nın 420 aracından 225’i lazer uzaklık ölçerle yapıldı, 1985’ten sonra takılanlarla bu sayı 382’yi buldu. Araçların bir bölümü yeni hesaplayıcı ve mermilerle 1A2 düzeyine çıkarıldı. Alman ordusu kalan araçları 2012’de hizmetten çekti; elden çıkarılanların bir bölümü başka ordulara geçti.',
            'The Dutch vehicles had different radars, while Belgium bought the German version. Of Germany’s 420 vehicles 225 were built with a laser rangefinder, and with those fitted from 1985 on the number reached 382. Part of the fleet was brought up to the 1A2 standard with a new computer and new ammunition. The German Army retired its remaining vehicles in 2012; some of those it gave up went to other armies.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Arama radarı gördüğü alçak uçakları karargâha da bildirir. İzleme radarı ve hesaplayıcısı olduğu için nişanı radarsız toplarınkinden çok daha az şaşar. 24 mermilik diziler atar. 640 mermisi sınırlıdır: yakında hedef kalmayınca ya da bitince yenilenir, boş aracın tamamen dolması yaklaşık 15 dakika sürer. 3 km’den yüksekten geçen uçağa ateş edemez.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. Its search radar also reports the low-flying aircraft it sees to headquarters. With a tracking radar and a computer, its aim wanders far less than that of guns without radar. It fires bursts of 24 rounds. Its 640 rounds are limited: they are replenished when no target is near or when they run out, and filling an empty vehicle takes about 15 minutes. It cannot fire at aircraft passing higher than 3 km.',
      ),
    ],
  },
  // XM246: İngilizce Vikipedi (M247 Sergeant York: DIVAD yarışması), Rusça Vikipedi (XM246; Jane's Armour and Artillery 1985-86)
  {
    id: 'xm246',
    name: t('XM246', 'XM246'),
    summary: t(
      'M48A5 tankının gövdesinde iki 35 mm Oerlikon topu ve bir gemi savunma sisteminden uyarlanmış radarlar taşıyan ABD deneme aracı: 1980’de iki örneği denendi, seçilmedi.',
      'A US trials vehicle with two 35 mm Oerlikon cannons and radars adapted from a ship defence system on the M48A5 tank hull: two prototypes were tested in 1980, but it was not chosen.',
    ),
    lead: t(
      'XM246, ABD ordusunun M163’ün yerine radarla ateş eden ve her havada çalışan bir uçaksavar aradığı DIVAD yarışmasının iki finalistinden biridir. Yarışmacılar aynı gövdeyi, M48A5 tankını kullandı. General Dynamics buna yeni bir alüminyum kule yaptı ve iki 35 mm Oerlikon KDA topunu yan yana koydu. Ocak 1978’de rakibi Ford’un XM247’siyle birlikte sözleşme aldı; örnekler Haziran 1980’de Fort Bliss’e geldi. Çoğu kaynağa göre XM246 denemelerde 19, rakibi 9 hedef düşürdü. Yine de 7 Mayıs 1981’de Ford’un aracı seçildi.',
      'The XM246 was one of the two finalists in the DIVAD contest, in which the US Army looked for a radar-directed, all-weather anti-aircraft vehicle to replace the M163. The competitors used the same hull, that of the M48A5 tank. General Dynamics built a new aluminium turret for it and mounted two 35 mm Oerlikon KDA cannons side by side. It won a contract in January 1978 together with its rival, Ford’s XM247, and the prototypes reached Fort Bliss in June 1980. By most accounts the XM246 shot down 19 targets in the trials against 9 for its rival. Ford’s vehicle was chosen all the same, on 7 May 1981.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('General Dynamics', 'General Dynamics') },
      { k: KV.service, v: t('Hizmete girmedi (denemeler 1980)', 'Never entered service (trials in 1980)') },
      { k: KV.chassis, v: t('M48A5 Patton', 'M48A5 Patton') },
      { k: KV.gun, v: t('İki 35 mm Oerlikon KDA L/90', 'Two 35 mm Oerlikon KDA L/90 cannons') },
      { k: KV.round, v: t('35 × 228 mm', '35 × 228 mm') },
      { k: KV.shell, v: t('Yaklaşık 550 g, tahrip-yakıcı', 'About 550 g, high-explosive incendiary') },
      { k: KV.mv, v: t('Yaklaşık 1.175 m/sn', 'About 1,175 m/s') },
      { k: KV.rate, v: t('İki topta dakikada 1.100', '1,100 rounds per minute from both guns') },
      { k: KV.ammo, v: t('600 mermi', '600 rounds') },
      { k: KV.engine, v: t('Continental AVDS-1790-2D, V12 dizel (750 bg)', 'Continental AVDS-1790-2D V12 diesel (750 hp)') },
      { k: KV.sight, v: t('Phalanx’tan uyarlanan arama ve izleme radarı, hesaplayıcı, gündüz ve gece nişangâhı', 'Search and tracking radars adapted from Phalanx, computer, day and night sights') },
      { k: KV.crew, v: t('3', '3') },
      { k: KV.built, v: t('2 örnek', '2 prototypes') },
    ],
    sections: [
      {
        h: t('Gemiden tanka', 'From ship to tank'),
        p: [
          t(
            'Şirket, savaş gemilerini yakından koruyan Phalanx sistemini de yapıyordu; aracın radarları ve hesaplayıcısı ondan uyarlandı. Arama radarı, kulenin arkasındaki boynun üstünde duran mantar biçimli kılıfın içinde döner; sağ öndeki büyük küre izleme radarını örter. Sol öndeki pencereli kutuda dengeli nişangâh vardır: radar kullanılamazsa nişancı hedefi onunla izler, uzaklığı lazerle ölçer. Nişangâhı sarsıntıdan koruyan düzen o yıllarda denenen XM1 tankından alındı.',
            'The company also built Phalanx, the system that protects warships at close range, and the vehicle’s radars and computer were adapted from it. The search radar turns inside the mushroom-shaped cover on the neck at the back of the turret; the large ball at the right front covers the tracking radar. The box with the window at the left front holds the stabilised sight: if the radar cannot be used, the gunner follows the target with it and measures the range with a laser. The equipment that keeps the sight steady came from the XM1 tank, which was being tested in those years.',
          ),
        ],
      },
      {
        h: t('Ortada iki top', 'Two guns in the middle'),
        p: [
          t(
            'Aynı topu kullanan Gepard onları kulenin iki yanına koyar; XM246’da ikisi kulenin ortasında, tek beşikte ve birbirine yakındır. Birlikte dakikada 1.100 mermi atarlar; 600 mermi aralıksız ateşte yarım dakikadan biraz fazla yeter. Mermilerin tapası çarpmalıdır, hedefi vurmaları gerekir. Ford’un aracı ise daha yavaş atan iki 40 mm topla, uçağın yakınından geçerken patlayan mermiler kullanıyordu.',
            'The Gepard, which uses the same gun, carries them on the sides of its turret; on the XM246 the two sit close together in the middle, in a single cradle. Together they fire 1,100 rounds a minute, and the 600 rounds last a little over half a minute of continuous fire. The shells have contact fuzes and must hit the target. Ford’s vehicle had two slower-firing 40 mm guns with shells that burst when they passed close to an aircraft.',
          ),
        ],
      },
      {
        h: t('Seçilmeyen araç', 'The vehicle that was not chosen'),
        p: [
          t(
            'Denemelerde iki araç birlikte iki F-86, beş UH-1 helikopteri ve yirmi bir küçük hedef uçağı düşürdü. Seçilen araç M247 Sergeant York adını aldı. Radarı helikopterleri ağaçlardan ayırmakta zorlandı, tepki süresi uzun çıktı ve program 1985’te iptal edildi. Ordu M163’lerle devam etti.',
            'In the trials the two vehicles together shot down two F-86s, five UH-1 helicopters and twenty-one small target drones. The chosen vehicle was named the M247 Sergeant York. Its radar had trouble telling helicopters from trees and its reaction time proved long, and the programme was cancelled in 1985. The Army carried on with the M163.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Arama radarı 40 km’ye dek alçaktan gelen uçakları görüp karargâha bildirir; yüksekten uçanlar huzmesinin üstünde kalır. İzleme radarı ve hesaplayıcısıyla 24 mermilik isabetli diziler atar. 600 mermisi yakında hedef kalmayınca ya da bitince yenilenir. 3 km’den yüksekten geçen uçağa ateş edemez.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. Its search radar sees low-flying aircraft out to 40 km and reports them to headquarters; those flying high stay above its beam. With its tracking radar and computer it fires accurate bursts of 24 rounds. Its 600 rounds are replenished when no target is near or when they run out. It cannot fire at aircraft passing higher than 3 km.',
      ),
    ],
  },
  // Chaparral: designation-systems.net (MIM-72; A. Parsch), afvdatabase.com (M730), İngilizce Vikipedi (M48 Chaparral), FAS
  {
    id: 'chaparral',
    name: t('M48 Chaparral (MIM-72C)', 'M48 Chaparral (MIM-72C)'),
    summary: t(
      'Sidewinder’dan geliştirilmiş dört ısı güdümlü füze taşıyan paletli ABD hava savunma aracı: 1969’da hizmete girdi, önden de görebilen MIM-72C füzesi 1978’de geldi.',
      'A tracked US air-defence vehicle with four heat-seeking missiles developed from the Sidewinder: it entered service in 1969, and the MIM-72C missile, which can also see an aircraft from the front, followed in 1978.',
    ),
    lead: t(
      'Chaparral, radar güdümlü Mauler sistemi gecikince bulunan hızlı bir çözümdür. ABD ordusu 1963’te donanmanın AIM-9D Sidewinder füzesinin yerden atılıp atılamayacağını inceledi, 1965’te programı başlattı. Füzeler, M730 paletli taşıyıcının arkasındaki dönen rampadan atılır; nişancı rampanın ortasındaki kabinde oturur. İlk tabur Mayıs 1969’da kuruldu. Yakını M163 Vulcan, daha uzağı Chaparral korurdu.',
      'Chaparral was a quick answer to the delays of the radar-guided Mauler system. In 1963 the US Army studied whether the Navy’s AIM-9D Sidewinder could be fired from the ground, and in 1965 it started the programme. The missiles are fired from a rotating launcher on the back of the M730 tracked carrier, with the gunner sitting in a cab in the middle of the launcher. The first battalion was formed in May 1969. The M163 Vulcan covered the close range and Chaparral the longer range.',
    ),
    facts: [
      { k: KV.country, v: t('ABD', 'United States') },
      { k: KV.maker, v: t('Ford Aeronutronic (füze), FMC (taşıyıcı)', 'Ford Aeronutronic (missile), FMC (carrier)') },
      { k: KV.service, v: t('Mayıs 1969; MIM-72C füzesi Kasım 1978; M730A2 1986', 'May 1969; MIM-72C missile November 1978; M730A2 1986') },
      { k: KV.chassis, v: t('M730A2 (M113 ailesinden paletli taşıyıcı)', 'M730A2 (tracked carrier of the M113 family)') },
      { k: KV.launcher, v: t('M54A2: dört füze, 360° döner, −9° ile +90° arasında kalkar', 'M54A2: four missiles, turns through 360°, elevates from −9° to +90°') },
      { k: KV.missile, v: t('MIM-72C, 2,9 m, 86 kg', 'MIM-72C, 2.9 m, 86 kg') },
      { k: KV.seeker, v: t('Isı güdümlü; hedefi her yönden görür', 'Heat-seeking; sees the target from every side') },
      { k: KV.warhead, v: t('M250, parça tesirli, yaklaşık 12 kg', 'M250 blast-fragmentation, about 12 kg') },
      { k: KV.zone, v: t('500–6.000 m uzaklık, 15–3.000 m yükseklik', '500–6,000 m range, 15–3,000 m altitude') },
      { k: KV.ammo, v: t('4 rampada, 8 yedek', '4 on the launcher, 8 spare') },
      { k: KV.engine, v: t('General Motors 6V53T, turbolu V6 dizel (275 bg)', 'General Motors 6V53T, turbocharged V6 diesel (275 hp)') },
      { k: KV.sight, v: t('Yansıtmalı nişangâh ve ısı görüşü; araçta radar yok', 'Reflector sight and thermal sight; no radar on the vehicle') },
      { k: KV.crew, v: t('5', '5') },
      { k: KV.built, v: t('Yaklaşık 800; 500 kadarı M730A2’ye çevrildi', 'About 800, of which about 500 were converted to M730A2') },
    ],
    sections: [
      {
        h: t('Yerden atılan Sidewinder', 'A Sidewinder from the ground'),
        p: [
          t(
            'Uçaktan atılan füze uçağın hızıyla yola çıkar, yerden atılan ise sıfırdan hızlanır. Bu yüzden sürükleme azaltıldı: dört kuyruk kanadının ikisi ince ve sabittir; uçuşta yuvarlanmayı yavaşlatan çarklar yalnız öbür ikisindedir. Motoru AIM-9D’ninkiyle hemen hemen aynıdır ve yaklaşık 5 saniye yanar.',
            'A missile fired from an aircraft starts out with the aircraft’s speed, but one fired from the ground has to accelerate from nothing. Its drag was therefore reduced: two of the four tail fins are thin and fixed, and only the other two carry the small wheels that slow its roll in flight. The motor is nearly the same as the AIM-9D’s and burns for about 5 seconds.',
          ),
        ],
      },
      {
        h: t('Önden de gören başlık', 'A seeker that sees from the front'),
        p: [
          t(
            'İlk füze MIM-72A yalnız uçağın sıcak egzozunu, yani arkasını görebiliyordu; yaklaşan uçağa atılamıyordu. MIM-72C’nin yeni başlığı uçağı her yönden görür. Yakınlık tapası ve savaş başlığı, iptal edilen Mauler için geliştirilen parçalardan uyarlandı. Füze 1976’dan 1981’e dek üretildi.',
            'The first missile, the MIM-72A, could see only an aircraft’s hot exhaust, that is, its tail, and could not be fired at one coming towards it. The new seeker of the MIM-72C sees an aircraft from every side. Its proximity fuze and warhead were adapted from parts developed for the cancelled Mauler. The missile was built from 1976 to 1981.',
          ),
        ],
      },
      {
        h: t('Nişancının işi', 'The gunner’s job'),
        p: [
          t(
            'Araçta arama radarı yoktur. Uyarı ayrı bir radardan (AN/MPQ-49) gelir; nişancı rampayı o yöne çevirir, uçağı gözüyle bulur ve füzenin başlığı hedefi görünce ateş eder. Dört füze bitince alttaki yedekler elle takılır. 1984’te gece ve kötü hava için bir ısı görüşü eklendi. Ağırlaşan rampa yüzünden taşıyıcıya da 1986’da turbolu, daha güçlü bir motor takıldı ve burnundaki vinç kaldırıldı; oyundaki model bu son sürümdür (M730A2). ABD ordusu aracı 1990’larda hizmetten çekti.',
            'The vehicle has no search radar. The warning comes from a separate radar (AN/MPQ-49); the gunner turns the launcher in that direction, finds the aircraft by eye and fires once the missile’s seeker sees the target. When the four missiles are gone, the spares stored below are loaded by hand. A thermal sight for night and bad weather was added in 1984. Because the launcher had grown heavier, the carrier was given a stronger turbocharged engine in 1986 and lost the winch on its nose; the model in the game is this last version (M730A2). The US Army retired the vehicle in the 1990s.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç bataryanın bir yuvasında, toprak setin içinde durur. Füzesinin başlığı jeti arkadan çok uzaktan, önden ancak 3–4 km’den görür; pervaneli uçağın izi daha zayıftır. Araç bir seferde tek füze atar ve sonucunu bekler; üstüne füze giden uçağa ikinci bir füze atılmaz. Flare füzeyi şaşırtabilir. Dört füze bitince yenilenmesi yaklaşık beş dakika sürer. Hava üssü başına en çok iki füzeli araç olabilir.',
        'In the game the vehicle sits in a battery’s gun pit behind an earth berm. Its missile’s seeker sees a jet from far away behind it, but only from 3–4 km head-on; a propeller aircraft leaves a weaker trace. The vehicle fires one missile at a time and waits for the result, and no second missile is fired at an aircraft that already has one on its way. Flares can fool the missile. Once the four are gone, reloading takes about five minutes. There can be at most two missile vehicles per airbase.',
      ),
    ],
  },
  // Strela-10M: ausairpower.net (9K35; C. Kopp), İngilizce ve Almanca Vikipedi (9K35 Strela-10), weaponsystems.net, tank-afv.com
  {
    id: 'strela10',
    name: t('9K35M Strela-10M', '9K35M Strela-10M'),
    summary: t(
      'MT-LB paletli taşıyıcısında dört ısı güdümlü füze taşıyan Sovyet hava savunma aracı: 1976’da hizmete giren Strela-10’un bu sürümü Doğu Alman ordusunda da kullanıldı.',
      'A Soviet air-defence vehicle with four heat-seeking missiles on the MT-LB tracked carrier: this version of the Strela-10, which entered service in 1976, was also used by the East German army.',
    ),
    lead: t(
      'Strela-10, tekerlekli BRDM-2 üstündeki Strela-1’in yerini alan, tank ve piyade birliklerini alçaktan gelen uçaklara karşı koruyan bir füze aracıdır. Çalışmalar 1969’da başladı. 1973–1974 denemelerinde füzenin isabeti ve aracın güvenilirliği yetersiz bulundu, hizmete giriş 1976’ya kaldı. MT-LB gövdesi öncekinden geniştir: yedek füzeler de araçta taşınır. Strela-10M sürümü, uçuş yolunu daha iyi denetleyen 9M37M füzesini atar.',
      'The Strela-10 is a missile vehicle that replaced the Strela-1 on its wheeled BRDM-2, protecting tank and infantry units from low-flying aircraft. Work began in 1969. In the trials of 1973–1974 the missile’s accuracy and the vehicle’s reliability were found wanting, which delayed its entry into service until 1976. The MT-LB hull is roomier than its predecessor, so spare missiles travel in the vehicle too. The Strela-10M fires the 9M37M missile, which controls its flight path better.',
    ),
    facts: [
      { k: KV.country, v: t('Sovyetler Birliği', 'Soviet Union') },
      { k: KV.maker, v: t('KB Toçmaş', 'KB Tochmash') },
      { k: KV.service, v: t('Strela-10: 1976; 9M37M füzesi: 1979', 'Strela-10: 1976; 9M37M missile: 1979') },
      { k: KV.chassis, v: t('MT-LB (yüzer, paletli)', 'MT-LB (amphibious, tracked)') },
      { k: KV.launcher, v: t('Dört füze kabı; 360° döner, −5° ile +80° arasında kalkar', 'Four missile containers; turns through 360°, elevates from −5° to +80°') },
      { k: KV.missile, v: t('9M37M, 2,2 m, yaklaşık 40 kg', '9M37M, 2.2 m, about 40 kg') },
      { k: KV.seeker, v: t('Isı güdümlü; yedek olarak gökle karşıtlığa bakan ikinci kanal', 'Heat-seeking, with a back-up channel that follows the target’s contrast against the sky') },
      { k: KV.warhead, v: t('3–3,5 kg', '3–3.5 kg') },
      { k: KV.zone, v: t('800–5.000 m uzaklık, 25–3.500 m yükseklik', '800–5,000 m range, 25–3,500 m altitude') },
      { k: KV.engine, v: t('YaMZ-238, V8 dizel (240 bg)', 'YaMZ-238 V8 diesel (240 hp)') },
      { k: KV.sight, v: t('Optik nişangâh ve yalnız uzaklığı ölçen 9S86 radarı', 'Optical sight and the 9S86 range-only radar') },
      { k: KV.crew, v: t('3', '3') },
    ],
    sections: [
      {
        h: t('Kaptan atılan füze', 'A missile fired from its container'),
        p: [
          t(
            'Füzeler oluklu kaplarda taşınır ve doğrudan bu kaplardan atılır. Kaplar ikişer ikişer iki kolun üstündedir; aralarındaki küçük radar hedefin uzaklığını ölçer ve füzenin yetişip yetişemeyeceğini gösterir. Kule saniyede 100° döner. Hedefin bulunmasından ateşe dek yaklaşık 8,5 saniye geçer. Yeniden doldurma yaklaşık 3 dakika sürer.',
            'The missiles travel in ribbed containers and are fired straight from them. The containers sit in pairs on two arms, and the small radar between them measures the distance to the target and shows whether the missile can reach it. The turret turns at 100° a second. About 8.5 seconds pass from finding the target to firing. Reloading takes about 3 minutes.',
          ),
        ],
      },
      {
        h: t('Doğu Alman ordusunda', 'In the East German army'),
        p: [
          t(
            'Doğu Alman ordusu da bu aracı kullandı. Almanya birleşince 36 araç devralındı, ama birleşik Alman ordusunda hizmete girmedi.',
            'The East German army used this vehicle as well. When Germany was reunited 36 vehicles were taken over, but they did not enter service with the united German army.',
          ),
        ],
      },
    ],
    inGame: [
      t(
        'Oyunda araç Alman bataryasının bir yuvasında, toprak setin içinde durur. Füzesinin başlığı jeti arkadan uzaktan, önden ancak yaklaşık 3 km’den görür; pervaneli uçağın izi daha zayıftır. Araç bir seferde tek füze atar ve sonucunu bekler; üstüne füze giden uçağa ikinci bir füze atılmaz. 800 m’den yakındaki uçağa atamaz. Flare füzeyi şaşırtabilir. Dört füze bitince yenilenmesi yaklaşık üç dakika sürer. Hava üssü başına en çok iki füzeli araç olabilir.',
        'In the game the vehicle sits in a German battery’s gun pit behind an earth berm. Its missile’s seeker sees a jet from far away behind it, but only from about 3 km head-on; a propeller aircraft leaves a weaker trace. The vehicle fires one missile at a time and waits for the result, and no second missile is fired at an aircraft that already has one on its way. It cannot fire at an aircraft closer than 800 m. Flares can fool the missile. Once the four are gone, reloading takes about three minutes. There can be at most two missile vehicles per airbase.',
      ),
    ],
  },
];
