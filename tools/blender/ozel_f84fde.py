# Batı Almanya'nın F-84F'i (Luftwaffe, 1957'den): çıplak metal, üstünde kullanıcının beş görselindeki süslemeler (köpekbalığı ağzı ve göz,
# zeytin yeşili burun üstü, siyah sırt levhaları, iki kırmızı halka, kırmızı uçlar ve flap dipleri, kuyrukta bayrak, bumerang, yıldızlar ve
# çizgiler). Geometri, doku yerleşimi, bölgeler ve dikişler ABD'nin F-84F'iyle bir: 'uv' ve 'bolge' adımları ozel_f84f.py'den okunur (kendi
# adımları doku.py'nin ADIM sırasıyla: dikis, son, parlaklik, golge). Metalin işlenişi ozel_f104.py ve ozel_f100.py'nin onaylanan reçetesi.
# Süsler (kırmızı uçlar, halkalar, flap dipleri, ağız, göz, bumerang, yıldızlar, dümen çizgileri) yalnız DOKU_SUS=1 ile çizilir: o boya oyunda
# ayrı bir görünümdür (skins.ts 'boya'); uçağın kendi boyası süssüzdür. İkisinin geometrisi, doku yerleşimi ve kabartması aynıdır.
# Haçları gölgelendirici çizer (models.ts 'f84fde': markZ, wingMark). Yerler model ekseninde (m), çiftler [z, öteki]: yanda y, kanatta |x|.
_yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ozel_f84f.py')
if ADIM == 'uv' or ADIM == 'bolge':
    exec(compile(open(_yol, encoding='utf-8').read(), _yol, 'exec'), globals())

if ADIM == 'bolge':
    # Sırtta iki enine dikiş siyah levhanın kenarında biter (ABD boyasında altında kalıyordu); ağzın köşesindeki vidalı kapak
    for n_, (yz_, pts_, k_) in enumerate(SF_CIZ):
        for z_, v_ in ((-0.2, 0.38), (-1.44, 0.322)):
            if yz_ == 'T' and pts_[0] == (z_, 0.42):
                SF_CIZ[n_] = (yz_, [(z_, v_), (z_, -v_)], k_)
    kap('Y', ('k', 4.1, 4.23, -0.472, -0.368, 0.006), 0.0, vida=0.036, ic=0.013, r=0.0032)

if ADIM == 'dikis':
    # Dikiş, perçin ve kapaklar ozel_f84f.py'nin ölçülen yerlerinde; üstüne sacın kalınlığı: çizgi boyadan değil ışıktan okunur
    H[...] = 0
    cav[...] = 0
    ci4 = np.flatnonzero(cover)
    d4 = [a_.reshape(-1)[ci4] for a_ in (x, y, z, nx, ny, nz)]
    m4 = {k_: v_.reshape(-1)[ci4] for k_, v_ in sf_m.items()}
    Y4 = sf_yuzler(*d4, **m4)
    for a_ in Y4.values():
        a_.g, a_.b, a_.e = (np.zeros(len(a_.i), np.float32) for _ in range(3))
    for yz_, pts_, k_ in SF_CIZ:
        k0_, per_, vd_ = k_.get('k', 1.0), k_.get('per', 0), k_.get('vida', 0)
        # Perçin sırası sacı içeri çeker: iki yanında sığ çukur. Motor bölmesinin ve sağ yanın sık sıralarında çukurlar birleşir, silik kalır
        sik_ = k0_ == 0 and (k_.get('kir', 1.0) == 0.5 or (per_ == 0.042 and -1.06 < pts_[0][0] < -0.5))
        cek_ = 0.18 if sik_ else 0.85 * min(1.0, k_.get('kir', 1.0) + 0.1)
        of_ = float(np.mean(k_.get('offs', (-0.017, 0.017)) if per_ else k_.get('voff', (-0.02,))))
        for ad_ in sf_yuz(yz_):
            a_ = Y4[ad_]
            # Perçin başları resimlerdeki gibi silik; vidalar belirgin kalır
            a_.cizgi(pts_, **({**k_, 'kir': 0.55 * k_.get('kir', 1.0)} if per_ and not vd_ else k_))
            for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=0.08)
                if per_ or vd_:
                    a_.g[j] = np.minimum(a_.g[j], -0.00042 * cek_ * np.exp(-((d - of_) / 0.017) ** 2) * m)
                if k0_ < 0.5:
                    continue
                # Birleşimde öndeki ya da üstteki sac ötekinin üstüne biner (b yükseklik); e kenarın sırtı, boya ilk orada aşınır
                tu, tv = p1_[0] - p0_[0], p1_[1] - p0_[1]
                q_ = d * ((1 if tv > 0 else -1) if abs(tv) > abs(tu) else (-1 if tu > 0 else 1))
                a_.b[j] = np.maximum(a_.b[j], 0.0009 * m * np.clip(q_ / 0.005, 0, 1) * np.clip(1 - q_ / 0.07, 0, 1) ** 1.5)
                a_.e[j] = np.maximum(a_.e[j], m * np.clip(1 - np.abs(q_ - 0.009) / 0.009, 0, 1))
    for yz_, sk_, _, k_ in SF_KAP:
        for ad_ in sf_yuz(yz_):
            a_ = Y4[ad_]
            a_.kapak(sk_, **k_)
            if k_.get('k', 1.0) < 0.5:
                continue
            # Vidalı kapak gövdeden ~1 mm kalkık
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
    # Çerçeveler arasında kaplama hafif dalgalı: parlama düz plastik gibi kaymasın
    h4 += g4 + b4 + (0.0010 * (fbm(d4[0] * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5)).astype(np.float32) * ~(m4['kan'] | m4['yat'])
    H.reshape(-1)[ci4], cav.reshape(-1)[ci4] = h4, c4
    PER, CEK, KEN = (np.zeros((RES, RES), np.float32) for _ in range(3))  # perçin izi, perçin sırasının çukuru, levha kenarı
    PER.reshape(-1)[ci4], CEK.reshape(-1)[ci4], KEN.reshape(-1)[ci4] = p4, np.clip(-g4 / 0.00042, 0, 1.5), e4
    del h4, g4, c4, p4, b4, e4, d4, m4
    # Sac dikişe yaklaşırken hafifçe içe döner, perçinin çevresi çukurlaşır (4K karoda adım iki kat: aynı boy)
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
    SUS = 1.0 if os.environ.get('DOKU_SUS') == '1' else 0.0  # süslü boya mı
    P2, C2, E2 = down(PER), down(CEK), down(KEN)
    del PER, CEK, KEN
    ci2 = np.flatnonzero(cov2)
    f1_ = lambda a_: a_.reshape(-1)[ci2]
    X, Y, Z, NX, NY, NZ2 = (f1_(a_) for a_ in (x2, y2, z2, nx2, ny2, nz2))
    A, YAN = np.abs(X), np.sign(X)
    M = {k_: f1_(down(v_.astype(np.float32))) > 0.5 for k_, v_ in sf_m.items()}
    F = sf_yuzler(X, Y, Z, NX, NY, NZ2, **M)
    gov, kan, yat, dik, kapak = (M[a_] for a_ in ('gov', 'kan', 'yat', 'dik', 'kapak'))
    kuy, kanU, kanA = kan | yat, kan & (NY > 0), kan & (NY <= 0)
    rb_ = np.hypot(X, Y - 0.03)
    dud_ic = gov & (Z > 5.38) & (NX * X + NY * (Y + 0.03) < -0.02)  # hava girişi dudağının iç yüzü
    boru = gov & (Z < -5.3) & (rb_ < 0.37) & (NX * X + NY * (Y - 0.03) < -0.03)  # egzoz borusunun içi
    gvd = gov & ~boru
    YK = max(0.003, 0.78 * TXO)  # boya kenarının yumuşaklığı: ~1,5 piksel
    N_ = len(X)

    def yum(q):
        q = np.clip(q, 0, 1)
        return q * q * (3 - 2 * q)

    def orta(sd, yk=None):
        # Şeklin kenarı: içeride 1, dışarıda 0
        return np.clip(0.5 - sd / (2 * (yk or YK)), 0, 1)

    def g_(f, oy=0.0, okt=3):
        # Gürültü: f = (x, y, z) sıklığı (1/m)
        return fbm(X * f[0] + oy, Y * f[1] + 1.7 * oy, Z * f[2] + 0.6 * oy, okt).astype(np.float32)

    def ara(q, pts):
        # Kırık çizgi: q'ya göre ikinci değer
        pts = sorted(pts)
        return np.interp(q, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)

    def renk_(q, tab):
        tab = sorted(tab)
        c_ = np.stack([lin(t_[1]) for t_ in tab])
        return np.stack([np.interp(q, [t_[0] for t_ in tab], c_[:, i_]) for i_ in range(3)], -1).astype(np.float32)

    def boya(m, renk):
        K[...] = K * (1 - m[:, None]) + renk * m[:, None]

    def bas(a_, j, m, renk, mix=1.0):
        i, w = a_.i[j], (m * mix)[:, None]
        K[i] = K[i] * (1 - w) + renk * w

    def sekil_m(yuz, sk, ic=0.0, yk=None, suz=None):
        # Şeklin içi, bütün piksellerde 0–1 (ic: içeri çekme, m)
        m = np.zeros(N_, np.float32)
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            i = F[ad_].i[j]
            m[i] = np.maximum(m[i], orta(sd + ic, yk))
        return m if suz is None else m * suz

    def cerceve_m(yuz, sk, gen, ic=0.0, suz=None):
        # Şeklin kenarı boyunca çizgi (gen: kalınlık)
        m = np.zeros(N_, np.float32)
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            i = F[ad_].i[j]
            m[i] = np.maximum(m[i], orta(np.abs(sd + ic) - gen / 2))
        return m if suz is None else m * suz

    def serit_m(yuz, pts, gen):
        m = np.zeros(N_, np.float32)
        for ad_ in sf_yuz(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, ic_ = F[ad_].dogru(p0_, p1_, pay=gen + 0.03)
                i = F[ad_].i[j]
                m[i] = np.maximum(m[i], orta(np.abs(d) - gen / 2) * ic_)
        return m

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

    ISR = np.zeros(N_, np.float32)  # yazı: üstünde perçin başları ovulup açılmış

    def yazi_(yuz, png, z0, v0, w, h, renk, mix=0.94, asin=0.25):
        # Yan yüzde bakana göre soldan sağa; asin: yer yer solmuş
        for ad_ in sf_yuz(yuz):
            a_ = F[ad_]
            j = a_.sec(z0 - w / 2 - 0.01, z0 + w / 2 + 0.01, v0 - h / 2 - 0.01, v0 + h / 2 + 0.01)
            i = a_.i[j]
            U = (-1 if ad_[-1] == 'R' else 1) * (z0 - a_.u[j]) / w + 0.5
            sol_ = (1 - asin * np.clip((0.6 * n_in[i] + 0.4 * n_to[i] - 0.5) / 0.12, 0, 1)) * (1 - min(1.0, 2.2 * asin) * asinm[i]) * np.where(pul_[i], 1 - min(0.8, 1.8 * asin), 1)
            t_ = maske(png, U, (a_.v[j] - v0) / h + 0.5, w, h) * sol_
            bas(a_, j, t_, renk * (1 + 0.16 * (n_or[i] - 0.5))[:, None], mix)
            BOY[i] = np.maximum(BOY[i], t_ * mix)
            ISR[i] = np.maximum(ISR[i], t_)

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.8):
        # Okunmayacak kadar küçük talimat yazısı: harfler arasında koyuluk farkı, sözcükler arasında boşluk
        for ad_ in sf_yuz(yuz):
            a_ = F[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), v0 - h, v0 + h)
            q_ = a_.u[j] / (0.72 * h)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2, 0.004) * np.where(q < 0.17, 0.05, 0.55 + 0.45 * q) * (0.8 + 0.2 * np.cos(2 * np.pi * (q_ - hc - 0.5))), renk, mix)

    n_ge, n_bu, n_ta = g_((0.55, 0.8, 0.55), 2), g_((1.6, 1.9, 1.2), 9), g_((1.1, 1.5, 0.9), 21)
    n_or, n_in, n_to = g_((5, 5, 4), 1), g_((21, 21, 17), 4), g_((52, 52, 44), 13, 2)
    PX = max(1, int(round(0.0068 / TXO)))  # 4K dokuda bulanıklık adımı iki piksel: hale metrede aynı kalır

    def bula(a_, n):
        for p_ in [1] * (PX > 1) + [PX] * n:
            a_ = (a_ + np.roll(a_, p_, 0) + np.roll(a_, -p_, 0) + np.roll(a_, p_, 1) + np.roll(a_, -p_, 1)) / 5
        return a_

    cv, pr, cek = f1_(cav2), f1_(P2), f1_(C2)  # dikiş, perçin, perçin sırasının çukuru
    halo, hal2, ken = f1_(bula(cav2, 7)), f1_(bula(P2, 3)), np.clip(f1_(bula(E2, 4)) * 2.0, 0, 1.3)  # dikişin ve perçinin çevresi, levha kenarı
    lek = np.clip((g_((1.9, 1.9, 1.9), 8) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x4A4136)
    # Boya ve yazı levha kenarında ve perçin başında aşınır (yapıştırma gibi durmasın)
    asinm = np.clip(0.75 * np.clip(pr * 1.6, 0, 1) + np.clip(ken * 1.4, 0, 1) * np.clip((g_((38, 38, 38), 2) - 0.53) / 0.06, 0, 1), 0, 1)
    pul_ = g_((34, 34, 34), 7) > 0.74
    # Metalin gürültüleri: bulut bulut donukluk, haddeleme çizgileri, yanlarda yukarıdan aşağı yumuşak kolonlar
    b1, b2 = fbm(X * 1.1 + 4, Y * 1.1, Z * 0.9, 4).astype(np.float32) - 0.5, fbm(X * 3.6, Y * 3.6 + 7, Z * 3.6, 3).astype(np.float32) - 0.5
    cz = fbm(X * 2.0, Y * 2.0, Z * 44, 2).astype(np.float32) - 0.5
    kol = (fbm(Z * 7.5 + 3, Y * 0.55, YAN * 4 + 1, 3).astype(np.float32) - 0.5) * np.clip(1.25 - np.abs(NY) * 1.3, 0, 1)
    iz = fbm(X * 11, Y * 3, Z * 0.55, 3).astype(np.float32) - 0.5  # kanatta uçuş yönünde izler
    BOY = np.zeros(N_, np.float32)  # boyalı yer (gölgelendiricide metal sayılmaz)

    def boyali(m, renk, solma=1.0):
        # Boyalı yer: renk solar; perçin başı ve levha kenarı aşağıda aşınır
        m = np.clip(m, 0, 1).astype(np.float32)
        r_ = renk if np.ndim(renk) == 2 else renk[None]
        boya(m, r_ * (1 + solma * (0.10 * b1 + 0.09 * b2 + 0.07 * (n_or - 0.5) + 0.05 * (n_in - 0.5)))[:, None])
        BOY[...] = np.maximum(BOY * (1 - m), m)

    # ---- Haçların yeri (gölgelendirici çizer): siyah kollarda perçin başları ovulmuş, seyrek dökülmüş
    SIY_A, ARMA = np.zeros(N_, bool), np.zeros(N_, bool)
    for m_, q1, q2 in ((gvd & (np.abs(NX) > 0.3), (Z + 3.41) / 0.36, Y / 0.36), (kan & (np.abs(NY) > 0.3), (A - 4.21) / 0.4, (Z + 2.04) / 0.4)):
        a1, a2 = np.abs(q1), np.abs(q2)
        k1, k2 = 0.2 + 0.23 * a1 * a1, 0.2 + 0.23 * a2 * a2
        SIY_A |= m_ & (np.minimum(np.maximum(a1 - 1, a2 - k1), np.maximum(a2 - 1, a1 - k2)) < 0)
        ARMA |= m_ & (np.minimum(np.maximum(a1 - 1, a2 - k1 - 0.095), np.maximum(a2 - 1, a1 - k2 - 0.095)) < 0)

    # ---- Levhalar: gerçek dikişlerin arası (ozel_f84f.py'deki hücreler); h_ açıklık, hr_ sıcaklık payı
    yn_ = YAN.astype(np.int64)
    iz_ = np.searchsorted([-7.3, -5.49, -4.27, -3.45, -2.53, -1.7, -1.08, -0.45, 0.35, 1.03, 1.78, 1.95, 2.6, 3.28, 3.48, 4.18, 4.605, 4.77, 5.3], Z)
    y_es = np.interp(Z, [-5.5, -4.2, -3.45, -2.54, -2.53, -2.02, -1.42, -0.45, 1.5, 3.4, 5.3], [0.405, 0.42, 0.475, 0.537, 0.494, 0.546, 0.594, 0.655, 0.675, 0.69, 0.4])
    y_or = np.interp(Z, [-5.5, -2.56, -1.4, -0.5, 0.1, 0.8, 1.87, 3.3, 4.2, 4.95, 5.26], [0.045, 0.058, -0.12, -0.02, 0.02, 0.07, 0.085, 0.09, 0.175, 0.255, 0.225])
    y_al = np.interp(Z, [-5.5, -4.2, -1.7, -0.4, 0.8, 1.78, 3.4, 5.3], [-0.35, -0.39, -0.45, -0.42, -0.36, -0.31, -0.38, -0.45])
    iy_ = (Y > y_es).astype(np.int64) + (Y > y_or) + (Y > y_al)
    ys_ = yn_ * (iy_ != 0) * (iy_ != 3)
    h_, hr_ = hash3(iz_ + 11, iy_ + 3, ys_ + 5).astype(np.float32), hash3(iz_ + 211, iy_ + 13, ys_ + 25).astype(np.float32)
    d_on = Z - np.interp(A, [0.6] + [p_[1] for p_ in SF_ONK], [0.88] + [p_[0] for p_ in SF_ONK])
    d_ar = Z - np.interp(A, [0.6] + [p_[1] for p_ in SF_ARK + SF_ARD], [-0.12] + [p_[0] for p_ in SF_ARK + SF_ARD])
    d_me = Z + 0.1757 + 0.6557 * A
    ik_ = (d_on > 0).astype(np.int64) + (d_ar > 0) + (d_me > 0)
    s_ku = A - 0.79 * (Z + 0.868)
    ix_ = np.where(ik_ == 2, (A > 1.03 + 0.406 * (Z + 0.36)).astype(np.int64) + (A > 0.86) + (s_ku > 2.62) + (s_ku > 3.518) + (s_ku > 5.92), np.where(
        ik_ == 3, np.searchsorted([0.76, 1.72, 2.42, 2.95, 3.72, 4.58], A), np.where(ik_ == 1, (A > 0.86).astype(np.int64) + (s_ku > 3.518), np.searchsorted([0.7, 2.65], A))))
    z_yk, s_yk = -4.96 - 0.8378 * (A - 0.18), A - 0.838 * Z
    iy_k = np.where(A > 2.03, 1, np.where(Z > z_yk, 2, np.where(Z > z_yk - 0.5, 3 + (s_yk > 6.728), 5 + np.searchsorted([4.449 + 1.702 * q_ for q_ in (0.43, 0.68, 0.84, 1.12, 1.4, 1.73)], s_yk))))
    yz_h = yn_ + 2 * (NY > 0)
    d_k1 = Z - np.interp(Y, [0.9, 1.37, 2.71], [-4.78, -5.2, -6.42])
    d_k2 = Z - np.interp(Y, [0.45, 1.1, 2.65], [-5.5, -5.96, -6.78])
    id_ = (d_k1 > 0).astype(np.int64) + (d_k2 > 0)
    h_ = np.where(kan, hash3(ix_ + 21, ik_ + 7, yz_h), np.where(yat, hash3(iy_k + 51, iy_k * 0 + 3, yz_h), np.where(dik, np.choose(id_, [0.2, 0.7, 0.45]), h_))).astype(np.float32)
    hr_ = np.where(kan, hash3(ix_ + 61, ik_ + 9, yz_h), np.where(yat, hash3(iy_k + 71, iy_k * 0 + 5, yz_h), np.where(dik, np.choose(id_, [0.6, 0.7, 0.3]), hr_))).astype(np.float32)

    # ---- Çıplak metal: gövde sıcak ve açık gümüş, kanat ve yatay kuyruk mat mavimsi alüminyum, dikey kuyruk en açığı
    onb = np.interp(Z, [-1.0, 1.5, 3.0], [1.0, 0.85, 0.7]).astype(np.float32)  # burunda düşey izler silik (sık bant oluklu sac gibi duruyor)
    K = renk_(Z, [(5.6, 0xA6A4A0), (4.6, 0xA3A19D), (3.3, 0xA19F9A), (1.8, 0xA5A39F), (-0.45, 0xAAA8A4), (-2.5, 0xABA9A5), (-4.27, 0xA7A49F), (-5.1, 0x9F9B95), (-5.49, 0x959089), (-6.07, 0x8C867F)])
    K = K * (1 + 0.15 * (h_ - 0.5) + 0.15 * b1 + 0.11 * b2 + 0.07 * cz + 0.11 * onb * kol)[:, None]
    # Yanların altı daha donuk ve kirli: resimlerde metal yukarıdan aşağı koyulaşır
    K = K * (1 - (0.14 * yum((0.28 - Y) / 0.62) * gov)[:, None] * np.array([0.80, 1.0, 1.28], np.float32))
    K = K * (1 + (0.05 * (hr_ - 0.45) + 0.05 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
    SIC = np.array([1, 0, -1], np.float32)
    K = np.where(kuy[:, None], lin(0x95979A) * (1 + 0.07 * (h_ - 0.5) + 0.07 * b1 + 0.09 * b2 + 0.10 * iz)[:, None] * (1 + (0.03 * (hr_ - 0.5) + 0.08 * b2)[:, None] * SIC), K)
    K = np.where(dik[:, None], lin(0xCBC8C2) * (1 + 0.08 * (h_ - 0.5) + 0.12 * b1 + 0.09 * b2 + 0.10 * iz)[:, None] * (1 + (0.04 * (hr_ - 0.4) + 0.07 * b2)[:, None] * SIC), K)
    # Sırtın tepesi daha cilalı ve açık
    K *= (1 + 0.05 * gvd * np.clip((NY - 0.5) / 0.3, 0, 1) * (Z < 0.8))[:, None]
    # Kapaklar kendi tonunda (değiştirilmiş levha)
    for yz_, sk_, ton_, _ in SF_KAP:
        if ton_:
            K *= (1 + 1.2 * ton_ * sekil_m(yz_, sk_))[:, None]
    # Ana birleşimin açık şeridi
    K *= (1 + 0.12 * sekil_m('G', ('c', [(-0.42, 0.64), (-0.43, 0.5), (-0.39, 0.36), (-0.378, 0.25), (-0.395, 0.15), (-0.435, 0.07), (-0.435, -0.04), (-0.476, -0.04), (-0.476, 0.64)])))[:, None]
    fir_ = (1 + 0.16 * b1 + 0.13 * b2 + 0.12 * cz + 0.10 * (n_or - 0.5))[:, None]
    # Namluların çeliği: burunda mavimsi koyu levha, kanat kökünde kahveye çalan koyu levha (altı isli)
    boya(sekil_m('Y', ('c', SF_SILAH), 0, 0.004) * 0.92, lin(0x5E656F) * fir_)
    boya(sekil_m('K', ('c', SF_KOK), 0, 0.004) * 0.9, renk_(Y + 0.05 * (n_or - 0.5), [(-0.29, 0x564D44), (-0.18, 0x675F54), (-0.06, 0x7A736B), (0.07, 0x89847C)]) * fir_)
    # Kanat kökünde hücum kenarının kaplaması
    boya(orta(1.97 - Z, 0.005) * orta(A - 0.87, 0.005) * orta(0.60 - A, 0.006) * (Y < 0.0) * (kan | gov) * (Z < 2.45) * 0.8, lin(0x858B93) * fir_)
    # Hava frenleri: kendi kaplaması; vidaların başı parlak, çevresi kirli
    fr_ = f1_(down(sf_fren.astype(np.float32))) * orta(np.abs(Z + 2.14) - 0.42)
    boya(fr_, renk_(Y + 0.05 * (n_ta - 0.5), [(-0.38, 0x756C62), (-0.2, 0x867F77), (0.0, 0x9B9792), (0.15, 0x9B9A99), (0.31, 0x8A9099)]) * fir_)
    SF_FRV = [(-1.823, 0.27), (-1.928, 0.27), (-2.028, 0.265), (-2.132, 0.265), (-2.232, 0.26), (-2.332, 0.26), (-2.432, 0.255), (-2.528, 0.255), (-1.845, 0.166), (-1.932, 0.166), (-2.041, 0.166),
              (-2.171, 0.166), (-2.406, 0.166), (-2.528, 0.166), (-2.319, 0.118), (-1.85, 0.083), (-2.015, 0.031), (-2.054, 0.066), (-2.419, 0.066), (-2.528, 0.066), (-1.858, 0.009), (-2.11, 0.001),
              (-2.167, 0.018), (-2.215, 0.001), (-2.315, -0.021), (-2.363, 0.009), (-1.967, -0.047), (-2.054, -0.047), (-2.132, -0.047), (-2.237, -0.047), (-2.415, -0.047), (-2.523, -0.047),
              (-1.863, -0.073), (-1.867, -0.152), (-1.971, -0.13), (-2.232, -0.13), (-2.315, -0.091), (-2.315, -0.16), (-2.406, -0.125), (-2.502, -0.152), (-1.863, -0.225), (-1.95, -0.225),
              (-2.041, -0.225), (-2.137, -0.212), (-2.25, -0.204), (-2.432, -0.208), (-2.523, -0.199), (-2.11, -0.26), (-2.21, -0.256), (-2.315, -0.256), (-2.402, -0.252), (-2.467, -0.256),
              (-1.937, -0.291), (-2.163, -0.295), (-2.437, -0.308), (-2.523, -0.308)]
    for z0_, y0_ in SF_FRV:
        for ad_ in ('YL', 'YR'):
            j, sd, _, _ = F[ad_].daire(z0_, y0_, 0.0066, 0.03)
            i = F[ad_].i[j]
            K[i] *= (1 - 0.34 * np.clip(1 - sd / 0.016, 0, 1) * fr_[i])[:, None]
            bas(F[ad_], j, orta(sd, 0.004) * fr_[i], lin(0xCFCCC5), 0.6)

    # ---- Kuyruk borusu: ısı görmüş çelik. Üstü mavi-mor, ortası is karası kahve, altı boz; çevre boyunca bantlar, arka ucu yanık
    is_ = orta(Z + 5.492, 0.003) * gov * (rb_ < np.where(Z > -5.605, 0.376, 0.353)) * (1 - orta(np.maximum(-5.63 - Z + 0.25 * (Y - 0.27), 0.27 - Y), 0.003))
    sy_ = (Y - 0.03) / np.maximum(rb_, 0.1) + 0.24 * (n_ta - 0.5)
    bo_ = renk_(sy_, [(-0.9, 0x938A7E), (-0.5, 0x837A6F), (-0.1, 0x6A615A), (0.2, 0x726B66), (0.5, 0x787472), (0.75, 0x736F6E), (0.97, 0x6D6A6A)])
    bo_ = bo_ * (1 + 0.16 * np.exp(-((Z + 5.78) / 0.07) ** 2) - 0.12 * np.exp(-((Z + 5.68) / 0.035) ** 2))[:, None]
    mo_ = (np.clip((-5.82 - Z) / 0.14, 0, 1) * np.clip((sy_ + 0.5) / 0.9, 0, 1) * 0.42)[:, None]
    bo_ = bo_ * (1 - mo_) + lin(0x6C6478) * mo_
    ban_ = fbm(Z * 34, (Y - 0.03) * 1.3 + 4 * YAN, Z * 0 + 1, 3).astype(np.float32)
    bo_ = bo_ * (0.95 + 0.55 * (ban_ - 0.45) + 0.2 * (n_or - 0.5))[:, None]
    bo_ = bo_ * (1 - 0.34 * np.exp(-((Y + 0.02) / 0.1) ** 2) * np.clip((Z + 5.98) / 0.2, 0, 1) * (0.55 + 0.7 * n_or))[:, None]
    bo_ = bo_ * (1 - 0.34 * np.clip((-5.95 - Z) / 0.1, 0, 1) * (0.5 + 0.9 * n_or))[:, None]
    ag_ = np.clip((-6.052 - Z) / 0.008, 0, 1)[:, None]
    boya(is_, bo_ * (1 - 0.85 * ag_) + lin(0x1C1A19) * 0.85 * ag_)
    # Borunun önünde ısının solan izi; karın çıkıntısının arka ucu pembemsi kahve
    boya(0.42 * gvd * (1 - is_) * np.clip((-4.7 - Z) / 0.78, 0, 1) ** 1.3 * np.clip(0.45 + 2.0 * (g_((3, 2, 6), 17) - 0.4), 0, 1), lin(0x7E7367)[None])
    ko_ = np.clip((-5.32 - Z) / 0.1, 0, 1) * gov * (A < 0.14) * (Y < -0.29) * (1 - is_)
    K *= 1 - (1 - np.array([0.88, 0.80, 0.74], np.float32)) * ko_[:, None]
    boya(boru * 0.95, lin(0x2A2622) * (1 + 0.5 * b2)[:, None])

    # ---- Takım kapaklarının dış yüzü: burunda açık gri, ana bacakta lekeli donuk alüminyum
    kb_, ka_ = kapak & (Z > 3), kapak & (Z < 1)
    K = np.where(kb_[:, None], lin(0xABA9A4) * (1 + 0.10 * b1 + 0.09 * b2 + 0.07 * cz)[:, None], K)
    K = np.where(ka_[:, None], lin(0x929493) * (1 + 0.12 * b1 + 0.14 * b2 + 0.42 * (g_((7, 7, 7), 31, 4) - 0.5))[:, None], K)

    # ---- Boyalar: zeytin yeşili burun üstü, siyah sırt levhaları, krem kuyruk başlığı, kırmızı işaretler
    KIRMIZI, BEYAZ, SARI, KREM, YAZI = lin(0xB42625), lin(0xDEDBD0), lin(0xD1A42A), lin(0xD6D3C4), lin(0x2D2924)
    ZEYTIN, SIYAH = lin(0x777053), lin(0x34322F)
    MATB = np.zeros(N_, np.float32)  # mat boya (zeytin yeşili)

    def bb(a_, j, m, renk, mix=1.0):
        # Küçük boyalı şekil: tonu kaplamayla dalgalanır, boya payına yazılır
        i = a_.i[j]
        m = (m * mix).astype(np.float32)
        bas(a_, j, m, renk * (1 + 0.10 * b1[i] + 0.09 * b2[i] + 0.08 * (n_or[i] - 0.5))[:, None])
        BOY[i] = np.maximum(BOY[i] * (1 - m), m)

    def doldur(yuz, sk, renk, mix=1.0, yk=None):
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            bb(F[ad_], j, orta(sd, yk), renk, mix)

    def cerceve(yuz, sk, gen, renk, mix=1.0, ic=0.0):
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            bb(F[ad_], j, orta(np.abs(sd + ic) - gen / 2), renk, mix)

    def serit(yuz, pts, gen, renk, mix=1.0):
        for ad_ in sf_yuz(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, ic_ = F[ad_].dogru(p0_, p1_, pay=gen + 0.03)
                bb(F[ad_], j, orta(np.abs(d) - gen / 2) * ic_, renk, mix)

    # Burnun üstü: mat zeytin yeşili; kenarında ve üstünde yıpranmış, akış yönünde sürtünme izleri
    hw_ = np.interp(Z, [3.4, 3.5, 3.75, 4.05, 4.4, 4.8, 5.1, 5.3, 5.45, 5.52], [0.324, 0.314, 0.294, 0.272, 0.244, 0.206, 0.177, 0.157, 0.143, 0.136])
    zey = np.maximum(orta(A - hw_ - 0.004 * (n_in - 0.5)) * orta(3.42 - Z) * (NY > 0.1) * (Y > 0.3) * gov, sekil_m('G', ('c', [(3.47, 0.72), (3.47, 0.654), (3.0, 0.664), (2.68, 0.688), (3.0, 0.7), (3.41, 0.712)]))) * ~dud_ic
    sur_ = fbm(X * 46, Y * 46, Z * 6 + 3, 3).astype(np.float32)  # sürtünme: boyuna ince izler
    asz = 0.13 * np.clip((sur_ - 0.69) / 0.05, 0, 1) * np.clip((n_or - 0.44) / 0.12, 0, 1) * np.clip(0.35 + 0.8 * np.clip((Z - 4.6) / 0.8, 0, 1) + 0.9 * np.clip(1 - np.abs(A - hw_ + 0.02) / 0.03, 0, 1), 0, 1)
    boyali(zey * (1 - 0.75 * asz), ZEYTIN * (1 + 0.20 * (sur_ - 0.5) + 0.12 * (n_bu - 0.5) + 0.10 * np.clip((Z - 4.2) / 1.2, 0, 1))[:, None])
    MATB = np.maximum(MATB, zey * (1 - asz))
    # Sırttaki anten levhaları: yarı parlak siyah, kenarları ve sırtı açılmış
    siy = np.maximum(sekil_m('G', ('c', [(-0.2, 1.4), (-0.2, 0.637), (-0.47, 0.626), (-0.47, 1.4)])), sekil_m('G', ('c', [(-0.503, 1.4), (-0.503, 0.624), (-1.0, 0.606), (-1.44, 0.584), (-1.44, 1.4)])))
    ass = np.clip((sur_ - 0.70) / 0.05, 0, 1) * np.clip((n_or - 0.5) / 0.1, 0, 1) * 0.6
    boyali(siy * (1 - ass), SIYAH * (1 + 0.5 * (n_or - 0.5) + 0.35 * (sur_ - 0.5))[:, None])
    # Kuyruğun yalıtkan başlığı krem; hücum kenarında ve tepesinde siyah koruma şeridi
    ba_ = orta(2.552 - Y, 0.002) * dik
    boyali(ba_, lin(0xCAC5B8) * (1 + 0.12 * (n_or - 0.5) + 0.10 * (n_ge - 0.5))[:, None])
    zi_ = np.interp(Y, [2.55, 2.64, 2.72, 2.757, 2.783, 2.8], [-6.185, -6.268, -6.352, -6.43, -6.52, -6.62])
    yi_ = np.interp(Z, [-6.87, -6.84, -6.6, -6.45], [2.83, 2.79, 2.786, 2.772])
    boyali(np.maximum(orta(zi_ - Z), orta(yi_ - Y) * (Z > -6.86)) * ba_, SIYAH[None])
    doldur('F', ('c', [(-7.1, 2.628), (-7.31, 2.66), (-7.31, 2.6)]), lin(0x9F9788), 0.5, 0.01)
    # Anten levhasındaki hava alma yarığı
    YARIK = np.zeros(N_, np.float32)
    for ad_ in ('YL', 'YR'):
        j, sd, _, _ = F[ad_].cokgen([(-0.52, 0.705), (-0.76, 0.692), (-0.76, 0.65), (-0.67, 0.655)])
        bas(F[ad_], j, orta(np.abs(sd - 0.002) - 0.0025, 0.002) * (F[ad_].v[j] < 0.69), lin(0x8F8B80), 0.75)
        bas(F[ad_], j, orta(sd), lin(0x15110D))
        YARIK[F[ad_].i[j]] = np.maximum(YARIK[F[ad_].i[j]], orta(sd))

    # ---- Kırmızılar: kanat ve kuyruk uçları, flap dipleri, gövde halkaları
    kir = KIRMIZI * (1 + 0.16 * (n_bu - 0.5) + 0.10 * (sur_ - 0.5))[:, None]
    boyali(SUS * np.maximum(orta(4.97 - A) * kan, orta(2.03 - A) * yat), kir)
    fl_ = sekil_m('WU', ('c', [(-0.54, 1.457), (-0.18, 0.90), (-0.58, 0.895), (-0.62, 0.85), (-1.45, 0.85), (-1.9, 1.465)]))
    # Ön kenarı ayakla ve spoylerle aşınmış
    d_fl = Z - np.interp(A, [0.9, 1.457], [-0.18, -0.54])
    boyali(SUS * fl_ * (1 - np.clip((n_to + 0.5 * n_or - 0.95 - 0.35 * np.clip(-d_fl / 0.05, 0, 1)) / 0.05, 0, 1)), kir)
    # Flap dibindeki levhada birkaç ince, kesik çizik
    for p0_, p1_, k_ in (((-1.20, 1.01), (-1.525, 1.227), 0.6), ((-1.50, 1.245), (-1.55, 1.205), 0.5), ((-1.3625, 1.022), (-1.481, 0.985), 0.45), ((-1.3625, 1.195), (-1.725, 1.332), 0.4)) if SUS else ():
        for ad_ in sf_yuz('WU'):
            j, d, _, ic_ = F[ad_].dogru(p0_, p1_, pay=0.03)
            i_ = F[ad_].i[j]
            bas(F[ad_], j, orta(np.abs(d) - 0.0024) * ic_ * np.clip((n_to[i_] - 0.36) / 0.16, 0, 1) * k_, lin(0xA9A49D))
    serit('G', [(0.8, 1.35), (0.8, 0.088)], 0.05, KIRMIZI, 0.97 * SUS)
    serit('G', [(-1.4, 0.59), (-1.4, -0.12)], 0.05, KIRMIZI, 0.97 * SUS)
    # Spoylerin menteşesi: deliklerin önünde açık renkli, boncuk boncuk
    d_sp = Z - np.interp(A, [p_[1] for p_ in SF_SPO], [p_[0] for p_ in SF_SPO])
    boya(orta(np.abs(d_sp + 0.042) * 0.84 - 0.0055) * kanU * orta(A - 2.62) * orta(0.90 - A) * (0.20 + 0.45 * np.clip(np.cos(2 * np.pi * A * 1.19 / 0.034), 0, 1)) * (1 - 0.8 * BOY), lin(0xBDB3A0)[None])
    # Sarı çerçeveli bakım kapakları
    for yz_, sk_ in SF_SARI:
        cerceve(yz_, sk_, 0.023, SARI, 0.96, -0.009)

    # Ağzın, dişlerin ve gözün çizgileri (kullanıcının görsellerinden yandan açılıp izlendi; [z, y], m)
    AGIZR = [(5.54, 0.193), (5.526, 0.198), (5.455, 0.22), (5.441, 0.224), (5.426, 0.227), (5.411, 0.229), (5.382, 0.23), (5.352, 0.228), (5.338, 0.225), (5.324, 0.22), (5.27, 0.195), (5.16, 0.159), (5.079, 0.128), (5.053, 0.116), (4.975, 0.079), (4.949, 0.065), (4.925, 0.049), (4.835, -0.021), (4.813, -0.04), (4.762, -0.09), (4.741, -0.108), (4.729, -0.115), (4.703, -0.128), (4.689, -0.133), (4.661, -0.141), (4.602, -0.153), (4.557, -0.164), (4.497, -0.176), (4.467, -0.185), (4.424, -0.201), (4.341, -0.238), (4.315, -0.251), (4.262, -0.279), (4.206, -0.31), (4.174, -0.329), (4.111, -0.369), (4.088, -0.384), (4.067, -0.402), (4.054, -0.415), (4.049, -0.422), (4.046, -0.43), (4.046, -0.438), (4.048, -0.445), (4.053, -0.453), (4.066, -0.465), (4.081, -0.476), (4.105, -0.489), (4.131, -0.5), (4.157, -0.508), (4.184, -0.515), (4.229, -0.523), (4.285, -0.531), (4.335, -0.53), (4.41, -0.532), (4.471, -0.529), (4.517, -0.529), (4.548, -0.527), (4.578, -0.524), (4.624, -0.515), (4.684, -0.508), (4.713, -0.503), (4.727, -0.5), (4.741, -0.496), (4.782, -0.48), (4.796, -0.476), (4.838, -0.467), (4.852, -0.463), (4.892, -0.449), (4.946, -0.428), (4.96, -0.424), (5.056, -0.397), (5.199, -0.377), (5.256, -0.366), (5.27, -0.366), (5.313, -0.366), (5.328, -0.365), (5.399, -0.356), (5.456, -0.347), (5.5, -0.345)]
    DISR = [[(5.366, 0.243), (5.402, 0.243), (5.426, 0.241), (5.457, 0.233), (5.464, 0.231), (5.466, 0.228), (5.466, 0.224), (5.46, 0.204), (5.458, 0.189), (5.458, 0.152), (5.455, 0.132), (5.455, 0.114), (5.451, 0.093), (5.443, 0.063), (5.442, 0.051), (5.443, 0.039), (5.44, 0.033), (5.435, 0.026), (5.426, 0.018), (5.41, -0.01), (5.385, -0.042), (5.374, -0.053), (5.348, -0.076), (5.325, -0.091), (5.31, -0.103), (5.289, -0.114), (5.267, -0.122), (5.26, -0.124), (5.247, -0.124), (5.238, -0.121), (5.233, -0.117), (5.23, -0.113), (5.229, -0.107), (5.229, -0.101), (5.231, -0.09), (5.241, -0.065), (5.247, -0.044), (5.253, -0.007), (5.253, 0.051), (5.249, 0.077), (5.245, 0.091), (5.236, 0.109), (5.22, 0.131), (5.201, 0.155), (5.196, 0.172), (5.192, 0.175), (5.184, 0.175), (5.183, 0.173), (5.183, 0.171), (5.187, 0.156), (5.205, 0.133), (5.224, 0.103), (5.232, 0.074), (5.233, 0.056), (5.232, 0.035), (5.227, 0.013), (5.224, -0.006), (5.214, -0.04), (5.205, -0.063), (5.183, -0.107), (5.166, -0.13), (5.143, -0.15), (5.116, -0.169), (5.107, -0.174), (5.097, -0.178), (5.086, -0.181), (5.078, -0.18), (5.072, -0.178), (5.067, -0.172), (5.066, -0.165), (5.082, -0.12), (5.087, -0.099), (5.091, -0.072), (5.091, -0.063), (5.09, -0.054), (5.081, -0.017), (5.073, 0.01), (5.065, 0.032), (5.056, 0.047), (5.034, 0.076), (5.023, 0.088), (5.015, 0.105), (5.014, 0.108), (5.015, 0.111), (5.021, 0.116), (5.051, 0.13), (5.089, 0.146), (5.157, 0.172), (5.26, 0.206), (5.319, 0.233), (5.338, 0.239)],
            [(5.006, 0.106), (5.009, 0.105), (5.011, 0.102), (5.025, 0.069), (5.036, 0.051), (5.049, 0.029), (5.057, 0.007), (5.062, -0.01), (5.063, -0.019), (5.064, -0.042), (5.063, -0.068), (5.061, -0.083), (5.057, -0.102), (5.048, -0.126), (5.034, -0.151), (5.025, -0.162), (4.997, -0.19), (4.98, -0.203), (4.956, -0.217), (4.94, -0.225), (4.927, -0.229), (4.92, -0.231), (4.914, -0.231), (4.908, -0.228), (4.905, -0.224), (4.904, -0.22), (4.904, -0.215), (4.907, -0.207), (4.917, -0.193), (4.926, -0.177), (4.937, -0.152), (4.938, -0.144), (4.939, -0.125), (4.938, -0.094), (4.932, -0.069), (4.922, -0.044), (4.906, -0.014), (4.894, 0.007), (4.881, 0.025), (4.88, 0.029), (4.884, 0.034), (4.906, 0.052), (4.927, 0.067), (4.942, 0.076), (4.976, 0.095), (5, 0.105)],
            [(4.863, 0.017), (4.866, 0.016), (4.869, 0.014), (4.884, -0.006), (4.896, -0.03), (4.903, -0.05), (4.905, -0.063), (4.906, -0.079), (4.903, -0.121), (4.896, -0.153), (4.888, -0.169), (4.875, -0.19), (4.865, -0.203), (4.854, -0.216), (4.832, -0.237), (4.793, -0.261), (4.786, -0.264), (4.781, -0.265), (4.776, -0.265), (4.771, -0.263), (4.767, -0.259), (4.763, -0.252), (4.761, -0.245), (4.765, -0.219), (4.765, -0.195), (4.763, -0.185), (4.755, -0.16), (4.749, -0.146), (4.742, -0.137), (4.738, -0.134), (4.735, -0.134), (4.734, -0.135), (4.733, -0.137), (4.736, -0.147), (4.737, -0.156), (4.737, -0.207), (4.734, -0.221), (4.728, -0.242), (4.72, -0.258), (4.707, -0.275), (4.691, -0.292), (4.666, -0.314), (4.649, -0.326), (4.628, -0.337), (4.612, -0.342), (4.602, -0.346), (4.596, -0.347), (4.586, -0.347), (4.581, -0.345), (4.578, -0.342), (4.577, -0.335), (4.578, -0.329), (4.59, -0.312), (4.592, -0.307), (4.593, -0.289), (4.597, -0.262), (4.597, -0.248), (4.596, -0.235), (4.592, -0.222), (4.578, -0.2), (4.576, -0.19), (4.57, -0.176), (4.566, -0.163), (4.563, -0.16), (4.556, -0.16), (4.554, -0.162), (4.554, -0.165), (4.562, -0.19), (4.564, -0.214), (4.564, -0.228), (4.559, -0.258), (4.549, -0.287), (4.528, -0.322), (4.522, -0.33), (4.509, -0.342), (4.487, -0.357), (4.473, -0.366), (4.454, -0.373), (4.444, -0.374), (4.438, -0.373), (4.434, -0.371), (4.43, -0.367), (4.428, -0.362), (4.428, -0.356), (4.43, -0.306), (4.427, -0.284), (4.424, -0.273), (4.408, -0.243), (4.396, -0.226), (4.392, -0.213), (4.388, -0.211), (4.38, -0.21), (4.378, -0.212), (4.377, -0.215), (4.379, -0.229), (4.384, -0.236), (4.394, -0.243), (4.397, -0.247), (4.402, -0.259), (4.404, -0.268), (4.405, -0.283), (4.404, -0.309), (4.402, -0.331), (4.399, -0.341), (4.395, -0.351), (4.39, -0.358), (4.372, -0.379), (4.362, -0.389), (4.347, -0.398), (4.329, -0.404), (4.321, -0.403), (4.315, -0.398), (4.311, -0.391), (4.31, -0.385), (4.315, -0.357), (4.316, -0.338), (4.315, -0.327), (4.309, -0.309), (4.303, -0.295), (4.299, -0.29), (4.288, -0.279), (4.279, -0.264), (4.279, -0.258), (4.282, -0.254), (4.311, -0.238), (4.343, -0.222), (4.381, -0.206), (4.418, -0.189), (4.461, -0.173), (4.5, -0.162), (4.556, -0.151), (4.601, -0.14), (4.662, -0.127), (4.687, -0.119), (4.712, -0.109), (4.722, -0.104), (4.742, -0.089), (4.765, -0.069), (4.811, -0.024), (4.849, 0.007)],
            [(5.292, -0.228), (5.298, -0.228), (5.309, -0.231), (5.32, -0.241), (5.336, -0.248), (5.356, -0.259), (5.372, -0.271), (5.382, -0.28), (5.399, -0.301), (5.411, -0.325), (5.417, -0.338), (5.419, -0.345), (5.421, -0.36), (5.421, -0.364), (5.419, -0.365), (5.415, -0.367), (5.399, -0.37), (5.322, -0.379), (5.296, -0.38), (5.284, -0.379), (5.28, -0.377), (5.278, -0.372), (5.279, -0.347), (5.278, -0.342), (5.27, -0.323), (5.257, -0.296), (5.249, -0.286), (5.231, -0.269), (5.221, -0.262), (5.202, -0.251), (5.199, -0.246), (5.198, -0.243), (5.199, -0.238), (5.203, -0.234), (5.208, -0.231), (5.215, -0.229), (5.261, -0.228), (5.283, -0.23)],
            [(4.265, -0.263), (4.268, -0.263), (4.272, -0.266), (4.282, -0.287), (4.291, -0.331), (4.291, -0.347), (4.29, -0.36), (4.287, -0.371), (4.274, -0.397), (4.27, -0.403), (4.264, -0.407), (4.259, -0.41), (4.254, -0.41), (4.247, -0.408), (4.232, -0.398), (4.212, -0.377), (4.197, -0.365), (4.177, -0.357), (4.165, -0.355), (4.16, -0.353), (4.157, -0.35), (4.15, -0.338), (4.148, -0.333), (4.15, -0.329), (4.153, -0.327), (4.178, -0.311), (4.244, -0.274)],
            [(5.057, -0.268), (5.064, -0.266), (5.108, -0.266), (5.13, -0.268), (5.146, -0.273), (5.165, -0.281), (5.178, -0.287), (5.203, -0.304), (5.215, -0.316), (5.223, -0.325), (5.227, -0.331), (5.234, -0.345), (5.242, -0.354), (5.244, -0.357), (5.247, -0.373), (5.246, -0.378), (5.243, -0.381), (5.239, -0.383), (5.202, -0.39), (5.111, -0.403), (5.075, -0.407), (5.069, -0.406), (5.067, -0.404), (5.066, -0.401), (5.063, -0.383), (5.069, -0.37), (5.071, -0.364), (5.073, -0.348), (5.074, -0.332), (5.072, -0.324), (5.065, -0.309), (5.061, -0.302), (5.051, -0.291), (5.048, -0.285), (5.048, -0.279), (5.049, -0.275), (5.053, -0.271)],
            [(4.955, -0.287), (4.967, -0.288), (4.996, -0.294), (5.024, -0.306), (5.031, -0.311), (5.036, -0.316), (5.043, -0.329), (5.047, -0.342), (5.049, -0.355), (5.049, -0.373), (5.056, -0.404), (5.056, -0.407), (5.055, -0.41), (5.051, -0.412), (4.975, -0.434), (4.966, -0.435), (4.963, -0.433), (4.956, -0.413), (4.952, -0.387), (4.942, -0.36), (4.936, -0.351), (4.928, -0.341), (4.908, -0.324), (4.904, -0.319), (4.903, -0.314), (4.903, -0.309), (4.906, -0.305), (4.909, -0.3), (4.915, -0.296), (4.922, -0.294)],
            [(4.825, -0.327), (4.848, -0.327), (4.864, -0.331), (4.884, -0.339), (4.893, -0.345), (4.902, -0.352), (4.918, -0.371), (4.925, -0.383), (4.934, -0.411), (4.943, -0.436), (4.943, -0.44), (4.942, -0.443), (4.91, -0.457), (4.853, -0.477), (4.826, -0.483), (4.823, -0.483), (4.82, -0.481), (4.818, -0.477), (4.815, -0.458), (4.816, -0.444), (4.816, -0.433), (4.812, -0.414), (4.809, -0.406), (4.799, -0.393), (4.79, -0.385), (4.782, -0.381), (4.768, -0.377), (4.761, -0.374), (4.756, -0.366), (4.755, -0.357), (4.756, -0.353), (4.758, -0.35), (4.787, -0.335), (4.807, -0.329)],
            [(4.603, -0.38), (4.623, -0.378), (4.641, -0.378), (4.664, -0.379), (4.692, -0.385), (4.718, -0.394), (4.749, -0.413), (4.753, -0.417), (4.756, -0.43), (4.764, -0.445), (4.765, -0.465), (4.774, -0.489), (4.775, -0.493), (4.774, -0.496), (4.765, -0.501), (4.736, -0.511), (4.715, -0.516), (4.685, -0.521), (4.623, -0.528), (4.583, -0.536), (4.56, -0.54), (4.522, -0.542), (4.488, -0.542), (4.476, -0.542), (4.473, -0.541), (4.472, -0.539), (4.471, -0.536), (4.471, -0.519), (4.472, -0.513), (4.475, -0.502), (4.475, -0.494), (4.469, -0.478), (4.463, -0.469), (4.455, -0.459), (4.443, -0.448), (4.436, -0.44), (4.434, -0.434), (4.434, -0.429), (4.435, -0.425), (4.438, -0.42), (4.445, -0.415), (4.467, -0.408), (4.48, -0.406), (4.512, -0.406), (4.521, -0.406), (4.529, -0.408), (4.563, -0.42), (4.58, -0.43), (4.592, -0.447), (4.602, -0.477), (4.609, -0.505), (4.611, -0.507), (4.614, -0.508), (4.627, -0.507), (4.629, -0.506), (4.631, -0.503), (4.631, -0.484), (4.626, -0.448), (4.619, -0.425), (4.608, -0.406), (4.603, -0.391), (4.601, -0.383)],
            [(4.353, -0.421), (4.364, -0.42), (4.375, -0.422), (4.398, -0.431), (4.406, -0.435), (4.419, -0.445), (4.432, -0.458), (4.44, -0.469), (4.446, -0.479), (4.452, -0.503), (4.457, -0.515), (4.458, -0.535), (4.457, -0.539), (4.455, -0.541), (4.452, -0.543), (4.441, -0.544), (4.393, -0.546), (4.351, -0.543), (4.346, -0.541), (4.344, -0.536), (4.345, -0.519), (4.35, -0.501), (4.348, -0.483), (4.342, -0.463), (4.329, -0.446), (4.327, -0.441), (4.326, -0.437), (4.328, -0.431), (4.333, -0.427), (4.342, -0.423)],
            [(4.256, -0.429), (4.264, -0.43), (4.273, -0.432), (4.287, -0.439), (4.307, -0.458), (4.321, -0.475), (4.326, -0.486), (4.331, -0.508), (4.335, -0.519), (4.334, -0.537), (4.334, -0.54), (4.331, -0.542), (4.325, -0.544), (4.283, -0.544), (4.238, -0.538), (4.235, -0.537), (4.233, -0.535), (4.232, -0.53), (4.237, -0.499), (4.239, -0.479), (4.238, -0.47), (4.235, -0.455), (4.236, -0.445), (4.238, -0.439), (4.243, -0.434), (4.249, -0.431)]]
    GOZR = dict(dis=[(4.412, 0.336), (4.415, 0.348), (4.422, 0.361), (4.432, 0.371), (4.444, 0.38), (4.46, 0.389), (4.478, 0.398), (4.497, 0.405), (4.517, 0.411), (4.535, 0.416), (4.556, 0.419), (4.58, 0.422), (4.606, 0.423), (4.628, 0.423), (4.65, 0.422), (4.67, 0.42), (4.689, 0.416), (4.706, 0.41), (4.722, 0.402), (4.736, 0.392), (4.748, 0.38), (4.756, 0.368), (4.762, 0.356), (4.766, 0.343), (4.768, 0.331), (4.767, 0.318), (4.763, 0.306), (4.759, 0.294), (4.752, 0.283), (4.741, 0.275), (4.728, 0.268), (4.712, 0.263), (4.694, 0.259), (4.673, 0.257), (4.65, 0.256), (4.628, 0.256), (4.606, 0.258), (4.583, 0.26), (4.561, 0.263), (4.539, 0.267), (4.517, 0.272), (4.497, 0.279), (4.478, 0.286), (4.46, 0.293), (4.444, 0.3), (4.432, 0.308), (4.422, 0.317), (4.415, 0.326)], iris=(4.638, 0.337), r=(0.053, 0.041), ust=[(4.632, 0.376), (4.648, 0.376), (4.66, 0.414), (4.642, 0.414)], alt=[(4.623, 0.297), (4.653, 0.297), (4.653, 0.26), (4.623, 0.26)], kal=0.011)
    AGIZL = [(5.53, 0.198), (5.471, 0.205), (5.427, 0.209), (5.382, 0.208), (5.338, 0.204), (5.309, 0.2), (5.294, 0.197), (5.251, 0.185), (5.209, 0.171), (5.154, 0.15), (5.114, 0.132), (5.087, 0.119), (5.022, 0.083), (4.982, 0.063), (4.944, 0.04), (4.92, 0.023), (4.837, -0.039), (4.815, -0.058), (4.761, -0.109), (4.738, -0.127), (4.713, -0.143), (4.687, -0.155), (4.674, -0.161), (4.648, -0.169), (4.594, -0.181), (4.502, -0.199), (4.476, -0.205), (4.45, -0.214), (4.412, -0.23), (4.372, -0.244), (4.317, -0.266), (4.301, -0.27), (4.218, -0.311), (4.191, -0.326), (4.13, -0.364), (4.112, -0.374), (4.075, -0.391), (4.057, -0.401), (4.049, -0.406), (4.042, -0.413), (4.038, -0.421), (4.036, -0.43), (4.037, -0.439), (4.041, -0.447), (4.047, -0.455), (4.055, -0.461), (4.072, -0.473), (4.09, -0.481), (4.119, -0.492), (4.139, -0.497), (4.169, -0.504), (4.29, -0.527), (4.362, -0.531), (4.419, -0.537), (4.446, -0.539), (4.487, -0.538), (4.527, -0.54), (4.581, -0.538), (4.595, -0.537), (4.635, -0.531), (4.705, -0.523), (4.734, -0.519), (4.748, -0.516), (4.791, -0.503), (4.805, -0.499), (4.849, -0.493), (4.864, -0.49), (4.892, -0.482), (4.934, -0.467), (4.948, -0.463), (5.021, -0.448), (5.093, -0.436), (5.136, -0.427), (5.165, -0.419), (5.207, -0.406), (5.235, -0.399), (5.279, -0.392), (5.397, -0.383), (5.412, -0.381), (5.441, -0.376), (5.469, -0.368), (5.483, -0.362), (5.496, -0.354)]
    DISL = [[(5.385, 0.222), (5.431, 0.222), (5.458, 0.22), (5.463, 0.217), (5.465, 0.212), (5.463, 0.193), (5.461, 0.152), (5.462, 0.131), (5.458, 0.096), (5.45, 0.063), (5.449, 0.053), (5.446, 0.045), (5.44, 0.032), (5.436, 0.021), (5.411, -0.025), (5.394, -0.052), (5.372, -0.076), (5.359, -0.088), (5.336, -0.103), (5.321, -0.114), (5.297, -0.126), (5.277, -0.133), (5.254, -0.138), (5.247, -0.139), (5.242, -0.137), (5.237, -0.135), (5.234, -0.132), (5.231, -0.124), (5.233, -0.112), (5.239, -0.096), (5.245, -0.083), (5.249, -0.073), (5.254, -0.052), (5.258, -0.032), (5.259, 0.013), (5.257, 0.051), (5.25, 0.075), (5.243, 0.09), (5.241, 0.099), (5.205, 0.145), (5.196, 0.167), (5.193, 0.168), (5.185, 0.167), (5.183, 0.165), (5.183, 0.162), (5.188, 0.146), (5.205, 0.123), (5.225, 0.091), (5.23, 0.072), (5.233, 0.054), (5.234, 0.036), (5.232, 0.014), (5.227, -0.017), (5.221, -0.043), (5.215, -0.059), (5.212, -0.066), (5.204, -0.081), (5.176, -0.129), (5.165, -0.142), (5.152, -0.155), (5.119, -0.179), (5.099, -0.192), (5.083, -0.2), (5.074, -0.202), (5.065, -0.202), (5.058, -0.198), (5.056, -0.191), (5.056, -0.181), (5.067, -0.158), (5.076, -0.136), (5.082, -0.108), (5.086, -0.077), (5.082, -0.041), (5.076, -0.016), (5.062, 0.025), (5.047, 0.051), (5.037, 0.067), (5.032, 0.082), (5.03, 0.085), (5.027, 0.086), (5.015, 0.084), (5.013, 0.082), (5.012, 0.08), (5.014, 0.069), (5.018, 0.061), (5.034, 0.037), (5.044, 0.015), (5.05, 0.001), (5.056, -0.027), (5.058, -0.044), (5.056, -0.073), (5.051, -0.105), (5.048, -0.117), (5.035, -0.144), (5.022, -0.164), (5.005, -0.184), (4.975, -0.214), (4.952, -0.232), (4.923, -0.247), (4.913, -0.25), (4.901, -0.25), (4.896, -0.249), (4.892, -0.246), (4.889, -0.241), (4.89, -0.234), (4.908, -0.208), (4.918, -0.189), (4.923, -0.175), (4.929, -0.152), (4.931, -0.128), (4.926, -0.096), (4.918, -0.069), (4.915, -0.054), (4.898, -0.022), (4.88, 0.001), (4.879, 0.006), (4.882, 0.011), (4.927, 0.045), (4.964, 0.068), (5.011, 0.092), (5.094, 0.137), (5.14, 0.158), (5.223, 0.19), (5.278, 0.207), (5.309, 0.214), (5.333, 0.217)],
            [(4.858, -0.008), (4.862, -0.008), (4.865, -0.011), (4.882, -0.035), (4.886, -0.043), (4.892, -0.064), (4.894, -0.096), (4.892, -0.117), (4.886, -0.16), (4.878, -0.176), (4.861, -0.206), (4.849, -0.224), (4.83, -0.244), (4.821, -0.251), (4.794, -0.266), (4.783, -0.274), (4.768, -0.277), (4.762, -0.277), (4.758, -0.274), (4.755, -0.27), (4.752, -0.263), (4.75, -0.257), (4.75, -0.252), (4.754, -0.237), (4.755, -0.224), (4.756, -0.215), (4.755, -0.21), (4.75, -0.197), (4.747, -0.181), (4.743, -0.17), (4.734, -0.151), (4.722, -0.13), (4.721, -0.126), (4.721, -0.124), (4.724, -0.12), (4.744, -0.105), (4.758, -0.093), (4.816, -0.04), (4.844, -0.017)],
            [(4.705, -0.133), (4.708, -0.134), (4.711, -0.136), (4.72, -0.152), (4.723, -0.159), (4.725, -0.168), (4.723, -0.233), (4.715, -0.26), (4.71, -0.272), (4.706, -0.279), (4.688, -0.303), (4.663, -0.329), (4.651, -0.338), (4.642, -0.343), (4.617, -0.354), (4.604, -0.357), (4.599, -0.356), (4.595, -0.355), (4.589, -0.35), (4.588, -0.344), (4.589, -0.34), (4.596, -0.33), (4.602, -0.315), (4.606, -0.298), (4.607, -0.287), (4.606, -0.257), (4.605, -0.25), (4.598, -0.236), (4.593, -0.224), (4.576, -0.199), (4.573, -0.18), (4.573, -0.174), (4.578, -0.171), (4.631, -0.16), (4.655, -0.153), (4.677, -0.145)],
            [(4.552, -0.176), (4.559, -0.176), (4.56, -0.177), (4.562, -0.179), (4.57, -0.226), (4.57, -0.247), (4.566, -0.273), (4.563, -0.285), (4.556, -0.304), (4.546, -0.322), (4.539, -0.331), (4.524, -0.346), (4.508, -0.359), (4.484, -0.373), (4.465, -0.377), (4.457, -0.375), (4.454, -0.373), (4.451, -0.368), (4.448, -0.359), (4.449, -0.314), (4.449, -0.305), (4.447, -0.297), (4.434, -0.262), (4.427, -0.25), (4.42, -0.242), (4.417, -0.238), (4.411, -0.223), (4.411, -0.217), (4.415, -0.214), (4.434, -0.206), (4.455, -0.198), (4.473, -0.192), (4.502, -0.185)],
            [(4.395, -0.222), (4.4, -0.223), (4.402, -0.226), (4.41, -0.25), (4.416, -0.263), (4.419, -0.279), (4.42, -0.297), (4.419, -0.324), (4.415, -0.342), (4.411, -0.352), (4.403, -0.364), (4.387, -0.382), (4.378, -0.391), (4.37, -0.395), (4.352, -0.401), (4.344, -0.402), (4.337, -0.401), (4.332, -0.399), (4.329, -0.395), (4.326, -0.391), (4.324, -0.386), (4.327, -0.349), (4.326, -0.326), (4.324, -0.314), (4.318, -0.303), (4.312, -0.295), (4.307, -0.291), (4.297, -0.287), (4.294, -0.284), (4.287, -0.27), (4.287, -0.265), (4.29, -0.261), (4.296, -0.258), (4.314, -0.253), (4.359, -0.235)],
            [(5.247, -0.247), (5.269, -0.247), (5.311, -0.255), (5.33, -0.261), (5.344, -0.268), (5.366, -0.283), (5.378, -0.293), (5.387, -0.305), (5.398, -0.32), (5.405, -0.334), (5.411, -0.348), (5.417, -0.368), (5.42, -0.387), (5.419, -0.392), (5.413, -0.395), (5.385, -0.398), (5.287, -0.405), (5.284, -0.405), (5.281, -0.403), (5.278, -0.4), (5.276, -0.381), (5.271, -0.37), (5.268, -0.354), (5.26, -0.339), (5.254, -0.329), (5.25, -0.317), (5.247, -0.311), (5.241, -0.304), (5.232, -0.297), (5.206, -0.28), (5.192, -0.274), (5.189, -0.271), (5.187, -0.267), (5.187, -0.263), (5.19, -0.259), (5.195, -0.255), (5.206, -0.25), (5.216, -0.248)],
            [(4.273, -0.27), (4.275, -0.27), (4.278, -0.273), (4.286, -0.288), (4.287, -0.3), (4.294, -0.318), (4.297, -0.334), (4.297, -0.342), (4.292, -0.374), (4.289, -0.383), (4.281, -0.393), (4.272, -0.402), (4.264, -0.406), (4.258, -0.407), (4.246, -0.402), (4.229, -0.391), (4.225, -0.388), (4.22, -0.38), (4.217, -0.378), (4.206, -0.375), (4.198, -0.37), (4.191, -0.36), (4.183, -0.355), (4.177, -0.35), (4.166, -0.335), (4.165, -0.33), (4.166, -0.326), (4.169, -0.324), (4.205, -0.303), (4.249, -0.28), (4.268, -0.271)],
            [(5.057, -0.298), (5.094, -0.298), (5.121, -0.303), (5.143, -0.312), (5.157, -0.32), (5.171, -0.326), (5.18, -0.333), (5.19, -0.346), (5.194, -0.357), (5.193, -0.375), (5.188, -0.396), (5.194, -0.417), (5.194, -0.42), (5.192, -0.422), (5.186, -0.426), (5.17, -0.432), (5.105, -0.448), (5.041, -0.459), (5.035, -0.459), (5.032, -0.457), (5.03, -0.451), (5.027, -0.432), (5.037, -0.391), (5.039, -0.377), (5.039, -0.368), (5.034, -0.337), (5.031, -0.331), (5.022, -0.32), (5.021, -0.315), (5.021, -0.312), (5.024, -0.305), (5.032, -0.3), (5.038, -0.299)],
            [(4.925, -0.316), (4.934, -0.315), (4.943, -0.316), (4.957, -0.321), (4.973, -0.326), (4.984, -0.332), (4.996, -0.341), (5.003, -0.347), (5.007, -0.354), (5.012, -0.364), (5.013, -0.374), (5.014, -0.393), (5.012, -0.414), (5.012, -0.43), (5.016, -0.457), (5.015, -0.46), (5.013, -0.463), (4.953, -0.476), (4.948, -0.476), (4.945, -0.473), (4.939, -0.452), (4.939, -0.435), (4.938, -0.428), (4.934, -0.415), (4.924, -0.386), (4.913, -0.367), (4.907, -0.361), (4.893, -0.348), (4.89, -0.344), (4.888, -0.339), (4.888, -0.334), (4.89, -0.329), (4.899, -0.322), (4.905, -0.319)],
            [(4.84, -0.336), (4.842, -0.337), (4.844, -0.344), (4.848, -0.349), (4.857, -0.356), (4.872, -0.364), (4.881, -0.371), (4.891, -0.381), (4.903, -0.398), (4.908, -0.407), (4.911, -0.416), (4.92, -0.457), (4.926, -0.476), (4.926, -0.48), (4.925, -0.483), (4.922, -0.485), (4.885, -0.498), (4.856, -0.506), (4.83, -0.509), (4.825, -0.508), (4.824, -0.504), (4.818, -0.444), (4.814, -0.432), (4.808, -0.419), (4.801, -0.41), (4.789, -0.399), (4.779, -0.395), (4.767, -0.394), (4.761, -0.393), (4.754, -0.386), (4.752, -0.383), (4.752, -0.38), (4.753, -0.374), (4.758, -0.368), (4.765, -0.357), (4.769, -0.353), (4.805, -0.347), (4.834, -0.346), (4.838, -0.343)],
            [(4.612, -0.393), (4.653, -0.392), (4.681, -0.396), (4.696, -0.399), (4.718, -0.407), (4.728, -0.411), (4.739, -0.418), (4.752, -0.43), (4.763, -0.445), (4.766, -0.451), (4.77, -0.465), (4.771, -0.492), (4.778, -0.514), (4.778, -0.517), (4.777, -0.519), (4.773, -0.522), (4.762, -0.526), (4.731, -0.533), (4.648, -0.542), (4.645, -0.542), (4.642, -0.541), (4.64, -0.536), (4.638, -0.518), (4.64, -0.503), (4.64, -0.485), (4.639, -0.473), (4.637, -0.464), (4.632, -0.454), (4.626, -0.446), (4.621, -0.443), (4.613, -0.442), (4.61, -0.439), (4.608, -0.433), (4.605, -0.422), (4.6, -0.412), (4.6, -0.408), (4.602, -0.404), (4.608, -0.396)],
            [(4.507, -0.415), (4.521, -0.415), (4.535, -0.416), (4.561, -0.424), (4.574, -0.43), (4.581, -0.434), (4.588, -0.44), (4.597, -0.45), (4.604, -0.456), (4.607, -0.459), (4.608, -0.464), (4.611, -0.479), (4.618, -0.491), (4.621, -0.507), (4.626, -0.52), (4.629, -0.539), (4.627, -0.544), (4.622, -0.546), (4.61, -0.549), (4.579, -0.552), (4.525, -0.553), (4.504, -0.552), (4.501, -0.55), (4.499, -0.546), (4.5, -0.525), (4.499, -0.514), (4.497, -0.502), (4.491, -0.483), (4.483, -0.469), (4.459, -0.444), (4.457, -0.44), (4.456, -0.435), (4.457, -0.431), (4.46, -0.427), (4.466, -0.422), (4.472, -0.418), (4.48, -0.416)],
            [(4.359, -0.424), (4.383, -0.423), (4.404, -0.427), (4.428, -0.44), (4.437, -0.446), (4.446, -0.456), (4.452, -0.463), (4.462, -0.478), (4.468, -0.491), (4.475, -0.525), (4.475, -0.544), (4.473, -0.549), (4.471, -0.551), (4.463, -0.552), (4.441, -0.552), (4.42, -0.551), (4.388, -0.548), (4.377, -0.546), (4.374, -0.544), (4.372, -0.541), (4.372, -0.538), (4.376, -0.503), (4.375, -0.492), (4.365, -0.466), (4.348, -0.444), (4.345, -0.437), (4.346, -0.433), (4.349, -0.428), (4.353, -0.426)],
            [(4.261, -0.43), (4.266, -0.429), (4.277, -0.43), (4.3, -0.44), (4.308, -0.445), (4.318, -0.453), (4.332, -0.468), (4.343, -0.486), (4.349, -0.503), (4.351, -0.519), (4.349, -0.536), (4.347, -0.541), (4.342, -0.543), (4.287, -0.54), (4.247, -0.532), (4.244, -0.531), (4.241, -0.529), (4.24, -0.525), (4.243, -0.511), (4.248, -0.495), (4.248, -0.48), (4.256, -0.457), (4.258, -0.435)]]
    GOZL = dict(dis=[(4.414, 0.322), (4.418, 0.333), (4.426, 0.344), (4.436, 0.356), (4.45, 0.367), (4.466, 0.377), (4.483, 0.386), (4.502, 0.393), (4.522, 0.4), (4.541, 0.407), (4.561, 0.413), (4.583, 0.417), (4.606, 0.419), (4.628, 0.42), (4.65, 0.419), (4.672, 0.418), (4.692, 0.414), (4.711, 0.408), (4.728, 0.4), (4.741, 0.39), (4.752, 0.378), (4.762, 0.364), (4.769, 0.35), (4.773, 0.336), (4.776, 0.322), (4.776, 0.308), (4.774, 0.294), (4.768, 0.28), (4.759, 0.267), (4.747, 0.257), (4.733, 0.25), (4.718, 0.244), (4.7, 0.239), (4.681, 0.236), (4.661, 0.234), (4.639, 0.234), (4.617, 0.234), (4.594, 0.236), (4.572, 0.24), (4.55, 0.246), (4.528, 0.253), (4.508, 0.261), (4.489, 0.269), (4.472, 0.277), (4.456, 0.286), (4.44, 0.294), (4.428, 0.302), (4.419, 0.312)], iris=(4.647, 0.326), r=(0.056, 0.042), ust=[(4.651, 0.373), (4.668, 0.373), (4.679, 0.413), (4.661, 0.413)], alt=[(4.633, 0.278), (4.663, 0.278), (4.663, 0.239), (4.633, 0.239)], kal=0.013)

    # ---- Köpekbalığı ağzı: burnun iki yanında elle çizilmiş, dişler iki yanda farklı (sağda 11, solda 14); dudağın önünde kırmızı sürer
    cerceve('Y', ('k', 4.09, 4.24, -0.545, -0.3, 0.07), 0.016, KIRMIZI, 0.95 * SUS)  # ağzın köşesindeki kapağın eski kırmızı halkası altta görünür
    ns_ = np.sqrt(NX * NX + NZ2 * NZ2)
    y_du = Y + np.clip((Z - 5.40) / 0.06, 0, 1) * (Y < -0.2) * np.interp(A, [0.17, 0.315], [-0.014, 0.022])
    AGIZ = np.zeros(N_, np.float32)
    for yn, ag_, on_, disler, goz in ((-1, AGIZR, [(5.46, -0.364), (5.66, -0.385)], DISR, GOZR), (1, AGIZL, [(5.5, -0.38), (5.66, -0.385)], DISL, GOZL)) if SUS else ():
        a_ = SF(gov & (X * yn > 0) & ((np.abs(NX) > 0.2) | (Z > 5.36)), Z, y_du, ns_)
        j, sd, _, _ = a_.cokgen([p_ for p_ in ag_ if p_[0] < 5.45 or p_[1] > 0] + on_ + [(5.66, 0.19)])
        i = a_.i[j]
        ic_ = orta(sd) * np.where(dud_ic[i], orta(5.515 - Z[i], 0.006), 1)
        bb(a_, j, ic_, KIRMIZI)
        AGIZ[i] = np.maximum(AGIZ[i], ic_)
        ick = np.zeros(N_, np.float32)
        ick[i] = ic_ * ~dud_ic[i]
        for d_ in disler:
            j, sd_, _, _ = a_.cokgen(d_)
            bb(a_, j, orta(sd_) * ick[a_.i[j]], BEYAZ)
        # Siyah kenar çizgisi: fırçayla, kalınlığı hafif oynar
        j, sd, _, _ = a_.cokgen([p_ for p_ in ag_ if p_[0] < 5.45 or p_[1] > 0] + on_ + [(5.66, 0.19)])
        bb(a_, j, orta(np.abs(sd) - 0.0062 - 0.002 * (n_or[a_.i[j]] - 0.5)) * orta(Z[a_.i[j]] - 5.46, 0.01) * ~dud_ic[a_.i[j]], SIYAH, 0.95)
        # Göz: beyaz, mavi iris, siyah halka; üstte ve altta siyah bağ
        j, sd, _, _ = a_.cokgen(goz['dis'])
        gz_ = orta(sd)
        bb(a_, j, gz_, BEYAZ)
        AGIZ[a_.i[j]] = np.maximum(AGIZ[a_.i[j]], gz_)
        for pn_ in (goz['ust'], goz['alt']):
            j2, sd2, _, _ = a_.cokgen(pn_)
            bb(a_, j2, orta(sd2), SIYAH, 0.97)
        q_ = np.hypot(a_.u[j] - goz['iris'][0], (a_.v[j] - goz['iris'][1]) * a_.s[j])
        bb(a_, j, orta(q_ - goz['r'][0]), SIYAH, 0.97)
        bb(a_, j, orta(q_ - goz['r'][1]), lin(0x5B6087))
        bb(a_, j, orta(np.abs(sd) - goz['kal'] / 2), SIYAH, 0.97)
    # Ağzın köşesindeki kapak: solda çevresi çıplak metal, sağda ince koyu aralık
    j, sd, _, _ = F['YL'].sekil(('k', 4.094, 4.236, -0.478, -0.362, 0.008))
    m_ = orta(np.abs(sd + 0.005) - 0.005) * (0.35 + 0.65 * np.clip((n_or[F['YL'].i[j]] - 0.35) / 0.12, 0, 1)) * SUS
    bas(F['YL'], j, m_, lin(0x9B9891), 0.85)
    BOY[F['YL'].i[j]] *= 1 - 0.8 * m_
    cerceve('YR', ('k', 4.1, 4.23, -0.472, -0.368, 0.006), 0.005, YAZI, 0.55)
    # Boyanın döküldüğü yerler (yandan açılımdaki piksellerden: z = 3,95 + px/900, y = 0,5 − py/900)
    pz_ = lambda P_: [(3.95 + a_ / 900, 0.5 - b_ / 900) for a_, b_ in P_]
    SOYUL = lin(0x8D8984) * (1 + 0.25 * b2 + 0.2 * (n_in - 0.5))[:, None]
    for ad_, P_, gu_, pay_ in (('YR', [(1270, 399), (1300, 403), (1335, 412), (1352, 420), (1352, 434), (1343, 432), (1335, 424), (1318, 424), (1310, 434), (1300, 438), (1293, 428), (1278, 418)], 0.95, 0.004),
                               ('YR', [(1203, 600), (1212, 596), (1218, 640), (1214, 682), (1205, 676)], 0.8, 0.006), ('YR', [(1205, 533), (1224, 538), (1222, 562), (1208, 556)], 0.7, 0.006),
                               ('YR', [(728, 698), (741, 700), (740, 716), (730, 714)], 0.7, 0.005), ('YR', [(582, 728), (592, 732), (594, 762), (584, 756)], 0.65, 0.005),
                               ('YL', [(724, 733), (736, 735), (734, 766), (726, 764)], 0.75, 0.005), ('YL', [(725, 779), (735, 780), (734, 792), (726, 790)], 0.6, 0.005),
                               ('YL', [(795, 742), (804, 748), (803, 772), (796, 768)], 0.7, 0.005)) if SUS else ():
        j, sd, _, _ = F[ad_].cokgen(pz_(P_))
        i = F[ad_].i[j]
        m_ = orta(sd + 0.010 * (n_to[i] - 0.5) + 0.006 * (n_in[i] - 0.5), pay_) * gu_
        bas(F[ad_], j, m_, SOYUL[i])
        BOY[i] *= 1 - m_
    for x0_, y0_, bx_, by_ in ((-0.26, -0.31, 0.019, 0.009), (-0.33, -0.075, 0.006, 0.006)) if SUS else ():  # dudağın ön yüzünde iki döküntü
        m_ = orta((np.hypot((X - x0_) / bx_, (Y - y0_) / by_) - 1 + 0.9 * (n_to - 0.5)) * by_, 0.004) * (Z > 5.42) * (NZ2 > 0.3)
        boya(m_, SOYUL)
        BOY = BOY * (1 - m_)

    # ---- Dikey kuyruk: bayrak, seri numarası, bumerang, yıldızlar, dümenin çizgileri
    BAY = dik * orta(np.maximum(np.abs(Z + 5.8) - 0.195, np.abs(Y - 1.607) - 0.129))  # bayrak: perçinler boyanın altında, üstünde birkaç sürtme
    for r_, y1_ in ((lin(0x2F2D2B), 1.9), (lin(0xB72E2C), 1.65), (lin(0xE2C236), 1.564)):  # bantlar üst üste: aralarında zemin görünmez
        boyali(BAY * orta(Y - y1_), r_ * (1 + 0.10 * (n_or - 0.5) + 0.08 * (n_to - 0.5))[:, None])
    cb_ = np.clip((fbm(Z * 17 + 2 * YAN, Y * 150 + 5 * Z, Z * 0 + 3, 2).astype(np.float32) - 0.70) / 0.06, 0, 1) * np.clip((n_or - 0.48) / 0.08, 0, 1) * BAY
    boya(cb_ * np.where(Y > 1.65, 0.24, 0.12), lin(0xA79E82)[None])
    yazi_('F', 'f84fde_seri', -5.677, 1.426, 0.725, 0.043, YAZI, 0.95, 0.12)
    BUM = [(-6.564, 2.0159), (-6.53, 2.0011), (-6.497, 1.9864), (-6.463, 1.971), (-6.428, 1.9545), (-6.394, 1.9374), (-6.361, 1.9179), (-6.327, 1.9026), (-6.292, 1.8872), (-6.267, 1.876), (-6.25, 1.8701), (-6.233, 1.8725), (-6.208, 1.8796),
           (-6.173, 1.8996), (-6.139, 1.925), (-6.106, 1.9504), (-6.072, 1.9722), (-6.037, 1.994), (-6.003, 2.0147), (-5.97, 2.0289), (-5.936, 2.0418), (-5.918, 2.0477), (-5.901, 2.0436), (-5.895, 2.0389), (-5.901, 2.033), (-5.918, 2.0171),
           (-5.936, 2.0023), (-5.97, 1.9769), (-6.003, 1.951), (-6.037, 1.9244), (-6.072, 1.8973), (-6.106, 1.8701), (-6.139, 1.8465), (-6.173, 1.8223), (-6.208, 1.7999), (-6.233, 1.7875), (-6.25, 1.784), (-6.267, 1.7864), (-6.292, 1.7934),
           (-6.327, 1.8135), (-6.361, 1.8294), (-6.394, 1.8524), (-6.428, 1.8707), (-6.463, 1.8926), (-6.497, 1.9138), (-6.53, 1.9268), (-6.564, 1.9504), (-6.582, 1.9681), (-6.603, 1.9976), (-6.59, 2.0188)]
    doldur('F', ('c', BUM), KIRMIZI, 0.98 * SUS)
    for z0_, y0_ in ((-7.067, 2.437), (-6.80, 2.379), (-6.757, 2.250), (-6.956, 2.19), (-6.675, 2.124), (-6.801, 1.965), (-6.602, 1.762)) if SUS else ():
        doldur('F', ('c', [(z0_ + 0.0735 * (1 if n_ % 2 == 0 else 0.4) * math.cos(math.radians(90 + 36 * n_)), y0_ + 0.0735 * (1 if n_ % 2 == 0 else 0.4) * math.sin(math.radians(90 + 36 * n_))) for n_ in range(10)]), KIRMIZI, 0.98)
    dum = dik * orta(Z - np.interp(Y, [0.468, 1.1, 2.55], [-5.572, -5.96, -6.727]))  # dümen
    dum = np.maximum(dum, gov * (A < 0.1) * (Y > 0.41) * (Z < -5.6)) * SUS  # altındaki sabit kama
    s_ = 4.3055 - (Y - 0.42 * Z)
    q_ = np.mod(s_, 0.142)
    ciz = orta(np.maximum(-q_, q_ - 0.0758) * 0.922) + orta((0.142 - q_) * 0.922) * (s_ > -0.03)
    ara_b = orta(-s_) * orta(s_ - 11 * 0.142)
    boyali(dum * ara_b * (1 - np.clip(ciz, 0, 1)) * 0.42, lin(0xD3D0C6)[None])
    boyali(dum * ara_b * np.clip(ciz, 0, 1) * 0.98, kir)
    # Dümenin arka kenarında, çizgilerin üst yarısında düz kırmızı şerit
    boyali(dum * orta(np.abs(Y - 1.206) - 0.221) * orta(Z - np.interp(Y, [0.985, 1.15, 1.427], [-6.455, -6.52, -6.625])) * 0.98, kir)

    # ---- Uyarılar ve küçük yazılar
    cerceve('YL', ('d', 3.42, 0.455, 0.072), 0.015, KIRMIZI)
    doldur('YL', ('d', 3.42, 0.455, 0.048), KIRMIZI)
    for k_ in range(3):
        satir('YL', 3.29 + 0.03 * (k_ == 2), 3.44, 0.29 - 0.028 * k_, 0.020, lin(0x8E2533), 7 + k_, 0.95)
    doldur('YL', ('k', 1.965, 2.195, 0.612, 0.662, 0.004), KIRMIZI)
    doldur('YL', ('c', [(2.18, 0.638), (2.13, 0.652), (2.13, 0.644), (1.99, 0.644), (1.99, 0.632), (2.13, 0.632), (2.13, 0.622)]), SARI)
    for ad_, z0_, z1_, y0_, bo_, no_ in (('YL', 2.96, 3.18, 0.605, 0.018, 21), ('Y', 2.17, 2.44, 0.787, 0.017, 81), ('YL', 2.99, 3.15, 0.578, 0.018, 22), ('YL', 2.38, 2.5, 0.632, 0.018, 23), ('YL', 4.0, 4.16, 0.268, 0.021, 24),
                                         ('YL', 4.02, 4.16, 0.243, 0.021, 25), ('YL', 4.86, 5.1, -0.33, 0.016, 26), ('YL', 3.34, 3.58, 0.062, 0.020, 27), ('YR', 3.3, 3.56, 0.215, 0.020, 28), ('YR', 3.34, 3.5, 0.19, 0.016, 29)):
        satir(ad_, z0_, z1_, y0_, bo_, YAZI, no_, 0.95)
    cerceve('Y', ('k', 2.255, 2.355, 0.737, 0.772, 0.004), 0.005, YAZI, 0.75)
    satir('Y', 2.27, 2.34, 0.754, 0.015, YAZI, 82, 0.85)
    satir('Y', 2.24, 2.36, 0.723, 0.014, YAZI, 83, 0.85)
    # Uyarı üçgenleri: beyaz kenarlı kırmızı, ucu aşağıda
    for ad_, (cz_, cy0, cy1, yg_) in (('YL', (1.96, 0.435, 0.265, 0.12)), ('YR', (1.62, 0.59, 0.43, 0.12))):
        doldur(ad_, ('c', [(cz_ + yg_, cy0), (cz_ - yg_, cy0), (cz_, cy1)]), KREM)
        ic_ = 0.014
        doldur(ad_, ('c', [(cz_ + yg_ - ic_ * 1.9, cy0 - ic_), (cz_ - yg_ + ic_ * 1.9, cy0 - ic_), (cz_, cy1 + ic_ * 1.9)]), KIRMIZI)
        for k_ in range(3):
            satir(ad_, cz_ - 0.055 + 0.014 * k_, cz_ + 0.055 - 0.014 * k_, cy0 - 0.035 - 0.026 * k_, 0.016, KREM, 30 + k_)
    for ad_, z0_, y0_, r_ in (('YR', 4.105, -0.04, 0.034), ('YL', 4.065, -0.01, 0.039)):
        doldur(ad_, ('d', z0_, y0_, r_), KIRMIZI)
        doldur(ad_, ('k', z0_ - 0.021, z0_ + 0.021, y0_ - 0.012, y0_ + 0.012, 0.008), BEYAZ, 0.85 if ad_ == 'YR' else 0.7)
    j, sd, _, _ = F['GL'].sekil(('k', 0.035, 0.28, 0.775, 1.2, 0.01))
    bb(F['GL'], j, orta(np.abs(sd) - 0.008) * orta(0.047 - X[F['GL'].i[j]]), KIRMIZI)
    serit('T', [(0.028, 0.054), (0.287, 0.054)], 0.016, KIRMIZI)
    for ad_, z0_ in (('YL', 0.645), ('YR', 0.455)):
        for k_ in range(3):
            satir(ad_, z0_ - 0.045 + 0.01 * (k_ == 1), z0_ + 0.045 - 0.01 * (k_ == 1), 0.44 - 0.024 * k_, 0.017, YAZI, 40 + k_, 0.9)
        for s1_ in (1, -1):
            cerceve(ad_, ('k', z0_ + s1_ * 0.035 - 0.014, z0_ + s1_ * 0.035 + 0.014, 0.32, 0.36, 0.006), 0.006, YAZI, 0.7)
    for z0_, z1_, y0_ in ((-0.69, -0.59, 0.32), (-0.69, -0.61, 0.297), (-1.29, -1.19, 0.148), (-1.28, -1.21, 0.124)):
        satir('Y', z0_, z1_, y0_, 0.016, YAZI, int(-z0_ * 100), 0.85)
    satir('KL', 2.03, 2.25, -0.255, 0.017, YAZI, 50, 0.9)
    satir('KR', 2.03, 2.25, -0.24, 0.017, YAZI, 50, 0.9)
    satir('Y', 1.85, 2.03, -0.565, 0.016, KIRMIZI, 51, 0.85)
    cerceve('YL', ('k', 1.98, 2.21, -0.69, -0.61, 0.006), 0.006, YAZI, 0.5)
    satir('YL', 2.0, 2.19, -0.65, 0.018, KIRMIZI, 52, 0.9)
    satir('YL', -2.67, -2.55, -0.285, 0.016, YAZI, 53, 0.85)
    for k_ in range(4):
        satir('F', -5.75, -5.655, 0.89 - 0.022 * k_, 0.016, YAZI, 60 + k_, 0.85)
    yazi_('Y', 'f84f_jet', -5.43, -0.24, 0.59, 0.045, lin(0xC02A26), 0.95, 0.1)
    # Boşaltma kepçesinin (models.ts streakBrd) oturduğu dört vidalı levha
    cerceve('YR', ('c', [(-4.168, -0.308), (-4.016, -0.308), (-4.01, -0.384), (-4.186, -0.4)]), 0.005, YAZI, 0.6)
    for z0_, y0_ in ((-4.155, -0.32), (-4.03, -0.32), (-4.026, -0.371), (-4.168, -0.385)):
        doldur('YR', ('d', z0_, y0_, 0.005), YAZI, 0.75)
    # Burun takımının kapaklarında talimat
    for ad_, z0_, z1_, n_ in (('DR', 4.34, 4.52, 4), ('DL', 5.08, 5.15, 2)):
        j = np.flatnonzero((F[ad_].u > z0_) & (F[ad_].u < z1_))
        if len(j):
            yo_ = float(F[ad_].v[j].min() + F[ad_].v[j].max()) / 2
            for k_ in range(n_):
                satir(ad_, z0_ + 0.02 * (k_ % 2), z1_ - 0.015 * (k_ == n_ - 1), yo_ + 0.027 * ((n_ - 1) / 2 - k_), 0.017, YAZI, 90 + k_, 0.9)
    # Kanat üstü: sol kökte elle çizilmiş kırmızı işaret (süs), uçlarda küçük yazılar
    sol_ = F['WU']
    sl_ = (X[sol_.i] > 0) * SUS
    el_ = [(0.49, 1.455), (0.47, 1.52), (0.44, 1.58), (0.44, 1.655), (0.47, 1.73), (0.49, 1.79), (0.32, 1.79), (0.22, 1.755), (0.07, 1.745), (0.07, 1.475), (0.2, 1.48), (0.34, 1.455)]
    j, sd, _, _ = sol_.sekil(('c', el_))
    bb(sol_, j, orta(np.abs(sd) - 0.009) * sl_[j], KIRMIZI, 0.95)
    j, sd, _, _ = sol_.sekil(('k', 0.44, 0.8, 1.583, 1.655, 0.004))
    bb(sol_, j, orta(sd) * sl_[j], KIRMIZI, 0.95)
    satir('WU', -2.72, -2.55, 5.04, 0.02, YAZI, 70, 0.7)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi parça parça kirli; çizgi asıl kabartmadan, ışıktan okunur
    boyl = np.clip(BOY, 0, 1)
    metal = 1 - boyl
    koyu_b = np.clip(boyl * (K.sum(-1) < 0.35), 0, 1)
    kuU, kuA = kuy & (NY > 0), kuy & (NY <= 0)
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, 0.9, np.where(dik, 0.55, np.where(kuU, 0.75, 0.8))).astype(np.float32) * (1 - 0.35 * boyl)
    # Perçin sırasının çukurunda kir: çerçeve aralığınca yumuşak kahve kolonlar
    boya(np.clip(cek * np.where(gvd, 0.08, np.where(dik, 0.05, 0.08)) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b) * (1 - 0.5 * boyl), KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.10 + 0.26 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.7)
    # Kanatta ve kuyrukta dikişlerin çevresi geniş ve yumuşak kahverengi (üstten görünüşte en belirgin iz)
    gh = cav2.reshape(TEX // 4, 4, TEX // 4, 4).mean((1, 3))
    gh = f1_(bula(np.repeat(np.repeat(bula(gh, 7), 4, 0), 4, 1), 6))
    gh = np.clip(gh * 5.0, 0, 1) * yum((g_((3.1, 3.1, 3.1), 6) - 0.38) / 0.24) * (1 - koyu_b) * (1 - 0.5 * boyl)
    K = K * (1 - (gh * np.where(kuy, 0.28, np.where(gvd, 0.13, 0.09)))[:, None] * np.array([0.72, 1.0, 1.35], np.float32))
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.09 + 0.14 * lek) * (1 - koyu_b) * kir_g, KAH * 1.5)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.34 * ky_ + 0.08) * (0.72 + 0.55 * n_or), 0, 0.6) * np.where(koyu_b > 0.5, 0.5, 1) * np.where(kuy, 0.85, 1), KAH * np.where(gvd, 0.9, 1.15)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    boya(nk_ * np.clip(np.where(gvd, 0.40, np.where(dik, 0.32, 0.32)) * (0.55 + 0.8 * n_or), 0, 0.9) * np.clip(1 - koyu_b - ISR, 0, 1) * ~SIY_A * (1 - 0.8 * BAY) * (1 - 0.35 * boyl), KAH * 0.95)
    boya(nk_ * (1 - BAY) * np.maximum(0.30 * koyu_b * (1 - ISR) * (0.4 + np.clip((n_or - 0.34) / 0.2, 0, 1)), 0.45 * ISR * np.clip((n_or - 0.60) / 0.06, 0, 1)), lin(0xBDBBB2)[None])
    boya(nk_ * 0.35 * SIY_A * (hash3(np.floor(Z * 40).astype(np.int64), np.floor(Y * 40).astype(np.int64), np.floor(A * 9).astype(np.int64)) > 0.86), lin(0xE6E4DD)[None])  # tek tük perçin başı ovulmuş
    # Levha kenarı metalde sürtünmeden parlar
    K *= (1 + 0.10 * np.clip(ken, 0, 1) * metal * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, dikişlerin altından incelen izler, karında yağ
    sm_ = np.zeros(N_, np.float32)
    for z0_, gu_ in ((5.3, 0.6), (4.77, 0.7), (4.605, 0.5), (4.18, 0.4), (3.48, 0.9), (3.31, 0.9), (2.6, 0.3), (1.95, 0.6), (1.78, 0.8), (0.8, 0.3), (-0.45, 0.7), (-1.08, 0.5), (-1.7, 0.6), (-2.53, 0.9), (-3.45, 0.6), (-4.27, 0.7), (-5.49, 0.8)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
    sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    boya(0.27 * onb * sm_ * gvd * (1 - is_) * (1 - 0.7 * boyl) * (1 - 0.9 * ISR) * (1 - 0.6 * ARMA), lin(0x5A4F41)[None])
    # Yanlarda ince düşey izler: resimlerdeki "taranmış" görünüş; altta sıklaşır
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    d3 = fbm(Z * 62.0 + 3 * YAN, Y * 2.6 + 2, Z * 0 + 6, 2).astype(np.float32)
    dik_i = np.clip(1.15 - np.abs(NY) * 0.9, 0, 1) * (1 - 0.7 * boyl)
    alt_ = np.clip((0.42 - Y) / 0.55, 0, 1)
    dus = onb * gvd * (1 - is_) * np.clip((0.5 * d1 + 0.3 * d2 + 0.2 * d3 - 0.45) / 0.17, 0, 1) * dik_i
    K = K * (1 - ((0.05 + 0.085 * alt_) * dus * (1 - 0.6 * ARMA))[:, None] * np.array([0.82, 1.0, 1.25], np.float32))
    K *= (1 + 0.03 * gvd * dik_i * np.clip((0.44 - 0.6 * d1 - 0.4 * d3) / 0.14, 0, 1))[:, None]
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.48) / 0.16, 0, 1)
    sz_ = np.zeros(N_, np.float32)
    for y0_, z0_, z1_, bo_, gu_ in ((0.17, 3.5, 5.2, 0.34, 0.9), (0.085, 1.8, 3.28, 0.4, 1.0), (0.65, -0.45, 3.4, 0.36, 0.7), (0.36, -2.5, -1.7, 0.3, 0.8), (0.05, -5.45, -2.55, 0.34, 1.0), (0.42, -5.4, -4.9, 0.4, 0.9),
                                    (-0.25, 3.0, 3.24, 0.4, 0.8), (-0.3, 2.1, 2.45, 0.5, 1.1), (-0.3, 1.75, 1.95, 0.45, 1.0), (-0.33, 1.2, 1.72, 0.35, 0.9), (-0.37, 0.2, 0.9, 0.3, 0.9), (0.02, -0.95, -0.55, 0.2, 0.8),
                                    (0.05, -1.41, -1.08, 0.2, 0.7), (-0.36, -2.62, -2.4, 0.25, 0.9), (0.2, -5.52, -5.35, 0.5, 0.8), (0.46, -3.4, -2.55, 0.4, 0.7), (0.6, 0.2, 1.7, 0.4, 0.5)):
        sz_ = np.maximum(sz_, gu_ * np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(np.clip(0.29 * sz_ * ak_, 0, 0.5) * gvd * (np.abs(NX) > 0.25) * (1 - 0.75 * boyl) * (1 - 0.8 * ARMA) * (1 - 0.7 * ISR), lin(0x5F5341)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar
    bant = np.zeros(N_, np.float32)
    for z_, ge_, gu_ in ((2.6, 0.04, 0.4), (1.03, 0.05, 0.5), (0.35, 0.04, 0.5), (-1.7, 0.05, 0.6), (-2.02, 0.04, 0.5), (-2.53, 0.05, 0.8), (-3.0, 0.04, 0.5), (-3.45, 0.05, 0.6), (-3.86, 0.04, 0.5), (-4.27, 0.05, 0.8), (-4.62, 0.05, 0.5), (-5.05, 0.05, 0.7), (-5.44, 0.05, 0.8)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * gvd * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1)) * (1 - 0.8 * boyl)
    K = K * (1 - (0.18 * bant)[:, None] * np.array([0.88, 1.0, 1.16], np.float32))
    # Karın: silme bulutları, yağ ve hidrolik izleri; hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = gvd * (1 - is_) * np.clip((ara(Z, [(5.5, -0.26), (3, -0.24), (1, -0.28), (-3, -0.24), (-5.5, -0.18)]) - Y) / 0.3, 0, 1)
    boya(altm * (0.12 + 0.30 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.8 * boyl) * (1 - 0.9 * ISR), lin(0x5C5449)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((3.85, 0.26, 1.5, 0.40), (-1.05, 0.50, 1.6, 0.45), (2.2, 0.45, 1.2, 0.35), (-3.45, 0.35, 1.6, 0.35)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * gvd * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3A3026)[None])
    # Namluların ardında barut isi: burunda ve kanat kökünde geriye uzanan ince duman
    for z0_, y0_, bo_, gu_, ms_ in ((4.95, 0.31, 1.3, 0.34, gov & (A > 0.15)), (1.7, -0.22, 1.5, 0.42, (gov | kan) & (A > 0.4) & (A < 1.1) & (Y < 0.02))):
        ge = z0_ - Z
        q = np.clip(1.2 - np.abs(Y - y0_ + 0.03 * np.clip(ge, 0, 2)) / (0.05 + 0.05 * np.clip(ge, 0, 1.4)), 0, 1) * np.clip((ge + 0.3) / 0.35, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * ms_ * (np.abs(NX) > 0.2)
        boya(np.clip(q * gu_ * (0.5 + 1.1 * (fbm(Y * 24 + 3, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32) - 0.3)), 0, 0.5) * (1 - 0.8 * boyl), lin(0x37322C)[None])
    # Kanat ve yatay kuyruk: uçuş yönünde ince izler, kökte basılan yer; altı daha kirli
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.06 * iz3 * kuy * (1 - 0.5 * boyl))[:, None] * np.array([0.85, 1.0, 1.25], np.float32))
    bn_ = np.clip(d_sp / 0.012, 0, 1) * np.clip((0.085 - d_sp) / 0.04, 0, 1) * (A > 0.95) * (A < 2.7) * (NY > 0.3) * kan
    boya(bn_ * 0.30 * (0.5 + 0.8 * n_or) * (1 - 0.5 * boyl), lin(0x6A6052)[None])
    boya(kanU * 0.26 * np.clip((1.75 - A) / 0.7, 0, 1) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1) * (1 - 0.6 * boyl), lin(0x7E7868)[None])
    boya(kuA * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.15 * (1 - 0.5 * boyl), lin(0x6E675B)[None])
    # Hücum kenarında toz ve ince aşınma
    le_ = np.clip((NZ2 - 0.6) / 0.3, 0, 1) * (kuy | dik)
    K *= (1 - 0.10 * le_ * np.clip((n_in - 0.4) / 0.2, 0, 1) * (1 - 0.5 * boyl))[:, None]
    # Dikey kuyruk: yatık kir izleri, dibinde sarı leke
    kd2 = dik * np.clip((fbm((Z + 0.75 * Y) * 9, Y * 1.1, Z * 0 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.06 * kd2 * (1 - 0.6 * boyl))[:, None] * np.array([0.8, 0.97, 1.28], np.float32))
    boya(dik * 0.28 * np.clip((0.78 - Y) / 0.2, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1) * (1 - 0.6 * boyl), lin(0x6E6148)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.13 * cx_ * ~SIY_A)[:, None]
    # Haçların siyahı: sağda güneşin yediği yumuşak düşey izler, ince sürtmeler; solda ön kolun ucunda döküntü. Gölgelendirici, çevresinden açık
    # yeri haçta aşınmış gösterir (oran 1,12'de başlar, 1,4'te altındaki metal görünür)
    hc_ = fbm(Z * 27 + 5, Y * 1.3 + 2, YAN * 6, 3).astype(np.float32)
    hs_ = np.clip((np.maximum(fbm(Z * 8 + 3, Y * 95, YAN * 3, 2), fbm(Z * 90, Y * 9 + 4, YAN * 5, 2)).astype(np.float32) - 0.70) / 0.05, 0, 1) * np.clip((n_or - 0.45) / 0.1, 0, 1)
    hd_ = np.clip((g_((44, 60, 38), 41) - 0.60) / 0.04, 0, 1) * np.clip(1 - np.abs(Y - 0.075) / 0.032, 0, 1) * np.clip((Z + 3.27) / 0.05, 0, 1) * (YAN > 0)
    K *= (1 + SIY_A * gvd * np.clip(np.where(YAN < 0, 0.15, 0.05) * np.clip((hc_ - 0.50) / 0.10, 0, 1) + 0.08 * hs_ + 0.8 * hd_, 0, 0.8))[:, None]
    # Dökülme: boyalı yerin levha kenarında, dikişinde ve perçinlerinde altındaki metal görünür
    hx_ = g_((30, 30, 30), 5)
    dok = boyl * (hx_ > 0.86 + 0.05 * ISR - 0.09 * np.clip(cv * 1.4, 0, 1) - 0.07 * np.clip(ken, 0, 1) - 0.06 * le_) * (1 - MATB) * ~yat
    boya(dok * 0.8, lin(0xA9A8A4) * (1 + 0.2 * b2)[:, None])
    BOY = BOY * (1 - dok)
    # İnce kir lekeleri her yerde
    K *= (1 - 0.07 * np.clip((n_in - 0.6) / 0.2, 0, 1) - 0.04 * np.clip((n_or - 0.55) / 0.2, 0, 1))[:, None]

    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar): kanat ve kuyruk mat kaplama, yarı metal
    PAY1 = np.clip(BOY, 0, 1)
    PAY1 = np.maximum(PAY1, np.where(kuy, 0.54, np.where(dik, 0.57, np.where(kb_, 0.60, np.where(ka_, 0.55, np.where(boru, 0.8, 0))))))
    PAY1 = np.maximum(PAY1, np.clip(0.36 * sm_ * gvd + 0.36 * bant + 0.4 * altm * yg_ + 0.24 * sz_ * ak_ * gvd, 0, 0.5))  # kir metalin parlamasını örter
    PAY1 = np.maximum(PAY1, 0.45 * is_)
    PAY1 = np.where(dud_ic & (BOY < 0.5), 0.5, PAY1)
    PAY1 = np.where((ISR > 0.02) & gvd, np.minimum(PAY1, 0.38), PAY1)
    KIR1 = np.clip(0.55 * altm + 0.28 * dus * (0.6 + 0.6 * alt_) + 0.40 * sm_ + 0.45 * bant + 0.45 * np.clip(halo * 2.2, 0, 1) * lek + 0.28 * sz_ * ak_, 0, 1)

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
    # ---- Parlaklık: cila levhadan levhaya ve bulut bulut değişir; kir ve mat boya söndürür (kullanıcı: "ayna gibi" olmasın)
    g1 = 0.68 + 0.16 * (hr_ - 0.5) + 0.18 * b1 + 0.11 * b2 + 0.08 * cz
    g1 = np.where(kuy, 0.555 + 0.10 * (hr_ - 0.5) + 0.14 * b1 + 0.10 * b2 + 0.10 * iz, np.where(dik, 0.58 + 0.10 * (hr_ - 0.5) + 0.14 * b1 + 0.10 * b2, g1))
    g1 = np.where(kapak, 0.42 + 0.14 * b1 + 0.12 * b2, g1)
    g1 = g1 * (1 - is_) + (0.58 + 0.2 * b1 + 0.2 * (ban_ - 0.45)) * is_
    g1 = g1 * (1 - 0.40 * KIR1)
    bp_ = np.where(koyu_b > 0.5, 0.40, 0.49) + 0.16 * b1 + 0.12 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    bp_ = bp_ * (1 - MATB) + (0.22 + 0.10 * (n_or - 0.5) + 0.12 * (sur_ - 0.5)) * MATB
    bp_ = bp_ * (1 - ISR) + (0.24 + 0.08 * b1 + 0.05 * (n_or - 0.5)) * ISR
    b0_ = np.clip(BOY, 0, 1)
    g1 = g1 * (1 - b0_) + bp_ * (1 - 0.3 * KIR1) * b0_
    g1 = np.where(boru, 0.12, g1) * (1 - 0.9 * YARIK)
    g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
    DE_PARLAK, DE_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
    # Takım kapakları açık pişer: kapalıyken gövdeyle bir olan yüzlerde ve yuvaların çevresinde gölge tutulmaz ('golge' adımı okur)
    DE_ACIK = np.zeros((TEX * TEX,), np.float32)
    DE_ACIK[ci2] = np.maximum(np.maximum(gov * np.clip((-0.30 - Y) / 0.08, 0, 1) * np.clip((5.37 - Z) / 0.12, 0, 1) * np.clip((Z - 3.73) / 0.12, 0, 1),
                                         (kanA | (gov & (Y < -0.1))) * np.clip((A - 0.54) / 0.12, 0, 1) * np.clip((3.28 - A) / 0.12, 0, 1) * np.clip((0.24 - Z) / 0.12, 0, 1) * np.clip((Z + 1.1) / 0.12, 0, 1)), kapak * 1.0)
    DE_ACIK = DE_ACIK.reshape(TEX, TEX)
    print('PARLAKLIK', 'orta', round(float(np.median(g1)), 3), 'gövde', round(float(np.median(g1[gvd])), 3), 'kanat', round(float(np.median(g1[kuy])), 3), 'kuyruk', round(float(np.median(g1[dik])), 3))
    del F, K

if ADIM == 'parlaklik':
    spec, PAINT2 = DE_PARLAK, DE_BOYA

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    a_ = np.maximum(a_, 0.94 * DE_ACIK)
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
