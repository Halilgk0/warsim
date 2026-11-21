// Erken ihbar radarlarının tanımları ve kapsama hesabı: saf veri, simülasyon ve arazi bilmez (ansiklopedi ve hangar da okur).
// Sistem kimlikleri kayıtlara yazılır, değişmez.
//
// Kaynaklar (2026-11-21): Wikipedia "Freya radar", "Chain Home", "Chain Home Low", "SCR-270", "AMES Type 7", "Wassermann radar",
// "AN/CPS-1". Kaynakta olmayan değerler `// tahmin` ile işaretli.
//
// Alçak kapsama: yer yansıması ilk lobu kaldırır. Lob açısı θp = λ/(4h) (λ dalga boyu, h antenin yerden yüksekliği). Hedefin radar
// ufku üstündeki açısı θh ise menzil çarpanı sin(π/2 · min(1, θh/θp)). Ölçek kaynak tablolarıyla tutturuldu (docs/PLAN.md "Radarlar
// gerçek sistemler oluyor"): SCR-270 tek bombardıman 305 m'de 32 km, 6.100 m'de 160 km; Wassermann 50 m'de 35 km, 6.000 m'de 190 km.
// Uzun dalgalı, alçak antenli radar alçak uçağı geç görür; mikrodalga (MEW) ufka kadar görür.

import { L } from '../../i18n';

export type RadarSetId = 'freya' | 'chainhome' | 'scr270' | 'type7' | 'wassermann' | 'mew';

export interface RadarSetDef {
  id: RadarSetId;
  name: string;
  short: string;
  /** Ülke (anahtar, ekranda originName ile çevrilir) ve hizmete giriş yılı. */
  origin: string;
  year: number;
  /** Açan araştırma. */
  requires: string;
  /** Kısa tanıtım: kaynaklı bilgi ve oyundaki davranış. */
  desc: string;
  /** Orta bombardıman uçağına (He 111 boyu) karşı en uzak tespit (m). */
  rangeBomber: number;
  /** Dalga boyu (m). */
  wavelength: number;
  /** Anten merkezinin yerden yüksekliği (m). */
  antennaHeight: number;
  /** Dönen antende bir tur (sn); sabit antende okuma aralığı. */
  period: number;
  rotates: boolean;
  /** Sabit antenin gördüğü yelpaze (derece, toplam; yapının önüne doğru). */
  sector?: number;
  /** Bundan yakını görülmez (m). */
  minRange?: number;
  /** Ölçüm hatası (1σ): menzil (m), kerteriz (derece). */
  rangeErr: number;
  bearingErr: number;
  /** Yükseklik ölçümü (1σ): sabit (m) ya da açı (derece; uzaklıkla büyür). Yoksa yükseklik ölçemez. */
  height: { m?: number; deg?: number } | null;
  /** Başka sistemden bu sisteme çevirme bedeli (kr) ve süresi (sn); o sırada radar susar. */
  cost: number;
  refitTime: number;
  /** Botun ve yeni istasyonun tercihi (büyük olan önce). */
  rank: number;
}

/** Menzil tanımındaki hedefin boyu (He 111: açıklık 22,6 m × 0,48). */
export const RADAR_REF_SIZE = 10.8;
/** Etkin dünya yarıçapı (4/3 kuralı, m). */
const KRE = (4 / 3) * 6371000;

export const RADAR_SETS: Record<RadarSetId, RadarSetDef> = {
  freya: {
    id: 'freya', name: 'FuMG 80 Freya', short: 'Freya', origin: 'Almanya', year: 1939, requires: 'radar_ew1',
    desc: L(
      'Alman erken ihbar radarı: 2,4 m dalga boyu, dönen kabinin üstünde dipol dizisi. 120 km’den görür, yükseklik ölçemez; alçak antenli olduğundan alçak uçağı geç fark eder. 1.000’den fazla yapıldı.',
      'German early-warning radar: 2.4 m wavelength, a dipole array on a rotating cabin. Sees out to 120 km but cannot measure height; with its low antenna it picks up low flyers late. More than 1,000 were built.',
    ),
    rangeBomber: 120000, wavelength: 2.4, antennaHeight: 6.5,
    period: 20, // tahmin: anten elle döndürülürdü
    rotates: true,
    rangeErr: 1000, bearingErr: 1.5, // tahmin
    height: null, cost: 4000, refitTime: 120, rank: 1,
  },
  chainhome: {
    id: 'chainhome', name: 'Chain Home (AMES Type 1)', short: 'Chain Home', origin: 'Birleşik Krallık', year: 1938, requires: 'radar_ch',
    desc: L(
      'İlk erken ihbar ağı: 110 m’lik çelik verici ve 73 m’lik ahşap alıcı kuleleri, ~12 m dalga boyu. Dönmez: yalnız önündeki ~100°’lik yelpazeyi görür, 190 km’ye kadar. Yüksekliği kabaca ölçer; alçak uçan uçak altından geçer, 8 km’den yakını görmez.',
      'The first early-warning network: 110 m steel transmitter and 73 m wooden receiver towers, ~12 m wavelength. It does not rotate: it watches only the ~100° fan in front of it, out to 190 km. It measures height roughly; low flyers slip underneath, and it cannot see closer than 8 km.',
    ),
    rangeBomber: 190000, wavelength: 12, antennaHeight: 65,
    period: 10, rotates: false, sector: 100, minRange: 8000,
    rangeErr: 1000, bearingErr: 5, height: { deg: 0.5 }, // yükseklik isabeti tahmin
    cost: 9000, refitTime: 300, rank: 1.2,
  },
  scr270: {
    id: 'scr270', name: 'SCR-270', short: 'SCR-270', origin: 'ABD', year: 1940, requires: 'radar_270',
    desc: L(
      'ABD Ordusunun uzun menzilli radarı (Pearl Harbor’da gelen dalgayı gören): 2,8 m dalga boyu, dakikada bir tur. Tek bombardımanı 6 km’de 160 km’den görür, ama isabeti kaba (6 km, 2°) ve yükseklik ölçemez; temas seyrek tazelenir.',
      'The US Army’s long-range radar (the one that saw the raid coming at Pearl Harbor): 2.8 m wavelength, one turn a minute. It sees a lone bomber at 6 km height from 160 km, but its accuracy is coarse (6 km, 2°) and it cannot measure height; contacts refresh slowly.',
    ),
    rangeBomber: 200000, wavelength: 2.83, antennaHeight: 11,
    period: 60, rotates: true, rangeErr: 3200, bearingErr: 2, height: null, cost: 6000, refitTime: 150, rank: 2.5,
  },
  type7: {
    id: 'type7', name: 'AMES Type 7', short: 'Type 7', origin: 'Birleşik Krallık', year: 1941, requires: 'radar_t7',
    desc: L(
      'Britanya’nın yer kontrollü önleme radarı: 1,5 m dalga boyu, dakikada 6 tur, ekranda 360° harita. Yüksekliği 500 m isabetle ölçer, kerterizde 1,5°: avcıyı doğru irtifaya yönlendirir. Pratik menzili ~140 km.',
      'Britain’s ground-controlled interception radar: 1.5 m wavelength, 6 turns a minute, a 360° map display. It measures height to 500 m and bearing to 1.5°, so fighters are vectored to the right altitude. Practical range ~140 km.',
    ),
    rangeBomber: 140000, wavelength: 1.5, antennaHeight: 6,
    period: 10, rotates: true, rangeErr: 500, bearingErr: 1.5, height: { m: 500 }, // menzil isabeti tahmin
    cost: 8000, refitTime: 200, rank: 3,
  },
  wassermann: {
    id: 'wassermann', name: 'FuMG 402 Wassermann', short: 'Wassermann', origin: 'Almanya', year: 1942, requires: 'radar_ew2',
    desc: L(
      'Dört Freya dizisi 40 m’lik dönen direkte: uzun menzilli Alman erken ihbar radarı. 6 km’deki uçağı 190 km’den, 50 m’dekini 35 km’den görür; menzilde ±300 m, kerterizde ±¼°, yükseklikte ±¾° isabet.',
      'Four Freya arrays on a 40 m rotating mast: Germany’s long-range early-warning radar. It sees an aircraft at 6 km height from 190 km and one at 50 m from 35 km; accurate to ±300 m in range, ±¼° in bearing and ±¾° in elevation.',
    ),
    // Anten merkezi modelde (Wassermann L, 30 m dizi) yerden ~22 m
    rangeBomber: 210000, wavelength: 2.4, antennaHeight: 22,
    period: 15, // tahmin
    rotates: true, rangeErr: 300, bearingErr: 0.25, height: { deg: 0.75 }, cost: 9000, refitTime: 300, rank: 3.5,
  },
  mew: {
    id: 'mew', name: 'AN/CPS-1 MEW', short: 'MEW', origin: 'ABD', year: 1944, requires: 'radar_mew',
    desc: L(
      'MIT Radyasyon Laboratuvarı’nın mikrodalga erken ihbar radarı: 10 cm dalga boyu, dakikada 10 tur, çok dar yatay hüzme. 320 km menzil; ufka çok yakın tarar, alçak uçan uçağı da görür. Yükseklik ölçemez.',
      'The MIT Radiation Laboratory’s microwave early-warning radar: 10 cm wavelength, 10 turns a minute, a very narrow horizontal beam. 320 km range; it scans very close to the horizon and sees low flyers too. It cannot measure height.',
    ),
    rangeBomber: 320000, wavelength: 0.094, antennaHeight: 10,
    period: 6, rotates: true, rangeErr: 300, bearingErr: 0.5, // isabet tahmin (kaynak: "yüksek")
    height: null, cost: 12000, refitTime: 240, rank: 5,
  },
};

export const RADAR_SET_ORDER: RadarSetId[] = ['freya', 'chainhome', 'scr270', 'type7', 'wassermann', 'mew'];

/**
 * Hedefin radar ufku üstündeki açısı (rad). dh: hedefin antene göre yüksekliği, d: yatay uzaklık, hEff: antenin çevre araziye göre
 * yüksekliği (tepedeki radarın ufku alçalır).
 */
export function elevationAboveHorizon(dh: number, d: number, hEff: number): number {
  return dh / Math.max(d, 1) - d / (2 * KRE) + Math.sqrt((2 * Math.max(hEff, 1)) / KRE);
}

/** İlk lobun altında kalan hedefin menzil çarpanı (0..1). */
export function lobeFactor(def: RadarSetDef, hEff: number, theta: number): number {
  if (theta <= 0) return 0;
  const tp = def.wavelength / (4 * Math.max(hEff, 1));
  return Math.sin((Math.PI / 2) * Math.min(1, theta / tp));
}

/** Boyu `size` olan hedefi bu açıda görebileceği en uzak mesafe (m). */
export function detectRange(def: RadarSetDef, size: number, hEff: number, theta: number): number {
  return def.rangeBomber * Math.sqrt(size / RADAR_REF_SIZE) * lobeFactor(def, hEff, theta);
}

/** Düz arazide, `alt` yüksekliğindeki `size` boyunda hedefin görüldüğü en uzak mesafe (m): panel ve ansiklopedi için. */
export function flatRange(def: RadarSetDef, size: number, alt: number): number {
  const h = def.antennaHeight;
  let best = 0;
  for (let d = 500; d < 700000; d += 500) {
    const th = elevationAboveHorizon(alt - h, d, h);
    if (th <= 0) break;
    if (detectRange(def, size, h, th) >= d) best = d;
  }
  return best;
}

/** Temasın radar izi tazeliği (sn): bir taramayı kaçırsa da düşmesin. */
export function radarTtl(def: RadarSetDef): number {
  return def.period * 2.2 + 4;
}
