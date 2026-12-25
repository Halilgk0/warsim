# A-4B Skyhawk'ın kendi dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: bolge, dikis, boya, son, parlaklik);
# değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yan yüzde y, üstte ve altta x, kanatta ve yatay
# kuyrukta |x|. z burun, +x sol kanat. Panel, perçin sırası, kapak ve yazı yerleri fotoğraflardan ölçüldü.
# Boya: ABD donanmasının 1955 sonrası düzeni: açık martı grisi üst ve yanlar, beyaz alt ve kumanda yüzeyleri; ön camın önü mat siyah, hava
# ağzının dudağı ve slatın arkasındaki sabit burun kırmızı. Filo, gemi ve pilot işareti yoktur.
if ADIM == 'bolge':
    class SF:
        """Bir yüzün pikselleri, z'ye göre sıralı tek boyutlu dizilerde. u = z, v = yandan y / üstten x; s: izdüşüm düzleminden yüzeye ölçek;
        w: dik çizgide perçin koordinatı (çevre boyu)."""

        def __init__(self, m, u, v, n=None, w=None):
            i = np.flatnonzero(m)
            u_ = u.reshape(-1)[i]
            o = np.argsort(u_, kind='stable')
            self.i = i[o]
            self.u = u_[o].astype(np.float32)
            self.v = v.reshape(-1)[self.i].astype(np.float32)
            self.s = np.ones(len(i), np.float32) if n is None else (1 / np.clip(np.abs(n.reshape(-1)[self.i]), 0.3, 1)).astype(np.float32)
            self.w = self.v if w is None else w.reshape(-1)[self.i].astype(np.float32)
            self.h = np.zeros(len(i), np.float32)
            self.c = np.zeros(len(i), np.float32)
            self.p = np.zeros(len(i), np.float32)

        def sec(self, u0, u1, v0, v1):
            a, b = np.searchsorted(self.u, (u0, u1))
            return a + np.flatnonzero((self.v[a:b] >= v0) & (self.v[a:b] <= v1))

        def dogru(self, p0, p1, pay=0.06):
            # Doğru parçası: yüzeydeki işaretli uzaklık, boyuna koordinat (m), parçanın içinde mi
            (u0, v0), (u1, v1) = p0, p1
            j = self.sec(min(u0, u1) - pay, max(u0, u1) + pay, min(v0, v1) - pay, max(v0, v1) + pay)
            du, dv, s = self.u[j] - u0, self.v[j] - v0, self.s[j]
            tu, tv = u1 - u0, v1 - v0
            d = (du * tv - dv * tu) / np.sqrt(tv * tv + (tu / s) ** 2)
            t = (du * tu + dv * tv) / (tu * tu + tv * tv)
            if abs(tv) > 1.5 * abs(tu):
                al = self.w[j] * math.sqrt(1 + (tu / tv) ** 2)
            else:
                al = t * np.sqrt(tu * tu + (tv * s) ** 2)
            e = 0.002 / math.hypot(tu, tv)
            return j, d, al, (t > -e) & (t < 1 + e)

        def oluk(self, j, g, k=1.0):
            self.h[j] = np.minimum(self.h[j], -0.0005 * SG * k * g)
            self.c[j] = np.maximum(self.c[j], g * min(1.0, k))

        def nokta(self, j, a, d, r, k=1.0, kir=1.0):
            # Perçin ya da vida başı: a boyuna, d enine uzaklık
            q = np.sqrt(a * a + d * d)
            self.h[j] = np.minimum(self.h[j], -0.00016 * RG * k * np.clip(1 - q / (r * RW), 0, 1))
            self.p[j] = np.maximum(self.p[j], kir * np.clip(1.35 - q / (r * RW), 0, 1))

        def cizgi(self, pts, k=1.0, gen=1.0, per=0, offs=(-0.017, 0.017), vida=0, voff=(-0.02,), kir=1.0):
            for a, b in zip(pts[:-1], pts[1:]):
                j, d, al, m = self.dogru(a, b)
                if k:
                    self.oluk(j, seam(d, 0.0022 * gen) * m, k)
                for o in (offs if per else ()):
                    self.nokta(j, np.mod(al, per) - per / 2, np.where(m, d - o, 9), 0.0026, kir=kir)
                for o in (voff if vida else ()):
                    self.nokta(j, np.mod(al, vida) - vida / 2, np.where(m, d - o, 9), 0.0042, 1.5, kir)

        def kutu(self, z0, z1, v0, v1, r=0.012, pay=0.05):
            # Köşesi yuvarlak dikdörtgen: işaretli uzaklık (içi eksi), en yakın kenar boyunca koordinat ve o kenarın yarı boyu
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
                en = np.where(m, q, en)
                al = np.where(m, (t - 0.5) * L, al)
                yb = np.where(m, L / 2, yb)
                if v0 != v1:
                    ic ^= ((v0 > V) != (v1 > V)) & (U < (u1 - u0) * (V - v0) / (v1 - v0) + u0)
            return j, np.where(ic, -en, en), al, yb

        def daire(self, z0, v0, r, pay=0.04):
            j = self.sec(z0 - r - pay, z0 + r + pay, v0 - r - pay, v0 + r + pay)
            du, dv = self.u[j] - z0, (self.v[j] - v0) * self.s[j]
            q = np.hypot(du, dv)
            return j, q - r, np.arctan2(dv, du) * r, np.full(len(j), math.pi * r, np.float32)

        def sekil(self, sk):
            return self.kutu(*sk[1:]) if sk[0] == 'k' else self.cokgen(list(sk[1])) if sk[0] == 'c' else self.daire(*sk[1:])

        def kapak(self, sk, k=1.0, gen=1.0, vida=0.0, ic=0.018, r=0.0036):
            j, sd, al, yb = self.sekil(sk)
            if k:
                self.oluk(j, seam(sd, 0.0022 * gen), k)
            if vida:
                n = np.maximum(np.rint(2 * yb / vida), 1)
                p = 2 * yb / n
                self.nokta(j, np.mod(al + yb, p) - p / 2, sd + ic, r, 1.4)

    # Kanat üstündeki yerler fotoğraftan önceki (daha ince) kesitle ölçüldü. Görüş eğik olduğu için yüzey yükselince ölçülen yer biraz arkaya
    # kayar: sk_kay, pikselin z'sini ölçünün yapıldığı yüzeydeki z'ye çevirir.
    SK_ESKI = [[0.5, -0.768, 1.91, 4.31, 0.31], [0.93, -0.76, 1.53, 3.93, 0.28], [1.31, -0.74, 1.19, 3.59, 0.245], [1.69, -0.725, 0.85, 3.25, 0.21], [2.61, -0.692, 0.02, 2.42, 0.135], [3.38, -0.668, -0.66, 1.74, 0.09],
               [3.76, -0.66, -1.0, 1.4, 0.07], [3.9, -0.657, -1.155, 1.245, 0.062], [3.99, -0.657, -1.315, 1.085, 0.055], [4.085, -0.655, -1.475, 0.925, 0.048], [4.13, -0.655, -1.64, 0.76, 0.042],
               [4.16, -0.655, -1.81, 0.59, 0.036], [4.18, -0.655, -1.98, 0.42, 0.03], [4.192, -0.655, -2.14, 0.26, 0.02]]

    def sk_ust(W_, ax_, z_, kam):
        # Kanat üst yüzünün y'si: NACA dört haneli kalınlık ve ortalama çizgi (en yükseği veterin %30'unda)
        w_ = np.array([r_[:5] for r_ in W_], np.float64)
        y0_, le_, ve_, t_ = (np.interp(ax_, w_[:, 0], w_[:, k_]) for k_ in (1, 2, 3, 4))
        f_ = np.clip((le_ - z_) / ve_, 0, 1)
        na_ = 5 * (0.2969 * np.sqrt(f_) - 0.126 * f_ - 0.3516 * f_ ** 2 + 0.2843 * f_ ** 3 - 0.1036 * f_ ** 4)
        return y0_ + t_ * na_ + kam * ve_ * np.where(f_ < 0.3, (0.6 * f_ - f_ ** 2) / 0.09, (0.4 + 0.6 * f_ - f_ ** 2) / 0.49)

    def sk_kay(ax_, z_):
        return (0.74 * (sk_ust(WR, ax_, z_, 0.013) - sk_ust(SK_ESKI, ax_, z_, 0.0))).astype(np.float32)

    def sk_yuzler(x_, y_, z_, nx_, ny_, nz_, M):
        """Yüzler (L/R): Y yandan bütün orta kısım (gövde, yüzgeç, dümen, hava freni), G gövdenin çevresi (çerçeveler), R hava ağzı gövdesi,
        D takım kapaklarının dış yüzü, P kanat altı kaportasının yanı. T sırt, B karın (işaretli x), WU/WL kanat, SU/SL yatay kuyruk."""
        hc = np.interp(z_, HZ[:, 0], (HZ[:, 2] + HZ[:, 3]) / 2)
        cev = np.arctan2(y_ - hc, np.abs(x_)) * np.hypot(x_, y_ - hc)
        ax_ = np.abs(x_)
        out = {}
        for ad, m in (('L', x_ > 0), ('R', x_ < 0)):
            out['Y' + ad] = SF(M['orta'] & m & (nx_ * x_ > 0) & (np.abs(nx_) > 0.2), z_, y_, nx_)
            out['G' + ad] = SF(M['gov'] & m, z_, y_, None, cev)
            out['R' + ad] = SF(M['agz'] & m, z_, y_, None, cev)
            out['D' + ad] = SF(M['kap'] & m & (nx_ * x_ > 0) & (np.abs(nx_) > 0.35), z_, y_, nx_)
            out['P' + ad] = SF(M['kab'] & m & (np.abs(nx_) > 0.3), z_, y_, nx_)
        out['T'] = SF(M['orta'] & (ny_ > 0.2), z_, x_, ny_)
        out['B'] = SF(M['alt'] & (ny_ < -0.2), z_, x_, ny_)
        wu_ = M['kan'] & (ny_ > 0.02)
        zk_ = z_.copy()
        zk_[wu_] += sk_kay(ax_[wu_], z_[wu_])
        out['WU'], out['WL'] = SF(wu_, zk_, ax_, ny_), SF((M['kan'] | M['alt']) & (ny_ < -0.02), z_, ax_, ny_)
        out['SU'], out['SL'] = SF(M['yat'] & (ny_ > 0.02), z_, ax_, ny_), SF(M['yat'] & (ny_ < -0.02), z_, ax_, ny_)
        return out

    def sk_yuz(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'R': ('RL', 'RR'), 'D': ('DL', 'DR'), 'P': ('PL', 'PR'), 'W': ('WU', 'WL'), 'S': ('SU', 'SL')}.get(ad, (ad,))

    # ---------------------------------------------------------------- bölgeler
    sk_dis = nx * np.sign(x) * (ax - 0.5) + ny * (y - 0.11)  # hava ağzının ortasından dışa bakma
    sk_dudak = fus & (z > 1.84) & (z < 2.17) & (ax > 0.33) & (y > -0.38) & (y < 0.58) & (sk_dis < -0.02)  # dudağın iç yüzü
    # Ön gövdenin z 2,1'deki yarı eni (armut kesit): bunun dışında kalan yüz hava ağzı gövdesidir
    sk_px = 0.615 * np.clip(1 - np.clip(np.abs(y + 0.455) / np.where(y > -0.455, 1.234, 0.47), 0, 1) ** 2.15, 0, 1) ** 0.465
    sk_sirt = np.interp(z, [-0.6, -0.2, 0.2, 0.5, 1.3, 1.5, 2.0, 2.2], [0.275, 0.283, 0.3, 0.31, 0.318, 0.332, 0.335, 0.335])  # sırt levhasının dikişi
    sk_kok = fus & (z < 2.42) & (z > -2.45) & (y < -0.5) & (ax > 0.5) & (np.abs(ny) > 0.55)
    sk_slat = (pid == 5) & (y > -0.835) & (y < -0.57) & (ax > 1.62) & (z > -1.3) & (z < 0.95)
    sk_fren = (pid == 5) & (ax < 0.57) & (z < -2.8)
    sk_ortu = (pid == 5) & (ax > 0.85) & (ax < 1.27) & (y > -1.07) & (z > -0.935) & (z < 1.12)
    sk_ortN = (pid == 5) & (ax < 0.16) & (z > 2.88)
    sk_kap = (pid == 5) & ~sk_slat & ~sk_fren & ~sk_ortu & ~sk_ortN & ((y < -0.8) | (z > 2.7))
    sk_agz = fus & ~sk_dudak & ~sk_kok & (z > -1.78) & (z < 2.15) & (y > -0.43) & (ax > sk_sirt) & ((z < 2.02) | (ax > sk_px + 0.03))
    sk_kab = (((pid == 1) | (pid == 6)) & (ax > 0.86) & (ax < 1.28) & (z < 1.38) & (z > -2.42) & ((y < -0.905) | (y < -0.79) & (np.abs(nx) > 0.35))) | sk_ortu
    sk_yt = tailplane & (np.abs(nx) > 0.6) & (ax < 0.2)  # yatay kuyruk hizasında kaportanın yanı
    sk_gov = (fus & ~sk_dudak & ~sk_kok) | sk_yt
    # Kuyruk borusu: kabuğun ucundan (z -5,39) geriye, yanakların altında
    sk_bq = np.hypot(x / 0.3245, y / 0.3425)
    sk_boru = fus & (z < -5.28) & (sk_bq < np.where(z > -5.392, 0.962, 1.03))
    sk_m = dict(orta=(sk_gov | fin | rud | sk_fren) & ~sk_boru, gov=(sk_gov | sk_fren) & ~sk_boru, agz=sk_agz, kap=sk_kap, kab=sk_kab,
                kan=(wing | ail | flp | sk_slat | sk_kok) & ~sk_kab, alt=(fus & (y < -0.55) & (ny < -0.3)) | sk_ortN, yat=(tailplane & ~sk_yt) | elev)

    # ---------------------------------------------------------------- yerler
    SK_CIZ, SK_KAP = [], []

    def c_(yuz, pts, **k):
        SK_CIZ.append((yuz, pts, k))

    def dik_(yuz, zs, a, b, p=0.035, **k):
        # Yalnız perçin: dik sıralar (çerçeveler)
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **k)

    def yat_(yuz, vs, a, b, p=0.036, **k):
        # Yalnız perçin: boyuna sıralar (kirişler)
        for v_ in vs:
            c_(yuz, [(a, v_), (b, v_)], k=0, per=p, offs=(0.0,), **k)

    def kap(yuz, sk, ton=0.0, asin=0.0, renk=0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı; asin: kenarındaki
        # dökülmenin eni (m), renk 0 mavi gri astar, 1 koyu kahve
        SK_KAP.append((yuz, sk, ton, asin, renk, k))

    # ---- Burun: çerçeveler (tam çevre), sol yandaki büyük kapak, küçük işaretler
    SK_BURUN = [(5.495, -0.325), (5.40, -0.285), (5.0, -0.152), (4.93, -0.155), (4.885, -0.205), (4.888, -0.52), (4.905, -0.565), (4.95, -0.585), (5.45, -0.58), (5.495, -0.56), (5.512, -0.51)]
    kap('YL', ('c', SK_BURUN), 0.02, 0.007, 0, k=1.6, gen=1.8)
    c_('G', [(4.505, 0.3), (4.493, -0.48), (4.47, -0.9)], gen=1.3, per=0.034, offs=(-0.02, 0.02))
    c_('GR', [(5.235, 0.2), (5.235, -0.7)], gen=1.2, per=0.036, offs=(-0.018,))
    c_('GL', [(5.235, 0.2), (5.235, -0.2)], gen=1.2, per=0.036, offs=(-0.018,))
    dik_('G', (5.6, 5.745), 0.2, -0.75, 0.03)
    dik_('G', (4.88,), 0.3, -0.72)
    dik_('G', (4.27, 4.235), 0.35, 0.13, 0.03)
    c_('YL', [(5.51, -0.655), (4.493, -0.655)], per=0.04, offs=(0.018,))
    c_('YR', [(4.5, -0.735), (4.9, -0.732), (5.55, -0.69)], per=0.045, offs=(-0.018,))
    c_('YL', [(4.89, -0.676), (4.866, -0.828)])
    c_('YR', [(4.9, -0.73), (4.87, -0.88)])
    kap('Y', ('c', [(4.695, -0.046), (4.52, -0.036), (4.505, -0.05), (4.515, -0.083), (4.69, -0.09), (4.702, -0.075)]), 0.03, 0.008, 0, gen=1.3)
    kap('Y', ('d', 4.549, -0.007, 0.008), -0.2, k=1.4)
    kap('YL', ('k', 4.08, 4.199, -0.271, -0.143, 0.006), 0.05, vida=0.034, ic=0.014, r=0.0028)
    c_('YL', [(4.493, -0.478), (3.03, -0.478)], gen=1.2, per=0.036, offs=(-0.017, 0.028))
    c_('YR', [(4.5, -0.515), (3.7, -0.513), (2.2, -0.505), (1.93, -0.503)], gen=1.5, per=0.045, offs=(0.022,))
    c_('YR', [(4.5, -0.525), (4.58, -0.533), (4.615, -0.56), (4.62, -0.6)], gen=1.3, vida=0.07)
    dik_('G', (3.945,), -0.5, -0.9)
    kap('Y', ('k', 2.81, 3.923, -0.857, -0.575, 0.035), 0.02, 0.006, 1, gen=1.4, vida=0.085, ic=0.022)
    kap('YL', ('k', 4.013, 4.197, -0.657, -0.572, 0.028), 0.03, 0.007, 1, gen=1.6)
    kap('YL', ('c', [(4.49, -0.732), (4.482, -0.687), (4.186, -0.681), (4.17, -0.692), (4.173, -0.78), (4.194, -0.785)]), 0.03, 0.005, 1, gen=1.3)
    for z0_ in (4.40, 4.33):
        kap('YL', ('k', z0_ - 0.02, z0_, -0.62, -0.58, 0.004), 0.08, k=0.8)
    dik_('G', (4.36, 4.12, 3.8, 3.62), -0.02, -0.47)
    dik_('G', (4.68, 5.06), -0.1, -0.64)
    # ---- Kokpitin yanı: kanopi eteği, çapraz dikişler, küçük kapaklar
    SK_ETEK = [(3.5, 0.255), (3.472, 0.196), (3.432, 0.185), (3.312, 0.2), (3.104, 0.252), (2.976, 0.3), (2.816, 0.364), (2.624, 0.444), (2.504, 0.511), (2.472, 0.58), (2.456, 0.692), (2.45, 0.76)]
    c_('Y', SK_ETEK, gen=1.4, k=1.2, per=0.042, offs=(0.02,))
    c_('Y', [(2.976, 0.42), (2.912, 0.436), (2.8, 0.58), (2.76, 0.692), (2.755, 0.8)], per=0.04, offs=(-0.02,))
    c_('Y', [(2.39, 0.77), (2.39, 0.45)], gen=1.2, per=0.04)
    c_('T', [(2.39, 0.33), (2.41, 0.0), (2.39, -0.33)], gen=1.2, per=0.04)
    c_('Y', [(2.76, 0.312), (2.4, 0.448), (2.112, 0.529), (1.93, 0.58)], gen=1.4, per=0.04, offs=(-0.018,))
    c_('Y', [(2.25, 0.48), (2.15, 0.447)])
    c_('G', [(2.728, 0.401), (2.768, 0.292), (2.8, 0.18), (2.88, -0.028), (2.96, -0.252), (3.032, -0.476)], gen=1.3, per=0.034, offs=(-0.02, 0.02))
    kap('Y', ('k', 3.349, 3.397, 0.113, 0.265, 0.023), 0.1, 0.0, 1, gen=2.2, k=1.6)
    kap('YL', ('d', 3.05, 0.02, 0.105), 0.03, 0.016, 0, gen=1.6, vida=0.055, ic=0.02)
    dik_('G', (2.653, 2.512, 2.368, 2.216), 0.44, -0.86)
    dik_('G', (3.52, 3.36, 3.2), 0.17, -0.46)
    yat_('Y', (-0.54,), 2.75, 2.24)
    c_('Y', [(2.75, -0.542), (2.235, -0.535), (2.208, -0.68)], k=0.9)
    # Kanopinin arkasındaki kaportanın sınırı, yuvarlak anten levhası
    c_('T', [(2.1, 0.292), (1.9, 0.205), (1.7, 0.13), (1.6, 0.085), (1.53, 0.035), (1.512, 0.0), (1.53, -0.035), (1.6, -0.085), (1.7, -0.13), (1.9, -0.205), (2.1, -0.292)], gen=1.3)
    kap('T', ('d', 1.735, 0.0, 0.088), 0.0, 0.012, 0, gen=1.8, vida=0.05, ic=0.014)
    # ---- Hava ağzı gövdesi: dudak dikişi, çerçeveler, alt dikiş
    c_('R', [(1.945, 0.6), (1.927, 0.34), (1.927, -0.4)], gen=1.7, k=1.3, per=0.034, offs=(-0.022, 0.022))
    c_('G', [(1.927, -0.4), (1.927, -0.6)], k=0.9, per=0.036, offs=(0.018,))
    c_('Y', [(2.14, -0.168), (2.191, -0.216), (2.198, -0.264), (2.156, -0.325), (2.076, -0.37), (1.927, -0.402)], k=0.8)
    c_('R', [(1.5, 0.7), (1.481, 0.32), (1.479, -0.4)], gen=1.4, k=1.05, per=0.034, offs=(-0.023, 0.023))
    c_('R', [(0.455, 0.7), (0.455, -0.385)], gen=1.35, k=1.05, per=0.034, offs=(-0.02, 0.02))
    c_('G', [(0.455, -0.4), (0.455, -0.62)], k=0.9, per=0.036)
    c_('R', [(-0.592, 0.7), (-0.592, -0.41)], gen=1.4, k=1.1, per=0.034, offs=(-0.02, 0.02))
    c_('G', [(-0.592, -0.41), (-0.592, -0.62)], per=0.036)
    SK_ALT = [(2.0, -0.35), (1.927, -0.36), (1.66, -0.374), (1.18, -0.381), (0.0, -0.389), (-0.59, -0.398), (-1.752, -0.408)]
    c_('Y', SK_ALT, gen=1.5, k=1.1, per=0.034, offs=(-0.022,))
    dik_('R', (1.82, 1.708, 1.596, 1.356, 1.244, 1.135, 1.02, 0.903, 0.786, 0.671, 0.556, 0.351, 0.233, 0.119, -0.003, -0.115, -0.235, -0.347, -0.461), 0.7, -0.37)
    dik_('G', (1.82, 1.596, 1.356, 1.135, 0.903, 0.671, 0.351, 0.119, -0.115, -0.347, -0.723, -0.973, -1.229, -1.48), -0.41, -0.6)
    dik_('R', (-0.723, -0.848, -0.973, -1.104, -1.229, -1.352, -1.48, -1.608), 0.415, -0.39)
    yat_('Y', (-0.045,), 0.4, -0.58)
    c_('Y', [(-0.595, 0.431), (-1.176, 0.42), (-1.76, 0.412)], gen=1.4, per=0.036, offs=(-0.02,))
    yat_('Y', (0.5,), -0.6, -1.76)
    c_('G', [(-1.792, 0.6), (-1.76, 0.412), (-1.752, 0.3), (-1.747, -0.1), (-1.752, -0.7)], gen=1.7, k=1.3, per=0.034, offs=(-0.02, 0.02))
    # Sırt levhası (üstten): uzun dikişler, arka üst kaplama, yüzgecin dibi
    for s_ in (1, -1):
        c_('T', [(2.0, 0.335 * s_), (1.5, 0.332 * s_), (1.3, 0.318 * s_), (0.5, 0.31 * s_), (0.2, 0.3 * s_), (-0.2, 0.283 * s_), (-0.56, 0.275 * s_)], gen=1.8, k=1.4, per=0.042, offs=(0.018 * s_,))
        c_('T', [(-0.6, 0.538 * s_), (-1.0, 0.523 * s_), (-1.4, 0.506 * s_), (-1.72, 0.49 * s_)], gen=1.7, k=1.3, per=0.042, offs=(-0.02 * s_,))
        c_('T', [(-0.592, 0.0), (-0.62, 0.03 * s_), (-0.7, 0.055 * s_), (-0.85, 0.07 * s_), (-1.1, 0.098 * s_), (-1.4, 0.12 * s_), (-1.75, 0.14 * s_), (-2.0, 0.158 * s_), (-2.4, 0.166 * s_), (-2.66, 0.172 * s_),
                 (-3.3, 0.168 * s_), (-3.8, 0.155 * s_), (-4.0, 0.13 * s_)], gen=1.4, per=0.045, offs=(-0.02 * s_,))
        yat_('T', (0.1 * s_,), 1.45, -0.55, 0.05)
        yat_('T', (0.25 * s_, 0.41 * s_), -0.64, -1.7, 0.045)
        yat_('T', (0.22 * s_, 0.33 * s_), -2.72, -3.75, 0.045)
    c_('T', [(1.485, 0.33), (1.485, -0.33)], gen=1.6, k=1.3, per=0.036, offs=(-0.02,))
    c_('T', [(-0.575, 0.28), (-0.582, 0.0), (-0.575, -0.28)], gen=1.6, k=1.3, per=0.036)
    for z_ in (1.15, 0.8, 0.455, 0.12, -0.23):
        c_('T', [(z_, 0.3), (z_, -0.3)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    for z_ in (-0.95, -1.33):
        c_('T', [(z_, 0.5), (z_, -0.5)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    c_('T', [(-1.72, 0.5), (-1.76, 0.15), (-1.765, 0.0), (-1.76, -0.15), (-1.72, -0.5)], gen=1.5, k=1.2, per=0.036, offs=(-0.02, 0.02))
    # Küçük kapaklar (sol ve sağ ayrı)
    kap('YL', ('d', 0.196, -0.184, 0.075), 0.05, 0.012, 1, gen=1.8, k=1.4, vida=0.075)
    kap('YL', ('k', -0.293, 0.011, -0.364, -0.052, 0.014), 0.04, 0.02, 1, gen=2.2, k=1.6, vida=0.1, ic=0.024)
    kap('YL', ('d', -0.459, 0.356, 0.07), 0.05, 0.008, 1, gen=1.6)
    kap('YL', ('k', -0.779, -0.6, -0.5, -0.404, 0.01), 0.05, 0.01, 1, gen=1.5, vida=0.08)
    kap('YR', ('k', -0.297, 0.063, -0.39, -0.075, 0.014), 0.05, 0.024, 1, gen=2.2, k=1.6, vida=0.095, ic=0.022)
    kap('YR', ('k', -0.54, -0.303, -0.39, -0.08, 0.012), 0.03, 0.014, 1, gen=1.9, k=1.5, vida=0.1, ic=0.02)
    kap('YR', ('k', 0.485, 0.76, -0.325, -0.09, 0.014), 0.06, 0.024, 1, gen=2.0, k=1.5, vida=0.1, ic=0.024)
    kap('YR', ('k', 1.008, 1.147, -0.285, -0.2, 0.008), 0.05, 0.008, 1, gen=1.9, k=1.5, vida=0.09, ic=0.018)
    kap('YR', ('k', -0.785, -0.625, -0.585, -0.405, 0.012), 0.06, 0.014, 1, gen=1.8, k=1.4, vida=0.055, ic=0.018)
    kap('YR', ('k', -0.18, -0.06, 0.545, 0.585, 0.005), 0.06, 0.01, 0, gen=1.3)
    kap('T', ('k', 0.905, 1.08, -0.285, -0.10, 0.008), 0.10, 0.03, 0, gen=1.8, k=1.4, vida=0.075, ic=0.02)
    kap('T', ('k', -0.138, -0.02, -0.455, -0.345, 0.006), 0.05, 0.022, 0, gen=1.6, k=1.3)
    kap('T', ('d', 1.6, -0.395, 0.036), -0.12, k=1.6, gen=1.8)
    # Kanat kökünün gövdeye birleştiği dikiş (top yuvasının üstü) ve kök kaplamasının enine ekleri
    c_('Y', [(2.70, -0.848), (2.48, -0.757), (2.23, -0.681), (1.97, -0.637), (1.71, -0.606), (1.46, -0.581), (1.08, -0.561), (0.70, -0.554), (0.45, -0.554), (0.07, -0.547)], gen=1.2, k=0.9, per=0.036, offs=(0.018,))
    c_('WU', [(1.855, 0.5), (1.855, 0.56)], gen=1.2)
    c_('WU', [(1.70, 0.5), (1.70, 0.735)], gen=1.2)
    # ---- Arka gövde
    c_('Y', [(-2.694, 0.8), (-2.728, 0.488), (-2.699, 0.336), (-2.683, 0.0), (-2.68, -0.045)], gen=1.6, k=1.3, per=0.034, offs=(-0.02, 0.02))
    c_('T', [(-2.6, 0.52), (-2.665, 0.2), (-2.68, 0.13), (-2.72, 0.05), (-2.72, -0.05), (-2.68, -0.13), (-2.665, -0.2), (-2.6, -0.52)], gen=1.5, k=1.2, per=0.036, offs=(-0.02,))
    c_('Y', [(-2.69, 0.005), (-3.815, 0.0)], k=0.8, per=0.034, offs=(-0.016, 0.018))
    c_('Y', [(-3.86, 0.43), (-3.83, 0.2), (-3.81, 0.0)], gen=1.6, k=1.3, per=0.034, offs=(-0.02, 0.02))
    c_('Y', [(-3.835, -0.02), (-3.845, -0.43), (-3.888, -0.62)], k=0.8, per=0.034, offs=(-0.02, 0.02))
    dik_('G', (-1.864, -1.955, -2.064, -2.165, -2.269, -2.368, -2.464, -2.571), 0.7, -0.66)
    dik_('G', (-2.808, -2.936, -3.072, -3.192, -3.317, -3.44, -3.568, -3.68), 0.7, 0.02)
    dik_('G', (-2.945, -3.07, -3.195, -3.32, -3.445, -3.57, -3.69), -0.04, -0.56, kir=0.8)
    dik_('G', (-3.952, -4.073, -4.209, -4.335, -4.468, -4.732, -4.865, -4.991, -5.119, -5.247, -5.364), 0.7, -0.6)
    yat_('Y', (-0.2, -0.344), -2.86, -3.8)
    c_('Y', [(-1.85, 0.392), (-4.55, 0.318)], k=0, per=0.036, offs=(0.0,))
    c_('Y', [(-1.8, -0.2), (-2.65, -0.205)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    c_('Y', [(-3.6, -0.536), (-3.9, -0.471), (-4.596, -0.359)], gen=1.4, per=0.036, offs=(0.018,))
    c_('Y', [(-2.4, -0.615), (-2.75, -0.6), (-3.2, -0.575), (-3.6, -0.536)], gen=1.3, per=0.036, offs=(0.018,))
    c_('B', [(-3.02, 0.44), (-3.08, 0.3), (-3.1, 0.0), (-3.08, -0.3), (-3.02, -0.44)], gen=1.3, per=0.036)
    for x_ in (0.17, -0.17):
        c_('B', [(-2.45, x_), (-4.55, x_ * 0.8)], per=0.04, offs=(0.02,))
    for z_ in (-2.7, -3.4, -3.75, -4.2):
        c_('B', [(z_, 0.42), (z_, -0.42)], k=0.7, per=0.036)
    for z0_, z1_, y0_, y1_ in ((-3.304, -3.155, -0.395, -0.368), (-3.608, -3.467, -0.411, -0.376), (-3.309, -3.163, -0.486, -0.467)):
        kap('Y', ('k', z0_, z1_, y0_, y1_, 0.004), 0.03, k=1.2)
    c_('G', [(-4.6, 0.7), (-4.591, 0.23), (-4.588, -0.09), (-4.604, -0.346), (-4.644, -0.56)], gen=1.7, k=1.3, per=0.034, offs=(-0.022, 0.022))
    c_('Y', [(-4.844, 0.366), (-5.38, 0.102)], gen=1.5, k=1.2, vida=0.055, voff=(-0.018,))
    c_('Y', [(-5.40, 0.374), (-5.385, 0.115)], gen=1.2, per=0.036, offs=(-0.018,))
    c_('G', [(-5.372, 0.08), (-5.372, -0.5)], k=0, per=0.03, offs=(0.0,))
    # ---- Yüzgeç: kökteki dikişler, yatay kuyruğun kaportası, küçük kapaklar
    c_('Y', [(-2.68, 0.867), (-4.524, 0.867)], per=0.036, offs=(-0.018, 0.018))
    c_('Y', [(-2.05, 0.53), (-2.73, 0.5), (-3.3, 0.468), (-4.2, 0.42), (-4.85, 0.385)], k=0.35, per=0.04, offs=(0.02,))
    SK_DIP = [(-4.52, 0.8), (-4.56, 0.86), (-4.604, 0.905), (-4.796, 0.942), (-4.98, 0.965), (-5.18, 1.011), (-5.388, 1.04), (-5.55, 1.02), (-5.74, 0.965), (-5.76, 0.87)]
    c_('Y', SK_DIP, gen=1.2, k=0.9, vida=0.06, voff=(0.018,))
    c_('Y', [(-4.68, 0.446), (-4.88, 0.446), (-5.18, 0.47), (-5.66, 0.542), (-5.748, 0.582), (-5.769, 0.71)], gen=1.2, k=0.9, vida=0.07, voff=(-0.018,))
    c_('Y', [(-4.777, 0.7), (-4.765, 0.55)], k=0.9)
    for sk_, a_, v_ in ((('k', -4.207, -4.076, 0.915, 0.998, 0.008), 0.008, 0.07), (('k', -4.446, -4.309, 1.278, 1.369, 0.008), 0.008, 0.07), (('k', -4.775, -4.635, 1.152, 1.242, 0.008), 0.008, 0.07),
                        (('k', -4.662, -4.464, 1.521, 1.72, 0.02), 0.012, 0.075), (('k', -4.556, -4.305, 0.574, 0.678, 0.008), 0.01, 0.07), (('k', -4.881, -4.66, 0.446, 0.542, 0.008), 0.008, 0.075),
                        (('k', -5.124, -4.945, 0.438, 0.49, 0.008), 0.006, 0.08), (('k', -5.988, -5.812, 0.475, 0.612, 0.008), 0.005, 0.0)):
        kap('YL' if sk_[3] > 0.9 else 'Y', sk_, 0.13 if sk_[3] > 0.9 else 0.04, a_, 1, gen=1.4, k=1.2, vida=v_)
    for z_, y_ in ((-5.311, 0.622), (-5.14, 0.526)):
        kap('Y', ('d', z_, y_, 0.018), -0.3, k=1.6, gen=1.4)
    c_('Y', [(-5.22, 2.65), (-5.69, 2.65)], gen=1.2, per=0.036, offs=(0.018,))
    c_('Y', [(-4.62, 2.125), (-5.48, 2.125)], gen=1.3, per=0.036, offs=(-0.018, 0.018))
    c_('Y', [(-3.84, 1.495), (-5.22, 1.495)], gen=1.3, per=0.036, offs=(-0.018, 0.018))
    for y_, a_, b_ in ((2.795, -5.44, -5.72), (2.575, -5.2, -5.65), (2.465, -5.05, -5.6), (2.347, -4.92, -5.55), (2.232, -4.78, -5.52), (2.023, -4.52, -5.42), (1.923, -4.4, -5.38), (1.828, -4.28, -5.35),
                       (1.737, -4.18, -5.31), (1.613, -4.03, -5.27), (1.4, -3.78, -5.19), (1.262, -3.62, -5.14), (1.165, -3.44, -5.02), (0.99, -3.05, -4.6), (0.7, -2.0, -4.25), (0.59, -1.9, -4.3)):
        c_('Y', [(a_, y_), (b_, y_)], k=0, per=0.036, offs=(0.0,))
    c_('Y', [(-4.6, 1.3), (-5.162, 2.174), (-5.432, 2.624)], k=0, per=0.036, offs=(-0.012, 0.012))
    kap('YL', ('c', [(-4.667, 1.31), (-5.072, 1.958), (-5.414, 1.963), (-5.162, 1.328), (-5.126, 1.283), (-4.694, 1.278)]), 0.02, 0.004, 0, gen=1.2, vida=0.06)
    kap('YL', ('c', [(-4.955, 1.684), (-5.067, 1.683), (-5.113, 1.805), (-5.014, 1.809)]), 0.05, gen=1.2)
    c_('Y', [(-4.98, 0.965), (-5.0, 1.112), (-5.045, 1.2), (-5.072, 1.24), (-5.12, 1.25), (-5.36, 1.24)], gen=1.3, vida=0.05, voff=(-0.018,))
    c_('Y', [(-3.35, 1.2), (-4.15, 2.0), (-4.75, 2.45), (-5.35, 2.87)], k=0, per=0.04, offs=(0.0,), kir=0.7)
    # Dümen: öndeki kutunun arka dikişi (çift perçin), üst başlık, menteşe levhası, yuvarlak kapaklar
    c_('Y', [(-5.419, 1.247), (-5.918, 2.786)], gen=1.3, per=0.034, offs=(-0.018, 0.018))
    c_('Y', [(-5.6, 1.25), (-5.99, 2.786)], k=0.7)
    c_('Y', [(-5.78, 2.795), (-6.2, 2.795)], gen=1.2, per=0.036, offs=(0.018,))
    c_('Y', [(-5.505, 2.172), (-5.625, 2.14), (-5.56, 1.95)], per=0.034, offs=(-0.014,))
    for z_, y_, r_ in ((-5.83, 2.655, 0.026), (-5.78, 2.506, 0.026), (-5.65, 2.115, 0.016)):
        kap('Y', ('d', z_, y_, r_), 0.03, k=1.3, gen=1.3)

    # ---- Kanat: kök kaplaması, ön kiriş dikişi, uç, kaburga ve kiriş perçinleri
    c_('WU', [(0.568, 0.7), (0.56, 1.0), (0.545, 1.42), (0.49, 1.5), (0.42, 1.635)], gen=2.6, k=1.7, per=0.04, offs=(-0.024, 0.024))
    c_('W', [(0.56, 1.43), (1.12, 1.43)], gen=1.2, per=0.036, offs=(-0.018, 0.018))
    SK_KIRIS = [(0.44, 1.62), (0.16, 2.0), (-0.06, 2.27), (-0.34, 2.63), (-0.62, 2.97), (-0.72, 3.1), (-1.03, 3.62), (-1.1, 3.69), (-1.28, 3.71)]
    c_('WL', SK_KIRIS, gen=1.4, per=0.036, offs=(-0.02, 0.02))
    # Üstte bu dikiş slatın kademesidir (biçimde): yalnız gerisindeki perçin sırası ve dış uçta geriye dönen kısmı
    c_('WU', [(q_[0] - 0.03, q_[1]) for q_ in SK_KIRIS[:7]], k=0, per=0.036, offs=(0.0,))
    c_('WU', [(-1.13, 3.68), (-1.28, 3.71)], gen=1.4, per=0.036, offs=(-0.02,))
    c_('W', [(-1.17, 3.79), (-1.28, 3.7), (-1.33, 3.718), (-1.6, 3.83), (-1.86, 3.97)], gen=1.5, per=0.036, offs=(0.02,))
    c_('W', [(-0.72, 3.1), (-0.8, 3.16), (-1.3, 3.215), (-1.89, 3.265)], gen=1.4, per=0.036, offs=(-0.018, 0.018))
    c_('WU', [(-1.7, 0.6), (-1.7, 2.345)], gen=2.2, k=1.5, per=0.034, offs=(0.03, 0.058))
    c_('W', [(-1.725, 2.37), (-1.728, 3.255)], k=0.9, per=0.036, offs=(-0.05, 0.018))
    c_('WU', [(-1.7, 2.355), (-1.885, 2.362)], gen=1.4)

    def sk_on(z_):
        # Ön kiriş dikişinin |x|'i (z'ye göre)
        return float(np.interp(-z_, [-p[0] for p in SK_KIRIS] + [1.6, 1.86], [p[1] for p in SK_KIRIS] + [3.83, 3.97]))

    for z_ in (0.33, 0.26, 0.17, -0.17, -0.215, -0.3, -0.355, -0.41, -0.47, -0.525, -0.6, -0.655, -0.72, -0.77, -0.97, -1.05, -1.12, -1.18, -1.3, -1.36, -1.42, -1.64):
        c_('W', [(z_, 0.62), (z_, sk_on(z_) - 0.04)], k=0, per=0.04, offs=(0.0,), kir=0.85)
    for x_ in (1.17, 1.49, 1.82, 2.155, 2.495, 2.83, 3.42, 3.6):
        zt_ = float(np.interp(x_, [p[1] for p in SK_KIRIS], [p[0] for p in SK_KIRIS])) if x_ > 1.62 else 0.52
        c_('W', [(zt_, x_), (-1.69 if x_ < 2.4 else -1.86, x_)], k=0, per=0.038, offs=(-0.012, 0.012) if x_ in (1.82, 2.83) else (0.0,), kir=0.85)
    for x_ in (0.98, 1.12, 1.27, 1.36, 1.54):
        c_('W', [(1.7 - (x_ - 0.8) * 0.89, x_), (0.58 if x_ < 1.45 else 0.48, x_)], k=0, per=0.038, offs=(0.0,))
    for f_ in (0.1, 0.2, 0.32):
        c_('W', [(1.67 - f_, 0.8), (1.09 - f_, 1.43)], k=0, per=0.04, offs=(0.0,), kir=0.8)
    # Sabit burnun ve flapın üstü: sık kaburga perçinleri
    for x_ in np.arange(0.86, 2.34, 0.116):
        c_('W', [(-1.72, x_), (-2.385, x_)], k=0, per=0.036, offs=(0.0,), kir=0.85)
    c_('W', [(-2.355, 0.7), (-2.355, 2.35)], k=0, per=0.036, offs=(0.0,))
    # Oval bakım kapakları (üst yüz), eğik ve dört köşe kapak, yuvarlak ağız kapağı
    SK_OVAL = [(-0.04, x_) for x_ in (0.725, 1.01, 1.335, 1.645, 1.98)] + [(-0.33, 2.415)] + [(z_, x_) for z_ in (-0.86, -1.535) for x_ in (0.725, 1.01, 1.335, 1.645, 1.98, 2.322, 2.665, 2.992)] + [(-1.235, 2.992)]
    for k_, (z_, x_) in enumerate(SK_OVAL):
        kap('WU', ('k', z_ - 0.072, z_ + 0.072, x_ - 0.112, x_ + 0.112, 0.068), (0.10, 0.05, 0.08, 0.02, 0.10)[k_ % 5], 0.0, 2, gen=1.4, k=1.3, vida=0.058, ic=0.02, r=0.0032)
    kap('WU', ('c', [(-0.83, 3.2), (-0.86, 3.172), (-0.98, 3.195), (-1.06, 3.22), (-1.055, 3.3), (-1.0, 3.307), (-0.92, 3.292)]), 0.06, 0.014, 0, gen=1.6, k=1.3, vida=0.06, ic=0.018, r=0.003)
    kap('WU', ('k', -1.69, -1.543, 3.322, 3.572, 0.01), 0.05, 0.016, 0, gen=1.6, k=1.3, vida=0.07, ic=0.018, r=0.003)
    # Alt yüz: iniş takımı ve askı çevresi, dört köşe bakım kapakları
    for z0_, z1_, x0_, x1_ in ((-0.62, -0.38, 1.5, 1.72), (-1.42, -1.2, 1.5, 1.7), (-1.05, -0.85, 2.3, 2.48), (-1.5, -1.32, 2.9, 3.08), (0.1, 0.32, 1.72, 1.9)):
        kap('WL', ('k', z0_, z1_, x0_, x1_, 0.012), 0.03, 0.008, 1, gen=1.4, vida=0.06)
    for x_ in (1.86, 1.95):
        c_('WL', [(0.12, x_), (-1.1, x_)], k=0.8, per=0.04, offs=(0.0,))
    # Kanatçık: menteşenin arkasındaki kiriş dikişi, kaburgalar, küçük kapaklar
    c_('W', [(-2.065, 2.37), (-2.065, 4.1)], gen=1.2, per=0.036, offs=(-0.018, 0.018))
    for k_, x_ in enumerate(np.arange(2.42, 4.1, 0.083)):
        c_('W', [(-2.09, x_), (-2.385, x_)], k=0, per=0.04, offs=(0.0,), kir=0.7)
        if k_ % 2:
            c_('W', [(-1.9, x_), (-2.05, x_)], k=0, per=0.038, offs=(0.0,), kir=0.7)
    c_('W', [(-1.78, 4.105), (-2.39, 4.105)], k=0, vida=0.075, voff=(0.0,))
    c_('W', [(-1.905, 3.065), (-1.99, 3.065), (-1.99, 3.27)], k=0.8)
    kap('WU', ('d', -2.03, 3.068, 0.016), 0.0, k=1.2)
    kap('W', ('k', -2.06, -2.0, 4.02, 4.08, 0.004), 0.0, k=0.9)
    # Slat: arka kenarında perçin sırası, iki ek
    for x_ in (2.604, 3.514):
        c_('W', [(0.9 - (x_ - 1.64) * 0.99 + 0.12, x_), (0.42 - (x_ - 1.64) * 0.78 - 0.12, x_)], gen=1.2, per=0.034)
    # ---- Yatay kuyruk
    c_('S', [(-4.7, 0.1), (-4.7, 0.37), (-5.49, 1.505)], gen=1.6, k=1.3, per=0.036, offs=(-0.02, 0.02))
    c_('S', [(-5.42, 1.508), (-5.64, 1.508)], gen=1.2, per=0.034, offs=(-0.017,))
    c_('S', [(-5.612, 0.1), (-5.612, 1.5)], k=0, per=0.034, offs=(0.0,))
    for x_ in (0.2, 0.335, 0.47, 0.61, 0.74, 0.875, 1.01, 1.15, 1.285, 1.41):
        zt_ = -4.7 if x_ < 0.37 else -4.7 - (x_ - 0.37) * 0.696
        c_('S', [(zt_ - 0.02, x_), (-5.6, x_)], k=0, per=0.036, offs=(0.0,), kir=0.85)
    for x_ in np.arange(0.3, 1.5, 0.14):
        c_('S', [(-3.98 - x_ * 0.97, x_), (-4.68 - max(0, x_ - 0.37) * 0.696, x_)], k=0, per=0.04, offs=(0.0,), kir=0.6)
    for z_ in (-5.672, -5.852, -5.985):
        c_('S', [(z_, 0.1), (z_, 1.5)], k=0, per=0.034, offs=(0.0,), kir=0.7)
    for x_ in np.arange(0.16, 1.5, 0.125):
        c_('S', [(-5.68, x_), (-5.98, x_)], k=0, per=0.04, offs=(0.0,), kir=0.6)
    c_('S', [(-5.655, 1.62), (-5.95, 1.62)], k=0, vida=0.06, voff=(0.0,))

    # ---- Karın: burun yuvasının çevresi, orta bölüm, kaportalar
    for s_ in (1, -1):
        c_('B', [(4.47, 0.152 * s_), (2.9, 0.152 * s_)], gen=1.4, per=0.045, offs=(0.02 * s_,))
        c_('B', [(2.8, 0.33 * s_), (1.95, 0.36 * s_)], per=0.036)
        c_('B', [(1.9, 0.47 * s_), (0.4, 0.5 * s_), (-1.7, 0.5 * s_)], gen=1.2, per=0.036, offs=(-0.018, 0.018))
        c_('B', [(5.35, 0.12 * s_), (4.52, 0.16 * s_)], per=0.04, offs=(0.018 * s_,))
        kap('B', ('k', -0.9, -0.62, 0.62 * s_ - 0.1, 0.62 * s_ + 0.1, 0.012), 0.03, 0.008, 1, gen=1.4, vida=0.06)
    for z_, w_ in ((2.8, 0.42), (2.35, 0.45), (1.92, 0.5), (1.2, 0.86), (0.42, 0.88), (-0.35, 0.88), (-1.05, 0.88), (-1.7, 0.84)):
        c_('B', [(z_, w_), (z_, -w_)], gen=1.3, per=0.036, offs=(-0.018, 0.018))
    for z_ in (4.75, 5.0, 5.35):
        c_('B', [(z_, 0.2), (z_, -0.2)], k=0.6, per=0.036)
    for x_ in (0.17, 0.33, -0.17, -0.33):
        yat_('B', (x_,), 1.88, -1.66, 0.042)
    for x_ in (0.7, -0.7):
        yat_('B', (x_,), 1.1, -1.66, 0.042)
    kap('B', ('k', 0.55, 1.05, -0.3, 0.3, 0.02), 0.02, 0.008, 1, gen=1.5, vida=0.07, ic=0.022)
    kap('B', ('k', 2.05, 2.28, -0.16, 0.16, 0.014), 0.03, 0.006, 1, gen=1.4, vida=0.06)
    kap('B', ('k', -1.5, -1.2, -0.13, 0.13, 0.014), 0.02, 0.006, 1, gen=1.4, vida=0.06)
    for z_ in (1.11, 0.62, 0.14, -0.35, -0.918):
        c_('P', [(z_, -0.76), (z_, -1.06)], k=1.0 if z_ in (1.11, -0.918) else 0, gen=1.3, per=0.034, offs=(-0.016, 0.016))
        c_('WL', [(z_, 0.9), (z_, 1.26)], k=0, per=0.034, offs=(-0.016, 0.016))
    c_('P', [(1.2, -0.885), (0.6, -0.93), (-0.3, -0.955), (-1.6, -0.89)], k=0, per=0.036, offs=(0.0,))
    # ---- Takım kapaklarının dış yüzü: burun kapağı (z 4,48…2,83), teker kapağı (z 1,27…0,46), bacak kapağı
    dik_('D', (4.315, 4.045, 3.815, 3.595, 3.38, 3.115, 2.845), -0.915, -1.21, 0.036)
    c_('D', [(4.37, -0.922), (2.85, -0.922)], k=0, per=0.036, offs=(0.0,))
    c_('D', [(4.36, -1.178), (2.85, -1.2)], k=0, per=0.036, offs=(0.0,))
    c_('D', [(1.262, -1.57), (0.47, -1.57)], k=0, per=0.036, offs=(0.0,))
    c_('D', [(0.45, -0.9), (0.45, -1.58)], k=0, per=0.036, offs=(0.0,))
    c_('D', [(1.03, -1.05), (1.227, -1.53)], k=0, per=0.036, offs=(0.0,))
    c_('D', [(1.0, -0.86), (0.48, -0.86)], k=0, per=0.036, offs=(0.0,))
    for z_ in (0.43, 0.1, -0.23, -0.56, -0.9):
        c_('D', [(z_, -0.9), (z_, -1.2)], k=0, per=0.034, offs=(0.0,))
    c_('D', [(0.44, -1.205), (-0.9, -1.205)], k=0, per=0.036, offs=(0.0,))

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
    SK_PER = np.zeros((RES, RES), np.float32)
    Y_ = sk_yuzler(x, y, z, nx, ny, nz, sk_m)
    for yz_, pts_, k_ in SK_CIZ:
        for ad_ in sk_yuz(yz_):
            Y_[ad_].cizgi(pts_, **k_)
    for yz_, sk_, _, _, _, k_ in SK_KAP:
        for ad_ in sk_yuz(yz_):
            Y_[ad_].kapak(sk_, **{**k_, 'gen': 0.8 * k_.get('gen', 1.0), 'k': 0.85 * k_.get('k', 1.0)})
    Hf_, Cf_, Pf_ = H.reshape(-1), cav.reshape(-1), SK_PER.reshape(-1)
    for a_ in Y_.values():
        Hf_[a_.i] = np.minimum(Hf_[a_.i], a_.h)
        Cf_[a_.i] = np.maximum(Cf_[a_.i], a_.c)
        Pf_[a_.i] = np.maximum(Pf_[a_.i], a_.p)
    m_ = fus & (z > 5.2) & (np.abs(x) < 0.215) & (y < -0.6) & (y > -0.78)
    d_ = np.abs(y[m_] - np.interp(x[m_], [-0.21, -0.045, 0.084, 0.16, 0.21], [-0.709, -0.701, -0.688, -0.672, -0.664])) / np.sqrt(np.clip(1 - ny[m_] ** 2, 0.05, 1))
    g_ = seam(d_, 0.0022 * 1.2)
    H[m_] = np.minimum(H[m_], -0.0005 * SG * g_)
    cav[m_] = np.maximum(cav[m_], g_)
    # Levha hafif dalgalı (ince kaplama): parlama düz plastik gibi kaymasın
    H += 0.0006 * (fbm(x * 3.1, y * 3.1, z * 3.1, 2) - 0.5) * cover
    del Y_, Hf_, Cf_, Pf_

if ADIM == 'son':
    P2 = down(SK_PER)
    del SK_PER
    f_ = lambda a_: a_.reshape(-1)
    dm_ = lambda m_: f_(down(m_.astype(np.float32)))
    m2_ = {k_: down(v_.astype(np.float32)) > 0.5 for k_, v_ in sk_m.items()}
    Y2 = sk_yuzler(x2, y2, z2, nx2, ny2, nz2, m2_)
    xf, yf, zf, nxf, nyf, nzf = f_(x2), f_(y2), f_(z2), f_(nx2), f_(ny2), f_(nz2)
    Af, yan_ = np.abs(xf), np.sign(xf).astype(np.int64)
    gov2, kan2, yat2, agz2 = f_(m2_['gov']), f_(m2_['kan']), f_(m2_['yat']), f_(m2_['agz'])
    kap2, kab2, alt2, fin_, rud_ = dm_(sk_kap), dm_(sk_kab), f_(m2_['alt']), dm_(fin), dm_(rud)
    ail_, elv_, flp_, slt_, dud_, bor_ = dm_(ail), dm_(elev), dm_(flp), dm_(sk_slat), dm_(sk_dudak), dm_(sk_boru)

    def orta(sd, yum=0.0035):
        # Şeklin kenarı: içeride 1, dışarıda 0, ~1 piksel yumuşak
        return np.clip(0.5 - sd / (2 * yum), 0, 1)

    def yum_(q):
        q = np.clip(q, 0, 1)
        return q * q * (3 - 2 * q)

    def gor(px, py, pz, o):
        return fbm(px, py, pz, o).reshape(-1)

    def bula(a_, n):
        for _ in range(n):
            a_ = (a_ + np.roll(a_, 1, 0) + np.roll(a_, -1, 0) + np.roll(a_, 1, 1) + np.roll(a_, -1, 1)) / 5
        return a_

    YAZM = np.zeros(TEX * TEX, np.float32)  # siyah yazı: mat, gökten mavi almaz

    def bas(a_, j, m, renk, mix=1.0):
        i = a_.i[j]
        w = (m * mix)[:, None]
        K[i] = K[i] * (1 - w) + renk * w
        YAZM[i] = np.maximum(YAZM[i], m * mix) if renk is YAZI else YAZM[i] * (1 - m * mix)

    def doldur(yuz, sk, renk, mix=1.0, yum=0.0035):
        for ad_ in sk_yuz(yuz):
            j, sd, _, _ = Y2[ad_].sekil(sk)
            bas(Y2[ad_], j, orta(sd, yum), renk, mix)

    def cerceve(yuz, sk, gen, renk, mix=1.0, ic=0.0):
        # Şeklin kenarı boyunca boyalı çizgi (gen: kalınlık; ic: içeri kayma)
        for ad_ in sk_yuz(yuz):
            j, sd, _, _ = Y2[ad_].sekil(sk)
            bas(Y2[ad_], j, orta(np.abs(sd + ic) - gen / 2), renk, mix)

    def yazi_(yuz, png, z0, v0, h, renk, mix=0.94, en=None, egim=0.0):
        # tools/blender/yazi maskesi; yan yüzde bakana göre soldan sağa. en: yazının boyu (yoksa maskenin oranı); egim: sağa doğru yukarı
        im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
        im_.colorspace_settings.name = 'Non-Color'
        W_, H_ = im_.size
        tx_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
        w = en or h * W_ / H_
        ca, sa = math.cos(math.radians(egim)), math.sin(math.radians(egim))
        for ad_ in sk_yuz(yuz):
            a_ = Y2[ad_]
            sg = -1 if ad_[-1] == 'R' else 1
            R_ = math.hypot(w, h) / 2 + 0.02
            j = a_.sec(z0 - R_, z0 + R_, v0 - R_, v0 + R_)
            du, dv = sg * (z0 - a_.u[j]), a_.v[j] - v0
            U, V = (du * ca + dv * sa) / w + 0.5, (dv * ca - du * sa) / h + 0.5
            m = (U > 0) & (U < 1) & (V > 0) & (V < 1)
            j, U, V = j[m], U[m], V[m]
            t_ = 0
            for ou in (-0.33, 0, 0.33):
                for ov in (-0.33, 0, 0.33):
                    X_ = np.clip((U + ou * TXO / w) * W_, 0, W_ - 1).astype(np.int64)
                    Z_ = np.clip((V + ov * TXO / h) * H_, 0, H_ - 1).astype(np.int64)
                    t_ = t_ + tx_[Z_, X_] / 9
            bas(a_, j, np.clip(t_ * 1.15 - 0.08, 0, 1), renk, mix)

    def harfler(ad_, z0, v0, h, renk, egim, mix=0.95):
        # Servis adı: düz kesitli blok harfler (N A V Y); h yükseklik, egim yatayla açı (derece). Perçin başlarında boya aşınmış
        ABC = [(0.74, [(0, 1), (0.17, 1), (0.57, 0.32), (0.57, 1), (0.74, 1), (0.74, 0), (0.57, 0), (0.17, 0.68), (0.17, 0), (0, 0)], None, 0.19),
               (0.90, [(0.355, 1), (0.545, 1), (0.90, 0), (0.715, 0), (0.655, 0.2), (0.245, 0.2), (0.185, 0), (0, 0)], [(0.45, 0.80), (0.60, 0.36), (0.30, 0.36)], -0.03),
               (0.86, [(0, 1), (0.185, 1), (0.43, 0.22), (0.675, 1), (0.86, 1), (0.525, 0), (0.335, 0)], None, 0.055),
               (0.84, [(0, 1), (0.19, 1), (0.42, 0.62), (0.65, 1), (0.84, 1), (0.505, 0.44), (0.505, 0), (0.335, 0), (0.335, 0.44)], None, 0)]
        boy = sum(w_ + g_ for w_, _, _, g_ in ABC)
        a_ = Y2[ad_]
        sg = -1 if ad_[-1] == 'R' else 1
        ca, sa = math.cos(math.radians(egim)), math.sin(math.radians(egim))

        def yer(p, x0):
            du, dv = (p[0] + x0 - boy / 2) * h, (p[1] - 0.5) * h
            return (z0 - sg * (du * ca - dv * sa), v0 + du * sa + dv * ca)

        M_, x0 = np.zeros(len(a_.i), np.float32), 0.0
        for w_, dis, ic, ara in ABC:
            j, sd, _, _ = a_.cokgen([yer(p, x0) for p in dis])
            m = orta(sd, 0.003)
            M_[j] = np.maximum(M_[j], m)
            if ic:
                j, sd, _, _ = a_.cokgen([yer(p, x0) for p in ic])
                M_[j] = np.minimum(M_[j], 1 - orta(sd, 0.003))
            x0 += w_ + ara
        j = np.flatnonzero(M_)
        i = a_.i[j]
        bas(a_, j, M_[j] * (1 - 0.6 * np.clip(f_(P2)[i] * 1.6, 0, 1) * (n_or[i] > 0.52)), renk, mix)

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.8):
        # Okunmayacak kadar küçük talimat yazısı: harf harf koyuluğu değişen satır
        for ad_ in sk_yuz(yuz):
            a_ = Y2[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), v0 - h, v0 + h)
            hc = np.floor(a_.u[j] / (0.62 * h)).astype(np.int64)
            g = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2) * np.where(g < 0.16, 0.0, 0.55 + 0.45 * g), renk, mix)

    # ---------------------------------------------------------------- zemin
    GRI, BEYAZ = lin(0xBFBAAA) * np.array([0.96, 0.95, 0.925], np.float32), lin(0xD8D4C8) * np.float32(0.935)
    zw_ = zf.copy()  # kanat üstünde: ölçülen yerlerin z'si (bkz. sk_kay)
    m_ = kan2 & (nyf > 0.02)
    zw_[m_] += sk_kay(Af[m_], zf[m_])
    YAZI = lin(0x2B2824)
    n_ge = gor(x2 * 0.8 + 2, y2 * 0.8, z2 * 0.8, 3) - 0.5
    n_ta = gor(x2 * 1.7 + 9, y2 * 1.7, z2 * 1.1, 3) - 0.5
    n_or = gor(x2 * 5 + 1, y2 * 5, z2 * 5, 3)
    n_in = gor(x2 * 19 + 4, y2 * 19, z2 * 19, 3)
    n_le = gor(x2 * 9 + 6, y2 * 9, z2 * 9 + 2, 4)  # leke: 5–15 cm'lik düzensiz öbekler
    n_kr = gor(x2 * 33 + 2, y2 * 33, z2 * 33, 3)  # kırıntı: dökülmenin kenarı
    # Beyaz alan: karın (yandan ölçülen sınır), kanat ve yatay kuyruğun altı, bütün kumanda yüzeyleri, kapaklar, takım kaportaları
    y_al = np.interp(zf, [-5.38, -4.6, -4.5, -3.9, -3.6, -3.2, -2.7, -2.4, -1.7, 1.7, 2.0, 2.4, 2.8, 4.5, 5.2, 5.7],
                     [-0.114, -0.318, -0.365, -0.471, -0.536, -0.575, -0.602, -0.635, -0.76, -0.775, -0.80, -0.835, -0.86, -0.86, -0.80, -0.70])
    bz_ = np.where(gov2, yum_((y_al - yf) / 0.036 + 0.5), 0.0)
    bz_ = np.where(kan2 | (yat2 & ~gov2), yum_(-nyf / 0.16 + 0.35), bz_)
    kuy_uc = yat2 * orta(1.505 - Af, 0.004)
    bz_ = np.maximum.reduce([bz_, ail_, elv_, rud_, kap2, kab2, dm_(sk_ortN), alt2 * yum_((-0.35 - nyf) / 0.2), kuy_uc * 1.0])
    # Flapın üstü daha koyu ve yeşilimsi (ayrı boyanmış parça)
    FLAP = GRI * np.array([0.80, 0.815, 0.76], np.float32)
    zem = GRI * (1 - flp_[:, None]) + FLAP * flp_[:, None]
    zem *= (1 - 0.04 * (yat2 & (nyf > 0)) - 0.095 * (kan2 & (nyf > 0)))[:, None]
    K = (zem * (1 - bz_[:, None]) + BEYAZ * bz_[:, None]).astype(np.float32)
    K *= (1 - 0.10 * np.maximum(ail_, elv_) * np.clip(nyf * 2, 0, 1))[:, None]  # kumanda yüzeylerinin üstü alttan kirli
    # Levha levha ton: gövdede ana dikişler, kanatta kirişler, kuyrukta yatay ekler
    z_cr = [-5.39, -4.6, -3.83, -2.69, -1.755, -0.592, 0.455, 1.485, 1.935, 2.39, 2.8, 3.945, 4.49, 5.235]
    iz_ = np.searchsorted(z_cr, zf)
    y_or = np.where((zf < -0.592) & (zf > -1.755), 0.42, np.where((zf < -2.69) & (zf > -3.83), 0.0, np.where(zf > 2.8, -0.49, np.where(zf < -3.83, 0.34, -0.39))))
    sirt_ = Af < np.interp(zf, [-0.6, -0.2, 0.2, 0.5, 1.3, 1.5, 2.0, 2.2], [0.275, 0.283, 0.3, 0.31, 0.318, 0.332, 0.335, 0.335])
    iy_ = np.where(sirt_ & (zf < 2.05) & (zf > -0.6) & (nyf > 0.3), 5, (yf > y_or).astype(np.int64) + 2 * (yf > 0.867))
    h_g = hash3(iz_ + 11, iy_ + 3, yan_ * ((iy_ != 5) & (zf < 2.39) & (yf > y_or)) + 5)
    kir_z = np.interp(Af, [1.62, 2.0, 2.27, 2.63, 2.97, 3.1, 3.62, 3.7], [0.44, 0.16, -0.06, -0.34, -0.62, -0.72, -1.03, -1.17])
    ik_ = np.where(Af < 1.635, (zw_ > np.interp(Af, [0.7, 1.42, 1.5, 1.635], [0.568, 0.545, 0.49, 0.42])).astype(np.int64), (zw_ > kir_z).astype(np.int64)) + 2 * (zw_ < -1.7)
    ix_ = np.where(ik_ == 1, (Af > 1.43).astype(np.int64) + (Af > 3.02), (Af > 2.36).astype(np.int64) + (Af > np.interp(-zw_, [0.72, 0.8, 1.3, 1.9], [3.1, 3.16, 3.215, 3.265])) + (Af > np.interp(-zw_, [1.17, 1.28, 1.6, 1.86], [3.79, 3.7, 3.83, 3.97])))
    h_k = hash3(ix_ + 21, ik_ + 7, yan_ + 2 * (nyf > 0))
    d_ky = (zf > np.interp(Af, [0.1, 0.37, 1.505], [-4.7, -4.7, -5.49])).astype(np.int64) + 2 * (zf < -5.63) + 4 * (Af > 1.505)
    h_y = hash3(d_ky + 31, d_ky * 0 + 4, yan_ + 2 * (nyf > 0))
    h_f = hash3(np.searchsorted([0.867, 1.495, 2.125, 2.65], yf) + 41, (rud_ > 0.5).astype(np.int64), yan_)
    h_ = np.where(kan2, h_k, np.where(yat2, h_y, np.where((fin_ > 0.5) | (rud_ > 0.5), h_f, h_g))).astype(np.float32)
    K *= ((1 + 0.10 * n_ge) * (1 + (0.10 - 0.05 * bz_) * (h_ - 0.5)))[:, None]
    K *= 1 + (n_ta * (1 - 0.45 * bz_))[:, None] * np.array([0.10, 0.02, -0.12], np.float32)
    # Gövde bölmeleri: her çerçeve aralığı biraz başka solmuş
    cer_ = np.array([-5.247, -5.119, -4.991, -4.865, -4.732, -4.6, -4.468, -4.335, -4.209, -4.073, -3.952, -3.81, -3.68, -3.568, -3.44, -3.317, -3.192, -3.072, -2.936, -2.808, -2.685, -2.571, -2.464, -2.368, -2.269, -2.165,
                     -2.064, -1.955, -1.864, -1.755, -1.608, -1.48, -1.352, -1.229, -1.104, -0.973, -0.848, -0.723, -0.592, -0.461, -0.347, -0.235, -0.115, -0.003, 0.119, 0.233, 0.351, 0.455, 0.556, 0.671, 0.786, 0.903, 1.02,
                     1.135, 1.244, 1.356, 1.48, 1.596, 1.708, 1.82, 1.935])
    ib_ = np.searchsorted(cer_, zf)
    h_b = hash3(ib_ + 70, yan_ * (yf > y_or) + 1, (yf > y_or).astype(np.int64))
    bol_ = gov2 & (zf < 1.94) & (zf > -5.37) & (np.abs(nxf) > 0.1)
    K *= (1 + 0.075 * (h_b - 0.5) * bol_)[:, None]
    # Kapaklar kendi tonunda (değiştirilmiş, sonradan boyanmış levha)
    for yz_, sk_, ton_, _, _, _ in SK_KAP:
        if ton_:
            for ad_ in sk_yuz(yz_):
                j, sd, _, _ = Y2[ad_].sekil(sk_)
                K[Y2[ad_].i[j]] *= (1 + orta(sd) * ton_ * 1.4)[:, None]
    # Kanat ucu ve slatın içindeki sabit burun: daha açık boya
    uc_ = kan2 * orta(np.interp(-zw_, [1.17, 1.28, 1.6, 1.86], [3.79, 3.7, 3.83, 3.97]) - Af, 0.004) * (1 - ail_)
    ic_ = kan2 * orta(1.43 - Af, 0.004) * orta(Af - 1.639, 0.004) * orta(0.50 - zw_, 0.004) * (nyf > -0.1)
    # Kanadın üstünde boyuna kirişlerin arası: perçin sıraları koyu, aralar açık, enine soluk bantlar
    SK_BANT = np.array([-1.64, -1.42, -1.36, -1.3, -1.18, -1.12, -1.05, -0.97, -0.77, -0.72, -0.655, -0.6, -0.525, -0.47, -0.41, -0.355, -0.3, -0.215, -0.17, 0.17, 0.26, 0.33])
    ib2_ = np.clip(np.searchsorted(SK_BANT, zw_) - 1, 0, len(SK_BANT) - 2)
    tb_ = np.clip((zw_ - SK_BANT[ib2_]) / (SK_BANT[ib2_ + 1] - SK_BANT[ib2_]), 0, 1).astype(np.float32)
    bt_ = kan2 * (nyf > 0.3) * (1 - ail_) * (zw_ < 0.33) * (zw_ > -1.64) * orta(Af - 3.70, 0.05)
    K *= (1 + 0.075 * bt_ * (4 * tb_ * (1 - tb_) - 0.62) * (0.45 + 1.1 * n_or) + 0.03 * bt_ * (hash3(ib2_ + 3, yan_ + 4, ib2_ * 0 + 6) - 0.5))[:, None]
    K *= (1 + 0.13 * np.maximum(uc_, ic_))[:, None]

    # ---------------------------------------------------------------- çıplak metal: yansımayı gölgelendirici verir; burada fırça izli gri
    metal2 = np.zeros(TEX * TEX, np.float32)
    mt_ = (lin(0xB5B1AA) * (1 + 0.22 * (gor(x2 * 5, y2 * 26, z2 * 5, 3) - 0.5) + 0.18 * (n_or - 0.5) + 0.12 * (n_in - 0.5))[:, None]).astype(np.float32)

    def metal_(m, koyu=1.0):
        global K, metal2
        K = K * (1 - m[:, None]) + mt_ * koyu * m[:, None]
        metal2 = np.maximum(metal2, m)

    # Kanat kökünün hücum kenarı: gövdeden slatın içine kadar parlak şerit; dudakta aşınma dalgalı
    wr_ = np.array([r_[:4] for r_ in WR], np.float64)
    wle2, wch2 = np.interp(Af, wr_[:, 0], wr_[:, 2]), np.interp(Af, wr_[:, 0], wr_[:, 3])
    arka2 = wle2 - zf  # hücum kenarından geriye uzaklık
    kk2 = kan2 | (gov2 & (Af > 0.70) & (Af < 0.90) & (yf < -0.70) & (yf > -0.85) & (arka2 > -0.02))  # kökün öne bakan yüzü gövde pikseli
    me_ = 0.074 + 0.010 * (n_or - 0.5)
    kos_ = kk2 * orta(0.735 - Af, 0.006) * (1 - slt_)
    metal_(kos_ * orta(Af - 1.639, 0.003) * orta(arka2 - me_, 0.004) * (1 - 0.9 * orta(np.abs(Af - 1.435) - 0.016, 0.004)))
    # Şeridin arkasında ince koyu sınır; gövdeye sarılan kaplamanın kenarı
    KOYUK = lin(0x5A5147)
    m_ = kos_ * orta(Af - 1.639, 0.003) * orta(np.abs(arka2 - me_ - 0.005) - 0.0035, 0.004) * 0.6
    m_ = np.maximum(m_, kos_ * orta(np.minimum(np.abs(Af - 1.417), np.abs(Af - 1.453)) - 0.002, 0.0035) * orta(arka2 - 0.30, 0.02) * 0.55)
    K = K * (1 - m_[:, None]) + KOYUK * m_[:, None]
    # Slat: ön kenarında parlatılmış şerit, üstünde ince koyu çizgi ve küçük aşınma noktaları
    f2_ = arka2 / wch2
    kes_ = 3.88 - 0.685 * np.clip(f2_, 0, 0.1605)  # slat bölümünün eğik dış ucu (modelde SKY_CUT)
    sr_ = np.where(Af < 1.785, 0.15 + 0.0105 * (Af - 1.639) / 0.146, 0.1605)  # slatın arka kenarı, sabit burnun kademesi
    ks_ = slt_ * kan2
    metal_(ks_ * orta(arka2 - 0.055 - 0.010 * (n_or - 0.5), 0.004) * 0.95)
    m_ = np.maximum(ks_ * orta(np.abs(arka2 - 0.062) - 0.003, 0.004) * 0.55, ks_ * (nyf > 0) * orta((sr_ - f2_) * wch2 - 0.009, 0.004) * 0.6)  # arka kenarında ince koyu çizgi
    K = K * (1 - m_[:, None]) + KOYUK * m_[:, None]
    m_ = slt_ * (np.abs(nxf) > 0.8) * (Af < 1.67)  # slatın iç ucu: siyah kapak
    K = K * (1 - m_[:, None]) + lin(0x2C2A27) * m_[:, None]
    # Yüzgecin ve yatay kuyruğun hücum kenarı: mavimsi aşınmış şerit
    # Yüzgecin satırları modelin FIN'i (y, hücum kenarı z)
    SK_FIN = [[0.85, -2.32], [0.95, -2.81], [1.11, -3.29], [1.25, -3.54], [1.44, -3.78], [1.64, -4.02], [1.86, -4.27], [2.25, -4.75], [2.46, -5.0], [2.67, -5.24], [2.83, -5.48], [2.92, -5.72], [2.97, -5.97]]
    fk_ = np.array(SK_FIN, np.float64)
    d_f = np.interp(yf, fk_[:, 0], fk_[:, 1]) - zf
    m_ = fin_ * orta(d_f - 0.021 - 0.018 * (n_le - 0.45), 0.004) * (yf > 0.95)
    metal_(m_ * 0.9, 0.93)
    tr_ = np.array([r_[:4] for r_ in TR], np.float64)
    d_t = np.interp(Af, tr_[:, 0], tr_[:, 2]) - zf
    m_ = yat2 * orta(d_t - 0.013 - 0.011 * Af - 0.010 * (n_le - 0.45), 0.004) * orta(Af - 1.505, 0.004) * (Af > 0.09) * (d_t > -0.04) * 0.92
    K = K * (1 - m_[:, None]) + lin(0x83879A) * (0.92 + 0.3 * (n_in - 0.5))[:, None] * m_[:, None]

    # Kuyruk borusu: kabuğun ucunda ısı görmüş kahverengi, geride mavi gri çelik; boyuna dalgalı bantlar, dudakta is
    b1_ = gor(z2 * 30, y2 * 1.3 + 4 * np.sign(x2), z2 * 0 + 1, 3)
    t_ = yum_((-5.478 - zf + 0.05 * (n_or - 0.5)) / 0.05)[:, None]
    ust_ = np.clip(0.5 + 0.55 * nyf, 0, 1)[:, None]
    bo_ = (lin(0x6B543F) * (1 - ust_) + lin(0x7E6A57) * ust_) * (1 - t_) + (lin(0x4F4A48) * (1 - ust_) + lin(0x5E6270) * ust_) * t_
    mo_ = (np.clip(1 - np.abs(-5.50 - zf) / 0.035, 0, 1) * 0.5)[:, None]
    bo_ = bo_ * (1 - mo_) + lin(0x5D5273) * mo_
    bo_ = bo_ * (0.82 + 0.75 * (b1_ - 0.42) + 0.35 * (n_in - 0.5))[:, None]
    bo_ = bo_ * (1 - 0.35 * np.clip((-5.60 - zf) / 0.06, 0, 1))[:, None] * np.array([0.90, 0.81, 0.71], np.float32)
    K = K * (1 - bor_[:, None]) + bo_ * bor_[:, None]
    metal2 = np.maximum(metal2, 0.6 * bor_)
    del bo_, b1_

    # ---------------------------------------------------------------- mat siyah: ön camın önü ve yanları
    siyah2 = np.zeros(TEX * TEX, np.float32)
    si_ = lin(0x47423A) * (1 + 0.40 * (n_or - 0.5) + 0.5 * n_ge)[:, None]
    SK_SY = np.array([[3.45, 3.7, 3.9, 4.2, 4.5, 4.9, 5.2, 5.35], [0.248, 0.215, 0.19, 0.115, 0.025, -0.085, -0.17, -0.22]])
    y_sy = np.interp(zf, SK_SY[0], SK_SY[1])
    ke_ = 0.003 * (n_in - 0.5)
    SK_ON = np.array([[0, 0.05, 0.085, 0.115, 0.14, 0.16, 0.18, 0.2075, 0.2265, 0.2445, 0.278, 0.31], [-0.255, -0.2545, -0.251, -0.242, -0.2255, -0.203, -0.165, -0.0985, -0.047, 0.014, 0.098, 0.18]])
    on2 = zf >= 4.62
    e_ = np.where(on2, np.interp(Af, SK_ON[0], np.gradient(SK_ON[1], SK_ON[0])), np.interp(zf, SK_SY[0], np.gradient(SK_SY[1], SK_SY[0])))
    gn_ = e_ * np.where(on2, nxf * yan_, nzf) - nyf
    sd_ = (np.where(on2, np.interp(Af, SK_ON[0], SK_ON[1]), y_sy) - yf) / np.sqrt(np.clip(1 + e_ ** 2 - gn_ ** 2, 0.06, None)) + ke_  # yüzey boyunca dik uzaklık
    ap_ = orta(3.47 - zf, 0.006) * gov2 * (nyf > -0.1)
    m_ = orta(sd_, 0.0035) * ap_
    toz_ = np.clip(1 - np.abs(sd_ - 0.006) / 0.016, 0, 1) * ap_
    K *= 1 - (1 - np.array([0.80, 0.74, 0.66], np.float32)) * (toz_ * (0.2 + 0.5 * n_or))[:, None]
    K = K * (1 - m_[:, None]) + si_ * m_[:, None]
    m_ = m_ * np.clip(1 - np.abs(sd_ + 0.004) / 0.005, 0, 1) * 0.5  # kenarında ince, daha koyu çizgi
    K *= (1 - m_)[:, None]
    m_ = orta(sd_, 0.0035) * ap_
    siyah2 = np.maximum(siyah2, m_)
    # Siyahta sürtünme ve toz: ön uçta ve ortada daha açık
    K *= (1 + m_ * (0.35 * np.clip((n_le - 0.55) / 0.15, 0, 1) * np.clip((zf - 4.4) / 0.6, 0.2, 1)))[:, None]

    # ---------------------------------------------------------------- kırmızı
    KIRMIZI = lin(0xB5222A)
    SARI, KREM = lin(0xD9A92A), lin(0xE2E0D6)
    # Dudağın içi ve dıştaki şerit; yanda geriye uzanan ok (motor emişi uyarısı)
    kr_ = (KIRMIZI * (1 + 0.25 * (n_or - 0.5) + 0.3 * n_ge)[:, None]).astype(np.float32)
    kir2 = dud_.copy()
    SK_OK = [(2.4, 0.75), (2.092, 0.75), (2.082, 0.52), (2.060, 0.45), (2.052, 0.4), (2.039, 0.349), (1.996, 0.326), (1.9, 0.314), (1.804, 0.301), (1.5, 0.248), (1.116, 0.179), (1.5, 0.123), (1.7, 0.083), (1.868, 0.041), (1.98, 0.022),
             (2.026, -0.002), (2.04, -0.04), (2.046, -0.112), (2.046, -0.299), (2.035, -0.335), (2.4, -0.335)]
    for ad_ in ('RL', 'RR'):
        j, sd, _, _ = Y2[ad_].sekil(('c', SK_OK))
        kir2[Y2[ad_].i[j]] = np.maximum(kir2[Y2[ad_].i[j]], orta(sd))
    on_ = np.interp(Af, [0.30, 0.425], [2.1, 2.129])
    kir2 = np.maximum(kir2, gov2 * (Af > 0.33) * (Af < 0.46) * (yf > 0.42) * (yf < 0.63) * (zf < 2.2) * orta(on_ - 0.024 - zf, 0.003) * (nyf > -0.2))
    # Slatın arkasındaki sabit burun: üstte dikişe, altta kısa
    # Kırmızının arka kenarı düz çizgi; kademeyle arasında açık gri bant. Burnun ucu çıplak metal: kırmızı orada düzensiz biter
    sab_ = kan2 * (1 - slt_) * (1 - ail_) * orta(1.641 - Af, 0.003) * orta(Af - kes_, 0.003)
    cz_ = (0.49 - 0.776 * (Af - 1.637) - zf) * 0.79  # artı: çizginin gerisi
    bu_ = 0.0155 + 0.016 * (n_le - 0.45) + 0.006 * (n_kr - 0.5)
    ust2_ = (nyf > 0.02).astype(np.float32)
    m_ = sab_ * ust2_ * (1 - orta(cz_, 0.003)) * orta((f2_ - sr_) * wch2 + 0.004, 0.003)
    K *= (1 + 0.24 * m_)[:, None]
    m_ = sab_ * np.where(nyf > 0.02, orta((f2_ - bu_) * wch2, 0.004), orta((f2_ - 0.0445) * wch2, 0.003))
    metal_(m_ * 0.85, 0.72)
    # Yuvanın uç duvarları: içte kökün kesiti, dışta eğik kesik; ikisi de kademeye dek kırmızı
    duv_ = kan2 * (1 - slt_) * (f2_ > -0.01) * orta((f2_ - sr_) * wch2, 0.003) * np.maximum((np.abs(Af - 1.639) < 0.006) & (nxf * yan_ > 0.7), (np.abs(Af - kes_) < 0.012) & (nxf * yan_ < -0.5)).astype(np.float32)
    kir2 = np.maximum(kir2, np.maximum(duv_, sab_ * ust2_ * orta(cz_, 0.003) * orta((bu_ - f2_) * wch2, 0.004)))
    slk_ = (kan2 & (Af > 1.6))[:, None]
    SK_SABIT = kan2 * (1 - slt_) * (1 - ail_) * orta(1.60 - Af, 0.01) * orta(Af - kes_ - 0.02, 0.01) * orta(arka2 - 0.2 * wch2, 0.02)
    # Şerit önde turuncuya, arka kenarında koyu kırmızıya döner
    ts_ = np.clip(-cz_ / np.maximum((sr_ - 0.045) * wch2 * 0.79, 0.05), 0, 1)[:, None]
    ks2_ = np.where(ts_ < 0.45, lin(0xB4222B) + (lin(0xBE3034) - lin(0xB4222B)) * (ts_ / 0.45), lin(0xBE3034) + (lin(0xBC4634) - lin(0xBE3034)) * ((ts_ - 0.45) / 0.55))
    kr2_ = (ks2_ * (1 + 0.22 * (n_or - 0.5) + 0.25 * n_ge)[:, None]).astype(np.float32)
    K = K * (1 - kir2[:, None]) + np.where(slk_, kr2_, kr_) * kir2[:, None]
    # Uçuş yönünde ince açık çizikler, kümeler hâlinde
    cz2_ = gor(x2 * 85, y2 * 0, z2 * 6 + 3, 2)
    m_ = kir2 * slk_[:, 0] * np.clip((cz2_ - 0.70) / 0.05, 0, 1) * np.clip((gor(x2 * 2.3 + 4, y2 * 0, z2 * 1.5, 2) - 0.50) / 0.1, 0, 1) * np.clip((n_kr - 0.42) / 0.1, 0, 1) * 0.75
    K = K * (1 - m_[:, None]) + lin(0xD9C2AE) * m_[:, None]
    # Kırmızının üstünde solma: açık pembemsi sürtünme
    so_ = kir2 * np.where(slk_[:, 0], 0.14, 0.12) * np.clip((0.6 * n_le + 0.4 * gor(x2 * 3 + z2 * 9, y2 * 3, x2 * 14, 3) - 0.47) / 0.16, 0, 1)
    K = K * (1 - so_[:, None]) + np.where(slk_, lin(0xD88468), lin(0xC9787A)) * so_[:, None]

    # ---------------------------------------------------------------- yazı ve işaretler (birlik işareti yok)
    for ad_, z0_ in (('YL', 1.76), ('YR', 1.768)):
        ok_ = ('c', [(1.585, 0.232), (1.927, 0.232), (1.927, 0.246), (2.036, 0.18), (1.927, 0.113), (1.927, 0.131), (1.585, 0.131)])
        doldur(ad_, ok_, KREM, 0.97)
        yazi_(ad_, 'a4_tehlike', z0_ - 0.004, 0.182, 0.052, KIRMIZI, 0.95, 0.31)
    # Uyarı üçgeni (kırmızı, beyaz yazı)
    uc = [(2.757, 0.292), (2.475, 0.288), (2.614, 0.137)]
    doldur('Y', ('c', uc), KIRMIZI, 0.96)
    for ad_ in ('YL', 'YR'):
        yazi_(ad_, 'a4_uyari', 2.616, 0.266, 0.034, KREM, 0.95, 0.2)
    satir('Y', 2.56, 2.67, 0.236, 0.013, KREM, 31, 0.85)
    satir('Y', 2.575, 2.655, 0.216, 0.013, KREM, 32, 0.85)
    satir('Y', 2.595, 2.635, 0.197, 0.012, KREM, 33, 0.85)
    # Kurtarma oku: sarı, siyah kenarlı
    ok_ = ('c', [(2.264, 0.321), (2.208, 0.263), (2.451, 0.02), (2.408, -0.004), (2.565, -0.072), (2.54, 0.09), (2.504, 0.068)])
    doldur('Y', ok_, SARI, 0.96)
    cerceve('Y', ok_, 0.007, YAZI, 0.8)
    yazi_('YL', 'a4_kurtar', 2.352, 0.171, 0.05, YAZI, 0.92, 0.235, 46.0)
    yazi_('YR', 'a4_kurtar', 2.352, 0.171, 0.05, YAZI, 0.92, 0.235, -46.0)
    # Mürettebat uyarı levhaları (arma çemberinin gerisinde kalan uçları görünür)
    for ad_ in ('YL', 'YR'):
        doldur(ad_, ('k', 2.848, 2.941, -0.441, -0.328, 0.004), SARI, 0.9)
        doldur(ad_, ('k', 2.858, 2.931, -0.428, -0.342, 0.003), KREM, 0.9)
        doldur(ad_, ('k', 2.71, 2.816, -0.451, -0.316, 0.004), KREM, 0.9)
        doldur(ad_, ('k', 2.71, 2.816, -0.345, -0.316, 0.004), SARI, 0.95)
        for k_ in range(4):
            satir(ad_, 2.72, 2.806, -0.365 - 0.021 * k_, 0.012, YAZI, 90 + k_, 0.75)
    # Burundaki ve gövdedeki küçük yazılar
    for ad_, (a0, a1, b0) in (('YL', (4.514, 4.666, -0.116)), ('YR', (4.53, 4.68, -0.12))):
        satir(ad_, a0, a1, b0, 0.016, YAZI, 11, 0.9)
        satir(ad_, a0 + 0.02, a1 - 0.03, b0 - 0.022, 0.015, YAZI, 12, 0.9)
    satir('YL', 4.295, 4.461, -0.527, 0.014, YAZI, 13, 0.8)
    satir('YL', 4.32, 4.45, -0.546, 0.013, YAZI, 14, 0.8)
    satir('YR', 4.30, 4.45, -0.78, 0.015, YAZI, 15, 0.8)
    satir('YL', 3.10, 3.25, -0.52, 0.014, KREM, 16, 0.8)
    doldur('YL', ('k', 3.184, 3.304, 0.231, 0.308, 0.004), lin(0xA7A8A4), 0.6)
    satir('YR', -0.19, -0.045, -0.165, 0.014, YAZI, 17, 0.8)
    satir('YR', -0.17, -0.06, -0.187, 0.013, YAZI, 18, 0.8)
    satir('YR', -0.17, -0.07, -0.28, 0.013, YAZI, 19, 0.7)
    for k_ in range(2):
        satir('YL', -0.76, -0.63, -0.44 - 0.022 * k_, 0.013, YAZI, 20 + k_, 0.8)
        satir('YR', -0.76, -0.65, -0.48 - 0.022 * k_, 0.013, YAZI, 22 + k_, 0.8)
    satir('Y', -5.271, -5.025, 0.57, 0.013, YAZI, 24, 0.7)
    satir('Y', -4.66, -4.47, 1.505, 0.012, YAZI, 25, 0.5)
    for ad_, z0_ in (('YL', -3.608), ('YR', -3.63)):
        cerceve(ad_, ('k', z0_, z0_ + 0.141, -0.411, -0.378, 0.004), 0.005, YAZI, 0.55)
    # Yatay kuyruğun ayar çizgileri ve sayıları
    for ad_ in ('YL', 'YR'):
        for y0_, k_ in ((0.754, 0.024), (0.664, 0.01), (0.598, 0.01)):
            doldur(ad_, ('k', -4.087, -3.999, y0_ - k_ / 2, y0_ + k_ / 2, 0.002), YAZI, 0.9)
            satir(ad_, -3.988, -3.945, y0_, 0.026, YAZI, int(y0_ * 1000), 0.85)
    # Servis adı, uçak tipi, tepki uyarısı, kanca uyarısı
    harfler('YL', -3.514, -0.175, 0.29, YAZI, -1.5)
    harfler('YR', -3.42, -0.21, 0.288, YAZI, 1.4)
    yazi_('YL', 'a4_tip', -5.105, 0.098, 0.058, YAZI, 0.9, 0.21, -1.0)
    yazi_('YR', 'a4_tip', -5.095, 0.09, 0.058, YAZI, 0.9, 0.21, 1.0)
    for ad_, dy_ in (('YL', 0.0), ('YR', -0.002)):
        kt_ = ('c', [(-5.439, 0.236 + dy_), (-5.62, 0.246 + dy_), (-5.62, 0.163 + dy_), (-5.439, 0.156 + dy_)])
        doldur(ad_, kt_, KREM, 0.55)
        doldur(ad_, ('c', [(-5.4435, 0.2315 + dy_), (-5.6155, 0.241 + dy_), (-5.6155, 0.168 + dy_), (-5.4435, 0.161 + dy_)]), KIRMIZI, 0.96)
        yazi_(ad_, 'a4_dikkat', -5.53, 0.2155 + dy_, 0.0215, KREM, 0.95, 0.098, 2.5 if ad_ == 'YL' else -2.5)
        yazi_(ad_, 'a4_jet', -5.53, 0.1855 + dy_, 0.0215, KREM, 0.95, 0.108, 2.5 if ad_ == 'YL' else -2.5)
    for ad_, z0_, dy_ in (('YL', -4.034, 0.0), ('YR', -4.038, -0.011)):
        yazi_(ad_, 'a4_tehlike', z0_, -0.334 + dy_, 0.026, KIRMIZI, 0.95, 0.118)
        yazi_(ad_, 'a4_kanca', z0_, -0.376 + dy_, 0.026, KIRMIZI, 0.95, 0.25)
        doldur(ad_, ('c', [(z0_ - 0.006, -0.393 + dy_), (z0_ + 0.006, -0.393 + dy_), (z0_ + 0.006, -0.42 + dy_), (z0_ + 0.022, -0.42 + dy_), (z0_, -0.444 + dy_), (z0_ - 0.022, -0.42 + dy_), (z0_ - 0.006, -0.42 + dy_)]), KIRMIZI, 0.95)
    # Sağ kanadın üstünde koyu yuvarlak uyarı levhası, sırtta anten levhası
    wu_ = Y2['WU']
    sg_ = xf[wu_.i] < 0
    j, sd, _, _ = wu_.daire(0.2, 1.645, 0.09)
    bas(wu_, j, orta(sd) * sg_[j], lin(0x3B3835), 0.93)
    for k_, (dz_, w_) in enumerate(((0.045, 0.05), (0.02, 0.07), (-0.012, 0.075), (-0.04, 0.05))):
        j = wu_.sec(0.2 + dz_ - 0.008, 0.2 + dz_ + 0.008, 1.645 - w_, 1.645 + w_)
        hc_ = np.floor(wu_.v[j] / 0.011).astype(np.int64)
        bas(wu_, j, sg_[j] * (hash3(hc_, hc_ * 0 + k_, hc_ * 0 + 9) > 0.25), lin(0xB9B4A8), 0.8)
    cerceve('T', ('d', 1.735, 0.0, 0.08), 0.008, lin(0x57534C), 0.55)
    for k_ in range(2):
        j = Y2['T'].sec(1.70 + 0.03 * k_, 1.716 + 0.03 * k_, -0.045, 0.045)
        hc_ = np.floor(Y2['T'].v[j] / 0.012).astype(np.int64)
        bas(Y2['T'], j, (hash3(hc_, hc_ * 0 + k_, hc_ * 0 + 3) > 0.3) * 1.0, YAZI, 0.7)

    # ---------------------------------------------------------------- delik, yarık, ağız (doku; küçük girintiler)
    DELIK, HALKA = lin(0x131314), lin(0x8D8C88)
    for ad_, a0, a1 in (('YL', -0.872, -0.616), ('YR', -0.89, -0.62)):
        # Gömme hava alığı: arkada derin ve siyah, öne doğru yüzeye çıkar
        a_ = Y2[ad_]
        j, sd, _, _ = a_.sekil(('k', a0, a1, -0.031, 0.05, 0.004))
        bas(a_, j, orta(sd) * np.clip((a1 - a_.u[j]) / (0.72 * (a1 - a0)), 0, 1) ** 1.3, DELIK, 0.95)
    doldur('YL', ('d', -0.459, 0.356, 0.07), HALKA, 0.3)
    doldur('YL', ('d', -0.459, 0.356, 0.029), DELIK, 0.97)
    a_ = Y2['YR']
    j = a_.sec(-0.56, -0.31, -0.40, -0.14)
    du, dv = a_.u[j] + 0.435, a_.v[j] + 0.27
    q_ = np.hypot((du * 0.82 + dv * 0.57) / 1.0, (dv * 0.82 - du * 0.57) / 0.72)
    bas(a_, j, orta(np.abs(q_ - 0.062) - 0.009), HALKA, 0.8)
    bas(a_, j, orta(q_ - 0.052), DELIK, 0.97)
    # Yuvarlak yakıt kapağı (sol)
    cerceve('YL', ('d', 0.196, -0.184, 0.062), 0.013, lin(0x5F594F), 0.8)
    doldur('YL', ('d', 0.196, -0.184, 0.009), lin(0x4A443C), 0.8)
    # Panjurlar, burundaki eğik yarıklar, sağ üstteki koyu baklava, yan camlar
    for ad_, a0, a1, b0 in (('YL', -3.832, -3.536, -0.56), ('YR', -3.855, -3.57, -0.575), ('YR', -3.40, -3.34, -0.622)):
        for k_ in range(int((a1 - a0) / 0.03)):
            doldur(ad_, ('k', a0 + 0.03 * k_ + 0.004, a0 + 0.03 * k_ + 0.024, b0 - 0.011, b0 + 0.011, 0.003), DELIK, 0.8)
    for s_ in (1, -1):
        # Burnun altında iki ince eğik yarık: önden bakan yüzde, |x| ve y ile (içi açık, çevresi koyu çizgi)
        q0, q1 = np.array([0.163, -0.591]), np.array([0.093, -0.652])
        L_ = np.hypot(*(q1 - q0))
        dx_, dy_ = Af - q0[0], yf - q0[1]
        t_ = np.clip((dx_ * (q1[0] - q0[0]) + dy_ * (q1[1] - q0[1])) / L_ ** 2, 0.06, 0.94)
        sd_ = np.hypot(dx_ - t_ * (q1[0] - q0[0]), dy_ - t_ * (q1[1] - q0[1])) - 0.0065
        on_ = gov2 & (zf > 5.5) & (xf * s_ > 0) & (yf < -0.55)
        m_ = (orta(np.abs(sd_) - 0.0022) * 0.75 + orta(sd_) * 0.3).clip(0, 0.9) * on_
        K = K * (1 - m_[:, None]) + lin(0x3A352F) * m_[:, None]
    doldur('Y', ('c', [(4.69, -0.052), (4.525, -0.042), (4.515, -0.054), (4.522, -0.077), (4.686, -0.084), (4.695, -0.072)]), lin(0x3C4048), 0.75)
    doldur('YR', ('d', 5.57, -0.61, 0.014), DELIK, 0.9)
    doldur('Y', ('d', 4.549, -0.007, 0.008), DELIK, 0.9)
    doldur('Y', ('k', 3.355, 3.391, 0.12, 0.258, 0.018), lin(0xA09E94), 0.5)

    # ---------------------------------------------------------------- dökülme: mavi gri astar ve koyu, kirli kenar
    mavi, acik, koyu = np.zeros(TEX * TEX, np.float32), np.zeros(TEX * TEX, np.float32), np.zeros(TEX * TEX, np.float32)

    def dok_(i, m, renk):
        h_d = koyu if renk else acik
        h_d[i] = np.maximum(h_d[i], m)

    # Kapak kenarları: eni dalgalı, yer yer kopuk
    for yz_, sk_, _, as_, rk_, _ in SK_KAP:
        if as_:
            as_ *= 0.7 if yz_[0] in 'WS' else 0.42
            for ad_ in sk_yuz(yz_):
                a_ = Y2[ad_]
                j, sd, _, _ = a_.sekil(sk_)
                i = a_.i[j]
                g_ = as_ * (0.12 + 1.25 * np.clip((n_le[i] - 0.40) / 0.22, 0, 1) + 0.9 * (n_kr[i] - 0.5))
                dok_(i, np.clip((g_ - np.abs(sd + 0.3 * as_)) / 0.0035 + 0.5, 0, 1) * 0.92, rk_)

    # Kanat üstündeki oval kapaklar: ince koyu halka; içinde, kenarı boyunca kimi çok kimi az, düzensiz dökülme
    n_ov = 0.62 * gor(x2 * 13 + 3 * np.sign(x2), y2 * 0, z2 * 13 + 7, 2) + 0.38 * n_kr
    for k_, (z0_, x0_) in enumerate(SK_OVAL):
        a_ = Y2['WU']
        j, sd, _, _ = a_.kutu(z0_ - 0.072, z0_ + 0.072, x0_ - 0.112, x0_ + 0.112, 0.068)
        i = a_.i[j]
        co_ = hash3(np.full(len(i), k_ + 5), yan_[i] + 2, np.full(len(i), 7))
        m_ = orta(np.abs(sd + 0.002) - 0.0043, 0.0035) * np.clip(0.42 + 0.45 * n_or[i] + 0.18 * co_, 0, 0.92)
        K[i] = K[i] * (1 - m_[:, None]) + lin(0x5E564B) * m_[:, None]
        g_ = 0.007 + 0.021 * np.clip((n_ov[i] - 0.50) / 0.16, 0, 1)
        dok_(i, np.clip((g_ - (-sd - 0.006)) / 0.0035 + 0.5, 0, 1) * (sd < -0.0055) * np.clip((n_ov[i] - (0.60 - 0.20 * co_)) / 0.02, 0, 1) * 0.9, 0)

    def dikis_dok(yuz, pts, gen, esik, renk=0, tohum=0.0):
        # Dikiş boyunca öbek öbek dökülme: gen en geniş yarı en, esik küçüldükçe sık
        for ad_ in sk_yuz(yuz):
            a_ = Y2[ad_]
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=gen * 2 + 0.02)
                i = a_.i[j]
                q = np.clip((n_le[i] - esik) / 0.14, 0, 1) * gen * (0.55 + 0.9 * n_kr[i])
                dok_(i, np.clip((q - np.abs(d)) / 0.0035, 0, 1) * m * 0.92, renk)

    def leke(yuz, liste, renk=0, guc=0.95):
        # Tek tek dökülme: (z, v, yarı boy z, yarı boy v), kenarı kırıntılı
        for z0_, v0_, bz2, bv2 in liste:
            for ad_ in sk_yuz(yuz):
                a_ = Y2[ad_]
                R_ = max(bz2, bv2) * 1.7
                j = a_.sec(z0_ - R_, z0_ + R_, v0_ - R_, v0_ + R_)
                i = a_.i[j]
                q_ = np.hypot((a_.u[j] - z0_) / bz2, (a_.v[j] - v0_) / bv2)
                dok_(i, np.clip((1.0 - q_ + 2.4 * (n_kr[i] - 0.5) + 1.2 * (n_le[i] - 0.5)) / 0.12, 0, 1) * guc, renk)

    # Sırt dikişleri, hava ağzı gövdesinin birleşimleri
    for s_ in (1, -1):
        dikis_dok('T', [(2.0, 0.335 * s_), (1.5, 0.332 * s_), (1.3, 0.318 * s_), (0.5, 0.31 * s_), (0.2, 0.3 * s_), (-0.2, 0.283 * s_), (-0.56, 0.275 * s_)], 0.011, 0.51)
        dikis_dok('T', [(-0.6, 0.538 * s_), (-1.0, 0.523 * s_), (-1.4, 0.506 * s_), (-1.72, 0.49 * s_)], 0.009, 0.51)
    dikis_dok('T', [(-0.578, 0.5), (-0.582, 0.0), (-0.578, -0.5)], 0.011, 0.51)
    dikis_dok('T', [(-1.72, 0.5), (-1.76, 0.15), (-1.76, -0.15), (-1.72, -0.5)], 0.013, 0.49)
    dikis_dok('T', [(-2.6, 0.52), (-2.67, 0.2), (-2.67, -0.2), (-2.6, -0.52)], 0.011, 0.50)
    dikis_dok('T', [(1.485, 0.33), (1.485, -0.33)], 0.010, 0.50)
    dikis_dok('R', [(1.5, 0.7), (1.481, 0.32), (1.479, -0.4)], 0.013, 0.52, 1)
    dikis_dok('R', [(0.455, 0.7), (0.455, 0.2)], 0.014, 0.50)
    dikis_dok('R', [(0.455, 0.2), (0.455, -0.385)], 0.016, 0.47, 1)
    dikis_dok('R', [(1.945, 0.6), (1.927, 0.3)], 0.016, 0.47)
    dikis_dok('R', [(-0.592, 0.7), (-0.592, -0.41)], 0.012, 0.52, 1)
    dikis_dok('Y', [(-0.595, 0.431), (-1.176, 0.42), (-1.76, 0.412)], 0.013, 0.50)
    dikis_dok('Y', SK_ALT[1:], 0.008, 0.49, 1)
    dikis_dok('G', [(-1.792, 0.6), (-1.76, 0.412), (-1.747, -0.1), (-1.752, -0.7)], 0.012, 0.53, 1)
    dikis_dok('Y', [(-2.728, 0.488), (-2.699, 0.336), (-2.683, 0.0)], 0.012, 0.53, 1)
    dikis_dok('Y', [(2.76, 0.312), (2.4, 0.448), (2.112, 0.529), (1.93, 0.58)], 0.014, 0.52)
    dikis_dok('Y', SK_ETEK, 0.010, 0.52)
    dikis_dok('YR', [(4.5, -0.515), (3.7, -0.513), (2.2, -0.505), (1.4, -0.52)], 0.014, 0.46, 1)
    # Kanat ve yatay kuyruk dikişleri
    dikis_dok('WU', [(0.568, 0.7), (0.56, 1.0), (0.545, 1.42), (0.49, 1.5), (0.42, 1.635)], 0.020, 0.47, 1)
    dikis_dok('WU', [(0.545, 1.42), (0.49, 1.5), (0.42, 1.635)], 0.03, 0.47)
    dikis_dok('WU', [(-0.575, 2.9), (-0.73, 3.1), (-0.80, 3.16)], 0.024, 0.42)
    dikis_dok('WU', [(0.425, 1.62), (0.33, 1.74)], 0.020, 0.42)
    dikis_dok('WU', [(-1.7, 0.6), (-1.7, 2.345)], 0.011, 0.54)
    dikis_dok('SU', [(-4.7, 0.1), (-4.7, 0.37), (-5.49, 1.505)], 0.010, 0.54)
    dikis_dok('S', [(-5.42, 1.508), (-5.64, 1.508)], 0.010, 0.50)
    # Yüzgecin hücum kenarında ve panellerinde
    dikis_dok('Y', [(-4.62, 2.125), (-5.48, 2.125)], 0.010, 0.54)
    for y_, z_, bz2, by2 in ((2.44, -5.0, 0.05, 0.03), (2.145, -4.65, 0.03, 0.025), (1.79, -4.23, 0.05, 0.03), (1.68, -4.1, 0.02, 0.015), (1.41, -3.765, 0.02, 0.018), (1.2, -3.36, 0.03, 0.012), (1.05, -3.02, 0.03, 0.012)):
        leke('YL', [(z_ - 0.02, y_ - 0.012, bz2, by2)])
    leke('YR', [(-5.0, 2.4, 0.04, 0.025), (-4.51, 1.96, 0.035, 0.022), (-4.26, 1.77, 0.03, 0.02), (-3.71, 1.33, 0.025, 0.018), (-3.62, 1.22, 0.03, 0.012)])
    # Tek tek ölçülen yerler (sol ve sağ)
    leke('YL', [(5.48, -0.50, 0.012, 0.05), (4.888, -0.35, 0.008, 0.06), (5.20, -0.225, 0.05, 0.012), (2.55, 0.485, 0.05, 0.012), (4.68, -0.05, 0.03, 0.008), (0.45, 0.59, 0.02, 0.015), (1.94, 0.5, 0.012, 0.03)])
    leke('YR', [(5.22, -0.35, 0.014, 0.035), (0.43, 0.585, 0.022, 0.016), (0.44, 0.47, 0.012, 0.012), (1.455, 0.425, 0.022, 0.034), (1.96, 0.52, 0.02, 0.02), (1.925, 0.30, 0.014, 0.05), (1.86, 0.35, 0.02, 0.02), (1.87, 0.56, 0.012, 0.012)])
    leke('YL', [(-2.69, -0.03, 0.03, 0.022), (0.445, -0.30, 0.011, 0.065), (-0.6, -0.37, 0.014, 0.03), (1.47, -0.34, 0.010, 0.035), (-1.76, -0.38, 0.016, 0.02), (2.2, -0.3, 0.012, 0.02)], 1)
    leke('YR', [(-2.71, -0.03, 0.03, 0.022), (0.43, -0.27, 0.018, 0.07), (-0.62, -0.365, 0.014, 0.03), (-1.75, -0.375, 0.02, 0.025), (-1.39, -0.395, 0.024, 0.010), (-2.0, -0.13, 0.014, 0.03), (-1.72, -0.185, 0.014, 0.018), (5.23, -0.59, 0.01, 0.02),
                (1.4, -0.03, 0.014, 0.012), (1.85, -0.105, 0.02, 0.014), (0.05, -0.08, 0.02, 0.012), (-0.28, -0.38, 0.025, 0.014), (0.75, -0.31, 0.014, 0.02)], 1)
    leke('T', [(1.955, 0.365, 0.020, 0.034), (1.94, -0.345, 0.036, 0.013), (1.93, -0.46, 0.010, 0.03), (1.85, 0.475, 0.010, 0.018), (1.465, 0.33, 0.042, 0.014), (1.475, -0.345, 0.024, 0.024), (1.478, 0.25, 0.009, 0.045),
                (1.487, 0.53, 0.012, 0.028), (1.36, 0.47, 0.012, 0.012), (1.485, -0.17, 0.008, 0.02), (1.735, 0.085, 0.024, 0.013)])
    # Kanadın üstü: kökte basılan yerde büyük dökülmeler, uca doğru seyrek
    kok_ = (kan2 * (nyf > 0.3) * np.clip((-0.10 - zw_) / 0.10, 0, 1) * np.clip((zw_ + 1.67) / 0.07, 0, 1)).astype(np.float32)
    # Kaplanan pay uzaklıkla azalır; eşik gürültünün kendi dağılımından (iri öbek + orta + kırıntı: kenarlar ufalanmış, aralarda adacıklar)
    n_kk = 0.50 * gor(x2 * 6.6 + 3 * np.sign(x2), y2 * 0, z2 * 6.2 + 5, 3) + 0.31 * gor(x2 * 18 + 7 * np.sign(x2), y2 * 0, z2 * 17 + 2, 3) + 0.19 * n_kr
    pay_ = np.interp(Af, [0.5, 0.70, 0.80, 0.90, 1.0, 1.12, 1.3], [0.70, 0.66, 0.50, 0.21, 0.055, 0.012, 0.0]) * (1 - 0.5 * np.exp(-((zw_ + 1.13) / 0.06) ** 2)) * kok_
    dag_ = np.quantile(n_kk[(kok_ > 0.5) & (Af < 1.2)], np.linspace(0, 1, 401))
    mavi = np.maximum(mavi, np.clip((n_kk - np.interp(1 - pay_, np.linspace(0, 1, 401), dag_)) / 0.010, 0, 1) * (pay_ > 0.003) * 0.95)
    n_k2 = gor(x2 * 23 + 5 * np.sign(x2), y2 * 0, z2 * 20 + 9, 3)
    acik = np.maximum(acik, np.clip((n_k2 - (0.88 - 0.21 * kok_ * (1 - yum_((Af - 0.86) / 0.42)))) / 0.02, 0, 1) * kok_ * 0.9)
    leke('WU', [(0.37, 0.97, 0.025, 0.04), (0.34, 1.45, 0.02, 0.03), (-0.51, 1.05, 0.04, 0.05), (-0.97, 1.49, 0.025, 0.04), (-1.44, 1.8, 0.02, 0.03), (-0.4, 2.0, 0.02, 0.02), (-0.6, 1.17, 0.03, 0.04), (-0.7, 2.9, 0.014, 0.02),
                (-1.72, 1.2, 0.014, 0.05), (-2.1, 1.0, 0.02, 0.02), (-1.28, 2.2, 0.014, 0.018)])
    leke('SU', [(-4.755, 0.43, 0.022, 0.042), (-4.835, 0.535, 0.012, 0.02), (-4.93, 0.51, 0.012, 0.015), (-5.105, 0.875, 0.018, 0.03), (-5.36, 1.27, 0.014, 0.022), (-5.2, 0.4, 0.010, 0.010), (-4.42, 0.42, 0.008, 0.016)])
    # Seyrek küçük döküntüler: kanat ve kuyruk üstü (mavi), gövde yanı (koyu)
    acik = np.maximum(acik, np.clip((n_kr + 0.35 * (n_le - 0.5) - 0.815) / 0.02, 0, 1) * (nyf > 0.3) * (kan2 | yat2) * (1 - np.maximum(ail_, elv_)) * 0.85)
    koyu = np.maximum(koyu, np.clip((n_kr + 0.35 * (n_le - 0.5) - 0.815) / 0.02, 0, 1) * gov2 * (np.abs(nxf) > 0.3) * 0.7)
    # Kapakların kenarları (takım): alt kenarda koyu pas
    for ad_ in ('DL', 'DR'):
        dikis_dok(ad_, [(1.262, -1.592), (0.47, -1.592)], 0.012, 0.52, 1)
        dikis_dok(ad_, [(0.441, -0.95), (0.441, -1.59)], 0.012, 0.50, 1)
        dikis_dok(ad_, [(4.36, -1.206), (2.84, -1.222)], 0.022, 0.48, 1)
        dikis_dok(ad_, [(4.38, -0.906), (2.84, -0.906)], 0.012, 0.50)
        dikis_dok(ad_, [(0.44, -1.226), (-0.9, -1.226)], 0.018, 0.48, 1)
        leke(ad_, [(0.93, -1.245, 0.012, 0.01), (0.49, -1.25, 0.012, 0.02), (0.907, -1.37, 0.01, 0.01), (1.15, -1.465, 0.012, 0.012), (0.6, -1.535, 0.03, 0.012), (0.85, -1.26, 0.01, 0.01), (0.8, -1.505, 0.016, 0.012)], 1)
        leke(ad_, [(0.88, -0.93, 0.014, 0.012), (0.8, -0.87, 0.02, 0.01), (0.47, -1.07, 0.008, 0.02)])
    # Siyahta, metalde ve yazıda astar görünmez; kırmızıda dudak çıplak metale iner
    ort_ = (1 - 0.7 * siyah2) * (1 - metal2) * (1 - bor_)
    mavi, acik, koyu = mavi * ort_, acik * ort_, koyu * ort_
    # Astar iki tonlu: altta neredeyse siyah gri, yer yer arduvaz (görsel 5'in güneşteki yerlerinden: 78,76,77 ... 94,97,110)
    ar_ = np.clip((gor(x2 * 4 + 8, y2 * 4, z2 * 4 + 3, 3) + 0.25 * (n_in - 0.5) - 0.40) / 0.2, 0, 1)[:, None]
    mv_ = ((lin(0x4F4D4E) * (1 - ar_) + lin(0x5A606C) * ar_) * (0.92 + 0.4 * (n_in - 0.5))[:, None]).astype(np.float32)
    ma_ = (lin(0x697281) * (0.94 + 0.35 * (n_in - 0.5))[:, None]).astype(np.float32)
    kk_ = (lin(0x746F68) * (0.9 + 0.7 * (n_in - 0.5))[:, None]).astype(np.float32)
    koyu = koyu * 0.9
    # Dökülmenin çevresinde ince açık kenar (kalkmış boya)
    ken_ = np.maximum(mavi, acik)
    ken_ = np.clip(f_(bula(ken_.reshape(TEX, TEX), 2)) * 2.2, 0, 1) * (1 - np.clip(ken_ * 2, 0, 1))
    K *= (1 + 0.10 * ken_)[:, None]
    K = K * (1 - acik[:, None]) + ma_ * acik[:, None]
    K = K * (1 - mavi[:, None]) + mv_ * mavi[:, None]
    K = K * (1 - koyu[:, None]) + kk_ * koyu[:, None]
    dk_ = np.clip((n_kr + 0.5 * (n_le - 0.5) - 0.70) / 0.03, 0, 1) * dud_ * 0.9
    metal_(dk_)

    # ---------------------------------------------------------------- kir
    cv, gr2 = f_(cav2), f_(groove2)
    halo = f_(bula(cav2, 14))
    ho = np.clip(halo * 3.0, 0, 1) * yum_((n_or - 0.32) / 0.35)
    KIR = np.array([0.80, 0.735, 0.645], np.float32)
    K *= 1 - (1 - KIR) * ((0.70 - 0.2 * bz_) * ho)[:, None]
    dk = np.clip(cv * 1.6, 0, 1) * np.clip(0.3 + 0.35 * n_or + 0.75 * n_le, 0, 1.05)
    K = K * (1 - 0.50 * dk[:, None]) + lin(0x54493C) * 0.28 * dk[:, None]
    pr = np.clip(f_(P2) * 1.5, 0, 1) * (0.5 + 0.65 * n_or) * (1 - 0.6 * siyah2) * np.where(kan2 | yat2, 0.62, np.where(zf > 2.75, 0.55, 1.0)).astype(np.float32) * (1 - 0.35 * gov2 * np.clip(nyf, 0, 1))
    K = K * (1 - 0.54 * pr[:, None]) + lin(0x36312B) * 0.26 * pr[:, None]
    # Siyahın perçin başlarında boya kalkmış: açık noktalar
    pb_ = np.clip(f_(P2) * 1.8 - 0.4, 0, 1) * siyah2 * np.clip((n_or - 0.38) / 0.2, 0, 1) * 0.55
    K = K * (1 - pb_[:, None]) + lin(0xB9B5AC) * pb_[:, None]
    # Çerçeve sıraları boyunca yumuşak kir: dik perçin sıralarının iki yanı koyu, aralar açık
    ph_ = np.clip(f_(bula(P2, 10)) * 3.4, 0, 1)
    K *= 1 - (1 - np.array([0.87, 0.84, 0.785], np.float32)) * (ph_ * (0.35 + 0.9 * n_or) * (1 - 0.35 * bz_))[:, None]
    # Yağmur izleri: yanlarda yukarıdan aşağı ince çizgiler; hava ağzı gövdesinde ve orta gövdede yoğun, burunda seyrek
    dik_y = gov2 | (fin_ > 0.5) | (rud_ > 0.5)
    yn = np.clip(np.abs(nxf) * 1.5 - 0.3, 0, 1) * dik_y * (1 - 0.7 * siyah2) * (1 - 0.85 * metal2) * (1 - 0.6 * kir2)
    s1 = gor(z2 * 25, y2 * 3.2 + 5 * np.sign(x2), z2 * 0 + 3, 3)
    s2 = gor(z2 * 58, y2 * 6.0 + 9 * np.sign(x2), z2 * 0 + 7, 2)
    s3 = gor(z2 * 9, y2 * 1.8 + 2 * np.sign(x2), z2 * 0 + 11, 3)
    yer = np.interp(zf, [-5.4, -4.6, -2.7, -1.75, 0.45, 1.5, 1.95, 2.3, 5.5], [0.30, 0.38, 0.55, 0.93, 1.1, 0.85, 0.5, 0.16, 0.11]) * np.where((fin_ > 0.5) | (rud_ > 0.5), 0.55, 1.0)
    yg_ = yum_((gor(z2 * 1.4 + 7, y2 * 1.9 + 3 * np.sign(x2), z2 * 0 + 2, 3) - 0.38) / 0.28)
    iz1 = (np.clip((s1 - 0.48) / 0.22, 0, 1) * 0.55 + np.clip((s2 - 0.53) / 0.2, 0, 1) * 0.35 + np.clip((s3 - 0.47) / 0.2, 0, 1) * 0.35) * (0.25 + 0.75 * yg_) * yer
    K *= 1 - (1 - np.array([0.72, 0.69, 0.63], np.float32)) * np.clip(iz1 * yn, 0, 1)[:, None]
    K *= (1 + 0.05 * np.clip((0.46 - s1) / 0.2, 0, 1) * yn * yer)[:, None]
    # Hava ağzı gövdesinin altı ve kanadın üstündeki köşe: toplanmış kir
    alk_ = gov2 * (zf < 1.95) * (zf > -1.76) * yum_((-0.10 - yf) / 0.32) * (yf > -0.62) * (0.45 + 0.9 * np.clip((s3 - 0.35) / 0.3, 0, 1))
    K *= 1 - (1 - np.array([0.79, 0.755, 0.69], np.float32)) * np.clip(alk_, 0, 1)[:, None]
    # Akıntı lekeleri: kapakların ve dikiş uçlarının altından aşağı (z0, z1, üst y, boy, güç, yan: 1 sol, −1 sağ, 0 iki yan)
    for z0_, z1_, yb_, boy_, k_, s_ in ((4.08, 4.2, -0.27, 0.22, 0.45, 1), (-0.30, 0.01, -0.36, 0.2, 0.6, 1), (0.13, 0.27, -0.25, 0.14, 0.5, 1), (-0.52, -0.40, 0.29, 0.35, 0.45, 1), (-0.88, -0.62, -0.03, 0.35, 0.5, 0),
                                        (-0.77, -0.63, 0.46, 0.16, 0.7, 0), (0.30, 0.47, 0.35, 0.6, 0.5, -1), (0.36, 0.47, 0.1, 0.45, 0.55, 1), (0.49, 0.76, -0.33, 0.12, 0.5, -1), (1.46, 1.56, 0.1, 0.5, 0.35, 0), (-2.8, -2.66, 0.02, 0.3, 0.75, 0),
                                        (-1.84, -1.73, 0.4, 0.75, 0.4, 0), (-3.86, -3.79, 0.0, 0.42, 0.45, 0), (-4.68, -4.58, 0.36, 0.5, 0.45, 0), (2.86, 3.0, -0.3, 0.3, 0.25, 0), (-0.19, -0.05, 0.545, 0.22, 0.6, -1),
                                        (-4.66, -4.46, 1.52, 0.3, 0.4, 0), (-4.45, -4.31, 1.28, 0.2, 0.35, 0), (5.21, 5.25, -0.2, 0.3, 0.4, -1), (3.93, 3.96, -0.5, 0.35, 0.3, 0), (4.48, 4.52, -0.1, 0.5, 0.3, 0)):
        a_ = np.clip(1 - (yb_ - yf) / boy_, 0, 1) * (yf < yb_) * np.clip((zf - z0_) / 0.03, 0, 1) * np.clip((z1_ - zf) / 0.03, 0, 1) * (np.abs(nxf) > 0.15) * dik_y * (1.0 if s_ == 0 else (yan_ == s_))
        ne = np.clip((0.5 * s1 + 0.5 * s2 - 0.38) / 0.16, 0, 1)
        K *= 1 - (1 - np.array([0.62, 0.55, 0.46], np.float32)) * np.clip(a_ * ne * k_ * 1.3, 0, 1)[:, None]
    # Karın: toz ve yağ, arkaya doğru çizgili
    kr = yum_((-0.25 - nyf) / 0.6) * (gov2 | alt2)
    kn = gor(x2 * 9, y2 * 3, z2 * 1.1 + 5, 3)
    kb = gor(x2 * 26, y2 * 5, z2 * 1.6 + 1, 3)
    K *= 1 - (1 - np.array([0.80, 0.755, 0.69], np.float32)) * (kr * (0.30 + 0.9 * np.clip((kn - 0.44) / 0.3, 0, 1) + 0.35 * np.clip((kb - 0.5) / 0.2, 0, 1)))[:, None]
    # Kanat: akış yönünde kir; oval kapakların gerisinde kahverengi izler
    kw = (kan2 | yat2).astype(np.float32)
    wn = gor(x2 * 13, y2 * 0, z2 * 1.3 + 2, 3)
    wi = gor(x2 * 40, y2 * 0, z2 * 2.2 + 8, 3)
    K *= 1 - (1 - np.array([0.85, 0.82, 0.765], np.float32)) * (kw * np.clip((wn - 0.46) / 0.24, 0, 1) * (0.75 + 0.35 * (nyf < 0)) * (1 - 0.4 * bz_))[:, None]
    # Geniş soluk leke ve içinde, arkaya doğru incelen koyu kahve çizgi (kapaktan sızan yağ)
    izk, izd = np.zeros(TEX * TEX, np.float32), np.zeros(TEX * TEX, np.float32)
    iw_ = np.flatnonzero(kan2 & (nyf > 0.3) & (Af < 3.3))
    aw_, zq_, yw_ = Af[iw_], zw_[iw_], yan_[iw_]
    for k_, (z0_, x0_) in enumerate(SK_OVAL):
        gu_ = 0.25 + 0.75 * hash3(np.full(len(iw_), k_), yw_ + 3, np.full(len(iw_), 8))
        ka_ = (hash3(np.full(len(iw_), k_ + 40), yw_ + 3, np.full(len(iw_), 2)) - 0.5) * 0.07
        ge_ = z0_ - 0.064 - zq_
        izk[iw_] = np.maximum(izk[iw_], gu_ * np.clip(1 - np.abs(aw_ - x0_) / 0.105, 0, 1) ** 0.5 * np.clip(ge_ / 0.02, 0, 1) * np.clip(1 - ge_ / (0.22 + 0.4 * gu_), 0, 1))
        by_ = 0.10 + 0.34 * gu_
        en_ = 0.007 + 0.026 * np.clip(1 - ge_ / (0.6 * by_), 0, 1) ** 1.5
        izd[iw_] = np.maximum(izd[iw_], gu_ * np.clip(1.25 * (1 - np.abs(aw_ - x0_ - ka_ - 0.02 * ge_) / en_), 0, 1) * np.clip(ge_ / 0.012, 0, 1) * np.clip(1 - ge_ / by_, 0, 1) ** 0.8)
    K *= 1 - (1 - np.array([0.72, 0.63, 0.50], np.float32)) * (izk * np.clip((wi - 0.44) / 0.16, 0, 1) * 0.40)[:, None]
    K *= 1 - (1 - np.array([0.60, 0.50, 0.38], np.float32)) * np.clip(izd * (0.55 + 0.8 * wn), 0, 1)[:, None]
    # Kumanda yüzeyleri: menteşe kollarının gerisinde uzun kir çizgileri; dümende dış kaburgaların gerisi
    for x0_ in (2.455, 3.28, 3.885):
        m_ = kan2 * np.clip(1 - np.abs(Af - x0_) / 0.022, 0, 1) * (zf < -1.9) * np.clip(1 - (-1.9 - zf) / 0.46, 0, 1) ** 0.5
        K *= 1 - (1 - np.array([0.50, 0.47, 0.43], np.float32)) * (m_ * (0.4 + 0.8 * n_in))[:, None]
    for x0_ in (0.49, 1.005, 1.48):
        m_ = yat2 * np.clip(1 - np.abs(Af - x0_) / 0.02, 0, 1) * (zf < -5.63) * np.clip(1 - (-5.63 - zf) / 0.40, 0, 1) ** 0.5
        K *= 1 - (1 - np.array([0.50, 0.47, 0.43], np.float32)) * (m_ * (0.4 + 0.8 * n_in))[:, None]
    rh_ = -5.165 - (yf - 1.33) * 0.3834
    for y0_ in (2.62, 2.46, 2.29, 2.12, 1.945, 1.78, 1.62, 1.44, 1.28):
        m_ = rud_ * np.clip(1 - np.abs(yf - y0_ + 0.012) / 0.03, 0, 1) * np.clip(1 - (rh_ - zf) / 0.6, 0, 1) * (zf < rh_)
        K *= 1 - (1 - np.array([0.72, 0.68, 0.61], np.float32)) * (m_ * (0.35 + 0.8 * n_in))[:, None]
    # Kapaklar (takım) ve kaportalar: altta kahverengi toz
    m_ = kap2 * yum_((-1.12 - yf) / 0.3) * np.clip((n_or - 0.36) / 0.3, 0, 1)
    K *= 1 - (1 - np.array([0.78, 0.70, 0.60], np.float32)) * m_[:, None]
    m_ = kab2 * np.clip((n_or + 0.4 * (wn - 0.5) - 0.42) / 0.26, 0, 1)
    K *= 1 - (1 - np.array([0.80, 0.75, 0.68], np.float32)) * m_[:, None]
    # Kuyrukta is: borunun çevresi ve yanakların altı
    m_ = gov2 * np.clip((-5.05 - zf) / 0.7, 0, 1) * np.clip((0.35 - yf) / 0.5, 0.15, 1) * (0.45 + 0.9 * (n_or - 0.2))
    K *= 1 - (1 - np.array([0.76, 0.71, 0.65], np.float32)) * np.clip(m_, 0, 1)[:, None]
    # Soluk lekeler: boyanın yamalı matlaşması
    lk_ = gor(x2 * 7.5 + 3, y2 * 7.5, z2 * 6 + 8, 4)
    K *= (1 + 0.06 * np.clip((lk_ - 0.56) / 0.12, 0, 1) - 0.065 * np.clip((0.42 - lk_) / 0.12, 0, 1))[:, None]
    # Hücum kenarında böcek ve toz; ince kir her yerde
    K *= (1 - 0.10 * np.clip((nzf - 0.45) / 0.4, 0, 1) * (kw + fin_) * n_in)[:, None]
    K *= (1 - 0.09 * np.clip((n_in - 0.6) / 0.2, 0, 1) - 0.045 * np.clip((n_or - 0.55) / 0.2, 0, 1))[:, None]
    col = np.clip(K, 0.002, 1).reshape(TEX, TEX, 3)
    SK_KIR = np.clip(ho * 0.5 + iz1 * yn * 0.5 + kr * 0.5 + dk * 0.5 + ph_ * 0.2, 0, 1)
    SK_DOK, SK_MET, SK_SIY, SK_H, SK_N, SK_P = np.maximum(np.maximum(mavi, acik), koyu), metal2, siyah2, h_, n_or, f_(P2)
    del Y2, K, mt_, si_, kr_, mv_, ma_, kk_

if ADIM == 'parlaklik':
    # Parlak donanma boyası, yer yer matlaşmış; siyah mat, metal parlak, kir ve astar mat
    sp_ = 0.42 + 0.24 * (fbm(x2 * 2.3 + 11, y2 * 2.3, z2 * 2.3, 3).reshape(-1) - 0.5) + 0.10 * (SK_H - 0.5)
    sp_ = sp_ * (1 - 0.45 * SK_KIR) * (1 - 0.9 * SK_DOK)
    sp_ = sp_ * (1 - SK_MET) + (0.56 + 0.3 * (SK_N - 0.5)) * SK_MET
    sp_ = sp_ * (1 - SK_SIY) + (0.035 + 0.05 * (SK_N - 0.5)) * SK_SIY
    sp_ = sp_ * (1 - YAZM) + 0.10 * YAZM
    sp_ = sp_ * (1 - 0.35 * np.clip(SK_P * 1.5, 0, 1))
    spec = np.clip(sp_, 0.01, 0.95).reshape(TEX, TEX).astype(np.float32)
    PAINT2 = SK_MET.reshape(TEX, TEX).astype(np.float32)

if ADIM == 'ao':
    # Kapalı slatın gölgesi sabit burundan silinir; mat siyahta ve yazıda gök yansıması kısılır (kırmızıya ve siyaha mor kaymasın)
    aov = np.maximum(aov, 0.94 * SK_SABIT.reshape(aov.shape))
    aov = aov * (1 - 0.65 * SK_SIY.reshape(aov.shape)) * (1 - 0.35 * YAZM.reshape(aov.shape))
