# Canadair Sabre Mk.6'nın kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis,
# son, parlaklik, golge); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda ve dikey kuyrukta y, sırtta
# ve karında x, kanatta ve yatay kuyrukta |x|; 'C' yüzünde karnın altından sırta gövde çevresi boyu. z burun, +x sol kanat. Dikiş, vida,
# kapak ve yazı yerleri görseller modele yansıtılıp ölçülerek okundu.
# Boya: çıplak metal; burun halkası sarı, ardında beyaz kenarlı kara dişler, ön camın önü ve çevresi kara; kuyruğun önü sarı, kuyrukta beş
# kara diş; arka gövdede kızıl halka, kanat kökünde kara yürüme çizgisi. Haçları gölgelendirici çizer. Birlik, numara, pilot adı yok.
# DOKU_SUS=2: yeşil-gri örtme ("Orman sisi" görünümü, ORMAN). Aynı reçete F-86F'yi de boyar (KIND 'sabre', US).
# Sarılar ve kara dişler yalnız DOKU_SUS=1 ile çizilir: o boya oyunda ayrı bir görünümdür (skins.ts 'boya'). Uçağın kendi boyası süssüzdür:
# burun halkası ve kuyruk çıplak metal, ön camın önündeki kara parlama önleyici radoma dek iner. İkisinin kabartması aynıdır.
# Gövde kesitleri (models.ts ORN_HULL; z 4,3'ün önü burun parçasından ölçüldü): z, yarı en, üst, alt, en geniş yer, üst ve alt dolgunluk
S6_G = np.array([
    [5.12, 0.15, 0.215, -0.4, -0.115, 2.05, 2.1], [5.05, 0.236, 0.272, -0.43, -0.115, 2.05, 2.1], [5.0, 0.286, 0.31, -0.44, -0.115, 2.05, 2.1], [4.95, 0.317, 0.34, -0.45, -0.115, 2.05, 2.1],
    [4.9, 0.339, 0.364, -0.46, -0.115, 2.05, 2.1], [4.83, 0.385, 0.395, -0.475, -0.115, 2.05, 2.1], [4.8, 0.406, 0.407, -0.492, -0.113, 2.05, 2.1], [4.75, 0.436, 0.428, -0.527, -0.11, 2.05, 2.1],
    [4.7, 0.463, 0.448, -0.546, -0.106, 2.05, 2.1], [4.65, 0.486, 0.466, -0.564, -0.102, 2.05, 2.1], [4.6, 0.507, 0.482, -0.578, -0.098, 2.05, 2.1], [4.5, 0.541, 0.51, -0.603, -0.092, 2.05, 2.1],
    [4.4, 0.569, 0.535, -0.627, -0.086, 2.05, 2.1], [4.3, 0.591, 0.556, -0.645, -0.08, 2.05, 2.1], [4.12, 0.628, 0.588, -0.672, -0.1, 2.05, 2.15], [3.857, 0.672, 0.625, -0.699, -0.125, 2.05, 2.2],
    [3.594, 0.708, 0.662, -0.72, -0.15, 2.03, 2.3], [3.331, 0.736, 0.7, -0.741, -0.18, 2, 2.4], [3.068, 0.758, 0.728, -0.757, -0.205, 2, 2.5], [2.805, 0.774, 0.742, -0.771, -0.225, 2, 2.6],
    [2.542, 0.784, 0.746, -0.782, -0.24, 2, 2.65], [2.279, 0.791, 0.745, -0.79, -0.24, 2, 2.7], [2.016, 0.794, 0.742, -0.797, -0.24, 2, 2.7], [1.49, 0.794, 0.733, -0.806, -0.24, 2, 2.7],
    [0.964, 0.787, 0.72, -0.81, -0.235, 2, 2.68], [0.438, 0.779, 0.706, -0.813, -0.23, 2, 2.65], [-0.088, 0.77, 0.7, -0.816, -0.22, 2, 2.6], [-0.614, 0.757, 0.68, -0.82, -0.21, 2, 2.5],
    [-1.14, 0.739, 0.648, -0.816, -0.2, 2, 2.4], [-1.666, 0.715, 0.605, -0.805, -0.19, 2, 2.3], [-1.929, 0.699, 0.582, -0.796, -0.185, 2, 2.24], [-2.455, 0.661, 0.55, -0.769, -0.17, 2, 2.1],
    [-2.981, 0.612, 0.52, -0.729, -0.155, 2, 2.03], [-3.507, 0.55, 0.487, -0.672, -0.14, 2, 2], [-4.033, 0.473, 0.448, -0.61, -0.13, 2, 2], [-4.296, 0.43, 0.415, -0.579, -0.13, 2, 2],
    [-4.56, 0.402, 0.365, -0.548, -0.132, 2, 2], [-4.822, 0.378, 0.31, -0.516, -0.138, 2, 2], [-5.1, 0.35, 0.25, -0.49, -0.145, 2, 2], [-5.3, 0.332, 0.205, -0.476, -0.15, 2, 2],
    [-5.45, 0.32, 0.17, -0.47, -0.15, 2, 2]], np.float64)[::-1]


def s6_sik(t):
    # Satır arası models.ts CruTab gibi: tekdüze kübik (Fritsch-Butland eğimleri); 2 mm adımlı sık tablo
    z_, v = t[:, 0], t[:, 1:]
    h = np.diff(z_)[:, None]
    d = np.diff(v, axis=0) / h
    m = np.zeros_like(v)
    m[0], m[-1] = d[0], d[-1]
    a, b, h0, h1 = d[:-1], d[1:], h[:-1], h[1:]
    with np.errstate(divide='ignore', invalid='ignore'):
        m[1:-1] = np.where(a * b > 0, 3 * (h0 + h1) / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b), 0)
    q = np.arange(z_[0], z_[-1], 0.002)
    i = np.clip(np.searchsorted(z_, q, 'right') - 1, 0, len(z_) - 2)
    s = ((q - z_[i]) / h[i, 0])[:, None]
    return q, v[i] * (2 * s ** 3 - 3 * s ** 2 + 1) + m[i] * h[i] * (s ** 3 - 2 * s ** 2 + s) + v[i + 1] * (3 * s ** 2 - 2 * s ** 3) + m[i + 1] * h[i] * (s ** 3 - s ** 2)


S6_Q, S6_T = s6_sik(S6_G)


def s6_kesit(q):
    # z'deki kesit: yarı en, üst, alt, en geniş yer, üst ve alt üs
    return [np.interp(q, S6_Q, S6_T[:, i_]) for i_ in range(6)]


def s6_ara(q, pts):
    # Kırık çizgi: q'ya göre ikinci değer (sıra fark etmez)
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def s6_cev(q, A_, Y_):
    # Gövde çevresi boyunca yer (m): 0 en geniş yerde, artı sırta, eksi karna
    hw, ht, hb, cy, _, _ = s6_kesit(q)
    return np.arctan2(Y_ - cy, A_) * (hw + (ht - hb) / 2) / 2


def s6_yan(q, y_):
    # Yandan okunan (z, y) noktasının çevredeki yeri
    hw, ht, hb, cy, pu, pl = s6_kesit(q)
    p, h = (pu, ht - cy) if y_ >= cy else (pl, cy - hb)
    a = hw * max(0.0, 1 - min(1.0, abs(y_ - cy) / h) ** p) ** (1 / p)
    return (q, float(s6_cev(q, a, y_)))


def s6_ust(q, x_, alt=False):
    # Üstten ya da alttan okunan (z, |x|) noktasının çevredeki yeri
    hw, ht, hb, cy, pu, pl = s6_kesit(q)
    p, h = (pl, hb - cy) if alt else (pu, ht - cy)
    return (q, float(s6_cev(q, x_, cy + h * max(0.0, 1 - min(1.0, x_ / hw) ** p) ** (1 / p))))


# Silah oyukları (models.ts ORN_GUNS): arka ucun z ve y'si, ön ucunki, yarı yükseklik; kenarları çevre boyuyla (oyuk içe doğru yüzeye dik iner)
S6_AGIZ = []
for za_, ya_, zf_, yf_, hh_ in ((3.797, 0.285, 4.098, 0.261, 0.029), (3.895, 0.1415, 4.234, 0.1245, 0.029), (3.856, -0.0355, 4.2, -0.042, 0.027)):
    q_ = np.linspace(0, 1, 41)
    h_ = hh_ * np.sqrt(q_) * (1 - q_) ** 0.68 / 0.4475
    S6_AGIZ.append((za_, zf_, q_, *(np.array([s6_yan(za_ + (zf_ - za_) * s_, ya_ + (yf_ - ya_) * s_ + k_ * e_)[1] for s_, e_ in zip(q_, h_)]) for k_ in (-1, 1))))


def s6_oyuk(Z_, A_, Y_, NA_, NY_, no, yuz=False):
    # Lensin içindeki noktalarda oyuğun payı: kabuktan derinde ya da kenarda dik duran yüzde 1, kabukta 0
    hw, ht, hb, cy, pu, pl = s6_kesit(Z_)
    us = Y_ >= cy
    h, p = np.where(us, ht - cy, cy - hb), np.where(us, pu, pl)
    a, b = np.clip(A_ / hw, 1e-4, 2), np.clip(np.abs(Y_ - cy) / h, 1e-4, 2)
    f = (a ** p + b ** p) ** (1 / p)
    der = (1 - f) * np.hypot(A_, Y_ - cy)
    gx, gy = a ** (p - 1) / hw, b ** (p - 1) / h * np.where(us, 1, -1)
    dik_ = (NA_ * gx + NY_ * gy) / np.hypot(gx, gy)
    kab = (no == 0) & (Z_ > 3.75) & (Z_ < 4.28) & (np.abs(Y_ - 0.12) < 0.25) & (dik_ > 0.98)
    ta = np.median(der[kab]) if kab.any() else 0.0
    if yuz:  # yüzün kendisi (düz normal): oyuğun mu, kabuğun oyuğa komşu üçgeni mi
        return (no > 0) & ((der - ta > 0.0025) | (dik_ < 0.985))
    return ((no > 0) * np.maximum(np.clip((der - ta - 0.002) / 0.003, 0, 1), np.clip((0.97 - dik_) / 0.05, 0, 1))).astype(np.float32)


def s6_agiz(Z_, A_, Y_, pay=0.002):
    # Hangi oyuğun içinde (0: hiçbiri), boyuna yeri (0 arka, 1 ön), enine yeri (-1 alt, 1 üst)
    no, s, e = np.zeros(len(Z_), np.int64), np.zeros(len(Z_)), np.zeros(len(Z_))
    j = np.flatnonzero((Z_ > 3.78) & (Z_ < 4.25) & (A_ > 0.4) & (Y_ > -0.12) & (Y_ < 0.36))
    c = s6_cev(Z_[j], A_[j], Y_[j])
    for i_, (za, zf, q_, al, us) in enumerate(S6_AGIZ, 1):
        s_ = (Z_[j] - za) / (zf - za)
        a_, b_ = np.interp(s_, q_, al), np.interp(s_, q_, us)
        ic = (s_ > -0.004) & (s_ < 1.004) & (c > a_ - pay) & (c < b_ + pay)
        no[j[ic]], s[j[ic]], e[j[ic]] = i_, np.clip(s_[ic], 0, 1), np.clip((2 * c[ic] - a_[ic] - b_[ic]) / np.maximum(b_[ic] - a_[ic], 1e-3), -1, 1)
    return no, s, e


# Kanat: hücum kenarı ve veter (models.ts ornLE, ornTE); yatay kuyruk; dikey kuyruğun hücum ve firar kenarı, menteşesi (y, z)
s6_le = lambda a: 2.28 - 0.8 * (a - 0.79)
s6_te = lambda a: -0.785 - 0.49 * (a - 0.8)
s6_tz = lambda a, t: (-4.31 - 0.745 * (a - 0.2)) * (1 - t) + (-5.49 - 0.378 * (a - 0.18)) * t
S6_KH = [(0.4, -3.66), (0.713, -3.665), (0.729, -3.721), (0.7715, -3.81), (0.8268, -3.884), (0.896, -3.96), (0.9775, -4.039), (1.04, -4.096), (1.3, -4.3315), (2.0, -4.9654), (2.6436, -5.548), (2.6945, -5.62), (2.7, -5.8)]
S6_KF = [(0.4, -5.465), (0.7, -5.57), (1.5, -5.8503), (2.589, -6.232), (2.654, -6.023), (2.7, -5.8)]
s6_km = lambda y_: -5.06 - 0.5023 * (y_ - 0.68)
# Görseldeki kuyruk gerçek boyunkinden (4,42 m) biraz kısa: boya oranla taşınır; veter payı korunur. Görseldeki hücum ve firar kenarı (y, z)
S6_FH = [(0.44, -3.65), (0.655, -3.65), (0.69, -3.8), (0.735, -3.9), (0.8, -4.0), (0.88, -4.1), (0.975, -4.2), (1.28, -4.5), (1.5, -4.7), (1.83, -5.0), (2.115, -5.25), (2.3, -5.4), (2.43, -5.52), (2.5, -5.6)]
S6_FF = [(0.44, -5.33), (0.6, -5.385), (0.78, -5.45), (1.1, -5.61), (1.45, -5.77), (1.77, -5.905), (2.1, -6.045), (2.42, -6.185), (2.51, -6.22)]


def s6_kuy(q, y_):
    # Görselde okunan kuyruk noktası (z, y) → modelde
    ym = 0.45 + (y_ - 0.45) * 1.09 if y_ > 0.45 else y_
    a, b = s6_ara(y_, S6_FH), s6_ara(y_, S6_FF)
    c, d = s6_ara(ym, S6_KH), s6_ara(ym, S6_KF)
    return (float(c + (d - c) * (a - q) / (a - b)), float(ym))

if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu üst ve alt orta çizgiden ve orta gövdedeki ana birleşimden
    # bölünüp silindir gibi açılır (dört büyük parça, boyları doku eksenine koşut), dudağın ve kuyruk borusunun içi ayrı; görünmeyen
    # yüzler küçülür. Sağdaki bacak kapağı soldakinin dokusunu paylaşır (üstünde yazı yok); F-86F'de yatay kuyruk, yarık ve hava freni de.
    # CL-13'te onlar ayrı: Orman boyasının iki yanı farklıdır
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from uv_paket import paketle
    bpy.ops.object.mode_set(mode='OBJECT')

    def s6_yuz(me):
        # Yüz başına köşeler (oyun ekseninde), ağırlık merkezi, birim normal, alan
        n = len(me.polygons)
        co, lv = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', lv)
        co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1]
        P = co[lv].reshape(n, 3, 3)
        k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        A = np.linalg.norm(k, axis=1)
        return P, P.mean(1), k / np.maximum(A, 1e-12)[:, None], A / 2, lv.reshape(n, 3)

    def s6_parcalar(tri, nv):
        # Köşe paylaşan yüz öbekleri
        u = list(range(nv))

        def kok_(a):
            while u[a] != a:
                u[a] = u[u[a]]
                a = u[a]
            return a
        for a, b, c in tri.tolist():
            a, b, c = kok_(a), kok_(b), kok_(c)
            u[b] = a
            u[c] = a
        return np.array([kok_(a) for a in tri[:, 0].tolist()])
    S6Y = {o.name: s6_yuz(o.data) for o in objs}
    hepsi = np.concatenate([S6Y[o.name][0] for o in objs if not o.name.startswith('j:takim')]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def s6_acik(P, nn):
        r = np.zeros(len(P), np.float32)
        for i in range(len(P)):
            iyi = 0
            v = Vector(nn[i])
            yon = [d for d in gd if d.dot(v) > 0.15]
            for w in ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8)):
                p = Vector(P[i][0] * w[0] + P[i][1] * w[1] + P[i][2] * w[2]) + v * 0.004
                iyi = max(iyi, sum(agac.ray_cast(p, d, 1.5)[0] is None for d in yon) / max(1, len(yon)))
                if iyi > 0.3:
                    break
            r[i] = iyi
        return r
    S6_DUZ = set()  # yönü korunan adalar: [parça, ada içindeki bir yüz]
    for o in objs:
        me = o.data
        P, c, nn, A, tri = S6Y[o.name]
        axc = np.abs(c[:, 0])
        acik = s6_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        gv = np.zeros(len(A), bool)
        if o.name == 'solid':
            pk_ = s6_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            gv = pk_ == idler[np.argmax(alan)]
            # Kabuk öbeğinde dış yüz, dudağın içi ve borunun içi var: içe bakanlar ayrılır
            dis_n = (nn[:, 0] * c[:, 0] + nn[:, 1] * (c[:, 1] + 0.12)) / np.maximum(np.hypot(c[:, 0], c[:, 1] + 0.12), 1e-6)
            icl = gv & (dis_n < 0.0) & (c[:, 2] > 4.6)
            icb = gv & (dis_n < 0.0) & (c[:, 2] < -5.15)
            harita = np.where(gv, 1 + (c[:, 0] < 0) + 2 * (c[:, 2] < 0.17) + 10 * icl + 20 * icb, 0)
            # Silah oyukları ayrı adalar: içleri yandan açılınca dişlerin dokusuyla karışmaz
            oy_ = s6_agiz(c[:, 2], axc, c[:, 1], 0.004)[0] * gv
            oy_ = oy_ * s6_oyuk(c[:, 2], axc, c[:, 1], nn[:, 0] * np.sign(c[:, 0]), nn[:, 1], oy_, True)
            for n_ in (1, 2, 3):
                for y_ in (False, True):
                    # Oyuğun yüzleri listede art arda durur: ona komşu ince kabuk üçgenleri ayıklanır
                    i_ = np.flatnonzero((oy_ == n_) & ((c[:, 0] < 0) == y_))
                    b_ = max(np.split(i_, np.flatnonzero(np.diff(i_) > 4) + 1), key=len)
                    oy_[i_] = 0
                    oy_[b_[0]:b_[-1] + 1] = n_
            harita = np.where(oy_ > 0, 90 + 2 * oy_ + (c[:, 0] < 0), harita)
            print('OYUK', [int((harita == n_).sum()) for n_ in range(92, 98)])
            # Açma: harita sınırları dikiş
            kenar = {}
            for f, (a, b, d) in enumerate(tri.tolist()):
                if gv[f]:
                    for e_ in ((a, b), (b, d), (d, a)):
                        kenar.setdefault(tuple(sorted(e_)), []).append(f)
            es = np.zeros(len(me.edges), bool)
            for e_ in me.edges:
                fs_ = kenar.get(tuple(sorted(e_.vertices)))
                es[e_.index] = fs_ is not None and (len(fs_) != 2 or harita[fs_[0]] != harita[fs_[1]])
            me.edges.foreach_set('use_seam', es)
            bpy.ops.object.select_all(action='DESELECT')
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='DESELECT')
            bpy.ops.object.mode_set(mode='OBJECT')
            me.polygons.foreach_set('select', gv)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, correct_aspect=True, margin=0.0)
            bpy.ops.object.mode_set(mode='OBJECT')
            me.edges.foreach_set('use_seam', np.zeros(len(me.edges), bool))
            kan_f = ~gv & (axc > 0.82)
            dik_f = ~gv & (axc < 0.12) & (c[:, 1] > 0.40) & (c[:, 2] < -3.4)
            cam_f = ~gv & (c[:, 2] > 0.45) & (c[:, 1] > 0.5) & (axc < 0.5)
            sinif = np.where(gv, harita, np.where(kan_f, 60 + (nn[:, 1] > 0), np.where(dik_f, 70 + (nn[:, 0] > 0), 80)))
            ag = np.where(kan_f, np.where(nn[:, 1] > 0, 1.0, 0.82), np.where(dik_f, 1.08, np.where(cam_f, 1.0, 0.92)))
            ag = np.where(gv, np.where(icl | icb, 0.55, np.where(c[:, 2] < 0.17, 1.04, 1.12)), ag)
            # Kokpitin çevresindeki kabuk çerçevenin altında kalır, kısmen görünür: gizli sayılmaz
            acik = np.where(gv, np.maximum(acik, 0.2), acik)
        elif o.name.startswith('j:elevator'):
            ag = np.where(nn[:, 1] > 0, 0.94, 0.76)
            sinif = (nn[:, 1] > 0) * 1
        elif o.name.startswith(('j:slat', 'j:flap', 'j:aileron')):
            ag = np.where(nn[:, 1] > 0, 1.0, 0.78)
        else:
            ag = np.full(len(A), 1.06 if o.name == 'j:rudder' else 0.9)
        ag = np.where(acik < 0.04, 0.18, np.where(acik < 0.14, np.minimum(ag, 0.55), ag))
        sinif = sinif + 100 * (acik < 0.04)
        print('YERLESIM', o.name, 'alan', round(float(A.sum()), 1), 'gizli', round(float(A[acik < 0.04].sum()), 1), 'ağırlıklı', round(float((A * ag ** 2).sum()), 1))
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2)
        uv = uv + (np.unique(sinif, return_inverse=True)[1] * 3.0)[:, None, None] * np.array([1.0, 0.0])
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
        me.update()
        for ada in mesh_utils.mesh_linked_uv_islands(me):
            ada = np.array(ada)
            q = uv[ada]
            au = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum() / 2
            g_ = math.sqrt(A[ada].sum() / max(au, 1e-12)) * float((ag[ada] * A[ada]).sum() / max(A[ada].sum(), 1e-12)) * 0.02
            m_ = q.reshape(-1, 2).mean(0)
            q = (q - m_) * g_
            if gv[ada].mean() > 0.5 and A[ada].sum() > 3:
                # Gövde yarısı: boyu doku eksenine koşut dursun (dikişler ve yazılar piksel sırasına oturur)
                zq, uq = P[ada][..., 2].reshape(-1), q.reshape(-1, 2)
                gz = np.linalg.lstsq(np.c_[uq, np.ones(len(uq))], zq, rcond=None)[0][:2]
                aci = -math.atan2(gz[1], gz[0])
                q = q @ np.array([[math.cos(aci), math.sin(aci)], [-math.sin(aci), math.cos(aci)]])
                S6_DUZ.add((o.name, int(ada[0])))
                print('GOVDE ADASI', len(ada), 'dönüş', round(math.degrees(aci), 1), 'boy en', np.round(np.ptp(q.reshape(-1, 2), axis=0) / 0.02, 2))
            uv[ada] = q + m_
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))

    # Paketleme: sağ yandaki eşler dışarıda, ardından soldakilerin yerini alırlar. Seçim boş kalır: doku.py'nin kendi paketlemesi bir
    # şey değiştirmez
    S6_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name in (('j:elevatorR', 'j:slat0R', 'j:airbrakeR', 'j:takimR') if KIND == 'sabre' else ('j:takimR',))}
    S6U, S6A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        S6U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in S6_CIFT:
            S6A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(S6A))
    for (ad_, ada), q in zip(S6A, paketle([S6U[a_][i_].astype(np.float64) for a_, i_ in S6A], [any((a_, int(k_)) in S6_DUZ for k_ in i_) for a_, i_ in S6A])):
        S6U[ad_][ada] = q
    for sag_, l_ in S6_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = S6Y[l_][0], S6Y[sag_][0] * [-1, 1, 1], S6U[l_], S6U[sag_]
        a_ = lambda v: tuple(np.round(v / 4e-4).astype(int).tolist())
        dz = {tuple(sorted(a_(v) for v in PL[f])): f for f in range(len(PL))}
        yok = 0
        for f in range(len(PR)):
            b_ = dz.get(tuple(sorted(a_(v) for v in PR[f])))
            if b_ is None:
                yok += 1
                b_ = int(np.abs(np.sort(PL, 1) - np.sort(PR[f], 0)[None]).sum((1, 2)).argmin())
            for k in range(3):
                uvr[f, k] = uvl[b_][np.argmin(np.linalg.norm(PL[b_] - PR[f, k], axis=1))]
        print('ORTAK DOKU', sag_, '=', l_, 'yüz', len(PR), 'eşi yaklaşık', yok)
    for o in objs:
        o.data.uv_layers.active.data.foreach_set('uv', S6U[o.name].reshape(-1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
# doku.py saklı haritalarını bu satırın üstündeki yerleşime göre tanır: bölge, dikiş ve boya değişince konumlar yeniden pişmez
if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar aşağıda gerçek yerlerinde
    H[...] = 0
    cav[...] = 0

if ADIM == 'bolge':
    class Yuz:
        """Bir yüzün pikselleri, z'ye göre sıralı (4096² dizide yüzlerce işlem yerine). u = z, v öteki eksen; s: v yönünde izdüşümden yüzeye
        ölçek; w: dik çizgide perçin koordinatı (çevre boyu). h oluk ve perçin, g perçin sırasının çektiği sığ çukur, c dikiş, p perçin izi."""

        def __init__(self, m, u, v, n=None, w=None):
            i = np.flatnonzero(m)
            self.i = i[np.argsort(u[i], kind='stable')].astype(np.int32)
            k = len(i)
            self.u, self.v = u[self.i].astype(np.float32), v[self.i].astype(np.float32)
            self.s = np.ones(k, np.float32) if n is None else (1 / np.clip(np.abs(n[self.i]), 0.3, 1)).astype(np.float32)
            self.w = self.v if w is None else w[self.i].astype(np.float32)
            self.h, self.g, self.c, self.p = (np.zeros(k, np.float32) for _ in range(4))

        def sec(self, u0, u1, v0, v1):
            a, b = np.searchsorted(self.u, (u0, u1))
            return a + np.flatnonzero((self.v[a:b] >= v0) & (self.v[a:b] <= v1))

        def dogru(self, p0, p1, pay=0.07):
            # Doğru parçası: yüzeydeki işaretli uzaklık, boyuna koordinat (m), parçanın içinde mi
            (u0, v0), (u1, v1) = p0, p1
            j = self.sec(min(u0, u1) - pay, max(u0, u1) + pay, min(v0, v1) - pay, max(v0, v1) + pay)
            du, dv, s = self.u[j] - u0, self.v[j] - v0, self.s[j]
            tu, tv = u1 - u0, v1 - v0
            d = (du * tv - dv * tu) / np.sqrt(tv * tv + (tu / s) ** 2)
            t = (du * tu + dv * tv) / (tu * tu + tv * tv)
            al = self.w[j] * math.sqrt(1 + (tu / tv) ** 2) if abs(tv) > 1.5 * abs(tu) else t * np.sqrt(tu * tu + (tv * s) ** 2)
            e = 0.002 / math.hypot(tu, tv)
            return j, d, al, (t > -e) & (t < 1 + e)

        def oluk(self, j, g, k=1.0):
            self.h[j] = np.minimum(self.h[j], -0.0005 * SG * k * g)
            self.c[j] = np.maximum(self.c[j], g * min(1.0, k))

        def nokta(self, j, a, d, r, k=1.0, kir=1.0):
            # Perçin ya da vida başı: a boyuna, d enine uzaklık
            q = np.sqrt(a * a + d * d) / r
            self.h[j] = np.minimum(self.h[j], -0.00016 * RG * k * np.clip(1 - q, 0, 1))
            self.p[j] = np.maximum(self.p[j], kir * np.clip((1.55 if k > 1.4 else 1.35) - q, 0, 1))

        def cizgi(self, pts, k=1.0, gen=1.0, per=0, offs=(-0.017, 0.017), vida=0, voff=(0.0,), vr=0.0062, kir=1.0, cek=None):
            # k: dikişin derinliği, per: sık perçin aralığı, vida: iri vida aralığı (vr yarıçap), cek: iki yandaki sığ çukur
            cek = (1.0 if per or vida else 0.0) if cek is None else cek
            for a, b in zip(pts[:-1], pts[1:]):
                j, d, al, m = self.dogru(a, b)
                if k:
                    self.oluk(j, seam(d, 0.0022 * gen) * m, k)
                for o in (offs if per else ()):
                    self.nokta(j, np.mod(al, per) - per / 2, np.where(m, d - o, 9), 0.0026 * RW, kir=kir)
                for o in (voff if vida else ()):
                    self.nokta(j, np.mod(al, vida) - vida / 2, np.where(m, d - o, 9), max(vr, 0.0026 * RW), 1.6, kir)
                if cek:
                    # Perçin sırası sacı içeri çeker: iki yanında sığ çukur (gergin kaplamanın yastık görünüşü)
                    self.g[j] = np.minimum(self.g[j], -0.00042 * cek * np.exp(-(d / 0.017) ** 2) * m)

        def kutu(self, z0, z1, v0, v1, r=0.012, pay=0.05):
            # Köşesi yuvarlak dikdörtgen: işaretli uzaklık (içi eksi), en yakın kenar boyunca koordinat ve o kenarın yarı boyu
            z0, z1, v0, v1 = min(z0, z1), max(z0, z1), min(v0, v1), max(v0, v1)
            j = self.sec(z0 - pay, z1 + pay, v0 - pay, v1 + pay)
            s = self.s[j]
            eu = np.minimum(self.u[j] - z0, z1 - self.u[j])
            ev = np.minimum(self.v[j] - v0, v1 - self.v[j]) * s
            qu, qv = r - eu, r - ev
            sd = np.hypot(np.maximum(qu, 0), np.maximum(qv, 0)) + np.minimum(np.maximum(qu, qv), 0) - r
            dik = eu < ev
            sm = float(np.median(s)) if len(s) else 1.0
            al = np.where(dik, (self.v[j] - (v0 + v1) / 2) * s, self.u[j] - (z0 + z1) / 2)
            return j, sd, al, np.where(dik, (v1 - v0) / 2 * sm, (z1 - z0) / 2)

        def cokgen(self, pts, pay=0.05):
            # Kapalı çokgen: işaretli uzaklık (içi eksi), en yakın kenar boyunca koordinat (ortasından) ve yarı boyu
            pu, pv = [p[0] for p in pts], [p[1] for p in pts]
            j = self.sec(min(pu) - pay, max(pu) + pay, min(pv) - pay, max(pv) + pay)
            U, V, s = self.u[j], self.v[j], self.s[j]
            en, al, yb, ic = np.full(len(j), 9.0, np.float32), np.zeros(len(j), np.float32), np.ones(len(j), np.float32), np.zeros(len(j), bool)
            for (u0, v0), (u1, v1) in zip(pts, pts[1:] + pts[:1]):
                tu, tv = u1 - u0, v1 - v0
                L = np.sqrt(tu * tu + (tv * s) ** 2)
                t = np.clip(((U - u0) * tu + (V - v0) * tv * s * s) / (L * L), 0, 1)
                q = np.hypot(U - u0 - t * tu, (V - v0 - t * tv) * s)
                m = q < en
                en, al, yb = np.where(m, q, en), np.where(m, (t - 0.5) * L, al), np.where(m, L / 2, yb)
                if v0 != v1:
                    ic ^= ((v0 > V) != (v1 > V)) & (U < (u1 - u0) * (V - v0) / (v1 - v0) + u0)
            return j, np.where(ic, -en, en), al, yb

        def daire(self, z0, v0, r, pay=0.05):
            j = self.sec(z0 - r - pay, z0 + r + pay, v0 - r - pay, v0 + r + pay)
            du, dv = self.u[j] - z0, (self.v[j] - v0) * self.s[j]
            return j, np.hypot(du, dv) - r, np.arctan2(dv, du) * r, np.full(len(j), math.pi * r, np.float32)

        def sekil(self, sk):
            return self.kutu(*sk[1:]) if sk[0] == 'k' else self.cokgen(list(sk[1])) if sk[0] == 'c' else self.daire(*sk[1:])

        def kapak(self, sk, k=1.0, gen=1.0, vida=0.0, ic=0.018, vr=0.0062):
            j, sd, al, yb = self.sekil(sk)
            if k:
                self.oluk(j, seam(sd, 0.0022 * gen), k)
            if vida:
                n = np.maximum(np.rint(2 * yb / vida), 1)
                p = 2 * yb / n
                self.nokta(j, np.mod(al + yb, p) - p / 2, sd + ic, max(vr, 0.0026 * RW), 1.5)
    # Dikey kuyrukta görselden okunan noktalar modele taşınarak verilir; kök dolgusu ve sırt dolgusu gövdeyle aynı ölçekte
    s6_dk = lambda pts: [s6_kuy(*p_) if p_[1] > 0.60 else p_ for p_ in pts]

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği). Kabuğa binen parçalar (kanat, kuyruk ve sırt dolgusu, kuyruk gagası, kokpit çerçevesi) gövde
        kesitine uzaklıkla ayrılır."""
        A = np.abs(X)
        hw, ht, hb, cy, pu, pl = s6_kesit(Z)
        dy = Y - cy
        ust_ = dy >= 0
        p_, h_ = np.where(ust_, pu, pl), np.where(ust_, ht - cy, cy - hb)
        r_ = np.maximum((A / hw) ** p_ + np.minimum(np.abs(dy) / h_, 9) ** p_, 1e-9) ** (1 / p_)
        d_ = (r_ - 1) * np.hypot(A, dy) / r_  # kabuğun dış yüzüne uzaklık
        s1, s5 = P_ == 1, P_ == 5
        ky, kt = np.interp(A, WR[:, 0], WR[:, 1]), np.interp(A, WR[:, 0], WR[:, 4])
        ice = NX * X + NY * dy < 0
        m = dict(fren=s5 & (Z < -2.7) & (A < 0.75), kapa=s5 & (A > 1.47) & (A < 1.52) & (Z < -0.06) & (Z > -0.45) & (Y < -0.6))
        m['slat'] = s5 & ~m['fren'] & ~m['kapa']
        m['kok'] = s1 & (A > 0.575) & (A < 0.82) & (Y < -0.44) & (Y > -0.68) & (Z < 2.34) & (Z > -0.68) & (d_ > 0.0012) & (np.abs(NX) > 0.22) & (NY > -0.2)
        m['kan'] = m['slat'] | (P_ == 2) | (P_ == 6) | s1 & (A > 0.6) & (np.abs(Y - ky) < 0.6 * kt + 0.02) & (d_ > 0.004) & (Z < 2.6) & (Z > -3.2) & ~m['kok']
        m['yat'] = P_ == 3
        m['gaga'] = s1 & (Z < -3.975) & (Z > -5.86) & (Y < 0.453) & (Y > 0.02) & (d_ > 0.003) & (A < 0.31)
        m['dik'] = (P_ == 4) | s1 & (Z < -1.925) & (A < 0.12) & (Y > 0.30) & (d_ > 0.002) & ~m['gaga']
        m['cam'] = s1 & (Z > 0.46) & (Z < 3.9) & (Y > 0.54) & (d_ > 0.002)
        m['gov'] = s1 & ~m['kan'] & ~m['dik'] & ~m['cam']
        m['ic'] = m['gov'] & ((Z > 4.6) | (Z < -5.15)) & ice & (d_ < 0.004)  # dudağın ve kuyruk borusunun içi
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), CL/CR aynı yer karnın altından sırta çevre boyuyla, T sırt, B karın,
        KL/KR ve U kokpit çerçevesinin yanları ve üstü, DL/DR dikey kuyruk, WU/WL kanat, SU/SL yatay kuyruk, F hava freni, O bacak kapağı."""
        A = np.abs(X)
        cev = s6_cev(Z, A, Y).astype(np.float32)
        dis = m['gov'] & ~m['ic']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.2), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['C' + ad] = Yuz(dis & t & ~m['gaga'], Z, cev, None)
            out['K' + ad] = Yuz(m['cam'] & t & (np.abs(NX) > 0.25), Z, Y, NX)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.3), Z, Y, NX)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['U'] = Yuz(m['cam'] & (NY > 0.2), Z, X, NY)
        out['F'], out['O'] = Yuz(m['fren'] & (np.abs(NX) > 0.3), Z, Y, NX), Yuz(m['kapa'] & (np.abs(NX) > 0.5), Z, Y, NX)
        out['WU'], out['WL'] = Yuz(m['kan'] & (NY > 0.05), Z, A, NY), Yuz(m['kan'] & (NY < -0.05), Z, A, NY)
        out['SU'], out['SL'] = Yuz(m['yat'] & (NY > 0.05), Z, A, NY), Yuz(m['yat'] & (NY < -0.05), Z, A, NY)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'C': ('CL', 'CR'), 'K': ('KL', 'KR'), 'D': ('DL', 'DR'), 'W': ('WU', 'WL'), 'SK': ('SU', 'SL')}.get(ad, (ad,))

    # doku.py'nin genel maskeleri kendi bölgelerimizden
    s6_m = bolgeler(x, y, z, nx, ny, nz, pid)
    tailplane = np.zeros_like(solid)
    fin = s6_m['dik'] & solid
    wing[...] = s6_m['kan'] & solid
    fus = solid & ~fin & ~wing
    del s6_m

if ADIM == 'dikis':
    US = KIND == 'sabre'
    CIZ, KAP, NOK = [], [], []

    def c_(yuz, pts, **k):
        CIZ.append((yuz, pts, k))

    def sira_(yuz, zs, a, b, p=0.036, **k):
        # Yalnız perçin: dik sıralar (ara çerçeveler)
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **k)

    def vida_(yuz, pts, p=0.053, r=0.0055, kir=1.0, **k):
        # İri vida sırası (dikişsiz)
        c_(yuz, pts, k=0, vida=p, vr=r, kir=kir, **k)

    def kap(yuz, sk, ton=0.0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı
        KAP.append((yuz, sk, ton, k))

    def nok_(yuz, pts, r=0.0062, k=1.5):
        NOK.append((yuz, pts, r, k))
    kay = lambda pts, dz=0.0, dv=0.0: [(p_[0] + dz, p_[1] + dv) for p_ in pts]

    # ---- Burun: silah levhası (halkadan 3,65'e), top oluklarının üstünde ve altında vida sıraları, arkasında çerçeve
    c_('G', [(4.702, 0.6), (4.702, -0.7)], k=0.45, gen=0.9)
    vida_('Y', [(4.345, 0.045), (3.665, 0.045)], 0.077, 0.0045, 0.9, cek=0.25)
    vida_('Y', [(4.24, 0.208), (3.70, 0.208)], 0.085, 0.0045, 0.8, cek=0.25)
    vida_('Y', [(4.02, -0.184), (3.66, -0.184)], 0.085, 0.0045, 0.8, cek=0.25)
    c_('Y', [(4.35, 0.33), (4.35, -0.45)], k=0.35, per=0.04, offs=(0.014,), kir=0.7)
    S6_CV = {'L': [(3.70, 0.62), (3.683, 0.413), (3.676, 0.345), (3.66, 0.248), (3.649, 0.13), (3.641, 0.013), (3.635, -0.102), (3.629, -0.188), (3.624, -0.274), (3.622, -0.458), (3.652, -0.62), (3.676, -0.684), (3.70, -0.80)],
             'R': [(3.70, 0.62), (3.68, 0.413), (3.671, 0.342), (3.642, 0.193), (3.628, 0.054), (3.621, -0.085), (3.619, -0.203), (3.619, -0.30), (3.625, -0.46), (3.69, -0.69), (3.70, -0.80)]}
    for s_ in 'LR':
        c_('G' + s_, S6_CV[s_], k=1.0, gen=1.1)
        vida_('G' + s_, kay(S6_CV[s_][2:], 0.021), 0.045, 0.0050, 0.9, cek=0.4)
        c_('G' + s_, kay(S6_CV[s_][2:], -0.018), k=0, per=0.036, offs=(0.0,), kir=0.5)
    kap('Y', ('d', 3.29, 0.204, 0.112), 0.03, vida=0.088, ic=0.021)
    c_('Y', [(3.635, -0.455), (2.797, -0.47), (2.306, -0.479)], k=0.9, per=0.036, offs=(0.016,), kir=0.7)
    kap('YL', ('d', 3.485, -0.539, 0.084), 0.02, vida=0.075)
    kap('YR', ('d', 3.51, -0.56, 0.08), 0.02, vida=0.075)
    c_('YL', [(3.345, -0.458), (3.361, -0.652)], k=0.8)
    c_('YR', [(3.36, -0.46), (3.42, -0.70)], k=0.8)
    c_('Y', [(3.587, -0.627), (3.361, -0.66)], k=0.6)
    kap('Y', ('k', 2.826, 3.03, -0.232, -0.13, 0.028), 0.05, k=1.3, gen=1.6)
    c_('Y', [(2.863, 0.513), (2.829, -0.119)], k=1.25, gen=2.4)
    nok_('Y', [(3.92, -0.487), (3.86, -0.49)], 0.009, 2.0)
    vida_('Y', [(4.45, -0.50), (3.70, -0.60)], 0.09, 0.005, 0.7)

    # ---- Kokpitin çevresi: camın eteğinde ve eşikte sık beyaz perçin, camın kızağı, ön camın çerçevesi
    S6_ESIK = [(2.88, 0.534), (2.32, 0.561), (1.774, 0.587), (1.226, 0.619), (0.548, 0.687)]
    for y_ in 'YK':
        c_(y_, S6_ESIK, k=0, per=0.034, offs=(0.0,), kir=0.55, cek=0.5)
    c_('K', kay(S6_ESIK, 0, 0.055), k=0, per=0.05, offs=(0.0,), kir=0.5, cek=0.3)
    c_('K', [(3.84, 0.60), (3.55, 0.612), (2.96, 0.60)], k=0, vida=0.06, vr=0.0045, kir=0.5)
    c_('U', [(3.70, 0.30), (3.70, -0.30)], k=0.5)

    # ---- Boylamasına ana dikiş (üst lonjeron): camın önünden kuyruğa, üstünde perçin
    S6_LON = [(2.9, 0.373), (2.274, 0.408), (1.79, 0.421), (1.32, 0.458), (1.0, 0.469), (0.4, 0.494), (0.168, 0.497), (-0.432, 0.477), (-1.06, 0.448), (-1.416, 0.413), (-2.0, 0.373),
              (-2.626, 0.316), (-3.335, 0.268), (-3.577, 0.227), (-3.997, 0.2), (-4.32, 0.187)]
    c_('Y', S6_LON, k=0.9, per=0.036, offs=(-0.016, 0.016), kir=0.75)

    # ---- Silah kapağı: eğik dörtgen, arkasında vida sütunu, içinde iki mandal
    S6_KAPI = {'L': [(2.8145, 0.324), (2.785, -0.219), (1.661, -0.252), (1.79, 0.389)], 'R': [(2.815, 0.335), (2.785, -0.215), (1.67, -0.25), (1.80, 0.385)]}
    for s_ in 'LR':
        y_ = 'Y' + s_
        kap(y_, ('c', S6_KAPI[s_]), 0.02, k=1.15, gen=1.15)
        c_(y_, [S6_KAPI[s_][1], (2.782, -0.458)], k=0.9, per=0.05, offs=(-0.02,), kir=0.6)
        c_(y_, [S6_KAPI[s_][2], (1.613, -0.49)], k=0.9)
        vida_(y_, kay([(1.80, 0.40), S6_KAPI[s_][2], (1.613, -0.48)], -0.03), 0.053, 0.0055, 0.95)
        c_(y_, [(2.76, 0.30), (2.735, -0.195)], k=0, per=0.05, offs=(0.0,), kir=0.5)
        c_(y_, [(2.74, -0.19), (1.70, -0.222)], k=0, per=0.05, offs=(0.0,), kir=0.5)
        kap(y_, ('k', 2.484, 2.51, 0.155, 0.32, 0.008), -0.02, k=1.1)
        kap(y_, ('k', 2.712, 2.738, -0.135, 0.032, 0.008), -0.02, k=1.1)
    c_('Y', [(1.766, 0.585), (1.742, 0.426)], k=0.7)
    nok_('Y', [(2.487, 0.095), (2.62, 0.30), (2.0, 0.30), (2.0, -0.10)], 0.007, 1.6)
    c_('Y', [(2.306, -0.479), (2.306, -0.65)], k=0.8, per=0.045, offs=(0.018,), kir=0.6)
    kap('Y', ('k', 2.384, 2.54, -0.636, -0.603, 0.012), -0.05, k=1.1)
    c_('Y', [(1.613, -0.49), (1.60, -0.80)], k=0.8, per=0.04, offs=(0.017,), kir=0.6)

    # ---- Kapağın ardı: yamuk ve yuvarlak köşeli kapaklar, noktalı vida sıraları ve sütunları
    kap('YL', ('c', [(1.677, 0.413), (1.616, 0.163), (1.479, 0.171), (1.484, 0.413)]), 0.03, vida=0.075, ic=0.02, vr=0.005)
    kap('YR', ('c', [(1.585, 0.385), (1.765, 0.37), (1.70, 0.12), (1.56, 0.13)]), 0.03, vida=0.075, ic=0.02, vr=0.005)
    kap('YL', ('k', 0.919, 1.4145, 0.15, 0.461, 0.04), -0.03, vida=0.09, ic=0.022, vr=0.005)
    kap('YR', ('k', 0.445, 0.92, 0.18, 0.47, 0.04), -0.03, vida=0.09, ic=0.022, vr=0.005)
    for a_, b_, y_ in ((1.637, 1.527, 0.113), (1.47, 0.96, 0.113), (0.847, 0.205, 0.158), (0.847, 0.205, 0.118)):
        vida_('YL', [(a_, y_), (b_, y_)], 0.053, 0.0055, 0.95)
    vida_('YR', [(0.87, 0.155), (0.45, 0.155)], 0.053, 0.0055, 0.95)
    vida_('YR', [(1.72, 0.11), (0.44, 0.11)], 0.053, 0.0055, 0.95)
    nok_('YR', [(0.97, 0.155), (1.13, 0.155), (1.22, 0.155), (1.31, 0.155), (1.4, 0.155)], 0.0058)
    for z_, a_, b_ in ((1.468, 0.113, -0.36), (1.395, 0.06, -0.35), (0.903, 0.08, -0.337), (0.839, 0.30, -0.345)):
        vida_('YL', [(z_, a_), (z_, b_)], 0.053, 0.0055, 0.95)
    for z_, a_, b_ in ((1.483, 0.06, -0.43), (1.415, 0.42, -0.43), (0.922, 0.08, -0.48), (0.86, 0.08, -0.48)):
        vida_('YR', [(z_, a_), (z_, b_)], 0.053, 0.0055, 0.95)
    for y_ in (-0.034, -0.24, -0.379):
        c_('Y', [(1.60, y_), (0.21, y_ + 0.004)], k=0, per=0.05, offs=(0.0,), kir=0.55, cek=0.8)
    c_('Y', [(1.60, -0.474), (0.21, -0.468)], k=0.4, per=0.05, offs=(0.0,), kir=0.55)
    c_('Y', [(0.39, 0.66), (0.385, 0.50)], k=0.7)
    c_('T', [(0.36, 0.42), (0.33, 0.16), (0.33, -0.16), (0.36, -0.42)], k=0.75, per=0.036, offs=(-0.016,), kir=0.6)

    # ---- Ana birleşim: arka gövde buradan sökülür. Çepeçevre iri cıvatalı dikiş
    S6_ANA = {'L': [(0.17, 0.75), (0.168, 0.497), (0.1645, -0.40), (0.16, -0.85)], 'R': [(0.197, 0.75), (0.195, 0.49), (0.185, -0.39), (0.18, -0.85)]}
    for s_ in 'LR':
        c_('G' + s_, S6_ANA[s_], k=1.25, gen=1.3)
        vida_('G' + s_, kay(S6_ANA[s_], 0.037), 0.05, 0.0058, 0.95)

    # ---- Birleşimin ardı: kare kapak, panjur, yuvarlak kapaklar, eğik çerçeve
    for s_, z0_, z1_, y0_, y1_ in (('L', -0.40, -0.089, 0.074, 0.448), ('R', -0.38, -0.065, 0.08, 0.44)):
        kap('Y' + s_, ('k', z0_, z1_, y0_, y1_, 0.022), 0.02, gen=1.1)
        nok_('Y' + s_, [(z_, y_) for z_ in (z0_ + 0.022, (z0_ + z1_) / 2, z1_ - 0.022) for y_ in (y0_ + 0.022, (y0_ + y1_) / 2 + 0.01, y1_ - 0.022) if not (z_ == (z0_ + z1_) / 2 and y0_ + 0.03 < y_ < y1_ - 0.03)], 0.0066)
    kap('YL', ('k', -0.403, -0.266, 0.111, 0.244, 0.006), -0.05, k=1.6, gen=2.0)
    kap('YR', ('k', -0.365, -0.265, 0.135, 0.22, 0.006), -0.05, k=1.6, gen=2.0)
    kap('YL', ('d', -0.526, 0.348, 0.084), 0.03, vida=0.075, ic=0.016, vr=0.005)
    kap('YL', ('d', -0.597, 0.158, 0.042), 0.02)
    kap('YL', ('d', -1.01, 0.098, 0.065), 0.0, k=0.6)
    kap('YR', ('k', -1.01, -0.90, 0.14, 0.40, 0.054), 0.02, vida=0.09, ic=0.018, vr=0.005)
    kap('T', ('k', -0.80, -0.56, 0.31, 0.46, 0.02), 0.02, vida=0.12, ic=0.02)
    kap('T', ('k', -0.76, -0.56, -0.425, -0.11, 0.02), 0.02, vida=0.1, ic=0.02)
    kap('T', ('d', 0.185, -0.255, 0.075), 0.02, vida=0.08)
    S6_EGK = {'L': [(-1.03, 0.75), (-1.013, 0.614), (-1.06, 0.494), (-1.094, 0.268), (-1.142, -0.103), (-1.174, -0.377), (-1.18, -0.85)],
              'R': [(-1.03, 0.75), (-1.02, 0.60), (-1.04, 0.47), (-1.105, 0.0), (-1.18, -0.57), (-1.19, -0.85)]}
    for s_ in 'LR':
        c_('G' + s_, S6_EGK[s_], k=1.0)
        vida_('G' + s_, kay(S6_EGK[s_], -0.021), 0.05, 0.0052, 0.85)
        c_('G' + s_, kay(S6_EGK[s_], 0.018), k=0, per=0.036, offs=(0.0,), kir=0.5)
    kap('YL', ('k', -1.445, -1.298, 0.185, 0.36, 0.008), 0.02, k=1.1, vida=0.12, ic=0.016, vr=0.005)
    kap('YR', ('k', -1.355, -1.21, 0.20, 0.375, 0.008), 0.02, k=1.1, vida=0.12, ic=0.016, vr=0.005)
    for z_ in (-0.0935, -0.234):
        vida_('Y', [(z_, 0.05), (z_, -0.36)], 0.053, 0.0052, 0.85)
    for z_ in (-1.29, -1.432):
        vida_('Y', [(z_, 0.16), (z_, -0.44)], 0.053, 0.0052, 0.85)
    vida_('Y', [(-0.413, -0.047), (-0.553, -0.33)], 0.05, 0.0052, 0.9)
    for y_ in (-0.006, -0.176, -0.324):
        c_('Y', [(0.14, y_), (-1.12, y_)], k=0, per=0.05, offs=(0.0,), kir=0.6, cek=0.8)
        c_('Y', [(-1.20, y_), (-2.62, y_ + 0.012)], k=0, per=0.05, offs=(0.0,), kir=0.4, cek=0.7)
    c_('YL', [(0.165, -0.39), (-0.424, -0.392), (-0.43, -0.41), (-1.17, -0.436), (-1.83, -0.475)], k=0.8, per=0.045, offs=(0.016,), kir=0.6)
    c_('YR', [(0.185, -0.395), (-0.41, -0.39), (-1.17, -0.435), (-1.83, -0.475)], k=0.8, per=0.045, offs=(0.016,), kir=0.6)
    c_('Y', [(-0.41, -0.47), (-0.6, -0.485), (-0.93, -0.52), (-1.18, -0.575)], k=0.7)

    # ---- Sırt: anten kepçesi, yakıt kapağının vidalı levhası, kuyruk dolgusunun iki yanında perçin
    kap('T', ('k', -1.505, -1.445, -0.085, 0.085, 0.01), -0.05, k=1.4)
    kap('T', ('k', -2.12, -1.60, -0.25, 0.25, 0.03), 0.03, vida=0.055, ic=0.02)
    for s_ in (1, -1):
        c_('T', [(-2.65, 0.245 * s_), (-3.25, 0.245 * s_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=1.0)
        c_('T', [(0.28, 0.30 * s_), (-0.52, 0.29 * s_)], k=0, per=0.045, offs=(0.0,), kir=0.5, cek=0.7)
        c_('T', [(-1.10, 0.33 * s_), (-2.60, 0.26 * s_)], k=0, per=0.045, offs=(0.0,), kir=0.5, cek=0.7)
    c_('T', [(0.44, 0.0), (-1.42, 0.0)], k=0.5, per=0.045, offs=(-0.014, 0.014), kir=0.5)
    c_('D', [(-2.0, 0.60), (-3.62, 0.535)], k=0, per=0.045, offs=(0.0,), kir=0.5, cek=0.5)

    # ---- Arka gövde: çepeçevre çerçeveler, hava freninin ardı, sıcak bölmenin eğik levhası
    S6_AR1 = [(-2.655, 0.75), (-2.677, 0.50), (-2.655, -0.006), (-2.639, -0.313), (-2.62, -0.80)]
    S6_AR2 = [(-3.345, 0.75), (-3.392, 0.437), (-3.335, 0.3), (-3.327, 0.074), (-3.303, -0.297), (-3.29, -0.80)]
    S6_AR3 = [(-4.36, 0.75), (-4.35, 0.34), (-4.324, 0.187), (-4.30, -0.297), (-4.29, -0.70)]
    for pts_, k_ in ((S6_AR1, 0.95), (S6_AR2, 0.95), (S6_AR3, 1.2)):
        c_('G', pts_, k=k_, gen=1.1)
        vida_('G', kay(pts_, -0.02), 0.05, 0.0050, 0.75)
        c_('G', kay(pts_, 0.018), k=0, per=0.036, offs=(0.0,), kir=0.5)
    c_('Y', [(-2.70, 0.284), (-3.085, 0.263)], k=0, vida=0.048, vr=0.0055, kir=0.95)
    vida_('Y', [(-3.075, 0.27), (-3.075, 0.10)], 0.048, 0.0055, 0.9)
    vida_('Y', [(-3.105, 0.27), (-3.105, 0.10)], 0.048, 0.0055, 0.9)
    sira_('Y', (-2.956,), 0.24, -0.30, 0.045, kir=0.6)
    sira_('Y', (-3.66, -3.99), 0.18, -0.46, 0.042, kir=0.55)
    kap('YL', ('k', -3.556, -3.352, -0.082, 0.058, 0.01), 0.03, k=1.1, vida=0.09, ic=0.015, vr=0.0048)
    kap('YR', ('k', -3.565, -3.35, -0.09, 0.05, 0.01), 0.03, k=1.1, vida=0.09, ic=0.015, vr=0.0048)
    kap('YR', ('k', -3.425, -3.35, -0.355, -0.315, 0.008), 0.0)
    c_('Y', [(-3.56, -0.006), (-4.28, -0.01)], k=0, per=0.045, offs=(0.0,), kir=0.5, cek=0.7)
    c_('Y', [(-3.33, -0.33), (-4.28, -0.29)], k=0.5, per=0.042, offs=(-0.014,), kir=0.55)
    S6_SIC = [(-4.99, 0.32), (-4.89, 0.171), (-4.79, -0.055), (-4.665, -0.329), (-4.60, -0.60)]
    c_('G', S6_SIC, k=1.0)
    vida_('G', kay(S6_SIC, -0.022), 0.045, 0.0052, 0.85)
    sira_('G', (-5.07, -5.26), 0.24, -0.52, 0.036, kir=0.6)
    c_('Y', [(-4.36, 0.219), (-5.22, 0.187)], k=0, vida=0.07, vr=0.0062, kir=1.0)
    kap('YL', ('k', -4.979, -4.834, -0.165, -0.10, 0.006), 0.0, k=0.7)
    kap('YR', ('k', -5.025, -4.885, -0.165, -0.10, 0.006), 0.0, k=0.7)
    c_('G', [(-5.40, 0.30), (-5.40, -0.60)], k=0.7)

    # ---- Dikey kuyruk ve dümen: hücum kenarına koşut ön kiriş, yatay kaburgalar, uç kapağı
    c_('D', s6_dk([(-4.86, 0.61), (-5.744, 2.40)]), k=0.65, per=0.067, offs=(0.015,), kir=0.5, cek=0.3)
    c_('D', s6_dk([(-5.262, 2.118), (-6.045, 2.118)]), k=0.3, kir=0.2)
    c_('D', s6_dk([(-5.679, 2.50), (-5.655, 2.235), (-5.64, 2.22), (-5.40, 2.222)]), k=0.55)
    c_('D', s6_dk([(-5.50, 2.17), (-6.03, 2.17)]), k=0, per=0.05, offs=(0.0,), kir=0.5, cek=0.4)
    if US:  # iki yanda vidalı bakım kapağı
        kap('D', ('c', s6_dk([(-5.473, 1.784), (-5.27, 1.846), (-4.922, 1.389), (-5.149, 1.239)])), 0.03, k=0.8, vida=0.05, ic=0.016, vr=0.0052)
    kap('D', ('d', *s6_kuy(-5.418, 0.964), 0.024), 0.0, k=0.8)
    c_('D', [(-4.37, 0.506), (-4.93, 0.506)], k=0, per=0.036, offs=(0.0,), kir=0.8)
    for y0_, y1_ in ((0.86, 0.80), (1.24, 1.17), (1.60, 1.52), (1.90, 1.82)):
        zo_, za_ = -4.86 - 0.477 * (y0_ - 0.55), float(s6_km(y1_)) + 0.02
        c_('D', [s6_kuy(zo_, y0_), (za_, s6_kuy(za_, y1_)[1])], k=0.2, per=0.04, offs=(0.0,), kir=0.45, cek=0.6)
    s6_du = lambda y_, p_: (float(s6_km(y_) * (1 - p_) + s6_ara(y_, S6_KF) * p_), y_)  # dümende veter payı p_ olan yer
    for p_ in (0.27, 0.60):
        c_('D', [s6_du(y_, p_) for y_ in (0.56, 1.0, 1.5, 2.0, 2.22)], k=0, per=0.046, offs=(0.0,), kir=0.5, cek=0.6)
    c_('D', [s6_du(y_, 0.86) for y_ in (0.56, 1.0, 1.5, 2.0, 2.22)], k=0.35, kir=0.4)
    for y_ in (0.60, 0.70):
        c_('D', [s6_du(y_, 0.08), s6_du(y_, 0.56)], k=0, per=0.045, offs=(0.0,), kir=0.45, cek=0.5)
    c_('D', s6_dk([(-4.09, 0.87), (-4.09, 0.62)]) + [(-4.08, 0.50)], k=0.35, kir=0.2)
    c_('D', [(-3.80, 0.655), (-3.96, 0.735), (-4.09, 0.83)], k=0.3, kir=0.15)

    # ---- Kanat: yarığın ardında bindirme, düz arka kiriş, kaburga aralarında soluk perçin, kapaklar, uçta cıvata sırası
    s6_ka = lambda a: 0.32 - 0.604 * (a - 0.87)
    c_('WU', [(s6_le(1.52) - 0.655, 1.52), (s6_le(5.45) - 0.655, 5.45)], k=0.6, per=0.036, offs=(0.015,), kir=0.7)
    c_('WU', [(s6_le(1.44) - 0.35, 1.44), (s6_le(5.32) - 0.35, 5.32)], k=0.35, per=0.05, offs=(0.012,), kir=0.4, cek=0.5)
    c_('W', [(s6_ka(0.87), 0.87), (s6_ka(5.43), 5.43)], k=0.95, vida=0.055, voff=(-0.02, 0.02), vr=0.0045, kir=0.65)
    c_('WL', [(s6_le(0.86) - 0.56, 0.86), (s6_le(5.45) - 0.56, 5.45)], k=0.7, per=0.036, offs=(0.016,), kir=0.7)
    S6_UC = [(-1.60, 5.525), (-1.9, 5.51), (-2.2, 5.50), (-2.45, 5.485), (-2.90, 5.475)]
    c_('W', S6_UC, k=0.7, vida=0.075, voff=(-0.022,), vr=0.0055, kir=0.8)
    for a_ in (1.10, 1.78, 2.12, 2.46, 2.80, 3.14, 3.48, 3.82, 4.16, 4.50, 4.84, 5.18):
        # Kaburga: arka kirişe dik; önde bindirmeye, arkada flapa ve kanatçığa dek
        z0_ = float(s6_le(a_)) - 0.68
        n_ = (0.856, -0.517)  # kirişin dikmesi (z, x): kaburga arkaya doğru gövdeye yatık
        L_ = max(0.1, (z0_ - (0.32 - 0.604 * (a_ - 0.87))) / (n_[0] - 0.604 * n_[1]))
        ark_ = 0.46 if a_ < 2.6 else 0.30
        c_('W', [(z0_, a_), (z0_ - n_[0] * L_, a_ + n_[1] * L_)], k=0, per=0.045, offs=(0.0,), kir=0.35, cek=0.9)
        z1_, a1_ = z0_ - n_[0] * L_, a_ + n_[1] * L_
        if a1_ < 5.3:
            c_('W', [(z1_ - 0.03, a1_), (z1_ - ark_, a1_ + 0.02)], k=0.25 if a1_ > 2.7 else 0, per=0.045, offs=(0.0,), kir=0.35, cek=0.7)
    for pay_ in (0.95, 1.22):
        c_('W', [(float(s6_le(1.55)) - pay_, 1.55), (float(s6_le(4.9)) - pay_ * 0.86, 4.9)], k=0, per=0.045, offs=(0.0,), kir=0.35, cek=0.7)
    kap('WU', ('c', [(-1.01, 3.07), (-1.27, 2.96), (-1.43, 3.19), (-1.17, 3.33)]), 0.03, vida=0.055, ic=0.02, vr=0.005)
    kap('WU', ('c', [(-1.44, 4.40), (-1.57, 4.58), (-1.83, 4.42), (-1.73, 4.22)]), 0.03, k=0.9, vida=0.07, ic=0.018, vr=0.005)
    kap('WU', ('d', -1.67, 4.37, 0.07), 0.0, k=0.7)
    kap('WU', ('c', [(-1.68, 4.17), (-1.84, 4.45), (-2.05, 4.36), (-1.88, 4.04)]), -0.07, k=0.9, vida=0.05, ic=0.018, vr=0.005)
    kap('WU', ('d', -0.165, 2.367, 0.075), 0.02, k=0.9)
    nok_('WU', [(-0.11, 2.39), (-0.165, 2.305), (-0.22, 2.39)], 0.008, 1.6)
    kap('WU', ('c', [(-0.225, 3.017), (-0.235, 2.982), (-0.335, 2.933), (-0.325, 2.968)]), -0.02, k=0.9)
    c_('WU', [(0.04, 1.34), (-0.18, 1.44)], k=0.6)
    c_('WU', [(-0.245, 1.83), (-0.25, 1.46)], k=0.6)
    nok_('WU', [(-0.12, 1.56), (-0.185, 1.65), (-0.24, 1.615), (-0.24, 1.75)], 0.009, 1.9)
    vida_('WU', [(-0.27, 1.435), (-0.65, 1.435)], 0.05, 0.005, 0.8)
    nok_('WU', [(-0.78, 2.63), (-0.83, 2.63)], 0.008, 1.7)
    for x_, z_ in ((3.17, -1.46), (4.10, -1.94), (5.40, -2.66)):
        kap('WU', ('k', z_ - 0.022, z_ + 0.022, x_ - 0.045, x_ + 0.045, 0.006), -0.08, k=1.2)
    # Alt yüz: bacak yuvasının ağzı, yakıt ve bakım kapakları, askı yuvaları
    kap('WL', ('k', -0.41, -0.13, 0.66, 1.50, 0.02), 0.0, k=1.2, gen=1.3)
    for z_, x_, r_ in ((-0.30, 1.95, 0.07), (-0.62, 2.55, 0.055), (-1.05, 3.35, 0.055), (-1.50, 4.20, 0.055), (0.72, 1.20, 0.05)):
        kap('WL', ('d', z_, x_, r_), 0.0, vida=0.07, ic=0.014, vr=0.0045)
    for z0_, z1_, x0_, x1_ in ((-0.02, 0.36, 1.86, 2.16), (-1.24, -0.98, 2.72, 3.02), (-1.62, -1.40, 3.60, 3.86)):
        kap('WL', ('k', z0_, z1_, x0_, x1_, 0.03), 0.02, vida=0.06, ic=0.018, vr=0.0048)

    # ---- Yatay kuyruk: açık başlı beyaz noktalı perçin sıraları, uçta kapak
    s6_s = lambda pts, dz=0.0: [(z_ + dz, x_) for x_, z_ in pts]
    c_('SK', s6_s([(1.83, -5.52), (0.6, -4.79), (0.22, -4.57)]), k=0.8, per=0.036, offs=(0.016,), kir=0.8)
    S6_YM = [(1.88, -5.80), (0.53, -5.17), (0.18, -5.03)]
    c_('SK', s6_s(S6_YM), k=1.0, gen=1.2)
    for d_ in (0.05, 0.17, 0.29):
        c_('SK', s6_s(S6_YM, -d_), k=0, per=0.036, offs=(0.0,), kir=0.6, cek=0.5)
    for x_ in (0.185, 0.335, 0.53, 0.77, 1.01, 1.25, 1.49, 1.72):
        zm_ = float(s6_ara(x_, S6_YM))
        c_('SK', [(zm_ - 0.03, x_), (float(s6_tz(x_, 1.0)) + 0.03, x_)], k=0, per=0.036, offs=(0.0,), kir=0.6, cek=0.5)
    for x_ in (0.395, 0.80, 1.20, 1.58):
        c_('SK', [(float(s6_tz(x_, 0.0)) - 0.05, x_), (float(s6_ara(x_, S6_YM)) + 0.03, x_)], k=0, per=0.036, offs=(0.0,), kir=0.5, cek=0.45)
    c_('SK', [(-4.85, 0.22), (-4.95, 0.5)], k=0, per=0.036, offs=(0.0,), kir=0.9)
    c_('SK', [(-4.95, 0.2), (-5.05, 0.5)], k=0, per=0.036, offs=(0.0,), kir=0.9)
    c_('SK', [(-5.50, 1.815), (-5.78, 1.815)], k=0.9)
    for x_, z_ in ((0.985, -5.41), (1.80, -5.79)):
        kap('SK', ('k', z_ - 0.025, z_ + 0.025, x_ - 0.0125, x_ + 0.0125, 0.004), -0.1, k=1.3)

    # ---- Karın: iki ana takım kapağı, burun takımı kapağı, orta dikiş, vidalı bakım kapakları
    for s_ in (1, -1):
        kap('B', ('k', -0.43, 0.32, 0.07 * s_, 0.62 * s_, 0.03), 0.02, k=1.25, gen=1.3)
        c_('B', [(0.27, 0.12 * s_), (-0.38, 0.12 * s_)], k=0, per=0.045, offs=(0.0,), kir=0.6)
        c_('B', [(0.27, 0.34 * s_), (-0.38, 0.34 * s_)], k=0, per=0.045, offs=(0.0,), kir=0.6)
        c_('B', [(2.70, 0.42 * s_), (0.42, 0.44 * s_)], k=0.6, per=0.042, offs=(-0.015,), kir=0.6)
        c_('B', [(-0.52, 0.40 * s_), (-2.60, 0.36 * s_)], k=0.6, per=0.042, offs=(-0.015,), kir=0.6)
    kap('B', ('k', 2.765, 3.765, -0.20, 0.338, 0.03), 0.02, k=1.25, gen=1.3)
    kap('B', ('k', 3.775, 4.33, -0.14, 0.17, 0.02), 0.02, k=1.15, gen=1.2)
    for a_, b_ in ((2.70, 0.36), (-0.47, -2.60), (-2.64, -4.28), (4.33, 4.62)):
        c_('B', [(a_, 0.0), (b_, 0.0)], k=0.7, per=0.045, offs=(-0.015, 0.015), kir=0.6)
    for z0_, z1_, x0_, x1_ in ((1.86, 2.36, 0.05, 0.33), (1.86, 2.36, -0.33, -0.05), (0.60, 1.40, 0.05, 0.36), (0.60, 1.40, -0.36, -0.05), (-1.46, -0.72, 0.05, 0.32), (-1.46, -0.72, -0.32, -0.05), (-2.30, -1.80, -0.24, -0.05)):
        kap('B', ('k', z0_, z1_, x0_, x1_, 0.025), 0.03, vida=0.06, ic=0.02, vr=0.005)
    for z_, x_, r_ in ((2.56, 0.16, 0.05), (1.62, -0.2, 0.05), (-0.60, 0.18, 0.045), (-2.06, 0.15, 0.06), (-2.95, 0.0, 0.055), (-3.85, 0.10, 0.045)):
        kap('B', ('d', z_, x_, r_), 0.0, k=0.9)

    # ---- Hava freni ve bacak kapağı: kenarı ve kaburgaları perçinli
    for y_ in (-0.52, -0.38, -0.22, -0.06):
        c_('F', [(-2.77, y_), (-3.31, y_)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (-2.77, -3.04, -3.31):
        c_('F', [(z_, 0.0), (z_, -0.585)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.7)
    for z_, y0_ in ((-0.113, -1.45), (-0.282, -1.26)):
        c_('O', [(z_, -0.84), (z_, y0_)], k=0, per=0.05, offs=(0.0,), kir=0.4, cek=0.4)
    c_('O', [(-0.115, -0.845), (-0.28, -0.845)], k=0, per=0.05, offs=(0.0,), kir=0.4, cek=0.4)

    # ---- İşleme
    ci4 = np.flatnonzero(cover)
    d4 = [a_.reshape(-1)[ci4] for a_ in (x, y, z, nx, ny, nz, pid)]
    m4 = bolgeler(*d4)
    Y4 = yuzler(*d4, m4)
    for yz_, pts_, k_ in CIZ:
        for ad_ in yuz_(yz_):
            Y4[ad_].cizgi(pts_, **k_)
    for yz_, sk_, _, k_ in KAP:
        for ad_ in yuz_(yz_):
            Y4[ad_].kapak(sk_, **k_)
    for yz_, pts_, r_, k_ in NOK:
        for ad_ in yuz_(yz_):
            a_ = Y4[ad_]
            for z0_, v0_ in pts_:
                j = a_.sec(z0_ - 0.04, z0_ + 0.04, v0_ - 0.04, v0_ + 0.04)
                a_.nokta(j, a_.u[j] - z0_, (a_.v[j] - v0_) * a_.s[j], max(r_, 0.0026 * RW), k_)
    # ---- Levhaların kalınlığı (2026-12-26, F-100D'nin onaylanan reçetesi; kullanıcı: "png giydirme gibi"): çizgi boyadan değil ışıktan okunur.
    # Birleşimde öndeki ya da üstteki sac ötekinin üstüne biner, vidalı kapaklar gövdeden ~1 mm kalkıktır. b yükseklik, e kenarın sırtı
    # (boya ilk orada aşınır; köşede daha çok)
    for a_ in Y4.values():
        a_.b, a_.e = np.zeros(len(a_.i), np.float32), np.zeros(len(a_.i), np.float32)
    for yz_, pts_, k_ in CIZ:
        if k_.get('k', 1.0) < 0.5:
            continue
        for ad_ in yuz_(yz_):
            a_ = Y4[ad_]
            for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=0.08)
                tu, tv = p1_[0] - p0_[0], p1_[1] - p0_[1]
                q_ = d * ((1 if tv > 0 else -1) if abs(tv) > abs(tu) else (-1 if tu > 0 else 1))  # artı: öndeki ya da üstteki levha
                a_.b[j] = np.maximum(a_.b[j], 0.0009 * m * np.clip(q_ / 0.005, 0, 1) * np.clip(1 - q_ / 0.07, 0, 1) ** 1.5)
                a_.e[j] = np.maximum(a_.e[j], m * np.clip(1 - np.abs(q_ - 0.009) / 0.009, 0, 1))
    for yz_, sk_, _, k_ in KAP:
        for ad_ in yuz_(yz_) if k_.get('k', 1.0) >= 0.5 else ():
            a_ = Y4[ad_]
            j, sd, al, yb = a_.sekil(sk_)
            q_ = np.clip(-sd / 0.008, 0, 1)
            a_.b[j] = np.maximum(a_.b[j], (0.001 if k_.get('vida') else 0.0006) * q_ * q_ * (3 - 2 * q_))
            kose = np.clip((np.abs(al) - yb + 0.05) / 0.05, 0, 1) if sk_[0] != 'd' else 0
            a_.e[j] = np.maximum(a_.e[j], np.clip(1 - np.abs(sd + 0.009) / 0.009, 0, 1) * (0.7 + 0.5 * kose))
    h4, g4, c4, p4, b4, e4 = (np.zeros(len(ci4), np.float32) for _ in range(6))
    for a_ in Y4.values():
        h4[a_.i], g4[a_.i] = np.minimum(h4[a_.i], a_.h), np.minimum(g4[a_.i], a_.g)
        c4[a_.i], p4[a_.i] = np.maximum(c4[a_.i], a_.c), np.maximum(p4[a_.i], a_.p)
        b4[a_.i], e4[a_.i] = np.maximum(b4[a_.i], a_.b), np.maximum(e4[a_.i], a_.e)
    del Y4
    # İnce kaplama çerçeveler arasında hafif dalgalı: parlama düz plastik gibi kaymasın; motorun çevresindeki ince çelik daha çok
    ds_ = m4['gov'] & (d4[2] < -4.3)
    h4 += g4 + b4 + ((0.0010 + 0.0011 * ds_) * (fbm(d4[0] * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5)).astype(np.float32) * ~(m4['kan'] | m4['yat'])
    H.reshape(-1)[ci4], cav.reshape(-1)[ci4] = h4, c4
    PER, CEK, KEN = (np.zeros((RES, RES), np.float32) for _ in range(3))  # perçin izi, perçin sırasının çukuru (kaburga), levha kenarı
    PER.reshape(-1)[ci4], CEK.reshape(-1)[ci4], KEN.reshape(-1)[ci4] = p4, np.clip(-g4 / 0.00042, 0, 1.5), e4
    del h4, g4, c4, p4, b4, e4, d4, m4, ds_
    # Sac dikişe yaklaşırken hafifçe içe döner, perçinin çevresi çukurlaşır (ozel_f100.py'deki ölçülerle; 4K karoda adım iki kat: aynı boy)
    H -= 0.00024 * SG * np.clip(cav, 0, 1)
    _c = cover.astype(np.float32)
    for kaynak, tur, derin, guc in ((cav, 9, 0.0009, 5.0), (PER, 4, 0.0006, 3.0)):
        q_ = np.clip(kaynak, 0, 1) * _c
        w_ = _c.copy()
        for a_ in ([1] if KARO else []) + [(2 if KARO else 1) * (1 + t_ // 3) for t_ in range(tur)]:
            q_ = (q_ + np.roll(q_, a_, 0) + np.roll(q_, -a_, 0) + np.roll(q_, a_, 1) + np.roll(q_, -a_, 1)) / 5
            w_ = (w_ + np.roll(w_, a_, 0) + np.roll(w_, -a_, 0) + np.roll(w_, a_, 1) + np.roll(w_, -a_, 1)) / 5
        q_ = np.where(cover, q_ / np.maximum(w_, 0.2), 0)
        H -= derin * np.clip(q_ * guc, 0, 1.4)
    del q_, w_, _c

if ADIM == 'son':
    P2, C2, E2 = down(PER), down(CEK), down(KEN)
    del PER, CEK, KEN
    ci2 = np.flatnonzero(cov2)
    pid2 = pid.reshape(TEX, k, TEX, k).max(axis=(1, 3))
    X, Y, Z, NX, NY, NZ2, PI2 = (a_.reshape(-1)[ci2] for a_ in (x2, y2, z2, nx2, ny2, nz2, pid2))
    A, YAN = np.abs(X), np.sign(X)
    M = bolgeler(X, Y, Z, NX, NY, NZ2, PI2)
    F = yuzler(X, Y, Z, NX, NY, NZ2, PI2, M)
    gov, ic_h, dik, gaga, kan, yat, fren, kapa, cam, slat = (M[a_] for a_ in ('gov', 'ic', 'dik', 'gaga', 'kan', 'yat', 'fren', 'kapa', 'cam', 'slat'))
    ust = NY > 0
    dis = gov & ~ic_h
    gvd = dis | fren | kapa | cam
    kanU, kanA = kan & ust, kan & ~ust

    def yum(q):
        q = np.clip(q, 0, 1)
        return q * q * (3 - 2 * q)

    def orta(sd, yk=0.0048):
        # Şeklin kenarı: içeride 1, dışarıda 0, ~1,5 piksel yumuşak (yakından basamak görünmesin)
        return np.clip(0.5 - sd / (2 * yk), 0, 1)

    def g_(f, oy=0.0, okt=3):
        # Gürültü: f = (x, y, z) sıklığı (1/m)
        return fbm(X * f[0] + oy, Y * f[1] + 1.7 * oy, Z * f[2] + 0.6 * oy, okt).astype(np.float32)

    def bas_i(i, w, renk):
        w = w[:, None]
        K[i] = K[i] * (1 - w) + renk * w

    def bas(a_, j, m, renk, mix=1.0):
        bas_i(a_.i[j], m * mix, renk)

    def boya(m, renk):
        K[...] = K * (1 - m[:, None]) + renk * m[:, None]

    def doldur(yuz, sk, renk, mix=1.0, yk=0.0048):
        for ad_ in yuz_(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            bas(F[ad_], j, orta(sd, yk), renk, mix)

    def cerceve(yuz, sk, gen, renk, mix=1.0, ic=0.0):
        for ad_ in yuz_(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            bas(F[ad_], j, orta(np.abs(sd + ic) - gen / 2), renk, mix)

    def serit(yuz, pts, gen, renk, mix=1.0, yk=0.0048):
        for ad_ in yuz_(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = F[ad_].dogru(p0_, p1_, pay=gen + 0.03)
                bas(F[ad_], j, orta(np.abs(d) - gen / 2, yk) * m, renk, mix)

    YZ_ = {}

    def maske(png, U, V, w, h):
        # tools/blender/yazi maskesinden alan ortalaması: maske çıkış pikselinden çok ince; kenar iki piksele yayılır, basamaklanmaz
        if png not in YZ_:
            im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
            im_.colorspace_settings.name = 'Non-Color'
            YZ_[png] = np.array(im_.pixels[:], np.float32).reshape(im_.size[1], im_.size[0], 4)[..., 0]
        tx_ = YZ_[png]
        H_, W_ = tx_.shape
        ag_ = ((-0.9, 0.5), (-0.45, 1.0), (0.0, 1.2), (0.45, 1.0), (0.9, 0.5))
        t_ = 0
        for ou, wu in ag_:
            for ov, wv in ag_:
                a_, b_ = (U + ou * TXO / w) * W_, (V + ov * TXO / h) * H_
                ic_ = (a_ >= 0) & (a_ < W_) & (b_ >= 0) & (b_ < H_)
                t_ = t_ + wu * wv / 17.64 * tx_[np.clip(b_, 0, H_ - 1).astype(np.int64), np.clip(a_, 0, W_ - 1).astype(np.int64)] * ic_
        return t_
    ISR = np.zeros(len(X), np.float32)  # koyu yazı: üstünde perçin başları ovulup açılmış

    def yazi_(yuz, png, z0, v0, h, renk, mix=0.94, en=None, egim=0.0, asin=0.3, isr=False):
        # Yan yüzde bakana göre soldan sağa; egim: satırın geriye doğru inişi (derece); asin: yer yer solmuş
        if png not in YZ_:
            maske(png, np.zeros(1), np.zeros(1), 1, 1)
        w = en or h * YZ_[png].shape[1] / YZ_[png].shape[0]
        c_e, s_e = math.cos(math.radians(egim)), math.sin(math.radians(egim))
        r_ = math.hypot(w, h) / 2 + 0.01
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j = a_.sec(z0 - r_, z0 + r_, v0 - r_, v0 + r_)
            ge, yu = z0 - a_.u[j], (a_.v[j] - v0) * a_.s[j]
            U = (-1 if ad_[-1] == 'R' else 1) * (ge * c_e - yu * s_e) / w + 0.5
            yazi_bas(a_, j, U, (ge * s_e + yu * c_e) / h + 0.5, png, w, h, renk, mix, asin, isr)

    def yazi_d(yuz, png, x0, z0, w, h, renk, mix=0.94, egim=0.0, asin=0.3, isr=False):
        # Kanatta ve sırtta: harflerin tepesi buruna bakar, üstten ya da alttan bakınca soldan sağa okunur. x0, z0 yazının ortası (x işaretli)
        c_e, s_e = math.cos(math.radians(egim)), math.sin(math.radians(egim))
        a_ = F[yuz]
        r_ = math.hypot(w, h) / 2 + 0.01
        i0 = a_.sec(z0 - r_, z0 + r_, abs(x0) - r_, abs(x0) + r_) if yuz[0] == 'W' else a_.sec(z0 - r_, z0 + r_, x0 - r_, x0 + r_)
        j = i0[X[a_.i[i0]] * x0 > 0]
        sg_, zg_ = (1 if yuz[-1] == 'L' else -1) * (X[a_.i[j]] - x0), a_.u[j] - z0
        yazi_bas(a_, j, (sg_ * c_e + zg_ * s_e) / w + 0.5, (zg_ * c_e - sg_ * s_e) / h + 0.5, png, w, h, renk, mix, asin, isr)

    def yazi_bas(a_, j, U, V, png, w, h, renk, mix, asin, isr):
        i = a_.i[j]
        sol_ = (1 - asin * np.clip((0.6 * n_in[i] + 0.4 * n_to[i] - 0.5) / 0.12, 0, 1)) * (1 - min(1.0, 2.2 * asin) * asinm[i]) * np.where(pul_[i], 1 - min(0.8, 1.8 * asin), 1)
        t_ = maske(png, U, V, w, h) * sol_
        bas(a_, j, t_, renk * (1 + 0.16 * (n_or[i] - 0.5))[:, None], mix)
        BOY[i] = np.maximum(BOY[i], t_ * mix)
        if isr:
            ISR[i] = np.maximum(ISR[i], t_)

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.8):
        # Okunmayacak kadar küçük talimat yazısı: harfler arasında koyuluk farkı, sözcükler arasında boşluk
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), v0 - h, v0 + h)
            q_ = a_.u[j] / (0.72 * h)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2, 0.004) * np.where(q < 0.17, 0.05, 0.4 + 0.5 * q) * (0.8 + 0.2 * np.cos(2 * np.pi * (q_ - hc - 0.5))), renk, mix)
    n_ge, n_bu, n_ta = g_((0.55, 0.8, 0.55), 2), g_((1.6, 1.9, 1.2), 9), g_((1.1, 1.5, 0.9), 21)
    n_or, n_in, n_to = g_((5, 5, 4), 1), g_((21, 21, 17), 4), g_((52, 52, 44), 13, 2)

    PX = max(1, int(round(0.0068 / TXO)))  # 4K dokuda bulanıklık adımı iki piksel: hale metrede aynı kalır

    def bula(a_, n):
        for p_ in [1] * (PX > 1) + [PX] * n:
            a_ = (a_ + np.roll(a_, p_, 0) + np.roll(a_, -p_, 0) + np.roll(a_, p_, 1) + np.roll(a_, -p_, 1)) / 5
        return a_

    f1_ = lambda a_: a_.reshape(-1)[ci2]
    cv, pr, cek = f1_(cav2), f1_(P2), f1_(C2)  # dikiş, perçin, perçin sırasının çukuru
    halo, hal2, ken = f1_(bula(cav2, 7)), f1_(bula(P2, 3)), np.clip(f1_(bula(E2, 4)) * 2.0, 0, 1.3)  # dikişin ve perçinin çevresi, levha kenarı
    kir_ = np.clip((g_((1.7, 1.7, 1.3), 40) - 0.36) / 0.3, 0, 1)  # kirin yeri: öbek öbek
    lek = np.clip((g_((1.9, 1.9, 1.9), 8) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x4A4136)
    # Boya, yazı ve işaret levha kenarında ve perçin başında aşınır (F-100D'deki gibi; kullanıcı: "png giydirme gibi")
    asinm = np.clip(0.75 * np.clip(pr * 1.6, 0, 1) + np.clip(ken * 1.4, 0, 1) * np.clip((g_((38, 38, 38), 2) - 0.53) / 0.06, 0, 1), 0, 1)
    pul_ = g_((34, 34, 34), 7) > 0.74
    # F-100D'nin onaylanan metal görünüşünün gürültüleri: bulut bulut donukluk, haddeleme çizgileri, yanlarda yukarıdan aşağı yumuşak kolonlar
    b1, b2 = fbm(X * 1.1 + 4, Y * 1.1, Z * 0.9, 4).astype(np.float32) - 0.5, fbm(X * 3.6, Y * 3.6 + 7, Z * 3.6, 3).astype(np.float32) - 0.5
    cz = fbm(X * 2.0, Y * 2.0, Z * 44, 2).astype(np.float32) - 0.5
    kol = (fbm(Z * 7.5 + 3, Y * 0.55, YAN * 4 + 1, 3).astype(np.float32) - 0.5) * np.clip(1.25 - np.abs(NY) * 1.3, 0, 1)
    BOY = np.zeros(len(X), np.float32)  # boyalı yer (gölgelendiricide metal sayılmaz)

    def renk_(q, tab):
        # Kırık çizgi boyunca renk: tab = [(q, 0xRRGGBB)]
        tab = sorted(tab)
        c_ = np.stack([lin(t_[1]) for t_ in tab])
        return np.stack([np.interp(q, [t_[0] for t_ in tab], c_[:, i_]) for i_ in range(3)], -1).astype(np.float32)

    def boyali(m, renk, solma=1.0):
        # Boyalı yer: renk solar, perçin başında ve levha kenarında yer yer altındaki metal görünür
        m = np.clip(m, 0, 1).astype(np.float32)
        r_ = renk if np.ndim(renk) == 2 else renk[None]
        boya(m, r_ * (1 + solma * (0.10 * b1 + 0.09 * b2 + 0.07 * (n_or - 0.5) + 0.05 * (n_in - 0.5)))[:, None])
        BOY[...] = np.maximum(BOY * (1 - m), m)
    KAH = lin(0x47433D)  # görsellerde kir kahverengi değil, nötr koyu gri
    # Haçı gölgelendirici çizer: kızıl halka altında kalır (işaretli uzaklık, yarıçap birimi)
    US = KIND == 'sabre'  # F-86F: çıplak metal, ABD yazıları; haç yerine şeritli yıldız
    s6_u, s6_v = (np.abs(Z + 2.38) / 0.36, np.abs(Y - 0.01) / 0.36) if US else (np.abs(Z + 2.095) / 0.4, np.abs(Y + 0.06) / 0.4)
    HAC = dis & (np.abs(NX) > 0.3) & (np.hypot(s6_u, s6_v) < 0.97) if US else dis & (np.abs(NX) > 0.3) & (np.minimum(np.maximum(s6_u - 1, s6_v - 0.34 - 0.145 * s6_u ** 2), np.maximum(s6_v - 1, s6_u - 0.34 - 0.145 * s6_v ** 2)) < 0.004)

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek çerçevelerde ve lonjeronda), bulut bulut donukluk, dik yumuşak kolonlar
    s6_cz = [S6_SIC, S6_AR3, S6_AR2, S6_AR1, S6_EGK['L'], S6_ANA['L'], [(1.80, 0.75), (1.79, 0.389), (1.661, -0.252), (1.60, -0.80)], [(2.83, 0.75), (2.8145, 0.324), (2.785, -0.219), (2.78, -0.80)], S6_CV['L']]
    iz_ = sum((Z > s6_ara(Y, [(p_[1], p_[0]) for p_ in c_z])).astype(np.int64) for c_z in s6_cz)
    lon_ = s6_ara(Z, S6_LON)
    alt_ = s6_ara(Z, [(3.6, -0.455), (2.3, -0.479), (0.2, -0.47), (0.16, -0.39), (-1.8, -0.475), (-3.3, -0.33), (-4.3, -0.29), (-5.4, -0.32)])
    karin = NY < -0.80
    iy_ = (Y > lon_).astype(np.int64) + (Y > alt_) + 3 * karin
    yn_ = np.where(karin, 0, YAN).astype(np.int64)
    h_, hr_ = hash3(iz_ + 11, iy_ + 3, yn_ + 5).astype(np.float32), hash3(iz_ + 211, iy_ + 13, yn_ + 25).astype(np.float32)
    K = renk_(Z, [(5.2, 0xBAB8B2), (1.6, 0xBAB8B2), (-1.1, 0xB8B6B0), (-3.3, 0xB5B2AC), (-4.30, 0xB1AEA9), (-4.34, 0xA9A6A1), (-4.75, 0x9A9793), (-5.15, 0x827F7B), (-5.5, 0x6A6865)])
    onb = np.where(gvd, 0.30, 0.35).astype(np.float32)  # dik kolonların gücü (çoğu oluklu sac gibi duruyor); görsellerde ton bulut bulut
    bul_ = np.clip((fbm(X * 2.3 + 1, Y * 2.6, Z * 1.7 + 5, 4).astype(np.float32) - 0.47) / 0.2, 0, 1)
    K = K * (1 + 0.12 * (h_ - 0.5) + 0.20 * b1 + 0.16 * b2 + onb * (0.07 * cz + 0.22 * kol) - 0.11 * bul_)[:, None]
    K = K * (1 + (0.04 * (hr_ - 0.45) + 0.05 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
    # Kanat ve yatay kuyruk: biraz donuk, mavimsi; kaburga aralarında yumuşak yastık tonu
    s6_s1, s6_s2 = A * 0.856 - Z * 0.517, Z * 0.856 + A * 0.517
    yas = fbm(s6_s1 * 2.7 + 3 * YAN, s6_s2 * 2.3, YAN * 4 + ust * 9, 2).astype(np.float32) - 0.5
    gen_ = fbm(s6_s1 * 0.9 + 5 * YAN, s6_s2 * 1.1, YAN * 7 + ust * 5, 3).astype(np.float32) - 0.5
    K = np.where((kan | yat)[:, None], lin(0xB2B3B3) * (1 + 0.21 * yas + 0.24 * gen_ + 0.13 * b2 + 0.05 * (n_or - 0.5))[:, None], K)
    # Yarık, flap ve kanatçık ayrı parçadır: ton farkı
    K = K * (1 + 0.035 * slat - 0.045 * (kan & (PI2 == 6)) - 0.02 * (kan & (PI2 == 2)))[:, None]
    fz_ = np.searchsorted(np.array([0.95, 1.35, 1.75, 2.29]), Y).astype(np.int64)
    dum = dik & (PI2 == 4)
    s6_on = s6_ara(Y, [(p_[1], p_[0]) for p_ in s6_dk([(-5.403, 2.114), (-5.083, 1.693), (-4.774, 1.288), (-4.441, 0.847)]) + [(-4.152, 0.473)]])
    kp_ = np.clip((s6_on - Z) / np.maximum(s6_on - s6_km(Y), 0.2), 0, 1).astype(np.float32)
    kd_ = np.clip((s6_km(Y) - Z) / np.maximum(s6_km(Y) - s6_ara(Y, S6_KF), 0.1), 0, 1).astype(np.float32)
    kp_ = kp_ * kp_ * (3 - 2 * kp_)
    ucu = dik * orta(s6_kuy(-5.6, 2.107)[1] - Y)
    SUS = 1.0 if os.environ.get('DOKU_SUS') == '1' else 0.0  # süslü boya mı
    # Süslü boyada dişlerin ardı arkaya doğru koyulaşan metal (görseldeki gibi); süssüzde kuyruk gövdeyle aynı açık metal
    RK_ = lin(0xABA699) * (1 - kp_)[:, None] + lin(0x777266) * kp_[:, None] if SUS else lin(0xB6B4AE) * (1 - kp_)[:, None] + lin(0xACAAA4) * kp_[:, None]
    # Dümen: yukarısı açık, dibi koyu; menteşenin ardında ve arka kenarda açık, ortada koyu kuşak, aralarında boyuna yumuşak izler
    izd_ = fbm(kd_ * 7.0 + 3 * YAN, Y * 0.8 + 2, YAN * 5 + 1, 3).astype(np.float32) - 0.5
    kus_ = 1 + 0.30 * np.exp(-((kd_ - 0.05) / 0.05) ** 2) + 0.24 * np.exp(-((kd_ - 0.93) / 0.07) ** 2) - 0.16 * np.exp(-((kd_ - 0.44) / 0.12) ** 2) + 0.55 * izd_
    duk_ = lin(0x5A564B) * ((0.80 + 0.46 * np.clip((Y - 0.55) / 1.65, 0, 1)) * kus_)[:, None] if SUS else lin(0xA8A6A0) * (0.95 + 0.07 * np.clip((Y - 0.55) / 1.65, 0, 1) + 0.24 * (kus_ - 1))[:, None]
    if US:  # dümenin dibi koyu, yukarı doğru gövdenin metaline açılır
        duk_ = renk_(Y, [(0.44, 0x67645C), (0.95, 0x747169), (1.35, 0x96938C), (1.9, 0xA9A7A1), (2.7, 0xB0AEA8)]) * (1 + 0.55 * (kus_ - 1))[:, None]
    RK_ = np.where(dum[:, None], duk_, RK_)
    RK_ = RK_ * (1 - ucu)[:, None] + lin(0xBDBBB3) * ucu[:, None]
    K = np.where(dik[:, None], RK_ * (1 + 0.10 * (hash3(fz_ + 40, dum * 3 + 1, yn_ + 7).astype(np.float32) - 0.5) + 0.17 * b1 + 0.14 * b2 + 0.06 * (n_or - 0.5))[:, None], K)
    # Ana bacağın dış kapağı: donuk açık gri-bej
    K = np.where(kapa[:, None], lin(0xB3AFA5) * (1 + 0.08 * b1 + 0.07 * b2 + 0.05 * (n_or - 0.5))[:, None], K)
    K = np.where((cam & (US | (Z < 2.95)))[:, None], lin(0xBDBBB6) * (1 + 0.12 * b1 + 0.10 * b2)[:, None], K)
    # Kapaklar: gövdeden ayrı ton
    for yz_, sk_, ton_, _ in KAP:
        if ton_:
            for ad_ in yuz_(yz_):
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + ton_ * 1.6 * orta(sd))[:, None]

    ORMAN = not US and os.environ.get('DOKU_SUS') == '2'  # "Orman sisi" görünümü: yeşil-gri örtme, altı açık gri
    if ORMAN:
        def egri(pts, n=5):
            # Okunan noktalardan geçen yumuşak eğri (Catmull-Rom); iki ucu dışarıda kalır
            p_ = np.array([pts[0]] + list(pts) + [pts[-1]], float)
            out = []
            for a_, b_, c_3, d_ in zip(p_[:-3], p_[1:-2], p_[2:-1], p_[3:]):
                for t_ in np.arange(n) / n:
                    out.append(tuple(0.5 * (2 * b_ + (c_3 - a_) * t_ + (2 * a_ - 5 * b_ + 4 * c_3 - d_) * t_ ** 2 + (3 * b_ - a_ - 3 * c_3 + d_) * t_ ** 3)))
            return out + [tuple(pts[-1])]

        def yesil_(a_, polis):
            # Yeşil alanın payı: çokgenlere uzaklık; kenar hafif dalgalı, püskürtme yumuşaklığında
            sd_ = np.full(len(a_.i), 9.0, np.float32)
            for p_ in polis:
                j, s_, _, _ = a_.cokgen(p_, 0.1)
                sd_[j] = np.minimum(sd_[j], s_)
            return orta(sd_ + 0.030 * (n_or[a_.i] - 0.5) + 0.014 * (n_in[a_.i] - 0.5), 0.008)
        # Gövde silindir gibi açılır: v = tepeden açı (sol +) / pi; sınırlar kullanıcının görsellerinin modele yansıtılmış hâlinden
        TH = (np.arctan2(X, Y + 0.05) / np.pi).astype(np.float32)
        s6_g = lambda l_: [(z_, t_ * 1.9) for z_, t_ in l_]
        ON = s6_g(egri([(0.32, 0.850), (0.32, 0.650), (0.35, 0.550), (0.36, 0.425), (0.41, 0.325), (0.46, 0.175), (0.52, 0.012), (0.57, -0.050), (0.75, -0.137), (1.10, -0.238), (1.25, -0.337), (1.45, -0.425), (1.65, -0.500), (1.85, -0.600), (2.10, -0.680), (2.40, -0.725), (2.60, -0.850)])
                  + egri([(4.30, -0.850), (4.50, -0.780), (4.51, -0.725), (4.45, -0.575), (4.32, -0.450), (4.17, -0.325), (4.10, -0.250), (4.05, 0.000), (3.92, 0.238), (3.85, 0.275), (3.65, 0.325), (3.40, 0.387), (3.20, 0.488), (2.95, 0.575), (2.60, 0.662), (2.35, 0.738), (2.30, 0.850)]))
        ORT = s6_g(egri([(-3.35, 0.850), (-3.31, 0.713), (-3.20, 0.588), (-3.16, 0.463), (-3.18, 0.338), (-3.15, 0.250), (-3.04, 0.150), (-2.90, 0.050), (-2.82, 0.000), (-2.75, -0.100), (-2.60, -0.250), (-2.48, -0.337), (-2.41, -0.400), (-2.44, -0.500), (-2.44, -0.613), (-2.25, -0.700), (-2.10, -0.850)])
                   + egri([(-0.25, -0.850), (-0.38, -0.725), (-0.50, -0.625), (-0.75, -0.500), (-0.85, -0.387), (-0.88, -0.275), (-1.00, -0.150), (-1.25, -0.025), (-1.40, 0.075), (-1.58, 0.200), (-1.69, 0.300), (-1.73, 0.412), (-1.73, 0.575), (-1.70, 0.725), (-1.68, 0.850)]))
        KUY = s6_g(egri([(-4.33, 0.020), (-4.33, -0.100), (-4.30, -0.250), (-4.25, -0.375), (-4.13, -0.525), (-3.98, -0.625), (-3.86, -0.720), (-3.80, -0.850)]) + egri([(-5.10, -0.850), (-5.07, -0.6), (-5.02, -0.35), (-5.04, -0.20)]) + [(-6.6, -0.17), (-6.6, 0.020)])
        yes = np.zeros(len(X), np.float32)
        a_ = Yuz(dis | dik | cam | fren, Z, TH * 1.9)
        yes[a_.i] = yesil_(a_, [ON, ORT, KUY])
        # Kanat ve yatay kuyruk üstten okunur
        a_ = Yuz(kan, Z, X, NY)
        zx_ = lambda l_: [(z_, x_) for x_, z_ in l_]
        yes[a_.i] = yesil_(a_, [
            zx_(egri([(3.88, 0.15), (3.88, -0.28), (3.90, -0.46), (3.91, -0.71), (3.93, -0.98), (4.07, -1.20), (4.16, -1.44), (4.20, -1.75), (4.25, -1.93), (4.30, -2.14), (4.39, -2.36), (4.40, -2.54), (4.41, -2.91)]) + [(6.5, -3.6), (6.5, 0.6)]),
            zx_(egri([(2.24, 1.37), (2.04, 1.12), (1.87, 0.94), (1.62, 0.70), (1.56, 0.54), (1.62, 0.39), (1.87, 0.18), (2.11, -0.13), (2.30, -0.40), (2.42, -0.71), (2.60, -0.95), (2.85, -1.17), (2.98, -1.32), (3.02, -1.50), (2.97, -1.84), (2.88, -2.30)])
                + egri([(1.44, -1.38), (1.39, -1.06), (1.35, -0.83), (1.26, -0.62), (1.07, -0.46), (0.89, -0.28), (0.82, -0.07), (0.71, 0.15), (0.3, 0.6)]) + [(0.3, 3.0), (1.9, 2.4)]),
            zx_(egri([(-2.31, 1.19), (-2.11, 1.09), (-1.98, 1.05), (-1.87, 0.85), (-1.77, 0.57), (-1.64, 0.36), (-1.46, 0.18), (-1.18, -0.01), (-1.00, -0.10), (-0.82, -0.23), (-0.64, -0.40), (-0.3, -0.6)]) + [(-0.3, -2.2)]
                + egri([(-1.95, -1.85), (-2.10, -1.65), (-2.31, -1.52), (-2.47, -1.44), (-2.68, -1.29), (-2.83, -1.10), (-2.93, -0.89), (-3.02, -0.71), (-3.20, -0.56), (-3.44, -0.37), (-3.54, -0.22), (-3.59, -0.05), (-3.60, 0.21), (-3.62, 0.7)])),
            zx_(egri([(-4.51, -0.40), (-4.36, -0.68), (-4.29, -0.83), (-4.25, -1.01), (-4.33, -1.20), (-4.43, -1.47), (-4.61, -1.72), (-4.76, -1.93), (-4.85, -2.14), (-4.88, -2.36), (-4.97, -2.60), (-5.06, -2.85), (-5.14, -3.2)]) + [(-6.5, -3.8), (-6.5, 0.2)])])
        a_ = Yuz(yat, Z, X, NY)
        yes[a_.i] = yesil_(a_, [zx_(egri([(0.77, -4.40), (0.83, -4.80), (0.92, -4.98), (1.01, -5.20), (1.06, -5.47), (1.07, -5.78), (1.08, -6.30)]) + [(-3.0, -6.8), (-3.0, -3.8)])])
        # Dikey kuyruk: görselde okunan yer modele taşınır; uçta hücum kenarındaki gri levhanın köşeleri keskin
        s6_f = lambda l_: [s6_kuy(*p_) for p_ in l_]
        for ad_, KN in (('DR', [(-6.9, 0.30), (-6.9, 2.9), (-5.70, 2.9), (-5.70, 2.225), (-5.42, 2.205)] + egri([(-5.42, 2.12), (-5.25, 1.99), (-5.10, 1.89), (-4.99, 1.83), (-4.94, 1.74), (-4.92, 1.60), (-4.95, 1.40), (-4.97, 1.20), (-4.97, 1.02), (-4.93, 0.90), (-4.85, 0.78), (-4.73, 0.65), (-4.60, 0.55), (-4.50, 0.50), (-4.38, 0.45), (-4.31, 0.30)])),
                        ('DL', [(-6.9, 0.30), (-6.9, 2.9), (-5.71, 2.9), (-5.70, 2.225), (-5.33, 2.195)] + egri([(-5.28, 2.10), (-5.17, 1.96), (-5.10, 1.82), (-5.16, 1.66), (-5.30, 1.52), (-5.345, 1.40), (-5.33, 1.27), (-5.28, 1.10), (-5.25, 0.98), (-5.25, 0.85), (-5.29, 0.70), (-5.30, 0.55), (-5.31, 0.30)]))):
            a_ = Yuz(dik & (X * (1 if ad_ == 'DL' else -1) > 0) & (Z < -3.55), Z, Y, NX)
            yes[a_.i] = yesil_(a_, [[(-7.2, 0.30), (-7.2, 3.2), (s6_kuy(-5.70, 2.225)[0], 3.2)] + s6_f(KN[3:])])
        # Alt yüzler açık gri: gövdede yanların dibinden, kanat ve yatay kuyrukta kenardan
        alt3 = np.where(dis | fren, np.clip((np.abs(TH) + 0.02 * (n_or - 0.5) - 0.722) / 0.014 + 0.5, 0, 1), np.where(kan | yat, np.clip(0.5 - (NY + 0.10 * (n_or - 0.5)) / 0.16, 0, 1), kapa * 1.0)).astype(np.float32)
        yes = yes * (1 - alt3)
        sol3 = 0.55 * b1 + 0.45 * (n_bu - 0.5) + 0.30 * (n_or - 0.5)  # güneşte solma: öbek öbek
        ak3 = fbm(Z * 1.1 + 3, X * 9 + 5 * YAN, Y * 9, 3).astype(np.float32) - 0.5  # uçuş yönünde ince izler
        ko3 = (g_((0.7, 0.7, 5.5), 83, 3) - 0.5) * (dis | dik)  # gövdede çerçeve çerçeve dik solma kuşakları
        R3 = lin(0x868C8D) * (1 + 0.30 * sol3 + 0.12 * ak3 + 0.42 * ko3)[:, None]
        R3 = R3 * (1 - yes)[:, None] + (lin(0x534F36) * (1 + 0.36 * sol3 + 0.14 * ak3 + 0.30 * ko3)[:, None]) * yes[:, None]
        R3 = R3 * (1 - alt3)[:, None] + (lin(0xA1A5A5) * (1 + 0.20 * sol3 + 0.10 * ak3 + 0.25 * ko3)[:, None]) * alt3[:, None]
        boyali(~ic_h * (1 - 0.55 * asinm), R3, 0.6)
        # Aşınma: dikey kuyruğun ve kanadın hücum kenarında pul pul açılmış boya, kanat dibinde basılan yerde altındaki metal
        on3 = np.where(dik & (Z < -3.55), s6_ara(Y, S6_KH) - Z, np.where(kan, np.interp(A, WR[:, 0], WR[:, 2]) - Z, 9)).astype(np.float32)
        pu3 = g_((13, 13, 13), 71, 4)
        pu3 = 0.62 * pu3 + 0.38 * g_((46, 46, 46), 77, 3)
        ye3 = np.where(dik, 0.05 * np.clip((Y - 1.05) / 0.3, 0, 1) - 0.02, -0.085)  # en çok dikey kuyruğun üst yarısında
        as3 = np.clip((pu3 - 0.485 + ye3 - 1.15 * np.clip(on3 - 0.015, 0, 1)) / 0.05, 0, 1) * (on3 < 0.20)
        ba3 = kanU * (A < 1.40) * np.clip((A - 0.80) / 0.06, 0, 1) * np.clip((Z + 0.05) / 0.3, 0, 1) * np.clip((g_((9, 9, 7), 73, 4) + 0.12 * (n_bu - 0.5) - 0.53) / 0.04, 0, 1)
        boya(np.clip(0.62 * as3, 0, 1), lin(0xAEB2B1) * (1 + 0.3 * b2)[:, None])
        boya(np.clip(0.62 * ba3, 0, 1), lin(0x868F98) * (1 + 0.4 * b2)[:, None])
        BOY = BOY * (1 - 0.55 * ba3 - 0.3 * as3)

    # ---- Sıcak bölme: egzozun çevresinde yanık metal, yatay kuyruğun dibinde koyu is
    ark = np.clip((s6_ara(Y, [(p_[1], p_[0]) for p_ in S6_SIC]) - Z) / 0.012, 0, 1) * (dis & ~gaga)
    ince = fbm(Z * 22, np.arctan2(Y + 0.15, A) * 1.3 + 3 * YAN, Z * 0 + 2, 3).astype(np.float32) - 0.5
    K = K * (1 + ark * (0.22 * ince + 0.20 * b2))[:, None]
    K = K * (1 - (ark * np.clip(0.4 - 2.0 * ince, 0, 1) * 0.35)[:, None] * np.array([0.10, 0.15, 0.20], np.float32))
    boya(dis * np.clip((-5.28 - Z) / 0.2, 0, 1) * 0.5, lin(0x454240) * (1 + 0.5 * b2)[:, None])
    is_ = np.clip((-4.30 - Z) / 0.16, 0, 1) * np.clip((Z + 5.75) / 0.5, 0, 1) * np.exp(-np.abs((Y - 0.17) / np.where(Y > 0.17, 0.16, 0.15 + 0.05 * n_ge)) ** 2.4) * dis * (NY > -0.75)
    is_ = is_ * (0.72 + 0.5 * np.clip(n_bu + 0.5 * (n_or - 0.5), 0, 1))
    is_ = np.clip(is_ + 0.20 * np.clip((-4.34 - Z) / 0.3, 0, 1) * np.clip((0.30 - Y) / 0.2, 0, 1) * np.clip((Y + 0.36) / 0.3, 0, 1) * (dis & ~gaga) * np.clip((n_bu - 0.35) / 0.3, 0, 1), 0, 0.93)
    is_ = is_ * (0.38 if ORMAN else 0.62 * np.clip((-4.34 - Z - 0.10 * (n_or - 0.5)) / 0.42, 0, 1) ** 0.6 if US else 1)
    boya(is_.astype(np.float32), lin(0x1F1D1B) * (1 + 0.4 * b2)[:, None])
    boya(ic_h * (Z < 0) * 0.95, lin(0x2C2824) * (1 + 0.5 * b2)[:, None])

    # ---- Boyalar
    SARI, SIYAH, BEYAZ, KIZIL = lin(0xEBB51C), lin(0x232222), lin(0xDCD9D0), lin(0xB82B27)

    def yol_(pts, n=8):
        # Yandan okunan kırık çizgi: çevre boyuna taşınır, ara noktalarıyla
        out = [s6_yan(a_[0] + (b_[0] - a_[0]) * t_ / n, a_[1] + (b_[1] - a_[1]) * t_ / n) for a_, b_ in zip(pts[:-1], pts[1:]) for t_ in range(n)]
        return out + [s6_yan(*pts[-1])]

    def mesafe(a_, pts, pay):
        # Kırık çizgiye uzaklık (köşelerde birleşik)
        pu, pv = [p_[0] for p_ in pts], [p_[1] for p_ in pts]
        j = a_.sec(min(pu) - pay, max(pu) + pay, min(pv) - pay, max(pv) + pay)
        U, V, s = a_.u[j], a_.v[j], a_.s[j]
        en = np.full(len(j), 9.0, np.float32)
        for (u0, v0), (u1, v1) in zip(pts[:-1], pts[1:]):
            tu, tv = u1 - u0, v1 - v0
            t = np.clip(((U - u0) * tu + (V - v0) * tv * s * s) / (tu * tu + (tv * s) ** 2), 0, 1)
            en = np.minimum(en, np.hypot(U - u0 - t * tu, (V - v0 - t * tv) * s))
        return j, en

    def bant_(yuz, pts, gen, renk, mix=0.97, asn=0.45):
        # Boyalı şerit
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, en = mesafe(a_, pts, gen + 0.03)
            i = a_.i[j]
            t_ = orta(en - gen / 2) * mix * (1 - asn * asinm[i])
            bas_i(i, t_, renk * (1 + 0.14 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])
            BOY[i] = np.maximum(BOY[i], t_)

    def kalip(yuz, sk, renk, mix=0.95, asn=0.5, ic=0.0):
        # Boyalı küçük etiket: şekil + solma + altındaki metalin aşınması
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk)
            i = a_.i[j]
            t_ = orta(sd + ic) * mix * (1 - asn * asinm[i])
            bas_i(i, t_, renk * (1 + 0.14 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])
            BOY[i] = np.maximum(BOY[i], t_)

    def dis_kara(a_, pts, kenar, bey, kar):
        # Kara diş: çokgenin tamamı beyaz, kenar payı kadar içi kara
        j, sd, _, _ = a_.sekil(('c', pts))
        i = a_.i[j]
        bey[i], kar[i] = np.maximum(bey[i], orta(sd)), np.maximum(kar[i], orta(sd + kenar))
    sifir = lambda: np.zeros(len(X), np.float32)
    # Ön camın önü ve çevresi kara: alt kenar üstteki dişin sırtında başlar, camın kızağına dek düz gider
    kb_ = s6_ara(Z, ([] if SUS else [(5.05, 0.21), (4.95, 0.285), (4.9, 0.325), (4.8, 0.372)]) + [(4.75, 0.400 if SUS else 0.392), (4.716, 0.403), (4.49, 0.419), (4.27, 0.391), (4.17, 0.371), (4.0, 0.365), (2.93, 0.376)])
    KARA = np.maximum(dis * orta(kb_ - Y) * orta(2.929 - Z) * (Z < (4.72 if SUS else 5.05)), cam * orta(2.945 - Z)).astype(np.float32)
    KARA = KARA * (not US)
    if ORMAN:  # burnun üstü koyu kahve: öne doğru daralır, radoma iner
        kb3 = s6_ara(Z, [(2.9, 0.250), (3.4, 0.246), (4.1, 0.243), (4.45, 0.230), (4.7, 0.200), (4.88, 0.150), (4.96, 0.115), (5.1, 0.11)])
        KARA = np.maximum(dis * orta((np.abs(TH) - kb3) * 1.4 + 0.02 * (n_or - 0.5), 0.007) * orta(2.929 - Z), cam * orta(2.945 - Z)).astype(np.float32)
    boyali(KARA * (1 - 0.16 * asinm), lin(0x3C3935) * (1 + 0.3 * sol3)[:, None] if ORMAN else SIYAH, 0.9)
    # Kara dişler: üçü yanda (alttaki karnın altına döner), tepedeki ince üçgen ön cama uzanır
    d_b, d_k = sifir(), sifir()
    s6_alt = [s6_ust(q_, x_, True) for q_, x_ in ((3.560, 0.476), (3.72, 0.415), (3.8, 0.39), (3.9, 0.355), (4.0, 0.318), (4.1, 0.285), (4.2, 0.258), (4.3, 0.238), (4.4, 0.222), (4.5, 0.20), (4.6, 0.18), (4.716, 0.16))]
    for ad_ in ('CL', 'CR'):
        dis_kara(F[ad_], yol_([(4.716, 0.404), (4.60, 0.413), (4.49, 0.419), (4.38, 0.409), (4.27, 0.392), (4.07, 0.354), (3.90, 0.328), (3.81, 0.3145), (3.73, 0.3015), (3.616, 0.2785)]) + yol_([(3.616, 0.2785), (4.716, 0.0575)], 16)[1:], 0.031, d_b, d_k)
        dis_kara(F[ad_], yol_([(4.716, 0.0805), (3.545, -0.232)], 16) + yol_([(3.545, -0.232), (4.716, -0.3085)], 16)[1:], 0.031, d_b, d_k)
        dis_kara(F[ad_], yol_([(4.716, -0.2995), (4.6, -0.3295), (4.3, -0.4085), (4.0, -0.4955), (3.70, -0.5825), (3.560, -0.6225)], 6) + s6_alt[1:], 0.031, d_b, d_k)
    boyali(SUS * d_b * (1 - 0.4 * asinm), BEYAZ, 0.8)
    boyali(SUS * d_k * (1 - 0.05 * asinm), SIYAH, 0.9)
    # Silah oyuklarının içi boyasız: üst yarısı koyu, ortada açıkça bir kuşak, altı soğuk gri; öne doğru yüzeye karışır
    oy_, os_, oe_ = s6_agiz(Z, A, Y, 0.012)
    oh_ = 0.029 * np.sqrt(os_) * np.clip(1 - os_, 0, 1) ** 0.68 / 0.4475  # lensin orada yarı yüksekliği; kenarından 2-4 mm içerisi hep oyuk
    oy_m = dis * np.maximum(s6_oyuk(Z, A, Y, NX * YAN, NY, oy_), (oy_ > 0) * np.clip(((1 - np.abs(oe_)) * oh_ - 0.0015) / 0.003, 0, 1)) * np.clip((1.005 - os_) / 0.05, 0, 1)
    oy_m = oy_m.astype(np.float32)
    ok_ = renk_(-oe_, [(-1.0, 0x3B3D42), (-0.45, 0x434346), (-0.10, 0x5A5751), (0.22, 0x55524D), (0.55, 0x363A42), (1.0, 0x30343D)])
    ok_ = ok_ * (1 - 0.30 * np.clip(1 - os_ / 0.28, 0, 1))[:, None]
    on2_ = np.clip((os_ - 0.76) / 0.24, 0, 1)[:, None] ** 1.5
    ok_ = ok_ * (1 - on2_) + lin(0x5C5A56) * on2_
    boya(oy_m, ok_ * (1 + 0.16 * (oy_ == 1) + 0.18 * b2 + 0.10 * (n_or - 0.5))[:, None])
    BOY = np.maximum(BOY * (1 - oy_m), oy_m)
    for s_ in (1, -1):
        for yz_ in 'TU':
            bant_(yz_, [(4.70, 0.236 * s_), (4.30, 0.157 * s_), (3.87, 0.075 * s_), (3.75, 0.054 * s_), (3.60, 0.0)], 0.023, BEYAZ, 0.97 * SUS)
    # Sarı burun halkası, ardında ince beyaz çizgi; dudağın içine 7 cm döner, içinde açık metal kenar, sonra karanlık
    aci_ = np.arctan2(Y + 0.115, X)
    ab_ = np.clip(((aci_ + np.pi) / (2 * np.pi) * 72).astype(np.int64), 0, 71)
    on_ = gov & (Z > 4.55)
    ucz = np.full(72, 4.7)
    np.maximum.at(ucz, ab_[on_], Z[on_])
    ucz = np.convolve(np.r_[ucz[-2:], ucz, ucz[:2]], np.ones(5) / 5, 'valid')
    der = np.interp(aci_, (np.arange(72) + 0.5) / 72 * 2 * np.pi - np.pi, ucz) - Z
    boyali(SUS * dis * orta(4.690 - Z) * (1 - 0.35 * asinm), BEYAZ, 0.8)
    boyali(SUS * (dis & (Z > 4.6)) * orta(4.715 - Z) * (1 - 0.3 * asinm), SARI, 0.9)
    icd = ic_h & (Z > 0)
    boya(icd * 1.0, lin(0x2B2926) * (1 + 0.3 * b2)[:, None])
    BOY[icd] = 0.7
    boya(icd * orta(der - 0.088, 0.004) * 1.0, lin(0xB5B2AA) * (1 + 0.2 * b2)[:, None])
    if ORMAN:  # dudağın içi de boyalı; kenarında yer yer metale inen döküntü
        boyali(icd * orta(der - 0.088, 0.004), lin(0x868C8D) * (1 - alt3)[:, None] + lin(0xA1A5A5) * alt3[:, None], 1.0)
        du3 = np.clip((0.6 * g_((17, 17, 17), 87, 3) + 0.4 * g_((60, 60, 60), 88, 2) - 0.565 - 0.9 * np.abs(der - 0.03)) / 0.04, 0, 1) * (icd | dis & (Z > 4.6))
        boya(0.6 * du3, lin(0xB3B0A4)[None])
        BOY = BOY * (1 - 0.35 * du3)
    boyali(SUS * icd * orta(der - 0.072, 0.004), SARI, 0.9)
    # Üst dudakta koyu radom: önden görünüşte yuvarlak köşeli yarım ay, çevresi beyaz
    a_ = Yuz((gov & (Z > 4.55) & (Y > 0.1) & (NZ2 > -0.2)), X, Y)
    j, sd, _, _ = a_.sekil(('c', [(-.137, .227), (-.121, .270), (-.088, .305), (-.046, .325), (0, .332), (.052, .331), (.092, .315), (.124, .277), (.137, .235), (.137, .197), (.118, .178), (.085, .170), (.043, .160), (-.039, .160), (-.098, .166), (-.121, .197)]) if US else ('c', [(-.139, .214), (-.130, .269), (-.105, .315), (-.068, .343), (-.018, .359), (.032, .361), (.073, .355), (.102, .329), (.127, .287), (.139, .241), (.135, .205), (.115, .182), (.081, .175),
                                  (.048, .179), (.015, .177), (-.018, .171), (-.051, .175), (-.085, .177), (-.110, .186), (-.130, .200)]))
    r1_, r2_ = sifir(), sifir()
    r1_[a_.i[j]], r2_[a_.i[j]] = orta(sd - 0.024), orta(sd)
    boyali(SUS * r1_ * (1 - 0.3 * asinm), BEYAZ, 0.8)
    if ORMAN:  # çevresinde ince ek yeri
        r3_ = sifir()
        r3_[a_.i[j]] = orta(np.abs(sd - 0.030) - 0.0015, 0.003)
        boya(0.6 * r3_, lin(0x3A3632)[None])
    if US:  # yayı düzgün, alt kenarı dudakta düz biter; yalnız köşelerinde boya pul pul dökülmüş. Çevresinde perçinli ince çerçeve
        pn_ = [(0.137 * math.cos(t_), 0.235 + 0.099 * math.sin(t_)) for t_ in np.linspace(0, math.pi, 33)]
        pn_ += [(math.copysign(0.137 * abs(math.cos(t_)) ** 0.55, math.cos(t_)), 0.235 - 0.048 * abs(math.sin(t_)) ** 0.55) for t_ in np.linspace(math.pi, 2 * math.pi, 33)[1:-1]]
        j, sd, _, _ = a_.sekil(('c', pn_))
        U_, V_, S_ = a_.u[j], a_.v[j], a_.s[j]
        # Alt kenar dudağın en öndeki köşe çizgisinde biter: doku parçalarının ek yeri de orada, kenar basamaklanmaz
        DUDAK_X, DUDAK_Y = (0, 0.021, 0.0409, 0.0602, 0.0791, 0.0975, 0.1155, 0.1499), (0.2215, 0.2208, 0.2188, 0.2155, 0.2110, 0.2054, 0.1988, 0.1786)
        ko_ = np.clip((np.abs(U_) - 0.05) / 0.04, 0, 1)
        pul = np.clip(g_((70, 18, 18), 17, 3)[a_.i[j]] - 0.53, 0, 0.3) * 0.15 * ko_
        dol = orta(sd, 0.0032) * np.clip((V_ - np.interp(np.abs(U_), DUDAK_X, DUDAK_Y) - pul) / 0.0016 + 0.5, 0, 1)
        r2_, r3_, r4_ = sifir(), sifir(), sifir()
        r2_[a_.i[j]] = dol
        r3_[a_.i[j]] = orta(np.abs(sd - 0.027) - 0.0012, 0.0024)
        # Perçinler: çerçevenin ortasında, eşit aralıkla
        cv_ = np.array([(x_ * 1.095, 0.232 + (y_ - 0.232) * (1.15 if y_ > 0.232 else 1.27)) for x_, y_ in pn_ + pn_[:1]])
        bo_ = np.r_[0, np.cumsum(np.hypot(*np.diff(cv_, axis=0).T))]
        pc_ = np.full(len(j), 9.0, np.float32)
        for q_ in np.arange(0, 26) / 26 * bo_[-1]:
            pc_ = np.minimum(pc_, np.hypot(U_ - np.interp(q_, bo_, cv_[:, 0]), (V_ - np.interp(q_, bo_, cv_[:, 1])) * S_))
        r4_[a_.i[j]] = orta(np.abs(pc_ - 0.0042) - 0.0006, 0.0016)
        boya(0.55 * r3_, lin(0x4A4844)[None])
        boya(0.42 * r4_, lin(0x4A4844)[None])
    boyali(r2_, lin(0x242322) if US else lin(0x231F1D) if ORMAN else lin(0x2B2B2A), 1.4)
    # Arka gövdede kızıl halka: sırt dolgusunun üstünden ve karnın altından geçer, haçın altında kalır
    hz_ = np.where(dik, -2.365, s6_ara(Y, [(0.60, -2.372), (0.55, -2.405), (0.4, -2.398), (0.2, -2.392), (-0.27, -2.372), (-0.66, -2.34), (-0.80, -2.335)]))
    boyali((dis | dik) * orta(np.abs(Z - hz_) - 0.025) * ~HAC * (1 - 0.35 * asinm), KIZIL, 0.9)

    # Dikey kuyruk: hücum kenarı ve kök dolgusu sarı, beyaz kenarın ardında firar kenarına uzanan beş kara diş, uç çıplak metal
    a_ = Yuz(dik, Z, Y)
    s6_kn = [(-5.415, 2.13), (-5.403, 2.114), (-5.083, 1.693), (-4.774, 1.288), (-4.441, 0.847), (-4.152, 0.473)]
    kn_ = lambda y_: float(s6_ara(y_, [(p_[1], p_[0]) for p_ in s6_kn]))
    j, sd, _, _ = a_.sekil(('c', [(-3.655, 0.44), (-3.655, 0.70), (-3.70, 0.90)] + [(s6_kuy(kn_(y_) + 0.45, y_)) for y_ in (1.0, 1.4, 1.8, 2.107)] + s6_dk([(kn_(2.107), 2.107)] + s6_kn[2:5]) + [(-4.152, 0.473), (-4.13, 0.44)]))
    s_k = sifir()
    s_k[a_.i[j]] = orta(sd)
    boyali(SUS * s_k * (1 - 0.35 * asinm), SARI, 0.9)
    boyali(SUS * gov * ~ic_h * orta(A - 0.157) * orta(Z + 3.655) * orta(-4.152 - Z) * orta(0.40 - Y) * (NY > 0.1) * (1 - 0.35 * asinm), SARI, 0.9)
    d_b, d_k = sifir(), sifir()
    s6_ty, s6_tu = (2.107, 1.783, 1.452, 1.125, 0.79, 0.473), ((-6.04, 2.10), (-5.905, 1.774), (-5.77, 1.45), (-5.61, 1.11), (-5.45, 0.77))
    for n_, (uz_, uy_) in enumerate(s6_tu):
        dis_kara(a_, s6_dk([(kn_(s6_ty[n_]) + 0.018, s6_ty[n_] + 0.004), (uz_ - 0.02, uy_), (kn_(s6_ty[n_ + 1]) + 0.018, s6_ty[n_ + 1])]), 0.023, d_b, d_k)
    boyali(SUS * d_b * (1 - 0.4 * asinm), BEYAZ, 0.8)
    boyali(SUS * d_k * (1 - 0.16 * asinm), SIYAH, 0.9)

    if US:
        # Uçta hücum kenarının kara şeridi, kuyrukta servis yazısı, sağ kanadın üstünde ve sol kanadın altında "USAF", yakıt ağızları
        YAZ = lin(0x272624)
        a_ = Yuz(dik, Z, Y)
        j, en_ = mesafe(a_, s6_dk([(-5.361, 2.243), (-5.50, 2.38), (-5.638, 2.511)]), 0.07)
        s_k = sifir()
        s_k[a_.i[j]] = orta(en_ - 0.021)
        boyali(s_k * (1 - 0.3 * asinm), SIYAH, 0.9)
        for ad_, z0_, z1_, y_ in (('DR', -5.205, -4.305, 1.0075), ('DL', -5.217, -4.319, 1.0165)):
            p0_, p1_ = s6_kuy(z0_, y_), s6_kuy(z1_, y_)
            yazi_(ad_, 'f86_servis', (p0_[0] + p1_[0]) / 2 + 0.02, p0_[1], 0.112, YAZ, 0.95, (p1_[0] - p0_[0]) * 0.89, 1.3, 0.12, True)
        for yz_, s_ in (('WU', -1), ('WL', 1)):
            yazi_d(yz_, 'f86_usaf', 3.038 * s_, -0.854, 2.24, 0.658, YAZ, 0.96, -28.0, 0.12, True)
    if ORMAN:
        # Dikey kuyrukta bayrak ve mavi haçlı, sarı yıldırımlı kalkan
        for y0_, y1_, c_3 in ((1.68, 1.782, 0x1F1F1F), (1.57, 1.68, 0xC4211F), (1.46, 1.57, 0xE6C21C)):
            kalip('D', ('c', s6_dk([(-5.495, y0_), (-5.495, y1_), (-5.25, y1_), (-5.01, y1_), (-5.01, y0_), (-5.25, y0_)])), lin(c_3), 0.97, 0.35)
        for ad_, z0_, yn3 in (('DL', -4.780, -1), ('DR', -5.003, 1)):  # kalkanın solundaki kenar ve sağa doğru z yönü
            k3 = lambda l_: ('c', s6_dk([(z0_ + yn3 * u_ * 0.00568, 1.345 - v_ * 0.00584) for u_, v_ in l_]))
            kalip(ad_, k3([(0, 1), (44, 0), (45, 23), (46, 44), (26, 68), (21, 68), (0, 47), (0, 24)]), lin(0xCFC8CB), 0.97, 0.3)
            for l_ in ([(4, 6), (12.5, 6), (12.5, 12), (4, 12)], [(4.5, 17), (12.5, 17), (12.5, 22.5), (4.5, 22.5)], [(4, 29), (41, 28.5), (41, 39), (4, 39)], [(16.5, 6), (30, 6), (30, 59), (25.5, 63), (21, 63), (16.5, 58)],
                       [(34, 5), (41, 5), (41, 22), (34, 22)], [(3.5, 43.5), (12.5, 43.5), (12.5, 53.5)], [(34, 42.5), (43, 42.5), (34, 52.5)]):
                kalip(ad_, k3(l_), lin(0x2A41A8), 0.97, 0.25)
            kalip(ad_, k3([(20.5, 13), (25.5, 13), (25.5, 30), (35, 30), (25.5, 36.5), (25.5, 44), (20.5, 44), (20.5, 37.5), (11.5, 37.5), (20.5, 31)]), lin(0xE3D02A), 0.97, 0.2)
    if US or ORMAN:
        bant_('CL', yol_([(-4.59, -0.355), (-4.71, -0.455)]), 0.05, KIZIL, 0.9, 0.3)
        for ad_, z_, y_ in (('YR', 1.451, -0.064), ('YL', -1.010, 0.112)):
            a_ = F[ad_]
            j, sd, al_, _ = a_.sekil(('d', z_, y_, 0.079))
            i = a_.i[j]
            t_ = orta(np.abs(sd) - 0.0085) * 0.92 * (1 - 0.4 * asinm[i]) * np.where(np.abs(np.mod(al_ / 0.079 + 0.785, 1.5708) - 0.785) < 0.09, 0, 1)
            bas_i(i, t_, lin(0x8E2F2B)[None])
            BOY[i] = np.maximum(BOY[i], t_)
            yazi_(ad_, 'f86_yakit', z_, y_ + 0.020, 0.024, lin(0x9A3A34), 0.85, 0.058, 0.0, 0.1)
            yazi_(ad_, 'f86_agiz', z_, y_ - 0.018, 0.024, lin(0x9A3A34), 0.85, 0.078, 0.0, 0.1)
            for r_ in range(4):
                satir(ad_, z_ + 0.075 - 0.02 * (r_ % 2), z_ - 0.07 + 0.015 * r_, y_ - 0.115 - 0.024 * r_, 0.013, lin(0x45423C), 200 + r_, 0.75)
        # Arka gövdenin altında ikişer soğutma yarığı
        for pts_ in ([(-4.249, -0.304), (-4.225, -0.38), (-4.165, -0.47)], [(-4.054, -0.308), (-4.022, -0.41)], [(-2.700, -0.445), (-2.675, -0.54), (-2.630, -0.64)], [(-2.569, -0.446), (-2.545, -0.54), (-2.505, -0.64)]):
            bant_('C', yol_(pts_), 0.036, lin(0x201F1E), 0.96, 0.1)

    # ---- Kanat üstü: kara yürüme çizgisi, flapta kızıl çizgi, yakıt ağzının çevresinde kızıl halka; basılan yer hafif kirli
    s6_yur = [(1.83, 1.382), (1.80, 1.38), (1.20, 1.345), (1.11, 1.47), (-0.25, 1.47), (-0.245, 1.28), (-0.55, 1.28), (-0.335, 0.80)]
    bant_('WU', s6_yur, 0.028, SIYAH, 0.95, 0.6)
    bant_('WU', [(-0.70, 1.445), (float(s6_te(1.434)) + 0.018, 1.434), (float(s6_te(0.80)) + 0.018, 0.80)], 0.024, KIZIL, 0.95)
    for ad_ in ('WU',):
        a_ = F[ad_]
        j, sd, al_, _ = a_.sekil(('d', -0.165, 2.367, 0.10))
        i = a_.i[j]
        t_ = orta(np.abs(sd) - 0.009) * 0.93 * (1 - 0.4 * asinm[i]) * np.where(np.abs(np.mod(al_ / 0.10 + 0.785, 1.5708) - 0.785) < 0.10, 0, 1)
        bas_i(i, t_, KIZIL[None])
        BOY[i] = np.maximum(BOY[i], t_)

    # ---- İşaretler: koltuk uyarısı üçgeni, sarı kurtarma oku, turuncu ve ten rengi etiketler, ön camın yanında beyaz yazı, egzoz levhası
    KOYU, KIRY, SARIO = lin(0x2A2926), lin(0xA8332C), lin(0xD8C23A)
    SADE = US or ORMAN
    if SADE:
        # Koltuk uyarısı üçgen değil, eşiğin altında birkaç satır (Orman'da koyu yazılar yeşilin üstünde seçilmez, yalnız kırmızılar)
        satir('YL', 2.16, 1.94, 0.530, 0.014, KIRY, 150, 0.85)
        for r_ in range(4):
            satir('YL', 2.20 - 0.02 * (r_ % 2), 1.80 + 0.05 * r_, 0.505 - 0.024 * r_, 0.014, KOYU, 151 + r_, 0.75)
            satir('YR', 1.80 + 0.01 * r_, 2.17 - 0.06 * (r_ % 2), 0.505 - 0.024 * r_, 0.014, KOYU, 161 + r_, 0.75)
    else:
        kalip('Y', ('c', [(2.605, 0.497), (2.419, 0.497), (2.508, 0.348)]), BEYAZ, 0.97, 0.3)
        kalip('Y', ('c', [(2.605, 0.497), (2.419, 0.497), (2.508, 0.348)]), lin(0xC3272B), 0.97, 0.3, 0.0125)
        yazi_('Y', 'cl13_firlat', 2.512, 0.470, 0.021, BEYAZ, 0.9, 0.115, 0.0, 0.1)
        yazi_('Y', 'cl13_koltuk', 2.511, 0.440, 0.021, BEYAZ, 0.9, 0.06, 0.0, 0.1)
    for ad_, z0_, y0_, z1_, y1_ in () if SADE else (('YL', 1.055, 0.463, 1.318, 0.524), ('YR', 1.08, 0.457, 1.343, 0.531)):
        L_ = math.hypot(z1_ - z0_, y1_ - y0_)
        tz_, ty_ = (z1_ - z0_) / L_, (y1_ - y0_) / L_
        p_ = lambda s_, t_: (z0_ + s_ * tz_ - t_ * ty_, y0_ + s_ * ty_ + t_ * tz_)
        kalip(ad_, ('c', [p_(0, -0.018), p_(L_ - 0.07, -0.018), p_(L_ - 0.07, -0.034), p_(L_, 0), p_(L_ - 0.07, 0.034), p_(L_ - 0.07, 0.018), p_(0, 0.018), p_(0.015, 0)]), SARIO)
        yazi_(ad_, 'f8u_rescue', *p_(L_ / 2 - 0.03, 0), 0.022, KOYU, 0.85, 0.15, math.degrees(math.atan2(y1_ - y0_, z1_ - z0_)), 0.2)
    for ad_, z_ in (('YL', 1.398), ('YR', 1.42)):
        a_ = F[ad_]
        j = a_.sec(z_ - 0.09, z_ + 0.09, 0.46, 0.61)
        q_ = (np.hypot((a_.u[j] - z_) / 0.058, (a_.v[j] - 0.534) * a_.s[j] / 0.036) - 1) * 0.036
        t_ = orta(q_) * 0.95 * (1 - 0.4 * asinm[a_.i[j]])
        bas(a_, j, t_, SARIO if SADE else lin(0xD9A878))
        BOY[a_.i[j]] = np.maximum(BOY[a_.i[j]], t_)
        if SADE:  # iki koyu ok
            for s_ in (1, -1):
                bant_(ad_, [(z_ + 0.012 * s_, 0.530), (z_ + 0.034 * s_, 0.522)], 0.012, KOYU, 0.8, 0.1)
            continue
        satir(ad_, z_ + 0.035, z_ - 0.035, 0.541, 0.010, KIRY, 4)
        satir(ad_, z_ + 0.028, z_ - 0.028, 0.526, 0.010, KIRY, 5)
    for yz_ in 'YK':
        bant_(yz_, [(2.075, 0.640), (1.935, 0.645)], 0.030, SARIO if SADE else lin(0xD98F66))
        satir(yz_, 2.06, 1.95, 0.642, 0.012, KOYU if SADE else KIRY, 3)
        for r_, (y0_, h_3) in enumerate(((0.532, 0.019), (0.499, 0.019), (0.440, 0.014), (0.414, 0.014))[:4 if US else 0 if ORMAN else 2]):
            satir(yz_, 3.377 - 0.03 * r_, 2.945 + 0.05 * r_, y0_, h_3, lin(0x57544D) if US else BEYAZ, 60 + r_, 0.8 if US else 0.9)
        if not SADE:
            satir(yz_, 3.375, 3.35, 0.575, 0.012, BEYAZ, 71, 0.9)
        if ORMAN:
            satir(yz_, 3.46, 3.30, 0.430, 0.013, KIRY, 72, 0.9)
        # Kesik çerçeveli metin
        cerceve(yz_, ('k', 1.573, 1.818, 0.611, 0.711, 0.006), 0.006, KOYU, 0.45)
        for r_ in range(3):
            satir(yz_, 1.80, 1.60 + 0.03 * (r_ % 2), 0.690 - 0.024 * r_, 0.012, KOYU, 20 + r_, 0.75)
    for ad_, z0_, z1_ in (('YL', -4.979, -4.834), ('YR', -5.025, -4.885)):
        kalip(ad_, ('k', z0_, z1_, -0.165, -0.10, 0.006), lin(0xB9B7AF), 0.92, 0.3)
        yazi_(ad_, 'a4_dikkat', (z0_ + z1_) / 2, -0.119, 0.017, KOYU, 0.85, None, 0.0, 0.1)
        yazi_(ad_, 'a4_jet', (z0_ + z1_) / 2, -0.146, 0.017, KOYU, 0.85, None, 0.0, 0.1)
    # Camın kızağı: kara yuva, ardında açık metal kenar
    bant_('Y', [(2.863, 0.513), (2.829, -0.119)], 0.021, lin(0x1B1A19), 0.96, 0.1)
    bant_('Y', [(2.842, 0.513), (2.808, -0.119)], 0.010, lin(0xCFCDC6), 0.55, 0.1)
    # Küçük koyu yerler: mandal yuvaları, panjur, karın yarığı, sırttaki kepçe, kuyruktaki koyu düğme, top kapağının altındaki kulp
    for sk_ in (('k', 2.489, 2.505, 0.165, 0.31, 0.004), ('k', 2.717, 2.733, -0.125, 0.022, 0.004)):
        kalip('Y', sk_, lin(0x55524C), 0.55, 0.2)
    kalip('Y', ('k', 2.84, 3.016, -0.226, -0.214, 0.004), lin(0x33312D), 0.8, 0.2)
    kalip('Y', ('k', 2.395, 2.53, -0.63, -0.609, 0.006), lin(0x33312D), 0.75, 0.2)
    kalip('YL', ('k', -0.300, -0.272, 0.122, 0.234, 0.003), lin(0x2A3038), 0.92, 0.1)
    kalip('YL', ('k', -0.345, -0.310, 0.122, 0.234, 0.003), lin(0x3A4048), 0.85, 0.1)
    kalip('YL', ('k', -0.394, -0.355, 0.200, 0.234, 0.003), lin(0x34393F), 0.85, 0.1)
    kalip('YR', ('k', -0.357, -0.273, 0.143, 0.212, 0.003), lin(0x2C3440), 0.92, 0.1)
    kalip('T', ('k', -1.500, -1.450, -0.078, 0.078, 0.006), lin(0x1E1D1B), 0.95, 0.1)
    kalip('D', ('d', *s6_kuy(-5.418, 0.964), 0.016), lin(0x3A3835), 0.8, 0.2)
    nok2 = [(3.92, -0.487), (3.86, -0.49), (2.487, 0.095)]
    for z_, y_ in nok2:
        kalip('Y', ('d', z_, y_, 0.0085), lin(0x24221F), 0.9, 0.1)

    # ---- Bakım yazıları: okunmayacak kadar küçük, koyu gri, yer yer kırmızı
    ky3 = lin(0x45423C)
    for ad_, z0_, z1_, y0_, sat_, c_3, h_3 in (
            ('Y', 3.345, 3.235, 0.215, 1, ky3, 0.013), ('Y', 3.34, 3.24, 0.19, 1, ky3, 0.013), ('Y', 3.305, 3.2, -0.355, 3, ky3, 0.012), ('Y', 3.95, 3.80, -0.435, 2, ky3, 0.012), ('YR', 3.83, 3.68, -0.45, 4, ky3, 0.012),
            ('YR', 3.03, 2.87, -0.53, 3, ky3, 0.012), ('YR', 2.75, 2.62, -0.49, 5, ky3, 0.012), ('YL', 2.80, 2.63, 0.428, 2, ky3, 0.012), ('Y', 2.13, 1.96, 0.515, 1, KIRY, 0.013), ('Y', 2.226, 1.782, 0.492, 3, ky3, 0.012),
            ('YL', 2.65, 2.54, 0.223, 1, ky3, 0.012), ('Y', 2.58, 2.34, -0.13, 3, ky3, 0.013), ('YL', 2.71, 2.57, -0.515, 4, ky3, 0.013), ('YL', 3.0, 2.86, -0.53, 3, ky3, 0.012), ('Y', 2.96, 2.86, -0.18, 2, ky3, 0.011),
            ('YL', 1.66, 1.50, 0.35, 2, ky3, 0.011), ('YL', 1.25, 1.11, 0.405, 4, ky3, 0.012), ('YR', 0.84, 0.58, 0.375, 4, ky3, 0.012), ('YL', -0.27, -0.40, 0.075, 1, KOYU, 0.018), ('YL', -0.12, -0.24, 0.40, 2, ky3, 0.011),
            ('YL', -0.47, -0.58, 0.385, 5, ky3, 0.011), ('YL', -1.158, -1.40, 0.074, 3, ky3, 0.013), ('YR', -0.86, -0.98, 0.0, 1, ky3, 0.012), ('YR', -0.46, -0.63, -0.06, 2, ky3, 0.011), ('YL', -1.31, -1.43, 0.33, 4, ky3, 0.011),
            ('YR', -1.225, -1.34, 0.345, 4, ky3, 0.011), ('Y', -3.37, -3.58, 0.155, 1, ky3, 0.013), ('Y', -3.60, -3.90, 0.016, 1, ky3, 0.011), ('Y', -2.76, -2.95, 0.16, 3, ky3, 0.011), ('Y', 3.22, 3.08, 0.45, 2, lin(0x8E8B84), 0.012),
            ('Y', 1.52, 1.40, -0.54, 2, ky3, 0.012), ('Y', 0.70, 0.52, -0.55, 3, ky3, 0.012)):
        for r_ in range(sat_):
            ks2 = 0.75 + 0.25 * math.sin(r_ * 2.3 + z0_ * 5)
            satir(ad_, z0_, z0_ + (z1_ - z0_) * ks2, y0_ - 1.9 * h_3 * r_, h_3, c_3, int(abs(z0_) * 31) + r_, 0.72)
    # Kanatta: birkaç satır (veter boyunca okunur) ve oval etiket
    for x0_, z0_, z1_, c_3 in ((1.345, 0.35, 0.25, ky3), (2.26, -0.28, -0.36, ky3), (2.55, -1.33, -1.39, ky3), (4.11, -2.0, -2.1, ky3), (5.26, -1.9, -2.0, ky3), (1.93, 1.14, 1.0, ky3), (3.03, 0.27, 0.11, ky3), (1.90, 0.70, 0.62, ky3)):
        for r_ in range(2):
            satir('WU', z0_, z1_, x0_ + 0.026 * r_, 0.013, c_3, 90 + r_ + int(x0_ * 9), 0.6)
    for yz_, z0_, z1_, y0_, sat_ in (('F', -2.95, -3.2, -0.30, 3), ('O', -0.165, -0.285, -1.365, 2), ('B', 0.24, -0.1, 0.30, 3), ('B', 3.3, 3.0, 0.1, 3)):
        for r_ in range(sat_):
            satir(yz_, z0_, z1_ + 0.04 * (r_ % 2), y0_ - 0.027 * r_, 0.013, ky3, 120 + r_, 0.6)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
    boyl = np.clip(BOY, 0, 1)
    metal = 1 - boyl
    koyu_b = np.clip(boyl * (K.sum(-1) < 0.30), 0, 1)
    ky_ = 0.22 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, 0.62, np.where(dik, 0.62, np.where(kanU, 0.42, np.where(yat, 0.42, 0.55)))).astype(np.float32)
    boya(np.clip(cek * np.where(dik, 0.12, np.where(gvd, 0.08, np.where(yat, 0.08, 0.05))) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b), KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.10 + 0.26 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.7)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.14 + 0.20 * lek) * (1 - koyu_b) * kir_g, KAH * 1.5)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.36 * ky_ + 0.07) * (0.72 + 0.55 * n_or), 0, 0.6) * np.where(koyu_b > 0.5, np.where(dik, 0.2, 0.5), 1) * np.where(kanU | yat, 0.8, 1), KAH * np.where(gvd, 0.9, 1.2)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    acikb = yat | kan  # kanatta ve kuyrukta perçin başları açık renk, çukurları koyu
    boya(nk_ * np.clip(np.where(gvd, 0.34, np.where(dik, 0.36, 0.14)) * (0.55 + 0.8 * n_or), 0, 0.9) * np.clip(1 - koyu_b - ISR, 0, 1), KAH * 0.95)
    boya(nk_ * acikb * metal * np.where(yat, 0.80, 0.30) * np.clip((n_or - 0.30) / 0.2, 0, 1), lin(0xE4E3DE)[None])
    boya(nk_ * np.where(dik | (dis & (Z > 3.5)), 0.07, 0.34) * (0.3 if ORMAN else 1) * koyu_b * (1 - oy_m) * (0.4 + np.clip((n_or - 0.34) / 0.2, 0, 1)), lin(0xBDBBB2)[None])
    boya(nk_ * dum * metal * 0.75 * np.clip((n_or - 0.26) / 0.2, 0, 1), lin(0xB9B5A8)[None])
    # Kokpit eşiğindeki sık perçinler açık başlı
    esk_ = (dis | cam) & (Z > 0.5) & (Z < 2.93) & (Y > 0.50)
    boya(nk_ * esk_ * 0.55, lin(0xE6E4DE)[None])
    K *= (1 + 0.10 * np.clip(ken, 0, 1) * metal * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, kapakların altından incelen izler, karında yağ
    sm_ = np.zeros(len(X), np.float32)
    for c_z, gu_ in zip(s6_cz, (0.9, 0.9, 0.7, 0.7, 0.8, 1.0, 0.8, 0.7, 0.8)):
        zc_ = s6_ara(Y, [(p_[1], p_[0]) for p_ in c_z])
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - zc_ + 0.014) / 0.055) ** 1.5))
    sm_ = 0.7 * sm_ * np.where(NY > 0.3, 0.35, 1) * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    boya(0.24 * sm_ * dis * (1 - 0.6 * boyl), lin(0x575450)[None])
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = 0.62 * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * dis * np.clip(1 - np.abs(NY) * 0.6, 0, 1) * (1 - 0.7 * boyl)
    K = K * (1 - (0.055 * dus)[:, None] * np.array([0.95, 1.0, 1.08], np.float32))
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.37, 2.0, 2.8, 0.34), (0.16, 0.95, 1.4, 0.34), (0.08, -0.40, -0.08, 0.34), (-0.13, 2.83, 3.03, 0.26), (-0.22, 1.68, 2.78, 0.26), (0.05, -3.56, -3.35, 0.3), (0.26, -3.3, -1.5, 0.30), (-0.03, 3.66, 4.3, 0.4), (0.18, -1.44, -1.21, 0.3)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(0.18 * sz_ * ak_ * dis * (np.abs(NX) > 0.25) * (1 - 0.7 * boyl) * ~HAC, lin(0x5E5A53)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((0.33, 0.05, 0.5), (0.17, 0.05, 0.5), (-0.55, 0.05, 0.35), (-1.03, 0.05, 0.6), (-1.6, 0.04, 0.4), (-2.12, 0.05, 0.4), (-2.66, 0.05, 0.6), (-3.35, 0.05, 0.6)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = 0.22 * bant * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1)) * (1 - 0.8 * boyl)
    K = K * (1 - (0.30 * bant)[:, None] * np.array([0.96, 1.0, 1.06], np.float32))
    # Karın: silme bulutları, yağ ve hidrolik izleri (takım yuvalarının ardında), hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = dis * np.clip((s6_ara(Z, [(9, -0.42), (3, -0.44), (-1, -0.46), (-3, -0.36), (-5.5, -0.22)]) - Y) / 0.28, 0, 1)
    boya(altm * (0.08 + 0.26 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyl), lin(0x5B5751)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((3.6, 0.25, 1.2, 0.35), (2.76, 0.25, 1.3, 0.45), (-0.44, 0.55, 1.6, 0.50), (-3.35, 0.40, 1.4, 0.40)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3A3026)[None])
    # Oyukların ön ucunda yumuşak barut isi (fotoğrafta ortadakinin altında, alttakinin üstünde), ardında çok soluk iz
    for zt_, yt_, rz_, ry_, gu_ in ((4.165, 0.090, 0.07, 0.024, 0.40), (4.19, 0.004, 0.06, 0.022, 0.40), (3.90, -0.078, 0.09, 0.02, 0.16), (3.97, 0.098, 0.08, 0.018, 0.14)):
        boya(np.clip(gu_ * np.exp(-((Z - zt_) / rz_) ** 2 - ((Y - yt_) / ry_) ** 2) * (0.5 + 1.0 * n_or), 0, 0.6) * dis * (np.abs(NX) > 0.2) * (1 - boyl) * (1 - oy_m), lin(0x4C4740)[None])
    if US:  # görsellerde top ağızlarının çevresi isli: öne doğru koyulaşan, geriye silinen yumuşak bulut
        ic3 = np.exp(-(np.abs(Z - 4.08) / np.where(Z > 4.08, 0.30, 0.52)) ** 2.2 - (np.abs(Y - 0.11) / 0.27) ** 2.4) * (0.45 + 0.9 * np.clip((0.6 * n_bu + 0.4 * n_or - 0.3) / 0.35, 0, 1))
        boya(np.clip(0.34 * ic3, 0, 0.45) * dis * (np.abs(NX) > 0.2) * (1 - oy_m), lin(0x4B4740)[None])
        KIR1U = np.clip(1.2 * ic3 * dis, 0, 1)
    for zt_, yt_ in ((4.08, 0.262), (4.19, 0.127), (4.155, -0.041)):
        ge = zt_ + 0.10 - Z
        q = np.clip(1.25 - np.abs(Y - yt_ - 0.012) / (0.026 + 0.045 * np.clip(ge, 0, 0.8)), 0, 1) * np.clip((ge + 0.10) / 0.12, 0, 1) * np.clip(1 - ge / 0.75, 0, 1) * dis * (np.abs(NX) > 0.2)
        boya(np.clip(q * 0.22 * (0.45 + 1.1 * (fbm(Y * 24 + 3, Z * 1.6 + 4, YAN * 3 + 1, 3).astype(np.float32) - 0.25)), 0, 0.3) * (1 - 0.7 * boyl) * (1 - oy_m), lin(0x34302A)[None])
    # Kanat: menteşe ve kiriş çizgilerinin yanında gri kir, uçuş yönünde ince izler; kökte basılan yer
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (np.where(kanA, 0.02, 0.035) * iz3 * (kan | yat))[:, None] * np.array([0.92, 1.0, 1.12], np.float32))
    ka_ = Z - (0.32 - 0.604 * (A - 0.87))
    bk_ = np.clip((g_((1.9, 1.9, 1.5), 47, 4) - 0.47) / 0.2, 0, 1) * np.where(kan, 0.35 + 0.65 * np.clip((s6_te(A) + 0.95 - Z) / 0.35, 0, 1), 0.7)
    boya((kanU | yat & ust) * bk_ * 0.17 * (1 - 0.8 * boyl), lin(0x66696D)[None])
    boya(kanU * np.clip(0.24 * np.exp(-(np.abs(ka_ + 0.015) / 0.04) ** 1.3) * (0.25 + 1.2 * np.clip((0.6 * n_or + 0.4 * n_in - 0.3) / 0.35, 0, 1)), 0, 0.5), lin(0x6F6B62)[None])
    boya(kanU * 0.26 * (A < 1.46) * (Z < 1.1) * (Z > -0.3) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.44) / 0.2, 0, 1) * (1 - boyl), lin(0x6F7172)[None])
    boya(kanA * np.clip((s3 - 0.45) / 0.2, 0, 1) * np.clip((n_bu - 0.45) / 0.2, 0, 1) * 0.07, lin(0x716F6A)[None])
    boya(kanA * 0.30 * np.exp(-((A - 1.1) / 0.42) ** 2) * np.clip((-0.13 - Z) / 0.05, 0, 1) * np.clip(1 - (-0.13 - Z) / 0.9, 0, 1) * yg_, lin(0x4A4034)[None])
    # Dikey kuyruk: yatık kir izleri, dibinde koyuluk
    kd2 = dik * np.clip((fbm((Z + 0.9 * Y) * 9, Y * 1.1, YAN * 3 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.07 * kd2)[:, None] * np.array([0.92, 1.0, 1.12], np.float32))
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.13 * cx_)[:, None]
    # Dökülme: boyalı yerin kenarında ve perçinlerde altındaki metal görünür
    hx_ = g_((30, 30, 30), 5)
    if ORMAN:  # küçük pullar: çizgilerin çevresinde seyrek, bazı kapak köşelerinde öbek
        hx_ = 0.55 * hx_ + 0.45 * g_((95, 95, 95), 6, 2) + 0.16 * (g_((2.6, 2.6, 2.6), 89, 2) - 0.5)
        # Ek yerleri baştan başa değil, birkaç yerde dökülür: boydan boya kesik çizgi uzaktan boyayı 'giydirilmiş' gösteriyordu
        obek = np.clip((g_((1.9, 1.9, 1.9), 131, 2) - 0.54) / 0.08, 0, 1)
    dok = boyl * (1 - oy_m) * (hx_ > (0.79 if ORMAN else 0.86) + 0.15 * (koyu_b > 0.4) - (0.05 * obek - 0.03 * (1 - obek) if ORMAN else 0.07) * np.clip(cv * 1.4, 0, 1) - 0.05 * np.clip(ken, 0, 1)) * ~icd
    boya(dok * (0.44 if ORMAN else 0.8), lin(0x9C9B94 if ORMAN else 0xA9A8A4) * (1 + 0.2 * b2)[:, None])
    BOY = BOY * (1 - dok * (0.6 if ORMAN else 1))

    # Parça aralarının iç yüzleri (kanat-flap, kanat-yarık, dikey kuyruk-dümen): koyuca donuk metal; kapkara olunca uzaktan kesik çizgi oluyor
    ARALIK = ((kan & ((np.isin(PI2, (2, 6)) & (NZ2 > 0.3)) | ((PI2 == 1) & (NZ2 < -0.5) & (Z > s6_te(A) + 0.12)) | (slat & (NZ2 < -0.3)) | ((np.abs(NX) > 0.6) & (A < 5.35))))
              | (dik & (((PI2 == 4) & (NZ2 > 0.3)) | ((PI2 == 1) & (NZ2 < -0.5) & (BOY < 0.3)))))
    K = K * np.where(ARALIK, 0.72, 1)[:, None]

    BOY = np.where(kapa, np.maximum(BOY, 0.6), BOY)
    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar)
    PAY1 = np.clip(BOY, 0, 1)
    PAY1 = np.maximum(PAY1, np.clip(0.55 * sm_ * dis + 0.5 * bant + 0.4 * altm * yg_, 0, 0.55))  # kir metalin parlamasını örter
    PAY1 = np.maximum(PAY1, np.clip(1.1 * is_, 0, 0.85))
    PAY1 = np.where(ic_h & (Z < 0), 0.62, PAY1)
    # Bu harita oyuna yarı boyda gider: boyanın kenarı bir piksel metale taşmazsa beyaz boya metal sayılır, çevresinde parlak çizgi olur
    ken_ = np.zeros(TEX * TEX, np.float32)
    ken_[ci2] = np.clip(BOY, 0, 1)
    ken_ = ken_.reshape(TEX, TEX)
    PAY1 = np.maximum(PAY1, np.max([np.roll(ken_, s_, e_) for s_ in (-1, 1) for e_ in (0, 1)], 0).reshape(-1)[ci2])
    KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.8 * is_ + 0.5 * np.clip(halo * 2.2, 0, 1) * lek, 0, 1)

    if US:
        KIR1 = np.maximum(KIR1, 0.7 * KIR1U)

    # ---- Çıktı: adaların kenarı komşu boş piksellere taşar (açık metal bantların UV dikişinde koyu çizgi çıkmasın)
    def tasir(a_, bos):
        t_ = np.zeros((TEX * TEX,) + a_.shape[1:], np.float32)
        t_[ci2] = a_
        t_ = t_.reshape((TEX, TEX) + a_.shape[1:])
        dolu = cov0.copy()
        for _ in range(4):
            say = np.zeros((TEX, TEX), np.float32)
            top = np.zeros_like(t_)
            for e_, y_ in ((0, 1), (0, -1), (1, 1), (1, -1)):
                r_ = np.roll(dolu, y_, e_)
                say += r_
                top += np.roll(t_, y_, e_) * (r_[..., None] if t_.ndim == 3 else r_)
            yeni = ~dolu & (say > 0)
            t_[yeni] = top[yeni] / (say[yeni][:, None] if t_.ndim == 3 else say[yeni])
            dolu |= yeni
        t_[~dolu] = bos
        return t_

    cov0 = cov2.copy()
    col = tasir(np.clip(K, 0, 1), lin(0xB5B3AD))
    cov2[...] = True
    # ---- Parlaklık: levhadan levhaya ve bulut bulut değişir; gövde satenden biraz parlak, kanat ve kuyruk donuk, kirli yer mat, boya yarı parlak
    g1 = 0.70 + 0.14 * (hr_ - 0.5) + 0.20 * b1 + 0.14 * b2 + 0.03 * cz - 0.08 * bul_
    g1 = np.where(kan | yat, 0.62 + 0.16 * gen_ + 0.10 * yas + 0.08 * b2, g1)
    g1 = np.where(dik, np.where(dum, (0.52 if SUS else 0.62) + 0.12 * b1 + 0.08 * b2, (0.61 if SUS else 0.66) + 0.17 * b1 + 0.11 * b2) * (1 - ucu) + (0.68 + 0.16 * b1 + 0.10 * b2) * ucu, g1)
    g1 = np.where(kapa, 0.44 + 0.08 * b1, g1)
    g1 = np.where(ark > 0.5, 0.56 + 0.14 * b1 + 0.14 * ince, g1)
    g1 = g1 * (1 - 0.42 * KIR1)
    bp_ = 0.46 + 0.16 * b1 + 0.12 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    if ORMAN:  # yarı parlak örtme: görsellerde gövdenin üstünde ışık çizgisi belirgin
        bp_ = bp_ + 0.12 * np.clip(boyl, 0, 1) * (dis | dik | cam) + 0.05 * (kan | yat)
    bp_ = np.where(koyu_b > 0.5, 0.36 + 0.12 * (n_or - 0.5) + 0.1 * b1, bp_)
    bp_ = np.where(oy_m > 0.5, 0.40 + 0.10 * b2, bp_)
    b0_ = np.clip(BOY, 0, 1)
    g1 = g1 * (1 - b0_) + bp_ * (1 - 0.3 * KIR1) * b0_
    g1 = np.where(ARALIK, 0.6 * g1, g1)
    g1 = np.where(ic_h & (Z < 0), 0.12, np.where(icd & (der > 0.088), 0.15, g1))
    g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
    S6_PARLAK, S6_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
    print('PARLAKLIK ortanca gövde', round(float(np.median(g1[dis])), 3), 'kanat', round(float(np.median(g1[kan])), 3), 'hepsi', round(float(np.median(g1)), 3), 'metal rengi', np.round(np.median(K[dis & (BOY < 0.1)], 0), 3))

if ADIM == 'parlaklik':
    spec, PAINT2 = S6_PARLAK, S6_BOYA

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    # Bacak kapağı açık pişer: kapalıyken kanat altıyla bir olan yerde gölge tutulmaz
    kp2 = np.zeros((TEX * TEX,), np.float32)
    kp2[ci2] = np.maximum(kanA * np.clip((np.abs(X) - 1.15) / 0.12, 0, 1) * np.clip((1.85 - np.abs(X)) / 0.12, 0, 1) * np.clip((0.12 - Z) / 0.12, 0, 1) * np.clip((Z + 0.70) / 0.12, 0, 1), kapa * 1.0)
    a_ = np.maximum(a_, 0.94 * kp2.reshape(TEX, TEX))
    ara_ = np.zeros((TEX * TEX,), np.float32)
    ara_[ci2] = (ARALIK)
    a_ = np.maximum(a_, 0.36 * ara_.reshape(TEX, TEX))
    dolu = cov0 & (a_ > 0.14)
    giz_ = cov0 & ~dolu
    t_ = np.where(dolu, a_, 0).astype(np.float32)
    for _ in range(10):
        say, top = np.zeros((TEX, TEX), np.float32), np.zeros((TEX, TEX), np.float32)
        for e_, y_ in ((0, 1), (0, -1), (1, 1), (1, -1)):
            r_ = np.roll(dolu, y_, e_)
            say += r_
            top += np.roll(t_, y_, e_) * r_
        yeni = ~dolu & (say > 0)
        t_[yeni] = top[yeni] / say[yeni]
        dolu = dolu | yeni
    aov = 0.35 + 0.65 * np.where(dolu, t_, np.where(giz_, a_, 0.95))
