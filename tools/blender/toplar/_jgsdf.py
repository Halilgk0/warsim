# Japon Kara Öz Savunma Kuvvetleri (JGSDF) boyası (2026-12-25): ABD'den gelen M16, M19A1 ve M42A1 aynı geometriyle, yalnız başka boyayla.
# Renk: OD rengi, NDS Z 8201 renk no 2314, Munsell 7.5Y 3/1 (Japon Savunma Bakanlığı DSP Z 8001D şartnamesi böyle verir) → sRGB
# (76, 72, 63). Tsuchiura garnizonundaki JGSDF M42'sinin fotoğrafından okunan ton da bu (70, 67, 54 … 88, 86, 72). Kullanıcının
# görselleriyle yan yana (yeşil/kırmızı 0,95, mavi/kırmızı 0,83) kir katmanı bizimkini kahveye çekiyordu: ana ton (75, 74, 66).
# İşaret yok: Tsuchiura ve Chiba'daki iki müze aracında ve 1952 kuruluş töreni fotoğrafında ulusal işaret görünmüyor (yalnız birlik
# yazıları; onlar konmaz). ABD yıldızları silinir, eskime katmanları aynı kalır.
#   blender -t 4 --background --factory-startup --python toplar.py -- <çıktı> m16j --boya=<m16 çıktısı>/_ara.npz --onizleme
# glb ve normal haritası ABD aracıyla aynıdır (oyunda paylaşılır); yalnız _albedo ve _aos farklı.
import numpy as np

OD = 0x4B4A42          # NDS Z 8201 2314 (7.5Y 3/1), kir katmanının sarısı payıyla


def repaint(P, old):
    """Ana boyanın (old) bütün tonlarını JGSDF rengine çevirir: aynı renk ailesindeki boyalı yüzler, tonları korunarak."""
    a = np.array(P.lin_hex(old), np.float32)
    b = np.array(P.lin_hex(OD), np.float32)
    r = P.C / np.maximum(a, 1e-5)
    m = P.cover & (P.cls == P.K.PAINT) & (r.max(-1) < 1.6) & (r.min(-1) > 0.45) & ((r.max(-1) - r.min(-1)) < 0.12)
    P.C = np.where(m[..., None], P.C * (b / a), P.C)
    return m


def no_star(P, *a, **k):
    return np.zeros_like(P.x)
