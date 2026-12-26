// Flare ve chaff atıcıları (2026-12-26): gerçek sistemler, saf veri. Atış ve kural sim/decoys.ts'te.
//
// AN/ALE-29: 1966'da Vietnam'a giden F-8'lere takıldı (Project Shoehorn). Karnında arka arkaya iki kutu, her birinde 30 fişek; kolay
// kullanım için birine flare (Mk 46), öbürüne chaff (RR-129) dolduruluyordu. Pilot kanopi kenarındaki düğmeyle tek tek atardı.
// Kaynaklar: F-8 NATOPS el kitabı (mcthag.blogspot.com), navyaviation.tpub.com (ALE-29A: blokta 30 yuva), hushkit.net. Kutuların gövdedeki
// tam yeri hiçbir kaynakta yok: yaklaşık (ana takım yuvalarının ardı, karın yüzgeçlerinin arası); boyadaki levhalarla aynı yerde
// (tools/blender/ozel_f8u.py ALE).

export interface DecoyDef {
  name: string;
  flares: number;
  chaff: number;
  /** Kutuların ağzı, gövde ekseninde (+x sol, +y yukarı, +z ileri; m): flare ve chaff kutusu. */
  at: { flare: readonly [number, number, number]; chaff: readonly [number, number, number] };
}

export const DECOYS = {
  ale29: { name: 'AN/ALE-29', flares: 30, chaff: 30, at: { flare: [0, -1.05, -1.12], chaff: [0, -1.06, -1.54] } },
} as const satisfies Record<string, DecoyDef>;
