# F-100D'nin kendi bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla dört yerde çalıştırır (ADIM: bolge, dikis, boya, parlaklik);
# değişkenler doku.py ile ortaktır. D: hava girişi dudağından uzaklık (m, z = 7,6 − D), y: lüle ekseninden yükseklik, +x sol kanat.
# Dikişler uçuş el kitabının çiziminden, kapak ve yazı yerleri fotoğraflardan. Birlik, filo ve pilot işareti yoktur.
if ADIM == 'bolge':
    # Yatay kuyruk bütünüyle hareketli (elev): genel kuralın yatay kuyruk saydığı şerit arka gövdenin alt köşesidir. Dikey kuyruk sırtın
    # üstünden başlar. Kanadın önündeki yakıt alma borusu gövde sayılmaz (servis yazısı boruya da düşüyordu)
    _yt = np.interp(z, HZ[:, 0], HZ[:, 2])
    tailplane = np.zeros_like(solid)
    fin = solid & (z < -1.94) & (ax < 0.24) & (y > _yt + 0.012)
    fus = solid & ~wing & ~fin & (ax < 1.12)
    # Ayrı parçalar: karındaki hava freni, ana takım kapakları, burun takımının küçük kapağı
    F1_FREN = (pid == 5) & (ax < 0.8) & (z > 0.8) & (z < 2.4)
    F1_TKP = (pid == 5) & (y < -0.3) & (((ax > 1.7) & (z < 0) & (ax < 2.15)) | ((ax < 0.3) & (z > 3.7)))


def f1_cizgi(D_, pts):
    # Boyuna çizgi: D'ye göre yükseklik
    return np.interp(D_, [p[0] for p in pts], [p[1] for p in pts])


# Gövde boyunca uzanan çizgiler [D, y]
F1_SIRT = [(1.84, 0.50), (4.1, 0.742), (5.2, 0.752), (7.4, 0.712), (8.4, 0.7), (9.7, 0.682), (10.9, 0.66), (11.5, 0.618), (13.2, 0.575)]
F1_KOK = [(5.38, -0.07), (6.2, -0.045), (7.2, -0.04), (8.3, -0.065), (9.63, -0.136), (11.2, -0.165), (13.2, -0.16)]
F1_YAZI = [(0.66, 0.085), (2.43, 0.148)]
F1_ALT = [(0.66, -0.31), (3.4, -0.292), (4.48, -0.24)]
# Ana çerçeve dikişleri (D) ve aralarında yalnız perçin sırası olan çerçeveler
F1_ANA = (1.17, 2.43, 4.48, 5.38, 9.63, 10.83, 11.5, 12.3, 12.99)
F1_ARA = (1.595, 2.06, 2.97, 3.37, 13.16)
F1_PER = (0.93, 1.38, 1.83, 2.25, 2.69, 3.19, 3.62, 4.2, 4.75, 5.05, 9.87, 10.12, 10.42, 10.57, 11.05, 11.24, 11.7, 12.04, 12.49, 12.72, 13.28, 13.37, 13.44)
# Vidalı kapaklar: (yan [1 sol, −1 sağ, 0 ikisi], D0, D1, y0, y1)
F1_KAPAK = [
    (0, 5.42, 5.77, 0.46, 0.61), (0, 5.83, 6.55, 0.42, 0.6), (0, 6.94, 7.55, 0.42, 0.6), (0, 8.32, 8.72, 0.33, 0.53), (1, 7.89, 8.05, 0.29, 0.47),
    (-1, 6.06, 6.27, 0.085, 0.32), (-1, 7.75, 7.96, 0.04, 0.345), (-1, 9.33, 9.56, 0.45, 0.63), (0, 9.74, 9.94, 0.38, 0.61), (0, 10.41, 10.54, -0.11, 0.12),
    (0, 12.24, 12.42, -0.14, 0.03), (0, 1.3, 1.62, 0.3, 0.42), (0, 3.02, 3.24, 0.18, 0.27), (0, 11.62, 11.95, 0.1, 0.42),
]
# Yuvarlak kapaklar: (yan, D, y, yarıçap)
F1_YUVAR = [(1, 6.4, 0.12, 0.07), (-1, 6.41, 0.142, 0.07), (-1, 5.93, 0.154, 0.106), (-1, 5.93, 0.356, 0.07), (-1, 5.48, 0.152, 0.07), (0, 10.0, 0.09, 0.09), (-1, 7.25, 0.62, 0.04), (-1, 3.4, -0.1, 0.07), (0, 5.72, 0.36, 0.05)]

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş ve perçinler gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
    F1_PRC = np.zeros((RES, RES), np.float32)  # perçin başları (boyada nokta nokta)

    class F1Bolge:
        # Bir bölgenin pikselleri tek boyutlu dizide (4096² dizide yüzlerce işlem yerine)
        def __init__(s, m, **k):
            s.i = np.flatnonzero(m)
            for ad, a in dict(x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, **k).items():
                setattr(s, ad, a.reshape(-1)[s.i])
            s.ax, s.D = np.abs(s.x), 7.6 - s.z
            s.h, s.c, s.r = (np.zeros(len(s.i), np.float32) for _ in range(3))

        def dikis(s, d, m=1.0, k=1.0):
            g = seam(d) * m
            s.h -= 0.0005 * SG * k * g
            s.c = np.maximum(s.c, g * min(1.0, k))

        def percin(s, al, d, m=1.0, p=0.036, offs=(0.0,), k=1.0):
            a = np.mod(al, p) - p / 2
            r_ = 0.0026 * RW
            for o in offs:
                q = np.sqrt(a * a + (d - o) ** 2) / r_
                s.h -= 0.00016 * RG * np.clip(1 - q, 0, 1) * m * k
                s.r = np.maximum(s.r, np.clip(1.7 - 1.25 * q, 0, 1) * m * min(1.0, k))

        def kapak(s, u, v, u0, u1, v0, v1, m=1.0, k=1.0, vida=0.045):
            # Köşeli kapak: kenar dikişi, 16 mm içeride vida sırası
            e = np.minimum.reduce([u - u0, u1 - u, v - v0, v1 - v])
            m = m * (e > -0.012)
            s.dikis(e, m, k)
            yatay = np.minimum(v - v0, v1 - v) < np.minimum(u - u0, u1 - u)
            s.percin(np.where(yatay, u - u0, v - v0), e - 0.018, m, vida)

        def yuvar(s, u, v, u0, v0, r, m=1.0, k=1.0):
            q = np.hypot(u - u0, v - v0)
            m = m * (q < r + 0.012)
            s.dikis(q - r, m, k)
            if r > 0.055:
                s.percin(np.arctan2(v - v0, u - u0) * (r - 0.018), q - r + 0.018, m, 2 * math.pi * (r - 0.018) / max(6, round(2 * math.pi * r / 0.05)))

        def kirik(s, u, v, pts, m=1.0, k=1.0):
            # Kırık çizgi (köşeli kaporta kenarı)
            e = np.full_like(u, 9.0)
            for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                L2 = (u1 - u0) ** 2 + (v1 - v0) ** 2
                t = np.clip(((u - u0) * (u1 - u0) + (v - v0) * (v1 - v0)) / L2, 0, 1)
                e = np.minimum(e, np.hypot(u - u0 - t * (u1 - u0), v - v0 - t * (v1 - v0)))
            s.dikis(e, m, k)
            s.percin(u, e - 0.018, m)

        def bitir(s):
            H.reshape(-1)[s.i] = s.h
            cav.reshape(-1)[s.i] = s.c
            F1_PRC.reshape(-1)[s.i] = s.r

    # ---- Gövde
    G = F1Bolge(fus, arc=arc)
    sirt, kok, yaz_, alt_ = (f1_cizgi(G.D, p) for p in (F1_SIRT, F1_KOK, F1_YAZI, F1_ALT))
    ky = 1 / np.sqrt(np.maximum(1 - G.ny ** 2, 0.06))  # y çizgisi eğik yüzeyde kalınlaşmasın
    dis = (G.ax > 0.08) * 1.0
    for d0 in F1_ANA:
        G.dikis(G.D - d0, 1.0, 1.15)
        G.percin(G.arc, G.D - d0, 1.0, offs=(-0.017, 0.017))
    for d0 in F1_ARA:
        G.dikis(G.D - d0, 1.0 if d0 < 3 else (G.y < 0.3), 0.8)
        G.percin(G.arc, G.D - d0, 1.0, offs=(0.016,))
    # Ön camın yanındaki eğik dikiş
    e = G.D - 3.86 - 0.62 * (G.y - 0.28)
    G.dikis(e, (G.y > 0.28) & (G.y < sirt), 0.9)
    G.percin(G.y, e - 0.016, (G.y > 0.28) & (G.y < sirt))
    for d0 in F1_PER:
        G.percin(G.arc, G.D - d0, (d0 < 9) | (G.y > -0.68), 0.034)
    # Orta gövde: 0,237 m aralıkla çerçeve perçinleri; sırtta ayrı aralık
    for d0 in np.arange(5.62, 9.6, 0.237):
        G.percin(G.arc, G.D - d0, G.y < sirt, 0.034)
    for d0 in np.arange(5.82, 13.0, 0.297):
        G.percin(G.arc, G.D - d0, (G.y > sirt + 0.02) & (G.ax > 0.16), 0.04, k=0.8)
    for d0 in (5.66, 6.25, 6.83, 7.6, 8.35, 9.05, 10.0, 11.0):
        G.dikis(G.D - d0, G.y > sirt, 0.8)
    # Boyuna dikişler: sırt dibi, kanat kökünün üstü, yazının üstü ve altı, kokpit yanı
    for yy, a, b, k in ((sirt, 1.84, 13.16, 1.0), (kok, 5.38, 13.0, 1.0), (yaz_, 0.66, 2.43, 0.9), (0.285, 2.43, 4.48, 0.9), (alt_, 0.66, 4.48, 0.9), (0.43, 4.48, 5.38, 0.9), (0.0, 4.48, 5.38, 0.9)):
        e = (G.y - yy) * ky
        m = dis * (G.D > a) * (G.D < b)
        G.dikis(e, m, k)
        G.percin(G.D, e, m, 0.036, offs=(-0.016, 0.016))
    # Sırtın orta kapağı ve karnın boyuna çizgileri
    xs = np.interp(G.D, [5.0, 9.6], [0.27, 0.17])
    m = (G.ny > 0.3) * (G.D > 5.0) * (G.D < 9.6)
    G.dikis(G.ax - xs, m, 0.9)
    G.percin(G.D, G.ax - xs, m, 0.04, offs=(0.016,))
    kar = (G.ny < -0.35) * 1.0
    for x0, a, b in ((0.31, 0.66, 4.48), (0.44, 4.48, 9.63), (0.34, 9.63, 13.1), (0.0, 9.63, 13.1)):
        G.dikis(G.ax - x0, kar * (G.D > a) * (G.D < b), 0.8)
        G.percin(G.D, G.ax - x0, kar * (G.D > a) * (G.D < b), 0.036, offs=(-0.016, 0.016))
    # Burun ve ana takım yuvalarının kapakları (uçuşta kapalı)
    for x0, x1, a, b in ((0.0, 0.172, 3.7, 4.66), (0.03, 0.76, 7.72, 8.78)):
        G.kapak(G.ax, G.D, x0, x1, a, b, kar, 1.2, 0.06)
    for s_, d0, d1, y0, y1 in F1_KAPAK:
        G.kapak(G.D, G.y, d0, d1, y0, y1, (G.nx * np.sign(G.x) > 0.2) & ((s_ == 0) | (G.x * s_ > 0)) & (G.ax > 0.2))
    for s_, d0, y0, r_ in F1_YUVAR:
        G.yuvar(G.D, G.y, d0, y0, r_, (G.nx * np.sign(G.x) > 0.2) & ((s_ == 0) | (G.x * s_ > 0)) & (G.ax > 0.2), 1.2)
    # Sırtta yuvarlak dolum kapakları ve kapaklar (üstten), arka gövdede kuyruğun iki yanında
    for x0, z0, r_ in ((0.33, 0.45, 0.06), (0.36, -0.95, 0.075), (0.4, -3.55, 0.09), (0.36, -3.1, 0.06)):
        G.yuvar(G.ax, G.z, x0, z0, r_, G.ny > 0.35, 1.1)
    for x0, x1, a, b in ((0.28, 0.42, 8.2, 8.42), (0.26, 0.46, 8.95, 9.2), (0.26, 0.43, 6.62, 6.8), (0.24, 0.42, 10.9, 11.05), (0.22, 0.4, 12.1, 12.4)):
        G.kapak(G.ax, G.D, x0, x1, a, b, G.ny > 0.35)
    yan_ = (G.nx * np.sign(G.x) > 0.2) & (G.ax > 0.2)
    G.kirik(G.D, G.y, ((7.14, -0.115), (7.38, -0.012), (8.28, -0.045), (8.34, -0.075), (8.2, -0.12)), yan_, 0.8)
    # Sırt dikişinin altında ince uzun çıta (yuvarlak kabartma)
    e = np.abs(G.y - np.interp(G.D, [7.25, 8.12], [0.66, 0.634])) / 0.017
    G.h += 0.0035 * np.sqrt(np.clip(1 - e * e, 0, 1)) * yan_ * (G.D > 7.25) * (G.D < 8.12)
    # Arka çerçevede vida merdiveni (kuyruk konisinin sökme yeri) ve çapraz perçin
    m = (G.D > 12.99) & (G.D < 13.16) & (G.y > -0.2) & (G.y < 0.5)
    G.dikis(np.mod(G.arc, 0.062) - 0.031, m, 0.9)
    G.percin(G.y, (G.D - 11.08) * 0.76 - (G.y - 0.2) * 0.65, (G.D > 10.86) & (G.D < 11.22) & (G.y > 0.05) & (G.y < 0.42), 0.034)
    G.dikis(G.D - 0.17, 1.0, 0.7)
    G.bitir()

    # ---- Kanat: hücum yarıkları parça parça, arkasında ana kutu; perçin sıraları veter oranında, nervürler 45° ok çizgisine dik
    w_ = wing | ail | flp | ((pid == 5) & (ax > 1.35) & (np.abs(y - wy_) < 0.2))
    K = F1Bolge(w_, xc=xc, wch=wch)
    q = math.sqrt(0.5)
    t_ = K.ax * q - K.z * q  # ok yönünde uzaklık
    n_ = K.ax * q + K.z * q
    ic = K.ax < 1.45
    for sp, k in ((0.2, 1.0), (0.42, 0.7), (0.58, 0.7), (0.735, 0.9)):
        G2 = (K.xc - sp) * K.wch
        m = (K.ax > 0.86) * (K.ax < 5.72)
        if sp == 0.2:
            m = m * ((K.ax < 1.43) | (K.ax > 5.36))
        K.dikis(G2, m, k)
        K.percin(K.ax, G2, m, 0.04, offs=(-0.016, 0.016))
    for sp in (0.255, 0.31, 0.365, 0.47, 0.525, 0.635, 0.69):
        K.percin(K.ax, (K.xc - sp) * K.wch, (K.ax > 1.0) * (K.ax < 5.7), 0.042)
    kutu = (K.xc > 0.2) & (K.xc < 0.735)
    for t0 in np.arange(0.2, 8.6, 0.43):
        K.percin(n_, t_ - t0, kutu & (K.ax > 1.45), 0.042)
    for t0 in (2.35, 4.07, 5.36, 6.65):
        K.dikis(t_ - t0, kutu & (K.ax > 1.45), 0.9)
    # Kanat içi: nervürler uçuş yönünde
    for x0 in (1.05, 1.24, 1.44):
        K.percin(K.z, K.ax - x0, kutu & ic, 0.042)
    # Hücum kenarı parçaları: hücum kenarına dik, 0,272 m'de bir dikiş
    ta = K.ax * math.cos(math.radians(49)) - K.z * math.sin(math.radians(49))
    K.dikis(np.mod(ta, 0.272) - 0.136, (K.xc < 0.195) & (K.ax > 0.9), 0.75)
    K.percin(K.ax, (K.xc - 0.165) * K.wch, K.ax > 0.9, 0.045)
    # Firar kenarı ve kumanda yüzeyleri
    K.dikis((K.xc - 0.93) * K.wch, K.xc > 0.8, 0.6)
    for x0 in np.arange(1.0, 5.7, 0.31):
        K.percin(K.z, K.ax - x0, K.xc > 0.76, 0.045)
    for x0, k in ((4.88, 1.0), (4.02, 0.8)):
        K.dikis(K.ax - x0, K.xc > 0.76, k)
    ust = K.ny > 0.3
    for x0, z0, r_ in ((3.62, -1.72, 0.06), (2.92, -1.55, 0.045), (5.02, -2.95, 0.05), (4.98, -3.42, 0.04), (2.45, -0.62, 0.05), (1.95, 0.05, 0.05)):
        K.yuvar(K.ax, K.z, x0, z0, r_, ust, 1.1)
    # Alt yüz: yakıt ve kumanda kapakları, askı yerlerinin çevresi, bacak yuvasının kapağı
    a_ = K.ny < -0.3
    for u0, u1, v0, v1 in ((1.55, 1.98, 0.3, 0.52), (2.25, 2.55, 0.24, 0.42), (3.05, 3.5, 0.26, 0.46), (3.6, 3.85, 0.5, 0.66), (4.35, 4.75, 0.28, 0.5), (1.0, 1.35, 0.3, 0.6)):
        K.kapak(K.ax, (K.xc - v0) * K.wch, u0, u1, 0.0, (v1 - v0) * np.interp((u0 + u1) / 2, WR[:, 0], WR[:, 3]), a_)
    for x0 in (1.4, 2.69, 3.94):
        z0 = np.interp(x0, WR[:, 0], WR[:, 2]) - 0.34 * np.interp(x0, WR[:, 0], WR[:, 3])
        K.kapak(K.ax, K.z, x0 - 0.09, x0 + 0.09, z0 - 0.45, z0 + 0.45, a_, 0.9)
    K.kapak(K.ax, K.z, 0.9, 1.93, -0.86, -0.4, a_, 1.2, 0.06)
    # Çitin yanlarında kanadın çizgileri yok; yalnız dibinde perçin sırası
    cit = np.abs(K.nx) > 0.75
    for a in (K.h, K.c, K.r):
        a[cit] = 0
    K.percin(K.z, K.y - np.interp(K.ax, WR[:, 0], WR[:, 1]) - 0.125, cit, 0.05)
    K.bitir()

    # ---- Yatay kuyruk
    E_ = F1Bolge(elev)
    tl, tc = (np.interp(E_.ax, TR[:, 0], TR[:, i]) for i in (2, 3))
    e = (tl - E_.z) / np.maximum(tc, 0.2)
    dis_ = E_.ax > 0.9
    for sp in (0.12, 0.88):
        E_.dikis((e - sp) * tc, dis_, 0.8)
    for sp in (0.145, 0.27, 0.39, 0.51, 0.63, 0.75, 0.855):
        E_.percin(E_.ax, (e - sp) * tc, dis_, 0.042)
    t_ = E_.ax * 0.707 - E_.z * 0.707
    for t0 in np.arange(2.6, 6.6, 0.34):
        E_.percin(E_.ax * 0.707 + E_.z * 0.707, t_ - t0, dis_ & (e > 0.12) & (e < 0.88), 0.042)
    E_.dikis(E_.ax - 0.885, 1.0, 0.8)
    E_.yuvar(E_.ax, E_.z, 0.72, -5.0, 0.04)
    E_.bitir()

    # ---- Hava freni ve takım kapakları: düz levha, kenarı ve kaburgaları perçinli
    B_ = F1Bolge(F1_FREN)
    for x0 in (0.045, 0.3, 0.335, 0.63):
        B_.percin(B_.z, B_.ax - x0, 1.0, 0.04)
    for z0 in (0.965, 1.2, 1.44, 1.68, 1.92, 2.17):
        B_.percin(B_.x, B_.z - z0, 1.0, 0.04)
    B_.bitir()
    B_ = F1Bolge(F1_TKP)
    for y0 in (-1.2, -1.02, -0.84, -0.66, -0.48):
        B_.percin(B_.z + B_.x, B_.y - y0, 1.0, 0.04)
    B_.bitir()

    # ---- Dikey kuyruk ve dümen: kirişler hücum kenarına koşut, nervürler dik; dümende yatay nervür
    V = F1Bolge(fin | rud)
    vl = np.interp(V.y, [0.9, 1.035, 1.325, 1.581, 2.22, 3.0, 3.425], [-2.0, -2.1, -3.3, -3.67, -4.454, -5.411, -5.932])
    vt = -5.74 - 0.4716 * (V.y - 0.884)
    e = (vl - V.z) / np.maximum(vl - vt, 0.3)
    on_ = V.z > -4.792 - 0.706 * (V.y - 0.89)  # menteşenin önü
    as_ = V.y > 1.36
    for sp, k in ((0.1, 0.9), (0.36, 0.7), (0.62, 0.9)):
        V.dikis((e - sp) * (vl - vt) * 0.63, as_ & on_, k)
        V.percin(V.y, (e - sp) * (vl - vt) * 0.63, as_ & on_, 0.05, offs=(-0.016, 0.016))
    t_ = V.y * 0.632 - V.z * 0.775
    for t0 in np.arange(3.35, 6.8, 0.36):
        V.percin(V.y * 0.775 + V.z * 0.632, t_ - t0, on_ & (V.y > 0.98), 0.04)
    V.dikis(V.y - 0.955, (V.z < -3.0) * 1.0, 0.9)
    V.percin(V.z, V.y - 0.975, (V.z < -3.0) * 1.0)
    V.dikis(V.z + 3.34, (V.y < 1.33) * 1.0, 0.9)
    V.percin(V.y, V.z + 3.34, (V.y < 1.33) * 1.0, offs=(-0.016, 0.016))
    V.kapak(-V.z, V.y, 2.62, 3.22, 0.97, 1.11)
    V.dikis(V.y - 2.215, 1.0, 1.0)
    V.dikis(V.y - 3.15, on_ | (V.y > 2.2), 0.9)
    V.percin(V.z, V.y - 3.13, 1.0)
    # Menteşe kapağı: menteşenin önünde ince şerit
    V.dikis(V.z + 4.792 + 0.706 * (V.y - 0.89) - 0.085, (V.y > 0.95) & (V.y < 2.2), 0.9)
    for y0 in np.arange(1.04, 2.2, 0.232):
        V.percin(V.z, V.y - y0, ~on_ & (V.y < 2.21), 0.04)
    V.bitir()

if ADIM in ('boya', 'parlaklik'):
    F1_ORT = np.flatnonzero(cov2)
    f1_fbm0 = fbm

    def fbm(a, b, c, o=4):
        # Gürültü yalnız örtülü piksellerde ve parça parça hesaplanır (sonuç aynı, 4-8 kat hızlı)
        a, b, c = (np.broadcast_to(q_, cov2.shape).reshape(-1)[F1_ORT] for q_ in (a, b, c))
        r_ = np.full(cov2.size, 0.5, np.float32)
        for k_ in range(0, len(F1_ORT), 65536):
            s_ = slice(k_, k_ + 65536)
            r_[F1_ORT[s_]] = f1_fbm0(a[s_], b[s_], c[s_], o)
        return r_.reshape(cov2.shape)

if ADIM == 'boya':
    D2, ax2 = 7.6 - z2, np.abs(x2)
    yan2 = np.sign(x2)
    BOYA2 = np.zeros((TEX, TEX), np.float32)  # boyalı yer (gölgelendiricide metal sayılmaz): kırmızı ve beyaz kuşaklar, açık gri kaplama
    gov = fus2 & ~fin2
    slat2 = down(((pid == 5) & (ax > 1.35) & (np.abs(y - wy_) < 0.2)).astype(np.float32)) > 0.5
    knt = wg2 | slat2
    fren2, tkp2 = down(F1_FREN.astype(np.float32)) > 0.5, down(F1_TKP.astype(np.float32)) > 0.5
    sirt, kok, yaz_, alt_ = (f1_cizgi(D2, p) for p in (F1_SIRT, F1_KOK, F1_YAZI, F1_ALT))
    kn_ = lambda v, a, b, s=0.006: np.clip((v - a) / s + 0.5, 0, 1) * np.clip((b - v) / s + 0.5, 0, 1)
    kr_ = lambda m, c: col * (1 - m[..., None]) + c * m[..., None]
    ys_ = lambda a: a - np.floor(a)
    xc_2 = lambda a, b: (np.interp(a, WR[:, 0], WR[:, 2]) - b) / np.maximum(np.interp(a, WR[:, 0], WR[:, 3]), 0.3)

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek dikişlerde), bulut bulut donukluk, haddeleme çizgileri
    cer = np.array(sorted((0.66,) + F1_ANA + F1_ARA + (6.25, 7.6, 8.35, 10.0, 11.0)))
    iD = np.searchsorted(cer, D2)
    orta = (D2 > 5.38) & (D2 < 9.63) & (y2 < sirt)
    iD = np.where(orta, 90, iD)
    kat = np.select([D2 < 2.43, D2 < 4.48, D2 < 5.38], [
        (y2 < yaz_) * 1 + (y2 < alt_) * 1, (y2 < sirt) * 1 + (y2 < 0.285) * 1 + (y2 < alt_) * 1, (y2 < sirt) * 1 + (y2 < 0.43) * 1 + (y2 < 0) * 1], (y2 < sirt) * 1 + (y2 < kok) * 1)
    karin = (ny2 < -0.35) & (ax2 < np.select([D2 < 4.48, D2 < 9.63], [0.31, 0.44], 0.34))
    kapak_ = (ny2 > 0.3) & (D2 > 5.0) & (D2 < 9.6) & (ax2 < np.interp(D2, [5.0, 9.6], [0.27, 0.17]))
    kat = kat + 5 * karin + 7 * kapak_
    kim = (iD.astype(np.int64), kat.astype(np.int64), (yan2 > 0).astype(np.int64) + 3)
    p1, p2 = hash3(*kim), hash3(kim[0] + 11, kim[1] + 5, kim[2] + 23)
    b1 = fbm(x2 * 1.1 + 4, y2 * 1.1, z2 * 0.9, 4) - 0.5
    b2 = fbm(x2 * 3.6, y2 * 3.6 + 7, z2 * 3.6, 3) - 0.5
    cz = fbm(x2 * 2.0, y2 * 2.0, z2 * 44, 2) - 0.5  # gövde çevresinde ince çizgiler (cila)
    gm = lin(0xB0AEA9) * (1 + 0.3 * (p1 - 0.5) + 0.26 * b1 + 0.16 * b2 + 0.08 * cz)[..., None]
    gm = gm * (1 + (0.085 * (p2 - 0.45) + 0.14 * b2)[..., None] * np.array([1, 0.15, -1.2], np.float32))
    col = np.where(gov[..., None], gm, col)
    # Kanat ve kuyruk: daha mavi-gri, mat; levha farkı küçük, uçuş yönünde silik izler
    q = math.sqrt(0.5)
    iz = fbm(x2 * 11, y2 * 3, z2 * 0.55, 3) - 0.5
    pk = hash3(np.floor((ax2 * q - z2 * q) / 0.86).astype(np.int64) + 40, np.floor(np.where(knt, xc_2(ax2, z2), 0.5) * 3.2).astype(np.int64), (yan2 > 0).astype(np.int64) + 9 * (ny2 > 0))
    km = lin(0xA9B0B8) * (1 + 0.1 * (pk - 0.5) + 0.16 * b1 + 0.1 * b2 + 0.12 * iz)[..., None] * (1 + 0.1 * b2[..., None] * np.array([1, 0, -1], np.float32))
    col = np.where((knt | tp2 | tkp2)[..., None], km, col)
    col = np.where(fren2[..., None], gm * 0.94, col)
    pf = hash3(np.floor((y2 * 0.632 - z2 * 0.775) / 0.72).astype(np.int64) + 70, (yan2 > 0).astype(np.int64), (y2 > 2.215).astype(np.int64))
    fm = lin(0xAEAFAC) * (1 + 0.12 * (pf - 0.5) + 0.24 * b1 + 0.16 * b2 + 0.1 * iz)[..., None] * (1 + 0.1 * b2[..., None] * np.array([1, 0, -1], np.float32))
    col = np.where(fin2[..., None], fm, col)

    # ---- Arka gövde: ana birleşimin (D 9,63) ardında sıcak bölmenin çelik ve titanyum levhaları. Isı onları bronz-kahveye boyar, her levha
    # şeridi başka tonda; lülenin önünde küçük mor-mavi meneviş. Sırt dikişinin üstü alüminyumdur, açık kalır (gerçek fotoğraflarda da böyle)
    arka = gov * np.clip((D2 - 9.63) / 0.012, 0, 1)
    yk = np.clip((y2 - kok) / np.maximum(sirt - kok, 0.2), -0.6, 1.4)  # 0 alt kaplama, 1 sırt dibi
    sirt_ = np.clip((y2 - sirt) / 0.012 + 0.5, 0, 1)
    SER = ((9.63, 10.0, 0xA8A49C), (10.0, 10.42, 0xA6A095), (10.42, 10.83, 0xA8A298), (10.83, 11.05, 0xA39E94), (11.05, 11.24, 0x978D7F), (11.24, 11.5, 0xA49C8C), (11.5, 11.74, 0x9A8D7B),
           (11.74, 11.98, 0x8C7867), (11.98, 12.1, 0xA29D8B), (12.1, 12.3, 0x917C68), (12.3, 12.49, 0x8E7E74), (12.49, 12.72, 0x8C7F80), (12.72, 12.91, 0x938A7D), (12.91, 12.99, 0xA19C92),
           (12.99, 13.16, 0x958D81), (13.16, 13.28, 0x9C968D), (13.28, 13.37, 0x8F8A84), (13.37, 13.7, 0x968F86))
    iS = np.clip(np.searchsorted(np.array([s_[0] for s_ in SER]), D2) - 1, 0, len(SER) - 1)
    ser = np.stack([lin(s_[2]) for s_ in SER])[iS]
    p3 = hash3(iS.astype(np.int64) + 60, (yan2 > 0).astype(np.int64), np.full_like(iS, 2, np.int64))
    # Şeritlerin içinde ısı bulut bulut: kahve ile gri-yeşil arasında gezer, çevre boyunca ince cila izleri
    bu = fbm(x2 * 2.2 + 2, y2 * 2.2, z2 * 1.7, 4) - 0.5
    ser = ser * (1 + 0.1 * (p3 - 0.5) + 0.34 * b1 + 0.24 * b2 + 0.22 * cz)[..., None] * (1 + (0.42 * bu)[..., None] * np.array([1.0, 0.1, -1.1], np.float32))
    isi = arka * np.interp(D2, [9.63, 10.42, 11.05, 11.8], [0.5, 0.62, 0.85, 0.95]) * (1 - 0.72 * sirt_)
    col = kr_(isi, ser)
    # Meneviş lekeleri [D, y, yarıçap D, yarıçap y, renk, güç]: mor-mavi yan ortada, çevresinde pembe-kahve ve saman sarısı
    for d0, y0, rd, ry, c, g in ((12.61, 0.36, 0.14, 0.25, 0x7D7BAF, 0.62), (12.41, 0.22, 0.12, 0.3, 0x8C7793, 0.5), (12.62, 0.12, 0.13, 0.2, 0x8A6E78, 0.45), (12.2, 0.4, 0.1, 0.22, 0x9A7F8E, 0.35), (12.8, 0.44, 0.1, 0.16, 0x7F8FB4, 0.45),
                                 (11.86, 0.2, 0.16, 0.36, 0x80604C, 0.45), (11.4, 0.42, 0.14, 0.2, 0xA88E62, 0.4), (11.15, 0.1, 0.12, 0.3, 0x8A7356, 0.35), (12.2, -0.42, 0.8, 0.2, 0x564B40, 0.5), (10.55, -0.4, 0.8, 0.22, 0x6A6054, 0.4)):
        m = np.exp(-((D2 - d0) / rd) ** 2 - ((y2 - y0) / ry) ** 2) * g * np.clip(0.4 + 2.6 * (fbm(x2 * 4 + d0, y2 * 4, z2 * 4, 3) - 0.38), 0, 1.35)
        col = kr_(np.clip(arka * m * (1 - 0.6 * sirt_), 0, 1), lin(c) * (1 + 0.35 * b2)[..., None])
    # Sırtta kuyruğun iki yanında altın-kahve ısı izi
    m = arka * sirt_ * np.interp(D2, [10.6, 11.6, 12.9], [0, 0.5, 0.75]) * np.clip(0.35 + 2.4 * (fbm(x2 * 5, y2 * 3, z2 * 1.6 + 3, 4) - 0.4), 0, 1)
    col = kr_(m, lin(0x94805F) * (1 + 0.3 * b2)[..., None])
    # Koninin ucu: çevre boyunca soluk mavi iki çizgi; lüle dudağına doğru is
    uc = gov * np.clip((D2 - 13.16) / 0.03, 0, 1)
    col = kr_(gov * (kn_(D2, 13.255, 13.305, 0.035) + kn_(D2, 13.385, 13.425, 0.035)) * 0.42 * np.clip(0.4 + 1.2 * (bu + 0.5), 0, 1), lin(0x9FB2C6))
    col = kr_(gov * np.clip((D2 - 13.4) / 0.14, 0, 1) * 0.5, lin(0x4A443D))

    # ---- Boya: burun ve kuyruk kuşakları (kırmızı, beyaz), iki ince gövde çizgisi, kuyrukta düz numara
    KIR, BEY, SIY = lin(0xB02622), lin(0xDEDCD3), lin(0x17181A)
    sol_ = 1 + 0.1 * b1 + 0.08 * b2  # boya da düz değil: solma ve kir
    met = col.copy()

    def f1_boya(m, c):
        global col, BOYA2
        m = np.clip(m, 0, 1)
        col = kr_(m, c * sol_[..., None])
        BOYA2 = np.maximum(BOYA2 * (1 - m), m)

    ice = (nx2 * x2 + ny2 * y2) < 0  # iç yüz (normal eksene bakar): hava kanalı ve egzoz halkasının içi
    brn = gov * (np.abs(y2) < 1) * ~ice
    f1_boya(brn * kn_(D2, 0.15, 0.675), BEY)
    f1_boya(brn * kn_(D2, 0.176, 0.648), KIR)
    halka = (gov | (fin2 & (z2 > -3.4))) * 1.0
    for d0 in (10.3, 10.71):
        f1_boya(halka * kn_(D2, d0 - 0.032, d0 + 0.032), KIR)
    vl2 = np.interp(y2, [0.9, 1.035, 1.325, 1.581, 2.22, 3.0, 3.425], [-2.0, -2.1, -3.3, -3.67, -4.454, -5.411, -5.932])
    kuy = fin2 * np.clip((vl2 - 0.03 - z2) / 0.012, 0, 1) * (np.abs(nx2) > 0.3)  # hücum kenarı çıplak kalır
    kap = fin2 & (z2 < -5.4) & (y2 > 2.2) & (y2 < 2.63)  # firar kenarındaki kaporta
    f1_boya(np.maximum(kuy * kn_(y2, 1.324, 3.147), kap * 1.0), KIR)
    f1_boya(kuy * (kn_(y2, 1.53, 1.813) + kn_(y2, 2.63, 2.922)) * ~kap, BEY)
    # Tepede hücum kenarı boyunca siyah dielektrik şerit
    f1_boya(fin2 * kn_(y2, 3.15, 3.5) * np.clip((z2 - vl2 + 0.115) / 0.008, 0, 1), SIY)

    # ---- Açık gri kaplama: kanadın arkasından yatay kuyruğun kökünü örten temiz levha
    kp = gov * kn_(D2, 11.18, 13.46, 0.01) * kn_(y2 - np.interp(D2, [11.18, 13.46], [-0.135, -0.205]), -0.3, 0.0, 0.01) * (np.abs(nx2) > 0.25)
    col = kr_(kp, lin(0xB9BBB8) * (1 + 0.1 * b1 + 0.06 * b2)[..., None])
    BOYA2 = np.maximum(BOYA2, kp * 0.62)

    # ---- Siyah yerler: ön camın önü, sırttaki plastik kapak, üst dudaktaki radar camının önü, soğutma yarıkları
    f1_boya(gov * (ny2 > 0.3) * kn_(D2, 1.5, 2.13) * np.clip((np.interp(D2, [1.5, 2.13], [0.215, 0.155]) - ax2) / 0.006, 0, 1), lin(0x2B2B28))
    f1_boya(gov * (y2 > 0.5) * kn_(D2, 5.63, 6.16) * np.clip((0.225 - ax2) / 0.006, 0, 1), lin(0x23241F))
    f1_boya(gov * (y2 > 0.1) * ~ice * kn_(ax2, -1, 0.13) * (D2 < 0.1), lin(0x1D1D1D))
    # Hava kanalının içi: açık gri boya, içeri doğru kararır; üst dudağın iç yüzünde radarın siyah penceresi
    m = gov * ice * (D2 < 2.2) * (y2 < 0.44)
    f1_boya(m, lin(0x99958B) * (1 - np.clip((D2 - 0.12) / 0.75, 0, 1)[..., None] ** 0.7) + lin(0x0B0B0B))
    f1_boya(m * (y2 > 0.05) * kn_(ax2, -1, 0.165) * (D2 < 0.42), lin(0x191919))
    # Egzoz halkasının içi: yanık metal
    m = gov * (((nx2 * x2 + ny2 * (y2 + 0.008)) < 0) & (D2 > 11.5))
    col = kr_(m * 0.92, lin(0x3A342E) * (1 + 0.5 * b2)[..., None])
    ynl = gov * (nx2 * yan2 > 0.2)
    for d0, w0, y0, y1 in ((4.33, 0.028, 0.43, 0.6), (4.53, 0.028, 0.43, 0.6), (3.57, 0.026, -0.5, -0.3), (4.25, 0.024, -0.57, -0.49)):
        f1_boya(ynl * kn_(D2, d0 - w0 / 2, d0 + w0 / 2) * kn_(y2, y0, y1), SIY)
    # Yazının içindeki küçük kare pencere
    m = ynl * kn_(D2, 1.35, 1.45) * kn_(y2, 0.0, 0.11)
    f1_boya(m, lin(0x17181A) * 1.0 + 0.35 * np.clip((D2 - 1.35) / 0.1, 0, 1)[..., None] ** 2)

    # ---- Kanat üstünde siyah basamak sınırı ve içinde ayak izinden koyulaşmış yüzey
    ust = knt * (ny2 > 0.3)
    bx = np.interp(z2, [-0.06, 1.3, 1.48, 2.3], [1.43, 1.43, 1.2, 1.2])
    ic_ = ust * (ax2 < bx) * (z2 > -0.06)
    col = kr_(np.clip(ic_ * 0.55 * np.clip(1.6 * (fbm(x2 * 2.3, y2, z2 * 1.6, 4) - 0.32), 0, 1), 0, 1), lin(0x6E7278))
    egk = np.where((z2 > 1.3) & (z2 < 1.48), 0.62, 1.0)
    f1_boya(ust * kn_((ax2 - bx) * egk, -0.0125, 0.0125) * (z2 > -0.06), SIY)
    f1_boya(ust * kn_(z2, -0.0725, -0.0475) * (ax2 < 1.4425), SIY)

    # ---- Yazılar
    def f1_yazi(png, u, v, h_, mk, c, boy=None):
        # u, v: yazı ekseninde uzaklık (m; ortadan), h_: harf boyu, boy: istenen uzunluk
        global col, BOYA2
        im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
        im_.colorspace_settings.name = 'Non-Color'
        W_, H_ = im_.size
        t_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
        w_ = boy or h_ * W_ / H_
        # Maske doku pikselinden çok ince: önce o boyda ortala, yoksa harf kenarı basamaklı çıkıyor
        o_ = max(1, int(round(0.8 * TXO / (h_ / H_))))
        t_ = np.pad(t_, ((o_, o_ + (-H_) % o_), (o_, o_ + (-W_) % o_)))
        t_ = t_.reshape(t_.shape[0] // o_, o_, t_.shape[1] // o_, o_).mean(axis=(1, 3))
        uu, vv = u / w_ + 0.5, v / h_ + 0.5
        fx_, fy_ = np.clip(uu * W_ / o_ + 0.5, 0, t_.shape[1] - 1.001), np.clip(vv * H_ / o_ + 0.5, 0, t_.shape[0] - 1.001)
        ix_, iy_ = fx_.astype(np.int64), fy_.astype(np.int64)
        ax_, ay_ = fx_ - ix_, fy_ - iy_
        s_ = (t_[iy_, ix_] * (1 - ax_) + t_[iy_, ix_ + 1] * ax_) * (1 - ay_) + (t_[iy_ + 1, ix_] * (1 - ax_) + t_[iy_ + 1, ix_ + 1] * ax_) * ay_
        s_ = np.clip((s_ - 0.12) / 0.76, 0, 1) * mk * (np.abs(uu - 0.5) < 0.52) * (np.abs(vv - 0.5) < 0.54)
        # Harfler de aşınmış: perçin ve dikişte, yer yer
        s_ = s_ * np.clip(1.25 - 0.9 * np.clip(cav2 + 0.7 * groove2, 0, 1), 0, 1) * np.where(fbm(x2 * 34, y2 * 34, z2 * 34, 3) > 0.77, 0.25, 1)
        f1_boya(s_, c)

    for sg in (1, -1):
        # Burnun iki yanında servis adı; alt çizgisi gövdenin altına koşut (geriye 1,1° iner)
        eg = math.radians(1.1) * sg
        f1_yazi('f100_servis', sg * (7.6 - 2.56 - z2), y2 + 0.112 + 0.0192 * (D2 - 2.56), 0.385, ynl * (yan2 == sg), SIY, 3.68)
        f1_yazi('f100_seri', sg * (-4.1 - z2), y2 - 1.115, 0.262, fin2 * (nx2 * sg > 0.25), SIY, 1.36)
    ca, sa = math.cos(math.radians(-44)), math.sin(math.radians(-44))
    for up, xm in ((1, -3.3), (-1, 3.3)):
        # Kanatta USAF: sağın üstünde, solun altında (yıldızın karşı yanı); harflerin tepesi hücum kenarına bakar
        du, dv = up * (xm - x2), z2 + 1.12
        f1_yazi('f100_usaf', du * ca + dv * sa, dv * ca - du * sa, 0.54, knt * (ny2 * up > 0.25) * (x2 * up < 0), SIY, 2.12)

    # ---- Küçük işaretler: sarı kurtarma oku ve etiketler, ters üçgen koltuk uyarısı, bakım yazıları
    SAR = lin(0xD9B41E)
    m = gov * (y2 > 0.55) * (ny2 < 0.93)
    ok_ = kn_(D2, 3.8, 4.08) * kn_(y2, 0.845, 0.89) + kn_(D2, 3.71, 3.81) * np.clip(((D2 - 3.71) / 0.1 * 0.042 - np.abs(y2 - 0.8675)) / 0.004, 0, 1)
    f1_boya(m * (yan2 > 0) * np.clip(ok_, 0, 1), SAR)
    f1_boya(m * (yan2 > 0) * kn_(D2, 3.27, 3.41) * kn_(y2, 0.795, 0.83), SAR)
    f1_boya(ynl * (yan2 < 0) * kn_(D2, 3.0, 3.24) * kn_(y2, 0.49, 0.585), SIY)
    f1_boya(ynl * (yan2 < 0) * kn_(D2, 3.01, 3.23) * (kn_(y2, 0.556, 0.58) + kn_(D2, 3.06, 3.18) * (kn_(y2, 0.498, 0.516) + kn_(y2, 0.527, 0.545))), SAR)
    # Üçgen: beyaz zemin, içinde kırmızı üçgen; üstünde siyah etiket
    uk = np.abs(D2 - 3.035)
    ug = lambda k: np.clip((np.minimum(0.49 - y2 - k * 0.6, (y2 - 0.3) * 0.68 - uk - k * 1.2)) / 0.005 + 0.5, 0, 1)
    f1_boya(ynl * (yan2 > 0) * ug(0), BEY)
    f1_boya(ynl * (yan2 > 0) * ug(0.022), KIR)
    f1_boya(ynl * (yan2 > 0) * kn_(D2, 2.92, 3.17) * kn_(y2, 0.5, 0.56), SIY)

    def f1_satir(m, u, v, u0, v0, en, sat, c=0x3A3A3A, g=0.75):
        # Okunmayan küçük bakım yazısı: sat satır, her biri kelime kelime kesik (harf boyu ~14 mm)
        global col
        r_ = np.floor((v0 - v) / 0.026).astype(np.int64)
        k_ = np.floor((u - u0) / 0.017).astype(np.int64)
        tohum = int(abs(u0 * 977) + abs(v0 * 1313)) % 9973
        son = en * (0.55 + 0.45 * hash3(r_, np.full_like(r_, tohum), np.full_like(r_, 3)))
        m = m * (r_ >= 0) * (r_ < sat) * (u > u0) * (u < u0 + son) * (ys_((v0 - v) / 0.026) < 0.62) * (hash3(k_, r_ + 17, np.full_like(r_, tohum)) > 0.2)
        col = kr_(m * g, lin(c))

    for s_, d0, y0, en, sat in ((1, 1.99, 0.41, 0.18, 4), (1, 2.45, 0.26, 0.2, 3), (1, 2.5, 0.54, 0.3, 2), (1, 3.4, 0.53, 0.44, 5), (1, 3.88, 0.62, 0.12, 2), (1, 4.74, 0.24, 0.28, 6), (1, 4.8, 0.57, 0.28, 5),
                                (1, 4.69, -0.32, 0.26, 8), (1, 3.8, -0.33, 0.18, 2), (1, 5.05, 0.56, 0.2, 1), (1, 5.95, 0.53, 0.4, 2), (1, 7.95, 0.41, 0.08, 3), (1, 9.0, -0.17 + 0.16, 0.25, 3), (1, 9.05, 0.6, 0.2, 2), (1, 10.45, 0.02, 0.07, 1), (1, 10.0, -0.02, 0.2, 2),
                                (-1, 1.72, 0.41, 0.2, 5), (-1, 3.55, 0.6, 0.42, 4), (-1, 3.62, 0.19, 0.3, 3), (-1, 3.62, -0.06, 0.24, 3), (-1, 4.7, 0.6, 0.24, 4), (-1, 4.7, 0.24, 0.3, 4), (-1, 4.75, -0.32, 0.24, 8), (-1, 5.5, 0.54, 0.24, 2), (-1, 5.86, 0.55, 0.28, 4), (-1, 6.24, 0.55, 0.26, 4),
                                (-1, 8.02, 0.55, 0.3, 8), (-1, 5.6, 0.23, 0.18, 3), (-1, 9.36, 0.6, 0.15, 2), (-1, 9.72, 0.12, 0.2, 7), (-1, 10.4, -0.02, 0.2, 2), (-1, 10.75, 0.0, 0.18, 2)):
        f1_satir(ynl * (yan2 == s_), D2 if s_ > 0 else -D2, y2, d0 if s_ > 0 else -d0 - en, y0, en, sat)
    f1_satir(ynl * (yan2 < 0), -D2, y2, -9.53, 0.55, 0.16, 2, 0x9C2A2A, 0.8)
    f1_satir(ynl * (yan2 > 0), D2, y2, 9.38, 0.46, 0.14, 2, 0x9C2A2A, 0.8)
    for up in (1, -1):
        for x0, z0, en, sat in ((1.7, 0.9, 0.3, 2), (2.5, -0.3, 0.3, 2), (4.1, -1.9, 0.24, 2), (2.0, -2.0, 0.25, 1)):
            f1_satir(knt * (ny2 * up > 0.3), ax2, z2, x0, z0, en, sat)
    f1_satir(fin2 * (nx2 > 0.3), -z2, y2, 3.5, 0.94, 0.2, 2)
    f1_satir(fin2 * (nx2 > 0.3), -z2, y2, 4.3, 0.92, 0.3, 2)
    f1_satir(fin2 * (nx2 < -0.3), z2, y2, -4.6, 0.93, 0.24, 2)
    f1_satir(fin2 * (nx2 < -0.3), z2, y2, -3.2, 1.2, 0.14, 2)

    # ---- Kir: dikişlerde kahverengi çizgi ve yumuşak hale, kapakların altından akan izler, top ağızlarında yanık, karında yağ
    prc2 = down(F1_PRC)
    dk = np.clip(np.maximum(cav2 * 1.2, 0.85 * groove2 * np.clip(1 - 2 * prc2, 0, 1)), 0, 1)
    phl = np.clip(prc2 * 1.6, 0, 1)
    for _ in range(3):
        phl = (phl + np.roll(phl, 1, 0) + np.roll(phl, -1, 0) + np.roll(phl, 1, 1) + np.roll(phl, -1, 1)) / 5
    hal = np.clip(cav2 * 1.5, 0, 1)
    for _ in range(7):
        hal = (hal + np.roll(hal, 1, 0) + np.roll(hal, -1, 0) + np.roll(hal, 1, 1) + np.roll(hal, -1, 1)) / 5
    lek = np.clip((fbm(x2 * 1.9 + 8, y2 * 1.9, z2 * 1.9, 3) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x4A4136)
    boyali = np.clip(BOYA2, 0, 1)
    col = kr_(np.clip(hal * 1.3, 0, 1) * (0.2 + 0.4 * lek) * (gov * 1.0 + 0.6 * (knt | tp2) + 0.55 * fin2) * (1 - 0.5 * boyali), KAH * 1.6)
    col = kr_(np.clip(phl * 1.5, 0, 1) * (0.12 + 0.3 * lek) * cov2 * (1 - 0.4 * boyali), KAH * 1.5)
    col = kr_(dk * (0.4 + 0.32 * lek) * cov2, KAH)
    ab = knt | tp2 | tkp2
    kzl = boyali * (col[..., 0] > 2.4 * col[..., 1])
    col = kr_(np.clip(phl * 1.8, 0, 1) * (0.26 + 0.3 * lek) * ab, lin(0x77665C))
    col = kr_(np.clip(prc2 * 1.4, 0, 1) * np.where(ab, 0.85, np.where(kzl > 0.5, 0.4, 0.42 + 0.3 * lek)) * cov2, np.where((ab | (kzl > 0.5))[..., None], lin(0xDEDAD0), KAH * 0.85))
    # Akıntı: kapak ve sırt dikişinin altından aşağı incelen dikey izler
    ak = fbm(z2 * 21, y2 * 1.1, yan2 * 5 + 3, 3)
    ince = np.clip((ak - 0.5) / 0.16, 0, 1)
    iz_ = np.zeros_like(y2)
    yat_ = np.where(D2 < 2.43, yaz_, 0.285)
    for s_, d0, d1, y0, y1 in F1_KAPAK + [(0, 5.4, 9.6, 0, None), (0, 9.65, 13.0, 0, None), (0, 0.8, 4.46, 0, -0.02)]:
        ust_ = (sirt if y1 is None else y0 if y1 > 0 else yat_)
        boy = 0.34 if y1 is not None else 0.5
        iz_ = np.maximum(iz_, ((s_ == 0) | (yan2 * s_ > 0)) * kn_(D2, d0, d1, 0.02) * (y2 < ust_) * np.clip(1 - (ust_ - y2) / boy, 0, 1) ** 1.3)
    col = kr_(iz_ * ince * 0.46 * ynl * (1 - 0.6 * boyali), lin(0x635644))
    # Çerçeve dikişlerinin iki yanında yukarıdan aşağı koyu bulaşık (burunda belirgin)
    sm = np.zeros_like(y2)
    for d0, g in ((1.17, 0.8), (1.595, 0.4), (2.06, 0.75), (2.43, 0.9), (3.37, 0.5), (4.48, 0.8), (5.38, 0.75), (9.63, 0.6), (10.83, 0.7), (11.5, 0.6), (12.3, 0.7), (12.99, 0.5)):
        sm = np.maximum(sm, g * np.exp(-(np.abs(D2 - d0 - 0.012) / 0.05) ** 1.5))
    sm = sm * np.clip((fbm(x2 * 2.6 + 9, y2 * 1.7, D2 * 3.1, 4) - 0.42) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(z2 * 26, y2 * 2.2, yan2 * 3 + 1, 3), 0, 1)
    col = kr_(sm * 0.62 * gov * (1 - 0.6 * boyali), lin(0x544A3E))
    # Yıkama ve silme: geniş, yumuşak koyu bulutlar altta
    altm = gov * np.clip((-0.1 - y2) / 0.5, 0, 1)
    col = kr_(altm * (0.16 + 0.34 * np.clip((fbm(x2 * 1.4, y2 * 1.4, z2 * 0.5 + 6, 4) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyali), lin(0x5C564E))
    # Top ağızları: dört M39'un isi arkaya akar
    yan = np.zeros_like(y2)
    for x0, y0 in ((0.325, None), (None, -0.38)):
        b_ = 5.62 - z2
        e_ = np.abs(ax2 - x0) if x0 else np.abs(y2 - y0)
        yer = (ny2 < -0.55) if x0 else (nx2 * yan2 > 0.35)
        gn = 0.05 + 0.075 * np.clip(b_ / 1.1, 0, 1)
        yan = np.maximum(yan, gov * yer * np.clip((b_ + 0.2) / 0.12, 0, 1) * np.clip(1 - b_ / 1.35, 0, 1) ** 1.2 * np.exp(-(e_ / gn) ** 2))
    yan = np.clip(yan * (0.55 + 1.1 * fbm(x2 * 9, y2 * 9, z2 * 1.4, 3)), 0, 1)
    col = kr_(yan * 0.85, lin(0x211E1B))
    # Karında yağ ve hidrolik izleri (takım yuvalarının ve hava freninin ardında), kanat altında yuvanın arkası
    ya = np.clip((fbm(x2 * 13, y2 * 13, z2 * 0.7, 3) - 0.44) / 0.2, 0, 1)
    ym = gov * (ny2 < -0.45) * np.maximum.reduce([np.clip(1 - np.abs(D2 - d0 - 0.7) / 0.9, 0, 1) * np.exp(-(ax2 / w0) ** 2) for d0, w0 in ((4.65, 0.2), (6.7, 0.4), (8.8, 0.5), (10.2, 0.45), (11.6, 0.4))])
    col = kr_(ym * ya * 0.6, lin(0x3A3026))
    ym = knt * (ny2 < -0.3) * kn_(ax2, 0.95, 1.95, 0.1) * np.clip((-0.86 - z2) / 0.05, 0, 1) * np.clip(1 - (-0.86 - z2) / 1.4, 0, 1)
    col = kr_(ym * ya * 0.45, lin(0x3A3026))
    # Kumanda menteşelerinin ve yarığın ardında üstte ince koyu izler
    ym = knt * np.clip((xc_2(ax2, z2) - 0.74) / 0.02, 0, 1) * np.clip((fbm(x2 * 24, y2, z2 * 0.8, 3) - 0.52) / 0.12, 0, 1)
    col = kr_(ym * 0.1, KAH * 1.5)
    for x0 in (2.6, 3.44, 4.1):
        # Menteşe yerleri: sarımsı kahve bağlantı, arkasında ince koyu akıntı
        hz = np.interp(x0, WR[:, 0], WR[:, 2]) - 0.74 * np.interp(x0, WR[:, 0], WR[:, 3])
        gr = hz - z2
        iz2 = np.exp(-((ax2 - x0 - 0.01 * np.sin(gr * 9)) / (0.011 + 0.012 * np.clip(gr, 0, 1))) ** 2) * np.clip(gr / 0.02, 0, 1) * np.clip(1 - gr / 0.45, 0, 1)
        col = kr_(knt * iz2 * 0.6, KAH * 0.8)
        col = kr_(knt * (ny2 > 0.3) * kn_(ax2, x0 - 0.055, x0 + 0.055) * kn_(gr + 0.5 * (ax2 - x0), -0.018, 0.014) * 0.8, lin(0x7C6E3C))
    # Dökülme: boyalı kuşakların kenarında, perçinlerde ve hücum kenarında altındaki metal görünür
    hx = fbm(x2 * 30 + 5, y2 * 30, z2 * 30, 3)
    ken = np.clip((np.abs(vl2 - 0.03 - z2) < 0.09) * fin2 + kn_(D2, 0.1, 0.22, 0.02) * gov, 0, 1)
    dok = boyali * (hx > 0.87 - 0.2 * ken - 0.07 * np.clip(dk, 0, 1)) * (kp < 0.5) * ~((D2 > 5.6) & (D2 < 6.2))
    col = kr_(dok * 0.85, met * 0.92)
    BOYA2 = BOYA2 * (1 - dok)
    # İnce çizikler: kapakların çevresinde açık renkli
    cx = np.clip((fbm(x2 * 60, y2 * 60, z2 * 5, 2) - 0.72) / 0.05, 0, 1) * np.clip(hal * 3, 0, 1) * (1 - boyali)
    col = col * (1 + 0.18 * cx[..., None])

if ADIM == 'parlaklik':
    # Cila levhadan levhaya ve bulut bulut değişir; kirli yer ve menevişli bölge mat, boya yarı mat
    pr = 0.74 + 0.16 * (p2 - 0.5) + 0.3 * b1 + 0.16 * b2
    pr = np.where(knt | tp2, 0.6 + 0.08 * (pk - 0.5) + 0.26 * b1 + 0.14 * b2 + 0.1 * iz, pr)
    pr = np.where(fin2, 0.62 + 0.2 * b1 + 0.12 * b2, pr)
    pr = pr * (1 - 0.22 * isi) * (1 - 0.35 * np.clip(hal * 1.6, 0, 1) * lek) * (1 - 0.4 * dk) * (1 - 0.7 * yan) * (1 - 0.35 * altm)
    spec = np.clip(np.where(cov2, pr, spec), 0.05, 0.86)
    PAINT2 = np.clip(BOYA2, 0, 1) * cov2
