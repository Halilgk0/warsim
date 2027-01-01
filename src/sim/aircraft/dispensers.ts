// Flare ve chaff atıcıları (2026-12-26): gerçek sistemler, saf veri. Atış ve kural sim/decoys.ts'te.
//
// AN/ALE-29: 1966'da Vietnam'a giden F-8'lere takıldı (Project Shoehorn). Karnında arka arkaya iki kutu, her birinde 30 fişek; kolay
// kullanım için birine flare (Mk 46), öbürüne chaff (RR-129) dolduruluyordu. Pilot kanopi kenarındaki düğmeyle tek tek atardı.
// Kaynaklar: F-8 NATOPS el kitabı (mcthag.blogspot.com), navyaviation.tpub.com (ALE-29A: blokta 30 yuva), hushkit.net. Kutuların gövdedeki
// tam yeri hiçbir kaynakta yok: yaklaşık (ana takım yuvalarının ardı, karın yüzgeçlerinin arası); boyadaki levhalarla aynı yerde
// (tools/blender/ozel_f8u.py ALE).
//
// AN/ALE-40 (2027-01-01): bir kutusu 30 chaff ya da 15 flare alır. Uçakların gerçekte aldığı zamanlar kendi dönemlerinden sonradır:
//  - Buccaneer S.2: RAF'ın 1986–89 yenilemesi (ASR.1012), Woodford'da 42 uçak; yeri egzoz kaportalarının arka altı
//    (avroheritagemuseum.co.uk, thunder-and-lightnings.co.uk). Kutu sayısını hiçbir kaynak vermiyor: yanda ikişer kutu (toplam 30 flare +
//    60 chaff) varsayım.
//  - F-104G: ALE-40(N), deniz havacılığının MFG 2 alayında 48 uçak (1982–84); gövdenin arka ucunda saat 4 ve 8 yönünde, sağda 30 chaff,
//    solda 15 flare (916-starfighter.de).
// Atıcısı hiç olmayanlar: Lightning (radar uyarısı da yoktu), F-100D; Hunter F.6, Javelin, Scimitar ve Venom bunlar çıkmadan hizmetten
// ayrıldı. Öteki jetlerde belgesi bulunamadı, eklenmedi.

export interface DecoyDef {
  name: string;
  flares: number;
  chaff: number;
  /** Kutuların ağzı, gövde ekseninde (+x sol, +y yukarı, +z ileri; m): flare ve chaff kutusu. */
  at: { flare: readonly [number, number, number]; chaff: readonly [number, number, number] };
  /** Kutular gövdenin iki yanında: verilen yer soldaki, fişekler sırayla iki yandan çıkar. */
  both?: boolean;
  /** Fişeğin yana atılan payı (0: dümdüz aşağı, 1: yatay): saat 4 ve 8 yönündeki kutu 0,87. */
  side?: number;
}

export const DECOYS = {
  ale29: { name: 'AN/ALE-29', flares: 30, chaff: 30, at: { flare: [0, -1.05, -1.12], chaff: [0, -1.06, -1.54] } },
  ale40: { name: 'AN/ALE-40', flares: 30, chaff: 60, both: true, at: { flare: [1.33, -0.61, -3.5], chaff: [1.33, -0.66, -3.05] } },
  ale40n: { name: 'AN/ALE-40(N)', flares: 15, chaff: 30, side: 0.87, at: { flare: [0.55, 0, -5.2], chaff: [-0.55, 0, -5.2] } },
} as const satisfies Record<string, DecoyDef>;
