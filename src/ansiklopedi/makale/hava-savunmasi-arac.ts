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
const MAXSON_SIGHT = t('Yansıtmalı nişangâh (Mk 9 ya da M18); radar ve hesaplayıcı yok', 'Reflector sight (Mk 9 or M18); no radar or predictor');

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
];
