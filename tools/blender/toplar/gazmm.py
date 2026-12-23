# GAZ-MM kamyonu üstünde 25 mm 72-K otomatik uçaksavar topu (1941).
# Kaynaklar (ref/gazmm/kaynak.txt): ru.wiki 25-мм автоматическая зенитная пушка 72-К (РС5 teknik tarifnamesine dayanarak:
# namlu 2.065 mm, alev gizleyiciyle 2.246; 7 fişeklik tarak üstten; −10…+85°, 360°; 240 atım/dk; OZR-132 0,288 kg, 910 m/sn;
# nişan mekanizmaları sağda; çekme tipli denge düzeni; kalkan ancak 1943'ten); 1941 ikinci yarısında GAZ-MM'de denendi,
# Kolomna lokomotif fabrikasında seri, Aralık 1941'e dek ~200, "dönen kısımlar kamyon platformlarına ve zırhlı trenlere".
# Kamyon: GAZ-AA/MM (ru.wiki, cyclowiki, Za Rulyom 1972: dingil mesafesi 3.340, 6,50-20), getoutlines GAZ-AA çizimi (CC BY 4.0),
# müze fotoğrafları (g1–g16), wio.ru 72-K'lı kamyon fotoğrafları (w1–w3); topun ayrıntısı müze 72-K fotoğraflarından (c1–c16).
# Kurulumun çizimi yok: dönen kısım kasanın tabanına cıvatalı çelik masada, yan kapaklar yatay açık ve gergili (çıkarım;
# cikti/gazmm/plan.md, veri/gazmm.md). Kalkan yok (1941 topu). Boya: 4BO koruyucu yeşil, şasi ve alt takım siyah, işaret yok.
# Modüller: _gazmm_y (ölçüler, yardımcılar), _gazmm_sasi (şasi, akslar, motor, egzoz, tekerler), _gazmm_kaput (çamurluklar,
# kaput, radyatör, farlar, tampon), _gazmm_kabin (kabin, ön cam, tavan, iç, namlu desteği), _gazmm_kasa (kasa, yük, topun
# masası), _gazmm_top (dönen kısım), _gazmm_namlu (beşik, namlu, nişangâh, bağlantılar), _gazmm_boya (boya kancası).
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
import _gazmm_sasi as SA
import _gazmm_kaput as KP
import _gazmm_kabin as KB
import _gazmm_kasa as KS
import _gazmm_top as TP
import _gazmm_namlu as NM
import _gazmm_boya as BO

BOYA = BO.BOYA         # 4BO koruyucu yeşil (btr152a/d ile aynı ölçü; veri/gazmm.md 4. bölüm)
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar
DUST = H.DUST_C
MUD = H.MUD_C
RUST = 0x6B3B1F
WEAR = 1.0
BEVEL = 0.008
SOOT = 0.42
LOD_TRIS = (26000, 4900)
# UV paketleme varsayılan (CONCAVE): CONCAVE, CONVEX ve AABB üçü de 28,0 % doluluk, 118,6 px/m verdi

PITCH = Y.PITCH                     # muylu: tabla üstünün 0,55 m üstü, dönüş ekseninin 0,28 m önü
TIP = (0.0, Y.BY, NM.ZMZ)          # alev gizleyicinin ucu (muyluya göre)
TIPS = [TIP]
ELEV = (-10.0, 85.0)                # belgeli
RECOIL = (0.13, 0.13)               # geri tepme 118–136 mm (ru.wiki, РС5)


def build(g):
    with g.part('base'):
        SA.rails(g)
        SA.front_axle(g)
        SA.rear_axle(g)
        SA.engine(g)
        SA.exhaust(g)
        SA.wheels(g)
        KP.fenders(g)
        KP.hood(g)
        KP.radiator(g)
        KP.lights(g)
        KP.bumper(g)
        KB.cab(g)
        KB.windscreen(g)
        KB.roof(g)
        KB.interior(g)
        KB.crutch(g)
        KS.bed(g)
        KS.cargo(g)
        KS.table(g)
    with g.part('yaw'):
        TP.yaw(g)
    NM.sight(g)
    NM.sight_rod(g)
    NM.struts(g)
    with g.part('pitch'):
        NM.cradle(g)
    with g.part('recoil'):
        NM.barrel(g)


def paint(P):
    BO.paint(P, WEAR)
