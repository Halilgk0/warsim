// Grumman F9F-2 Panther: ansiklopedi makalesi (biçim ../tur.ts).

import { K, t, type Article } from '../tur';

export const F9F2: Article = {
  id: 'f9f2',
  summary: t(
    'ABD Donanması’nın Kore’deki asıl jeti: düz kanatlı, kanat uçlarında sabit yakıt tankları olan sağlam bir uçak.',
    'The US Navy’s main jet over Korea: a rugged, straight-winged aircraft with fixed fuel tanks on its wingtips.',
  ),
  lead: t(
    'Grumman F9F Panther, ABD Donanması’nın hava savaşına giren ilk jet avcısı ve Grumman’ın ilk jetidir. F9F-2 onun ilk üretim sürümüydü: lisansla yapılan bir Rolls-Royce Nene motoru, burnunda dört 20 mm top ve kanat uçlarında atılamayan yakıt tankları vardı. Kore’de uçak gemilerinden kalkarak en çok kara hedeflerine saldırdı; Donanma’nın gösteri takımı Blue Angels’ın da ilk jetiydi.',
    'The Grumman F9F Panther was the US Navy’s first jet fighter to see air combat, and Grumman’s first jet. The F9F-2 was its first production version, with a licence-built Rolls-Royce Nene engine, four 20 mm cannon in the nose and fuel tanks on the wingtips that could not be dropped. Over Korea it flew from aircraft carriers, mostly against ground targets, and it was also the first jet of the Navy’s Blue Angels display team.',
  ),
  facts: [
    { k: K.first, v: t('Kasım 1947 (XF9F-2)', 'November 1947 (XF9F-2)') },
    { k: K.service, v: t('Mayıs 1949', 'May 1949') },
    { k: K.maker, v: t('Grumman', 'Grumman') },
    { k: K.built, v: t('567 (F9F-2); bütün sürümler yaklaşık 1.380', '567 (F9F-2); about 1,380 of all variants') },
    { k: K.engine, v: t('Pratt & Whitney J42-P-8 (lisanslı Rolls-Royce Nene), santrifüj akışlı turbojet, 22,2 kN', 'Pratt & Whitney J42-P-8 (licence-built Rolls-Royce Nene) centrifugal-flow turbojet, 22.2 kN') },
    { k: K.speed, v: t('Yaklaşık 925 km/sa, deniz seviyesinde', 'About 925 km/h at sea level') },
    {
      k: K.guns,
      v: t(
        'Burnun altında 4 × 20 mm M3 topu; kanat altında yaklaşık 900 kg’a kadar bomba, ayrıca roket',
        '4 × 20 mm M3 cannon in the lower nose; up to about 2,000 lb of bombs under the wings, or rockets',
      ),
    },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('11,6 m (uç tanklarıyla) / 11,4 m', '11.6 m (over the tip tanks) / 11.4 m') },
  ],
  sections: [
    {
      h: t('Gece avcısı siparişinden doğan uçak', 'Born from a night-fighter contract'),
      p: [
        t(
          'Donanma 1946’da uçak gemileri için jet motorlu bir gece avcısı arıyordu. Yarışmayı Douglas Skyknight kazandı; aksilik olursa diye Grumman’ın dört motorlu tasarımı da sipariş edildi. Grumman bu uçaktan umudu kesmiş, tek motorlu ve düz kanatlı bambaşka bir gündüz avcısı çizmeye başlamıştı. Donanma sözleşmeyi iptal etmedi, yeni uçağı kapsayacak biçimde değiştirdi: Panther böyle doğdu.',
          'In 1946 the Navy was looking for a jet night fighter for its carriers. The Douglas Skyknight won the competition, and Grumman’s four-engined design was ordered as well in case it ran into trouble. Grumman had already lost faith in that design and was drawing something quite different, a single-engined, straight-winged day fighter. Instead of cancelling the contract, the Navy rewrote it to cover the new aircraft, and that is how the Panther came about.',
        ),
        t(
          'Eldeki Amerikan jet motorları yeterince güvenilir bulunmadığı için İngiliz Rolls-Royce Nene seçildi; Pratt & Whitney onu J42 adıyla lisansla üretti. Motor çok yakıt içiyordu, kanatta ve gövdede ise yeterince yer yoktu. Çözüm kanat uçlarına sabit birer tank takmak oldu; tanklar uçağın yuvarlanmasını da çabuklaştırdı. Yavaş inebilsin diye kanadın hücum kenarı aşağı iniyor, hız frenleri gövdenin altından açılıyordu. Panther uçak gemisinden uçma onayını Eylül 1949’da aldı.',
          'The American jet engines of the day were not considered reliable enough, so the British Rolls-Royce Nene was chosen, and Pratt & Whitney built it under licence as the J42. The engine was thirsty, and there was not enough room for fuel in the wing and fuselage. The answer was a fixed tank on each wingtip, which also made the aircraft roll faster. The leading edge of the wing drooped so that it could land slowly, and the speed brakes opened under the fuselage. The Panther was cleared for carrier flying in September 1949.',
        ),
      ],
    },
    {
      h: t('Kore’de', 'Over Korea'),
      p: [
        t(
          'VF-51 filosunun Panther’leri 3 Temmuz 1950’de USS Valley Forge’dan kalkarak savaşın uçak gemisinden yapılan ilk jet akınına katıldı ve pervaneli iki Yak-9 düşürdü. 9 Kasım 1950’de VF-111’den William Amen bir MiG-15 düşürdü; böylece bir jet avcısı düşüren ilk Donanma jet pilotu oldu.',
          'On 3 July 1950 Panthers of squadron VF-51 took off from USS Valley Forge on the first carrier jet strike of the war and shot down two propeller-driven Yak-9s. On 9 November 1950 William Amen of VF-111 shot down a MiG-15, becoming the first Navy jet pilot to down a jet fighter.',
        ),
        t(
          'Ok kanatlı MiG-15 daha hızlıydı ve Panther’lerin asıl işi giderek yer taarruzu oldu: köprülere, ikmal yollarına ve uçaksavar mevzilerine topla, bombayla ve roketle saldırdılar. Kanat altına bomba ve roket askısı takılan uçaklara önce F9F-2B dendi; bütün F9F-2’ler bu askıları alınca B harfi bırakıldı. Panther’ler savaş boyunca 78.000’i aşkın sorti uçtu. Sonradan astronot olan Neil Armstrong ve John Glenn de Kore’de Panther pilotuydu.',
          'The swept-wing MiG-15 was faster, and ground attack increasingly became the Panthers’ main job: they went after bridges, supply lines and anti-aircraft positions with cannon, bombs and rockets. Aircraft fitted with underwing racks for bombs and rockets were at first called F9F-2Bs; once every F9F-2 had them the B was dropped. Panthers flew more than 78,000 sorties during the war. The future astronauts Neil Armstrong and John Glenn were both Panther pilots over Korea.',
        ),
      ],
    },
    {
      h: t('Blue Angels ve Arjantin', 'The Blue Angels and Argentina'),
      p: [
        t(
          'Blue Angels 1949’da pervaneli Bearcat’ten Panther’e geçti. Daha güçlü motorlu F9F-5’ten sonra Grumman aynı uçağa ok kanat takarak Cougar’ı yaptı. Panther’ler 1956’da ön hat birliklerinden çekildi, eğitim ve yedek birliklerinde birkaç yıl daha uçtu.',
          'The Blue Angels moved from the propeller-driven Bearcat to the Panther in 1949. After the F9F-5, with a more powerful engine, Grumman gave the same aircraft a swept wing and created the Cougar. Panthers left front-line units in 1956 and flew on for a few more years with training and reserve units.',
        ),
        t(
          'Tek yabancı kullanıcı Arjantin Donanması’ydı; 1958’den başlayarak 24 uçağı hizmete aldı. Uçak gemisi Independencia’nın mancınığı Panther’i fırlatacak kadar güçlü değildi, bu yüzden uçaklar karadan görev yaptı. Yine de Temmuz 1963’te bir Panther bu gemiye inerek bir Arjantin uçak gemisine inen ilk jet oldu.',
          'The only foreign user was the Argentine Navy, which put 24 aircraft into service from 1958. The catapult of its carrier Independencia was not powerful enough to launch the Panther, so the aircraft operated from land. Even so, in July 1963 a Panther landed on the ship, the first jet ever to land on an Argentine carrier.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda düz kanatlı ilk kuşak jet avcısıdır: ok kanatlı F-86F ve MiG-15’e hızda ve tırmanışta yetişemez, buna karşılık kanat uçlarındaki tanklar sayesinde erken jetlerin çoğundan çok daha uzun süre havada kalır. Bu tanklar atılamaz. Burnundaki dört 20 mm topun her birinde 190 mermi vardır. Altı HVAR roketi, iki 1.000 lb’lik bomba ya da iki 500 lb’lik bomba ile altı roket taşıyabilir. Yerde ve yavaş uçuşta kanadının hücum kenarı aşağı iner, hız frenleri karnından açılır.',
      'In the game it is a straight-winged first-generation jet fighter: it cannot match the swept-wing F-86F and MiG-15 in speed or climb, but thanks to its wingtip tanks it stays in the air far longer than most early jets. The tanks cannot be dropped. Each of the four 20 mm cannon in the nose has 190 rounds. It can carry six HVAR rockets, two 1,000 lb bombs, or two 500 lb bombs with six rockets. On the ground and in slow flight the leading edge of the wing droops, and the speed brakes open under the belly.',
    ),
  ],
};
