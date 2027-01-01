# Boyalı jetlerin ortak adımları (2027-01-01; İngiliz jetleri). metal_ortak.py'den sonra, ADIM 'son' içinde çağrılır: uçağın dosyası önce çıplak metalin
# adımlarını çalıştırır (levha tonları, izlerin gürültüleri oradan gelir), sonra buradakilerle üstünü boyar. MO['boya_parlak']: boyanın parlaklığı (yoksa 0,38).
if ADIM == 'son':
    def egri(pts, n=3):
        # Okunan noktalardan geçen yumuşak eğri (Catmull-Rom)
        p_ = np.array([pts[0]] + list(pts) + [pts[-1]], float)
        out = []
        for a_, b_, c_3, d_ in zip(p_[:-3], p_[1:-2], p_[2:-1], p_[3:]):
            for t_ in np.arange(n) / n:
                out.append(tuple(0.5 * (2 * b_ + (c_3 - a_) * t_ + (2 * a_ - 5 * b_ + 4 * c_3 - d_) * t_ ** 2 + (3 * b_ - a_ - 3 * c_3 + d_) * t_ ** 3)))
        return out + [tuple(pts[-1])]

    def uzak_(a_, polis, en=0.3):
        # Çokgenlere işaretli uzaklık (içi eksi), en yakını; en metrede kesilir
        sd_ = np.full(len(X), en, np.float32)
        for p_ in polis:
            j, s_, _, _ = a_.cokgen(list(p_), en)
            i = a_.i[j]
            sd_[i] = np.minimum(sd_[i], s_)
        return np.maximum(sd_, -en)

    def uzak2_(a_, art, eksi, en=0.3):
        # Delikli alan: dış çokgenlerin içi, deliklerin dışı
        return np.maximum(uzak_(a_, art, en), -uzak_(a_, eksi, en)) if eksi else uzak_(a_, art, en)

    def boya_hazir():
        # Boyanın solması: sol3 güneşte öbek öbek, ak3 uçuş yönünde ince izler, ko3 çerçeve çerçeve dik kuşaklar; pur_ püskürtmenin kenarı
        global sol3, ak3, ko3, pur_
        sol3 = 0.55 * b1 + 0.45 * (n_bu - 0.5) + 0.30 * (n_or - 0.5)
        ak3 = np.where(kan | yat, fbm(A * 13 + 3 * YAN, Y * 3, Z * 0.8 + 0.5 * A, 3), fbm(Z * 1.1 + 3, X * 9 + 5 * YAN, Y * 9, 3)).astype(np.float32) - 0.5
        ko3 = (g_((0.7, 0.7, 5.5), 83, 3) - 0.5) * (dis | dik | sirt)
        pur_ = 0.010 * (n_in - 0.5) + 0.006 * (n_to - 0.5)

    def kat(m, renk, sol=0.24, ak=0.12, ko=0.22):
        # Örtme boya: renk (tek ya da piksel başına) solar; altındaki metali örter
        m = np.clip(m, 0, 1).astype(np.float32)
        r_ = renk if np.ndim(renk) == 2 else renk[None]
        boya(m, r_ * (1 + sol * sol3 + ak * ak3 + ko * ko3 + 0.05 * (n_in - 0.5))[:, None])
        BOY[...] = np.maximum(BOY * (1 - m), m)

    def levha_tonu(guc=1.5):
        # Kapaklar ayrı günlerde boyanmış: her biri bir parça açık ya da koyu
        for yz_, sk_, ton_, _ in KAP:
            for ad_ in yuz_(yz_) if ton_ else ():
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + ton_ * guc * orta(sd))[:, None]

    def boya_asin(guc=1.0, renk=0xB9B8B2, astar=0x8A8C74, haric=None, kenar=1.0):
        # Levha kenarında ve vida başında boya kalkar: önce astar, ortasında metal; hücum kenarlarında daha çok
        on_ = np.zeros(len(X), np.float32)
        on_ = np.maximum(on_, np.where(kan, np.clip(1 - (lez - Z) / 0.05, 0, 1), 0))
        on_ = np.maximum(on_, np.where(yat, np.clip(1 - (ltz - Z) / 0.035, 0, 1), 0))
        ks_ = np.clip(kenar * (0.8 * np.clip(ken * 1.3, 0, 1) + 0.9 * np.clip(pr * 1.5, 0, 1) * (n_bu > 0.52)) + 1.1 * on_, 0, 1.3)
        g1_, g2_ = g_((46, 46, 46), 57, 3), g_((9, 9, 7), 31, 3)
        w_ = np.clip((ks_ * 0.42 + 0.55 * g1_ + 0.42 * g2_ - 0.80) / 0.05, 0, 1) * (ks_ > 0.05) * guc * (1 - 0.9 * ARMA)
        ic_ = np.clip((ks_ * 0.42 + 0.55 * g1_ + 0.42 * g2_ - 0.845) / 0.04, 0, 1) * (ks_ > 0.05) * guc * (1 - 0.9 * ARMA)
        if haric is not None:
            w_, ic_ = w_ * ~haric, ic_ * ~haric
        boya(np.clip(w_, 0, 0.8).astype(np.float32), lin(astar)[None] * (1 + 0.2 * (n_in - 0.5))[:, None])
        boya(np.clip(ic_, 0, 0.95).astype(np.float32), lin(renk)[None] * (1 + 0.25 * (n_in - 0.5))[:, None])
        BOY[...] = BOY * (1 - 0.85 * np.clip(ic_, 0, 1))

    def cizik_boya(guc=0.5):
        # Dikişlerin arkasında uçuş yönünde solan açık izler ve genel tozlanma: boya düz renk kalmasın
        t_ = np.clip((fbm(X * 1.7 + 3, Y * 1.7, Z * 0.9 + 8, 4).astype(np.float32) - 0.47) / 0.22, 0, 1)
        K[...] = K * (1 + guc * 0.10 * t_)[:, None]

    def damla(yuz, z0, z1, y0, boy, guc, renk=0x3B352C, sik=11.0):
        # Yatay dikişin altından inen ince koyu akıntılar (gümüş altta belirgin)
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), y0 - boy, y0 + 0.004)
            i = a_.i[j]
            q_ = (y0 - a_.v[j]) / boy
            h_ = fbm(a_.u[j] * sik, a_.u[j] * 0 + 3 + YAN[i], a_.u[j] * 0 + 7, 2).astype(np.float32)
            n_ = fbm(a_.u[j] * sik * 7, a_.v[j] * 1.5, a_.u[j] * 0 + 9, 2).astype(np.float32)
            bas_i(i, np.clip(guc * np.clip((n_ - 0.55) / 0.10, 0, 1) * np.clip(1 - q_ / np.clip(0.15 + 1.5 * (h_ - 0.3), 0.08, 1), 0, 1) ** 0.7, 0, 0.75), lin(renk)[None])

    def yazili(liste, renk, mix=0.94):
        # Kısa yazılar: (yüz, maske, z, yükseklik ekseni, en, boy, eğim)
        for ad_, png_, z_, v_, w_, h_, eg_ in liste:
            yazi_(ad_, png_, z_, v_, h_, renk, mix, w_, eg_, 0.12)

    def blok(yuz, z0, z1, y0, sat, h, renk, tohum=0, mix=0.8, ara=1.45):
        # Okunmayacak kadar küçük talimat: sat satır, yukarıdan aşağı
        for n_ in range(sat):
            kis_ = 0.5 * abs(z0 - z1) * (0.0, 0.16, 0.08, 0.22)[(n_ + tohum) % 4]
            satir(yuz, max(z0, z1) - kis_, min(z0, z1) + kis_, y0 - n_ * h * ara, h, renk, tohum + 7 * n_, mix)
