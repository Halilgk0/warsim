// Uçaksavar silahlarının tanımları ve mermi hesapları: saf veri, simülasyon ve arazi bilmez. airDefense.ts hepsini aynen dışa
// aktarır; ansiklopedi (src/ansiklopedi) doğrudan bunu okur, böylece derlemede harita üretilmez. Kaynaklar ve kurallar airDefense.ts başında.
// Silah kimlikleri kayıtlara yazılır, değişmez.

import type { Caliber } from '../aircraft/specs';
import type { NationId } from '../nations';
import { L } from '../../i18n';
import * as dm from '../dmath';
import { AA_VEHICLE_GEO } from './aaVehicleGeo';

export type AAWeaponId = 'mg' | 'aa20' | 'oerlikon' | 'aa20q' | 'aa37' | 'aa40' | 'aa88' | 'aa90' | 'aa41' | 'aa128'
  | 'mg4' | 'aa61k' | 'aa85' | 'aa94' | 'aa105'
  | 'aa20j' | 'aa88j'
  | 'dshk' | 'aa25j' | 'aa37m' | 'aa57' | 'aa75j' | 'aa76' | 'aa100' | 'aa113' | 'aa120' | 'aa120j'
  // Araçlı uçaksavarlar (2026-12-23): bataryanın yuvasında top gibi durur, gezmez
  | 'm13' | 'm16' | 'm19a1' | 'm42' | 'm163'
  | 'flakpz1' | 'sdkfz62' | 'sdkfz251' | 'wirbelwind' | 'ostwind2' | 'kugelblitz'
  | 'gazmm' | 'btr152a' | 'btr152d' | 'btrzd' | 'zsu57' | 'zsu234'
  // İngiltere ve Japonya (2026-12-25)
  | 'lightaa1' | 'staghound' | 'crusaderaa1' | 'crusaderaa2' | 'skink' | 'falcon'
  | 'type94' | 'soki' | 'subi2' | 'm16j' | 'm19a1j' | 'm42j'
  // İkinci nesil jetlerin karşılığı (2027-01-02): radarlı 35 mm'likler ve ısı güdümlü füzeli araçlar
  | 'gepard' | 'xm246' | 'chaparral' | 'strela10';

/** Aracın yürüyen takımı. */
export type AADrive = 'teker' | 'yari' | 'palet';

export const AA_DRIVE_NAMES: Record<AADrive, string> = {
  teker: L('tekerlekli', 'wheeled'),
  yari: L('yarı paletli', 'half-tracked'),
  palet: L('paletli', 'tracked'),
};

/**
 * Araçlı uçaksavar: silahı taşıyan aracın bilgileri. Araç bataryanın yuvasında, ön yüzü batarya merkezine dönük, üç yanı toprak
 * siperle çevrili durur (gezmez). Namlu kabinin ya da gövdenin üstünden ancak belli bir açının üstünde atar (ölü bölge:
 * aaVehicleGeo.ts, Blender modelinden ölçülür).
 */
export interface AAVehicleInfo {
  /** Taşıyıcının adı (şasi). */
  hull: string;
  drive: AADrive;
  /**
   * Mürettebatın korunması: 0 açıkta (kamyon, açık platform), 1 zırhlı gövde ya da kalkan, 2 üstü kapalı taret. Batarya hasar alınca
   * önce korunmasız silahlar susar, kapalı taretliler en son.
   */
  armor: 0 | 1 | 2;
  /** En kalın zırh (mm; zırhsızsa yok). */
  armorMm?: number;
  /** Savaş ağırlığı (t), yol hızı (km/sa), boyutlar (m). `weightOf`: ağırlık belgesizse sayının ait olduğu araç (ansiklopedi bunu söyler). */
  weight: number;
  weightOf?: string;
  speed: number;
  length: number;
  width: number;
  height: number;
  /** Üretim adedi (belgeliyse). */
  built?: number;
}

/** Hangardaki sınıf ('fuze': güdümlü füzeli araç, 2027-01-02). */
export type AAClass = 'hafif' | 'orta' | 'agir' | 'fuze';

export const AA_CLASS_NAMES: Record<AAClass, { name: string; sub: string }> = {
  hafif: { name: L('Hafif', 'Light'), sub: L('makineli, 20–25 mm', 'machine gun, 20–25 mm') },
  orta: { name: L('Orta', 'Medium'), sub: '37–57 mm' },
  agir: { name: L('Ağır', 'Heavy'), sub: '75–128 mm' },
  fuze: { name: L('Füzeli', 'Missile'), sub: L('ısı güdümlü', 'heat-seeking') },
};

export const AA_CLASS_ORDER: AAClass[] = ['hafif', 'orta', 'agir', 'fuze'];

export interface AAWeaponDef {
  id: AAWeaponId;
  name: string;
  short: string;
  cls: AAClass;
  /** Hangardaki kısa tanıtım: kaynaklı bilgi ve oyundaki davranış. */
  desc: string;
  /** Şarjör yerine tarak. */
  clip?: boolean;
  /** Şarjör yerine tambur. */
  drum?: boolean;
  /** Namlu sayısı (birden çoksa). Şarjör toplamdır. */
  barrels?: number;
  /** Ülke (anahtar, ekranda originName ile çevrilir) ve hizmete giriş yılı. */
  origin: string;
  year: number;
  /** Kalibre (mm) ve mermi kütlesi (kg): sürüklenme bunlardan. */
  bore: number;
  shellKg: number;
  /** Merminin biçim katsayısı (yoksa SHELL_DRAG). */
  dragC?: number;
  /** Şarjör ya da tarak (0: kayış, durmaz) ve değiştirme süresi (sn, eğitimli mürettebat). */
  mag: number;
  reload: number;
  /** Zaman tapalı topta patlama hatası çarpanı: oyun dengesi (yoksa 1). */
  aim?: number;
  /** Top başına mürettebat (kaynağı doğrulanmadıysa yok). */
  crew?: number;
  requires: string | null;
  /** Eğik menzil (m). */
  range: number;
  /** Mevzinin üstünde etkili tavan (m). */
  ceiling: number;
  /** Saniyedeki atış: seri hızı. Ağır topta pratik hız. */
  rate: number;
  /** Ağız hızı (m/sn); füzeli araçta füzenin azami hızı. */
  muzzleVel: number;
  damage: number;
  dispersion: number;
  kind: 'tracer' | 'flak' | 'missile';
  /** Kendini imha / zaman tapası parçacık yarıçapı. 0 = yalnız doğrudan isabet. */
  burstRadius: number;
  caliber: Caliber;
  installTime: number;
  rank: number;
  /** Orta/ağır top (hesaplayıcı ve yakınlık tapasından yararlanır). */
  medium: boolean;
  /** Kurulum maliyeti (kr; 2026-11-11'de ×1,5). */
  cost: number;
  /** Namlu dönüş hızı (°/sn): elle çevrilen ağır top yavaş, hafif top ve makineli hızlı. */
  slew: number;
  /** Araçlı uçaksavar (yoksa çekili ya da sabit top). */
  vehicle?: AAVehicleInfo;
  /** Kendi atış kontrol radarı: hedefi görüşten bağımsız bulur ve daha az şaşırır (bataryanın radarı gibi, yalnız bu silah için). */
  radar?: boolean;
  // ---- Radarlı ve füzeli araçlar (2027-01-02). Ötekilerde bu alanlar yok, davranışları değişmez.
  /** Namlunun yükselme hızı (°/sn; yoksa `slew`). */
  slewEl?: number;
  /** Hedefi görünce ilk atışa dek geçen süre (sn, eğitimli mürettebat): bataryanın nişan aletlerinden yararlanmaz. Yoksa 4. */
  react?: number;
  /**
   * Radar ve hesaplayıcıyla kendi atış kontrolü: toplam nişan hatası (rad) ve hedefin açısal hızında geride kalma süresi (sn). Göz nişanında
   * 0,014 rad ve 0,1 sn. Bataryanın aletleri bunun üstüne binmez, yakınlık tapası da takılmaz.
   */
  fcs?: { err: number; lag: number };
  /** Atış dizisi: kaç mermi ve diziler arasındaki duraklama (sn). */
  burst?: { n: number; pause: number };
  /**
   * Araçtaki mühimmat sınırlı: `mag` toplam, `reload` hepsinin yenilenme süresi (sn). Araç `quiet` sn hedefsiz kalınca ya da boşalınca
   * yenilenir; boşalan araç mühimmatının `ready` payı dolana dek ateş edemez.
   */
  stock?: { quiet: number; ready: number };
  /** Arama radarı: gördüğü uçakları takımın hava resmine bildirir. Menzil (m), döndüğü süre (sn), huzmenin üst sınırı (°). */
  search?: { range: number; turn: number; elev: number };
  /** Güdümlü füzesi (stores.ts MISSILES'taki kimliği), en yakın atış mesafesi (m) ve raydaki yolu (m). */
  missile?: { id: 'mim72c' | '9m37m'; min: number; rail: number };
}

export const AA_WEAPONS: Record<AAWeaponId, AAWeaponDef> = {
  // M2 Browning, su soğutmalı uçaksavar: dakikada 450–600 atış, 1.800 m etkili; sivri mermi az yavaşlar
  mg: {
    id: 'mg', name: L('M2 Browning 12,7 mm', 'M2 Browning 12.7 mm'), short: L('12,7 mm', '12.7 mm'), requires: null, range: 1800, ceiling: 1800, cls: 'hafif',
    desc: L('Amerikan ağır makinelisinin su soğutmalı uçaksavar biçimi. Kayışla beslenir, durmadan atar; ama küçük mermisi zırhlı taarruz uçağına az işler.',
      'The water-cooled anti-aircraft form of the American heavy machine gun. Belt-fed, it fires without pause, but its small bullet does little to an armoured attacker.'),
    origin: 'ABD', year: 1933, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 0, reload: 0,
    rate: 8.75, muzzleVel: 890, damage: 1.4, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 20, rank: 1, medium: false, cost: 450, slew: 60,
  },
  // 2 cm Flak 38: dakikada 450 seri, ~200 pratik; 20'lik şarjör; izli mermi 6 sn'de (~2.200 m) kendini imha eder
  aa20: {
    id: 'aa20', name: L('2 cm Flak 38', '2 cm Flak 38'), short: '20 mm', requires: 'hd_20', range: 2200, ceiling: 2200, cls: 'hafif',
    desc: L('Almanların en çok kullandığı hafif uçaksavar topu. 20’lik şarjörü üç saniyede boşaltır, sonra mürettebat şarjör değiştirir. İzli mermisi 6 saniyede kendini imha eder.',
      'The most widely used German light flak gun. It empties its 20-round magazine in under three seconds, then the crew changes it. Its tracer self-destructs after 6 seconds.'),
    origin: 'Almanya', year: 1939, bore: 20, shellKg: 0.12, mag: 20, reload: 3.3, crew: 5,
    rate: 7.5, muzzleVel: 900, damage: 6, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 30, rank: 2, medium: false, cost: 1300, slew: 45,
  },
  // Oerlikon 20 mm: dakikada 450 seri, 250–320 pratik; 60'lık tambur. Kaynaklarda etkili menzil ~900 m (Flak 38 için ~1.070 m): oyundaki menzil
  // Flak 38'in izli mermi menziliyle aynı oranda (~1.900 m). Nişancı omuz desteğiyle elle çevirir: dönüş hızı tahmin
  oerlikon: {
    id: 'oerlikon', name: L('Oerlikon 20 mm', 'Oerlikon 20 mm'), short: '20 mm', requires: 'hd_oerlikon', range: 1900, ceiling: 1900, cls: 'hafif',
    desc: L('İsviçre tasarımı; Müttefik donanmalarının yakın savunma topu oldu. Nişancı omuz desteklerine yaslanıp topu elle çevirir, bu yüzden çabuk döner. 60’lık tamburu Flak 38’in şarjöründen uzun seri attırır, ama izli mermisi daha yakında işe yarar.',
      'A Swiss design that became the close-in gun of the Allied navies. The gunner leans into shoulder rests and swings it by hand, so it turns quickly. Its 60-round drum gives longer bursts than the Flak 38 magazine, but its tracer is useful at shorter range.'),
    origin: 'İsviçre', year: 1939, bore: 20, shellKg: 0.123, mag: 60, reload: 4.6, drum: true,
    rate: 7.5, muzzleVel: 820, damage: 6, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 30, rank: 2.5, medium: false, cost: 1500, slew: 60,
  },
  // 2 cm Flakvierling 38: dört namlu, dakikada 1.800 seri, 800 pratik; 4 × 20'lik şarjör
  aa20q: {
    id: 'aa20q', name: L('2 cm Flakvierling 38', '2 cm Flakvierling 38'), short: '4×20 mm', requires: 'hd_20q', range: 2200, ceiling: 2200, cls: 'hafif', barrels: 4,
    desc: L('Tek lafet üstünde dört Flak 38. Birkaç saniyelik seride tek topun dört katını atar: alçaktan gelen taarruz uçağına en tehlikeli hafif silah.',
      'Four Flak 38s on one mount. In a burst of a few seconds it fires four times as much as a single gun: the most dangerous light weapon against low attackers.'),
    origin: 'Almanya', year: 1940, bore: 20, shellKg: 0.12, mag: 80, reload: 3.3, crew: 8,
    rate: 30, muzzleVel: 900, damage: 6, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 40, rank: 3, medium: false, cost: 2400, slew: 40,
  },
  // M45 Quadmount (Maxson): dört M2 Browning (her biri dakikada 450–575), 200'lük mermi kutuları, iki 6 V aküyle elektrikli taret;
  // 1943'te hizmete girdi. Etkili uçaksavar menzili 1,5 km, yatay 1,8 km; nişancı ve iki doldurucu. Kutuların değişim süresi (dördü
  // 12 sn) ve taretin dönüş hızı (~60°/sn, ikincil kaynak) tahmin
  mg4: {
    id: 'mg4', name: L('M45 Quadmount 4×12,7 mm', 'M45 Quadmount 4×12.7 mm'), short: L('4×12,7 mm', '4×12.7 mm'), requires: 'hd_m45', range: 1800, ceiling: 1800, cls: 'hafif', barrels: 4,
    desc: L('Dört M2 Browning’i elektrikli bir taretin iki yanına yerleştiren Amerikan uçaksavarı. Akülerle çalışan taret çok çabuk döner, dört namlu dakikada 2.000’den fazla mermi atar; ama 12,7 mm mermi küçük, menzili kısadır.',
      'An American mount carrying four M2 Brownings on the sides of an electrically driven turret. The battery-powered turret swings very fast and the four barrels fire more than 2,000 rounds a minute, but the 12.7 mm bullet is small and short-ranged.'),
    origin: 'ABD', year: 1943, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 800, reload: 12, crew: 3,
    rate: 35, muzzleVel: 890, damage: 1.4, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 30, rank: 2.2, medium: false, cost: 1700, slew: 60,
  },
  // 3,7 cm Flak 36: dakikada 150–160 seri; kaynaklar pratikte 60–120 diyor (burada ~90); 6'lık tarak; 14 sn'lik izli 4.200 m'de imha
  aa37: {
    id: 'aa37', name: L('3,7 cm Flak 36', '3.7 cm Flak 36'), short: '37 mm', requires: 'hd_37', range: 4200, ceiling: 4200, cls: 'orta', clip: true,
    desc: L('20 mm’nin yetişemediği yüksekliği kapatan orta top. Mermiler 6’lık taraklarla elle doldurulur; izli mermi 4,2 km’de kendini imha eder. Tek isabeti küçük bir uçağı ağır yaralar.',
      'A medium gun covering the heights the 20 mm cannot reach. Shells are hand-fed in 6-round clips and the tracer self-destructs at 4.2 km. One hit badly damages a small aircraft.'),
    origin: 'Almanya', year: 1936, bore: 37, shellKg: 0.64, mag: 6, reload: 1.6, crew: 7,
    rate: 2.6, muzzleVel: 820, damage: 24, dispersion: 0.008, kind: 'tracer', burstRadius: 9, caliber: 'cannon',
    installTime: 45, rank: 4, medium: true, cost: 2400, slew: 30,
  },
  // Bofors 40 mm L/60: yüksek açıda dakikada 120 seri, pratik 80–100; 4'lük tarak; pratik tavan ~3.800 m; dönüş 50°/sn
  aa40: {
    id: 'aa40', name: L('Bofors 40 mm L/60', 'Bofors 40 mm L/60'), short: '40 mm', requires: 'hd_40', range: 3800, ceiling: 3800, cls: 'orta', clip: true,
    desc: L('İsveç tasarımı; savaşın iki tarafı da kullandı. 4’lük taraklarla sürekli beslenir, namlusu hızlı döner ve 0,9 kg’lık mermisiyle alçak uçağı izleyebilir.',
      'A Swedish design used by both sides in the war. Fed continuously with 4-round clips, its barrel swings fast and its 0.9 kg shell can follow a low aircraft.'),
    origin: 'İsveç', year: 1934, bore: 40, shellKg: 0.9, mag: 4, reload: 0.67, crew: 4,
    rate: 2, muzzleVel: 880, damage: 30, dispersion: 0.007, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 50, rank: 5, medium: true, cost: 3750, slew: 50,
  },
  // 37 mm 61-K (M1939): Bofors'tan türetilen Sovyet orta topu; dakikada 160–170 seri, 80 pratik; 5'lik tarak; 0,73 kg parçalı-izli
  // mermi, 880 m/sn; etkili menzil 4 km; mürettebat 8; ~20.000 adet. Kendini imha uzaklığı kaynakta yok: etkili menzil alındı.
  // Elle çevrilir; dönüş hızı tahmin
  aa61k: {
    id: 'aa61k', name: L('37 mm 61-K', '37 mm 61-K'), short: L('37 mm (61-K)', '37 mm (61-K)'), requires: 'hd_61k', range: 4000, ceiling: 4000, cls: 'orta', clip: true,
    desc: L('Bofors tasarımından geliştirilen Sovyet orta uçaksavar topu; savaş boyunca Kızıl Ordu’nun ana orta topu oldu, 20.000 kadar üretildi. 5’lik taraklarla beslenir, dakikada 80 kadar nişanlı atış yapar.',
      'A Soviet medium anti-aircraft gun developed from the Bofors design. It was the Red Army’s main medium gun throughout the war, with about 20,000 built. Fed with 5-round clips, it fires about 80 aimed rounds a minute.'),
    origin: 'Sovyetler Birliği', year: 1939, bore: 37, shellKg: 0.73, mag: 5, reload: 1.9, crew: 8,
    rate: 2.75, muzzleVel: 880, damage: 26, dispersion: 0.008, kind: 'tracer', burstRadius: 10, caliber: 'cannon',
    installTime: 45, rank: 4.5, medium: true, cost: 3000, slew: 35,
  },
  // 8,8 cm Flak 36: dakikada 15–20; en büyük tapa ayarı (30 sn) 9.900 m, etkili tavan 8.000 m
  aa88: {
    id: 'aa88', name: L('8,8 cm Flak 36', '8.8 cm Flak 36'), short: '88 mm', requires: 'hd_88', range: 9900, ceiling: 8000, cls: 'agir',
    desc: L('Alman ağır flakının temeli. Zaman tapalı mermi 8 km’ye yaklaşık 20 saniyede çıkar, bu yüzden rota değiştiren uçağı kaçırır. Tek topla isabet nadirdir; etkisi bataryaların çokluğundan gelir.',
      'The backbone of German heavy flak. Its time-fuzed shell takes about 20 seconds to reach 8 km, so it misses an aircraft that changes course. Hits from one gun are rare; its effect comes from massed batteries.'),
    origin: 'Almanya', year: 1936, bore: 88, shellKg: 9.2, mag: 0, reload: 0, crew: 10, aim: 0.87,
    rate: 0.29, muzzleVel: 820, damage: 55, dispersion: 0, kind: 'flak', burstRadius: 22, caliber: 'cannon',
    installTime: 60, rank: 6, medium: true, cost: 5000, slew: 12,
  },
  // 85 mm 52-K (M1939): 1939'da kabul edildi; 9,2 kg mermi, 792 m/sn; dakikada pratikte 10–12, en çok 15–20 (kaynaklar ayrışıyor;
  // burada 13); dikey menzil 10,5 km, etkili tavan aynı kuralla ~8.700 m; mürettebat 7; dört tekerlekli, açılır kollu lafet. 8,8 cm'den
  // yavaş ateş ettiği için ucuz
  aa85: {
    id: 'aa85', name: L('85 mm 52-K', '85 mm 52-K'), short: '85 mm', requires: 'hd_52k', range: 10500, ceiling: 8700, cls: 'agir',
    desc: L('Sovyetlerin savaş boyunca kullandığı ağır uçaksavar topu. Mermisi 8,8 cm’lik Alman topununki kadar ağır, ama daha yavaş ateş eder: pratikte dakikada 10–12 atış. Dört tekerlekli lafeti açılan kollarla yere oturur.',
      'The Soviet heavy anti-aircraft gun used throughout the war. Its shell is as heavy as the German 8.8 cm’s, but it fires more slowly: 10–12 aimed rounds a minute in practice. Its four-wheeled carriage settles on folding outriggers.'),
    origin: 'Sovyetler Birliği', year: 1939, bore: 85, shellKg: 9.2, mag: 0, reload: 0, crew: 7, aim: 0.87,
    rate: 0.21, muzzleVel: 792, damage: 55, dispersion: 0, kind: 'flak', burstRadius: 22, caliber: 'cannon',
    installTime: 60, rank: 5.8, medium: true, cost: 3900, slew: 12,
  },
  // QF 3,7 inç (94 mm), Mk I–III: 1937'de üretime girdi; 12,7 kg (28 lb) mermi, 792 m/sn; dakikada 10–20 (1942'deki otomatik tapa
  // ayarlayıcısıyla 20, burada 15); en yüksek tavan 9.000 m (30.000 ft), etkili ~7.200 m (kaynaktaki 23.500 ft); mürettebat 7.
  // Mk VI (1944, 1.044 m/sn) ayrı top sayılmadı
  aa94: {
    id: 'aa94', name: L('QF 3,7 inç', 'QF 3.7-inch'), short: '94 mm', requires: 'hd_37in', range: 9000, ceiling: 7200, cls: 'agir',
    desc: L('Britanya’nın ağır uçaksavar topu; 1940’ta Londra’yı savunan bataryaların çoğunda bu vardı. 12,7 kg’lık mermisi 8,8 cm’inkinden ağırdır; 1942’de gelen otomatik tapa ayarlayıcısıyla dakikada 20 atışa çıktı.',
      'Britain’s heavy anti-aircraft gun; most of the batteries defending London in 1940 had it. Its 12.7 kg shell is heavier than the 8.8 cm’s, and the automatic fuze setter of 1942 raised it to 20 rounds a minute.'),
    origin: 'Birleşik Krallık', year: 1937, bore: 94, shellKg: 12.7, mag: 0, reload: 0, crew: 7, aim: 0.87,
    rate: 0.25, muzzleVel: 792, damage: 64, dispersion: 0, kind: 'flak', burstRadius: 24, caliber: 'cannon',
    installTime: 65, rank: 6.1, medium: true, cost: 5400, slew: 15,
  },
  // 90 mm M1: 21 Mart 1940'ta kabul edildi. M1A1 dakikada 20 atış, 10,56 kg mermi, en yüksek tavan 13.300 m (etkili aynı kuralla ~11.500 m)
  aa90: {
    id: 'aa90', name: L('90 mm M1', '90 mm M1'), short: '90 mm', requires: 'hd_90', range: 13300, ceiling: 11500, cls: 'agir',
    desc: L('ABD’nin ağır uçaksavar topu. Dört uzun açılır kolu ve yuvarlak platformuyla kurulur, dakikada 20 atış yapar. 1944’te radar ve yakınlık tapasıyla birlikte kullanıldı; oyunda da bu aletlerle en çok verim alan ağır toplardandır.',
      'The US heavy anti-aircraft gun. It sets up on four long folding arms and a round platform and fires 20 rounds a minute. In 1944 it was used with radar and proximity fuzes; in the game too it gains a lot from those devices.'),
    origin: 'ABD', year: 1940, bore: 90, shellKg: 10.56, mag: 0, reload: 0, crew: 8, aim: 0.87,
    rate: 0.33, muzzleVel: 820, damage: 59, dispersion: 0, kind: 'flak', burstRadius: 23, caliber: 'cannon',
    installTime: 65, rank: 6.3, medium: true, cost: 5850, slew: 14,
  },
  // 8,8 cm Flak 41: ilk teslimat 1943, 1.000 m/sn, dakikada 20–25, etkili tavan 11.300 m, en yüksek 14.700 m, 556 adet üretildi
  aa41: {
    id: 'aa41', name: L('8,8 cm Flak 41', '8.8 cm Flak 41'), short: L('88 mm (41)', '88 mm (41)'), requires: 'hd_flak41', range: 14700, ceiling: 11300, cls: 'agir',
    desc: L('8,8 cm’in yeni nesli: namlu hızı 1.000 m/sn, etkili tavan 11,3 km. Alçak döner tablası ve yüksek kalkanıyla Flak 36’dan kolay ayırt edilir. Gerçekte karmaşık ve pahalıydı, ancak 556 adet üretildi.',
      'The new generation of the 8.8 cm: 1,000 m/s muzzle velocity and an 11.3 km effective ceiling. Its low turntable and tall shield set it apart from the Flak 36. In reality it was complex and expensive, and only 556 were built.'),
    origin: 'Almanya', year: 1943, bore: 88, shellKg: 9.4, mag: 0, reload: 0, aim: 0.87,
    rate: 0.375, muzzleVel: 1000, damage: 56, dispersion: 0, kind: 'flak', burstRadius: 22, caliber: 'cannon',
    installTime: 75, rank: 6.6, medium: true, cost: 7200, slew: 14,
  },
  // 10,5 cm Flak 38: 1937; 15,1 kg mermi, 881 m/sn; dakikada en çok 15 (pratikte 10–15, burada 13); en yüksek tavan 11.400 m, etkili
  // 9.450 m (Flak 39'un değerleri, aynı top); elektrikli nişan ve doldurma; mürettebat 10; Flak 38 ve 39 birlikte ~4.200 adet
  aa105: {
    id: 'aa105', name: L('10,5 cm Flak 38', '10.5 cm Flak 38'), short: '105 mm', requires: 'hd_105', range: 11400, ceiling: 9450, cls: 'agir',
    desc: L('8,8 cm ile 12,8 cm arasındaki Alman ağır topu. Elektrikli nişan ve doldurma düzeniyle 15 kg’lık mermiyi 9,5 km’ye kadar etkili atar. Almanya’yı savunan sabit bataryaların çoğunda bulunurdu.',
      'The German heavy gun between the 8.8 cm and the 12.8 cm. With electric laying and loading it fires its 15 kg shell effectively up to 9.5 km. Many of the fixed batteries defending Germany had it.'),
    origin: 'Almanya', year: 1937, bore: 105, shellKg: 15.1, mag: 0, reload: 0, crew: 10, aim: 0.87,
    rate: 0.22, muzzleVel: 881, damage: 70, dispersion: 0, kind: 'flak', burstRadius: 26, caliber: 'cannon',
    installTime: 80, rank: 6.8, medium: true, cost: 7600, slew: 10,
  },
  // 12,8 cm Flak 40: dakikada 10–12; en yüksek tavan 14.800 m, etkili tavan aynı kuralla ~13.000 m
  aa128: {
    id: 'aa128', name: L('12,8 cm Flak 40', '12.8 cm Flak 40'), short: '128 mm', requires: 'hd_128', range: 14800, ceiling: 13000, cls: 'agir',
    desc: L('Sabit mevzilerde ve flak kulelerinde kullanılan çok ağır top. 26 kg’lık mermisi çok yükseğe çıkar, parça yarıçapı geniştir; ama dakikada ancak 10–12 atış yapar.',
      'A very heavy gun used in fixed positions and on flak towers. Its 26 kg shell climbs very high with a wide splinter radius, but it fires only 10–12 rounds a minute.'),
    origin: 'Almanya', year: 1942, bore: 128, shellKg: 26, mag: 0, reload: 0,
    rate: 0.18, muzzleVel: 880, damage: 95, dispersion: 0, kind: 'flak', burstRadius: 32, caliber: 'cannon',
    installTime: 90, rank: 7, medium: true, cost: 9450, slew: 8,
  },

  // 2026-12-19'da eklenen on top (veri ve kaynaklar: airDefense.ts başı). Kaynaksız değerler "tahmin" diye yazıldı. Hasar ve parça
  // yarıçapı öteki topların eğrisinden (mermi kütlesiyle), ağır toplarda `aim` 0,87: denge değerleri.

  // DŞK M1938 12,7 mm (26 Şubat 1939'da kabul edildi), Kolesnikov lafeti uçaksavar sehpası durumunda: tekerlek ve kalkan sökülür,
  // ön ayaklar açılır, omuz desteği ve halka nişangâh takılır (1971 Sovyet el kitabı). Dakikada 540–600 seri, 80 nişanlı; 50'lik
  // kayış topun üstündeki kutuda; B-32 mermisi 48,3 g, 830–850 m/sn; uçağa etkili menzil 1.600 m; mürettebat 3. Tavan kaynakta yok:
  // eğik menzil alındı. Kutu değiştirme süresi (6 sn) ve dönüş hızı (elle serbest nişan, M2 gibi) tahmin. Oyunun M2'si kayışla durmadan
  // atar; DŞK'nın 50'lik kutusu araya bekleme koyduğu için ondan zayıf (sıra 1'in altında), ucuzdur
  dshk: {
    id: 'dshk', name: L('DŞK 12,7 mm', 'DShK 12.7 mm'), short: L('12,7 mm (DŞK)', '12.7 mm (DShK)'), requires: 'hd_dshk', range: 1600, ceiling: 1600, cls: 'hafif',
    desc: L('Sovyetlerin ağır makinelisi. Uçaksavar mevzisinde tekerlekli lafeti sehpaya dönüşür; nişancı omuz desteğine yaslanıp onu elle çevirir. 50’lik kayışı beş saniyede biter, kutu değişirken susar; M2 kadar uzun seri atamaz ama ucuzdur.',
      'The Soviet heavy machine gun. In an anti-aircraft position its wheeled mount becomes a tripod and the gunner swings it by hand, leaning into a shoulder rest. Its 50-round belt is gone in five seconds and it falls silent while the box is changed, so it cannot fire as long as the M2, but it is cheap.'),
    origin: 'Sovyetler Birliği', year: 1939, bore: 12.7, shellKg: 0.048, dragC: 0.17, mag: 50, reload: 6, crew: 3,
    rate: 9.5, muzzleVel: 840, damage: 1.5, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 20, rank: 0.9, medium: false, cost: 400, slew: 60,
  },
  // Type 98 20 mm (1938), tekerlekleri çıkarılmış, ön kolu ve iki ayağı üstünde. Dakikada 300 seri, 120 pratik (ABD TM-E 30-480, 1944;
  // Japonca kaynak), 20'lik şarjör; şarjör değiştirme süresi pratik hızdan çıkar. Kendini imha eden izli parça tesirli mermi 0,13 kg
  // (TM 9-1985-5) ve 950 m/sn (Japonca kaynak; ABD belgelerindeki 829 m/sn hangi mermininki belli değil). Menzil: 1933 isteri
  // "2.000 m ve altındaki uçağa etkili"; en yüksek tavan 3.500 m. Nişancı topu omzuyla elle çevirir: dönüş hızı tahmin. Mürettebat (6)
  // yalnız belgesiz bir sitede: yazılmadı
  aa20j: {
    id: 'aa20j', name: L('Type 98 20 mm', 'Type 98 20 mm'), short: '20 mm', requires: 'hd_20j', range: 2000, ceiling: 2000, cls: 'hafif',
    desc: L('Japon ordusunun başlıca hafif uçaksavar topu; tanka karşı da kullanıldı. Nişancı topu omzuyla iterek çevirir, bu yüzden çabuk döner. Atışı Flak 38’den yavaştır: 20’lik şarjörü dört saniyede boşalır.',
      'The Japanese army’s main light anti-aircraft gun, also used against tanks. The gunner swings it with his shoulder, so it turns quickly. It fires more slowly than the Flak 38: its 20-round magazine lasts four seconds.'),
    origin: 'Japonya', year: 1938, bore: 20, shellKg: 0.13, mag: 20, reload: 6,
    rate: 5, muzzleVel: 950, damage: 6, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 30, rank: 1.8, medium: false, cost: 1100, slew: 50,
  },
  // Type 96 25 mm ikiz (1936, Hotchkiss'ten geliştirildi), betona oturan kara ayağında. ABD Deniz Teknik Misyonu O-47(N)-2 (1946):
  // namlu başına dakikada 220 seri, 15'lik şarjörle ~110 pratik; 250 g mermi, 900 m/sn; en büyük etkili menzil 3.000 m; ikizin
  // mürettebatı 7. Kendini imha eden izli mermi 7–12 sn'de (3.000–4.100 m) patlar; tavan ~3.000 m (Japonca kaynak). Elle dönüş
  // 13°/sn, yükseliş 9°/sn (Yamamoto 2002; başka kitapta 15 ve 12). Şarjör değiştirme süresi pratik hızdan çıkar (iki namlu 220/dk)
  aa25j: {
    id: 'aa25j', name: L('Type 96 25 mm ikiz', 'Type 96 25 mm twin'), short: '2×25 mm', requires: 'hd_25j', range: 3000, ceiling: 3000, cls: 'hafif', barrels: 2,
    desc: L('Japon donanmasının hafif uçaksavar topu; karada havaalanlarının asıl savunmasıydı. Mermisi 20 mm’ninkinden ağırdır ve 3 km’ye ulaşır; ama 15’lik şarjörler sık değişir ve elle çevrilen ikiz lafet hızla geçen uçağa yetişemez.',
      'The Japanese navy’s light anti-aircraft gun and the main defence of airfields ashore. Its shell is heavier than a 20 mm round and reaches 3 km, but the 15-round magazines need frequent changing and the hand-cranked twin mount cannot keep up with a fast crossing aircraft.'),
    origin: 'Japonya', year: 1936, bore: 25, shellKg: 0.25, mag: 30, reload: 4.1, crew: 7,
    rate: 7.33, muzzleVel: 900, damage: 11, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 35, rank: 2.8, medium: false, cost: 2000, slew: 13,
  },
  // 37 mm M1A2, M3A1 lafetinde (1940): TM 9-235 (1944): dakikada 120 seri, 10'luk tarak (ateş kesilmeden sürülür), M54 mermisi
  // 0,608 kg, 792 m/sn; kendini imha uzaklığı yatayda 3.722 m, dikeyde 3.621 m (FM 44-2: izli ~8 sn, ~3.200 m); mürettebat 7
  // (FM 4-140). Pratik hız kaynakta yok: FM 44-2 "40 mm ile hemen hemen aynı" diyor (80–100), tarak payı ~90'a göre (tahmin).
  // Dönüş: M5 yöneticisinin izleme sınırı 20°/sn (topun güçle sürme hızı kaynakta yok)
  aa37m: {
    id: 'aa37m', name: L('37 mm M1A2', '37 mm M1A2'), short: L('37 mm (M1A2)', '37 mm (M1A2)'), requires: 'hd_37m', range: 3700, ceiling: 3600, cls: 'orta', clip: true,
    desc: L('ABD ordusunun Bofors’tan önceki orta uçaksavar topu. 10’luk taraklar ateş kesilmeden sürülür. 1940’ın sonunda İngiliz Kerrison hesaplayıcısı ve yağ basınçlı sürme motorları eklendi; Bofors 1943’te yeterince üretilince onun yerini aldı.',
      'The US Army’s medium anti-aircraft gun before the Bofors. Its 10-round clips are fed without stopping the fire. At the end of 1940 it gained the British Kerrison predictor and hydraulic laying motors; once the Bofors was in full production in 1943, it took its place.'),
    origin: 'ABD', year: 1940, bore: 37, shellKg: 0.608, mag: 10, reload: 1.7, crew: 7,
    rate: 2, muzzleVel: 792, damage: 23, dispersion: 0.008, kind: 'tracer', burstRadius: 9, caliber: 'cannon',
    installTime: 45, rank: 3.9, medium: true, cost: 2300, slew: 20,
  },
  // 57 mm S-60 (AZP-57; Ocak 1950'de kabul edildi): dakikada 105–120 seri, 70 pratik; 4'lük taraklar yatay tablaya elle konur; OR-281
  // parçalı-izli mermi 2,8 kg, 1.000 m/sn; eğik menzil batarya hesaplayıcısıyla (PUAZO) 6.000 m, kendi nişangâhıyla 5.500 m; tavan
  // 4.000 m (başka kaynakta 5.000); mürettebat 7. Kendini imha 13–17 sn (yalnız bugünkü Sırp üretimi; sürüklenme modelinde 6.000 m
  // ~13 sn). Dönüş 24°/sn zayıf kaynaktan (Çin kopyası Type 59). Tarak payı pratik hızdan çıkar
  aa57: {
    id: 'aa57', name: L('57 mm S-60', '57 mm S-60'), short: '57 mm', requires: 'hd_57', range: 6000, ceiling: 4000, cls: 'orta', clip: true,
    desc: L('1950’de kabul edilen Sovyet orta topu; 37 mm’lik 61-K’nın yerini aldı. 2,8 kg’lık mermisi 1.000 m/sn ile çıkar, batarya hesaplayıcısıyla 6 km’ye kadar etkilidir. Dört tekerlekli lafeti krikolarla yere oturur, namluyu elektrikli motorlar çevirir.',
      'The Soviet medium gun adopted in 1950 to replace the 37 mm 61-K. Its 2.8 kg shell leaves the muzzle at 1,000 m/s and is effective out to 6 km with the battery director. Its four-wheeled carriage settles on jacks and electric motors lay the barrel.'),
    origin: 'Sovyetler Birliği', year: 1950, bore: 57, shellKg: 2.8, mag: 4, reload: 1.43, crew: 7,
    rate: 2, muzzleVel: 1000, damage: 45, dispersion: 0.007, kind: 'tracer', burstRadius: 14, caliber: 'cannon',
    installTime: 55, rank: 5.4, medium: true, cost: 4400, slew: 24,
  },
  // Type 88 75 mm (1928), tekerlekleri sökülmüş, beş kollu ayak ve krikolar üstünde. Japanese Field Artillery (ABD, 1944), TM-E 30-480:
  // 6,53 kg Type 90 mermisi (Type 89 zaman tapası, 30 sn), 720 m/sn; dakikada en çok 15–20; en yüksek tavan 9.100 m. Tapanın erişebildiği
  // yükseklik ~8.870 m (ABD balistik çizelgesi, 1945): menzil o. Japon ordusunun verisi (1946): etkili yükseklik 7.000 m (kuralla da
  // ~7.070). Mürettebat yalnız Vikipedi'de (12): yazılmadı. Kaynaktaki dönüş hızı (tam tur 5 dk) akla yatmıyor: dönüş tahmin
  aa75j: {
    id: 'aa75j', name: L('Type 88 75 mm', 'Type 88 75 mm'), short: '75 mm', requires: 'hd_75j', range: 8900, ceiling: 7000, cls: 'agir',
    desc: L('Japon ordusunun standart ağır uçaksavar topu; havaalanlarının çoğunu bu korurdu. Beş kollu ayağının üstünde elle nişan alınır. 6,5 kg’lık mermisi ve 7 km’lik etkili tavanıyla yüksekten gelen ağır bombardıman uçaklarına güç yetişir.',
      'The Japanese army’s standard heavy anti-aircraft gun, guarding most airfields. It is laid by hand on its five outriggers. With a 6.5 kg shell and a 7 km effective ceiling it can barely reach heavy bombers flying high.'),
    origin: 'Japonya', year: 1928, bore: 75, shellKg: 6.53, mag: 0, reload: 0, aim: 0.87,
    rate: 0.29, muzzleVel: 720, damage: 49, dispersion: 0, kind: 'flak', burstRadius: 20, caliber: 'cannon',
    installTime: 55, rank: 5.5, medium: true, cost: 3400, slew: 12,
  },
  // Type 99 8 cm (88 mm): Çin'de ele geçirilen Krupp 8,8 cm SK C/30 deniz topunun kopyası (Flak 36'nın değil: kaide, beşik ve kama
  // fotoğraflarda aynı). 1941'de geçici kabul, üretim Haziran 1942'den, 919–946 adet. 9,0 kg Type 100 mermisi, 800 m/sn; en yüksek tavan
  // 10.420 m (tapa 50 sn: sınırlamaz): menzil o. Japon ordusunun verisi (ABD Deniz Teknik Misyonu O-44, 1946): etkili yükseklik
  // 8.000 m. Dakikada 15 (İngilizce Vikipedi ve Alman aslının hızı; Japon belgesi yok). Beton kaidede sabit, elle nişan, dönüş hızı
  // tahmin. Mürettebat kaynakta yok
  aa88j: {
    id: 'aa88j', name: L('Type 99 88 mm', 'Type 99 88 mm'), short: '88 mm', requires: 'hd_88j', range: 10400, ceiling: 8000, cls: 'agir',
    desc: L('Çin’de ele geçirilen bir Alman deniz topundan kopyalanan sabit ağır top; Japon şehirlerini korudu. 9 kg’lık mermisi Type 88’inkinden ağırdır ve etkili tavanı 8 km’dir. Yine de 9 km’nin üstünden gelen B-29’a güç yetişir.',
      'A fixed heavy gun copied from a German naval gun captured in China; it defended Japanese cities. Its 9 kg shell is heavier than the Type 88’s and its effective ceiling is 8 km. Even so, it struggles to reach a B-29 coming in above 9 km.'),
    origin: 'Japonya', year: 1939, bore: 88, shellKg: 9, mag: 0, reload: 0, aim: 0.87,
    rate: 0.25, muzzleVel: 800, damage: 54, dispersion: 0, kind: 'flak', burstRadius: 22, caliber: 'cannon',
    installTime: 60, rank: 5.75, medium: true, cost: 4100, slew: 12,
  },
  // 76 mm 3-K (obr. 1931, 1932'de kabul; Rheinmetall tasarımından): Traube (1946): 6,61 kg mermi (T-5 zaman tapası), 813 m/sn, en yüksek
  // tavan 9.500 m; dakikada 15 (en çok 20); mürettebat 7 (1941 savaş tüzüğü). Etkili tavan 8.500 m: 1943 atış cetvelleri (yalnız Rusça
  // Vikipedi üzerinden; kural 7.700 verirdi). 4.700'den çok üretildi. Haç biçimli platform; tek dingilli yürüyüş takımı ateşte sökülür.
  // Elle nişan; dönüş tahmin (52-K gibi)
  aa76: {
    id: 'aa76', name: L('76 mm 3-K', '76 mm 3-K'), short: '76 mm', requires: 'hd_76', range: 9500, ceiling: 8500, cls: 'agir',
    desc: L('Alman Rheinmetall tasarımından geliştirilen Sovyet ağır topu; 4.700’den fazla üretildi, 1941’de Kızıl Ordu’da 3.800’ü vardı. Haç biçimli platformuyla yere oturur, mermiler elle sürülür. 85 mm’lik 52-K’dan hafif mermi atar ama tavanı ona yakındır.',
      'A Soviet heavy gun developed from a German Rheinmetall design. More than 4,700 were built, and in 1941 the Red Army had 3,800 of them. It sits on a cross-shaped platform and is loaded by hand. Its shell is lighter than the 85 mm 52-K’s, but its ceiling is close.'),
    origin: 'Sovyetler Birliği', year: 1932, bore: 76.2, shellKg: 6.61, mag: 0, reload: 0, crew: 7, aim: 0.87,
    rate: 0.25, muzzleVel: 813, damage: 49, dispersion: 0, kind: 'flak', burstRadius: 20, caliber: 'cannon',
    installTime: 60, rank: 5.6, medium: true, cost: 3600, slew: 12,
  },
  // 100 mm KS-19 (obr. 1947; 2 Mart 1948'de kabul edildi; KS-19M 1951'den birliklerde): 15,6 kg O-415 mermisi, 900 m/sn; dakikada
  // 14–15 (en çok 16); mermi elle sürülür (mekanik doldurma ve tapa ayarı 1955'teki KS-19M2'de); VM-30 tapasıyla en yüksek tavan
  // 12.700 m, etkili tavan belgelenmemiş: kuralla 10.900 m; mürettebat 7; KS-19M'de PUAZO'dan GSP-100 hidrolik nişan. 1948–55
  // arasında 10.151 adet. Dönüş hızı kaynakta yok: tahmin
  aa100: {
    id: 'aa100', name: L('100 mm KS-19', '100 mm KS-19'), short: '100 mm', requires: 'hd_100', range: 12700, ceiling: 10900, cls: 'agir',
    desc: L('1948’de kabul edilen Sovyet ağır topu; 1955’e dek 10.000’den fazla üretildi. 15,6 kg’lık mermisinin tapası 12,7 km’ye kadar ayarlanır. KS-19M’de namluyu batarya hesaplayıcısına bağlı hidrolik motorlar çevirir; mermi yine elle sürülür.',
      'The Soviet heavy gun adopted in 1948; more than 10,000 were built by 1955. The fuze of its 15.6 kg shell can be set for heights up to 12.7 km. On the KS-19M hydraulic motors linked to the battery director lay the barrel, though the rounds are still loaded by hand.'),
    origin: 'Sovyetler Birliği', year: 1948, bore: 100, shellKg: 15.6, mag: 0, reload: 0, crew: 7, aim: 0.87,
    rate: 0.25, muzzleVel: 900, damage: 70, dispersion: 0, kind: 'flak', burstRadius: 26, caliber: 'cannon',
    installTime: 75, rank: 6.82, medium: true, cost: 7000, slew: 12,
  },
  // QF 4,5 inç Mk II, kara ayağında (Eylül 1937'de kabul, ilk top Şubat 1939'da mevzide; asıl çap 4,45 inç = 113 mm): 24,7 kg HE Mk 1C
  // mermisi, 732 m/sn; 1940'taki elektrikli tokmakla dakikada 8, Makineli Tapa Ayarlayıcı No 10 ile 10 (burada 9); en yüksek tavan
  // 13.400 m (44.000 ft); etkili tavan 10.500 m (34.500 ft; 1942 ABD el kitabı 30.000 ft). Betondaki tutucuya cıvatalı, arkası açık çelik
  // kalkanlı. Mürettebat kaynakta yok. Kara ayağının dönüş hızı kaynakta yok: tahmin
  aa113: {
    id: 'aa113', name: L('QF 4,5 inç', 'QF 4.5-inch'), short: '113 mm', requires: 'hd_113', range: 13400, ceiling: 10500, cls: 'agir',
    desc: L('Kraliyet Donanması’nın topu; kara ordusu onu betondaki sabit bir ayağa, arkası açık bir çelik kalkanın içine koydu. İlk top 1939’da mevziye girdi, Londra’nın çevresinde sekiz toplu bataryaları vardı. 25 kg’lık mermisi 3,7 inçinkinin iki katına yakındır, ama dakikada ancak 8–10 atış yapar.',
      'A Royal Navy gun that the army set on a fixed concrete mounting inside an open-backed steel shield. The first was emplaced in 1939, and some sites around London had eight guns. Its 25 kg shell weighs nearly twice as much as the 3.7-inch’s, but it fires only 8–10 rounds a minute.'),
    origin: 'Birleşik Krallık', year: 1939, bore: 113, shellKg: 24.7, mag: 0, reload: 0, aim: 0.87,
    rate: 0.15, muzzleVel: 732, damage: 92, dispersion: 0, kind: 'flak', burstRadius: 31, caliber: 'cannon',
    installTime: 85, rank: 6.85, medium: true, cost: 7500, slew: 10,
  },
  // 120 mm M1 (1944'te standart; geliştirme Haziran 1939): Catalog of Standard Ordnance Items (1944), TM 9-1901, FM 44-4 (1945): M73
  // mermisi 22,7 kg, 945 m/sn; tokmağa bağlı otomatik tapa ayarlayıcıyla dakikada 10; en yüksek dikey menzil 17.512 m; tapanın (30 sn)
  // sınırladığı ortalama en büyük etkili eğik menzil 16.000 yd (~14.600 m): menzil o. Etkili tavan belgelenmemiş: kural bu eğik menzile
  // uygulandı (tahmin). 550 adet üretildi. Mürettebat kaynakta yok; hidrolik güçle sürme, dönüş hızı tahmin
  aa120: {
    id: 'aa120', name: L('120 mm M1', '120 mm M1'), short: '120 mm', requires: 'hd_120', range: 14600, ceiling: 12800, cls: 'agir',
    desc: L('ABD’nin çok yüksekten gelen bombardıman uçaklarına karşı yaptığı ağır top. 22,7 kg’lık mermiyi elektrikli tokmak sürer, tapayı ona bağlı makine ayarlar; dakikada 10 atış yapar. Çok ağır ve karmaşık olduğu için ancak 550 adet üretildi.',
      'The US heavy gun built against bombers flying very high. A power rammer loads its 22.7 kg shell and a setter geared to it sets the fuze; it fires 10 rounds a minute. Being very heavy and complex, only 550 were built.'),
    origin: 'ABD', year: 1944, bore: 120, shellKg: 22.7, mag: 0, reload: 0, aim: 0.87,
    rate: 0.167, muzzleVel: 945, damage: 87, dispersion: 0, kind: 'flak', burstRadius: 30, caliber: 'cannon',
    installTime: 90, rank: 6.9, medium: true, cost: 9000, slew: 10,
  },
  // Type 3 12 cm (1943; donanmanın 12,7 cm Type 89 topundan geliştirildi), betondaki sabit mevzide, büyük çelik muhafazayla. ABD Deniz
  // Teknik Misyonu O-56(N) (1946): 860 m/sn, dakikada 15 (batarya personeli 30 dedi), en yüksek tavan 13.990 m; tokmak, tabla dönerken
  // tapa ayarı. O-44 (Japon ordusunun verisi, 1946): etkili yükseklik 12.000 m. Mermi 23,4 kg (ikincil kaynak; Japon tablosu dolgusuz
  // 19,3 kg). Üretim 120–157. Mürettebat kaynakta yok; hidrolik güçle sürme, dönüş hızı tahmin
  aa120j: {
    id: 'aa120j', name: L('Type 3 12 cm', 'Type 3 12 cm'), short: L('120 mm (Type 3)', '120 mm (Type 3)'), requires: 'hd_120j', range: 14000, ceiling: 12000, cls: 'agir',
    desc: L('Japon ordusunun 1943’te kabul ettiği sabit ağır top; Tokyo, Osaka ve Kobe’yi korudu. Mermiyi tokmak sürer, tapa doldurma tablası dönerken kendiliğinden ayarlanır; etkili yüksekliği 12 km’dir. Ancak 120–160 adet üretildi.',
      'A fixed heavy gun adopted by the Japanese army in 1943; it defended Tokyo, Osaka and Kobe. A power rammer loads the shell and the fuze is set as the loading tray swings in; its effective height is 12 km. Only 120–160 were built.'),
    origin: 'Japonya', year: 1943, bore: 120, shellKg: 23.4, mag: 0, reload: 0, aim: 0.87,
    rate: 0.25, muzzleVel: 860, damage: 89, dispersion: 0, kind: 'flak', burstRadius: 30, caliber: 'cannon',
    installTime: 90, rank: 6.95, medium: true, cost: 9600, slew: 10,
  },

  // ---------------------------------------------------------------- Araçlı uçaksavarlar (2026-12-23)
  // Silah verisi topunkiyle aynı kurallarla (kaynaklar her girişin üstünde); hasar mermi kütlesiyle öteki topların eğrisinden. Uzun
  // kayışlı ya da çok namlulu silahta `mag` bir seri, `reload` seriler arası nişan düzeltme ve kutu değişimi: pratik hız (oyun
  // dengesi, kaynaklı pratik hıza yakın). Kurulum: araç siperine girer, top gibi sökülüp takılmaz (kısa). Ağaçtaki sıra güce göre.
  // M13 (TM 9-710, 23 Şubat 1944: ölçü tablosu s. 20–21, §3i, §183; AFV Database "Multiple Gun Motor Carriage M13"): M3 yarı paletlide
  // Maxson M33 tareti, iki M2 HB, tüfek başına 400–500/dk seri (oyunda M2'ninki), her tüfeğe 200'lük sandık; elektrikle 0–55°/sn
  // (AFV Database 60), +90° … −10°. 18.500 lb, 256 × 77⅞ in; yükseklik 88 in (TM ve AFV Database; tareti saymıyor görünür). Zırh
  // ön cam kapağında ½ in, yanlarda ¼ in. White Motor 1.103 yaptı (1942–1943), yarısı M16'ya çevrildi. Ölü bölge Blender modelinden:
  // yanlarda ve arkada namlular kalkık panellere değer (−5,5 … −8,7°), ileride mermi yolu kabine (−2,5°)
  m13: {
    id: 'm13', name: 'M13 MGMC', short: L('2×12,7 mm', '2×12.7 mm'), requires: 'av_m13', range: 1800, ceiling: 1800, cls: 'hafif', barrels: 2,
    desc: L('M3 yarı paletlisinin arka bölmesinde Maxson’un elektrikli M33 taretinde iki M2 Browning. Tek nişancı ikisini birden kullanır, taret akülerle çabuk döner; kalkık paneller ve kabin alçağa ateşi biraz kısar.',
      'Two M2 Brownings in Maxson’s electric M33 turret in the rear compartment of an M3 half-track. A single gunner fires both and the battery-driven turret swings fast; the raised side panels and the cab limit low fire a little.'),
    origin: 'ABD', year: 1942, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 400, reload: 8, crew: 5,
    rate: 17.5, muzzleVel: 890, damage: 1.4, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 1.5, medium: false, cost: 1300, slew: 55,
    vehicle: { hull: L('M3 yarı paletli', 'M3 half-track'), drive: 'yari', armor: 1, armorMm: 12.7, weight: 8.4, speed: 72, length: 6.5, width: 1.98, height: 2.24, built: 1103 },
  },
  // M16 (TM 9-710 §185, ölçü tablosu; AFV Database "Multiple Gun Motor Carriage M16"): M3 yarı paletlide M45 dörtlü tareti, sabit
  // M45 (mg4) ile aynı silah verisi; 0–60°/sn, +90° … −10°; 5.000 mermi (10 sandık). 19.000 lb, 256 × 77⅞ in; yükseklik 88 in (TM;
  // AFV Database taretle 103 in). White Motor Mayıs 1943 – Mart 1944'te 2.877 yaptı. Ölü bölge Blender modelinden: paneller katlı
  // olduğu için yanlarda ve arkada −10°; ileride (±30°) alt tüfeklerin mermi yolu ön cam zırhına çarpar (−1°)
  m16: {
    id: 'm16', name: 'M16 MGMC', short: L('4×12,7 mm', '4×12.7 mm'), requires: 'av_m16', range: 1800, ceiling: 1800, cls: 'hafif', barrels: 4,
    desc: L('M3 yarı paletlisinin arka bölmesinde M45 dörtlü taret: dört M2 Browning dakikada 2.000’den fazla mermi atar. Katlanan yan paneller yüzünden yanlara ve arkaya alçaktan da ateş eder; askerler ona “et kıyıcı” derdi.',
      'An M45 quad mount in the rear compartment of an M3 half-track: four M2 Brownings fire more than 2,000 rounds a minute. With its side panels folded down it can fire low to the sides and rear; soldiers called it the “meat chopper”.'),
    origin: 'ABD', year: 1943, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 800, reload: 12, crew: 5,
    rate: 35, muzzleVel: 890, damage: 1.4, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 2.35, medium: false, cost: 2400, slew: 60,
    vehicle: { hull: L('M3 yarı paletli', 'M3 half-track'), drive: 'yari', armor: 1, armorMm: 12.7, weight: 8.6, speed: 72, length: 6.5, width: 1.98, height: 2.24, built: 2877 },
  },
  // M19A1 (FM 44-62, 1947; TM 9-729; afvdatabase'in TM 9-757 / 9-761 özeti): M24'ün parçalarıyla uzatılmış gövde, arkada ikiz 40 mm M4
  // lafeti (iki M2 Bofors); silah verisi sabit Bofors'unki, iki namlu. Güçle dönüş 40°/sn, yükseliş 25°/sn, −5…+87°; M13 hesaplayıcı
  // nişangâh. 352 mermi. FM 44-62: 39.000 lb (A1 41.000 lb), 228¾ × 117¾ × 119 in, zırh ½ in, 30–35 mph. Cadillac ~285 (1944–1945); A1
  // 1950'lerde yardımcı motor-jeneratörle yenilenen M19. Ölü bölge Blender modelinden: her yönde −5° (namlu gövdeye değmiyor)
  m19a1: {
    id: 'm19a1', name: 'M19A1', short: '2×40 mm', requires: 'av_m19a1', range: 3800, ceiling: 3800, cls: 'orta', barrels: 2, clip: true,
    desc: L('M24 Chaffee hafif tankının parçalarıyla kurulan uçaksavar: arkadaki üstü açık lafette iki Bofors 40 mm. Takım lideri hedefin hızını hesaplayıcı nişangâha girer; A1’de toplar yardımcı motor-jeneratörle ana motorlar çalışmadan döner.',
      'An anti-aircraft vehicle built from M24 Chaffee light tank parts, with two 40 mm Bofors in an open mount at the rear. The squad leader sets the target’s speed on a computing sight; on the A1 an auxiliary engine-generator lets the guns turn without running the main engines.'),
    origin: 'ABD', year: 1945, bore: 40, shellKg: 0.9, mag: 8, reload: 0.67, crew: 6,
    rate: 4, muzzleVel: 880, damage: 30, dispersion: 0.007, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 20, rank: 5.1, medium: true, cost: 7000, slew: 40,
    vehicle: { hull: L('M24 Chaffee', 'M24 Chaffee'), drive: 'palet', armor: 1, armorMm: 12.7, weight: 18.6, speed: 56, length: 5.81, width: 2.99, height: 3.02, built: 285 },
  },
  // M42A1 Duster (afvdatabase'in TM 9-761A / TM 9-7218 / FM 44-61 özeti; inetres): M41 şasisinde üstü açık M4E1 kulesi, iki M2A1 Bofors;
  // güçle 40°/sn ve 25°/sn, elle −5…+87° (güçle −3…+85°); M38 hesaplayıcı (M19'un M13'ünün sonrakisi; dağılım biraz az, tahmin) ve M24C
  // yansıtmalı nişangâh. 480 mermi. 49.800 lb, toplar önde 6,36 × 3,22 × 2,85 m; zırh en çok 1 in (alt ön). Cadillac ve ACF ~3.700
  // (1951–1959); M42A1 1956'dan (yakıt püskürtmeli motor). Model M42A1 (üç dişli alev gizleyici, yardımcı susturucu). Kimlik m42 kalır
  m42: {
    id: 'm42', name: 'M42A1 Duster', short: '2×40 mm', requires: 'av_m42', range: 3800, ceiling: 3800, cls: 'orta', barrels: 2, clip: true,
    desc: L('M41 hafif tankının şasisinde, üstü açık kulede iki Bofors 40 mm. Kule saniyede 40° döner, iki top dakikada 240 mermi atar ve araç 480 mermi taşır. Vietnam’da çoğunlukla üs ve konvoy savunmasında kullanıldı.',
      'Two 40 mm Bofors in an open-topped turret on the M41 light tank chassis. The turret turns 40° a second, the two guns fire 240 rounds a minute and the vehicle carries 480 rounds. In Vietnam it mostly defended bases and convoys.'),
    origin: 'ABD', year: 1956, bore: 40, shellKg: 0.9, mag: 8, reload: 0.67, crew: 6,
    rate: 4, muzzleVel: 880, damage: 30, dispersion: 0.0065, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 20, rank: 5.25, medium: true, cost: 7900, slew: 40,
    vehicle: { hull: L('M41 Walker Bulldog', 'M41 Walker Bulldog'), drive: 'palet', armor: 1, armorMm: 25.4, weight: 22.6, speed: 72, length: 6.36, width: 3.22, height: 2.85, built: 3700 },
  },
  // M163 VADS (afvdatabase'in TM özeti, İngilizce Vikipedi, FAS): M741 taşıyıcı (yüzdürme kutulu M113A1), üstü açık M157 kulesi, altı
  // namlulu 20 mm M168 (M61'den), AN/VPS-2 menzil radarı ve hesaplayıcı nişangâh. Dakikada 3.000 ya da 1.000; M246: 102 g, 1.030 m/sn.
  // Güçle dönüş 75°/sn, yükseliş 60°/sn, −5…+80° (oyunda tek dönüş hızı: 60). 24.700 lb, 4,86 × 2,86 × 2,92 m; alüminyum zırh 38 mm;
  // 64 km/sa. 654 adet (Vikipedi), ilk kabul 1969. Model özgün M163 (PIVADS öncesi). Ölü bölge Blender modelinden: tam önde yürüyüş
  // kilidinin dikmesi yüzünden 0,5–2°, başka her yönde −5°
  m163: {
    id: 'm163', name: 'M163 VADS', short: '20 mm Vulcan', requires: 'av_m163', range: 1800, ceiling: 1500, cls: 'hafif', radar: true,
    desc: L('M113’ün yüzen M741 şasisinde üstü açık kule: altı namlulu 20 mm Vulcan dakikada 3.000 mermi atar, yanındaki radar hedefin uzaklığını ölçüp hesaplayıcı nişangâha verir. ABD ordusu onu 1960’ların sonundan 1994’e dek kullandı.',
      'An open-topped turret on the M113-based amphibious M741 chassis: the six-barrelled 20 mm Vulcan fires 3,000 rounds a minute, and the radar beside it measures the target’s range for the computing sight. The US Army used it from the late 1960s until 1994.'),
    origin: 'ABD', year: 1969, bore: 20, shellKg: 0.102, mag: 100, reload: 2.5, crew: 4,
    rate: 50, muzzleVel: 1030, damage: 5, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 3.7, medium: false, cost: 6200, slew: 60,
    vehicle: { hull: L('M741 (M113A1)', 'M741 (M113A1)'), drive: 'palet', armor: 1, armorMm: 38, weight: 11.2, speed: 64, length: 4.86, width: 2.86, height: 2.92, built: 654 },
  },
  // Flakpanzer I (Tank Encyclopedia ve Tank Archives, Jentz/Doyle'un Panzer Tracts 1-1, 12 ve 17'sinden; armedconflicts.com; Catalog of
  // Enemy Ordnance, Pz.Kpfw. I ve 2 cm Flak 38; TM-E 30-451; MIS Special Series 10; de.wiki Panzerkampfwagen I ve 2-cm-Flak 38): Mun.Trsp.Abt.
  // 610'un taretsiz Pz.Kpfw. I Ausf. A cephane taşıyıcıları, Mart–Mayıs 1941; 24 araç, hepsi Fla.-Btl. (mot.) 614'te. Kalkanlı 2 cm Flak 38:
  // 0,12 kg tahrip-izli 900 m/sn, dakikada 420–480 (pratik 180–220), 20'lik şarjör, −20…+90°, el çarkıyla; dönüş hızı ve şarjör değişimi
  // belgesiz, değerler aa20'ninki. 5,4–6,3 t (5,5 seçildi), 4,02 × 2,06 m; yükseklik 1,97 yalnız Tank Encyclopedia'da (modelde kalkanın üstü
  // 2,26 m); zırh 13 mm, üstü açık; 57 PS, yolda 37 km/sa. Ölü bölge yok: top her yöne −20°'ye iner (Blender modeli).
  flakpz1: {
    id: 'flakpz1', name: 'Flakpanzer I', short: '20 mm', requires: 'av_flakpz1', range: 2200, ceiling: 2200, cls: 'hafif',
    desc: L(
      'Panzer I’in taretsiz cephane taşıyıcısında, açık bölmenin ortasındaki platformda kalkanlı bir 2 cm Flak 38. Atışta iki yandaki sac levhalar dışa yatırılır ve mürettebata çalışma yeri olur; 1941’de yalnız 24 adet çevrildi.',
      'A shielded 2 cm Flak 38 on a platform in the middle of the open compartment of the Panzer I’s turretless ammunition carrier. In action the sheet-metal plates on both sides fold out to give the crew room to work; only 24 were converted in 1941.',
    ),
    origin: 'Almanya', year: 1941, bore: 20, shellKg: 0.12, mag: 20, reload: 3.3, crew: 5,
    rate: 7.5, muzzleVel: 900, damage: 6, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 2.05, medium: false, cost: 1900, slew: 45,
    vehicle: { hull: 'Panzer I Ausf. A', drive: 'palet', armor: 1, armorMm: 13, weight: 5.5, speed: 37, length: 4.02, width: 2.06, height: 1.97, built: 24 },
  },
  // Sd.Kfz. 6/2 (D 600 kılavuzunun fotoğrafı; Tactical and Technical Trends 39 ve Catalog of Enemy Ordnance, 3,7 cm Flak 36;
  // armedconflicts.com, Panzer Tracts 22-3'ten; kfzderwehrmacht.de; truck-encyclopedia.com): Büssing-NAG BN 9 şasisi, Gottfried Lindner
  // üst yapısı; Flak 36 −8…+85°, el çarkıyla; 0,64 kg tahrip-izli 820 m/sn, 6'lık tarak, dakikada 160 (pratik 80). ~9 t (10,4 t da
  // yazılır), 6,325 × 2,26 m; yükseklik belgesiz (modelde nişangâh üstü 2,60 m). Temmuz 1939 – Aralık 1941, 198–203 araç (339 kaynaksız).
  sdkfz62: {
    id: 'sdkfz62', name: 'Sd.Kfz. 6/2', short: '37 mm', requires: 'av_sdkfz62', range: 4200, ceiling: 4200, cls: 'orta', clip: true,
    desc: L(
      'Büssing-NAG’ın 5 tonluk yarı paletli çekicisinin platformunda 3,7 cm Flak 36. Zırhsızdır; atışta tel kafesli yan kapaklar dışa yatırılır ve mürettebata yürüme yolu olur.',
      'A 3.7 cm Flak 36 on the platform of Büssing-NAG’s 5-tonne half-track prime mover. It has no armour; in action the wire-mesh side boards fold out to give the crew a walkway.',
    ),
    origin: 'Almanya', year: 1939, bore: 37, shellKg: 0.64, mag: 6, reload: 1.6, crew: 7,
    rate: 2.6, muzzleVel: 820, damage: 24, dispersion: 0.008, kind: 'tracer', burstRadius: 9, caliber: 'cannon',
    installTime: 20, rank: 4.05, medium: true, cost: 3300, slew: 30,
    vehicle: { hull: 'Sd.Kfz. 6', drive: 'yari', armor: 0, weight: 9, speed: 50, length: 6.33, width: 2.26, height: 2.6, built: 203 },
  },
  // Sd.Kfz. 251/21 Ausf. D "Drilling" (Panzer Tracts 15-3, valka.cz/armedconflicts.com özetiyle; TM-E 30-451, Mart 1945; Catalog of
  // Enemy Ordnance, Nisan 1945; L.Dv. 4000/10; onthewaymodels.com; İngilizce Vikipedi Sd.Kfz. 251): kurulan, Ağustos 1944'te gösterilen
  // erken araç (alçak kalkan, ek zırh levhaları), üç MG 151/15'iyle (ilk 50 araç; sonrakiler MG 151/20, seri aracın kalkanı
  // belgelenemedi). Silah başına ~700 /dk; 57 g yakıcı-izli tahrip, 960 m/sn, izi 1,7 sn yanar, ~1.000 m'de kendini imha eder (menzil ve
  // tavan buradan). Kaidede dış silahlara 250'şer, ortadakine 500 hazır mermi; kaynakta pratik hız yok, yalnız "3–5 mermilik kısa
  // seriler": seri 300, ara 10 sn, dakikada ~970 (Flakvierling'in pratik/seri oranı gibi ~%45). −5…+49° (üstü ölü bölgede), tam tur, elle. 4 kişi; ön zırh 14,5 mm; 5,80 × 2,10 m, kalkan üstü modelde 2,33 m; ~8–9 t (tek
  // kaynak "8 ton"); 52,5 km/sa; en az 387 araç. Hasar ve sınıf uçak katalogunun MG 151/15'iyle (specs.ts mg15115) aynı.
  sdkfz251: {
    id: 'sdkfz251', name: 'Sd.Kfz. 251/21', short: '3×15 mm', requires: 'av_sdkfz251', range: 1000, ceiling: 1000, cls: 'hafif', barrels: 3,
    desc: L(
      'Orta zırhlı yarım paletli Sd.Kfz. 251’in açık bölmesinde, tek nişancının elle çevirdiği kaidede üç MG 151 uçak topu ("Drilling"). İlk araçlar 15 mm’lik MG 151/15 taşıyordu; mermileri 1.000 m dolayında kendini imha eder, kaide en çok 49° yükselir.',
      'Three MG 151 aircraft cannon on a hand-worked pedestal in the open compartment of the Sd.Kfz. 251 medium half-track (the "Drilling"). The first vehicles carried the 15 mm MG 151/15; its shells destroy themselves at about 1,000 m, and the mount elevates to 49° at most.',
    ),
    origin: 'Almanya', year: 1944, bore: 15, shellKg: 0.057, mag: 300, reload: 10, crew: 4,
    rate: 35, muzzleVel: 960, damage: 2.2, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 2.9, medium: false, cost: 3100, slew: 45,
    vehicle: { hull: 'Sd.Kfz. 251', drive: 'yari', armor: 1, armorMm: 14.5, weight: 8.5, speed: 52, length: 5.8, width: 2.1, height: 2.33, built: 387 },
  },
  // Flakpanzer IV Wirbelwind (historyofwar.org; tankarchives.com, Samsonov 2020; tank-afv.com; Flakvierling 38 için TM E9-228 ve MIS
  // Special Series 10): onarılmış Panzer IV gövdesi (Ausf. F–J), 16 mm'lik dokuz köşeli açık kule; Flakvierling 38 namlu başına
  // 420–480 /dk (pratik dört namluda 700–800), 20'lik şarjör, 900 m/sn, kendini imha 2.200 m; −4…+90° (alt sınır modelden: alt
  // namlular kulenin yarıklarının dibine değer). Dönüş: hidrolik 60°/sn kuşkulu, elle 28°/sn (oyunda 40). 22 t, 5,92 × 2,9 × 2,76 m,
  // 38 km/sa; Sagan'da yaklaşık 105 (kaynaklarda 86–105) dönüşüm.
  wirbelwind: {
    id: 'wirbelwind', name: 'Flakpanzer IV Wirbelwind', short: '4×20 mm', requires: 'av_wirbelwind', range: 2200, ceiling: 2200, cls: 'hafif', barrels: 4,
    desc: L(
      'Onarılmış Panzer IV gövdelerinde dokuz köşeli, üstü açık kulede dörtlü 2 cm Flakvierling 38. Dört namlu dakikada 1.800 mermiye varır; 16 mm’lik kule duvarları mürettebatı mermi parçalarına ve hafif silahlara karşı korur.',
      'A 2 cm Flakvierling 38 quad mount in a nine-sided, open-topped turret on rebuilt Panzer IV hulls. The four barrels reach about 1,800 rounds a minute; the 16 mm turret walls protect the crew from splinters and small-arms fire.',
    ),
    origin: 'Almanya', year: 1944, bore: 20, shellKg: 0.12, mag: 80, reload: 3.3, crew: 5,
    rate: 30, muzzleVel: 900, damage: 6, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 20, rank: 3.2, medium: false, cost: 4300, slew: 40,
    vehicle: { hull: 'Panzer IV', drive: 'palet', armor: 1, armorMm: 80, weight: 22, speed: 38, length: 5.92, width: 2.9, height: 2.76, built: 105 },
  },
  // Flakpanzer IV "Ostwind II" (historyofwar.org; tanks-encyclopedia.com; armedconflicts.com/valka; İngilizce Vikipedi Ostwind ve 3.7 cm
  // Flak 43; NavWeaps): Panzer IV gövdesinde büyütülmüş altı köşeli açık taret, yan yana iki Flak 43 (Flakzwilling 44); Ostbau, Ocak–Şubat
  // 1945, 1 deneme aracı (bir kaynakta 2). Flak 43: namlu başına 250 /dk, 8'lik şarjör, HE ~640 g, ~820 m/sn, en yüksek 4.800 m; −10…+90°.
  // Menzil ve tavan (4.200) kaynaksız: oyunun Flak 36 benzetmesi. Boyut ve ağırlık Ostwind I'inki (Ostwind II'ninki belgesiz); mürettebat 6
  // tahmin (Ostwind I'in 5 kişisine bir dolduran).
  ostwind2: {
    id: 'ostwind2', name: 'Ostwind II', short: '2×37 mm', requires: 'av_ostwind2', range: 4200, ceiling: 4200, cls: 'orta', barrels: 2, clip: true,
    desc: L(
      'Panzer IV gövdesinde, üstü açık büyütülmüş altı köşeli tarette yan yana iki 3,7 cm Flak 43 (Flakzwilling 44). 1945’in başında tek deneme aracı yapıldı; seri üretime girmedi.',
      'Two 3.7 cm Flak 43 guns side by side (Flakzwilling 44) in an enlarged open-topped six-sided turret on a Panzer IV hull. A single prototype was built in early 1945; it never entered production.',
    ),
    origin: 'Almanya', year: 1945, bore: 37, shellKg: 0.64, mag: 16, reload: 2, crew: 6,
    rate: 8.33, muzzleVel: 820, damage: 24, dispersion: 0.008, kind: 'tracer', burstRadius: 9, caliber: 'cannon',
    installTime: 20, rank: 5.2, medium: true, cost: 7600, slew: 35,
    vehicle: { hull: 'Panzer IV', drive: 'palet', armor: 1, armorMm: 80, weight: 25, speed: 38, length: 5.92, width: 2.95, height: 2.9 },
  },
  // Flakpanzer IV Kugelblitz (armedconflicts.com/valka; historyofwar.org; panzerworld.com; achtungpanzer.com): Panzer IV gövdesinde
  // Tiger'ın 1.900 mm'lik yatağına oturan kapalı küre taret, ikiz 3 cm Flak 103/38 (MK 103): namlu başına ~400–450 /dk, 330 g mayın
  // mermisi, 860 m/sn, kayışla 1.200 mermi (oyunda 80'lik dizi ve 5 sn yenileme); −7…+80°; hidrolik dönüş 360° 15,5 sn (~23°/sn) ya
  // da 25°/sn (60 ve 10°/sn de yazılır). 23 t (25 t da yazılır), 5,92 × 2,95 × 2,40 m; 1945'te 2–5 örnek tamamlandı.
  kugelblitz: {
    id: 'kugelblitz', name: 'Flakpanzer IV Kugelblitz', short: '2×30 mm', requires: 'av_kugelblitz', range: 2200, ceiling: 2000, cls: 'hafif', barrels: 2,
    desc: L(
      'Panzer IV gövdesinde, Tiger’ın taret yatağına oturan kapalı küre tarette ikiz 3 cm Flak 103/38. Üstü açık Wirbelwind ve Ostwind’in tersine nişancılar zırhın altında kalır; 1945’te ancak birkaç örneği tamamlandı.',
      'Twin 3 cm Flak 103/38 cannons in an enclosed ball turret on the Panzer IV hull, riding on the Tiger’s turret ring. Unlike the open-topped Wirbelwind and Ostwind its gunners stay under armour; only a few were completed in 1945.',
    ),
    origin: 'Almanya', year: 1945, bore: 30, shellKg: 0.33, mag: 80, reload: 5, crew: 5,
    rate: 13.3, muzzleVel: 860, damage: 16, dispersion: 0.009, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 20, rank: 3.6, medium: false, cost: 5800, slew: 25,
    vehicle: { hull: 'Panzer IV', drive: 'palet', armor: 2, armorMm: 80, weight: 23, speed: 38, length: 5.92, width: 2.95, height: 2.4 },
  },
  // GAZ-MM (72-K) (ru.wiki ve en.wiki 72-K, ru.wiki ГАЗ-ММ ve ГАЗ-АА; wio.ru "Soviet self-propelled flak"): 1940'ta kabul edilen 25 mm
  // 72-K'nın ilk topları 1941'de, dört tekerli arabaları yetişmediği için kamyonlara ve zırhlı trenlere kuruldu (en.wiki; ru.wiki: topun
  // dönen kısmı). GAZ-MM'li biçim Kolomna lokomotif fabrikasında, fabrika taşınınca Aralık 1941'de biterek ~200 (ru.wiki, wio.ru; sayı
  // yaklaşık, `built` yazılmadı). Kurulumun çizimi yok: masa, yükseklik ve dönüş ekseninin yeri savaş fotoğraflarından. 72-K: 7'lik
  // tarak, dakikada 240 (pratik hız belgesiz; oyunda tarak arası 1,5 sn, dakikada ~130), OZR-132 0,288 kg, 910 m/sn; alçak uçan uçağa
  // 2.400 m'ye ve 2.000 m yüksekliğe dek; −10…+85°, el çarkıyla (dönüş hızı belgesiz); 6 kişi; kalkan 1943'ten sonra, bu araçta yok.
  // GAZ-MM: 50 bg, 70 km/sa, 1,5 t yük, boş 1,75 t (savaş ağırlığı belgesiz: yükle ~3,3 t); 5,25 × 2,04 m (ГАЗ-ММ; ГАЗ-АА'da 5,335);
  // yükseklik belgesiz (modelde 2,81 m). Ölü bölge Blender modelinden: tam önde namlu kabin tavanındaki desteğe oturur (−7,3°), ±15°'ye
  // dek kabin tavanının ön kenarı (−8,4 … −9,1°), başka her yönde −10°.
  gazmm: {
    id: 'gazmm', name: 'GAZ-MM (72-K)', short: '25 mm', requires: 'av_gazmm', range: 2400, ceiling: 2000, cls: 'hafif', clip: true,
    desc: L(
      '1,5 tonluk GAZ-MM kamyonunun kasasında 25 mm 72-K otomatik topu. 1941’de topun dört tekerli arabaları yetişmeyince ilk toplar kamyonlara kuruldu; GAZ-MM’lere yaklaşık 200 top kondu.',
      'A 25 mm 72-K automatic gun on the bed of a 1.5-tonne GAZ-MM truck. In 1941 the gun’s four-wheeled carriages were not ready, so the first guns went onto trucks; about 200 were mounted on GAZ-MMs.',
    ),
    origin: 'Sovyetler Birliği', year: 1941, bore: 25, shellKg: 0.288, mag: 7, reload: 1.5, crew: 6,
    rate: 4, muzzleVel: 910, damage: 12, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 2.6, medium: false, cost: 2200, slew: 30,
    vehicle: { hull: 'GAZ-MM', drive: 'teker', armor: 0, weight: 3.3, speed: 70, length: 5.25, width: 2.04, height: 2.81 },
  },
  // BTR-152A (ru.wiki БТР-152; Kochnev, "Avtomobili Sovetskoy Armii 1946–1991"; weaponsystems.net; ru.wiki KPV ve 14,5 × 114 mm): ZiS'in
  // BTR-152'sinin açık bölmesinde ZTPU-2 (2 × KPV); 1951'de kabul, 1952–1955'te 719 adet. 8,6 t, 6,55 × 2,32 m; yükseklik 2,36 tek kaynakta
  // (modelde KPV'lerin üstü 2,51), 110 bg, yolda 65 km/sa (bir kaynakta 75); zırh en çok 13 mm, üstü açık. 150'lik kayış, iki namluda
  // 1.100–1.200 /dk, ~1.000 m/sn, B-32 64 g; uçağa etkili ~1.500 m, nişangâh 2.000 m'ye dek; −5…+80°. Kutu değişimi ve dönüş hızı belgesiz.
  btr152a: {
    id: 'btr152a', name: 'BTR-152A', short: L('2×14,5 mm', '2×14.5 mm'), requires: 'av_btr152a', range: 2000, ceiling: 1400, cls: 'hafif', barrels: 2,
    desc: L(
      'Altı tekerli BTR-152 zırhlı taşıyıcısının açık bölmesinde ZTPU-2 kaidesi: iki 14,5 mm’lik KPV ağır makinelisi. Nişancı kaideyi el çarklarıyla çevirir; 1952–1955 arasında 719 adet yapıldı.',
      'A ZTPU-2 mount with two 14.5 mm KPV heavy machine guns in the open compartment of the six-wheeled BTR-152 armoured personnel carrier. The gunner turns the mount with handwheels; 719 were built between 1952 and 1955.',
    ),
    origin: 'Sovyetler Birliği', year: 1951, bore: 14.5, shellKg: 0.064, dragC: 0.17, mag: 300, reload: 8, crew: 5,
    rate: 20, muzzleVel: 1000, damage: 2.3, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 2.25, medium: false, cost: 2000, slew: 50,
    vehicle: { hull: 'BTR-152', drive: 'teker', armor: 1, armorMm: 13, weight: 8.6, speed: 65, length: 6.55, width: 2.32, height: 2.36, built: 719 },
  },
  // BTR-152D ("Bronetankovaya tekhnika. Fotoal'bom, chast' 2"; ru.wiki ve en.wiki BTR-152): BTR-152A gövdesinde ZPTU-4 deneme aracı (1955,
  // birkaç adet, kabul edilmedi; adı yalnız İngilizce kaynaklarda). 4 × KPV: iç çift önde, dış çift arkada yüksekte, bağlantı çubuklarıyla aynı
  // açıda; 2.000 mermi, −5…+89°, havaya kolimatör nişangâh. 8,6 t, 2,71 m, 5 kişi. Albümün 6,83 m'si vinçli gövdenin boyu: model ve
  // Kubinka'daki araç erken gövde (6,55 m). Hız albümde 75, gövdenin öteki kaynaklarında 65 km/sa.
  btr152d: {
    id: 'btr152d', name: 'BTR-152D', short: L('4×14,5 mm', '4×14.5 mm'), requires: 'av_btr152d', range: 2000, ceiling: 1400, cls: 'hafif', barrels: 4,
    desc: L(
      'BTR-152’nin açık bölmesinde dört 14,5 mm’lik KPV taşıyan ZPTU-4 kaidesi: iç çift önde alçakta, dış çift arkada yüksekte. 1955’te denendi, kabul edilmedi.',
      'A ZPTU-4 mount with four 14.5 mm KPV heavy machine guns in the BTR-152’s open compartment: the inner pair low at the front, the outer pair high at the rear. It was tested in 1955 but not adopted.',
    ),
    origin: 'Sovyetler Birliği', year: 1955, bore: 14.5, shellKg: 0.064, dragC: 0.17, mag: 600, reload: 10, crew: 5,
    rate: 40, muzzleVel: 1000, damage: 2.3, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 3.05, medium: false, cost: 3700, slew: 50,
    vehicle: { hull: 'BTR-152', drive: 'teker', armor: 1, armorMm: 13, weight: 8.6, speed: 65, length: 6.55, width: 2.32, height: 2.71 },
  },
  // BTR-ZD "Skrejet" (ru.wiki BTR-D ve ZU-23-2; pvo.guns.ru; Military Balance 2024): BTR-D'nin (BMD-1'den, alüminyum zırh, 1974'ten) tavanına
  // tekerleksiz ZU-23-2: 2 × 2A14, iki namluda 2.000 /dk (pratik 400), 50'lik kutular, 980 m/sn; eğik menzil 2.500 m, yükseklik 1.500 m;
  // −10…+90°; ZAP-23 nişangâhı. BTR-D 8,0 t + tekersiz ZU ≈ 8,8 t (tahmin); 5,883 × 2,63 m, yolda 60 km/sa; yükseklik belgesiz (modelde
  // nişangâh çerçevesi 3,0 m). Kabul yılı bulunamadı: 1984 tahmin (fotoğraflar 1980'lerden). Koruma 0: nişancılar tavanda kalkansız, açıkta.
  btrzd: {
    id: 'btrzd', name: 'BTR-ZD', short: '2×23 mm', requires: 'av_btrzd', range: 2500, ceiling: 1500, cls: 'hafif', barrels: 2,
    desc: L(
      'Hava indirme birliklerinin BTR-D zırhlı taşıyıcısının tavanına tekerlekleri sökülerek kurulan ZU-23-2 ikiz 23 mm topu (“Skrejet”). Araç paraşütle atılabilir ve yüzer; iki nişancı topun arkasında açıkta oturur.',
      'A ZU-23-2 twin 23 mm gun mounted, wheels removed, on the roof of the airborne forces’ BTR-D armoured carrier (the “Skrezhet”). The vehicle can be dropped by parachute and swims; its two gunners sit in the open behind the guns.',
    ),
    origin: 'Sovyetler Birliği', year: 1984, bore: 23, shellKg: 0.19, mag: 100, reload: 9, crew: 4,
    rate: 33, muzzleVel: 970, damage: 8.8, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 3.5, medium: false, cost: 5600, slew: 45,
    vehicle: { hull: 'BTR-D', drive: 'palet', armor: 0, armorMm: 15, weight: 8.8, speed: 60, length: 5.88, width: 2.63, height: 3 },
  },
  // ZSU-57-2 (ru.wiki; Kubinka Tank Müzesi levhası; Rusça teknik kaynaklar; ayrıntı modelcinin veri dosyasında): T-54'ten türetilmiş
  // hafif gövde (yanda dört teker, 8–15 mm), üstü açık taret, 2 × S-68 (S-60 otomatiği); 4'lük tarak, 300 mermi; 2,8 kg OR-281, 1.000 m/sn;
  // namlu başına 100–120 /dk; −5…+85°, elektrikli 36°/sn; otomatik nişangâh 5.500 m'ye dek, radar yok; etkili tavan 4.000–4.500 m.
  // 28,1 t, toplar önde 8,46 × 3,27 × 2,71 m (modelde taret üstü 2,38 m, tekere göre ölçü; belgelenen değer kalır). Kabul 14 Şubat 1955,
  // Omsk 1955–1960, 857 adet (İngilizce Vikipedi'nin 2.023'ü kuşkulu).
  zsu57: {
    id: 'zsu57', name: 'ZSU-57-2', short: '2×57 mm', requires: 'av_zsu57', range: 5500, ceiling: 4000, cls: 'orta', barrels: 2, clip: true,
    desc: L(
      'T-54’ten türetilmiş hafifletilmiş gövdede, üstü açık büyük tarette iki 57 mm S-68. İki dolduran 4’lük tarakları elle sürer; radarı yoktur, nişancı önlemeyi hesaplayan otomatik bir nişangâhla nişan alır.',
      'Two 57 mm S-68 guns in a large open-topped turret on a lightened hull derived from the T-54. Two loaders feed 4-round clips by hand; there is no radar, and the gunner aims with an automatic lead-computing sight.',
    ),
    origin: 'Sovyetler Birliği', year: 1955, bore: 57, shellKg: 2.8, mag: 8, reload: 1.43, crew: 6,
    rate: 4, muzzleVel: 1000, damage: 45, dispersion: 0.007, kind: 'tracer', burstRadius: 14, caliber: 'cannon',
    installTime: 20, rank: 5.45, medium: true, cost: 9200, slew: 36,
    vehicle: { hull: L('T-54 parçalarıyla', 'T-54 based'), drive: 'palet', armor: 1, armorMm: 15, weight: 28.1, speed: 50, length: 8.46, width: 3.27, height: 2.71, built: 857 },
  },
  // ZSU-23-4M2 "Şilka" (ru.wiki: Şirokorad 1998 ve Tihonov 2010'a dayanarak; en.wiki; Rusça teknik kaynaklar): GM-575 şasisi, kapalı taret,
  // 4 × 2A7 (AZP-23 "Amur"), dört namluda en az 3.400 /dk; 23 × 152 mm, ~950–980 m/sn (ZU-23-2'nin değeri); eğik menzil 2.500 m, yükseklik
  // 1.500 m'ye dek; −4…+85°. M2: Afganistan için RPK-2 radarı ve hesaplayıcı söküldü (optik nişangâh, gece görüş aygıtı), mermi 2.000 → 3.000–
  // 4.000: radar bayrağı yok. Yıl 1978 yalnız en.wiki'den. 19–21 t, 6,495 × 3,075 × 2,644 m (radar yatıkken; M2'de radar yok), 9–15 mm.
  zsu234: {
    id: 'zsu234', name: 'ZSU-23-4M2', short: '4×23 mm', requires: 'av_zsu234', range: 2500, ceiling: 1500, cls: 'hafif', barrels: 4,
    desc: L(
      'Kapalı tarette dört 23 mm 2A7 topu taşıyan “Şilka”nın Afganistan’ın dağları için değiştirilen biçimi. Radarı ve hesaplayıcısı sökülmüş, yerine fazladan mermi konmuştur; uçaklara optik nişangâhla ateş eder.',
      'The version of the “Shilka”, with four 23 mm 2A7 cannons in an enclosed turret, adapted for the mountains of Afghanistan. Its radar and computer were removed to make room for more ammunition; it engages aircraft with an optical sight.',
    ),
    origin: 'Sovyetler Birliği', year: 1978, bore: 23, shellKg: 0.19, mag: 200, reload: 4, crew: 4,
    rate: 56.7, muzzleVel: 970, damage: 8.8, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 3.85, medium: false, cost: 9800, slew: 70,
    vehicle: { hull: 'GM-575', drive: 'palet', armor: 2, armorMm: 15, weight: 21, speed: 50, length: 6.5, width: 3.08, height: 2.64 },
  },
  // ---- İngiltere (2026-12-25) ----
  // Light Tank AA Mk I (historyofwar.org: Fletcher; armedconflicts.com; IWM H 12049, H 20269; Besa: Tank Encyclopedia, British Military Small Arms
  // Ammunition): Mk VI hafif tankının gövdesinde üstü açık kule, 4 × 7,92 mm Besa: hızlı ayarda tüfek başına 750–850 /dk, 225'lik şerit; 12,8 g mermi,
  // ağızda ~780 m/sn (belge: 27 m'de 756). Etkili menzil belgesiz: izli merminin izi 732 m'ye dek görünür, oyunda 900. Kulenin güçle mi elle mi
  // döndüğünde kaynaklar ayrışır; dönüş hızı ve şerit değiştirme süresi tahmin. 2 kişi; 5 t; 4,01 × 2,08 × 2,04 m; 56 km/sa; 4–15 mm; Mk II ile ~50.
  lightaa1: {
    id: 'lightaa1', name: 'Light AA Mk I', short: L('4×7,92 mm', '4×7.92 mm'), requires: 'av_lightaa1', range: 900, ceiling: 900, cls: 'hafif', barrels: 4,
    desc: L('Hafif tankın gövdesinde, üstü açık tarette yan yana dört 7,92 mm Besa makineli tüfeği. Çok mermi atar ama mermileri küçüktür: zırhlı taarruz uçağına az işler ve menzili kısadır.',
      'Four 7.92 mm Besa machine guns side by side in an open-topped turret on a light tank hull. It puts out a lot of bullets, but small ones: they do little to an armoured attacker, and their range is short.'),
    origin: 'Birleşik Krallık', year: 1941, bore: 7.92, shellKg: 0.0128, dragC: 0.17, mag: 900, reload: 9, crew: 2,
    rate: 53, muzzleVel: 780, damage: 0.62, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'small',
    installTime: 15, rank: 1.3, medium: false, cost: 1200, slew: 45,
    vehicle: { hull: 'Light Tank Mk VI', drive: 'palet', armor: 1, armorMm: 15, weight: 5, speed: 56, length: 4.01, width: 2.08, height: 2.04 },
  },
  // Staghound AA (T17E2; resmî Ordnance çizimleri 27.7.1944 ve veri listesi; AFV Database: Hunnicutt; WarWheels, Haugh): T17E1 gövdesinde Frazer-Nash
  // tasarımı üstü açık kule, 2 × 12,7 mm M2 HB (oyunun M2'siyle aynı veri), araçta 2.610 mermi; kutu ~350 mermi (çizimin hacminden tahmin), değişim
  // süresi tahmin. −10…+75°, dönüş 43°/sn (elektro-hidrolik; 55 diyen de var). 12,0 t, 5,44 × 2,69 × 2,42 m, 89 km/sa, kule 32 mm; 1.000 araç
  // (Ekim 1943 – Nisan 1944, Chevrolet), mürettebat 3.
  staghound: {
    id: 'staghound', name: 'Staghound AA', short: L('2×12,7 mm', '2×12.7 mm'), requires: 'av_staghound', range: 1800, ceiling: 1800, cls: 'hafif', barrels: 2,
    desc: L('ABD’de İngiliz ordusu için yapılan dört tekerlekli zırhlı aracın uçaksavar biçimi: üstü açık, güçle dönen tarette iki M2 Browning.',
      'The anti-aircraft version of the four-wheeled armoured car built in the USA for the British Army: two M2 Brownings in an open-topped, power-operated turret.'),
    origin: 'Birleşik Krallık', year: 1943, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 700, reload: 12, crew: 3,
    rate: 17.5, muzzleVel: 890, damage: 1.4, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 1.6, medium: false, cost: 1500, slew: 43,
    vehicle: { hull: 'T17E1 Staghound', drive: 'teker', armor: 1, armorMm: 32, weight: 12, speed: 89, length: 5.44, width: 2.69, height: 2.42, built: 1000 },
  },
  // Crusader III AA Mk II (en.wikipedia "Crusader tank": Bingham, Chamberlain ve Ellis; valka.cz: Milsom 1976; Quartermaster Section; Panzerserra;
  // top: NavWeaps, OP 911): Crusader III gövdesinde çok köşeli, güçle dönen kule (önü 30, yanları 14 mm; gövde önü 32 mm), 2 × 20 mm Oerlikon, namlu
  // başına 450 /dk, 60'lık tamburlar, araçta 600 mermi. Tambur değişimi belgesiz: Skink denemesinde şarjör başına 7–8,5 sn; 29 kg'lık tambur için 10. Dönüş
  // hızı tahmin (belgeden aktarılan 70°/sn, kullanımda 10°/sn ile sınırlandığı da yazılır). −10…+70°. 19,7 t; Mk II ve Mk III birlikte ~600.
  crusaderaa2: {
    id: 'crusaderaa2', name: 'Crusader AA Mk II', short: '2×20 mm', requires: 'av_crusaderaa2', range: 1900, ceiling: 1900, cls: 'hafif', barrels: 2, drum: true,
    desc: L('Crusader III tankının gövdesinde kapalı, güçle dönen tarette iki 20 mm Oerlikon. Mürettebat zırhın içindedir; tamburlar değişirken ateş kesilir.',
      'Two 20 mm Oerlikons in a closed, power-operated turret on the Crusader III tank hull. The crew is behind armour; fire stops while the drums are changed.'),
    origin: 'Birleşik Krallık', year: 1943, bore: 20, shellKg: 0.123, mag: 120, reload: 10, crew: 4,
    rate: 15, muzzleVel: 830, damage: 6, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 3.05, medium: false, cost: 3700, slew: 45,
    vehicle: { hull: 'Crusader III', drive: 'palet', armor: 2, armorMm: 32, weight: 19.7, speed: 43, length: 5.98, width: 2.77, height: 2.24 },
  },
  // Skink (Samsonov, Tank Archives 2023: Kanada arşivi RG 24 ve Temmuz 1944 kule belgesi; Canadian Arms and Armour; en.wikipedia "20 mm Polsten"; NavWeaps
  // Oerlikon): Kanada'nın Grizzly (M4A1) gövdesinde kapalı döküm kule, 4 × 20 mm Polsten (20 × 110 mm, 0,123 kg, 830 m/sn, namlu başına 450 /dk),
  // 30'luk şarjörler; denemede dördünün değişimi 14–17 sn. Yağ basınçlı dönüş 48–62°/sn (tasarım 55), ölçülen −5…+77,5°; radar yok. Kule önü 57 mm,
  // gövde önü 50 mm; 28,6 t, 5,82 × 2,62 × 2,84 m, 38,5 km/sa; 3 araç (1944). Menzil oyunun Oerlikon'uyla aynı (aynı fişek; donanma: ~1.830 m).
  skink: {
    id: 'skink', name: 'Skink', short: '4×20 mm', requires: 'av_skink', range: 1900, ceiling: 1900, cls: 'hafif', barrels: 4,
    desc: L('Kanada’nın Grizzly tankının gövdesinde kapalı döküm taret: dört 20 mm Polsten topu birlikte dakikada 1.800 mermi atar, ama dört şarjörü değiştirmek uzun sürer. 1944’te yalnız üç tane yapıldı.',
      'A closed cast turret on Canada’s Grizzly tank hull: four 20 mm Polsten guns fire 1,800 rounds a minute together, but changing all four magazines takes a while. Only three were built, in 1944.'),
    origin: 'Birleşik Krallık', year: 1944, bore: 20, shellKg: 0.123, mag: 120, reload: 15, crew: 5,
    rate: 30, muzzleVel: 830, damage: 6, dispersion: 0.012, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 20, rank: 2.92, medium: false, cost: 3300, slew: 55,
    vehicle: { hull: 'Grizzly (M4A1)', drive: 'palet', armor: 2, armorMm: 57, weight: 28.6, speed: 38.5, length: 5.82, width: 2.62, height: 2.84, built: 3 },
  },
  // Vickers Falcon (Tank Encyclopedia, M. Nash 2024: Ogorkiewicz, Armor 1971; Foss, Profile 51; Jane's 1973–75. Top: weaponsystems.net HS.831, NavWeaps):
  // Abbot gövdesinde kapalı taret, 2 × HSS 831L (30 × 170 mm, 1.080 m/sn, namlu başına 650 /dk), top başına 310 mermi (oyunda 160'lık diziler);
  // etkili menzil 2.500–3.000 m; −10…+85°, dönüş 80°/sn; hesaplayıcılı periskop, radar yok. Mermi: L sürümü 0,42 kg'dan hafifini atar (0,36,
  // aynı kovanı atan RARDEN sınıfı). 15,8 t, 2,64 × 2,51 m, 47 km/sa, 10–12 mm; boyu belgesiz (modelin gövdesi 5,2 m). Tek prototip, 1970.
  falcon: {
    id: 'falcon', name: 'Falcon', short: '2×30 mm', requires: 'av_falcon', range: 2800, ceiling: 2800, cls: 'hafif', barrels: 2,
    desc: L('Abbot kundağı motorlu obüsünün gövdesinde kapalı taret: iki 30 mm Hispano-Suiza topu dakikada 1.300 mermi atar. 1970’te denendi, hizmete girmedi.',
      'A closed turret on the Abbot self-propelled gun’s hull: two 30 mm Hispano-Suiza cannons fire 1,300 rounds a minute. Trialled in 1970, it never entered service.'),
    origin: 'Birleşik Krallık', year: 1970, bore: 30, shellKg: 0.36, mag: 160, reload: 5, crew: 3,
    rate: 21.7, muzzleVel: 1080, damage: 15, dispersion: 0.008, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 3.95, medium: false, cost: 9800, slew: 80,
    vehicle: { hull: 'FV433 Abbot', drive: 'palet', armor: 2, armorMm: 12, weight: 15.8, speed: 47, length: 5.2, width: 2.64, height: 2.51, built: 1 },
  },
  // Crusader III AA Mk I (en.wikipedia "Crusader tank": Bingham, Chamberlain ve Ellis; valka.cz: Milsom 1976; ra39-45.co.uk ve NavWeaps: İngiliz Bofors'u;
  // IWM H 28356): Crusader III gövdesinde dört yanı kapalı, üstü açık kalkan (önü 25, yanları 13 mm; gövde önü 32 mm), QF 40 mm Mk VI Bofors, dörtlü
  // tarak, araçta 160 mermi; İngiliz mermisi 0,89 kg, 853 m/sn. −10…+70°, güçle dönüş (hızı bulunamadı: tahmin). 18 t, 5,99 × 2,64 × 2,53 m,
  // 43 km/sa; 215 araç (150 diyen de var), 1943. Menzil ve atış hızı oyunun Bofors'uyla aynı.
  crusaderaa1: {
    id: 'crusaderaa1', name: 'Crusader AA Mk I', short: '40 mm', requires: 'av_crusaderaa1', range: 3800, ceiling: 3800, cls: 'orta', clip: true,
    desc: L('Crusader III tankının gövdesinde, yüksek dört yüzlü kalkanın içinde bir Bofors 40 mm. Topla aynı ateş gücü; üstü açık kalkan mürettebatı kıymıktan korur.',
      'A 40 mm Bofors inside a tall four-sided shield on the Crusader III tank hull. The same firepower as the towed gun; the open-topped shield protects the crew from splinters.'),
    origin: 'Birleşik Krallık', year: 1943, bore: 40, shellKg: 0.9, mag: 4, reload: 0.67, crew: 4,
    rate: 2, muzzleVel: 853, damage: 30, dispersion: 0.007, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 20, rank: 5.02, medium: true, cost: 5000, slew: 40,
    vehicle: { hull: 'Crusader III', drive: 'palet', armor: 1, armorMm: 32, weight: 18, speed: 43, length: 5.99, width: 2.64, height: 2.53, built: 215 },
  },
  // ---- Japonya (2026-12-25) ----
  // Type 94 altı tekerlekli kamyonda Type 98 20 mm (ja.wikipedia 九四式六輪自動貨車: Ikebe 1979, JACAR C01001640000; Taki "AA Machine Cannon Carrier" ve
  // "Type 94 6-Wheeled Truck"; topun verisi aa20j ile aynı): bilinen ilk örnek Type 94'te, seri araçlar Toyota/Nissan. 6×4, 43–68 bg benzinli, 60 km/sa,
  // 5,3 t (boş 3,5 + yük 1,5 t), 5,4 × 1,9 × 2,7 m (tente takılı). Zırhsız. Kurulumun yılı, sayısı ve ekibi bulunamadı: yıl topunki.
  type94: {
    id: 'type94', name: L('Type 94 (Type 98 20 mm)', 'Type 94 (Type 98 20 mm)'), short: '20 mm', requires: 'av_type94', range: 2000, ceiling: 2000, cls: 'hafif',
    desc: L('Japon ordusunun altı tekerlekli Type 94 kamyonunun kasasında Type 98 20 mm otomatik topu. Topla aynı ateş gücü; zırhı yok, mürettebat açıkta.',
      'A Type 98 20 mm automatic cannon on the bed of the Japanese Army’s six-wheeled Type 94 truck. The same firepower as the gun; no armour, and the crew is exposed.'),
    origin: 'Japonya', year: 1938, bore: 20, shellKg: 0.13, mag: 20, reload: 6,
    rate: 5, muzzleVel: 950, damage: 6, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 1.85, medium: false, cost: 1500, slew: 50,
    vehicle: { hull: L('Type 94 altı tekerlekli kamyon', 'Type 94 six-wheeled truck'), drive: 'teker', armor: 0, weight: 5.3, speed: 60, length: 5.4, width: 1.9, height: 2.7 },
  },
  // So-Ki (試製対空戦車 ソキ; ja.wikipedia: Tanaka 2006, Araki 2010, Sayama 2002; 九八式高射機関砲 maddesi: Sayama 2008; en.wikipedia "Type 98 20 mm AAG
  // tank": Tomczyk 2007): Type 98 Ke-Ni hafif tankının gövdesinde ikiz Type 2 20 mm (20 × 142 mm, 950 m/sn, seri 300 /dk: namlu başına sayıldı;
  // 15'lik şarjör; etkili yükseklik ~2.000 m; −15…+95°; el çarkıyla döner, dönüş hızı tahmin). 1944'te tek prototip, kabul edilmedi. Gövde 4,11 ×
  // 2,12 m, yükseklik 2,58 m, 7,2 t (Ke-Ni'nin savaş ağırlığı; aracınki belgesiz), 50 km/sa, önde 16 mm. Mürettebat 3–4 ya da 5.
  soki: {
    id: 'soki', name: 'So-Ki', short: '2×20 mm', requires: 'av_soki', range: 2000, ceiling: 2000, cls: 'hafif', barrels: 2,
    desc: L('Type 98 Ke-Ni hafif tankının taretsiz gövdesinde kalkanlı ikiz 20 mm top. 1944’te tek örnek yapıldı, kabul edilmedi.',
      'Shielded twin 20 mm guns on the turretless hull of the Type 98 Ke-Ni light tank. One was built, in 1944, and it was not adopted.'),
    origin: 'Japonya', year: 1944, bore: 20, shellKg: 0.13, mag: 30, reload: 6, crew: 5,
    rate: 10, muzzleVel: 950, damage: 6, dispersion: 0.011, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 2.5, medium: false, cost: 2700, slew: 45,
    vehicle: { hull: 'Type 98 Ke-Ni', drive: 'palet', armor: 1, armorMm: 16, weight: 7.2, speed: 50, length: 4.11, width: 2.12, height: 2.58, built: 1 },
  },
  // SUB I-2 (type61tank.la.coocan.jp: PANZER Nisan 1980, Ağustos 1986; ja.wikipedia 73式装甲車; army-guide. Top: dieschyren.de, weaponsystems.net,
  // globalsecurity): Type 73'ün Mitsubishi yapımı alüminyum gövdeli prototipi, kupolasında elle çevrilen 20 mm Rheinmetall Rh 202: 20 × 139 mm, 0,134 kg,
  // 1.050 m/sn, 880–1.030 /dk, etkili menzil 2.000 m; iki şerit. Şerit boyu (2 × 50), kutu değişimi ve dönüş hızı tahmin. Ölçüler seri Type 73'ün.
  subi2: {
    id: 'subi2', name: 'SUB I-2', short: '20 mm', requires: 'av_subi2', range: 2000, ceiling: 2000, cls: 'hafif',
    desc: L('Type 73 zırhlı personel taşıyıcısının alüminyum gövdeli prototipi: açık kupolasında iki şeritten beslenen 20 mm Rheinmetall Rh 202. Tek örnek yapıldı.',
      'An aluminium-hulled prototype of the Type 73 armoured personnel carrier, with a 20 mm Rheinmetall Rh 202 fed by two belts on its open cupola. Only one was built.'),
    origin: 'Japonya', year: 1970, bore: 20, shellKg: 0.134, mag: 100, reload: 10,
    rate: 15.8, muzzleVel: 1050, damage: 6, dispersion: 0.01, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 15, rank: 2.9, medium: false, cost: 3200, slew: 50,
    vehicle: { hull: L('Type 73 ilk örneği', 'Type 73 prototype'), drive: 'palet', armor: 1, weight: 13.3, speed: 60, length: 5.8, width: 2.9, height: 2.21, built: 1 },
  },
  // Japon Kara Öz Savunma Kuvvetleri'nin (JGSDF) ABD araçları: silah ve araç verisi ABD'ninkiyle aynı, boyaları Japon ordusunun zeytin
  // yeşili (NDS Z 8201 no 2314, 7.5Y 3/1). Sayılar ve yıllar ja.wikipedia: M16対空自走砲 (1952'den 168 araç, 1974'e dek),
  // M19対空自走砲 (1953'ten 35, 1979'a dek), M42ダスター自走高射機関砲 (1960'tan 22, 7. Tümen; Mart 1994'te iade)
  m16j: {
    id: 'm16j', name: 'M16 MGMC (JGSDF)', short: L('4×12,7 mm', '4×12.7 mm'), requires: 'av_m16j', range: 1800, ceiling: 1800, cls: 'hafif', barrels: 4,
    desc: L('ABD’nin 1952’den başlayarak Japonya’ya verdiği M16: yarı paletlinin arka bölmesinde M45 dörtlü taret. Japon kara kuvvetleri 168 aracı 1974’e dek kullandı.',
      'The M16 the United States supplied to Japan from 1952: an M45 quad mount in the rear compartment of a half-track. Japan’s ground forces used 168 of them until 1974.'),
    origin: 'Japonya', year: 1952, bore: 12.7, shellKg: 0.046, dragC: 0.17, mag: 800, reload: 12, crew: 5,
    rate: 35, muzzleVel: 890, damage: 1.4, dispersion: 0.013, kind: 'tracer', burstRadius: 0, caliber: 'heavy',
    installTime: 15, rank: 2.35, medium: false, cost: 2400, slew: 60,
    vehicle: { hull: L('M3 yarı paletli', 'M3 half-track'), drive: 'yari', armor: 1, armorMm: 12.7, weight: 8.6, speed: 72, length: 6.5, width: 1.98, height: 2.24, built: 168 },
  },
  m19a1j: {
    id: 'm19a1j', name: 'M19A1 (JGSDF)', short: '2×40 mm', requires: 'av_m19a1j', range: 3800, ceiling: 3800, cls: 'orta', barrels: 2, clip: true,
    desc: L('ABD’nin 1953’ten başlayarak Japonya’ya verdiği 35 araçtan biri: M24 Chaffee parçalarıyla kurulan gövdede üstü açık ikiz Bofors 40 mm. 1979’a dek kullanıldı.',
      'One of the 35 vehicles the United States supplied to Japan from 1953: twin 40 mm Bofors in an open mount on a hull built from M24 Chaffee parts. They served until 1979.'),
    origin: 'Japonya', year: 1953, bore: 40, shellKg: 0.9, mag: 8, reload: 0.67, crew: 6,
    rate: 4, muzzleVel: 880, damage: 30, dispersion: 0.007, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 20, rank: 5.1, medium: true, cost: 7000, slew: 40,
    vehicle: { hull: L('M24 Chaffee', 'M24 Chaffee'), drive: 'palet', armor: 1, armorMm: 12.7, weight: 18.6, speed: 56, length: 5.81, width: 2.99, height: 3.02, built: 35 },
  },
  m42j: {
    id: 'm42j', name: 'M42 (JGSDF)', short: '2×40 mm', requires: 'av_m42j', range: 3800, ceiling: 3800, cls: 'orta', barrels: 2, clip: true,
    desc: L('Japonya’nın 1960’ta M19’ların yerine aldığı 22 araçtan biri: M41 şasisinde üstü açık kulede iki Bofors 40 mm. Hepsi Hokkaido’daki 7. Tümen’deydi, sonuncusu 1994’te emekli oldu.',
      'One of the 22 vehicles Japan bought from 1960 to replace its M19s: two 40 mm Bofors in an open-topped turret on the M41 chassis. All served with the 7th Division on Hokkaido; the last retired in 1994.'),
    origin: 'Japonya', year: 1960, bore: 40, shellKg: 0.9, mag: 8, reload: 0.67, crew: 6,
    rate: 4, muzzleVel: 880, damage: 30, dispersion: 0.0065, kind: 'tracer', burstRadius: 11, caliber: 'cannon',
    installTime: 20, rank: 5.25, medium: true, cost: 7900, slew: 40,
    vehicle: { hull: L('M41 Walker Bulldog', 'M41 Walker Bulldog'), drive: 'palet', armor: 1, armorMm: 25.4, weight: 22.6, speed: 72, length: 6.36, width: 3.22, height: 2.85, built: 22 },
  },
  // ---- Radarlı 35 mm'likler ve füzeli araçlar (2027-01-02, kullanıcının listesi; ikinci nesil jetlerin karşılığı) ----
  // İkisinin topu aynı, 2 × Oerlikon KDA L/90: namlu başına 550 /dk, 550 g HEI (112 g patlayıcı), 1.175 m/sn. Mermi uçuş süresi NavWeaps'teki 35 mm
  // çizelgesinden: 1, 2, 3, 4 km'ye 0,96 / 2,18 / 3,80 / 6,06 sn (biçim katsayısı 0,14). Tapası çarpmalı, ıskalayan mermi yolun sonunda kendini
  // imha eder: yalnız doğrudan isabet. Nişan hatası ve hasar oyunun dengesine ayarlı.
  // Gepard (de.wikipedia ve en.wikipedia; kullanıcının radar çizelgesi): Leopard 1 gövdesi, 3 kişi, 47,5 t, 7,68 × 3,27 m, arama radarı kalkıkken 4,03 m (yatıkken 3,29),
  // 65 km/sa; gövde önü 70 mm. Taret 360° 4 sn'de (90°/sn), toplar 90° 2 sn'de (45°/sn), −10…+85°. Namlu başına 320 uçaksavar mermisi, hepsi 40
  // sn'den kısa sürede biter; deneyimli mürettebat ~15 dk'da yeniden doldurur. Arama radarı MPDR-12: 16 km, dakikada 60 dönüş, 15°'lik huzme, alçağı
  // da görür; izleme radarı 15 km. Atış mesafesi 3.500 m. Tavan: şartname en az 2.000 m, aynı topun çekili biçiminin (GDF) etkili menzili 4.000 m;
  // oyunda 3.000. Aralık 1976'dan 420 araç. Tepki süresi belgesiz: tahmin.
  gepard: {
    id: 'gepard', name: 'Flakpanzer Gepard', short: '2×35 mm', requires: 'av_gepard', range: 3500, ceiling: 3000, cls: 'orta', barrels: 2, radar: true,
    desc: L('Leopard 1 gövdesinde iki 35 mm Oerlikon topu ve iki radar: arkadaki dönüp duran radar çevreyi tarar, öndeki hedefi izler, hesaplayıcı nişanı verir. Kısa ve çok isabetli diziler atar; gördüğü alçak uçakları karargâha da bildirir. 640 mermisi çabuk biter, yenilenmesi uzun sürer.',
      'Two 35 mm Oerlikon cannons and two radars on a Leopard 1 hull: the one at the back spins and scans the sky, the one at the front tracks the target, and a computer lays the guns. It fires short, very accurate bursts and also reports the low flyers it sees to headquarters. Its 640 rounds go quickly and take long to replace.'),
    origin: 'Almanya', year: 1976, bore: 35, shellKg: 0.55, dragC: 0.14, mag: 640, reload: 900, crew: 3,
    rate: 18.33, muzzleVel: 1175, damage: 21, dispersion: 0.004, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 25, rank: 5.7, medium: true, cost: 21000, slew: 90, slewEl: 45, react: 5,
    fcs: { err: 0.01, lag: 0.06 }, burst: { n: 24, pause: 0.9 }, stock: { quiet: 20, ready: 0.25 }, search: { range: 16000, turn: 1, elev: 15 },
    vehicle: { hull: 'Leopard 1', drive: 'palet', armor: 2, armorMm: 70, weight: 47.5, speed: 65, length: 7.68, width: 3.27, height: 4.03, built: 420 },
  },
  // XM246 (en.wikipedia "M247 Sergeant York", ru.wikipedia "XM246"; kullanıcının radar çizelgesi): General Dynamics'in DIVAD denemesi. M48A5 gövdesi, 3
  // kişi; yan yana iki KDA, 600 mermi (ru.wikipedia 2 × 640 yazar), etkili menzil 4.060 m. Phalanx'ın radarları: arama 40 km, 8°'lik huzme; izleme 15 km.
  // 48 km/sa. 2 ilk örnek Haziran 1980'de; atış yarışında 19 hedef düşürdü ama 7 Mayıs 1981'de sözleşmeyi XM247 aldı. Ağırlığı (60 kısa ton sınırının
  // altı), taretin hızı, doldurma ve tepki süresi belgesiz: tahmin. Gövde zırhı M48A5'in (afvdatabase: önde 110 mm). Yükseklik arama radarının
  // tepesine dek (4,01 m), kullanıcının görsellerinden ölçüldü; kule tavanı 2,91 m.
  xm246: {
    id: 'xm246', name: 'XM246', short: '2×35 mm', requires: 'av_xm246', range: 4000, ceiling: 3000, cls: 'orta', barrels: 2, radar: true,
    desc: L('M48 tankının gövdesinde iki 35 mm Oerlikon topu ve gemilerdeki Phalanx’ın radarları. Arama radarı 40 km’ye dek görür ve gördüğünü karargâha bildirir. 1980’de yapılan iki ilk örnek atış yarışını kazandı, ama ordu rakibini seçti.',
      'Two 35 mm Oerlikon cannons on an M48 tank hull with the radars of the naval Phalanx gun. Its search radar sees out to 40 km and reports what it finds to headquarters. The two prototypes built in 1980 won the shoot-off, but the army chose their rival.'),
    origin: 'ABD', year: 1980, bore: 35, shellKg: 0.55, dragC: 0.14, mag: 600, reload: 900, crew: 3,
    rate: 18.33, muzzleVel: 1175, damage: 21, dispersion: 0.004, kind: 'tracer', burstRadius: 0, caliber: 'cannon',
    installTime: 25, rank: 5.8, medium: true, cost: 23000, slew: 80, slewEl: 60, react: 5,
    fcs: { err: 0.01, lag: 0.06 }, burst: { n: 24, pause: 0.9 }, stock: { quiet: 20, ready: 0.25 }, search: { range: 40000, turn: 1, elev: 8 },
    vehicle: { hull: 'M48A5 Patton', drive: 'palet', armor: 2, armorMm: 110, weight: 49, weightOf: 'M48A5', speed: 48, length: 6.87, width: 3.63, height: 4.01, built: 2 },
  },
  // Geliştirilmiş Chaparral (afvdatabase M730; weaponsystems.net M48 Chaparral; designation-systems.net MIM-72; FAS; en.wikipedia; kullanıcının füze
  // çizelgesi): son biçimi, M730A2 taşıyıcı (1986, ~500'ü M730A1'den çevrildi; zırhsız) ve ısı görüşlü M54A2 istasyonu: 5 kişi, 13,3 t,
  // 6,09 × 2,69 × 2,89 m, 275 bg, 60 km/sa. Kundakta nişancı ve dört füze, sekizi yedekte; her yöne döner,
  // −9…+90°; füze başlığı kilitlenince tek tek atılır. Radarı yok. 15–3.000 m yükseklik, 0,5–6 km. Bütün sürümler ~800 araç. MIM-72C Kasım 1978'de
  // birliklerde. Dönüş hızı ve tepki süresi belgesiz: tahmin; dört füzenin yenilenmesi ~5 dk (kullananların anlattığı).
  chaparral: {
    id: 'chaparral', name: 'Imp. Chaparral', short: 'MIM-72C', requires: 'av_chaparral', range: 6000, ceiling: 3000, cls: 'fuze',
    desc: L('Paletli taşıyıcının üstünde, içinde nişancının oturduğu dönen kundak ve dört MIM-72C: Sidewinder’ın yerden atılan biçimi. Isı güdümlü füzesi jeti arkadan çok uzaktan, önden ancak yakından görür. Füzeleri tek tek atar; dördü bitince beş dakika yenilenir.',
      'A turning mount with the gunner inside and four MIM-72Cs, the ground-launched form of the Sidewinder, on a tracked carrier. The heat-seeking missile sees a jet from far away behind it, but only from close up head-on. It fires one missile at a time; once all four are gone, reloading takes five minutes.'),
    origin: 'ABD', year: 1986, bore: 127, shellKg: 86.3, mag: 4, reload: 300, crew: 5,
    rate: 0.1, muzzleVel: 720, damage: 60, dispersion: 0, kind: 'missile', burstRadius: 0, caliber: 'cannon',
    installTime: 25, rank: 8, medium: false, cost: 26000, slew: 60, slewEl: 45, react: 8,
    stock: { quiet: 40, ready: 1 }, missile: { id: 'mim72c', min: 500, rail: 2.9 },
    vehicle: { hull: 'M730A2', drive: 'palet', armor: 0, weight: 13.3, speed: 60, length: 6.09, width: 2.69, height: 2.89, built: 500 },
  },
  // Strela-10M (9K35M; ausairpower.net; weaponsystems.net SA-13; tank-afv.com; en.wikipedia; kullanıcının füze ve radar çizelgesi): MT-LB gövdesi, 3 kişi
  // zırhın içinde (7 mm), 12,3 t, 6,45 × 2,85 m, atışa kalkıkken 3,8 m, 61,5 km/sa. Kule 100°/sn döner, rampa 50°/sn kalkar, −5…+80°. Tepki süresi
  // 8,5 sn; dört füze atışa hazır, dördü içeride, yenilenmesi ~3 dk. 0,8–5 km, 25–3.500 m yükseklik. Uzaklığı ölçen 9S86 radarı 10 km; arama radarı yok.
  // Doğu Alman ordusunun aracı.
  strela10: {
    id: 'strela10', name: 'Strela-10M', short: '9M37M', requires: 'av_strela10', range: 5000, ceiling: 3500, cls: 'fuze',
    desc: L('Doğu Alman ordusunun MT-LB gövdesindeki füze aracı: çok çabuk dönen kulesinde dört 9M37M, mürettebatı zırhın içinde. Küçük ısı güdümlü füzesi jeti arkadan uzaktan, önden ancak yakından görür. Füzeleri tek tek atar; dördü bitince üç dakika yenilenir.',
      'The East German army’s missile carrier on an MT-LB hull: four 9M37Ms on a very fast-turning turret, with the crew behind armour. The small heat-seeking missile sees a jet from far away behind it, but only from close up head-on. It fires one missile at a time; once all four are gone, reloading takes three minutes.'),
    origin: 'Almanya', year: 1979, bore: 120, shellKg: 39.2, mag: 4, reload: 180, crew: 3,
    rate: 0.1, muzzleVel: 700, damage: 30, dispersion: 0, kind: 'missile', burstRadius: 0, caliber: 'cannon',
    installTime: 25, rank: 8, medium: false, cost: 26000, slew: 100, slewEl: 50, react: 8.5,
    stock: { quiet: 40, ready: 1 }, missile: { id: '9m37m', min: 800, rail: 2.2 },
    vehicle: { hull: 'MT-LB', drive: 'palet', armor: 2, armorMm: 7, weight: 12.3, speed: 61.5, length: 6.45, width: 2.85, height: 3.8 },
  },
};

/**
 * Mermi yavaşlaması: v' = -k·v², k = C·A/m. C'nin tek değeri kaynaktaki üç silahı tutar: 20 mm 6 sn'de 2.200 m, 37 mm 14 sn'de
 * 4.200 m, 88 mm 30 sn'de 9.900 m (savaş dönemi tablolarından).
 */
const SHELL_DRAG = 0.26;

/** Silahın sürüklenme sabiti k (1/m). */
export function shellDrag(w: AAWeaponDef): number {
  const r = w.bore / 2000;
  return ((w.dragC ?? SHELL_DRAG) * Math.PI * r * r) / w.shellKg;
}

/** Fabrikada bir topun üretim süresi (sn): fiyatıyla orantılı, uçak süreleriyle aynı düzeyde. */
export function gunBuildTime(w: AAWeaponDef): number {
  return Math.round(Math.max(20, w.cost / 25));
}

/** Şarjör değiştirme ya da dizi arası duraklama dahil saniyedeki pratik atış (eğitimli mürettebat). */
export function practicalRate(w: AAWeaponDef): number {
  if (w.burst) return w.burst.n / (w.burst.n / w.rate + w.burst.pause);
  return w.mag > 0 ? w.mag / (w.mag / w.rate + w.reload) : w.rate;
}

/** Ekranda gösterilen dakikadaki pratik atış: şarjörlü topta yaklaşıktır, yüzün üstünde onluğa, altında beşliğe yuvarlanır. */
export function practicalPerMin(w: AAWeaponDef): number {
  const v = practicalRate(w) * 60;
  if (w.mag <= 0) return Math.round(v);
  const step = v >= 100 ? 10 : 5;
  return Math.round(v / step) * step;
}

/** s metre gitmek için uçuş süresi (sn). */
export function flightTime(w: AAWeaponDef, s: number): number {
  const k = shellDrag(w);
  return (dm.exp(k * s) - 1) / (k * w.muzzleVel);
}

export const AA_WEAPON_ORDER: AAWeaponId[] = [
  'mg', 'dshk', 'aa20j', 'aa20', 'oerlikon', 'mg4', 'aa25j', 'aa20q',
  'aa37', 'aa37m', 'aa61k', 'aa40', 'aa57',
  'aa75j', 'aa76', 'aa88j', 'aa85', 'aa88', 'aa94', 'aa90', 'aa41', 'aa105', 'aa100', 'aa113', 'aa120', 'aa120j', 'aa128',
  // Araçlar güce göre (ağaçtaki sıra): hafifler, sonra ortalar
  'lightaa1', 'm13', 'staghound', 'type94', 'btr152a', 'flakpz1', 'm16', 'm16j', 'soki', 'gazmm', 'subi2', 'skink', 'crusaderaa2', 'btr152d', 'sdkfz251',
  'wirbelwind', 'btrzd', 'kugelblitz', 'm163', 'zsu234', 'falcon',
  'sdkfz62', 'crusaderaa1', 'm19a1', 'm19a1j', 'ostwind2', 'm42', 'm42j', 'zsu57', 'gepard', 'xm246',
  'strela10', 'chaparral',
];

/** Araçlı uçaksavarlar, güce göre. */
export const AA_VEHICLE_ORDER: AAWeaponId[] = AA_WEAPON_ORDER.filter((id) => AA_WEAPONS[id].vehicle);

/** Füzeli araçlardan taraf başına en çok bu kadarı: her hava üssü için iki (2027-01-02; world.ts `missileVehicles`). */
export const MISSILE_VEHICLES_PER_BASE = 2;

/** Araçlı uçaksavar mı (hangarda kendi sekmesi, bataryada siperi ve ölü bölgesi var). */
export const isVehicle = (id: AAWeaponId): boolean => !!AA_WEAPONS[id].vehicle;

/**
 * Hava savunmasının ülke ağaçları (2026-12-23, kullanıcı: "hava savunma ağaçları ülkelere göre ayrılmalı"): ülke seçen taraf yalnız
 * kendi ülkesinin toplarını ve araçlarını araştırır ve üretir (ağacın kuruluşu tech.ts `aaNationPaths`). Ordusunda yaygın kullanılan
 * yabancı tasarımlar birden çok ülkede: Bofors 40 mm ABD, İngiltere ve Japonya'da (Singapur ve Cava'da alınan 60 top kullanıldı, kopyası
 * Type 5'ten ancak birkaç on tane yapıldı), Oerlikon 20 mm İngiltere ve ABD'de (en çok ABD üretti), M2 Browning
 * İngiltere'de de (Ödünç Verme ile; İngiliz ağacının başlangıç silahı). Ülkesiz (karışık) taraf ortak ağaçta kalır.
 */
export const AA_NATION_GUNS: Record<NationId, readonly AAWeaponId[]> = {
  us: ['mg', 'mg4', 'oerlikon', 'aa37m', 'aa40', 'aa90', 'aa120', 'm13', 'm16', 'm163', 'm19a1', 'm42', 'xm246', 'chaparral'],
  uk: ['mg', 'oerlikon', 'aa40', 'aa94', 'aa113', 'lightaa1', 'staghound', 'skink', 'crusaderaa2', 'falcon', 'crusaderaa1'],
  de: ['aa20', 'aa20q', 'aa37', 'aa88', 'aa41', 'aa105', 'aa128', 'flakpz1', 'sdkfz251', 'wirbelwind', 'kugelblitz', 'sdkfz62', 'ostwind2', 'gepard', 'strela10'],
  su: ['dshk', 'aa61k', 'aa57', 'aa76', 'aa85', 'aa100', 'btr152a', 'gazmm', 'btr152d', 'btrzd', 'zsu234', 'zsu57'],
  jp: ['aa20j', 'aa25j', 'aa40', 'aa75j', 'aa88j', 'aa120j', 'type94', 'soki', 'm16j', 'subi2', 'm19a1j', 'm42j'],
};

/**
 * Ülkenin başlangıç topu: araştırması baştan açık, yeni batarya ikisiyle kurulur. Ülkenin en hafif topu (Almanya'da 2 cm Flak, Japonya'da
 * Type 98: oyunda daha hafifi yok). Ülkesiz tarafta M2 Browning.
 */
export const AA_STARTER: Record<NationId, AAWeaponId> = { us: 'mg', uk: 'mg', de: 'aa20', su: 'dshk', jp: 'aa20j' };

export const aaStarter = (nation?: NationId): AAWeaponId => (nation ? AA_STARTER[nation] : 'mg');

/** Top ya da araç bu ülkenin ağacında mı (ülkesiz tarafta hepsi). */
export function aaInNation(nation: NationId | undefined, id: AAWeaponId): boolean {
  return !nation || AA_NATION_GUNS[nation].includes(id);
}

const DEG_ = Math.PI / 180;

/**
 * Aracın namlusunun gövdeye göre az (rad; 0 ileri, artı aracın soluna) yönünde inebileceği en düşük açı (rad): kabinin ve gövdenin
 * üstünden ateş edemediği ölü bölge, Blender modelinden ölçülür (aaVehicleGeo.ts). Ölçüsü olmayan araçta ve topta yalnız beşik sınırı.
 */
export function vehicleFloor(id: AAWeaponId, az: number): number {
  const g = AA_VEHICLE_GEO[id];
  if (!g) return -10 * DEG_;
  let a = (az / DEG_) % 360;
  if (a < 0) a += 360;
  const f = a / g.step;
  const i = Math.floor(f);
  const n = g.dead.length;
  const v0 = g.dead[i % n];
  const v1 = g.dead[(i + 1) % n];
  return Math.max(g.elev[0], v0 + (v1 - v0) * (f - i)) * DEG_;
}

/** Aracın beşiğinin yükselme sınırı (rad). */
export function vehicleMaxElev(id: AAWeaponId): number {
  return (AA_VEHICLE_GEO[id]?.elev[1] ?? 85) * DEG_;
}

/** Namlunun hiç geçemediği dilim var mı (taret o yönü dolaşarak döner). */
export function vehicleWall(id: AAWeaponId): boolean {
  const g = AA_VEHICLE_GEO[id];
  return !!g && g.dead.some((v) => v > g.elev[1]);
}
