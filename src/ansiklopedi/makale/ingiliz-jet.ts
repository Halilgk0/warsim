// İngiliz jetleri, 1954–1965 (Venom FB.4, Hunter F.6, Javelin FAW.9, Scimitar F.1, Lightning F.6, Buccaneer S.2): ansiklopedi makaleleri
// (biçim ../tur.ts). Kaynaklar: en.wikipedia (de Havilland Venom, Hawker Hunter, Gloster Javelin, Supermarine Scimitar, English Electric
// Lightning, Blackburn Buccaneer, Firestreak, Red Top, SRAAM), de Havilland Museum (Venom FB.4), all-aero.com (Venom).

import { K, t, type Article } from '../tur';

export const VENOM: Article = {
  id: 'venomfb4',
  summary: t(
    'Vampire’ın daha ince kanatlı, daha güçlü motorlu kardeşi: hafif, çok hızlı tırmanan ve dar dönen bir avcı-bombardıman uçağı.',
    'The Vampire’s brother with a thinner wing and a stronger engine: a light fighter-bomber that climbs very fast and turns tightly.',
  ),
  lead: t(
    'Venom, de Havilland’ın Vampire’dan geliştirdiği tek motorlu jettir. Kısa gövdesinin arkasında iki ince kiriş kuyruğu taşır; egzoz ikisinin arasından çıkar. Kanadı Vampire’ınkinden ince, motoru çok daha güçlüdür, bu yüzden daha hızlı uçar ve yüksekte daha rahattır. FB.4 Kraliyet Hava Kuvvetleri için yapılan son tek kişilik sürümdür: fırlatma koltuğu, hidrolik kanatçıkları ve yeni kuyruğu onunla geldi.',
    'The Venom is a single-engined jet that de Havilland developed from the Vampire. Behind its short fuselage two slim booms carry the tail, and the exhaust leaves between them. Its wing is thinner than the Vampire’s and its engine far stronger, so it flies faster and is more at home high up. The FB.4 was the last single-seat version built for the Royal Air Force: it brought an ejection seat, hydraulic ailerons and a new tail.',
  ),
  facts: [
    { k: K.first, v: t('2 Eylül 1949 (ilk örnek); FB.4 29 Aralık 1953', '2 September 1949 (prototype); FB.4 on 29 December 1953') },
    { k: K.service, v: t('1952; FB.4 1955', '1952; the FB.4 in 1955') },
    { k: K.maker, v: t('de Havilland; bir kısmı Fairey’de, İsviçre’de lisansla', 'de Havilland; some by Fairey, and under licence in Switzerland') },
    { k: K.built, v: t('Yaklaşık 1.430 (Sea Venom ve lisansla yapılanlar dahil)', 'About 1,430 (including the Sea Venom and licence production)') },
    { k: K.engine, v: t('de Havilland Ghost 103, 21,6 kN', 'de Havilland Ghost 103, 21.6 kN') },
    { k: K.speed, v: t('1.030 km/sa', '1,030 km/h') },
    { k: K.guns, v: t('4 × 20 mm Hispano Mk V; 8 RP-3 roketi ya da 2 × 1.000 lb bomba', '4 × 20 mm Hispano Mk V; 8 RP-3 rockets or 2 × 1,000 lb bombs') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('12,70 m / 9,70 m', '12.70 m / 9.70 m') },
  ],
  sections: [
    {
      h: t('Vampire’dan incelen kanat', 'A wing thinned from the Vampire'),
      p: [
        t(
          'De Havilland 1948’de Vampire’ı daha ince bir kanat ve yeni Ghost motoruyla yenilemeyi önerdi; uçağın adı önce Vampire FB 8’di. Kanat kalınlığı yüzde 14’ten yüzde 10’a indi, hücum kenarı hafifçe geriye çekildi, firar kenarı düz kaldı. Ön gövde yine ahşaptı. Ortaya çıkan uçak dışarıdan Vampire’a benzese de neredeyse baştan çizilmişti ve Venom adını aldı.',
          'In 1948 de Havilland proposed renewing the Vampire with a thinner wing and the new Ghost engine; at first the aircraft was called the Vampire FB 8. The wing went from 14 to 10 per cent thickness, its leading edge was swept back slightly and its trailing edge stayed straight. The front fuselage was still made of wood. The result looked like a Vampire from outside, but it had been drawn almost from scratch and was given the name Venom.',
        ),
        t(
          'Kanat uçlarındaki yakıt tankları Venom’un imzasıdır. Savaşta da atılmaz, dövüşü bozmaz; tersine, takılıyken uçak daha çabuk yuvarlanır. Ghost motoru patlayıcı fişekle çalıştırılır. Venom baştan geçici bir çözüm olarak düşünülmüştü: asıl beklenen uçak Hawker Hunter’dı.',
          'The fuel tanks on its wing tips are the Venom’s signature. They stay on in combat and do no harm in a fight; the aircraft even rolls faster with them fitted. The Ghost engine is started with an explosive cartridge. The Venom was meant as a stopgap from the start: the aircraft everyone was waiting for was the Hawker Hunter.',
        ),
      ],
    },
    {
      h: t('Sıcak ülkelerden Alplere', 'From hot countries to the Alps'),
      p: [
        t(
          'Kraliyet Hava Kuvvetleri tek kişilik Venom’ları İngiltere’de değil, Almanya’da, Kıbrıs’ta, Orta Doğu’da ve Uzak Doğu’da tuttu; güçlü motor en çok sıcak havada işe yarıyordu. Ağustos 1955’te dört Venom Irak’tan Güney Afrika’ya gidip döndü, yaklaşık 16.000 kilometre uçtu. 1956’daki Süveyş harekâtında Kıbrıs’tan kalkan Venom’lardan yalnız biri kaybedildi.',
          'The Royal Air Force kept its single-seat Venoms not in Britain but in Germany, Cyprus, the Middle East and the Far East; the strong engine helped most in hot air. In August 1955 four Venoms flew from Iraq to South Africa and back, about 16,000 kilometres. In the Suez operation of 1956 only one of the Venoms flying from Cyprus was lost.',
        ),
        t(
          'En uzun ömrü İsviçre’de oldu. İsviçreliler uçağı kendileri de üretti, gövdesini güçlendirip ömrünü iki katından fazla uzattı ve son Venom’larını 1983’te emekliye ayırdı.',
          'It lived longest in Switzerland. The Swiss built the aircraft themselves, strengthened it until it lasted more than twice as long, and retired their last Venoms in 1983.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda İngiltere’nin hafif jetidir: güçlü motoru küçük gövdesini saniyede yaklaşık 45 metre tırmandırır, geniş kanadıyla dönüş savaşında F-84G ve F-80’in içinden döner. Kanadı ince olsa da neredeyse düzdür; azami hızı 1.030 km/sa’te kalır ve MiG-15 uzaklaşmak isterse yetişemez.',
      'In the game it is Britain’s light jet: its strong engine lifts the small airframe at about 45 metres a second, and with its broad wing it turns inside the F-84G and the F-80. The wing is thin but almost straight, so its top speed stays at 1,030 km/h and a MiG-15 that wants to leave cannot be caught.',
    ),
    t(
      'Burnunun altında dört 20 mm topu, top başına 150 mermisi vardır. Kanat ucu tankları hep takılıdır, yakıtı uçağın kendi yakıtından sayılır. Yer hedefine sekiz RP-3 roketi ya da iki 1.000 lb bomba taşır. Radarı, füzesi, flare ve chaff kutusu yoktur.',
      'It has four 20 mm cannon under the nose with 150 rounds each. The wingtip tanks are always fitted, and their fuel counts as the aircraft’s own. Against ground targets it takes eight RP-3 rockets or two 1,000 lb bombs. It has no radar, no missiles and no flare or chaff dispensers.',
    ),
  ],
};

export const HUNTER: Article = {
  id: 'hunterf6',
  summary: t(
    'İngiltere’nin en çok sevilen jet avcısı: temiz çizgiler, dengeli kumandalar ve burnun altında dört 30 mm top.',
    'Britain’s best-loved jet fighter: clean lines, well-balanced controls and four 30 mm cannon under the nose.',
  ),
  lead: t(
    'Hunter, Sydney Camm’ın ekibinin Rolls-Royce Avon motorunun çevresine çizdiği ok kanatlı gündüz avcısıdır. Ses hızının hemen altında uçar, hafif bir dalışta onu aşar. 1953’te ilk örneği dünya hız rekorunu kırdı; sonraki yıllarda yirmiden fazla ülkeye satıldı ve son örnekleri altmış yıl sonra hâlâ uçuyordu. F.6, daha güçlü Avon motoru, hücum kenarındaki çıkıntı ve dört askısıyla avcı sürümlerin sonuncusudur.',
    'The Hunter is a swept-wing day fighter drawn by Sydney Camm’s team around the Rolls-Royce Avon engine. It flies just below the speed of sound and passes it in a shallow dive. In 1953 the first prototype broke the world air speed record; in the years that followed the type was sold to more than twenty countries, and the last ones were still flying sixty years later. The F.6, with a stronger Avon, a dogtooth on the leading edge and four pylons, was the last of the fighter versions.',
  ),
  facts: [
    { k: K.first, v: t('20 Temmuz 1951 (ilk örnek)', '20 July 1951 (prototype)') },
    { k: K.service, v: t('1954; F.6 1956', '1954; the F.6 in 1956') },
    { k: K.designer, v: t('Sydney Camm', 'Sydney Camm') },
    { k: K.maker, v: t('Hawker; Belçika ve Hollanda’da lisansla', 'Hawker; under licence in Belgium and the Netherlands') },
    { k: K.built, v: t('1.972 (bütün sürümler)', '1,972 (all versions)') },
    { k: K.engine, v: t('Rolls-Royce Avon 207, 45,1 kN', 'Rolls-Royce Avon 207, 45.1 kN') },
    { k: K.speed, v: t('1.150 km/sa, deniz seviyesinde', '1,150 km/h at sea level') },
    { k: K.guns, v: t('4 × 30 mm ADEN; dört askıda 3.350 kg’a dek bomba, roket ve tank', '4 × 30 mm ADEN; up to 3,350 kg of bombs, rockets and tanks on four pylons') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('10,26 m / 13,98 m', '10.26 m / 13.98 m') },
  ],
  sections: [
    {
      h: t('Topları tek parçada değişen avcı', 'The fighter that changed its guns in one piece'),
      p: [
        t(
          'Dört 30 mm ADEN topu ve bütün mermileri burnun altında tek bir kutudadır. Uçak inince kutu indirilir, dolusu takılır, namlular yerinde kalır; böylece Hunter kısa sürede yeniden havalanırdı. Boş kovanlar uçağın altına çarpıp zarar verdiği için kokpitin altına iki kabarık kutu eklendi. Yer ekipleri bunlara dönemin ünlü bir oyuncusunun adını verdi: Sabrina.',
          'The four 30 mm ADEN cannon and all their ammunition sit in a single pack under the nose. When the aircraft landed, the pack was lowered and a full one fitted while the barrels stayed in place, so a Hunter was soon in the air again. Because the spent links struck and damaged the belly, two bulges were added under the cockpit to collect them. The ground crews named them after a famous actress of the day: Sabrina.',
        ),
        t(
          'İlk sürümlerin iki derdi vardı: top atılırken motor duraklıyor, yakıt çabuk bitiyordu. Yeniden tasarlanan Avon 200 serisi ilkini, kanattaki ek depolar ve dış tanklar ikincisini çözdü. F.6’nın kanadındaki “köpek dişi” çıkıntı ise sert dönüşte burnun kendiliğinden kalkmasını önler.',
          'The first versions had two troubles: the engine surged when the guns were fired, and the fuel ran out quickly. The redesigned Avon 200 series cured the first, extra tanks in the wing and drop tanks the second. The dogtooth on the F.6’s wing keeps the nose from rearing up by itself in a hard turn.',
        ),
      ],
    },
    {
      h: t('Yirmi iki uçakla takla', 'Twenty-two in a loop'),
      p: [
        t(
          '7 Eylül 1953’te Neville Duke, kırmızıya boyanmış ilk örnekle saatte 1.171 kilometreye çıkıp dünya hız rekorunu kırdı. Rekor üç haftadan az dayandı ve bir başka İngiliz uçağına, Supermarine Swift’e geçti. 111. Filo’nun siyah Hunter’larla uçan gösteri takımı Kara Oklar, yirmi iki uçakla aynı anda takla atarak bugün de anılan bir rekor bıraktı.',
          'On 7 September 1953 Neville Duke took the red-painted first prototype to 1,171 kilometres an hour and broke the world air speed record. The record lasted less than three weeks before another British aircraft, the Supermarine Swift, took it. The Black Arrows, the display team of No. 111 Squadron with its black Hunters, left a record that is still remembered: twenty-two aircraft looping together.',
        ),
        t(
          'Lightning gelince Hunter önleme görevini bıraktı, ama emekli olmadı: kanadı güçlendirilen uçaklar yer hedeflerine çevrildi. İsviçre, Hindistan, Ürdün, Irak ve daha birçok ülke onu on yıllarca kullandı. İsviçre’nin gösteri takımı Patrouille Suisse 1994’e dek Hunter’la uçtu.',
          'When the Lightning arrived the Hunter gave up interception, but it did not retire: aircraft with strengthened wings were turned to ground attack. Switzerland, India, Jordan, Iraq and many others used it for decades. The Swiss display team, the Patrouille Suisse, flew Hunters until 1994.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda İngiltere’nin temel jet avcısıdır: alçakta 1.150 km/sa’e çıkar, hızlı tırmanır, çabuk yuvarlanır. Dört 30 mm topu saniyede yaklaşık 80 mermi atar; isabetli kısa bir seri çoğu uçağı düşürür. Burnundaki küçük radar hedefin uzaklığını nişangâha verir, böylece uzaktan daha isabetli ateş eder. Art yakıcısı yoktur.',
      'In the game it is Britain’s main jet fighter: it reaches 1,150 km/h low down, climbs fast and rolls quickly. Its four 30 mm cannon fire about 80 rounds a second, and a short burst on target brings down most aircraft. A small radar in the nose feeds the range to the gunsight, so it is more accurate from far away. It has no afterburner.',
    ),
    t(
      'Dört askısına bomba, Matra 155 roket kutuları ya da yakıt tankı takılır. SRAAM araştırılınca iç askılara ikişer füze borusu gelir; Hunter bu kısa menzilli ısı güdümlü füzeyi gerçekte yalnız denemelerde attı. Özelleştirme bölümünde Kara Oklar’ın siyah boyası vardır.',
      'Its four pylons take bombs, Matra 155 rocket pods or fuel tanks. Once the SRAAM has been researched, the inner pylons carry two missile tubes each; in reality the Hunter fired this short-range heat-seeking missile only in trials. The black paint of the Black Arrows is available under customisation.',
    ),
  ],
};

export const JAVELIN: Article = {
  id: 'javelin9',
  summary: t(
    'Geceye ve kötü havaya göre yapılmış iki kişilik delta kanatlı önleme uçağı; kanat altında dört ısı güdümlü füze taşır.',
    'A two-seat delta-winged interceptor built for night and bad weather, with four heat-seeking missiles under its wings.',
  ),
  lead: t(
    'Javelin, Kraliyet Hava Kuvvetleri’nin baştan her hava koşulu için tasarlanmış ilk önleme uçağıdır; öncekiler gündüz avcılarından çevrilmişti. İri delta kanadı onu yüksekte taşır, kuyruğunun tepesindeki ikinci delta yavaş inişi kolaylaştırır. Önde pilot, arkada radarı kullanan seyrüseferci oturur. FAW.9, art yakıcılı Sapphire motorları ve Firestreak füzeleriyle serinin son önleme sürümüdür.',
    'The Javelin was the first interceptor the Royal Air Force had that was designed from the outset for all weathers; earlier ones had been converted from day fighters. Its big delta wing carries it high up, and a second delta on top of the fin makes slow landings easier. The pilot sits in front and the navigator, who works the radar, behind. The FAW.9, with reheated Sapphire engines and Firestreak missiles, was the last interceptor version of the line.',
  ),
  facts: [
    { k: K.first, v: t('26 Kasım 1951 (ilk örnek)', '26 November 1951 (prototype)') },
    { k: K.service, v: t('Şubat 1956; FAW.9 1959', 'February 1956; the FAW.9 in 1959') },
    { k: K.designer, v: t('Richard Walker', 'Richard Walker') },
    { k: K.maker, v: t('Gloster; bir kısmı Armstrong Whitworth’te', 'Gloster; some by Armstrong Whitworth') },
    { k: K.built, v: t('Yaklaşık 435 (118’i sonradan FAW.9’a çevrildi)', 'About 435 (118 of them later rebuilt as the FAW.9)') },
    { k: K.engine, v: t('2 × Armstrong Siddeley Sapphire 7R, 48,9 kN, art yakıcıyla 54,7 kN', '2 × Armstrong Siddeley Sapphire 7R, 48.9 kN, 54.7 kN with reheat') },
    { k: K.speed, v: t('1.140 km/sa', '1,140 km/h') },
    { k: K.guns, v: t('4 × 30 mm ADEN; 4 Firestreak', '4 × 30 mm ADEN; 4 Firestreaks') },
    { k: K.crew, v: t('2', '2') },
    { k: K.size, v: t('15,85 m / 17,30 m', '15.85 m / 17.30 m') },
  ],
  sections: [
    {
      h: t('İki deltalı dev', 'A giant with two deltas'),
      p: [
        t(
          'İstenen uçak gece ve bulutun içinde 12.000 metredeki bir bombardıman uçağını bulup vurabilmeliydi. Gloster yakıtı ve topları çok geniş bir delta kanada, iki motoru ve mürettebatı gövdeye yerleştirdi. Javelin’in kanadı, Batı’nın hizmete giren bütün avcılarınınkinden genişti. Kanadın altında ve üstünde açılan hava frenleri o kadar etkiliydi ki pilotlar çok yüksekten hızla alçalıp hemen inebiliyordu.',
          'The aircraft that had been asked for had to find and hit a bomber at 12,000 metres at night and inside cloud. Gloster put the fuel and the guns into a very broad delta wing and the two engines and the crew into the fuselage. The Javelin’s wing was larger than that of any other Western fighter to enter service. The air brakes above and below it were so effective that pilots could drop quickly from great height and land straight away.',
        ),
        t(
          'Denemeler zor geçti. İlk örnek bir uçuşta titreşimden iki irtifa dümenini de kaybetti; baş pilot Bill Waterton uçağı yatay kuyruğun ayarı ve motor gücüyle yere indirdi, yanan uçaktan uçuş kayıtlarını da aldı ve George Madalyası’yla ödüllendirildi. Kuyruk kanadın arkasındaki ölü havaya girince uçak toparlanamıyordu; bu yüzden pilotu önceden uyaran bir aygıt eklendi.',
          'The trials were hard. On one flight the first prototype lost both elevators to flutter; the chief test pilot Bill Waterton brought it down with the tailplane trim and the engines alone, went back to the burning aircraft for the flight records and was awarded the George Medal. If the tail sank into the dead air behind the wing the aircraft could not recover, so a device was added to warn the pilot in time.',
        ),
      ],
    },
    {
      h: t('Yalnız yüksekte yanan art yakıcı', 'Reheat that only helped high up'),
      p: [
        t(
          'FAW.9’lar yeni yapılmadı: 118 FAW.7’ye FAW.8’in yeni kanat hücum kenarı ve art yakıcılı motorları takıldı. Yakıt pompası yetmediği için art yakıcı yalnız 6.000 metrenin üstünde işe yarıyor, alçakta itkiyi azaltıyordu. Uçakların kırk dördüne havada yakıt almak için uzun bir boru da eklendi.',
          'The FAW.9s were not built new: 118 FAW.7s were given the FAW.8’s new leading edge and reheated engines. Because the fuel pump could not keep up, the reheat was only of use above 6,000 metres and cost thrust lower down. Forty-four of the aircraft also received a long probe for refuelling in the air.',
        ),
        t(
          'Javelin yalnız Kraliyet Hava Kuvvetleri’nde uçtu. Malezya üzerindeki devriyelerde mürettebat çoğu zaman bir motoru kapatıp havada daha uzun kalırdı. Yerini ses hızının iki katına çıkan Lightning aldı ve son Javelin filosu Nisan 1968’de dağıtıldı.',
          'Only the Royal Air Force flew the Javelin. On patrols over Malaysia crews often shut down one engine to stay up longer. The Lightning, which flew at twice the speed of sound, took its place, and the last Javelin squadron was disbanded in April 1968.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Meteor’un ardından gelen ağır önleme uçağıdır: iki motoru ve geniş kanadıyla 16.000 metreye çıkar, bombardıman kutusunun üstünden gelebilir. Burnundaki AI.17 radarı uzaktaki düşmanı gözden önce bulur. Hızı ses altında kalır; iri gövdesi MiG-15 gibi küçük avcılarla dönüş savaşına uygun değildir.',
      'In the game it is the heavy interceptor that follows the Meteor: with two engines and its broad wing it reaches 16,000 metres and can come down on a bomber box from above. The AI.17 radar in its nose finds a distant enemy before the eye does. It stays below the speed of sound, and its big frame is not suited to turning with small fighters like the MiG-15.',
    ),
    t(
      'Firestreak araştırılınca kanat altındaki dört askıya birer füze takılır. Firestreak sıcak egzozu görür: pilot hedefin arkasına geçer, tonu bekler ve ateşler; AIM-9B’den ağır ve uzun menzillidir. Füzeler bitince kanattaki dört 30 mm top kalır. Bomba, flare ve chaff taşımaz.',
      'Once the Firestreak has been researched, each of the four pylons under the wing takes one missile. The Firestreak sees the hot exhaust: the pilot gets behind the target, waits for the tone and fires; it is heavier and reaches further than the AIM-9B. When the missiles are gone the four 30 mm cannon in the wings remain. It carries no bombs, flares or chaff.',
    ),
  ],
};

export const SCIMITAR: Article = {
  id: 'scimitar',
  summary: t(
    'Supermarine’in tasarladığı son uçak: uçak gemisine inen, iki Avon motorlu, ağır yük taşıyan bir donanma jeti.',
    'The last aircraft designed by Supermarine: a twin-Avon naval jet that flew heavy loads from aircraft carriers.',
  ),
  lead: t(
    'Scimitar, Spitfire’ı yapan Supermarine’in baştan sona kendi tasarladığı son uçaktır. Yan yana iki Avon motoru, katlanan ok kanatları ve aşağı sarkan yatay kuyruğu vardır. Avcı olarak başladı, hizmete girdiğinde işi alçaktan saldırıydı. Kraliyet Donanması’nın o güne dek kullandığı en büyük, en ağır ve en güçlü uçaktı; küçük gemilere indirmesi kolay olmadı.',
    'The Scimitar was the last aircraft that Supermarine, the maker of the Spitfire, designed entirely by itself. It has two Avon engines side by side, folding swept wings and a tailplane that droops downwards. It began as a fighter, but by the time it entered service its job was low-level strike. It was the largest, heaviest and most powerful aircraft the Royal Navy had used until then, and it was not easy to land on small carriers.',
  ),
  facts: [
    { k: K.first, v: t('19 Ocak 1956 (ilk örnek), 11 Ocak 1957 (seri üretim)', '19 January 1956 (prototype), 11 January 1957 (production)') },
    { k: K.service, v: t('1958', '1958') },
    { k: K.maker, v: t('Supermarine (Vickers-Armstrongs), South Marston', 'Supermarine (Vickers-Armstrongs), South Marston') },
    { k: K.built, v: t('76', '76') },
    { k: K.engine, v: t('2 × Rolls-Royce Avon 202, 50 kN', '2 × Rolls-Royce Avon 202, 50 kN') },
    { k: K.speed, v: t('1.185 km/sa, deniz seviyesinde', '1,185 km/h at sea level') },
    { k: K.guns, v: t('4 × 30 mm ADEN; 4 × 1.000 lb bomba, roket ya da AIM-9B Sidewinder', '4 × 30 mm ADEN; 4 × 1,000 lb bombs, rockets or AIM-9B Sidewinders') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('11,33 m / 16,84 m', '11.33 m / 16.84 m') },
  ],
  sections: [
    {
      h: t('Tekerleksiz başlayan uçak', 'The aircraft that began without wheels'),
      p: [
        t(
          'Hikâye 1945’te tuhaf bir istekle başladı: iniş takımı olmayan, uçak gemisindeki yumuşak lastik zemine karnının üstüne inecek bir avcı. Supermarine buna göre düz kanatlı, V kuyruklu bir uçak çizdi. Donanma fikrini değiştirince uçağa tekerlek, sonra geri çekik kanat ve olağan bir kuyruk kondu. Her adım ayrı bir deneme uçağıydı; seri üretim ancak 1957’de başladı.',
          'The story began in 1945 with an odd request: a fighter without an undercarriage that would land on its belly on a soft rubber deck aboard a carrier. Supermarine drew a straight-winged aircraft with a V-tail for it. When the navy changed its mind the aircraft was given wheels, then swept wings and a conventional tail. Each step was a separate test aircraft, and production began only in 1957.',
        ),
        t(
          'Scimitar’ın flaplarının üstüne motorlardan alınan basınçlı hava üflenir; hava kanada daha uzun tutunur ve uçak daha yavaş inebilir. Alçakta, çalkantılı havada ağır yükle sert manevra yapacağı için gövdesi çok sağlam kuruldu. Kanat uçlarının genişletilmesi ve yatay kuyruğun aşağı eğilmesi, yüksek hızda burnun kendiliğinden kalkmasını önlemek içindi.',
          'Compressed air taken from the engines is blown over the Scimitar’s flaps; the airflow clings to the wing longer and the aircraft can land more slowly. Because it would manoeuvre hard with heavy loads in rough air low down, its structure was made very strong. The flared wing tips and the downward-sloping tailplane were there to keep the nose from rearing up at high speed.',
        ),
      ],
    },
    {
      h: t('Küçük gemilerde büyük uçak', 'A big aircraft on small ships'),
      p: [
        t(
          '803. Filo Haziran 1958’de uçağa geçti, eylülde HMS Victorious’a çıktı. Dönemin gemileri bu boyda ve bu hızda bir uçak için küçüktü: yapılan 76 Scimitar’ın 39’u kazalarda kayboldu. Önleme işini iki kişilik Sea Vixen yaptığı için Scimitar hep bir saldırı uçağı olarak kaldı.',
          'No. 803 Squadron converted in June 1958 and went aboard HMS Victorious that September. The ships of the time were small for an aircraft of this size and speed: of the 76 Scimitars built, 39 were lost in accidents. Since the two-seat Sea Vixen did the interception, the Scimitar always remained a strike aircraft.',
        ),
        t(
          'Yerine gelen ilk Buccaneer’ların motoru zayıftı; gemiden dolu yakıtla ve ağır yükle birlikte kalkamıyorlardı. Bu yüzden son görevlerinden biri onlara yakıt vermek oldu: Buccaneer az yakıtla kalkıyor, hemen ardından bir Scimitar’dan depolarını dolduruyordu. Donanmanın hizmetinden 1960’ların sonunda ayrıldı.',
          'The first Buccaneers that replaced it had weak engines and could not leave the ship with full fuel and a heavy load together. So one of its last tasks was to refuel them: a Buccaneer took off with little fuel and filled its tanks from a Scimitar straight afterwards. It left naval service at the end of the 1960s.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Attacker’ın ardından gelen ağır avcı-bombardıman uçağıdır: iki motoru yükle bile hızlı tırmandırır, alçakta ses hızına çok yaklaşır. Yavaş uçarken ve inerken üflemeli flaplarını açar. Hava girişlerinin yanında dört 30 mm topu, top başına 160 mermisi vardır.',
      'In the game it is the heavy fighter-bomber that follows the Attacker: its two engines climb fast even with a load, and low down it comes very close to the speed of sound. It lowers its blown flaps in slow flight and for landing. It has four 30 mm cannon beside the air intakes with 160 rounds each.',
    ),
    t(
      'Dört askısına 1.000 lb bombalar, roketler ya da yakıt tankı takılır. AIM-9B araştırılınca ısı güdümlü Sidewinder da taşır: pilot hedefin arkasına yerleşip tonu bekler. Art yakıcısı, flare ve chaff kutusu yoktur.',
      'Its four pylons take 1,000 lb bombs, rockets or fuel tanks. Once the AIM-9B has been researched it also carries the heat-seeking Sidewinder: the pilot settles behind the target and waits for the tone. It has no afterburner and no flare or chaff dispensers.',
    ),
  ],
};

export const LIGHTNING: Article = {
  id: 'lightningf6',
  summary: t(
    'Üst üste iki motoruyla üç dakikadan kısa sürede 11.000 metreye çıkan, ses hızının iki katına ulaşan İngiliz önleme uçağı.',
    'The British interceptor with two engines one above the other: at 11,000 metres in under three minutes, and twice as fast as sound.',
  ),
  lead: t(
    'Lightning, bütünüyle İngiltere’de tasarlanıp üretilen ve ses hızının iki katına çıkan tek avcıdır. İki Avon motoru gövdede yan yana değil üst üste durur; böylece iki motorun itkisi neredeyse tek motorluk bir kesitten çıkar. Pilotları onu uçurmayı “bir rokete binmeye” benzetirdi. F.6, büyük karın deposu ve kanat üstü tanklarıyla serinin en uzağa giden sürümüdür.',
    'The Lightning is the only fighter that was designed and built entirely in Britain and reached twice the speed of sound. Its two Avon engines sit in the fuselage not side by side but one above the other, so the thrust of two engines comes from a cross-section little bigger than one would need. Its pilots compared flying it to “being saddled to a skyrocket”. The F.6, with a large belly tank and tanks above the wings, was the longest-ranged interceptor of the line.',
  ),
  facts: [
    { k: K.first, v: t('4 Ağustos 1954 (P.1), 4 Nisan 1957 (P.1B)', '4 August 1954 (P.1), 4 April 1957 (P.1B)') },
    { k: K.service, v: t('1960; F.6 1960’ların ortasında', '1960; the F.6 in the middle of the decade') },
    { k: K.designer, v: t('Teddy Petter, sonra Frederick Page', 'Teddy Petter, later Frederick Page') },
    { k: K.maker, v: t('English Electric, sonra British Aircraft Corporation', 'English Electric, later the British Aircraft Corporation') },
    { k: K.built, v: t('337 (ilk örneklerle); F.6 yaklaşık 60 (çoğu yeni, kalanı F.3’ten)', '337 (with prototypes); about 60 F.6s (most built new, the rest from F.3s)') },
    { k: K.engine, v: t('2 × Rolls-Royce Avon 301R, 56,4 kN, art yakıcıyla 72,8 kN', '2 × Rolls-Royce Avon 301R, 56.4 kN, 72.8 kN with reheat') },
    { k: K.speed, v: t('2.125 km/sa (Mach 2,0), 11.000 metrede', '2,125 km/h (Mach 2.0) at 11,000 m') },
    { k: K.guns, v: t('2 × 30 mm ADEN (karın deposunun önünde); 2 Red Top ya da 2 Firestreak', '2 × 30 mm ADEN (in the front of the belly tank); 2 Red Tops or 2 Firestreaks') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('10,62 m / 16,84 m', '10.62 m / 16.84 m') },
  ],
  sections: [
    {
      h: t('Üst üste iki motor', 'Two engines, one above the other'),
      p: [
        t(
          'Teddy Petter 1947’de bakanlığa sesten hızlı bir avcı önerdi. Motorları üst üste ve biri öbürünün gerisinde duracak biçimde yerleştirince sürükleme, yan yana duran bir buçuk motorunkine indi. Kanat 60 derece geri çekildi, kuyruk kanadın altına alındı. Devletin araştırma merkezi bunu tehlikeli buldu ve denemek için ayrı bir yavaş uçak yaptırdı; sonuç Petter’ı haklı çıkardı.',
          'In 1947 Teddy Petter proposed a supersonic fighter to the ministry. Placing the engines one above the other, with one further back, brought the drag down to that of one and a half engines side by side. The wing was swept back 60 degrees and the tail set below it. The government research establishment thought this dangerous and had a separate slow aircraft built to try it; the result proved Petter right.',
        ),
        t(
          'Dar gövdede yakıta ve tekerleklere yer kalmadı. Yakıt kanada, flapların içine ve karnın altındaki depoya kondu; ince ana tekerlekler kanat ucuna doğru dışa katlanır. Roland Beamont 25 Kasım 1958’de Lightning’in öncüsü P.1B ile Mach 2’ye çıktı: bir İngiliz uçağı için ilkti.',
          'The narrow fuselage had no room for fuel or wheels. The fuel went into the wing, inside the flaps and into a tank under the belly; the thin main wheels fold outwards towards the wing tips. On 25 November 1958 Roland Beamont took the P.1B, the Lightning’s forerunner, to Mach 2, a first for a British aircraft.',
        ),
      ],
    },
    {
      h: t('Dikine önleme', 'Interception straight up'),
      p: [
        t(
          'Lightning, bombardıman üslerini korumak için yapıldı: alarm çalınca birkaç dakikada yükseğe çıkmalıydı. Dakikada yaklaşık 6.000 metre tırmanıyor, 11.000 metreye üç dakikadan kısa sürede varıyordu. 1962’deki denemelerde yerden yönlendirilen Lightning’ler 20.000 metreye yakın uçan U-2’lere yetişti. Nisan 1985’te NATO avcılarına hedef olan Concorde’u arkadan gelip geçebilen tek uçak da bir Lightning oldu.',
          'The Lightning was built to protect the bomber bases: when the alarm sounded it had to be high up within minutes. It climbed at about 6,000 metres a minute and reached 11,000 metres in under three. In trials in 1962 Lightnings directed from the ground caught U-2s flying at close to 20,000 metres. In April 1985, when Concorde offered itself as a target to NATO fighters, a Lightning was the only one to overtake it from behind.',
        ),
        t(
          'Bedeli yakıttı; sürümlerin çoğu bir saat bile havada kalamazdı. F.6’nın karın deposu yakıtı neredeyse iki katına çıkardı, kanatlarının üstüne de iki sefer tankı takılabiliyordu. Önce topsuz yapılmıştı; eksikliği görülünce iki ADEN topu karın deposunun önüne yerleştirildi. Son Lightning’ler 1988’de emekli oldu. Suudi Arabistan ve Kuveyt de onu kullandı.',
          'The price was fuel; most versions could not stay up for even an hour. The F.6’s belly tank nearly doubled the fuel, and two ferry tanks could be fitted above the wings. At first it was built without guns; once they were missed, two ADEN cannon were put in the front of the belly tank. The last Lightnings retired in 1988. Saudi Arabia and Kuwait flew it too.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda İngiltere’nin en hızlı uçağı ve en iyi tırmananıdır: art yakıcıyla yüksekte 2.125 km/sa’e çıkar. Hedefin üstüne çabucak tırmanır, tek geçişte vurur ve uzaklaşır. Yakıtı çabuk bittiği için uzak devriyeye değil, üsse yaklaşanı önlemeye uygundur. Burun konisindeki AI.23 radarı uzaktaki düşmanı gözden önce bulur.',
      'In the game it is Britain’s fastest aircraft and its best climber: with reheat it reaches 2,125 km/h high up. It climbs above its target quickly, strikes in one pass and leaves. Its fuel goes fast, so it suits interception near its base rather than distant patrols. The AI.23 radar in its nose cone finds a distant enemy before the eye does.',
    ),
    t(
      'Burnunun iki yanında iki füze taşır: önce Firestreak, araştırılınca Red Top. Red Top daha uzağa gider ve daha büyük bir savaş başlığı taşır. Füzelerden sonra karın deposunun önündeki iki 30 mm top kalır. Flare ve chaff kutusu yoktur.',
      'It carries two missiles on the sides of the nose: first the Firestreak and, once researched, the Red Top. The Red Top reaches further and carries a larger warhead. After the missiles the two 30 mm cannon in the front of the belly tank remain. It has no flare or chaff dispensers.',
    ),
  ],
};

export const BUCCANEER: Article = {
  id: 'buccaneers2',
  summary: t(
    'Dalgaların hemen üstünden saldırmak için yapılmış, bombalarını dönen bir kapakta taşıyan iki kişilik donanma jeti.',
    'A two-seat naval jet built to attack just above the waves, with its bombs carried on a revolving door.',
  ),
  lead: t(
    'Buccaneer, Kraliyet Donanması’nın düşman kruvazörlerine karşı istediği alçak irtifa saldırı uçağıdır. Gemi radarının görüş ufkunun altından, denizin otuz metre kadar üstünde saatte 900 kilometreyi aşarak yaklaşırdı. S.2 sürümünde Spey motorları itkiyi yüzde 40 artırdı ve uçağı ünlü menziline kavuşturdu. Mürettebatı ona gövdesinin biçiminden “Muz Jet” derdi.',
    'The Buccaneer is the low-level strike aircraft the Royal Navy wanted against enemy cruisers. It came in below the horizon of a ship’s radar, some thirty metres above the sea at more than 900 kilometres an hour. In the S.2 the Spey engines added 40 per cent more thrust and gave the aircraft its famous range. Its crews called it the “Banana Jet” after the shape of its fuselage.',
  ),
  facts: [
    { k: K.first, v: t('30 Nisan 1958 (ilk örnek)', '30 April 1958 (prototype)') },
    { k: K.service, v: t('Temmuz 1962; S.2 1965', 'July 1962; the S.2 in 1965') },
    { k: K.designer, v: t('Barry Laight’ın ekibi', 'Barry Laight’s team') },
    { k: K.maker, v: t('Blackburn, sonra Hawker Siddeley', 'Blackburn, later Hawker Siddeley') },
    { k: K.built, v: t('211 (ilk örneklerle); donanma için 84 S.2', '211 (with prototypes); 84 S.2s for the navy') },
    { k: K.engine, v: t('2 × Rolls-Royce Spey 101, 49 kN', '2 × Rolls-Royce Spey 101, 49 kN') },
    { k: K.speed, v: t('Mach 0,95, denizin 60 metre üstünde', 'Mach 0.95 at 60 m above the sea') },
    { k: K.guns, v: t('Topu yok; dönen bölmede 4 × 1.000 lb, dört kanat altı askısında bomba, roket ya da 2 AIM-9B', 'No guns; 4 × 1,000 lb in the revolving bay, bombs, rockets or 2 AIM-9Bs on four wing pylons') },
    { k: K.crew, v: t('2', '2') },
    { k: K.size, v: t('13,41 m / 19,33 m', '13.41 m / 19.33 m') },
  ],
  sections: [
    {
      h: t('Radarın görmediği yükseklik', 'The height radar cannot see'),
      p: [
        t(
          'Sovyetler Birliği 1950’lerin başında hızlı ve kalabalık Sverdlov sınıfı kruvazörleri denize indirdi. Kraliyet Donanması karşılık olarak yeni gemiler değil, bir uçak istedi: düşmana yaklaşırken alçalacak, gemi onu ufkun üstünde gördüğünde iş bitmiş olacaktı. Alçaktaki çalkantılı havaya dayansın diye gövdenin büyük parçaları tek parça metalden oyuldu; ortası inceltilen gövde ses hızına yakın uçuşta sürüklemeyi azaltır.',
          'In the early 1950s the Soviet Union launched the fast and numerous cruisers of the Sverdlov class. The Royal Navy answered not with new ships but with an aircraft: it would drop low on the way in, and by the time the ship saw it above the horizon the attack would be over. To survive the rough air low down, large parts of the structure were machined from solid metal; the waisted fuselage cuts drag close to the speed of sound.',
        ),
        t(
          'O hızda alçakta olağan bomba kapakları açılamıyordu. Blackburn bunun yerine karnı uçağın ekseni çevresinde döndürdü: bombalar kapağın iç yüzünde durur, kapak yarım tur dönünce dışarı gelir. Kuyruğun ucu da ikiye ayrılıp yanlara açılan büyük bir hava frenidir.',
          'At that speed and height ordinary bomb doors could not be opened. Blackburn made the belly turn about the aircraft’s axis instead: the bombs sit on the inside of the door, and half a turn brings them out. The end of the tail splits in two and opens sideways as a large air brake.',
        ),
      ],
    },
    {
      h: t('Gemiden çöle', 'From the ship to the desert'),
      p: [
        t(
          'Küçük kanat hızlı uçuş için iyiydi ama gemiye inmeye yetmiyordu. Çözüm, motorlardan alınan basınçlı havayı kanadın ve kuyruğun üstüne üflemekti; kaldırma neredeyse yarı yarıya arttı. İlk sürümün motorları buna zor yetiyordu. Spey motorlu S.2 1965’te geldi ve Atlas Okyanusu’nu yakıt almadan, durmadan geçen ilk donanma uçağı oldu. Mayıs 1966’da İrlanda Denizi’ndeki HMS Victorious’tan kalkan bir S.2, Cebelitarık’a alçaktan deneme saldırısı yapıp gemisine döndü: yaklaşık 3.700 kilometre.',
          'The small wing was good for flying fast but not enough for landing on a ship. The answer was to blow compressed air from the engines over the wing and the tail, which raised the lift by almost half. The engines of the first version could barely manage it. The Spey-engined S.2 arrived in 1965 and became the first naval aircraft to cross the Atlantic non-stop without refuelling. In May 1966 an S.2 from HMS Victorious in the Irish Sea flew a practice low-level attack on Gibraltar and returned to its ship, about 3,700 kilometres.',
        ),
        t(
          'Büyük gemiler emekli olunca uçaklar Kraliyet Hava Kuvvetleri’ne geçti. 1991’de Körfez’de Buccaneer’lar Tornado’ların bombaları için hedefi lazerle işaretledi ve 218 uçuş yaptı. Son uçaklar Mart 1994’te emekli oldu. İngiltere dışında yalnız Güney Afrika kullandı.',
          'When the big carriers retired, the aircraft passed to the Royal Air Force. In the Gulf in 1991 Buccaneers marked targets with lasers for the bombs of the Tornados and flew 218 missions. The last ones retired in March 1994. Outside Britain only South Africa flew it.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Canberra’nın ardından gelen hızlı bombardıman uçağıdır: alçakta ses hızına yaklaşır, uzağa gider ve ağır yük taşır. İki görevi vardır: yatay bombardımanda hedefin yükseğinden geçer, taarruzda alçaktan gelip sığ bir dalışla bombalarını bırakır ya da roketlerini atar. Bombalar atılırken karnındaki kapak döner, içindeki dört bomba dışarı gelir. Topu ve kuyruk nişancısı yoktur; en iyi savunması hızıdır.',
      'In the game it is the fast bomber that follows the Canberra: low down it comes close to the speed of sound, it flies far and it carries a heavy load. It has two jobs: in level bombing it passes high over the target, and in a ground attack it comes in low and releases its bombs or fires its rockets in a shallow dive. When the bombs are about to fall, the door in its belly turns over and brings out the four inside. It has no guns and no tail gunner; its best defence is its speed.',
    ),
    t(
      'Kanat altındaki dört askıya bomba, Matra 155 roket kutusu ya da yakıt tankı takılır. AIM-9B araştırılınca taarruzda kendini korumak için iki Sidewinder taşıyabilir: önünden geçen düşmana atar, peşine düşmez. AN/ALE-40 araştırılınca jet borularının altındaki kutulardan flare ve chaff atıp üzerine gelen füzeyi şaşırtır. Kuyruğunun ucundaki hava freni iki yana açılır.',
      'Its four wing pylons take bombs, Matra 155 rocket pods or fuel tanks. Once the AIM-9B has been researched it can carry two Sidewinders on ground attacks to defend itself: it fires them at enemies that cross its nose and does not give chase. Once the AN/ALE-40 has been researched, boxes under its jet pipes fire flares and chaff to mislead an incoming missile. The air brake at the end of its tail opens to both sides.',
    ),
  ],
};
