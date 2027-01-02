// Uçak radarları (2026-12-26): gerçek sistemler, saf veri. Kaynakların vermediği değer yanında "yaklaşık" yazar.
//
// Radar güdümlü füze (MissileDef.seeker 'sarh') kendi radarını taşımaz: burnundaki alıcı, atan uçağın radarının hedefte yansıyan ışınına
// gider. Bu yüzden isabeti füzeden çok uçağa bağlıdır: radar hedefi uzaktan, alçakta (yer yankısı) ya da konisinin dışında göremezse füze
// de göremez. Hesabı sim/missiles.ts illumination().

export interface RadarDef {
  name: string;
  /** Mesafe radarı: yalnız nişangâha uzaklık verir, hedef aramaz ve füze yöneltemez. */
  ranging?: boolean;
  /** Avcı boyundaki hedefi (radar kesiti 5 m²) izleyebildiği uzaklık (m); büyük hedefte kesitin dördüncü köküyle uzar. */
  track: number;
  /** Antenin bakabildiği yarım açı (°, burundan). */
  cone: number;
  /** Radar güdümlü füzeyi yöneltebiliyorsa: iyi koşulda nişanın hedefin üstünde gezindiği yarıçap (m). Küçük olan daha isabetli radardır. */
  guide?: number;
  /** Yer yankısının içinden seçme payı (0: alçaktaki hedefi göremez … 1: aşağıyı da temiz görür). */
  lookDown: number;
}

export const RADARS = {
  // A-4 nişangâhını besleyen mesafe radarı: 450–9.000 ft (F-86F uçuş el kitabı). F-100D ve F-84F'te yalnız bu var.
  apg30: { name: 'AN/APG-30', ranging: true, track: 2740, cone: 9, lookDown: 0 },
  // MiG-19S'lerin çoğundaki mesafe radarı (en wikipedia); nişangâhı besler, uzaklığı APG-30'a yakın alındı
  srd3: { name: 'SRD-3M', ranging: true, track: 2500, cone: 9, lookDown: 0 },
  // MiG-19P'nin arama ve atış radarı RP-5 (en wikipedia, RP-1 Izumrud ailesi): bombardıman uçağını ~12, avcıyı ~4 km'den izler (yaklaşık); biri hava
  // girişinin üst dudağında, biri ortasında iki anteni var. Füze yöneltmez
  izumrud: { name: 'RP-5 Izumrud', track: 4000, cone: 30, lookDown: 0.03 },
  // MiG-21F-13 ve Su-7B'nin konisindeki mesafe radarı; uzaklığı yaklaşık
  srd5: { name: 'SRD-5M', ranging: true, track: 3000, cone: 9, lookDown: 0 },
  // Hunter'ın burun konisindeki mesafe radarı (ARI 5820): jiroskoplu nişangâhı besler; uzaklığı APG-30'a yakın alındı. Scimitar'ın burnunda da
  // yalnız mesafe radarı var; tipini kaynak vermiyor, aynısı sayıldı (yaklaşık)
  ari5820: { name: 'ARI 5820', ranging: true, track: 2700, cone: 9, lookDown: 0 },
  // Javelin'in gece avcısı radarı (GEC; AI Mk. IXC'nin geliştirilmişi, 200 kW): hedefi arayıp kilitlenince izler, arkadaki radar subayı kullanır
  // (en wikipedia, Aircraft interception radar). Uzaklığı, yana ve aşağıya bakış payı yaklaşık. Füze yöneltmez
  ai17: { name: 'AI.17', track: 15000, cone: 45, lookDown: 0.05 },
  // Lightning'in tek darbeli önleme radarı (Ferranti AIRPASS): bir Tu-95'i 40 milden (64 km) bulurdu (en wikipedia, AI.23); avcı boyundaki hedefe
  // uzaklığı, yana ve aşağıya bakış payı yaklaşık. Füze yöneltmez
  ai23: { name: 'AI.23', track: 27000, cone: 45, lookDown: 0.05 },
  // F-104A'nın atış kontrol sistemi: 20 deniz mili arama, 10 deniz milinden yakında kilitlenme (Flight, 1958; Baugher), 45° yana bakış; aşağıya
  // bakış payı yaklaşık. Füze yöneltmez, yalnız topu ve Sidewinder'ı besler.
  asg14: { name: 'AN/ASG-14T-1', track: 15000, cone: 45, lookDown: 0.06 },
  // F-104G'nin çok amaçlı radarı (Autonetics; Ulm'de Telefunken lisansla yaptı): hava hedefi, yer haritası, arazi uyarısı. F-104A'nınkinden güçlü;
  // izleme uzaklığı ve aşağıya bakış payı yaklaşık. Füze yöneltmez
  nasarr: { name: 'NASARR F15A-41B', track: 18500, cone: 45, lookDown: 0.09 },
  // F-104J'ninki yalnız hava hedefine ayarlı F15J-31; sayıları G'ninkiyle aynı sayıldı
  nasarrj: { name: 'NASARR F15J-31', track: 18500, cone: 45, lookDown: 0.09 },
  // T-2'nin arama ve uzaklık radarı, F-1'inki onun yer hedefine de ayarlı hâli (Mitsubishi Electric; en ve ja wikipedia). Uzaklık kaynaklarda yok:
  // F-104'ünkinden küçük anten, yaklaşık. Füze yöneltmez
  jawg11: { name: 'J/AWG-11', track: 13000, cone: 40, lookDown: 0.05 },
  jawg12: { name: 'J/AWG-12', track: 13000, cone: 40, lookDown: 0.07 },
  // Crusader'ın arama ve atış radarı (F-8D'yle geldi, F-8C'lere sonradan takıldı): AIM-9C'yi yöneltir. Avcı boyu hedefe ~20 mil (sonraki
  // APQ-134'ün değeri; APQ-83 için biraz kısaltıldı, yaklaşık), "kendi irtifasının altındaki hedefi göremez" (hushkit.net, F-8 pilotları)
  apq83: { name: 'AN/APQ-83', track: 26000, cone: 45, guide: 2.6, lookDown: 0.08 },
} as const satisfies Record<string, RadarDef>;
