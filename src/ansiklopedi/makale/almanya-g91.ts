// Fiat G.91 R/3 (Batı Almanya): ansiklopedi makalesi (biçim ../tur.ts).
// Kaynaklar: Apostolo (Profile Publications 1966, en.wikipedia'dan), de.wikipedia (Fiat G.91), en.wikipedia, warbirdsresourcegroup.org.

import { K, t, type Article } from '../tur';

export const G91R3: Article = {
  id: 'g91r3',
  summary: t(
    'NATO’nun hafif taarruz uçağı yarışmasını kazanan küçük jet; Alman pilotlar ona “Gina” dedi.',
    'The small jet that won NATO’s light strike fighter contest; German pilots called it “Gina”.',
  ),
  lead: t(
    'Fiat G.91, NATO’nun 1953’te açtığı hafif taarruz uçağı yarışması için İtalya’da tasarlandı ve yarışmayı kazandı. İstenen, çimenden bile kalkabilen, cephe hattının hemen arkasında bakımı yapılabilen ucuz bir jetti. En büyük kullanıcısı Batı Almanya oldu: burnunun iki yanına birer 30 mm top konan R/3 sürümünden 344 tane aldı ve uçağı 1982’ye kadar uçurdu.',
    'The Fiat G.91 was designed in Italy for the light strike fighter contest that NATO opened in 1953, and it won. The aim was a cheap jet that could take off even from grass and be looked after close behind the front line. West Germany became its largest user: it took 344 of the R/3 version, with a 30 mm cannon on each side of the nose, and flew the type until 1982.',
  ),
  facts: [
    { k: K.first, v: t('9 Ağustos 1956 (ilk örnek); ilk Alman yapımı R/3 20 Temmuz 1961', '9 August 1956 (prototype); first German-built R/3 on 20 July 1961') },
    { k: K.service, v: t('Batı Almanya’da 1960–1982', '1960–1982 in West Germany') },
    { k: K.designer, v: t('Giuseppe Gabrielli (Fiat)', 'Giuseppe Gabrielli (Fiat)') },
    { k: K.maker, v: t('Fiat; Almanya’da Dornier, Heinkel ve Messerschmitt ortaklığı', 'Fiat; in Germany a consortium of Dornier, Heinkel and Messerschmitt') },
    { k: K.built, v: t('344 R/3 (270’i Almanya’da)', '344 R/3s (270 of them in Germany)') },
    { k: K.engine, v: t('Bristol Siddeley Orpheus 803, eksenel akışlı turbojet, 22,2 kN', 'Bristol Siddeley Orpheus 803 axial-flow turbojet, 22.2 kN') },
    { k: K.speed, v: t('Yaklaşık 1.085 km/sa, 1.500 metrede', 'About 1,085 km/h at 1,500 m') },
    { k: K.guns, v: t('2 × 30 mm DEFA 552 (125’er mermi); dört askıda 680 kg’a kadar bomba', '2 × 30 mm DEFA 552 (125 rounds each); up to 1,500 lb of bombs on four pylons') },
    { k: K.crew, v: t('1', '1') },
    { k: K.size, v: t('8,6 m / 10,3 m', '8.6 m / 10.3 m') },
  ],
  sections: [
    {
      h: t('NATO’nun aradığı uçak', 'The aircraft NATO was looking for'),
      p: [
        t(
          'NATO’nun istediği uçak çimen pistten ya da yoldan kalkacak, 1.100 metrede on beş metrelik bir engeli aşacak ve boşken 2.200 kilogramı pek geçmeyecekti. Avrupalı ve Amerikalı şirketler tasarım gönderdi; Giuseppe Gabrielli’nin Fiat’taki ekibi, lisansla ürettikleri Sabre’ı iyi tanıdığı için ona benzeyen ama çok daha küçük bir jet çizdi. İlk örnek 9 Ağustos 1956’da Torino’da uçtu ve bir hız denemesinde kaybedildi; test pilotu Riccardo Bignamini fırlatma koltuğuyla kurtuldu.',
          'NATO’s aircraft was to take off from grass or from a road, clear a fifteen-metre obstacle within 1,100 metres and weigh little more than 2,200 kg empty. European and American companies sent in designs. Giuseppe Gabrielli’s team at Fiat knew the Sabre well from building it under licence and drew a jet that resembled it but was far smaller. The prototype flew at Turin on 9 August 1956 and was lost on a high-speed test; test pilot Riccardo Bignamini escaped with his ejection seat.',
        ),
        t(
          'Büyütülmüş kuyruğu, yükseltilmiş kanopisi ve karnındaki küçük yüzgeciyle ikinci örnek sorunları giderdi. 1957 sonbaharında Fransa’daki karşılaştırma uçuşlarında G.91 çimenden kalkıp çimene inerek rakiplerini geride bıraktı. NATO onu ortak uçak olarak seçti, ama her ülke kendi fabrikalarını kollayınca büyük siparişi yalnız İtalya ve Batı Almanya verdi.',
          'The second prototype cured the problems with a larger tail, a raised canopy and a small fin under the belly. At the comparison flights in France in the autumn of 1957 the G.91 took off from grass, landed on grass and left its rivals behind. NATO chose it as its common aircraft, but as each country looked after its own factories, only Italy and West Germany placed large orders.',
        ),
      ],
    },
    {
      h: t('Almanya’da “Gina”', '“Gina” in Germany'),
      p: [
        t(
          'Almanya R/3’te İtalyan uçağının dört makineli tüfeğini iki 30 mm topla değiştirdi ve ona alçak uçuşta yolunu bulduran bir seyrüsefer aygıtı ekledi. Uçakların 270’i Dornier, Heinkel ve Messerschmitt’in birlikte kurduğu ortaklıkta yapıldı; G.91 böylece ülkede 1945’ten sonra seri üretilen ilk jet oldu. Motorları da Oberursel’de lisansla üretildi.',
          'For the R/3, Germany replaced the four machine guns of the Italian aircraft with two 30 mm cannon and added navigation equipment for finding the way at low level. A consortium of Dornier, Heinkel and Messerschmitt built 270 of them, which made the G.91 the first jet to be mass-produced in the country after 1945. Its engines were built under licence too, at Oberursel.',
        ),
        t(
          'Pilotların “Gina” dediği uçak Husum’dan Fürstenfeldbruck’a kadar taarruz ve keşif kanatlarında yirmi yılı aşkın görev yaptı. Basit ve sağlamdı: kaza oranı dönemin öbür jetlerine göre belirgin biçimde düşüktü. 1980’lerin başında yerini Alpha Jet aldı. Emekliye ayrılan uçakların 94’ü Portekiz’e gitti; birkaçı da Almanya’da 1992’ye kadar atış eğitimi için hedef çekti.',
          'The aircraft its pilots called “Gina” served with strike and reconnaissance wings from Husum to Fürstenfeldbruck for more than twenty years. It was simple and sturdy, and its accident rate was clearly lower than that of other jets of the time. In the early 1980s the Alpha Jet took its place. Of the retired aircraft, 94 went to Portugal, and a few towed targets for gunnery training in Germany until 1992.',
        ),
      ],
    },
  ],
  inGame: [
    t(
      'Oyunda Almanya’nın küçük taarruz jetidir. Yer hedefine alçaktan yaklaşır, tırmanıp sığ dalışla iner ve iki 30 mm topuyla vurur: mermileri ağırdır, birkaç isabet bir yapıya büyük hasar verir. Dört askısına küçük bombalar ya da yakıt tankı alır, ama toplam yükü azdır. Kısa pistten kalkar, yavaş iner ve iyi döner; ses hızını aşmaz, art yakıcısı ve radarı yoktur.',
      'In the game it is Germany’s small attack jet. It approaches a ground target low, climbs, tips into a shallow dive and strikes with its two 30 mm cannon: the shells are heavy, and a few hits do great damage to a structure. Its four pylons take small bombs or fuel tanks, though the total load is light. It takes off from a short run, lands slowly and turns well; it does not break the sound barrier and has neither afterburner nor radar.',
    ),
  ],
};
