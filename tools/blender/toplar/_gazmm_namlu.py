# GAZ-MM + 72-K (gazmm): beşik ve mekanizma kutusu (pitch), namlu (recoil), kolimatör nişangâh (lp0), nişangâh çubuğu
# (paralelkenar) ve iki denge sütunu.
# Belgelenen (ru.wiki РС5'e dayanarak): namlu 2.065 mm, alev gizleyiciyle 2.246 mm; 7 fişeklik tarak üstten; çekme tipli denge
# düzeni (iki yaylı sütun); yükseliş −10…+85°. Müze fotoğrafları: üstte iki uzun tarak kılavuzu, halkalı alev gizleyici, sol
# yanağın içinde büyük dişli yay, arkadaki nişangâhtan beşiğe uzanan çubuk. Mekanizma kutusunun ölçüleri fotoğraflardan
# tahmin (plan.md); geri tepme 118–136 mm (ru.wiki). Koordinatlar beşikte muyluya göre (pitch, recoil), nişangâh ve
# bağlantılarda mutlak.
import math
from mathutils import Vector
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
import _gazmm_kasa as KS
import _gazmm_top as T
from _gazmm_y import PITCH, PS, BY

TY, TZ = PITCH[1], PITCH[2]
ZR0, ZR1, YR0, YR1, XR = -0.39, 0.30, -0.07, 0.12, 0.10    # mekanizma kutusu (muyluya göre)
ZBRL = 2.069                                              # namlunun ucu (alev gizleyicinin başı)
ZMZ = 2.25                                                # namlu ağzı (alev gizleyicinin ucu; namlu 2,065 + 0,18)
FAR = 100.0                                               # bağlantının A ucu çubuk doğrultusunda bu kadar ötede (aa75j)
XROD = -0.29                                              # nişangâh çubuğu
CRL, CRA = 0.08, math.radians(26.4)                       # iki krank: boy ve dinlenmedeki açı (öne-yukarı)
CR = Vector((0.0, CRL * math.sin(CRA), CRL * math.cos(CRA)))
C1 = Vector((XROD, TY, TZ)) + CR                          # beşikteki krank pimi
C2 = Vector((XROD, PS[1], PS[2])) + CR                    # nişangâhtaki krank pimi
SECT = (math.radians(265.0), math.radians(370.0))         # dişli yay (frame('x') açısı: 270 aşağı, 360 geri)
ROUNDS = 7


# ================================================================ denge sütunları ve nişangâh çubuğu
def struts(g):
    """Çekme tipli iki yaylı sütun: alt göz tablada (yanakların içinde), üst göz beşikte muylunun 0,12 m gerisinde. Beşik
    kalkınca kısalır; yay namlunun ağırlığını dengeler."""
    out = []
    for s in (1, -1):
        A = (s * T.STRUT_X, T.STRUT_A, TZ)
        B = (s * T.STRUT_X, TY, TZ - 0.12)
        out.append(strut(g, A, B, 0.028, 0.016, clear_b=0.05, bands=2, n=18)[2])
    return out


def sight_rod(g):
    """Nişangâh çubuğu: beşikteki krankla nişangâhtaki eşit krank arası (paralelkenar; nişangâh beşikle aynı açıda). Çubuk
    lb'de, A ucu çubuk doğrultusunda 100 m ötede: oyunda çubuk dönmeden ötelenir. la'da yalnız çubuğun içinde gizli işaret."""
    u = (C2 - C1).normalized()
    L = (C2 - C1).length
    la, lb = g.link(tuple(C1 + u * FAR), tuple(C1))
    with g.part(lb):
        cylp(g, C1 + u * 0.02, C2 - u * 0.02, 0.010, None, PAINT, n=10, lvl=0)
        for p in (C1, C2):
            cyl(g, tuple(p), 0.024, 0.016, 'x', None, PAINT, n=14, bev=0.002, lvl=0)
        grease(g, (XROD, C1.y + 0.024, C1.z), (0, 1, 0))
    ds = []
    e0, e1 = g.elev
    for k in range(49):
        th = math.radians(e0 + (e1 - e0) * k / 48)
        cy = CR.y * math.cos(th) + CR.z * math.sin(th)
        cz = -CR.y * math.sin(th) + CR.z * math.cos(th)
        ds.append((cz - CR.z) * u.z + (cy - CR.y) * u.y)
    dlo, dhi = min(ds), max(ds)
    m = C1 + u * ((L + dlo + dhi) * 0.5)
    with g.part(la):
        box(g, tuple(m), (0.003, 0.003, 0.003), STEEL_C, STEEL)
    print(f'GAZMM cubuk: boy {L:.3f}, gorece kayma {dlo:.3f}..{dhi:.3f}', flush=True)


# ================================================================ kolimatör nişangâh (lp0)
def sight(g):
    sp = g.parallel(PS)
    x, y, z = PS
    xb0, xb1 = -0.364, -0.312      # dış yüz sütunun borusundan (x −0,37) 6 mm içeride: kalkınca boruya değmesin
    xc = (xb0 + xb1) / 2
    with g.part(sp):
        cyl(g, ((-0.377 - 0.268) / 2, y, z), 0.010, 0.109, 'x', STEEL_C, STEEL, n=10, lvl=0)
        box(g, (xc, y, z), (xb1 - xb0, 0.085, 0.17), None, PAINT, bev=0.008, lvl=0)
        box(H.Drop(g, (0, 0, -1)), (xc, y + 0.006, z + 0.0855), (0.040, 0.045, 0.003), GLASS_C, GLASS, lvl=0)
        lathe(g, (xc, y + 0.01, z - 0.085), (0, 0, -1), [(0.016, 0.0), (0.02, 0.012), (0.023, 0.03), (0.02, 0.032), (0.012, 0.01), (0.0, 0.008)],
              RUBBER_C, RUBBER, n=12, lvl=1)
        with g.at(Tr(xc, y + 0.0425, z + 0.02) @ Rx(-0.6)):
            box(g, (0, 0.03, 0), (0.044, 0.06, 0.003), 0x6A7A70, GLASS, lvl=1)
            box(g, (0, 0.0, 0.0), (0.050, 0.008, 0.01), None, PAINT, lvl=1)
        # ayar düğmeleri (üstte ve altta: dönerken sütunun yatağına değmesin) ve künye (sol yüz)
        cyl(g, (xc, y + 0.0485, z - 0.06), 0.011, 0.012, 'y', BLACK_C, BLACK, n=12, lvl=1, pat=P_KNURL)
        cyl(g, (xc, y - 0.0485, z + 0.03), 0.011, 0.012, 'y', BLACK_C, BLACK, n=12, lvl=1, pat=P_KNURL)
        tag(g, (xb1, y - 0.012, z - 0.02), (1, 0, 0), (0, 1, 0), 0.045, 0.026, lvl=2)
        # krank levhası ve pim başı (çubuğun arka gözü arada)
        Y.plate3(g, Y.stadium((z, y), 0.022, (C2.z, C2.y), 0.018), [], -0.278, -0.268, 'zy', None, PAINT, lvl=0)
        cyl(g, (-0.3015, C2.y, C2.z), 0.009, 0.005, 'x', STEEL_C, STEEL, n=8, lvl=1)


# ================================================================ beşik (pitch)
def guide(g, z0, z1, zo, y0, y1):
    """Tarak kılavuzu: dik U kanal (arka levha zo tarafında, iki yan flanş)."""
    za, zb = (zo, zo + 0.008) if zo >= z1 else (zo - 0.008, zo)
    Y.plate3(g, KS.rect(-0.035, y0, 0.035, y1), [], za, zb, 'xy', None, PAINT, lvl=0)
    for s in (1, -1):
        a0, a1 = sorted((s * 0.029, s * 0.035))
        Y.plate3(g, KS.rect(z0, y0, z1, y1), [], a0, a1, 'zy', None, PAINT, lvl=0)
        H.rv(g, (s * 0.035, y1 - 0.02, (z0 + z1) / 2), (s, 0, 0), 0.005)
        H.rv(g, (s * 0.035, y0 + 0.03, (z0 + z1) / 2), (s, 0, 0), 0.005)


def cradle(g):
    # mekanizma kutusu: ön yüzü namluya delikli ayrı levha (namlu geri teperken kutuya girer)
    boxr(H.Drop(g, (0, 0, 1)), -XR, XR, YR0, YR1, ZR0, ZR1, None, PAINT, bev=0.006, lvl=0)
    Y.plate3(g, KS.rect(-XR + 0.006, YR0 + 0.006, XR - 0.006, YR1 - 0.006), [circle(0.0, BY, 0.036, 16)], ZR1 - 0.004, ZR1, 'xy',
             None, PAINT, lvl=0, back=False, edge=False)
    # yan kapaklar ve cıvataları
    for s in (1, -1):
        for (za, zb) in ((-0.36, -0.17), (0.08, 0.27)):
            KS.flat(g, KS.rect(za, -0.05, zb, 0.095), 'zy', s * XR, 0.004, s, None, PAINT, lvl=0, edge_lvl=1)
            for (zz, yy) in ((za + 0.015, -0.035), (zb - 0.015, -0.035), (za + 0.015, 0.08), (zb - 0.015, 0.08)):
                H.nut(g, (s * (XR + 0.004), yy, zz), (s, 0, 0), 0.012, washer=False)
        # muylu göbeği (yanağın iç yüzüne 3 mm)
        cyl(g, (s * 0.156, 0.0, 0.0), 0.05, 0.112, 'x', None, PAINT, n=20, bev=0.003, lvl=0)
        # denge sütununun üst gözü: iç blok, dış kulak, köprü
        boxr(g, s * XR, s * 0.146, -0.022, 0.022, -0.142, -0.098, None, PAINT, bev=0.003, lvl=0)
        a0, a1 = sorted((s * 0.189, s * 0.195))
        Y.plate3(g, KS.rect(-0.142, -0.022, -0.098, 0.027), [], a0, a1, 'zy', None, PAINT, lvl=0)
        xa, xb = sorted((s * 0.146, s * 0.195))
        Y.plate3(g, KS.rect(xa, -0.142, xb, -0.098), [], 0.019, 0.027, 'xz', None, PAINT, lvl=0)
        H.nut(g, (s * 0.195, 0.0, -0.12), (s, 0, 0), 0.014, washer=False, lvl=1)
    g.oil.append(((0.0, 0.12, -0.10), 0.08))
    # besleme ağzı, tarak kılavuzları ve dolu tarak (7 fişek)
    boxr(H.Drop(g, (0, -1, 0)), -0.05, 0.05, YR1, YR1 + 0.012, -0.285, 0.065, None, PAINT, bev=0.003, lvl=0)
    guide(g, -0.283, -0.245, -0.283, YR1 + 0.012, 0.40)
    guide(g, 0.020, 0.058, 0.058, YR1 + 0.012, 0.40)
    for k in range(ROUNDS):
        shell(g, (0.0, 0.150 + 0.036 * k, -0.245), (0, 0, 1), 25, 0.218, 0.072, neck=0.3, n=12, lvl=1)
    Y.plate3(g, KS.rect(-0.022, 0.131, 0.022, 0.385), [], -0.252, -0.246, 'xy', STEEL_C, STEEL, lvl=1)
    # arkada tampon kapağı, sağda kurma kolu, altta boş kovan oluğu
    cyl(g, (0.0, 0.025, ZR0 - 0.0175), 0.042, 0.035, 'z', None, PAINT, n=18, bev=0.004, lvl=0)
    cyl(g, (0.0, 0.025, ZR0 - 0.036), 0.022, 0.004, 'z', STEEL_C, STEEL, n=12, lvl=1)
    box(g, (-(XR + 0.0075), 0.012, 0.20), (0.015, 0.04, 0.10), None, PAINT, bev=0.003, lvl=1)
    cylp(g, (-(XR + 0.012), 0.012, 0.23), (-0.152, 0.012, 0.23), 0.008, STEEL_C, STEEL, n=8, lvl=1)
    sphere(g, (-0.158, 0.012, 0.23), 0.013, BLACK_C, BLACK, n=10, m=5, lvl=1)
    hexa(H.Drop(g, (0, 1, 0), (0, -1, 0)), [(-0.04, YR0, -0.08), (0.04, YR0, -0.08), (0.04, YR0, 0.08), (-0.04, YR0, 0.08),
                                (-0.045, -0.15, 0.0), (0.045, -0.15, 0.0), (0.045, -0.15, 0.16), (-0.045, -0.15, 0.16)], None, PAINT, lvl=0)
    # namlu kılıfı (geri tepme kılavuzu): içi namludan 2,4 mm geniş halka
    lathe(g, (0.0, BY, 0.0), 'z', [(0.036, ZR1), (0.052, ZR1), (0.052, 0.31), (0.058, 0.31), (0.058, 0.33), (0.052, 0.33),
                                   (0.052, 0.70), (0.058, 0.70), (0.058, 0.725), (0.048, 0.74), (0.036, 0.74)],
          None, PAINT, n=20, closed=True, lvl=0)
    tag(g, (XR + 0.004, 0.035, 0.175), (1, 0, 0), (0, 1, 0), 0.06, 0.035, lvl=2)
    sector(g)
    crank_front(g)


def sector(g):
    """Sol yükseliş dişli yayı (muylu çevresinde, yayın gövdesi, göbek halkası ve üç kol)."""
    gear_sector(g, (T.XPIN, 0.0, 0.0), 'x', 0.445, 0.015, SECT[0], SECT[1], 52, 0.012, web=0.40, lvl=0)
    lathe(g, (T.XPIN, 0.0, 0.0), 'x', [(0.05, -0.007), (0.07, -0.007), (0.07, 0.007), (0.05, 0.007)], STEEL_C, STEEL, n=20, closed=True, lvl=0)
    for ad in (280.0, 305.0, 330.0):
        a = math.radians(ad)
        d = Vector((-math.cos(a), math.sin(a)))      # (z, y)
        nn = Vector((-d.y, d.x)) * 0.014
        p0, p1 = d * 0.065, d * 0.405
        quad = [tuple(p0 - nn), tuple(p1 - nn * 0.8), tuple(p1 + nn * 0.8), tuple(p0 + nn)]
        Y.plate3(g, quad, [], T.XPIN - 0.005, T.XPIN + 0.005, 'zy', STEEL_C, STEEL, lvl=0)


def crank_front(g):
    """Sağ muylunun ucunda nişangâh krankı (yatak kapağının dışında) ve pim başı (çubuğun ön gözü arada)."""
    cyl(g, (-0.26575, 0.0, 0.0), 0.018, 0.0045, 'x', STEEL_C, STEEL, n=12, lvl=0)
    Y.plate3(g, Y.stadium((0.0, 0.0), 0.024, (CR.z, CR.y), 0.018), [], -0.278, -0.268, 'zy', None, PAINT, lvl=0)
    cyl(g, (-0.3015, CR.y, CR.z), 0.009, 0.005, 'x', STEEL_C, STEEL, n=8, lvl=1)
    H.nut(g, (-0.278, 0.0, 0.0), (-1, 0, 0), 0.016, washer=False, lvl=1)


# ================================================================ namlu (recoil)
def barrel(g):
    cylp(g, (0.0, BY, 0.18), (0.0, BY, ZBRL), 0.034, None, PAINT, n=18, r2=0.028, lvl=0)
    prof = [(0.0, ZBRL - 0.004), (0.028, ZBRL - 0.004), (0.033, ZBRL + 0.003), (0.033, ZBRL + 0.018)]
    z = ZBRL + 0.022
    for k in range(7):
        prof += [(0.036, z), (0.036, z + 0.011), (0.0325, z + 0.0125), (0.0325, z + 0.0185)]
        z += 0.0195
    prof += [(0.036, z), (0.036, ZMZ - 0.004), (0.033, ZMZ), (0.017, ZMZ), (0.017, ZMZ - 0.05), (0.0, ZMZ - 0.05)]
    lathe(g, (0.0, BY, 0.0), 'z', prof, None, PAINT, n=18, lvl=0)
