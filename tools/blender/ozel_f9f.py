# F9F-2 Panther'ın kendi bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis, boya, son, parlaklik, golge);
# değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda ve dikey kuyrukta y, sırtta ve karında x, kanatta ve
# yatay kuyrukta |x|. z burun, +x sol kanat. Çerçeve, perçin sırası, kapak ve yazı yerleri görsellerden ve fotoğraflardan ölçüldü.
# Boya: donanmanın parlak deniz mavisi (1955'e dek): güneşte solmuş, levha levha ayrı tonda. Kanat, kuyruk ve hava ağzı kenarları çıplak metal,
# tankların burnu beyaz, kanat kökünde koyu yürüme şeridi. Yazı yalnız MARINES ve uçağın tipi: filo adı, kuyruk kodu ve numara yok.
if ADIM == 'uv':
    # Akıllı izdüşüm, iki yön arasında kalan tek tek üçgenleri kendi adalarına koyuyor (kanat kökünün üstünde ince şeritler): 1–3 piksel
    # genişlikte kaldıkları için komşu adaların boyası ve gölgesi sızıyordu. Bunlar, kenarını paylaştıkları büyük adaya açılarak eklenir.
    bpy.ops.object.mode_set(mode='OBJECT')
    ek_ = 0
    for o_ in objs:
        me_ = o_.data
        nf_ = len(me_.polygons)
        if nf_ < 60:
            continue
        T_, U_ = np.zeros(nf_ * 3, np.int32), np.zeros(nf_ * 6, np.float32)
        C_ = np.zeros(len(me_.vertices) * 3, np.float32)
        me_.loops.foreach_get('vertex_index', T_)
        me_.uv_layers.active.data.foreach_get('uv', U_)
        me_.vertices.foreach_get('co', C_)
        T_, U_, C_ = T_.reshape(-1, 3), U_.reshape(-1, 3, 2), C_.reshape(-1, 3)
        P3 = C_[T_]
        N3 = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
        A3 = np.linalg.norm(N3, axis=1)
        N3, A3 = N3 / np.maximum(A3, 1e-12)[:, None], A3 / 2
        ken_, kos_ = {}, {}
        for f_ in range(nf_):
            for q_ in range(3):
                a_, b_ = int(T_[f_, q_]), int(T_[f_, (q_ + 1) % 3])
                ken_.setdefault((min(a_, b_), max(a_, b_)), []).append(f_)
                kos_.setdefault(a_, []).append(f_)

        def uv_(f_, v_):
            return U_[f_, int(np.flatnonzero(T_[f_] == v_)[0])]

        if o_.name == 'solid':
            # Dikey kuyruğun sol yüzü: akıllı izdüşüm onu üç adaya bölüyor, dikiş 'F9F-2' yazısının altından geçiyordu. Yandan düz izdüşümle tek ada
            M3 = P3.mean(1)
            ilk_ = int(np.argmin(np.hypot(M3[:, 1] - 4.7, M3[:, 2] - 1.0) + 9 * ((N3[:, 0] < 0.9) | (M3[:, 0] < 0))))
            sol_, sira_ = {ilk_}, [ilk_]
            while sira_:
                f_ = sira_.pop()
                for q_ in range(3):
                    a_, b_ = int(T_[f_, q_]), int(T_[f_, (q_ + 1) % 3])
                    for g_ in ken_[(min(a_, b_), max(a_, b_))]:
                        if g_ not in sol_ and N3[g_, 0] > 0.6:
                            sol_.add(g_)
                            sira_.append(g_)
            sol_ = np.array(sorted(sol_))
            e1_, e2_ = U_[:, 1] - U_[:, 0], U_[:, 2] - U_[:, 0]
            olc_ = math.sqrt(np.abs(e1_[:, 0] * e2_[:, 1] - e1_[:, 1] * e2_[:, 0]).sum() / 2 / A3.sum())
            U_[sol_] = P3[sol_][:, :, 1:] * olc_ + 2
            print('DIKEY KUYRUK SOL', len(sol_), round(float(A3[sol_].sum()), 3))
        ata_ = list(range(nf_))

        def bul_(f_):
            while ata_[f_] != f_:
                ata_[f_] = ata_[ata_[f_]]
                f_ = ata_[f_]
            return f_

        for (a_, b_), fs_ in ken_.items():
            for g_ in fs_[1:]:
                if np.abs(uv_(fs_[0], a_) - uv_(g_, a_)).max() < 1e-6 and np.abs(uv_(fs_[0], b_) - uv_(g_, b_)).max() < 1e-6:
                    ata_[bul_(g_)] = bul_(fs_[0])
        ada_ = np.array([bul_(f_) for f_ in range(nf_)])
        for tur_ in range(4):
            say_, alan_ = np.bincount(ada_, minlength=nf_), np.bincount(ada_, A3, minlength=nf_)
            yeni_ = 0
            for f_ in np.flatnonzero((say_[ada_] <= 3) & (alan_[ada_] < 0.012)):
                en_ = None
                for q_ in range(3):
                    a_, b_, c_ = (int(T_[f_, (q_ + d_) % 3]) for d_ in range(3))
                    for g_ in ken_[(min(a_, b_), max(a_, b_))]:
                        L_ = ada_[g_]
                        if L_ == ada_[f_] or say_[L_] < 12 or alan_[L_] < 0.03 or N3[g_] @ N3[f_] < 0.8:
                            continue
                        boy_ = float(np.linalg.norm(C_[a_] - C_[b_]))
                        if en_ is None or boy_ > en_[0]:
                            en_ = (boy_, a_, b_, c_, g_, L_)
                if en_ is None:
                    continue
                boy_, a_, b_, c_, g_, L_ = en_
                ua_, ub_ = uv_(g_, a_).copy(), uv_(g_, b_).copy()
                e3_ = (C_[b_] - C_[a_]) / boy_
                t_ = float((C_[c_] - C_[a_]) @ e3_)
                h_ = float(np.linalg.norm(C_[c_] - C_[a_] - t_ * e3_))
                eu_ = (ub_ - ua_) / boy_
                dik_ = np.array([-eu_[1], eu_[0]])
                o3_ = next(int(v_) for v_ in T_[g_] if v_ not in (a_, b_))
                if (uv_(g_, o3_) - ua_) @ dik_ > 0:
                    dik_ = -dik_
                uc_ = ua_ + t_ * eu_ + h_ * dik_
                # Köşe büyük adada zaten varsa (delik) onun yeri
                ad_ = [uv_(k_, c_) for k_ in kos_[c_] if ada_[k_] == L_]
                if ad_:
                    y_ = min(ad_, key=lambda p_: float(np.hypot(*(p_ - uc_))))
                    if np.hypot(*(y_ - uc_)) < 0.4 * max(np.hypot(*(uc_ - ua_)), np.hypot(*(uc_ - ub_))):
                        uc_ = y_.copy()
                # Adanın başka üçgeninin üstüne binmesin
                w_ = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [4, 4, 1], [4, 1, 4], [1, 4, 4]], np.float32)
                s_ = (w_ / w_.sum(1, keepdims=True)) @ np.array([ua_, ub_, uc_])
                k_ = np.flatnonzero((ada_ == L_) & (U_[:, :, 0].min(1) < s_[:, 0].max()) & (U_[:, :, 0].max(1) > s_[:, 0].min()) & (U_[:, :, 1].min(1) < s_[:, 1].max()) & (U_[:, :, 1].max(1) > s_[:, 1].min()))
                bin_ = False
                if len(k_):
                    p0_, d1_, d2_ = U_[k_, 0], U_[k_, 1] - U_[k_, 0], U_[k_, 2] - U_[k_, 0]
                    det_ = d1_[:, 0] * d2_[:, 1] - d1_[:, 1] * d2_[:, 0]
                    det_ = np.where(np.abs(det_) < 1e-14, 1e-14, det_)
                    for p_ in s_:
                        r_ = p_ - p0_
                        l1_, l2_ = (r_[:, 0] * d2_[:, 1] - r_[:, 1] * d2_[:, 0]) / det_, (d1_[:, 0] * r_[:, 1] - d1_[:, 1] * r_[:, 0]) / det_
                        if ((l1_ > 0.02) & (l2_ > 0.02) & (l1_ + l2_ < 0.98)).any():
                            bin_ = True
                            break
                if bin_:
                    continue
                for v_, u_ in ((a_, ua_), (b_, ub_), (c_, uc_)):
                    U_[f_, int(np.flatnonzero(T_[f_] == v_)[0])] = u_
                ada_[f_] = L_
                yeni_ += 1
            ek_ += yeni_
            if not yeni_:
                break
        me_.uv_layers.active.data.foreach_set('uv', U_.ravel())
        me_.update()
    print('ADAYA EKLENEN', ek_)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')

if ADIM == 'bolge':
    # Adaların gerçek sınırı: pişirmenin taşma payı komşu yüzün konumlarını taşır, konumdan boyanınca eğik ada kenarı basamaklanıyordu
    kap_ = img('kaplama', RES, (0, 0, 0, 0))
    for o_ in objs:
        nt_ = o_.data.materials[0].node_tree
        tn_ = nt_.nodes.new('ShaderNodeTexImage')
        tn_.image = kap_
        nt_.nodes.active = tn_
    bpy.ops.object.bake(type='EMIT', margin=0)
    cover[...] = np.array(kap_.pixels[:], np.float32).reshape(RES, RES, 4)[..., 3] > 0.5
    bpy.data.images.remove(kap_)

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
            q = np.sqrt(a * a + d * d) / (r * RW)
            self.h[j] = np.minimum(self.h[j], -0.00016 * RG * k * np.clip(1 - q, 0, 1))
            self.p[j] = np.maximum(self.p[j], kir * np.clip(1.35 - q, 0, 1))

        def cizgi(self, pts, k=1.0, gen=1.0, per=0, offs=(-0.017, 0.017), vida=0, voff=(-0.02,), kir=1.0, cek=1.0):
            for a, b in zip(pts[:-1], pts[1:]):
                j, d, al, m = self.dogru(a, b)
                if k:
                    self.oluk(j, seam(d, 0.0022 * gen) * m, k)
                for o in (offs if per else ()):
                    self.nokta(j, np.mod(al, per) - per / 2, np.where(m, d - o, 9), 0.0026, kir=kir)
                for o in (voff if vida else ()):
                    self.nokta(j, np.mod(al, vida) - vida / 2, np.where(m, d - o, 9), 0.0042, 1.5, kir)
                if cek and (per or vida):
                    # Perçin sırası sacı içeri çeker: iki yanında sığ çukur (gergin kaplamanın yastık görünüşü)
                    self.g[j] = np.minimum(self.g[j], -0.00028 * cek * np.exp(-(d / 0.017) ** 2) * m)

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

        def kapak(self, sk, k=1.0, gen=1.0, vida=0.0, ic=0.016, r=0.0036):
            j, sd, al, yb = self.sekil(sk)
            if k:
                self.oluk(j, seam(sd, 0.0022 * gen), k)
            if vida:
                n = np.maximum(np.rint(2 * yb / vida), 1)
                p = 2 * yb / n
                self.nokta(j, np.mod(al + yb, p) - p / 2, sd + ic, r, 1.4)

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği): kanat kökün ve gövdenin dış yüzünden konum ve normalle ayrılır."""
        A = np.abs(X)
        m = dict(tank=(P_ == 5) & (A > 5.16), slat=(P_ == 5) & (A > 1.5) & (A < 5.17) & (Z > 0.1), fren=(P_ == 5) & (A < 0.83) & (Z > 1.12) & (Z < 1.78) & (Y < -0.35))
        m['yat'] = (P_ == 3) | (P_ == 1) & (np.abs(Y - 1.43) < 0.12) & (Z < -4.4) & (A > 0.09) & (np.abs(NX) < 0.8)
        m['dik'] = ((P_ == 4) | (P_ == 1) & (Z < -3.6) & (A < 0.17) & (Y > 0.6)) & ~m['yat']
        # Kök: üst yüz gövdenin yanından (|x| ~0,7), alt yüz karnın yanından; plaka (hava ağzının iç duvarı) gövdede kalır
        kok = (P_ == 1) & (Z < 0.74) & (Z > -3.2) & (((A > 0.795) & ((np.abs(NX) < 0.8) | (A > 1))) | ((A > 0.64) & (NY > 0.62) & (Y < 0.32)) | ((A > 0.56) & (NY < -0.55) & (Y > -0.7) & (Y < -0.3) & (Z > -2.6))
                                                         | ((Z > 0.42) & (A > 0.38) & (Y < -0.38) & (Y > -0.7) & ((NY > 0.1) | (NZ_ > 0.45))))  # son koşul: alt dudağın içi ve ön yuvarlağı
        m['kok'] = kok & (A < 1.535)
        m['kan'] = m['kok'] | m['slat'] | (P_ == 2) | (P_ == 6) | (P_ == 1) & (A >= 1.52) & (A < 5.3) & (Z > -2.2) & (Z < 1)
        m['gov'] = (P_ == 1) & ~m['kan'] & ~m['yat'] & ~m['dik']
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR yanlar (gövde ve dikey kuyruk), GL/GR gövdenin bütün çevresi (çerçeveler), T sırt, B karın, WU/WL kanat, SU/SL yatay kuyruk,
        KL/KR tankların bütün çevresi, KD/KI tankların dış ve iç yanı, KU tankların üstü, ML/MR ana takım, NL/NR burun takımı kapağının dış yüzü."""
        A = np.abs(X)
        cev = np.arctan2(Y - np.interp(Z, HZ[:, 0], (HZ[:, 2] + HZ[:, 3]) / 2), A)
        cev = cev * np.interp(Z, HZ[:, 0], np.maximum((HZ[:, 1] + (HZ[:, 2] - HZ[:, 3]) / 2) / 2, 0.15))
        yan = m['gov'] | m['dik']
        tr = np.arctan2(Y - 0.16, A - 5.48) * 0.28
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(yan & t & (np.abs(NX) > 0.22), Z, Y, NX, np.where(m['dik'], Y, cev))
            out['G' + ad] = Yuz(m['gov'] & t, Z, Y, None, cev)
            out['K' + ad] = Yuz(m['tank'] & t, Z, tr)
            kp = (P_ == 5) & t & (NX * X > 0.7 * A)
            out['M' + ad] = Yuz(kp & (A > 1.5) & (A < 1.6) & (Y < -0.26) & (Z < -0.1) & (Z > -0.7), Z, Y, NX)
            out['N' + ad] = Yuz(kp & (A > 0.25) & (A < 0.42) & (Y < -0.6) & (Z > 1.8) & (Z < 3.1), Z, Y, NX)
        out['KD'], out['KI'] = Yuz(m['tank'] & (NX * X > 0.25 * A), Z, Y, NX), Yuz(m['tank'] & (NX * X < -0.25 * A), Z, Y, NX)
        out['KU'] = Yuz(m['tank'] & (NY > 0.2), Z, A, NY)
        out['T'], out['B'] = Yuz(m['gov'] & (NY > 0.2), Z, X, NY), Yuz(m['gov'] & (NY < -0.25), Z, X, NY)
        out['WU'], out['WL'] = Yuz(m['kan'] & (NY > 0.05), Z, A, NY), Yuz(m['kan'] & (NY < -0.05), Z, A, NY)
        out['SU'], out['SL'] = Yuz(m['yat'] & (NY > 0.05), Z, A, NY), Yuz(m['yat'] & (NY < -0.05), Z, A, NY)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'K': ('KL', 'KR'), 'W': ('WU', 'WL'), 'S': ('SU', 'SL'), 'M': ('ML', 'MR'), 'N': ('NL', 'NR')}.get(ad, (ad,))

    # ---------------------------------------------------------------- yerler
    CIZ, KAP = [], []

    def c_(yuz, pts, **k):
        CIZ.append((yuz, pts, k))

    def dik_(yuz, zs, a, b, p=0.036, **k):
        # Yalnız perçin: dik sıralar (çerçeveler)
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **k)

    def yat_(yuz, vs, a, b, p=0.04, **k):
        # Yalnız perçin: boyuna sıralar (kirişler)
        for v_ in vs:
            c_(yuz, [(a, v_), (b, v_)], k=0, per=p, offs=(0.0,), **k)

    def kap(yuz, sk, ton=0.0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı
        KAP.append((yuz, sk, ton, k))

    # Gövde çerçeveleri: burun kaplamasının ağzı, kokpitin önü ve arkası, kanat kirişleri, motor bölmesi; arka uç kavisli
    CERC = [4.47, 3.04, 1.2, 0.0, -1.02, -2.05, -3.35]
    for z_, a_, b_ in ((4.47, 0.5, -0.56), (3.04, 0.7, -0.78), (1.2, 0.77, -0.86), (0.0, 0.92, -0.86), (-1.02, 0.86, -0.83), (-2.05, 0.92, -0.77), (-3.35, 1.18, -0.68)):
        c_('G', [(z_, a_), (z_, b_)], gen=1.1, per=0.034, offs=(-0.018, 0.018))
    ARKA = [(-4.43, 0.56), (-4.46, 0.3), (-4.42, 0.0), (-4.36, -0.37), (-4.5, -0.53), (-4.5, -0.6)]
    c_('G', ARKA, gen=1.3, per=0.036, offs=(0.02,))
    # Aralarda perçin sıraları
    dik_('G', (4.7,), 0.46, -0.52, 0.03)
    dik_('G', (4.15, 3.86, 3.6, 3.3), 0.66, -0.74)
    dik_('G', (2.77, 2.5, 2.22, 1.95), 0.6, -0.8)
    dik_('G', (0.8, 0.5, 0.14, -0.2, -0.6, -1.15, -1.36), 0.78, 0.18)
    dik_('G', (-1.72,), 0.56, 0.18)  # üstünde ek hava kapağı
    dik_('G', (-2.32, -2.62, -3.0), 0.8, -0.74)
    dik_('G', (-3.64, -3.84, -4.15), 1.2, -0.66)
    # Boyuna dikişler: üst kiriş (kuyruk kirişine dek), kokpitin altı, arka gövdenin altı
    UST_K = [(4.47, 0.29), (3.04, 0.465), (2.4, 0.52), (1.9, 0.55), (1.2, 0.585), (0.6, 0.6), (-0.7, 0.6), (-1.0, 0.59), (-2.0, 0.585), (-3.4, 0.585), (-4.43, 0.575)]
    c_('Y', UST_K, per=0.04, offs=(-0.017,))
    for p_ in (UST_K[:8] + [(-1.585, 0.587)], [(-2.04, 0.585)] + UST_K[9:]):  # üst sıra ek hava kapağının önünde ve arkasında
        c_('Y', p_, k=0, per=0.04, offs=(0.017,))
    c_('Y', [(-4.45, 0.575), (-5.0, 0.56), (-5.5, 0.56)], per=0.04, offs=(0.018,))
    ALT_K = [(4.47, -0.08), (3.04, -0.055), (2.4, -0.06), (2.05, -0.1), (1.74, -0.13), (1.74, -0.62)]
    c_('Y', ALT_K, per=0.04, offs=(-0.017,))
    c_('Y', [(-2.05, 0.075), (-4.42, 0.075)], per=0.036)
    # Boyuna perçin sıraları: burunda gövdeyle daralır
    for f_ in (0.62, 0.3, -0.42, -0.62, -0.8):
        c_('Y', [(z_, (-0.03 + f_ * h0_) if f_ < 0 else (0.0 + f_ * h1_)) for z_, h1_, h0_ in ((5.02, 0.18, 0.3), (4.47, 0.38, 0.44), (3.8, 0.51, 0.55), (3.04, 0.63, 0.67))],
           k=0, per=0.04, offs=(0.0,), kir=0.8)
    yat_('Y', (0.345, 0.375, 0.2, -0.18, -0.3, -0.42, -0.54), 3.02, 1.76, kir=0.8)
    yat_('Y', (0.475, 0.345, 0.375), 1.18, -2.04)
    yat_('Y', (0.475, 0.345, 0.375, 0.2, -0.06, -0.17, -0.3, -0.42, -0.52), -2.07, -4.4)
    # Kokpit eşiği, kanopinin arkasından sırtın üstüne kıvrılan dikiş, sırt sıraları
    c_('Y', [(2.1, 0.655), (1.65, 0.707), (1.2, 0.757), (0.8, 0.8)], k=0, per=0.036, offs=(-0.012, 0.012), kir=0.8)
    c_('G', [(1.0, 0.8), (0.7, 0.818), (0.45, 0.835), (0.3, 0.87), (0.2, 0.92)], per=0.036, offs=(0.018,))
    for s_ in (1, -1):
        for x_ in (0.17, 0.25, 0.36):
            c_('T', [(0.2, x_ * s_), (-1.0, x_ * s_)], k=0, per=0.04, offs=(0.0,))
        c_('T', [(0.3, 0.085 * s_), (-1.6, 0.08 * s_)], k=0.8, per=0.045, offs=(0.018 * s_,))
        for x_ in (0.12, 0.26, 0.4):
            c_('T', [(4.45, x_ * 0.8 * s_), (3.06, x_ * s_)], k=0, per=0.04, offs=(0.0,), kir=0.8)
    c_('T', [(4.45, 0.0), (3.06, 0.0)], k=0.7, per=0.04, offs=(-0.015, 0.015), kir=0.8)
    # Karın: ortada omurga, iki yanında kirişler; kanat altındaki çerçeveler
    c_('B', [(1.72, 0.0), (-3.85, 0.0)], per=0.04)
    for s_ in (1, -1):
        c_('B', [(1.1, 0.26 * s_), (-3.3, 0.22 * s_)], per=0.04, offs=(-0.017, 0.017))
        c_('B', [(1.1, 0.47 * s_), (-2.05, 0.45 * s_)], k=0, per=0.04, offs=(0.0,))
        c_('B', [(4.45, 0.2 * s_), (3.06, 0.33 * s_)], k=0.8, per=0.04, offs=(0.016 * s_,))
    for z_ in (0.8, 0.5, 0.14, -0.2, -0.6, -1.36, -1.72):
        c_('B', [(z_, -0.56), (z_, 0.56)], k=0, per=0.036, offs=(0.0,))
    # Kapaklar. Sol: kokpite çıkılan basamaklar ve büyük eğik kapak; sağ: silah bölmesinin arkasındaki küçük kapak
    kap('YL', ('c', [(1.6, 0.385), (1.655, 0.02), (1.635, -0.03), (1.27, -0.03), (1.25, -0.01), (1.25, 0.365), (1.27, 0.385)]), 0.03, vida=0.05)
    c_('YL', [(1.45, 0.69), (1.6, 0.385)], per=0.036, offs=(0.016,))
    kap('YL', ('k', 1.395, 1.505, 0.142, 0.242, 0.012), -0.04, gen=1.6, k=1.5)
    kap('YL', ('k', 1.4, 1.5, 0.065, 0.095, 0.006), -0.03, gen=1.2)
    kap('YL', ('k', 1.79, 1.89, 0.385, 0.455, 0.014), -0.04, gen=1.6, k=1.5)
    c_('YR', [(1.49, 0.565), (1.55, 0.375), (1.575, 0.22)], per=0.036, offs=(-0.016,))
    c_('YR', [(1.55, 0.375), (1.22, 0.375)], per=0.036, offs=(-0.016,))
    kap('Y', ('c', [(1.42, 0.535), (1.34, 0.535), (1.355, 0.46)]), -0.1, gen=1.4, k=1.4)
    kap('Y', ('k', 0.2, 0.37, 0.63, 0.72, 0.01), 0.05, vida=0.045)
    kap('Y', ('k', -0.36, -0.18, 0.63, 0.72, 0.01), 0.05, vida=0.045)
    kap('YL', ('d', 0.47, 0.655, 0.035), 0.04)
    kap('YL', ('d', -0.08, 0.66, 0.025), 0.04)
    kap('Y', ('k', -1.57, -1.06, 0.62, 0.79, 0.008), 0.03, vida=0.06)
    # Ek hava kapağı: levhanın çevresinde derin oluk, önde ve arkada menteşe ve kilit perçinleri
    kap('Y', ('c', [(-1.605, 0.607), (-1.605, 0.785), (-2.02, 0.805), (-2.02, 0.607)]), 0.05, k=0)
    for p_ in ([(-1.602, 0.604), (-1.602, 0.786)], [(-2.023, 0.604), (-2.023, 0.806)], [(-1.602, 0.604), (-2.023, 0.604)]):
        c_('Y', p_, k=1.5, gen=1.4)
    for s_ in (1, -1):
        c_('T', [(-1.602, 0.1115 * s_), (-2.023, 0.1115 * s_)], k=1.5, gen=1.4)
    for z_, y_ in ((-1.624, 0.778), (-2.001, 0.797)):
        c_('Y', [(z_, 0.622), (z_, y_)], k=0, per=0.03, offs=(0.0,), cek=0.5)
    kap('Y', ('k', -2.55, -2.34, 0.77, 0.86, 0.008), 0.04)
    kap('Y', ('k', -2.53, -2.34, 0.412, 0.462, 0.006), 0.02, gen=1.4, k=1.3)
    kap('Y', ('k', -3.27, -3.07, 0.83, 0.95, 0.055), 0.05, vida=0.034)
    kap('Y', ('d', 3.24, 0.21, 0.047), 0.04, vida=0.05)
    kap('Y', ('k', 3.335, 3.42, -0.48, -0.13, 0.035), -0.05, gen=1.8, k=1.6)
    kap('Y', ('k', 4.0, 4.1, -0.245, -0.175, 0.01), 0.03)
    kap('YL', ('d', -1.8, 0.155, 0.02), 0.0)
    kap('T', ('d', 3.47, 0.0, 0.04), 0.03)
    for s_ in (1, -1):
        kap('T', ('k', 0.12, 0.28, min(0.3 * s_, 0.42 * s_), max(0.3 * s_, 0.42 * s_), 0.01), 0.03, vida=0.045)
        kap('T', ('k', -0.45, -0.25, min(0.28 * s_, 0.42 * s_), max(0.28 * s_, 0.42 * s_), 0.01), 0.03, vida=0.045)
        kap('B', ('k', 0.1, 0.45, min(0.05 * s_, 0.22 * s_), max(0.05 * s_, 0.22 * s_), 0.015), 0.03, vida=0.05)
        kap('B', ('k', -0.95, -0.5, min(0.05 * s_, 0.22 * s_), max(0.05 * s_, 0.22 * s_), 0.015), 0.03, vida=0.05)
        kap('B', ('k', -2.9, -2.45, min(0.03 * s_, 0.19 * s_), max(0.03 * s_, 0.19 * s_), 0.015), 0.03, vida=0.05)
    # Dikey kuyruk: sırtın kenarı boyunca sıra, hücum kenarının gerisi, yatay dikişler, dümen fletneri
    c_('Y', [(-2.2, 0.835), (-2.6, 0.905), (-2.8, 0.95), (-3.05, 1.022), (-3.22, 1.09), (-3.39, 1.172), (-3.58, 1.29)], k=0, per=0.04, offs=(0.0,))
    c_('Y', [(-3.72, 1.335), (-4.58, 1.965)], per=0.036, offs=(-0.017,))
    c_('Y', [(-3.62, 1.32), (-4.6, 1.32)], per=0.036)
    c_('Y', [(-4.58, 1.5), (-4.58, 1.965)], per=0.034)
    c_('Y', [(-4.6, 2.13), (-5.42, 2.13)], per=0.034)
    c_('Y', [(-5.06, 2.35), (-5.06, 2.21), (-5.52, 2.21)], per=0.045, offs=(0.016,))
    c_('Y', [(-5.11, 1.33), (-5.11, 0.55)], per=0.036)
    c_('Y', [(-5.34, 0.56), (-5.38, 0.43)], per=0.036, offs=(0.016,))
    yat_('Y', (1.15, 0.98, 0.83, 0.69), -3.4, -5.55)
    yat_('Y', (1.89, 1.72), -4.62, -5.45)
    dik_('Y', (-4.93, -5.17, -5.4), 2.37, 1.52)
    dik_('Y', (-3.88, -4.18), 1.3, 0.62)
    dik_('Y', (-4.76, -4.93, -5.3, -5.48), 1.3, 0.62)
    dik_('Y', (-5.72,), 2.36, 1.56)
    dik_('Y', (-5.78, -5.93), 1.27, 0.74)
    c_('Y', [(-5.88, 1.96), (-5.88, 1.7)], gen=1.3)
    c_('Y', [(-5.88, 1.96), (-6.02, 1.96)], gen=1.3)
    kap('Y', ('k', -4.01, -3.85, 1.015, 1.115, 0.045), 0.05, vida=0.034)
    kap('Y', ('d', -4.38, 1.22, 0.045), 0.04, vida=0.05)
    # Yatay kuyruk: hücum kenarı eki, ön kiriş, uç, menteşe önü, kumanda yüzeyi kaburgaları ve fletnerleri
    c_('S', [(-4.97, 0.15), (-5.5, 2.33)], per=0.036)
    c_('S', [(-5.28, 2.33), (-6.04, 2.33)], per=0.036)
    c_('S', [(-5.595, 0.15), (-5.595, 2.3)], k=0, per=0.036, offs=(0.0,))
    c_('S', [(-5.3, 0.15), (-5.55, 2.3)], k=0, per=0.04, offs=(0.0,))
    c_('S', [(-5.47, 2.34), (-5.5, 2.5)], per=0.04, offs=(0.016,))
    for x_ in (0.4, 0.6, 0.85, 1.1, 1.3, 1.55, 1.8, 2.05, 2.22):
        c_('S', [(-4.53 - 0.336 * x_, x_), (-5.62, x_)], k=0, per=0.036, offs=(0.0,))
        c_('S', [(-5.67, x_), (-6.02, x_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=1.1)
    c_('S', [(-5.9, 0.23), (-5.9, 1.63)], gen=1.2)
    for x_ in (0.23, 0.85, 1.63):
        c_('S', [(-5.9, x_), (-6.04, x_)], gen=1.2)
    # Kanat: katlama yeri, ana levhada kaburga ve kiriş sıraları, flap ve kanatçıkta sık kaburgalar, arkalarındaki dikişler
    mente = lambda x_: -1.175 + (x_ - 1.57) * 0.128
    firar = lambda x_: float(np.interp(x_, [1.53, 1.84, 3.5, 5.28], [-2.085, -1.864, -1.458, -1.028]))
    c_('W', [(0.33, 1.495), (-2.08, 1.495)], k=0, per=0.036, offs=(0.0,))
    c_('W', [(0.3, 1.585), (-1.14, 1.585)], k=0, per=0.036, offs=(0.0,))
    c_('W', [(0.27, 3.68), (mente(3.68) + 0.02, 3.68)], per=0.036)
    for x_ in (1.85, 2.15, 2.45, 2.75, 3.05, 3.35, 3.98, 4.28, 4.58, 4.86):
        c_('W', [(0.3 - (x_ - 1.5) * 0.0375, x_), (mente(x_) + 0.02, x_)], k=0, per=0.036, offs=(0.0,))
    for z_ in (0.2, 0.05, -0.1, -0.25, -0.4, -0.55, -0.7, -0.85, -1.0):
        c_('W', [(z_, 1.56), (z_, min(5.12, 1.57 + (z_ + 1.13) / 0.128))], k=0, per=0.038, offs=(0.0,), kir=0.8)
    c_('W', [(-1.13, 1.56), (mente(5.12) + 0.04, 5.12)], k=0, per=0.036, offs=(0.0,))
    for x_ in np.arange(1.66, 3.46, 0.165):
        c_('W', [(mente(x_) - 0.05, x_), (firar(x_) + 0.03, x_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=1.2)
    for x_ in np.arange(3.6, 5.12, 0.155):
        c_('W', [(mente(x_) - 0.05, x_), (firar(x_) + 0.03, x_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=1.2)
    c_('W', [(-1.14, 1.97), (-1.55, 1.97), (-1.6, 1.545)], per=0.036, offs=(0.016,))
    c_('W', [(-1.62, 1.99), (-1.32, 3.49)], per=0.036, offs=(-0.016,))
    c_('W', [(-1.35, 3.52), (-1.2, 4.1), (-1.05, 4.86)], per=0.036, offs=(-0.016,))
    for x_ in (4.22, 4.3, 4.83, 4.9):
        c_('W', [(mente(x_) - 0.03, x_), (firar(x_) + 0.01, x_)], per=0.045, offs=(0.012,))
    c_('W', [(0.2, 5.08), (-0.7, 5.08)], per=0.036, offs=(-0.016,))
    kap('WU', ('k', -0.35, 0.0, 4.86, 5.06, 0.012), 0.04, vida=0.05)
    # İnen hücum kenarının parça birleşimleri
    for x_ in (1.84, 2.35, 2.9, 3.5, 4.1, 4.65):
        c_('W', [(0.63 - (x_ - 1.53) * 0.0779, x_), (0.35 - (x_ - 1.5) * 0.0375, x_)], k=0.55, per=0.04, offs=(0.013,), kir=0.5, cek=0.4)
    # Kök: üstte yürüme şeridinin kenarları, çerçeveler, arkadaki dolgunun kısa sıraları
    c_('WU', [(0.33, 0.725), (-2.1, 0.725)], per=0.036, offs=(0.02,))
    for z_ in (-0.05, -1.05, -2.1):
        c_('W', [(z_, 0.7), (z_, 1.52)], per=0.036)
    for z_ in (0.2, -0.28, -0.5, -0.75, -1.3, -1.55, -1.82):
        c_('W', [(z_, 0.74), (z_, 1.5)], k=0, per=0.04, offs=(0.0,), kir=0.8)
    for x_ in (1.24, 1.36):
        c_('W', [(0.3, x_), (-2.1, x_)], k=0, per=0.04, offs=(0.0,))
    for k_ in range(5):
        c_('W', [(-2.2 - 0.17 * k_, 0.72), (-2.13 - 0.12 * k_, 1.36 - 0.12 * k_)], k=0, per=0.04, offs=(0.0,), kir=0.8, cek=0.45)
    # Kanat altı: ana takım kapağının çevresi, askıların altındaki takviye levhaları, bakım kapakları
    c_('WL', [(-0.16, 0.92), (-0.16, 1.5), (-0.68, 1.5), (-0.68, 0.92)], gen=1.3, per=0.045, offs=(0.02,))
    for x_, z_ in ((2.3, -0.35), (3.02, -0.35), (3.85, -0.32), (4.5, -0.3)):
        kap('WL', ('k', z_ - 0.09, z_ + 0.09, x_ - 0.07, x_ + 0.07, 0.03), 0.05, vida=0.036)
    for x_ in (1.9, 2.6, 3.3, 4.1):
        kap('WL', ('k', -0.05, 0.08, x_ - 0.05, x_ + 0.05, 0.02), 0.03, vida=0.04)
    # Uç tankları: beyaz burnun ağzı, orta gövdenin birleşimleri, kuyruk konisi, dolum ve bakım kapakları
    for z_, o_ in ((0.235, (-0.04, 0.04)), (0.215, ()), (-0.665, (-0.022, 0.022)), (-1.66, (0.02,)), (0.66, (-0.02,))):
        c_('K', [(z_, -0.88), (z_, 0.88)], gen=1.1, per=0.036, offs=o_)
    kap('KD', ('c', [(-0.15 + 0.088 * math.cos(t_), 0.16 + 0.303 * math.sin(0.895 + 0.235 * math.sin(t_))) for t_ in np.linspace(0, 2 * math.pi, 15, endpoint=False)]), 0.05, vida=0.034)
    kap('KD', ('d', -1.385, 0.155, 0.08), 0.04, vida=0.036)
    kap('KD', ('k', -0.205, 0.055, 0.09, 0.23, 0.066), -0.03)
    # Takım kapakları: kenar boyunca perçin
    for p_ in ([(-0.205, -0.3), (-0.21, -0.89)], [(-0.637, -0.3), (-0.632, -0.87)], [(-0.262, -0.962), (-0.565, -0.962)], [(-0.21, -0.56), (-0.635, -0.56)]):
        c_('M', p_, k=0, per=0.04, offs=(0.0,), cek=0.5)
    for p_ in ([(2.972, -0.85), (2.87, -0.72)], [(1.905, -0.77), (1.905, -0.96)], [(2.95, -0.89), (1.92, -0.958)]):
        c_('N', p_, k=0, per=0.04, offs=(0.0,), cek=0.5)

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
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
    h4, g4, c4, p4 = (np.zeros(len(ci4), np.float32) for _ in range(4))
    for a_ in Y4.values():
        h4[a_.i], g4[a_.i] = np.minimum(h4[a_.i], a_.h), np.minimum(g4[a_.i], a_.g)
        c4[a_.i], p4[a_.i] = np.maximum(c4[a_.i], a_.c), np.maximum(p4[a_.i], a_.p)
    del Y4
    # Elle perçinlenmiş ince kaplama hafif dalgalı: parlama düz plastik gibi kaymasın
    h4 += g4 + 0.0011 * (fbm(d4[0] * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5).astype(np.float32)
    H.reshape(-1)[ci4], cav.reshape(-1)[ci4] = h4, c4
    PER = np.zeros((RES, RES), np.float32)
    PER.reshape(-1)[ci4] = p4
    del h4, g4, c4, p4, d4, m4

if ADIM == 'son':
    P2 = down(PER)
    del PER
    ci2 = np.flatnonzero(cov2)
    kp_ = cover.astype(np.float32)
    kp2 = np.maximum(down(kp_).reshape(-1)[ci2], 1e-6)
    X, Y, Z, NX, NY, NZ2 = (down(a_ * kp_).reshape(-1)[ci2] / kp2 for a_ in (x, y, z, nx, ny, nz))
    PI2 = (pid * cover).reshape(TEX, k, TEX, k).max(axis=(1, 3)).reshape(-1)[ci2]
    del kp_, kp2
    A, YAN = np.abs(X), np.sign(X)
    M = bolgeler(X, Y, Z, NX, NY, NZ2, PI2)
    F = yuzler(X, Y, Z, NX, NY, NZ2, PI2, M)
    gov, kan, kok, slat, tank, yat, dik = (M[a_] for a_ in ('gov', 'kan', 'kok', 'slat', 'tank', 'yat', 'dik'))
    ust = NY > 0

    def yum(q):
        q = np.clip(q, 0, 1)
        return q * q * (3 - 2 * q)

    def orta(sd, yk=0.0048):
        # Şeklin kenarı: içeride 1, dışarıda 0, ~1,5 piksel yumuşak (yakından basamak görünmesin)
        return np.clip(0.5 - sd / (2 * yk), 0, 1)

    def g_(f, oy=0.0, okt=3):
        # Gürültü: f = (x, y, z) sıklığı (1/m)
        return fbm(X * f[0] + oy, Y * f[1] + 1.7 * oy, Z * f[2] + 0.6 * oy, okt).astype(np.float32)

    def bas(a_, j, m, renk, mix=1.0):
        i, w = a_.i[j], (m * mix)[:, None]
        K[i] = K[i] * (1 - w) + renk * w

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

    def serit(yuz, pts, gen, renk, mix=1.0):
        for ad_ in yuz_(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = F[ad_].dogru(p0_, p1_, pay=gen + 0.03)
                bas(F[ad_], j, orta(np.abs(d) - gen / 2) * m, renk, mix)

    def yazi_(yuz, png, z0, v0, h, renk, mix=0.94, en=None):
        # tools/blender/yazi maskesi; yan yüzde bakana göre soldan sağa. en: yazının boyu (yoksa maskenin oranı)
        im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
        im_.colorspace_settings.name = 'Non-Color'
        W_, H_ = im_.size
        tx_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
        w = en or h * W_ / H_
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j = a_.sec(z0 - w / 2 - 1.6 * TXO, z0 + w / 2 + 1.6 * TXO, v0 - h / 2 - 1.6 * TXO, v0 + h / 2 + 1.6 * TXO)
            U, V = (-1 if ad_[-1] == 'R' else 1) * (z0 - a_.u[j]) / w + 0.5, (a_.v[j] - v0) / h + 0.5
            # Alan ortalaması: maske çıkış pikselinden çok ince; kenar iki piksele yayılır, yakından basamaklanmaz
            ag_ = ((-0.9, 0.5), (-0.45, 1.0), (0.0, 1.2), (0.45, 1.0), (0.9, 0.5))
            t_ = 0
            for ou, wu in ag_:
                for ov, wv in ag_:
                    iv, iu = np.floor((V + ov * TXO / h) * H_).astype(np.int64), np.floor((U + ou * TXO / w) * W_).astype(np.int64)
                    t_ = t_ + wu * wv / 17.64 * tx_[np.clip(iv, 0, H_ - 1), np.clip(iu, 0, W_ - 1)] * ((iv >= 0) & (iv < H_) & (iu >= 0) & (iu < W_))
            # Boya yer yer solmuş: harfler düz beyaz etiket gibi durmasın
            i = a_.i[j]
            bas(a_, j, t_ * (1 - 0.13 * np.clip((n_in[i] - 0.6) / 0.14, 0, 1)), renk * (1 + 0.10 * (n_or[i] - 0.5) - 0.07 * np.clip((n_bu[i] - 0.5) / 0.2, 0, 1))[:, None], mix)
            YAZ[i] = np.maximum(YAZ[i], t_)

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.8):
        # Okunmayacak kadar küçük talimat yazısı: harfler arasında koyuluk farkı, sözcükler arasında boşluk
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), v0 - h, v0 + h)
            q_ = a_.u[j] / (0.72 * h)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2, 0.004) * np.where(q < 0.17, 0.05, 0.4 + 0.5 * q) * (0.8 + 0.2 * np.cos(2 * np.pi * (q_ - hc - 0.5))), renk, mix)

    YAZ = np.zeros(len(X), np.float32)  # yazıların altı: perçin kiri orada silik
    n_ge, n_bu, n_ta = g_((0.55, 0.8, 0.55), 2), g_((1.6, 1.9, 1.2), 9), g_((1.1, 1.5, 0.9), 21)
    n_or, n_in, n_to = g_((5, 5, 4), 1), g_((21, 21, 17), 4), g_((52, 52, 44), 13, 2)
    # ---- Zemin: deniz mavisi. Güneş gören üst yüzler soluk ve yeşile dönük, altlar koyu; levhalar ayrı tonda
    MAVI, SOLUK = lin(0x2C3D4B), lin(0x4A5E66)
    # Kök ve arkasındaki dolgu en soluk yer (basılan, akaryakıt dökülen); uç tankları da soluk
    sol_ = np.clip((NY + 0.15) / 1.0, 0, 1) * (0.45 + 1.1 * n_ge) * 0.42 * np.where(tank, 1.15, np.where(kok & ust, np.interp(Z, [-2.7, -2.1, -1.2], [2.6, 2.0, 1.6]), 1.0))
    sol_ = np.clip(sol_, 0, 0.85)
    iz_ = np.searchsorted(sorted([-4.42] + CERC), Z)
    y_u, y_a = (np.interp(Z, [p_[0] for p_ in q_[::-1]], [p_[1] for p_ in q_[::-1]]) for q_ in (UST_K, ALT_K[:5]))
    y_a = np.where(Z < -2.05, 0.075, np.where(Z < 1.74, -0.3, y_a))
    iy_ = (Y > y_u).astype(np.int64) + (Y > y_a) + (Y > 1.32)
    yn_ = YAN.astype(np.int64)
    zm_ = -1.175 + (A - 1.57) * 0.128
    ik_ = (Z < zm_).astype(np.int64) + 2 * (PI2 == 2) + (Z < np.interp(A, [1.99, 3.49, 3.52, 4.86], [-1.62, -1.32, -1.35, -1.05])) * (Z < zm_)
    ix_ = np.searchsorted([1.53, 3.68, 5.08], A)

    def levha(t):
        # Levha başına 0–1 (t: ayrı bir dağılım); dikey kuyruğun altı gövdenin levhasıyla sürer
        g_l = hash3(iz_ + 11 + t, iy_ + 3, yn_ * (iy_ > 0) + 5)
        k_l = hash3(ix_ + 21 + t, ik_ + 7, yn_ + 2 * ust)
        y_l = hash3((Z < -5.64).astype(np.int64) + (Z < -5.9) + 31 + t, (A > 2.33).astype(np.int64) + (Z > -4.97 - 0.243 * (A - 0.15)), yn_ + 2 * ust)
        d_l = hash3((Z < -4.58).astype(np.int64) + (Z < -5.11) + (PI2 == 4) + 41 + t, (Y > 1.5).astype(np.int64) + (Y > 2.13), yn_)
        t_l = hash3((Z < 0.225).astype(np.int64) + (Z < -0.665) + (Z < -1.66) + 51 + t, yn_, 0 * iz_)
        return np.where(kan, k_l, np.where(yat, y_l, np.where(dik & (Y > 1.32), d_l, np.where(tank, t_l, g_l)))).astype(np.float32)

    h_, hr_ = levha(0), levha(200)
    K = MAVI * (1 - sol_[:, None]) + SOLUK * sol_[:, None]
    K = K * (1 + 0.34 * (n_ge - 0.5) + 0.22 * (n_bu - 0.5) + 0.17 * (h_ - 0.5))[:, None]
    K = K * (1 + (n_ta - 0.5)[:, None] * np.array([0.18, 0.05, -0.08], np.float32) + (hr_ - 0.5)[:, None] * np.array([0.10, 0.03, -0.05], np.float32))
    do_ = (kok & ust) * np.interp(Z, [-2.65, -2.1], [0.4, 0.0]) * (0.4 + 0.9 * n_bu)
    K = K * (1 - do_[:, None]) + lin(0x62747C) * do_[:, None]
    # Flap ve kanatçık ayrı boyanmış: flap maviye, kanatçık yeşile çalar
    for no_, rk_ in ((6, [-0.03, -0.02, 0.02]), (2, [0.07, 0.06, 0.0])):
        K = K * (1 + (PI2 == no_)[:, None] * np.array(rk_, np.float32) * (0.5 + n_bu)[:, None])
    K = (K * (1 + 0.10 * (n_or - 0.5) + 0.07 * (n_in - 0.5) + 0.05 * (n_to - 0.5))[:, None]).astype(np.float32)
    for yz_, sk_, ton_, _ in KAP:
        if ton_:
            for ad_ in yuz_(yz_):
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + orta(sd) * ton_ * 1.8)[:, None]

    # ---- Çıplak metal: kanat, kuyruk ve hava ağzı kenarları. Boyanın sınırı düz, kenarı ufak ufak dökük
    METAL = lin(0xD3D0C9)
    mt_ = METAL * (1 + 0.12 * (g_((3, 3, 30), 6) - 0.5) + 0.14 * (n_or - 0.5) + 0.07 * (n_in - 0.5))[:, None]
    mt_ = mt_ * (1 - 0.18 * np.clip((n_bu - 0.5) / 0.25, 0, 1)[:, None] * np.array([0.75, 0.9, 1.1], np.float32))  # yer yer kahve kir
    bant = np.where(A < 1.5, 0.345, 0.345 - (A - 1.5) * 0.0375)
    bant = np.where(kok & (NY < -0.05), np.interp(A, [0.8, 1.53], [0.47, 0.345]), bant)
    kenar = np.where(kan, bant - Z, 9.0)
    kenar = np.where(yat & (A < 2.33), -Z - 4.472 - 0.336 * A, kenar)
    fz_ = np.interp(Y, [1.375, 1.4, 2.39, 2.64], [-3.655, -3.677, -5.035, -5.4])
    kenar = np.where(dik & (Y > 1.37) & (Y < 2.39), ((fz_ - Z) * 0.589 - 0.039) * 1.0, kenar)
    dok = 0.005 * np.clip((n_in - 0.56) / 0.12, 0, 1) + 0.003 * np.clip((n_to - 0.6) / 0.1, 0, 1)
    met = orta(kenar - dok * np.where(yat, 0.35, 1), np.where(yat, 0.0065, 0.0045)) * (kan | yat | dik)
    # Hava ağzının iç plakası ve gövde bu bandın dışında
    met = met * ~(kok & (np.abs(NX) > 0.8) & (A < 0.86) & (Y > -0.42))
    boya(met, mt_)
    # Kökün arkasındaki dolgunun firar kenarı da aşınmış, ince açık çizgi
    fk_ = np.interp(A, [0.3, 0.42, 0.6, 0.8, 1, 1.2, 1.36, 1.45, 1.53], [-3.93, -3.745, -3.47, -3.165, -2.86, -2.555, -2.312, -2.185, -2.085])
    boya(0.8 * orta((Z - fk_) * 0.55 - 0.011 - 0.006 * (n_in - 0.5)) * (kok & ust & (A > 0.72)), mt_)
    # Bandın arkasında ince koyu kenar
    K *= (1 - 0.45 * np.exp(-((kenar - 0.006) / 0.004) ** 2) * (kan | yat | dik) * (1 - met))[:, None]

    serit('W', [(0.462, 0.80), (0.455, 1.50)], 0.006, lin(0x7A6A58), 0.5)
    for ad_ in ('WU', 'WL'):
        a_ = F[ad_]
        j = a_.sec(0.27, 0.66, 1.47, 1.56)
        q = np.clip(1.15 - np.abs(a_.v[j] - 1.517 - 0.012 * (n_or[a_.i[j]] - 0.5)) / (0.009 + 0.02 * np.clip((0.62 - a_.u[j]) / 0.35, 0, 1)), 0, 1)
        bas(a_, j, q * (0.45 + 0.9 * np.clip(n_in[a_.i[j]] - 0.3, 0, 0.6)), lin(0x2B2620), 0.75)

    # ---- Orta mavi: dikey kuyruğun tepesi, hava ağzı plakasının ön yüzü
    TEPE = lin(0x4588AC)
    te_ = TEPE * (1 + 0.22 * (n_bu - 0.5) + 0.12 * (n_or - 0.5) + 0.10 * (n_in - 0.5))[:, None]
    boya(orta(2.39 - Y) * dik, te_)
    on_ = np.interp(Y, [-0.505, -0.45, -0.25, -0.05, 0.05, 0.14], [0.915, 0.93, 0.96, 0.96, 0.925, 0.75])
    plaka = gov & (A > 0.66) & (A < 0.87) & (Z > 0.5) & (Z < 0.99) & (Y < 0.15) & (Y > -0.51)
    pl_ = plaka * orta(np.interp(Z, HZ[:, 0], HZ[:, 1]) * np.sqrt(np.clip(1 - ((Y + 0.04) / 0.86) ** 2, 0, 1)) + 0.004 - A)
    boya(pl_ * orta(on_ - 0.17 - Z), te_)

    # ---- Beyaz tank burunları
    BEYAZ = lin(0xD6D4CC)
    be_ = BEYAZ * (1 + 0.10 * (n_or - 0.5) + 0.07 * (n_in - 0.5) - 0.10 * np.clip((n_bu - 0.5) / 0.2, 0, 1))[:, None]
    bur = tank * orta(0.66 - Z + 0.004 * (n_in - 0.5))
    boya(bur, be_)

    # ---- Yürüme şeridi: kaymaz, mat, koyu gri kahve; ayak altında aşınmış
    yur = kan * ust * orta(np.abs(A - 0.985) - 0.205) * orta(Z - 0.325) * orta(-2.09 - Z)
    asin = np.clip((g_((3.2, 3.2, 1.6), 33) - 0.47) / 0.2, 0, 1)
    YUR = lin(0x68615A) * (1 - 0.6 * asin[:, None]) + lin(0x80776A) * 0.6 * asin[:, None]
    boya(0.97 * yur, YUR * (1 + 0.30 * (n_to - 0.5) + 0.16 * (n_or - 0.5))[:, None])
    serit('WU', [(0.325, 0.776), (-2.09, 0.776)], 0.009, lin(0x1A1C1F), 0.8)

    # ---- Yazılar ve işaretler
    AK, KIRMIZI, GRI = lin(0xDAD9D2), lin(0x9E2B26), lin(0xB9BCBB)
    yazi_('Y', 'f9f_marines', -3.485, 0.42, 0.33, AK, 0.96, 1.89)
    yazi_('Y', 'f9f_tip', -4.435, 1.03, 0.1, AK, 0.95, 0.31)
    # Sırttaki talimat levhası, küçük yazılar
    for k_ in range(4):
        satir('Y', -1.15 - 0.03 * (k_ in (0, 3)), -1.5 + 0.03 * (k_ in (0, 3)), 0.752 - 0.022 * k_, 0.017, AK, 3 + k_, 0.85)
    satir('Y', -1.1, -1.24, 0.6, 0.016, AK, 9, 0.85)
    satir('Y', -4.33, -4.47, 1.352, 0.016, AK, 12, 0.85)
    satir('YL', -3.67, -3.86, 1.0, 0.016, AK, 13, 0.8)
    for k_ in range(3):
        satir('YL', -4.5, -4.62, 1.705 - 0.022 * k_, 0.016, AK, 14 + k_, 0.8)
    for y0_, z0_, z1_ in ((-0.505, -3.93, -4.06), (-0.53, -3.95, -4.04)):
        satir('Y', z0_, z1_, y0_, 0.016, AK, int(-z0_ * 90), 0.8)
    satir('YL', 1.4, 1.6, 0.025, 0.018, AK, 21, 0.9)
    satir('YL', 1.4, 1.5, 0.13, 0.016, AK, 22, 0.85)
    satir('YL', 1.785, 1.895, 0.372, 0.016, AK, 23, 0.85)
    satir('YR', 1.28, 1.5, 0.305, 0.018, AK, 24, 0.9)
    satir('WU', -1.83, -1.95, 1.6, 0.02, AK, 25, 0.9)
    satir('YL', -4.69, -4.97, 1.362, 0.016, AK, 31, 0.75)
    satir('YL', -4.72, -4.94, 1.338, 0.016, AK, 32, 0.75)
    # Takım kapaklarındaki talimat satırları; ana kapakta kriko okunun üstünde iki kısa satır
    for k_, (v_, a_, b_) in enumerate(((-0.742, -0.215, -0.62), (-0.764, -0.235, -0.60), (-0.786, -0.26, -0.55), (-0.862, -0.40, -0.49), (-0.884, -0.40, -0.48))):
        satir('M', a_, b_, v_, 0.016, AK, 40 + k_, 0.85)
    serit('M', [(-0.445, -0.905), (-0.445, -0.945)], 0.009, AK, 0.85)
    for d_ in (-0.016, 0.016):
        serit('M', [(-0.445 + d_, -0.932), (-0.445, -0.95)], 0.008, AK, 0.8)
    for k_, (v_, a_, b_) in enumerate(((-0.768, 2.18, 2.60), (-0.79, 2.18, 2.60), (-0.812, 2.24, 2.60), (-0.868, 2.10, 2.61), (-0.89, 2.06, 2.61), (-0.912, 2.16, 2.62))):
        satir('N', a_, b_, v_, 0.016, AK, 50 + k_, 0.8)
    for z0_, y0_ in ((-3.6, 1.262), (-4.15, 1.645), (-4.54, 1.93)):
        serit('Y', [(z0_ + 0.045, y0_ - 0.006), (z0_ - 0.045, y0_ + 0.006)], 0.016, AK, 0.9)
    # Kaldırma noktası: kırmızı açık halka, ortasında gri bilye; solda küçük basınç halkası
    for ad_ in ('YL', 'YR'):
        j, sd, al, _ = F[ad_].daire(-4.3, 0.25, 0.05)
        bas(F[ad_], j, orta(np.abs(sd) - 0.0065) * (np.abs(np.arctan2(F[ad_].v[j] - 0.25, F[ad_].u[j] + 4.3) - 1.2) > 0.6), KIRMIZI, 0.95)
        doldur(ad_, ('d', -4.3, 0.25, 0.017), GRI)
    cerceve('YL', ('d', -1.8, 0.155, 0.028), 0.009, AK, 0.9)
    doldur('YL', ('d', -1.8, 0.155, 0.017), lin(0x5A3A30))
    # Basamak içleri ve havalandırma yarığı koyu; basamakların üst kenarı ovulmuş
    KOYU = lin(0x10161E)
    for sk_ in (('k', 1.41, 1.49, 0.155, 0.215, 0.01), ('k', 1.805, 1.875, 0.4, 0.44, 0.01), ('k', 1.41, 1.44, 0.072, 0.088, 0.004)):
        doldur('YL', sk_, KOYU, 0.8, 0.006)
    doldur('Y', ('c', [(1.415, 0.53), (1.348, 0.53), (1.36, 0.468)]), KOYU, 0.95)
    doldur('Y', ('k', 3.345, 3.41, -0.465, -0.145, 0.03), KOYU, 0.75, 0.012)
    doldur('Y', ('k', -2.52, -2.35, 0.43, 0.445, 0.004), KOYU, 0.85)
    doldur('YL', ('c', [(-5.52, 0.655), (-5.6, 0.655), (-5.6, 0.7), (-5.52, 0.7)]), KOYU, 0.5)
    # Katlama yerindeki menteşe levhaları (açık çizgi çiftleri)
    for z0_ in (-0.11, -0.95):
        serit('WU', [(z0_, 1.545), (z0_, 1.61)], 0.006, GRI, 0.45)
    # Seyir lambasının oval yuvası
    doldur('KD', ('k', -0.19, 0.04, 0.1, 0.22, 0.058), lin(0x1C2731), 0.55, 0.008)

    # ---- Dikiş ve perçin: ortası koyu, iki yanı yer yer ovulmuş (açık)
    def bula(a_, n):
        for _ in range(n):
            a_ = (a_ + np.roll(a_, 1, 0) + np.roll(a_, -1, 0) + np.roll(a_, 1, 1) + np.roll(a_, -1, 1)) / 5
        return a_

    f1_ = lambda a_: a_.reshape(-1)[ci2]
    cv, pr, halo = f1_(cav2), f1_(P2), f1_(bula(cav2, 6))
    ak_ = 1 - 0.75 * np.maximum(met, bur)  # açık renkli yerde ovulma görünmez
    ov = np.clip(halo * 4.2 - 0.15, 0, 1) * yum((n_or - 0.42) / 0.3) * ak_
    K = K * (1 + 0.42 * ov[:, None]) + 0.010 * ov[:, None]
    kr = np.clip(cv * 1.5, 0, 1) * (0.72 + 0.4 * n_or)
    krm_ = np.minimum(0.62 * kr, 0.85)[:, None] * np.where(met > 0.5, 0.75, 1)[:, None]
    K = K * (1 - krm_) + krm_ * lin(0x2C241C) * np.where(met > 0.5, 0.9, 0.45)[:, None]  # dikişte kahve kir
    pk = np.clip(pr * 1.5, 0, 1) * (1 - 0.6 * YAZ)
    # Burunda perçin araları kirli, koyu; kökün üstünde ve arka gövdede başları ovulmuş, açık
    pb_ = np.where(gov & (Z > 2.9), -0.3, np.where(kok & ust, 0.3, np.where(yat & (A > 2.2), 0.3, np.where(gov | dik, -0.06, 0.0))))
    pa_ = np.clip((g_((2.4, 2.4, 2.0), 40) + pb_ - 0.50) / 0.1, 0, 1)
    K = K * (1 - (0.42 + 0.2 * (gov & (Z > 2.9))) [:, None] * (pk * (1 - pa_))[:, None]) + (pk * pa_ * np.where(gov | dik, 0.3, 0.5 + 0.2 * kok) * (1 - yur))[:, None] * lin(0x8497A1) * 0.5
    # Yürüme şeridindeki perçinler zımparalanmış, açık
    K += (pk * yur * 0.55)[:, None] * lin(0x8E8778) * 0.5

    # ---- Dökülmüş boya: köşelerde L biçimli sıyrıklar, katlama yeri, inen hücum kenarının arkası, basamaklar
    DOK = lin(0x968B7D)
    chip = np.zeros(len(X), np.float32)

    def siyrik(yuz, pts, gen=0.006, guc=0.85, yan=0, renk=None):
        gen = 1.55 * gen
        for ad_ in yuz_(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = F[ad_].dogru(p0_, p1_, pay=gen + 0.02)
                i = F[ad_].i[j]
                q = np.clip((1.05 - np.abs(d) / gen + 2.6 * (n_in[i] - 0.52) + 1.2 * (n_to[i] - 0.5)) / 0.35, 0, 1) * m * guc * (YAN[i] != -yan if yan else 1)
                bas(F[ad_], j, q, DOK if renk is None else renk, 0.85)
                chip[i] = np.maximum(chip[i], q)

    for p_, g_1, q_1 in (([(0.02, 1.29), (0.0, 1.512), (-0.04, 1.512)], 0.0055, 0.8), ([(-0.01, 1.565), (-0.02, 1.625), (-0.07, 1.625)], 0.005, 0.7), ([(-0.9, 1.51), (-1.02, 1.51), (-1.015, 1.41)], 0.0065, 0.9),
                         ([(-0.96, 1.565), (-0.9, 1.565), (-0.9, 1.61)], 0.0045, 0.6), ([(-1.145, 1.575), (-1.15, 1.68)], 0.0055, 0.8), ([(-1.13, 1.9), (-1.13, 1.965), (-1.19, 1.972)], 0.0055, 0.8),
                         ([(-0.125, 2.82), (-0.125, 2.915), (-0.19, 2.915)], 0.0055, 0.8), ([(-0.82, 0.752), (-0.97, 0.752), (-0.972, 0.785)], 0.0055, 0.85), ([(-2.03, 0.75), (-2.12, 0.75), (-2.12, 0.785)], 0.0055, 0.85),
                         ([(0.33, 1.505), (0.24, 1.505)], 0.005, 0.7), ([(-2.03, 1.5), (-2.09, 1.5)], 0.0055, 0.8), ([(-1.6, 1.555), (-1.6, 1.61)], 0.005, 0.7)):
        siyrik('WU', p_, g_1, q_1)
    for a_, b_ in ((1.6, 1.68), (2.17, 2.5), (3.34, 3.42), (4.5, 4.56)):
        siyrik('WU', [(0.318 - (a_ - 1.5) * 0.0375, a_), (0.318 - (b_ - 1.5) * 0.0375, b_)], 0.004, 0.6)
    siyrik('Y', [(3.055, 0.41), (3.055, 0.455)], 0.0055, 0.75)
    siyrik('Y', [(3.075, -0.062), (3.02, -0.06)], 0.005, 0.7)
    siyrik('Y', [(3.05, -0.03), (3.05, -0.1)], 0.005, 0.65)
    siyrik('GR', [(4.476, 0.2), (4.476, 0.5)], 0.0055, 0.85)
    siyrik('YL', [(4.476, 0.25), (4.476, 0.3)], 0.005, 0.7)
    siyrik('Y', [(4.485, -0.06), (4.44, -0.075)], 0.006, 0.8)
    siyrik('YL', [(1.215, 0.54), (1.215, 0.592), (1.155, 0.59)], 0.0065, 0.85)
    siyrik('YL', [(1.225, 0.39), (1.225, 0.44)], 0.006, 0.8)
    siyrik('Y', [(2.1, 0.668), (1.98, 0.678)], 0.0045, 0.6)
    siyrik('Y', [(-2.035, 0.52), (-2.035, 0.575)], 0.0055, 0.75)
    siyrik('T', [(-0.11, 0.41), (-0.16, 0.41), (-0.16, 0.36)], 0.005, 0.7)
    siyrik('T', [(-0.11, -0.41), (-0.16, -0.41), (-0.16, -0.36)], 0.005, 0.7)
    siyrik('YR', [(-3.335, 1.04), (-3.335, 1.14)], 0.005, 0.7)
    siyrik('Y', [(-0.01, 0.26), (-0.01, 0.31)], 0.005, 0.7)
    siyrik('Y', [(-4.44, 0.55), (-4.44, 0.6)], 0.005, 0.7)
    siyrik('Y', [(-4.35, -0.36), (-4.38, -0.42)], 0.007, 0.85)
    siyrik('Y', [(-4.6, 1.9), (-4.6, 1.965), (-4.68, 1.975)], 0.005, 0.75)
    # Yatay kuyruk: sağda ve solda ayrı yerlerde
    for p_, yn1_ in (([(-4.955, 0.24), (-5.0, 0.40)], -1), ([(-5.625, 0.88), (-5.625, 1.0)], -1), ([(-6.03, 1.66), (-6.0, 1.63), (-5.93, 1.63)], -1), ([(-5.48, 2.315), (-5.56, 2.315)], -1),
                     ([(-5.56, 2.2), (-5.56, 2.31)], 1), ([(-5.95, 2.315), (-5.85, 2.315)], 1), ([(-5.905, 1.6), (-5.905, 1.64), (-5.95, 1.64)], 1), ([(-5.905, 0.3), (-5.905, 0.235), (-5.96, 0.23)], 1)):
        siyrik('SU', p_, 0.0055, 0.8, yn1_)
    # Uç tankları: ön birleşimin dış yanında bir karış kahverengi aşınma, ötekiler tek tük
    for yz1_, a_, b_, g_1, q_1 in (('KD', 0.125, 0.085, 0.0042, 0.75), ('KD', 0.09, 0.0, 0.0062, 0.9), ('KI', 0.24, 0.19, 0.005, 0.7)):
        siyrik(yz1_, [(0.232, a_), (0.232, b_)], g_1, q_1, renk=lin(0x6E6355))
    siyrik('KD', [(-0.67, 0.02), (-0.67, -0.06)], 0.0055, 0.7)
    siyrik('KU', [(-0.665, 5.38), (-0.665, 5.44)], 0.005, 0.7)
    # Serpilmiş küçük dökülmeler: basılan ve sürtünen yerlerde öbek öbek, tuz gibi değil
    yer = np.maximum.reduce([0.42 * kok * ust * (1 - yur) * (Z < 0.32), 0.35 * (gov & (Z > 0.9) & (Z < 2.2) & (Y > 0.3)), 0.35 * (kan & (kenar > 0) & (kenar < 0.10)), 0.3 * (gov & (Z > 4.4))]).astype(np.float32)
    yer = yer * np.clip((g_((2.0, 2.0, 1.7), 55) - 0.5) / 0.16, 0, 1)
    sc = np.clip((g_((40, 40, 34), 61) - (0.83 - 0.16 * yer)) / 0.05, 0, 1) * (yer > 0.03) * (1 - met)
    boya(0.6 * sc, DOK[None])
    chip = np.maximum(chip, sc)

    # ---- Akış izleri, kir ve is
    en_ = np.where(gov | dik, Y * 1.0 + 0.4 * A, A)  # akışa dik koordinat
    s1 = fbm(en_ * 24 + 3 * YAN, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32)
    s2 = fbm(en_ * 62 + 5 * YAN, Z * 1.6 + 9, Z * 0 + 7, 2).astype(np.float32)
    iz = np.clip((0.6 * s1 + 0.4 * s2 - 0.47) / 0.16, 0, 1) * yum((g_((1.3, 1.3, 0.7), 70) - 0.36) / 0.3)
    K *= (1 - 0.18 * iz * (1 - 0.6 * met))[:, None]
    # Tuz ve toz: üst yüzde açık, ince bulut
    toz = iz * 0 + np.clip((g_((2.2, 2.2, 0.8), 77) - 0.48) / 0.25, 0, 1) * np.clip(NY, 0, 1) * (1 - met) * (1 - yur)
    K = K * (1 - 0.09 * toz[:, None]) + 0.09 * toz[:, None] * lin(0x8D9594)
    # Karın: yağ ve toz, gri kahve; geriye doğru artar
    kf = yum((-0.18 - NY) / 0.6) * np.where(kok, np.interp(A, [0.45, 1.1], [0.5, 0.85]), 1.0) * (gov | kok) * np.interp(Z, [-4.7, -3, -1, 2, 4.4, 5.2], [1, 0.95, 0.8, 0.5, 0.45, 0.25])
    kf = kf * (0.45 + 0.9 * np.clip((0.5 * s1 + 0.5 * n_or - 0.38) / 0.25, 0, 1))
    boya(np.clip(0.34 * kf, 0, 0.5) * (1 - 0.6 * met), lin(0x46443F)[None])
    boya(0.16 * tank * np.clip((-0.25 - NY) / 0.5, 0, 1) * (1 - bur) * (0.5 + n_or), lin(0x4A443A)[None])
    kw = (kan & ~ust & ~kok) * np.clip((s1 - 0.46) / 0.2, 0, 1) * 0.16
    boya(kw * (1 - 0.5 * met), lin(0x3D3B36)[None])
    # Dikişlerden sızan yağ: yanlarda aşağı ve geriye
    for z0_, y0_, bz_, by_, gu_ in ((3.0, -0.08, 0.3, 0.35, 0.35), (1.7, -0.15, 0.35, 0.45, 0.45), (1.15, 0.36, 0.25, 0.4, 0.25), (-2.1, 0.05, 0.5, 0.4, 0.4), (-3.4, 0.05, 0.6, 0.45, 0.45), (4.4, -0.1, 0.3, 0.3, 0.3)):
        a_ = np.clip(1 - (y0_ - Y) / by_, 0, 1) * (Y < y0_) * np.clip((z0_ - Z) / 0.05, 0, 1) * np.clip(1 - (z0_ - Z) / bz_, 0, 1) * gov * (np.abs(NX) > 0.2)
        sz = fbm((Z + 0.35 * (y0_ - Y)) * 30, Y * 2.2 + 5 * YAN, Z * 0 + 3, 3)
        boya(np.clip(a_ * np.clip((sz - 0.42) / 0.18, 0, 1) * gu_, 0, 0.7), lin(0x1B1D1E)[None])
    # Top isi: dört ağzın gerisinde kısa, çizgili
    for x0_, y0_, z0_, b_ in ((0.13, -0.2, 5.24, 0.75), (0.325, -0.175, 4.9, 0.85)):
        ge = z0_ - Z
        r_ = np.hypot((A - x0_ - 0.09 * np.clip(ge, 0, 1)) / (0.055 + 0.07 * np.clip(ge, 0, 1)), (Y - y0_ + 0.05 * np.clip(ge, 0, 1)) / (0.05 + 0.10 * np.clip(ge, 0, 1)))
        q = np.clip(1.25 - r_, 0, 1) * np.clip((ge + 0.03) / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) ** 0.8 * gov
        boya(np.clip(q * (0.6 + 0.9 * (s1 - 0.3)), 0, 0.8), lin(0x17171A)[None])
    # Kuyruk: borunun çevresi ve üstündeki kiriş isli, kahve; geriden öne doğru söner
    rb = np.hypot(X, Y + 0.04)
    arka = np.clip((-3.75 - Z) / 0.95, 0, 1)
    yk_ = np.interp(Y, [-0.7, 0.0, 0.5, 0.9, 1.4], [0.9, 1.0, 0.85, 0.6, 0.1])
    ks = (gov | dik) * arka ** 1.5 * yk_ * (0.5 + 0.75 * np.clip((0.6 * s1 + 0.4 * n_or - 0.36) / 0.24, 0, 1))
    boya(np.clip(0.52 * ks, 0, 0.7), lin(0x3B342D)[None])
    # Kirişin altı ve dümenin dibi: egzozun yaladığı yerler
    kd = (dik | gov) * np.clip((-4.72 - Z) / 0.3, 0, 1) * np.interp(Y, [0.15, 0.35, 0.62, 1.0, 1.4], [1.0, 1.0, 0.8, 0.45, 0.0]) * (Y > 0.15) * (0.55 + 0.7 * np.clip((s1 - 0.35) / 0.3, 0, 1))
    boya(np.clip(0.52 * kd, 0, 0.75), lin(0x463D34)[None])
    boya(np.clip(0.6 * np.clip((0.62 - Y) / 0.16, 0, 1) * (Z < -4.75) * (Y > 0.15) * (0.6 + 0.6 * n_or), 0, 0.75), lin(0x15130F)[None])
    # Boru: ısıdan kızıl kahve ve siyah benekli metal; dudağın çevresi kurumlu
    bk_ = np.clip((0.5 * n_or + 0.5 * n_in - 0.38) / 0.2, 0, 1)[:, None]
    BORU = lin(0x5F4628) * (1 - bk_) + lin(0x211A14) * bk_
    bo = gov * (rb < 0.292) * (Z < -4.5)
    boya(bo.astype(np.float32), BORU * (0.8 + 0.6 * n_in)[:, None])
    du = gov * (rb >= 0.292) * orta(rb - 0.356 - 0.03 * (n_or - 0.5), 0.008) * orta(Z + 4.63 + 0.05 * (n_or - 0.5), 0.02)
    boya(0.9 * du, lin(0x12100D)[None])
    # Çene, tampon ve kancanın çıktığı yer: siyaha yakın is
    ce = gov * np.clip((-4.35 - Z) / 0.2, 0, 1) * np.clip((-0.36 - Y) / 0.08, 0, 1)
    boya(0.8 * ce, lin(0x16140F)[None])
    boya(np.clip(0.5 * gov * (Y < -0.585) * (A < 0.07) * (Z < -3.85), 0, 1).astype(np.float32), lin(0x23262A)[None])

    # Dikey kuyruğun kökü: kabuğun içinde kalan pikseller pişirmede kapkara, kesişme çizgisi çatlak gibi görünüyordu
    y1_ = np.where(Z > -4.4, 1.40, np.where(Z > -4.95, 1.29, 0.78))
    KOK1 = 0.97 * (gov | dik) * np.interp(Z, [-6.15, -6.05, -3.55, -3.4], [0, 1, 1, 0]) * yum((Y - 0.44) / 0.07) * yum((y1_ - Y) / 0.07)

    # Metal payı (gölgelendirici): boyanın altından çıkan parlak yerler; kir ve is örter
    # Hücum kenarı gövde boyasından açık, yarı mat görünür: gölgelendirici payı orada ~üçte bir (0,45–0,75 arası geçiş)
    met = met * (1 - 0.25 * iz)
    MET1 = np.clip(np.maximum(0.53 * met, 0.5 * chip) + 0.5 * bo, 0, 1)
    KIR1 = np.clip(0.8 * kf + 0.9 * ks + 0.8 * kd + 0.5 * iz * 0.5, 0, 1)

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
    col = tasir(np.clip(K, 0, 1), MAVI)
    cov2[...] = True

    # ---- Parlaklık: cilalı boya yer yer matlaşmış; metal parlak, yürüme şeridi ve is mat
    g1 = 0.66 + 0.30 * (g_((1.9, 1.9, 1.5), 90) - 0.5) + 0.10 * (h_ - 0.5) + 0.14 * (n_or - 0.5) - 0.10 * toz
    g1 = g1 * (1 - 0.5 * KIR1)
    ml_ = np.clip(np.maximum(met, 0.7 * chip) + bo, 0, 1)
    g1 = g1 * (1 - ml_) + (0.45 + 0.24 * (n_or - 0.5)) * ml_
    # Sırtın tepe çizgisi boydan boya parlamasın
    g1 = g1 * (1 - 0.65 * np.clip((0.034 - A) / 0.014, 0, 1) * (gov & (NY > 0.5) & (Z < -0.5) & (Z > -3.7)))
    g1 = g1 * (1 - 0.6 * bur) + 0.6 * bur * 0.6
    g1 = g1 * (1 - yur) + 0.06 * yur
    g1 = g1 * (1 - 0.7 * bo) + 0.7 * bo * 0.35
    F9_PARLAK, F9_METAL, F9_KOK = tasir(np.clip(g1, 0, 1).astype(np.float32), 0.5), tasir(MET1.astype(np.float32), 0.0), tasir(KOK1.astype(np.float32), 0.0)

if ADIM == 'parlaklik':
    spec, PAINT2 = F9_PARLAK, F9_METAL

if ADIM == 'golge':
    aov = np.maximum(aov, F9_KOK)
