# Il-28'in kendi doku yerleşimi, bölge, dikiş ve boya adımları: Sovyet 'il28' ile Doğu Alman 'il28ddr' aynı dokuyu taşır, armayı oyun çizer
# (models.ts markZ, wingMark). doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis, son, parlaklik, golge); değişkenler doku.py ile
# ortaktır. Yerler model ekseninde (m): z burun, +x sol kanat, y = −2,3 yer. Dikiş, perçin sırası ve kapak yerleri kullanıcının beş
# görselinden ölçüldü. Boya: çıplak alüminyum. Birlik ve pilot işareti, uçak numarası yoktur.
IL_HUL = np.array(sorted(META['hull']), np.float64)  # gövde kesitleri: z, yarı en, üst, alt, en geniş yer
IL_FIN = np.array([[0.655, -3.99, -7.74], [0.73, -4.335, -7.77], [0.9, -4.69, -7.86], [1.196, -5.035, -8.064], [1.563, -5.41, -8.277], [2.05, -5.912, -8.56], [2.405, -6.285, -8.766],
                   [2.45, -6.332, -8.792], [2.982, -6.885, -9.103], [3.428, -7.35, -9.364], [3.876, -7.82, -9.628], [4.17, -8.13, -9.79], [4.3, -8.34, -9.745]])  # dikey kuyruk: y, hücum, firar kenarı z
IL_POD = np.array([[-3.85, 0.375, 0.168, -0.585, -0.207], [-3.59, 0.395, 0.19, -0.623, -0.215], [-3.32, 0.425, 0.222, -0.672, -0.225], [-2.89, 0.47, 0.317, -0.755, -0.215], [-2.45, 0.52, 0.405, -0.809, -0.2],
                   [-2.03, 0.575, 0.43, -0.868, -0.222], [-1.5, 0.665, 0.46, -0.933, -0.235], [-1.04, 0.715, 0.49, -0.99, -0.25], [-0.57, 0.755, 0.53, -1.046, -0.255], [0, 0.77, 0.57, -1.046, -0.235],
                   [0.86, 0.765, 0.606, -1.046, -0.22], [1.35, 0.76, 0.61, -1.016, -0.215], [1.87, 0.755, 0.61, -0.982, -0.205], [2.2, 0.75, 0.608, -0.937, -0.195], [2.649, 0.72, 0.606, -0.872, -0.175],
                   [2.999, 0.692, 0.574, -0.806, -0.157], [3.249, 0.645, 0.528, -0.757, -0.14], [3.399, 0.585, 0.497, -0.708, -0.115], [3.499, 0.53, 0.459, -0.67, -0.1], [3.549, 0.505, 0.41, -0.6, -0.095]])
IL_KU = np.linspace(0, 1, 129) ** 2


def il_cru(u_):
    # Kanat profilinin kalınlık eğrisi (models.ts cruT)
    return 2.292 * np.sqrt(u_) - 1.5189 * u_ + 4.6089 * u_ ** 2 - 12.1147 * u_ ** 3 + 8.434 * u_ ** 4 - 1.6955 * u_ ** 5


def il_kanat(a, z_):
    # Kanat: veter oranı, orta çizgi y, yarı kalınlık, hücum kenarı z, veter
    zl, c_ = 0.868 - 0.0085 * a, 3.929 - 0.1957 * a
    u_ = np.clip((zl - z_) / c_, 0, 1)
    return u_, 0.44 + 0.0015 * a + (-0.105 + 0.0014 * a) * u_ - 0.08 * np.maximum(0, 1 - a / 10) * u_ * (1 - u_), c_ * (0.055 - 0.00048 * a) * il_cru(u_) + 0.003 * u_, zl, c_


def il_yatay(a, z_):
    # Yatay kuyruk: aynı sırayla
    zl = np.interp(a, [0.05, 3.5, 3.66, 3.79], [-5.588, -7.777, -7.885, -7.99])
    c_ = zl - np.interp(a, [0.05, 3.5, 3.66, 3.79], [-7.643, -8.828, -8.878, -8.9])
    u_ = np.clip((zl - z_) / c_, 0, 1)
    return u_, 1.155 + 0.12456 * (a - 0.37) + 0.0145 * (z_ + 6.8), c_ * (0.0605 - 0.0028 * a) * il_cru(u_) + 0.0025 * u_, zl, c_


def il_elips(x_, y_, z_, T=IL_HUL):
    # Kesit elipsinde yer: merkezden oran (1 yüzeyde), en geniş yerden yukarı açı, ortalama yarıçap
    w_, t_, b_, m_ = (np.interp(z_, T[:, 0], T[:, i]) for i in (1, 2, 3, 4))
    h_ = np.maximum(np.where(y_ > m_, t_ - m_, m_ - b_), 1e-3)
    w_ = np.maximum(w_, 1e-3)
    p_, q_ = np.abs(x_) / w_, (y_ - m_) / h_
    return np.hypot(p_, q_), np.arctan2(q_, p_), np.sqrt((w_ * w_ + h_ * h_) / 2)


def il_kaplama(co_, lv_):
    """Kanat kökünün kaplaması ve hücum kenarının önündeki kavis: köşeleri gövdeyle, kanatla ortak olmayan bağlı parçalar, kutusu köke sığanlar (yüz başına)."""
    t_ = np.unique(np.round(co_[lv_] / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3)
    lab = np.arange(t_.max() + 1)
    while True:
        m_, y_ = lab[t_].min(1), lab.copy()
        for k_ in range(3):
            np.minimum.at(y_, t_[:, k_], m_)
        y_ = y_[y_]
        if (y_ == lab).all():
            break
        lab = y_
    par = lab[t_[:, 0]]
    q_ = co_[lv_].reshape(-1, 3, 3).copy()
    q_[..., 0] = np.abs(q_[..., 0])
    lo, hi, say = np.full((len(lab), 3), 9e9), np.full((len(lab), 3), -9e9), np.bincount(par, minlength=len(lab))
    np.minimum.at(lo, par, q_.min(1))
    np.maximum.at(hi, par, q_.max(1))
    ok = (say >= 16) & (lo[:, 0] > 0.35) & (hi[:, 0] < 1.2) & (lo[:, 1] > -0.05) & (hi[:, 1] < 0.8) & (lo[:, 2] > -3.5) & (hi[:, 2] < 1.1) & ((hi[:, 2] < -2.8) | (lo[:, 2] > 0.7) | (hi[:, 2] - lo[:, 2] > 3.0))
    return ok[par]


def il_kok_y(z_):
    # Kaplamanın üst ve alt yarısını ayıran yükseklik: kanadın orta çizgisi, firar kenarının gerisinde sırt
    return il_kanat(1.0, z_)[1] - 0.012 * np.clip((-2.874 - z_) / 0.48, 0, 1)


def il_px(z_):
    return np.interp(z_, [-2, 0, 2.5, 3.76], [3.43, 3.4, 3.39, 3.36])  # naselin ekseni


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, doku.py'nin paketlemesinden önce): gövde ve nasel boyuna şeritler, kanat, yatay ve dikey
    # kuyruk profil boyunca açılır (dikişler ve perçin sıraları doku eksenine oturur); öbür parçalar kendi adalarında, eksene çevrilir. Kanadın
    # altı, naseller, yatay kuyruk ve hareketli parçalarda sağdaki soldakinin dokusunu paylaşır. Başka parçanın içinde kalan yüzler küçülür
    import importlib.util
    from bpy_extras import mesh_utils
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sp_ = importlib.util.spec_from_file_location('uv_paket', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uv_paket.py'))
    uv_paket = importlib.util.module_from_spec(sp_)
    sp_.loader.exec_module(uv_paket)
    bpy.ops.object.mode_set(mode='OBJECT')

    def il_yuz(me):
        # Yüz başına köşeler (oyun ekseninde), birim normal, alan
        co, lv = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', lv)
        P = (co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1])[lv].reshape(-1, 3, 3)
        k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        L = np.linalg.norm(k, axis=1)
        return P, k / np.maximum(L, 1e-12)[:, None], L / 2

    IL_F = {o.name: il_yuz(o.data) for o in objs}
    agac = BVHTree.FromPolygons([tuple(v) for v in IL_F['solid'][0].reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(IL_F['solid'][0]))])
    isin = [Vector((math.cos(i * 2.399963) * math.sqrt(1 - h * h), h, math.sin(i * 2.399963) * math.sqrt(1 - h * h))) for i in range(48) for h in [1 - (2 * i + 1) / 48]]

    IL_ORN = ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8))
    IL_SIK = [((i + 1 / 3) / 9, (j + 1 / 3) / 9, 1 - (i + j + 2 / 3) / 9) for i in range(9) for j in range(9 - i)]

    def il_acik(p, n, orn=IL_ORN):
        # Yüzün örnek noktalarından yarım küreye ışınlar: 1,5 m içinde hiçbir yere kaçamayan yüz görünmez
        n, en = Vector(n), 0
        yon = [d for d in isin if d.dot(n) > 0.15]
        for w in orn:
            q = Vector(p[0] * w[0] + p[1] * w[1] + p[2] * w[2]) + n * 0.004
            en = max(en, sum(agac.ray_cast(q, d, 1.5)[0] is None for d in yon) / len(yon))
            if en > 0.12:
                break
        return en

    def il_yay(u_, oran):
        # Profil boyunca yol (veter = 1): hücum kenarında kavis boyu
        dh = np.diff(il_cru(IL_KU) * oran)
        s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(IL_KU), dh))])
        return np.interp(u_, IL_KU, s_)

    def il_ac(kod, Q):
        # Yüz sınıfına göre köşelerin düzlemdeki yeri (m)
        x_, y_, z_ = Q[..., 0], Q[..., 1], Q[..., 2]
        a = np.abs(x_)
        out = np.zeros(Q.shape[:2] + (2,))
        _, fi, r_ = il_elips(x_, y_, z_)
        xn = a - il_px(z_)
        mn = np.interp(z_, IL_POD[:, 0], IL_POD[:, 4])
        rn = np.interp(z_, IL_POD[:, 0], IL_POD[:, 1] * 0.5 + (IL_POD[:, 2] - IL_POD[:, 3]) * 0.25)
        fn = np.arctan2(y_ - mn, np.abs(xn))
        uk, _, _, zk, ck = il_kanat(a, z_)
        uy, _, _, zy, cy = il_yatay(a, z_)
        zf, zg = np.interp(y_, IL_FIN[:, 0], IL_FIN[:, 1]), np.interp(y_, IL_FIN[:, 0], IL_FIN[:, 2])
        uf = np.clip((zf - z_) / (zf - zg), 0, 1)
        ty = zy - cy * il_yay(uy, 0.055)
        for t, (U, V) in {1: (z_, np.sign(x_) * (math.pi / 2 - fi) * r_), 2: (z_, np.sign(x_) * (math.pi / 2 + fi) * r_), 3: (z_, fi * r_), 4: (z_, fi * r_), 5: (z_, fn * rn), 6: (z_, fn * rn),
                          7: (z_, np.sign(xn) * (math.pi / 2 - fn) * rn), 8: (z_, np.sign(xn) * (math.pi / 2 + fn) * rn), 9: (zk - ck * il_yay(uk, 0.053), a),
                          10: (ty * 0.9197 + a * 0.3927, a * 0.9197 - ty * 0.3927), 11: (zf - (zf - zg) * il_yay(uf, 0.05), y_), 12: (z_, y_ - a), 13: (z_, -y_ - a)}.items():
            m = kod == t
            out[m] = np.stack([U[m], V[m]], -1)
        return out

    IL_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name[-1] == 'R' and o.name not in ('solid', 'j:bayR')} | {'j:kapak2N': 'j:kapakN'}
    IL_CIFT = {r_: l_ for r_, l_ in IL_CIFT.items() if any(o.name == l_ for o in objs)}
    if 'j:takimRD' in IL_F:
        IL_CIFT['j:takimRD'] = 'j:takimLD'
    if 'j:flapDR' in IL_F:
        IL_CIFT['j:flapDR'] = 'j:flapDL'
    il_uv, il_ada, il_sabit = {}, [], []
    for o in objs:
        me, (P, nn, A) = o.data, IL_F[o.name]
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2).astype(np.float64)
        il_uv[o.name] = uv
        if o.name in IL_CIFT:
            continue
        c = P.mean(1)
        cx, cy_, cz_ = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        ac = np.array([il_acik(p, n) for p, n in zip(P, nn)])
        gizli = (ac < 0.04) * 1 + (ac < 0.12)
        kod, seg, ag = np.zeros(len(A), np.int64), np.zeros(len(A), np.int64), np.full(len(A), 0.95)
        if o.name == 'solid':
            q_, fi, _ = il_elips(c[:, 0], cy_, cz_)
            _, mk, hk, zk, ck = il_kanat(cx, cz_)
            _, my_, hy_, zy, cy = il_yatay(cx, cz_)
            knt = (cx > 0.7) & (cx < 10.6) & (np.abs(cy_ - mk) < hk + 0.02) & (cz_ < zk + 0.02) & (cz_ > zk - ck - 0.01) & ((np.abs(nn[:, 1]) > 0.35) | (cz_ > zk - 0.12))
            yty = (cx > 0.3) & (cx < 3.8) & (cz_ < -5.5) & (np.abs(cy_ - my_) < hy_ + 0.02) & ((np.abs(nn[:, 1]) > 0.35) | (cz_ > zy - 0.1))
            zf = np.interp(cy_, IL_FIN[:, 0], IL_FIN[:, 1])
            fin_ = (cx < 0.165) & (cy_ > 0.66) & (cy_ < 4.28) & (cz_ < zf + 0.02) & (cz_ > np.interp(cy_, IL_FIN[:, 0], IL_FIN[:, 2]) - 0.02) & ((np.abs(nn[:, 0]) > 0.35) | (cz_ > zf - 0.1)) & ~((cy_ < 1.3) & (cx > 0.13))
            nas = (cx > 2.5) & (cx < 4.35) & (cz_ < 3.56) & ~knt & (np.abs(np.hypot((cx - il_px(cz_)) / np.interp(cz_, IL_POD[:, 0], IL_POD[:, 1]), 0) - 0.5) < 0.6)
            qn, fn, _ = il_elips(cx - il_px(cz_), cy_, cz_, IL_POD)
            nas &= (qn > 0.965) & (qn < 1.13)
            co_, lv_ = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32)
            me.vertices.foreach_get('co', co_)
            me.loops.foreach_get('vertex_index', lv_)
            kap_ = il_kaplama(co_.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1], lv_)
            print('IL28 KAPLAMA yüz', int(kap_.sum()), 'alan', round(float(A[kap_].sum()), 3))
            knt &= ~kap_
            gizli = np.where(kap_, 0, gizli)
            # Kaplamanın altına giren kanat ve gövde yüzleri: ucu dışarıda kalan yüz tam boyda (seyrek örnekle gizli sayılıp koyu, iri pikselli kalıyordu)
            uc_ = np.flatnonzero((gizli > 0) & (np.abs(P[..., 0]).min(1) < 1.3) & (np.abs(P[..., 0]).max(1) > 0.35) & (cz_ > -4.2) & (cz_ < 1.8) & (P[..., 1].max(1) > 0) & (P[..., 1].min(1) < 0.8))
            for f_ in uc_:
                if il_acik(P[f_], nn[f_], IL_SIK) > 0.12:
                    gizli[f_] = 0
            print('IL28 KAPLAMA altı', len(uc_), 'açılan', int((gizli[uc_] == 0).sum()))
            gov_ = (cx < 0.88) & (np.abs(q_ - 1) < 0.025) & (cz_ < 7.12) & (cz_ > -8.3) & ~knt & ~yty & ~fin_ & ~kap_
            kod = np.where(gov_, np.where(fi > 0.84, 1, np.where(fi < -0.8, 2, np.where(c[:, 0] > 0, 3, 4))), kod)
            kod = np.where(nas, np.where(fn > 0.95, 7, np.where(fn < -0.95, 8, np.where(cx > il_px(cz_), 5, 6))), kod)
            kod = np.where(kap_, np.where(cy_ > il_kok_y(cz_), 12, 13), np.where(knt, 9, np.where(yty, 10, np.where(fin_, 11, kod))))
            seg = np.where(gov_, np.digitize(cz_, [-5.6, 1.41]), np.where(nas, np.digitize(cz_, [-1.035]), 0))
            alt = nn[:, 1] < 0
            seg = seg + 10 * np.where(knt | yty, alt * 1 + 2 * (c[:, 0] < 0), np.where(fin_ | kap_, (c[:, 0] < 0) * 1, 0)) + 40 * (c[:, 0] < 0) * (kod == 0)
            # Görünen yere daha çok piksel: gövdenin yanları ve burnu, dikey kuyruk, naselin dışı
            ag = np.select([kod == 1, kod == 2, (kod == 3) | (kod == 4), kod == 5, kod == 6, kod == 7, kod == 8, kod == 9, kod == 10, kod == 11],
                           [0.96, 0.84, np.where(cz_ > 1.41, 1.12, 1.06), 1.06, 0.9, 0.92, 0.84, np.where(alt, 0.78, 0.97), np.where(alt, 0.8, 0.95), 1.06], np.where(cx > 2.5, 0.9, 1.05))
            il_kop = (c[:, 0] < 0) & ((cx > 2.3) & ~(knt & ~alt) & (cx < 4.4) & (cz_ > -4.2) | (knt & alt) | yty)
            IL_ASL = (c[:, 0] > 0) & ((cx > 2.3) & ~(knt & ~alt) & (cx < 4.4) & (cz_ > -4.2) | (knt & alt) | yty)
            print('IL28 YÜZ', {k_: round(float(A[kod == k_].sum()), 1) for k_ in np.unique(kod)}, 'ortak', round(float(A[il_kop].sum()), 1), round(float(A[IL_ASL].sum()), 1))
        elif o.name == 'j:rudder':
            ag[:] = 1.04
        elif o.name.startswith(('j:kapak', 'j:takim', 'j:bay', 'j:ortu')):
            ag[:] = 0.85
        m = kod > 0
        uv[m] = il_ac(kod, P)[m]
        sinif = kod + 100 * seg + 5000 * gizli
        if o.name == 'solid':
            sinif = sinif + 50000 * il_kop
        uv += (np.unique(sinif, return_inverse=True)[1].reshape(-1) * 40.0)[:, None, None] * np.array([1.0, 0.0])
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
        me.update()
        for ada in mesh_utils.mesh_linked_uv_islands(me):
            ada = np.array(ada)
            if o.name == 'solid' and il_kop[ada[0]]:
                continue
            q, X, a_ = uv[ada].reshape(-1, 2), P[ada].reshape(-1, 3), A[ada] + 1e-12
            c_, dik_mi = q.mean(0), True
            if kod[ada[0]] == 0:
                # smart_project adası: gerçek boya getirilir, boyuna eksen doku eksenine çevrilir
                n_ = np.average(nn[ada], axis=0, weights=a_)
                X = X - X.mean(0)
                yn = np.array([0.427, 0, -1.0]) if o.name.startswith('j:elev') else np.array([-0.1675, 0, -1.0]) if o.name.startswith(('j:flap', 'j:ail')) else np.array([0, 0, 1.0]) if abs(n_[2]) < 0.85 else np.array([1.0, 0, 0])
                d = yn @ np.linalg.lstsq(X, q - c_, rcond=None)[0]
                sap = (math.degrees(math.atan2(d[1], d[0])) + 45) % 90 - 45
                dik_mi = a_.sum() > 0.004 and gizli[ada[0]] < 2
                ca, sa = math.cos(math.radians(-sap * dik_mi)), math.sin(math.radians(-sap * dik_mi))
                e1, e2 = uv[ada][:, 1] - uv[ada][:, 0], uv[ada][:, 2] - uv[ada][:, 0]
                au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
                q = (q - c_) @ np.array([[ca, sa], [-sa, ca]]) * math.sqrt(a_.sum() / max(au, 1e-12))
            else:
                q = q - c_
            # İnce uzun ada (hücum kenarı, dikme) kendi boyunca döner: eğik duran ince şerit kareyi boşa harcıyordu
            ge_ = np.ptp((q - q.mean(0)) @ np.linalg.svd(q - q.mean(0), full_matrices=False)[2].T, axis=0)
            dik_mi &= bool(ge_[1] > 0.09 or ge_[0] < 0.4)
            uv[ada] = q.reshape(-1, 3, 2) * float((ag[ada] * a_).sum() / a_.sum()) * (1.0, 0.6, 0.2)[gizli[ada[0]]]
            il_ada.append((o.name, ada))
            il_sabit.append(dik_mi)
        print('YERLEŞİM', o.name, 'yüz', len(P), 'gizli', round(float(A[gizli == 2].sum()), 2), 'yarı', round(float(A[gizli == 1].sum()), 2), '/', round(float(A.sum()), 2))
    print('ADA', len(il_ada))
    for (ad_, ada), q in zip(il_ada, uv_paket.paketle([il_uv[a_][i_] for a_, i_ in il_ada], il_sabit)):
        il_uv[ad_][ada] = q

    def il_esle(ad, PL, PR, uvl):
        # Aynadaki eş yüzün köşeleri; bire bir eşi olmayan yüz en yakın yüzden alır
        PR = PR * [-1, 1, 1]
        uvr = np.empty((len(PR), 3, 2))
        k_ = lambda v: tuple(np.round(v / 4e-4).astype(int).tolist())
        dz = {tuple(sorted(k_(v) for v in PL[f])): f for f in range(len(PL))}
        yok = 0
        for f in range(len(PR)):
            b_ = dz.get(tuple(sorted(k_(v) for v in PR[f])))
            if b_ is None:
                yok += 1
                b_ = int(np.abs(np.sort(PL, 1) - np.sort(PR[f], 0)[None]).sum((1, 2)).argmin())
            for t_ in range(3):
                uvr[f, t_] = uvl[b_][np.argmin(np.linalg.norm(PL[b_] - PR[f, t_], axis=1))]
        print('ORTAK DOKU', ad, 'yüz', len(PR), 'eşi yaklaşık', yok)
        return uvr

    for sag_, sol_ in IL_CIFT.items():
        il_uv[sag_][:] = il_esle(sag_, IL_F[sol_][0], IL_F[sag_][0], il_uv[sol_])
    il_uv['solid'][il_kop] = il_esle('solid', IL_F['solid'][0][IL_ASL], IL_F['solid'][0][il_kop], il_uv['solid'][IL_ASL])
    for o in objs:
        o.data.uv_layers.active.data.foreach_set('uv', il_uv[o.name].reshape(-1).astype(np.float32))
        o.data.update()
    if os.environ.get('IL_DUR'):
        U_ = np.concatenate([il_uv[o.name] for o in objs])
        S_ = np.concatenate([IL_F[o.name][2] for o in objs])
        al = np.abs(np.cross(U_[:, 1] - U_[:, 0], U_[:, 2] - U_[:, 0])) / 2
        print('PIKSEL mm (2K)', np.round(np.percentile(np.sqrt(S_ / np.maximum(al, 1e-12))[al > 1e-7] / 2048 * 1000, [5, 25, 50, 75, 95]), 2), 'doluluk', round(float(sum(np.abs(np.cross(il_uv[a_][i_][:, 1] - il_uv[a_][i_][:, 0], il_uv[a_][i_][:, 2] - il_uv[a_][i_][:, 0])).sum() / 2 for a_, i_ in il_ada)), 3))
        with open(os.environ['IL_DUR'], 'w') as fo:
            fo.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" width="1400" height="1400"><rect width="1" height="1" fill="#111"/>')
            for n_, (a_, i_) in enumerate(il_ada):
                fo.write(f'<path fill="hsl({n_ * 47 % 360} 60% 55%)" stroke="#000" stroke-width="0.0003" d="' + ''.join('M' + 'L'.join(f'{p[0]:.4f} {1 - p[1]:.4f}' for p in t) + 'Z' for t in il_uv[a_][i_]) + '"/>')
            fo.write('</svg>')
        sys.stdout.flush()
        os._exit(0)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')  # seçim boş: doku.py'nin kendi paketlemesi bir şey değiştirmez

if ADIM == 'bolge':
    class IL:
        """Bir yüzün pikselleri, u'ya göre sıralı tek boyutlu dizilerde (4096² dizide yüzlerce işlem yerine). u = z, v = yandan y / üstten x / çevre
        boyu; s: izdüşüm düzleminden yüzeye ölçek; w: dik çizgide perçin koordinatı (çevre boyu)."""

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
            self.p[j] = np.maximum(self.p[j], kir * np.clip(2.7 - q / (r * RW * 0.61), 0, 1))

        def cizgi(self, pts, k=1.0, gen=1.0, per=0, offs=(-0.017, 0.017), vida=0, voff=(-0.02,), kir=1.0):
            for a, b in zip(pts[:-1], pts[1:]):
                j, d, al, m = self.dogru(a, b)
                if k:
                    self.oluk(j, seam(d, 0.0028 * gen) * m, k)
                for o in (offs if per else ()):
                    self.nokta(j, np.mod(al, per) - per / 2, np.where(m, d - o, 9), 0.0026, kir=0.88 * kir)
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

        def kapak(self, sk, k=1.0, gen=1.0, vida=0.0, ic=0.018, r=0.0036, kir=0.5):
            j, sd, al, yb = self.sekil(sk)
            if k:
                self.oluk(j, seam(sd, 0.0027 * gen), k)
            if vida:
                n = np.maximum(np.rint(2 * yb / vida), 1)
                p = 2 * yb / n
                self.nokta(j, np.mod(al + yb, p) - p / 2, sd + ic, r, 1.0, kir)

    def il_yuzler(x_, y_, z_, nx_, ny_, nz_, gov, kan, yat, dik, nas, kab, kpk, tar):
        """Yüzler: YL/YR gövde yanı, GL/GR gövde çevresi (çerçeve; v = y), PL/PR gövde çevresi (kiriş; v = en geniş yerden yukarı yay boyu), T sırt,
        B karın, WU/WL kanat, SU/SL yatay kuyruk, FL/FR dikey kuyruk, ND/NI naselin dışı ve içi, NG naselin çevresi, NP (v = yay boyu, dışı artı),
        NT/NB naselin üstü ve altı (v = eksenden dışa), CL/CR kabin ve kaporta yanı, CT üstü, CA arka yüzü (u = x), D kapakların dış yüzü, A taret."""
        ax_, s_ = np.abs(x_), np.sign(x_)
        qe_, fi, r_ = il_elips(x_, y_, z_)
        gk = gov & (qe_ < 1.02)  # asıl gövde: kanopi, kaporta ve radar kubbesi dışında
        cev = (fi * r_).astype(np.float32)
        xn = ax_ - il_px(z_)
        fn = np.arctan2(y_ - np.interp(z_, IL_POD[:, 0], IL_POD[:, 4]), np.abs(xn))
        rn = np.interp(z_, IL_POD[:, 0], IL_POD[:, 1] * 0.5 + (IL_POD[:, 2] - IL_POD[:, 3]) * 0.25)
        cn, nd = (fn * rn).astype(np.float32), nx_ * s_ * np.sign(xn)
        out = {}
        for ad, m in (('L', x_ > 0), ('R', x_ < 0)):
            out['Y' + ad] = IL(gov & m & (np.abs(nx_) > 0.2), z_, y_, nx_, cev)
            out['G' + ad] = IL(gk & m, z_, y_, None, cev)
            out['P' + ad] = IL(gk & m, z_, cev)
            out['F' + ad] = IL(dik & m & (np.abs(nx_) > 0.3), z_, y_, nx_)
            out['C' + ad] = IL(kab & m & (np.abs(nx_) > 0.3), z_, y_, nx_)
        out['T'] = IL(gk & (ny_ > 0.2), z_, x_, ny_)
        out['B'] = IL(gk & (ny_ < -0.2), z_, x_, ny_)
        out['CT'] = IL(kab & (ny_ > 0.3), z_, x_, ny_)
        out['CA'] = IL(kab & (nz_ < -0.5), x_, y_, nz_)
        out['WU'], out['WL'] = IL(kan & (ny_ > 0.02), z_, ax_, ny_), IL(kan & (ny_ < -0.02), z_, ax_, ny_)
        out['SU'], out['SL'] = IL(yat & (ny_ > 0.02), z_, ax_, ny_), IL(yat & (ny_ < -0.02), z_, ax_, ny_)
        out['ND'], out['NI'] = IL(nas & (xn > 0) & (nd > 0.2), z_, y_, nx_, cn), IL(nas & (xn < 0) & (nd > 0.2), z_, y_, nx_, cn)
        out['NG'], out['NP'] = IL(nas, z_, y_, None, cn), IL(nas, z_, np.where(xn > 0, cn, cn - 3).astype(np.float32))
        out['NT'], out['NB'] = IL(nas & (ny_ > 0.2), z_, xn, ny_), IL(nas & (ny_ < -0.2), z_, xn, ny_)
        out['D'] = IL(kpk & (np.abs(nx_) > 0.25), z_, y_, nx_)
        out['A'] = IL(tar, x_, np.arctan2(y_ + 0.075, -(z_ + 8.457)) * 0.557)
        return out

    def il_yuz_ad(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'P': ('PL', 'PR'), 'F': ('FL', 'FR'), 'C': ('CL', 'CR'), 'N': ('ND', 'NI'), 'W': ('WU', 'WL'), 'S': ('SU', 'SL')}.get(ad, (ad,))

    # ---------------------------------------------------------------- bölgeler: yüzey işlevlerinden
    p5_ = pid == 5
    _, _m, _h, _zl, _c = il_kanat(ax, z)
    KAN_ = solid & (ax > 0.64) & (ax < 10.72) & (np.abs(y - _m) < _h + 0.02) & (z < _zl + 0.02) & (z > _zl - _c - 0.5 * np.clip((1.0 - ax) / 0.3, 0, 1) - 0.02)
    KAN_ |= flp | ail | (solid & (ax > 9.3) & (z < 3) & (y > 0.2) & (y < 0.62))
    _, _m, _h, _zl, _c = il_yatay(ax, z)
    YAT_ = (solid & (ax > 0.3) & (z < -5.5) & (np.abs(y - _m) < _h + 0.02) & (z < _zl + 0.02)) | elev | (solid & (ax > 1.2) & (z < -5.5))
    DIK_ = (solid & (ax < 0.17) & (y > np.interp(z, [-7.46, -6.2, -5.4, -5.0, -4.5, -4.2, -3.9], [1.17, 1.2, 1.185, 1.085, 0.78, 0.68, 0.66])) & (y < 4.4) & (z < -3.95) & (z > -9.9)) | rud
    TAR_ = p5_ & (np.sqrt(x * x + (y + 0.075) ** 2 + (z + 8.457) ** 2) < 0.62) & (z < -7.85)
    KPK_ = p5_ & (((ax > 2.4) & (ax < 4.4) & (y < -0.55) & (((ax > 4.075) & (z > 0.02)) | ((ax < 2.7) & (z > 0.02)) | ((ax < 3.25) & (z < -0.02) & (y < -1.02) & (z > -0.75)))) | ((ax > 0.27) & (ax < 0.34) & (z > 4.7) & (z < 5.75) & (y < -0.8)) | ((z > 6.55) & (z < 6.66)))
    NAS_ = (solid | p5_) & (ax > 2.3) & (ax < 4.6) & ~KAN_ & ~YAT_ & ~KPK_
    _q, _, _ = il_elips(x, y, z)
    KAB_ = solid & (ax < 0.46) & (z < -3.88) & (z > -8.75) & (y > 0.3) & (_q > 1.012) & ~DIK_ & ~YAT_
    # Kanat kökünün kaplaması: yüzleri kendi doku yerlerinden işaretlenir (gövde bölgesinde, çizgisiz)
    KAPLAMA = np.zeros((RES, RES), bool)
    me_ = next(o_ for o_ in objs if o_.name == 'solid').data
    co_, lv_, uv_ = np.empty(len(me_.vertices) * 3), np.empty(len(me_.loops), np.int32), np.empty(len(me_.loops) * 2, np.float32)
    me_.vertices.foreach_get('co', co_)
    me_.loops.foreach_get('vertex_index', lv_)
    me_.uv_layers.active.data.foreach_get('uv', uv_)
    co_ = co_.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1]
    for q_ in uv_.reshape(-1, 3, 2)[il_kaplama(co_, lv_)].astype(np.float64) * RES:
        i0, i1 = np.clip(np.floor(q_.min(0)).astype(int) - 2, 0, RES), np.clip(np.ceil(q_.max(0)).astype(int) + 2, 0, RES)
        d_ = (q_[1, 0] - q_[0, 0]) * (q_[2, 1] - q_[0, 1]) - (q_[2, 0] - q_[0, 0]) * (q_[1, 1] - q_[0, 1])
        if (i1 <= i0).any() or abs(d_) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(i0[0], i1[0]) + 0.5, np.arange(i0[1], i1[1]) + 0.5)
        ic = np.ones(gx.shape, bool)
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):  # kenardan 2 piksel dışarı taşar
            e_ = q_[b_] - q_[a_]
            ic &= np.sign(d_) * (e_[0] * (gy - q_[a_, 1]) - e_[1] * (gx - q_[a_, 0])) > -2 * np.hypot(*e_)
        KAPLAMA[i0[1]:i1[1], i0[0]:i1[0]] |= ic
    KAPLAMA &= cover & (ax > 0.35) & (ax < 1.25) & (z < 1.15) & (z > -3.6)
    print('IL28 KAPLAMA piksel', int(KAPLAMA.sum()))
    KAN_ &= ~KAPLAMA
    GOV_ = (solid | p5_) & ~(KAN_ | YAT_ | DIK_ | TAR_ | KPK_ | NAS_ | KAB_)
    il_m = dict(gov=GOV_, kan=KAN_, yat=YAT_, dik=DIK_, nas=NAS_, kab=KAB_, kpk=KPK_, tar=TAR_)
    tailplane, fin, fus = YAT_ & solid, DIK_ & solid, (GOV_ | KAB_) & solid
    print('BÖLGE', {a_: round(float(m_.sum()) / cover.sum(), 3) for a_, m_ in il_m.items()})
    del _m, _h, _zl, _c, _q

    # ---------------------------------------------------------------- yerler
    IL_CIZ, IL_KAP = [], []

    def c_(yuz, pts, **k):
        IL_CIZ.append((yuz, pts, k))

    def dik_(yuz, zs, a, b, p=0.036, **k):
        # Yalnız perçin: çerçeve sıraları
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **{'kir': 0.62, **k})

    def yat_(yuz, vs, a, b, p=0.04, **k):
        # Yalnız perçin: kiriş sıraları
        for v_ in vs:
            c_(yuz, [(a, v_), (b, v_)], k=0, per=p, offs=(0.0,), **{'kir': 0.62, **k})

    def kap(yuz, sk, ton=0.0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı
        IL_KAP.append((yuz, sk, ton, k))

    def ara_(a, b, n):
        # a ile b arasında eşit aralıklı n − 1 iç nokta
        return [a + (b - a) * i / n for i in range(1, n)]

    # ---- Gövde: çevre dikişleri (camlı burnun arkası, kokpit, ana kesimler, kuyruk), aralarında çerçeve ve kiriş perçinleri
    c_('G', [(7.085, 0.7), (7.085, -0.8)], per=0.034, offs=(-0.018,))
    for z_ in (4.43, 2.83, 1.41, 0.06, -1.87, -3.72):
        c_('G', [(z_, 0.9), (z_, -1.0)], per=0.034)
    c_('G', [(-5.66, 0.7), (-5.652, 0.517), (-5.605, 0.11), (-5.573, -0.53), (-5.601, -0.95)], per=0.034)
    c_('G', [(-6.91, 0.7), (-6.909, 0.481), (-6.785, -0.079), (-6.704, -0.501), (-6.72, -0.9)], per=0.034)
    c_('G', [(-7.56, 0.7), (-7.56, 0.3)], per=0.034, offs=(0.018,))
    dik_('G', [6.914, 6.667, 6.464, 6.279, 6.097, 5.9, 5.687, 5.475, 5.263, 5.083], 0.8, -0.95)
    for a, b, n in ((4.43, 2.83, 8), (2.83, 1.41, 7), (1.41, 0.06, 7), (0.06, -1.87, 9), (-1.87, -3.72, 9)):
        dik_('G', ara_(a, b, n), 0.9, -1.0)
    dik_('G', [-3.95, -4.19, -4.44, -4.687, -4.949, -5.195, -5.42, -5.809, -6.085, -6.311, -6.546, -7.036, -7.256, -7.511, -7.818, -8.043], 0.8, -0.95)
    # Kirişler: en geniş yerden yukarı ve aşağı 16 cm arayla
    yat_('P', [0.0, 0.16, 0.32, 0.48, 0.80, 0.96, 1.12, 1.28], 7.08, -3.7)
    yat_('P', [-0.16, -0.32, -0.64, -0.80, -0.96, -1.12, -1.28], 7.08, 4.6)
    yat_('P', [-0.16, -0.32, -0.48, -0.80, -0.96], 4.43, -5.6)
    yat_('P', [0.1, 0.24, 0.52, 0.66], -3.72, -8.2)
    yat_('P', [-0.07, -0.22, -0.55, -0.70, -0.85, -1.0], -5.6, -8.2)
    # Boyuna dikişler: burun kapağının üst çizgisi, kokpitin altındaki eğik çerçeve, ana ve alt dikiş, arka gövde
    c_('Y', [(7.4, 0.388), (6.819, 0.463), (6.179, 0.492), (5.429, 0.519), (5.446, 0.66)], per=0.036)
    c_('Y', [(5.446, 0.594), (4.799, 0.597), (4.825, 0.375), (4.868, 0.178), (4.924, -0.068), (4.99, -0.2)], per=0.034)
    c_('Y', [(4.825, 0.375), (4.431, 0.377), (2.0, 0.40)], per=0.038)
    c_('Y', [(7.102, -0.414), (6.396, -0.403), (5.83, -0.387), (5.469, -0.32), (4.99, -0.2), (4.43, -0.201), (2.83, -0.21)], per=0.034)
    c_('Y', [(7.578, -0.493), (7.162, -0.61), (6.774, -0.691), (6.396, -0.734), (5.781, -0.829), (5.25, -0.875)], per=0.034)
    for z0_, y0_, z1_, y1_ in ((6.367, -0.405, 6.41, -0.735), (5.469, -0.329, 5.473, -0.85), (4.977, -0.57, 4.991, -0.888), (4.818, -0.587, 4.87, -0.902)):
        c_('Y', [(z0_, y0_), (z1_, y1_)], per=0.034)
    c_('P', [(4.43, 0.64), (-3.95, 0.62)], per=0.036)
    c_('P', [(2.83, -0.64), (-5.6, -0.62)], per=0.036)
    c_('Y', [(-3.72, 0.31), (-4.729, 0.265), (-5.625, 0.252), (-6.827, 0.207), (-8.3, 0.18)], per=0.036)
    c_('Y', [(-3.72, -0.34), (-4.7, -0.449), (-5.527, -0.457), (-6.698, -0.491), (-8.45, -0.497)], per=0.034, gen=1.15)
    c_('Y', [(-6.995, -0.7), (-7.224, -0.6), (-7.627, -0.578), (-7.949, -0.648), (-8.0, -0.74)], per=0.03, offs=(-0.014,))
    # Karın: bomba bölmesinin çevresi, radomun önü ve arkası, orta çizgi
    for x_ in (0.53, -0.53):
        c_('B', [(1.7, x_), (-2.6, x_)], per=0.034, offs=(-0.016, 0.016))
    c_('B', [(1.67, 0.6), (1.67, -0.6)], per=0.034)
    c_('B', [(-2.57, 0.6), (-2.57, -0.6)], per=0.034)
    c_('B', [(-2.57, 0), (-8.0, 0)], per=0.036)
    yat_('B', [0.27, -0.27], -2.6, -8.0)
    dik_('B', ara_(1.6, -2.5, 14), 0.47, -0.47, 0.034)
    yat_('B', [0.16, -0.16, 0.32, -0.32], 1.58, -2.48, 0.036)

    # ---- Dikey kuyruk: kiriş, dümenin ön kirişi, yatay dikişler; çapraz perçin sıraları 'dikis' adımında
    c_('F', [(-5.4, 0.98), (-5.751, 1.343), (-6.392, 2.007), (-7.148, 2.769), (-7.879, 3.491), (-8.585, 4.213)], k=0.8, per=0.034, offs=(-0.02,), kir=0.6)
    c_('F', [(-7.642, 1.511), (-8.416, 2.513), (-8.987, 3.391), (-9.52, 4.2)], k=0.35, per=0.034, offs=(0.018,), kir=0.6)
    c_('F', [(-7.25, 1.27), (-7.96, 2.3), (-8.86, 3.59), (-9.29, 4.2)], k=0, per=0.034, offs=(-0.018,), kir=0.5)
    c_('F', [(-8.02, 4.09), (-9.3, 4.09)], k=0.6, per=0.036, offs=(0.016,), kir=0.7)
    c_('F', [(-4.93, 1.16), (-5.23, 1.20), (-5.70, 1.283), (-6.55, 1.283)], k=0.7, per=0.034, offs=(-0.014,), kir=0.7)
    c_('F', [(-8.0, 1.23), (-8.302, 1.75), (-8.696, 2.43), (-8.78, 2.43)], k=0.8)  # trim kanadı
    c_('F', [(float(np.interp(y_, IL_FIN[:, 0], IL_FIN[:, 1])) - 0.085, y_) for y_ in (1.3, 1.9, 2.45, 3.0, 3.5, 4.05)], k=0, per=0.034, offs=(0.0,), kir=0.55)
    kap('F', ('k', -8.52, -8.14, 3.23, 3.75, 0.05), 0.0, vida=0.05, ic=0.014, r=0.003)
    kap('F', ('c', [(-7.894, 3.175), (-8.023, 3.299), (-8.129, 3.172), (-8.003, 3.045)]), 0.05, vida=0.05, ic=0.014, r=0.003)
    kap('FL', ('k', -8.245, -8.165, 3.28, 3.70, 0.012), -0.04, k=0.8)
    kap('FR', ('k', -8.495, -8.415, 3.28, 3.70, 0.012), -0.04, k=0.8)

    # ---- Kuyruk kaportası ve nişancı kabini
    c_('C', [(-4.3, 0.75), (-5.026, 1.10), (-5.4, 1.15), (-6.0, 1.165), (-6.9, 1.155), (-7.44, 1.14)], per=0.034, offs=(-0.018,))
    c_('C', [(-4.9, 1.06), (-5.202, 1.067), (-5.688, 0.945), (-6.194, 0.861), (-6.215, 0.914), (-6.936, 0.952), (-7.449, 1.009)], k=0.45, per=0.03, offs=(0.0,))
    c_('C', [(-4.921, 1.046), (-4.865, 0.62)], per=0.034)
    c_('C', [(-5.668, 1.0), (-5.647, 0.54)], per=0.034)
    c_('C', [(-6.975, 0.98), (-6.903, 0.498)], per=0.034)
    c_('C', [(-4.1, 0.70), (-4.86, 0.632), (-5.666, 0.635), (-6.246, 0.599), (-6.904, 0.504)], per=0.034, offs=(0.018,))
    c_('C', [(-6.905, 0.558), (-7.066, 0.558), (-7.121, 0.794), (-7.23, 0.861), (-7.44, 0.869)], per=0, k=1.2)
    c_('C', [(-7.447, 1.1), (-7.43, 0.54)], per=0.034, offs=(0.018,), k=1.1)
    c_('C', [(-6.91, 0.491), (-7.475, 0.517), (-8.55, 0.473)], per=0.034, offs=(-0.017,))
    c_('C', [(-8.073, 0.487), (-8.063, 0.333)], per=0.034)
    dik_('C', [-4.4, -4.63, -5.12, -5.9, -6.13, -6.42, -6.66], 1.15, 0.6)
    yat_('C', [0.80, 0.70], -5.0, -5.6)
    kap('CL', ('k', -5.638, -5.282, 0.72, 1.01, 0.03), 0.03, vida=0.045, ic=0.014, r=0.003)
    kap('CL', ('k', -6.906, -6.365, 0.69, 0.93, 0.03), -0.02, vida=0.05, ic=0.014, r=0.003)
    kap('CR', ('k', -6.91, -6.39, 0.674, 0.917, 0.03), 0.02, vida=0.05, ic=0.014, r=0.003)
    kap('C', ('d', -7.29, 0.78, 0.034), -0.3, k=1.3)

    # ---- Kanat: üç boyuna dikiş (ön, orta, arka kiriş), menteşe şeridi, uçuş yönünde ekler, aralarda sık kiriş perçinleri
    IL_ON = [(0.11, 0.7), (0.23, 1.27), (0.27, 3.91), (0.30, 6.06), (0.28, 10.5)]
    IL_OR = [(-0.63, 0.7), (-0.62, 1.23), (-0.48, 3.85), (-0.30, 6.59), (-0.04, 10.5)]
    IL_AR = [(-1.43, 0.7), (-1.40, 1.22), (-1.25, 2.87), (-1.08, 4.1), (-0.96, 5.33), (-0.85, 6.57), (-0.76, 7.81), (-0.63, 9.07), (-0.47, 10.5)]
    il_h = lambda a: -2.604 + 0.1675 * a  # menteşe çizgisi
    c_('W', IL_ON, per=0.034)
    c_('W', IL_OR, per=0.034)
    c_('W', IL_AR, per=0.034, offs=(-0.018, 0.018, 0.045))
    c_('W', [(il_h(0.95) + 0.10, 0.95), (il_h(10.5) + 0.10, 10.5)], per=0.036, offs=(0.018,))
    c_('W', [(il_h(0.95) + 0.03, 0.95), (il_h(10.5) + 0.03, 10.5)], k=0, per=0.036, offs=(0.0,))
    il_k = lambda P_, a: float(np.interp(a, [p_[1] for p_ in P_], [p_[0] for p_ in P_]))
    for a_ in (6.58, 3.86):
        c_('W', [(0.84, a_), (il_h(a_) + 0.1, a_)], per=0.034)
    c_('W', [(0.75, 1.235), (il_h(1.235) + 0.1, 1.235)], per=0.034, offs=(-0.024, 0.024), k=1.1)
    for a_ in [1.46, 1.90, 2.34, 2.83, 4.58, 5.04, 5.48, 6.0, 7.05, 7.55, 8.05, 8.55, 9.05, 9.55, 10.05]:
        dik_2 = [(il_k(IL_AR, a_), a_), (il_h(a_) + 0.1, a_)]
        c_('W', dik_2, k=0.55, per=0.034, offs=(-0.014, 0.014), kir=0.7)
    for n_, a_ in enumerate(np.arange(0.95, 10.5, 0.3)):
        c_('W', [(0.85, float(a_)), (il_k(IL_ON, a_), float(a_))], k=0, per=0.034, offs=(0.0,), kir=0.5)
        if n_ % 2 and abs(a_ - 6.58) > 0.15 and abs(a_ - 3.86) > 0.15 and abs(a_ - 1.235) > 0.15:
            c_('W', [(il_k(IL_ON, a_), float(a_)), (il_k(IL_AR, a_), float(a_))], k=0, per=0.034, offs=(0.0,), kir=0.5)
    for P_, Q_, n_ in ((IL_ON, IL_OR, 8), (IL_OR, IL_AR, 7)):
        for i_ in range(1, n_):
            c_('W', [(il_k(P_, a_) + (il_k(Q_, a_) - il_k(P_, a_)) * i_ / n_, a_) for a_ in (0.75, 1.25, 2.9, 4.1, 6.3, 10.5)], k=0, per=0.036, offs=(0.0,), kir=0.42)
    c_('WU', [(0.80, 3.90), (0.77, 3.87), (0.50, 3.76), (0.37, 3.61), (0.26, 3.40), (0.23, 3.28), (0.30, 3.12), (0.44, 3.00), (0.73, 2.78)], per=0.03, offs=(0.016,), k=0.9)
    c_('WU', [(-2.0, 4.03), (-1.76, 3.97), (-1.43, 3.87), (-1.20, 3.61), (-1.14, 3.43), (-1.20, 3.26), (-1.51, 2.99), (-1.91, 2.88), (-2.1, 2.85)], per=0.03, offs=(-0.016,), k=0.9)
    c_('W', [(0.75, 10.33), (-1.0, 10.33)], per=0.034, offs=(-0.016,))
    # Kanat kökünün kaplaması ve ucun yaması
    c_('W', [(0.86, 0.96), (0.1, 0.95), (-1.5, 0.95), (-2.0, 0.93), (-2.27, 0.9), (-2.75, 0.86)], per=0.032, offs=(-0.016,))
    kap('WU', ('k', -0.23, 0.16, 9.41, 9.88, 0.01), 0.0, k=0.5, vida=0.05, ic=0.014, r=0.003)
    for a_ in (2.05, 5.75, 8.85):
        kap('WL', ('k', il_k(IL_OR, a_) - 0.36, il_k(IL_OR, a_) - 0.12, a_ - 0.15, a_ + 0.15, 0.03), 0.0, vida=0.05, ic=0.013, r=0.003)
    for a_ in (4.9, 7.7, 9.6):
        kap('WL', ('k', il_h(a_) + 0.17, il_h(a_) + 0.34, a_ - 0.1, a_ + 0.1, 0.02), 0.0, vida=0.045, ic=0.012, r=0.003)
    kap('WU', ('d', -0.12, 8.95, 0.055), -0.04, vida=0.05, ic=0.012, r=0.0028)
    # Kanatçık ve flap: nervürler
    for a_ in np.arange(1.35, 10.5, 0.38):
        if not 2.72 < a_ < 4.18:
            c_('W', [(il_h(a_) - 0.05, float(a_)), (-3.1 + 0.1872 * float(a_) + 0.02, float(a_))], k=0, per=0.034, offs=(0.0,), kir=0.55)
    c_('W', [(il_h(1.12) - 0.07, 1.12), (il_h(2.74) - 0.07, 2.74)], k=0, per=0.034, offs=(0.0,), kir=0.6)
    c_('W', [(il_h(4.17) - 0.07, 4.17), (il_h(10.5) - 0.07, 10.5)], k=0, per=0.034, offs=(0.0,), kir=0.6)
    for a0_, a1_ in ((1.12, 2.74), (2.76, 4.14), (4.17, 10.5)):
        c_('W', [(-3.061 + 0.1872 * a0_ + 0.045, a0_), (-3.061 + 0.1872 * a1_ + 0.045, a1_)], k=0.4, per=0.034, offs=(0.012,), kir=0.6)

    # ---- Yatay kuyruk: ön ve orta kiriş, menteşe önündeki şerit, hücum kenarında veter yönünde sıralar, eğik nervürler
    IL_Y1, IL_Y2, IL_Y3 = [(-6.24, 0.34), (-7.05, 2.13), (-7.80, 3.75)], [(-6.69, 0.33), (-7.48, 2.08), (-8.20, 3.7)], [(-7.02, 0.40), (-7.60, 1.70), (-8.13, 2.95), (-8.45, 3.7)]
    for P_, of_ in ((IL_Y1, (-0.018, 0.018)), (IL_Y2, (-0.018, 0.018)), (IL_Y3, (0.018,))):
        c_('S', P_, per=0.034, offs=of_)
    for n_, a_ in enumerate(np.arange(0.45, 3.75, 0.24)):
        a_ = float(a_)
        c_('S', [(float(np.interp(a_, [0.05, 3.5, 3.79], [-5.588, -7.777, -7.99])), a_), (il_k(IL_Y1, a_), a_)], k=0, per=0.034, offs=(0.0,), kir=0.5)
        c_('S', [(il_k(IL_Y1, a_), a_), (il_k(IL_Y2, min(a_ + 0.17, 3.72)), min(a_ + 0.17, 3.72))], k=0.5 if n_ % 3 == 1 else 0, per=0.034, offs=(0.0,), kir=0.55)
        if n_ % 2:
            c_('S', [(il_k(IL_Y2, a_), a_), (il_k(IL_Y3, min(a_ + 0.13, 3.72)), min(a_ + 0.13, 3.72))], k=0, per=0.034, offs=(0.0,), kir=0.55)
        if a_ > 0.5:
            zm_ = -7.22 - 0.427 * (a_ - 0.37)
            c_('S', [(zm_ - 0.05, a_), (float(np.interp(a_, [0.05, 3.5, 3.79], [-7.643, -8.828, -8.9])) + 0.02, a_)], k=0, per=0.034, offs=(0.0,), kir=0.55)
    for i_ in (1, 2, 3):
        c_('S', [(il_k(IL_Y1, a_) + (il_k(IL_Y2, a_) - il_k(IL_Y1, a_)) * i_ / 4, a_) for a_ in (0.4, 2.0, 3.7)], k=0, per=0.036, offs=(0.0,), kir=0.42)
    c_('S', [(-5.78, 0.43), (-6.12, 0.36), (-7.6, 0.36)], per=0.03, offs=(0.014,))
    c_('S', [(-7.85, 3.58), (-8.86, 3.58)], per=0.034, offs=(0.016,))

    # ---- Nasel: çevre dikişleri, boyuna dikişler, 17–20 cm arayla perçin ızgarası, kapaklar (iki naselde aynı, aynalı)
    for z_, y0_, y1_ in ((2.49, 0.8, -1.2), (1.45, 0.8, -1.2), (-1.035, 0.8, -1.2), (-2.03, 0.8, -1.2), (-3.32, 0.5, -0.9), (-3.665, 0.5, -0.9), (-3.78, 0.5, -0.9)):
        c_('NG', [(z_, y0_), (z_, y1_)], per=0.032 if z_ > -3.5 else 0, gen=1.0 if z_ > -3.5 else 0.8)
    c_('NG', [(3.44, 0.6), (3.44, -0.8)], k=0.8, per=0.034, offs=(-0.018,))
    dik_('NG', [2.24, 2.067, 1.9, 1.75, 1.611, 1.253, 1.05, 0.863, 0.65, 0.441, 0.241, 0.05, -0.128, -0.374, -0.52, -0.69, -0.86, -1.266, -1.45, -1.64, -1.83, -2.227, -2.472, -2.718, -2.92, -3.12, -3.48], 0.7, -1.1)
    c_('N', [(3.552, 0.342), (3.02, 0.416), (2.497, 0.436)], per=0.034)
    c_('N', [(2.49, 0.127), (1.45, 0.13), (0.0, 0.1), (-1.03, 0.09), (-2.036, 0.175), (-2.854, 0.151), (-3.32, 0.123)], per=0.034)
    c_('N', [(3.5, -0.52), (2.973, -0.693), (2.426, -0.776), (1.45, -0.79)], per=0.034)
    c_('N', [(1.45, -0.612), (1.09, -0.602)], per=0.034)
    c_('N', [(0.012, -0.671), (-1.036, -0.664), (-1.995, -0.619), (-2.84, -0.549), (-3.32, -0.515)], per=0.034)
    c_('N', [(0.02, 0.1), (0.007, 0.037), (-0.118, -0.638), (-0.13, -0.70)], k=0.7, per=0.03, offs=(0.018, -0.045, -0.03), kir=0.9)
    c_('N', [(3.5, 0.085), (2.5, 0.125)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    c_('N', [(3.5, -0.27), (2.5, -0.345)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    yat_('NP', [0.17, 0.0, -0.13, -0.30, -0.48], 2.49, -1.03)
    yat_('NP', [0.08, -0.12, -0.29, -0.55], -1.03, -3.32)
    yat_('NP', [0.17 - 3, 0.0 - 3, -0.13 - 3, -0.30 - 3, -0.48 - 3], 2.49, -1.03)
    yat_('NP', [0.08 - 3, -0.12 - 3, -0.29 - 3, -0.55 - 3], -1.03, -3.32)
    c_('NT', [(3.5, 0.0), (0.7, 0.0)], per=0.034)
    c_('NT', [(-1.3, 0.05), (-3.32, 0.0)], per=0.034)
    yat_('NT', [0.17, 0.34, -0.17, -0.34], 2.49, 0.7)
    yat_('NT', [0.17, 0.33, -0.17, -0.33], -1.3, -3.3)
    c_('NB', [(3.4, 0.0), (1.42, 0.0)], per=0.034)
    c_('NB', [(-1.96, 0.0), (-3.32, 0.0)], per=0.034)
    yat_('NB', [0.2, -0.2, 0.4, -0.4], 3.3, -3.2)
    dik_('D', [0.863, 0.65, 0.441, 0.241], -0.55, -1.45, 0.032)
    yat_('D', [-0.98], 0.03, 1.07, 0.034)
    kap('D', ('k', 0.045, 1.055, -1.41, -0.585, 0.01), 0.0, k=0, vida=0.034, ic=0.002, r=0.0026)
    # Kapaklar: yüzükler ve yazı levhaları
    S4 = dict(vida=0.075, ic=0.018, r=0.004)
    kap('ND', ('k', 2.49, 2.73, -0.09, 0.08, 0.008), 0.05, vida=0.13, ic=0.022, r=0.0045)
    kap('ND', ('c', [(2.64, -0.105), (2.74, -0.105), (2.74, -0.15), (2.715, -0.18), (2.665, -0.18), (2.64, -0.15)]), 0.0, k=1.1)
    kap('ND', ('k', 2.50, 2.605, 0.17, 0.235, 0.03), 0.0, k=1.1)
    kap('ND', ('k', 1.475, 1.575, 0.01, 0.08, 0.034), 0.0, k=1.1)
    kap('ND', ('k', 2.46, 2.56, -0.47, -0.40, 0.03), 0.0, k=1.1)
    kap('ND', ('k', 1.45, 1.55, -0.52, -0.46, 0.028), 0.0, k=1.1)
    kap('ND', ('k', 0.82, 1.01, 0.0, 0.038, 0.012), -0.05, vida=0.06, ic=0.012, r=0.003)
    kap('ND', ('k', 0.57, 0.76, 0.0, 0.038, 0.012), -0.05, vida=0.06, ic=0.012, r=0.003)
    kap('ND', ('c', [(-0.165, -0.655), (-0.02, -0.655), (-0.035, -0.807), (-0.15, -0.807)]), 0.03, **S4)
    kap('ND', ('k', -0.60, -0.45, -0.767, -0.67, 0.01), 0.03, **S4)
    kap('ND', ('k', -0.86, -0.715, -0.765, -0.66, 0.01), 0.03, **S4)
    kap('ND', ('k', -1.70, -1.46, -0.395, -0.136, 0.02), 0.03, vida=0.075, ic=0.016, r=0.0036)
    kap('ND', ('k', -1.96, -1.74, -0.456, -0.277, 0.012), 0.04, vida=0.05, ic=0.014, r=0.003)
    kap('ND', ('k', -1.96, -1.74, -0.205, 0.06, 0.012), 0.04, vida=0.05, ic=0.014, r=0.003)
    kap('NT', ('k', 2.77, 3.035, 0.12, 0.38, 0.03), 0.0, vida=0.06, ic=0.014, r=0.003)
    kap('NT', ('k', 1.02, 1.36, -0.36, 0.42, 0.02), 0.02, vida=0.05, ic=0.014, r=0.003)
    kap('NT', ('k', 0.72, 0.92, -0.10, 0.10, 0.012), 0.03, vida=0.05, ic=0.014, r=0.003)
    for x_ in (-0.24, 0.26):
        kap('NT', ('d', 1.56, x_, 0.045), -0.03, vida=0.05, ic=0.011, r=0.0028)

    # ---- Gövde kapakları
    kap('YL', ('k', 5.834, 6.102, -0.40, -0.08, 0.02), 0.03, vida=0.09, ic=0.018, r=0.0036)
    kap('YR', ('k', 5.845, 6.078, -0.39, -0.086, 0.02), 0.03, vida=0.09, ic=0.018, r=0.0036)
    kap('YL', ('k', 5.247, 5.552, -0.26, -0.088, 0.03), 0.02, k=1.1)
    kap('YR', ('k', 5.238, 5.528, -0.266, -0.09, 0.03), 0.02, k=1.1)
    kap('YL', ('c', [(4.961, 0.046), (5.15, 0.046), (5.249, -0.05), (5.249, -0.204), (4.961, -0.204)]), 0.04, vida=0.06, ic=0.014, r=0.0034)
    kap('YL', ('c', [(4.60, 0.377), (4.80, 0.377), (4.937, -0.077), (4.70, -0.077)]), 0.03, vida=0.07, ic=0.014, r=0.0034)
    kap('YR', ('c', [(4.60, 0.354), (4.80, 0.354), (4.875, 0.047), (4.675, 0.047)]), 0.03, vida=0.07, ic=0.014, r=0.0034)
    kap('Y', ('c', [(5.242, -0.277), (5.254, -0.555), (4.58, -0.565), (4.54, -0.215), (4.99, -0.215), (5.15, -0.255)]), 0.05, vida=0.036, ic=0.013, r=0.0028)
    kap('YL', ('c', [(7.365, -0.174), (7.665, -0.181), (7.60, -0.44), (7.362, -0.448)]), -0.02, vida=0.036, ic=0.012, r=0.0028)
    kap('YL', ('c', [(7.095, -0.162), (7.365, -0.174), (7.362, -0.448), (7.095, -0.405)]), -0.02, vida=0.036, ic=0.012, r=0.0028)
    kap('YR', ('c', [(7.09, -0.17), (7.38, -0.17), (7.38, -0.44), (7.09, -0.41)]), -0.02, vida=0.036, ic=0.012, r=0.0028)
    kap('YL', ('k', -5.498, -5.224, -0.275, 0.05, 0.02), 0.03, vida=0.09, ic=0.018, r=0.0036)
    kap('YR', ('k', -5.52, -5.245, -0.282, 0.036, 0.02), 0.03, vida=0.09, ic=0.018, r=0.0036)
    kap('YL', ('k', -6.291, -5.962, -0.393, -0.177, 0.045), 0.0, k=1.1)
    c_('YL', [(-5.965, -0.289), (-6.288, -0.29)], k=0.9)
    kap('Y', ('k', -7.95, -7.70, -0.768, -0.636, 0.02), 0.0, vida=0.05, ic=0.014, r=0.003)
    kap('YR', ('k', -4.69, -4.477, -0.225, 0.0, 0.02), 0.02, vida=0.05, ic=0.014, r=0.003)
    kap('YL', ('c', [(-3.9, 0.10), (-4.679, 0.014), (-4.671, -0.216), (-3.9, -0.09)]), 0.02, vida=0.05, ic=0.014, r=0.003)
    for z_ in (-5.289, -5.426):
        kap('YL', ('d', z_, -0.366, 0.03), -0.03, k=1.1)
    kap('YR', ('d', -8.10, -0.124, 0.05), -0.03, k=1.1)
    kap('Y', ('k', 4.07, 4.31, 0.73, 0.845, 0.012), 0.02, vida=0.075, ic=0.015, r=0.0034)
    kap('YR', ('c', [(6.13, 0.5), (7.31, 0.40), (7.31, 0.30), (6.13, 0.38)]), 0.0, k=1.2)
    kap('YR', ('d', 6.687, 0.44, 0.032), -0.1, k=1.2)
    # Sırt: kapaklar ve yuvarlak ağızlar
    for x_, z_ in ((0.123, -0.80), (0.169, -2.64), (0.156, -3.55)):
        kap('T', ('k', z_ - 0.085, z_ + 0.085, x_ - 0.085, x_ + 0.085, 0.012), 0.03, vida=0.05, ic=0.014, r=0.003)
    for x_, z_ in ((0.174, -2.27), (-0.09, -2.27), (0.16, -3.28)):
        kap('T', ('d', z_, x_, 0.055), -0.04, vida=0.05, ic=0.012, r=0.0028)
    kap('T', ('k', -1.86, -1.41, -0.276, 0.139, 0.02), 0.02, vida=0.05, ic=0.014, r=0.003)
    kap('T', ('k', 2.93, 3.2, 0.11, 0.25, 0.015), 0.02, vida=0.05, ic=0.013, r=0.003)
    for x_ in (0.43, -0.43):
        kap('T', ('k', 3.58, 3.73, x_ - 0.05, x_ + 0.05, 0.048), -0.03, k=1.1)
    for z_, x_ in ((3.9, 0.0), (0.9, 0.3), (2.2, -0.3), (-3.3, 0.0), (-4.6, 0.3), (-5.4, -0.3), (-6.6, 0.0)):
        kap('B', ('k', z_ - 0.16, z_ + 0.16, x_ - 0.12, x_ + 0.12, 0.03), 0.0, vida=0.05, ic=0.014, r=0.003)

    # ---- Taret (u = x, v = yükseliş açısı × yarıçap)
    for x_ in (0.2, -0.2):
        c_('A', [(x_ - 0.0001, -0.75), (x_, 0.8)], per=0.036, offs=(-0.018, 0.018), kir=0.8)
    c_('A', [(-0.55, 0.476), (0.55, 0.4761)], per=0.034, offs=(-0.016,), k=0.8)
    c_('A', [(-0.55, -0.355), (0.55, -0.3551)], per=0.034, offs=(0.016,), k=0.8)
    for x_ in (0.24, -0.24):
        kap('A', ('k', x_ - 0.016, x_ + 0.016, -0.08, 0.095, 0.015), -0.25, k=1.2)

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar yukarıdaki ölçülen yerlerinde. Çizgi boyadan değil sacın biçiminden (ışıktan) okunur
    H[...] = 0
    cav[...] = 0
    ci4 = np.flatnonzero(cover)
    d4 = [a_.reshape(-1)[ci4] for a_ in (x, y, z, nx, ny, nz)]
    m4 = {k_: v_.reshape(-1)[ci4] for k_, v_ in il_m.items()}
    Y4 = il_yuzler(*d4, **m4)
    for a_ in Y4.values():
        a_.g, a_.b, a_.e = (np.zeros(len(a_.i), np.float32) for _ in range(3))
    for yz_, pts_, k_ in IL_CIZ:
        k0_, per_, vd_, kr_ = k_.get('k', 1.0), k_.get('per', 0), k_.get('vida', 0), k_.get('kir', 1.0)
        # Perçin sırası sacı içeri çeker: iki yanında sığ çukur; sık sıralarda silik
        cek_ = (0.30 if kr_ < 0.45 else 0.55 if kr_ < 0.56 else 0.75) if k0_ == 0 else 0.85 * min(1.0, kr_ + 0.1)
        of_ = float(np.mean(k_.get('offs', (-0.017, 0.017)) if per_ else k_.get('voff', (-0.02,))))
        for ad_ in il_yuz_ad(yz_):
            a_ = Y4[ad_]
            # Perçin başları resimlerdeki gibi silik; vidalar belirgin kalır
            a_.cizgi(pts_, **({**k_, 'kir': (0.44 if k0_ >= 0.5 else 0.62) * kr_} if per_ and not vd_ else k_))
            for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=0.08)
                if per_ or vd_:
                    a_.g[j] = np.minimum(a_.g[j], -0.00040 * cek_ * np.exp(-((d - of_) / 0.017) ** 2) * m)
                if k0_ < 0.5:
                    continue
                # Birleşimde öndeki ya da üstteki sac ötekinin üstüne biner (b yükseklik); e kenarın sırtı, kir ve parlama orada
                tu, tv = p1_[0] - p0_[0], p1_[1] - p0_[1]
                q_ = d * ((1 if tv > 0 else -1) if abs(tv) > abs(tu) else (-1 if tu > 0 else 1))
                a_.b[j] = np.maximum(a_.b[j], 0.0007 * m * np.clip(q_ / 0.005, 0, 1) * np.clip(1 - q_ / 0.07, 0, 1) ** 1.5)
                a_.e[j] = np.maximum(a_.e[j], m * np.clip(1 - np.abs(q_ - 0.009) / 0.009, 0, 1))
    for yz_, sk_, _, k_ in IL_KAP:
        for ad_ in il_yuz_ad(yz_):
            a_ = Y4[ad_]
            a_.kapak(sk_, **k_)
            if k_.get('k', 1.0) < 0.5:
                continue
            # Vidalı kapak kaplamadan ~1 mm kalkık
            j, sd, al, yb = a_.sekil(sk_)
            q_ = np.clip(-sd / 0.008, 0, 1)
            a_.b[j] = np.maximum(a_.b[j], (0.0009 if k_.get('vida') else 0.0005) * q_ * q_ * (3 - 2 * q_))
            kose = np.clip((np.abs(al) - yb + 0.05) / 0.05, 0, 1) if sk_[0] != 'd' else 0
            a_.e[j] = np.maximum(a_.e[j], np.clip(1 - np.abs(sd + 0.009) / 0.009, 0, 1) * (0.7 + 0.5 * kose))
    # Dikey kuyrukta ve dümende çapraz perçin sıraları: hücum kenarından firar kenarına, 17 cm arayla iki yöne; sac yorgan gibi hafif kabarık.
    # Ton üstüne ton: geniş ve sığ, başları silik, metre ölçeğinde bölge bölge kaybolur; güneşe ters yüzde koyu kareli ağ gibi okunmasın
    for ad_ in ('FL', 'FR'):
        a_ = Y4[ad_]
        zl_, zf_ = np.interp(a_.v, IL_FIN[:, 0], IL_FIN[:, 1]), np.interp(a_.v, IL_FIN[:, 0], IL_FIN[:, 2])
        dh_ = a_.u + 7.472 + 0.698 * (a_.v - 1.438)
        kp_ = (a_.u < -8.13) & (a_.u > -8.53) & (a_.v > 3.22) & (a_.v < 3.76)
        j = np.flatnonzero((a_.u < zl_ - 0.1) & (a_.u > zf_ + 0.05) & (a_.v < 4.07) & (a_.v > np.interp(-a_.u, [5.2, 5.7, 8.0], [1.22, 1.30, 1.30])) & ((dh_ > 0.05) | (dh_ < -0.11)) & ~kp_)
        if not len(j):
            continue
        ag_ = 0.40 + 0.60 * np.clip((fbm(a_.u[j] * 0.95 + (3 if ad_ == 'FL' else 12), a_.v[j] * 1.15, a_.u[j] * 0 + 2, 3).astype(np.float32) - 0.385) / 0.17, 0, 1)
        print('IL28 kuyruk ağı', ad_, 'ortalama güç', round(float(ag_.mean()), 3), 'tam güçte', round(float((ag_ > 0.95).mean()), 3))
        for s_ in (1, -1):
            d = np.mod((a_.u[j] + s_ * a_.v[j]) * 0.70711, 0.17) - 0.085
            a_.nokta(j, np.mod((a_.u[j] - s_ * a_.v[j]) * 0.70711, 0.036) - 0.018, d, 0.0026, k=0.6 * ag_, kir=0.24 * ag_)
            a_.g[j] = np.minimum(a_.g[j], -0.00040 * 0.36 * ag_ * np.exp(-(d / 0.024) ** 2))
    h4, g4, c4, p4, b4, e4 = (np.zeros(len(ci4), np.float32) for _ in range(6))
    for a_ in Y4.values():
        h4[a_.i], g4[a_.i] = np.minimum(h4[a_.i], a_.h), np.minimum(g4[a_.i], a_.g)
        c4[a_.i], p4[a_.i] = np.maximum(c4[a_.i], a_.c), np.maximum(p4[a_.i], a_.p)
        b4[a_.i], e4[a_.i] = np.maximum(b4[a_.i], a_.b), np.maximum(e4[a_.i], a_.e)
    del Y4
    # Kanat kökünün kavisli kaplaması düz: kanadın ve gövdenin çizgileri orada kırılıp kıvrılıyordu
    kok4 = KAPLAMA.reshape(-1)[ci4]
    for a_ in (h4, g4, c4, p4, b4, e4):
        a_[kok4] = 0
    # Çerçeveler arasında kaplama hafif dalgalı: parlama düz plastik gibi kaymasın. Sağ ve sol aynı dokuyu paylaşan yerde aynalı
    ort4 = m4['nas'] | m4['yat'] | m4['kpk'] | m4['kan']
    x4 = np.where(ort4, np.abs(d4[0]), d4[0])
    dalga4 = np.where(kok4, 0.0004, np.where(m4['kan'] | m4['yat'], 0.0005, 0.0010))
    h4 += g4 + b4 + (dalga4 * (fbm(x4 * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5)).astype(np.float32)
    H.reshape(-1)[ci4], cav.reshape(-1)[ci4] = h4, c4
    PER, CEK, KEN = (np.zeros((RES, RES), np.float32) for _ in range(3))  # perçin izi, perçin sırasının çukuru, levha kenarı
    PER.reshape(-1)[ci4], CEK.reshape(-1)[ci4], KEN.reshape(-1)[ci4] = p4, np.clip(-g4 / 0.00040, 0, 1.5), e4
    del h4, g4, c4, p4, b4, e4, d4, m4, x4, ort4, dalga4, kok4
    # Sac dikişe yaklaşırken hafifçe içe döner, perçinin çevresi çukurlaşır (4K karoda adım iki kat: aynı boy)
    H -= 0.00022 * SG * np.clip(cav, 0, 1)
    _c = cover.astype(np.float32)
    for kaynak, tur, derin, guc in ((cav, 9, 0.0008, 5.0), (PER, 4, 0.0005, 3.0)):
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
    f1_ = lambda a_: a_.reshape(-1)[ci2]
    X, Y, Z, NX, NY, NZ2 = (f1_(a_) for a_ in (x2, y2, z2, nx2, ny2, nz2))
    A = np.abs(X)
    M = {k_: f1_(down(v_.astype(np.float32))) > 0.5 for k_, v_ in il_m.items()}
    F = il_yuzler(X, Y, Z, NX, NY, NZ2, **M)
    gov, kan, yat, dik, nas, kab, kpk, tar = (M[a_] for a_ in ('gov', 'kan', 'yat', 'dik', 'nas', 'kab', 'kpk', 'tar'))
    oyn = f1_(down((flp | ail).astype(np.float32))) > 0.5  # flap ve kanatçık
    ORT = nas | yat | kpk | (kan & (oyn | (NY <= 0)))  # sağı ile solu aynı doku: gürültü aynalı olsun
    XG, YAN = np.where(ORT, A, X), np.where(ORT, 1, np.sign(X)).astype(np.float32)
    kuy, kanU, kanA, gvd = kan | yat, kan & (NY > 0), kan & (NY <= 0), gov | kab
    q_el, _, _ = il_elips(X, Y, Z)
    XN = A - il_px(Z)
    RAD = gov & (Z > 2.42) & (Z < 4.36) & (NY < -0.25) & (q_el > 1.004)  # karındaki radar kubbesi
    MN = np.interp(Z, IL_POD[:, 0], IL_POD[:, 4])
    dud = nas & (Z > 3.40)  # hava girişinin dudağı
    dud_ic = dud & (NX * np.sign(X) * XN + NY * (Y - MN) < -0.02)
    egz = nas & (Z < -3.4) & (NX * np.sign(X) * XN + NY * (Y - MN) < -0.02)  # lülenin iç yüzü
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
        return fbm(XG * f[0] + oy, Y * f[1] + 1.7 * oy, Z * f[2] + 0.6 * oy, okt).astype(np.float32)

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

    def sekil_m(yuz, sk, ic=0.0, yk=None):
        # Şeklin içi, bütün piksellerde 0–1 (ic: içeri çekme, m)
        m = np.zeros(N_, np.float32)
        for ad_ in il_yuz_ad(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            i = F[ad_].i[j]
            m[i] = np.maximum(m[i], orta(sd + ic, yk))
        return m

    def cerceve_m(yuz, sk, gen, ic=0.0):
        # Şeklin kenarı boyunca çizgi (gen: kalınlık)
        m = np.zeros(N_, np.float32)
        for ad_ in il_yuz_ad(yuz):
            j, sd, _, _ = F[ad_].sekil(sk)
            i = F[ad_].i[j]
            m[i] = np.maximum(m[i], orta(np.abs(sd + ic) - gen / 2))
        return m

    def serit_m(yuz, pts, gen, yk=None):
        m = np.zeros(N_, np.float32)
        for ad_ in il_yuz_ad(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, ic_ = F[ad_].dogru(p0_, p1_, pay=gen + 0.03 + 2 * (yk or 0))
                i = F[ad_].i[j]
                m[i] = np.maximum(m[i], orta(np.abs(d) - gen / 2, yk) * ic_)
        return m

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.75):
        # Okunmayacak kadar küçük talimat yazısı: harfler arasında koyuluk farkı, sözcükler arasında boşluk
        for ad_ in il_yuz_ad(yuz):
            a_ = F[ad_]
            j = a_.sec(min(z0, z1), max(z0, z1), v0 - h, v0 + h)
            q_ = a_.u[j] / (0.72 * h)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2, 0.004) * np.where(q < 0.17, 0.05, 0.55 + 0.45 * q) * (0.8 + 0.2 * np.cos(2 * np.pi * (q_ - hc - 0.5))), renk, mix)

    n_ge, n_bu, n_ta = g_((0.55, 0.8, 0.55), 2), g_((1.6, 1.9, 1.2), 9), g_((1.1, 1.5, 0.9), 21)
    n_or, n_in = g_((5, 5, 4), 1), g_((21, 21, 17), 4)
    PX = max(1, int(round(0.0072 / TXO)))  # 4K dokuda bulanıklık adımı iki piksel: hale metrede aynı kalır

    def bula(a_, n):
        for p_ in [1] * (PX > 1) + [PX] * n:
            a_ = (a_ + np.roll(a_, p_, 0) + np.roll(a_, -p_, 0) + np.roll(a_, p_, 1) + np.roll(a_, -p_, 1)) / 5
        return a_

    cv, pr, cek = f1_(cav2), f1_(P2), f1_(C2)  # dikiş, perçin, perçin sırasının çukuru
    halo, hal2, ken = f1_(bula(cav2, 6)), f1_(bula(P2, 3)), np.clip(f1_(bula(E2, 4)) * 2.0, 0, 1.3)  # dikişin ve perçinin çevresi, levha kenarı
    lek = np.clip((g_((1.9, 1.9, 1.9), 8) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x494641)
    SIC = np.array([1, 0.4, -1], np.float32)
    # Metalin gürültüleri: bulut bulut donukluk, haddeleme çizgileri, yanlarda yukarıdan aşağı yumuşak kolonlar
    b1, b2 = fbm(XG * 1.1 + 4, Y * 1.1, Z * 0.9, 4).astype(np.float32) - 0.5, fbm(XG * 3.6, Y * 3.6 + 7, Z * 3.6, 3).astype(np.float32) - 0.5
    b3 = fbm(XG * 9 + 2, Y * 9, Z * 7 + 5, 3).astype(np.float32) - 0.5
    cz = fbm(XG * 2.0, Y * 2.0, Z * 44, 2).astype(np.float32) - 0.5
    kol = (fbm(Z * 7.5 + 3, Y * 0.55, YAN * 4 + 1, 3).astype(np.float32) - 0.5) * np.clip(1.25 - np.abs(NY) * 1.3, 0, 1)
    iz = fbm(XG * 11, Y * 3, Z * 0.55, 3).astype(np.float32) - 0.5  # kanatta uçuş yönünde izler
    BOY = np.zeros(N_, np.float32)  # boyalı yer (gölgelendiricide metal sayılmaz)

    def boyali(m, renk, solma=1.0):
        # Boyalı yer: renk solar
        m = np.clip(m, 0, 1).astype(np.float32)
        r_ = renk if np.ndim(renk) == 2 else renk[None]
        boya(m, r_ * (1 + solma * (0.10 * b1 + 0.09 * b2 + 0.07 * (n_or - 0.5) + 0.05 * (n_in - 0.5)))[:, None])
        BOY[...] = np.maximum(BOY * (1 - m), m)

    # Armanın yeri (gölgelendirici çizer): kir ve ton farkı orada yarı yarıya
    ARMA = (dik & (np.abs(Y - 2.68) + np.abs(Z + 7.59) < 0.62)) | (kanU & (np.abs(A - 7.86) + np.abs(Z + 0.26) < 0.62))
    arm = 1 - 0.45 * ARMA.astype(np.float32)

    # ---- Levhalar: gerçek dikişlerin arası; h_ açıklık, hr_ sıcaklık payı, hk_ perçin sıraları arasındaki küçük karelerin farkı
    yn_ = np.where(YAN > 0, 1, -1).astype(np.int64)
    iz_ = np.searchsorted([-7.56, -6.75, -5.6, -3.72, -1.87, 0.06, 1.41, 2.83, 4.43, 5.47, 7.085], Z)
    y_es = np.interp(Z, [-8.3, -5.6, -3.73, -3.71, 0, 4.42, 4.9, 5.43, 6.2, 6.8, 7.4], [0.18, 0.252, 0.31, 0.50, 0.52, 0.52, 0.55, 0.519, 0.492, 0.463, 0.388])
    y_al = np.interp(Z, [-8.45, -5.53, -4.7, -3.72, -3.70, 2.82, 2.84, 4.99, 5.47, 5.83, 7.1], [-0.497, -0.457, -0.449, -0.34, -0.66, -0.66, -0.21, -0.2, -0.32, -0.387, -0.414])
    iy_ = (Y > y_es).astype(np.int64) + (Y > y_al)
    ys_ = yn_ * (iy_ == 1)
    h_, hr_ = hash3(iz_ + 11, iy_ + 3, ys_ + 5).astype(np.float32), hash3(iz_ + 211, iy_ + 13, ys_ + 25).astype(np.float32)
    _, fi_, r_g = il_elips(X, Y, Z)
    hk_ = hash3(np.floor(Z / 0.2045).astype(np.int64), np.floor(fi_ * r_g / 0.16).astype(np.int64), ys_ + 40).astype(np.float32)
    # Nasel
    fn_ = np.arctan2(Y - MN, np.abs(XN))
    izn = np.searchsorted([-3.78, -3.665, -3.32, -2.03, -1.035, 1.45, 2.49, 3.44], Z)
    y_nu, y_na = np.interp(Z, [-3.32, -2.85, -2.04, -1.03, 1.45, 2.49, 2.5, 3.55], [0.123, 0.151, 0.175, 0.09, 0.13, 0.127, 0.436, 0.342]), np.interp(Z, [-3.32, -2.84, -2.0, -1.04, 0.0, 1.45, 2.43, 2.97, 3.5], [-0.515, -0.549, -0.619, -0.664, -0.671, -0.612, -0.776, -0.693, -0.52])
    iyn = (Y > y_nu).astype(np.int64) + (Y > y_na)
    xs_ = (XN > 0).astype(np.int64) * (iyn == 1)
    # Kanat ve yatay kuyruk
    cg_ = lambda P_: Z - np.interp(A, [p_[1] for p_ in P_], [p_[0] for p_ in P_])
    ik_ = (cg_(IL_ON) > 0).astype(np.int64) + (cg_(IL_OR) > 0) + (cg_(IL_AR) > 0) + (Z + 2.604 - 0.1675 * A > 0.10) + (Z + 2.604 - 0.1675 * A > 0)
    ix_ = np.searchsorted([0.95, 1.235, 2.75, 3.86, 4.15, 6.58, 7.17, 10.33], A)
    iy_y = (cg_(IL_Y1) > 0).astype(np.int64) + (cg_(IL_Y2) > 0) + (cg_(IL_Y3) > 0) + (Z + 7.22 + 0.427 * (A - 0.37) > 0)
    yz_h = np.sign(X).astype(np.int64) * ~ORT + 2 * (NY > 0)
    KOK = f1_(down(KAPLAMA.astype(np.float32)))  # kök kaplaması tek levha: kendi tonunda, gövdenin ve kanadın levha farkları orada sürmez
    kpn, kpg = kpk & (A > 1.6), kpk & (A <= 1.6)  # nasel ve burun kapakları (kapalıyken çevresiyle aynı tonda)
    # Dikey kuyruk
    d_k1 = Z - np.interp(Y, [0.98, 1.343, 2.007, 2.769, 3.491, 4.213], [-5.4, -5.751, -6.392, -7.148, -7.879, -8.585])
    d_k2 = Z + 7.472 + 0.698 * (Y - 1.438)  # dümen menteşesi
    id_ = (d_k1 > 0).astype(np.int64) + (d_k2 > 0) + 3 * (Y > 2.41) + 6 * (Y > 4.06)
    for ad_, (t1, t2, t3) in {'nas': (izn + 31, iyn + 5, xs_ + 9), 'kan': (ix_ + 61, ik_ + 7, yz_h), 'yat': (iy_y + 91, iy_y * 0 + 3, yz_h), 'dik': (id_ + 121, id_ * 0 + 1, yn_), 'kab': (np.searchsorted([-6.94, -5.66, -4.9], Z) + 151, (Y > 0.93).astype(np.int64), yn_)}.items():
        m = M[ad_]
        h_[m], hr_[m] = hash3(t1[m], t2[m], t3[m]), hash3(t1[m] + 300, t2[m] + 9, t3[m])
    hk_ = np.where(nas, hash3(np.floor(Z / 0.2).astype(np.int64), np.floor((fn_ + 4) / 0.23).astype(np.int64), xs_ + 60), np.where(kuy, hash3(np.floor(A / 0.3).astype(np.int64), np.floor(cg_(IL_AR) / 0.29).astype(np.int64), yz_h + 80), np.where(
        dik, hash3(np.floor((Z + Y) * 0.70711 / 0.17).astype(np.int64), np.floor((Z - Y) * 0.70711 / 0.17).astype(np.int64), yn_ + 90), hk_))).astype(np.float32)

    h_, hr_, hk_ = (a_ + (0.5 - a_) * KOK for a_ in (h_, hr_, hk_))

    # ---- Çıplak alüminyum: sıcak, açık gümüş. Dikey kuyruk en açığı, kanat ve yatay kuyruk biraz daha donuk, naselin arkası ısıdan kahveye döner
    K = renk_(Z, [(8.4, 0xB1AEA8), (7.0, 0xB4B1AB), (4.4, 0xB6B3AD), (0, 0xB7B4AE), (-3.7, 0xB3B0A9), (-5.6, 0xB0ACA5), (-7.0, 0xB2AFA8), (-8.5, 0xB7B4AD)])
    K = np.where((nas | kpn)[:, None], renk_(Z, [(3.6, 0xBBB8B2), (2.5, 0xB6B3AD), (1.4, 0xB3B0A9), (-1.0, 0xB1ADA6), (-2.4, 0xAEA9A1), (-3.3, 0xA8A198)]), K)
    K = np.where(kan[:, None], np.where((NY > 0)[:, None], lin(0xB1B1AF), lin(0xA6A49F)), K)
    K = np.where(yat[:, None], np.where((NY > 0)[:, None], lin(0xAEAFAF), lin(0xA4A29D)), K)
    K = np.where(dik[:, None], lin(0xBEBAB2), K)
    K = np.where(tar[:, None], lin(0xC0BDB6), K)
    K = (K + (lin(0xB3B2AE) - K) * KOK[:, None]).astype(np.float32)
    K *= np.array([0.818, 0.815, 0.835], np.float32)  # orta açık, nötr gümüş: güneşte krem boya gibi durmasın
    ton = np.where(kuy, 0.095, np.where(dik, 0.070, np.where(tar | kpk, 0.0, 0.110))).astype(np.float32)
    K *= (1 + arm * (ton * (h_ - 0.5) + 0.016 * (hk_ - 0.5) * ~(tar | kpk) + 0.075 * b1 + 0.055 * b2 + 0.04 * b3 + 0.03 * cz + 0.035 * kol * gvd + 0.03 * kol * nas + 0.055 * iz * kuy))[:, None]
    K *= (1.010 + arm * (0.026 * (hr_ - 0.5) + 0.022 * b2 + 0.02 * b1))[:, None] ** SIC
    # Yanların altı daha donuk ve kirli: resimlerde metal yukarıdan aşağı zeytine çalan griye döner
    alt_g = np.where(gvd | kpg, yum((0.05 - Y) / 0.8), np.where(nas | kpn, yum((-0.15 - Y) / 0.8), 0)).astype(np.float32)
    K *= 1 - (0.10 * alt_g)[:, None] * np.array([0.94, 1.0, 1.12], np.float32)
    K *= (1 + 0.04 * gvd * np.clip((NY - 0.5) / 0.3, 0, 1))[:, None]
    # Kapaklar kendi tonunda (değiştirilmiş levha)
    for yz_, sk_, ton_, _ in IL_KAP:
        if ton_:
            K *= (1 + 0.8 * ton_ * sekil_m(yz_, sk_) * (1 - KOK))[:, None]
        if _.get('k', 1.0) >= 0.8:
            boya(0.30 * cerceve_m(yz_, sk_, 0.007) * (1 - KOK), KAH)  # kapağın çevresinde ince çizgi

    # ---- Isı ve is: nasel arkasında saman sarısı, mavi ve kahve halkalar, lülenin dibi kararmış
    lul = nas * orta(Z + 3.32, 0.004)
    hal_ = renk_(Z + 0.02 * (n_or - 0.5) + 0.02 * b1, [(-3.30, 0xA19D96), (-3.45, 0x9B958C), (-3.55, 0x948C83), (-3.655, 0x8E8881), (-3.675, 0x888581), (-3.74, 0x84817E), (-3.80, 0x7C756E), (-3.86, 0x5E5851)])
    ban_ = fbm(Z * 34, fn_ * 0.5 + 4, XN * 0 + 1, 3).astype(np.float32)
    boya(np.clip(lul * 0.86, 0, 1), hal_ * (1 + 0.26 * (ban_ - 0.45) + 0.10 * (n_or - 0.5) + 0.12 * b1)[:, None])
    isi = nas * np.clip((-1.9 - Z) / 1.45, 0, 1) ** 1.4 * (Z > -3.33)
    boya(0.34 * isi * np.clip(0.35 + 2.0 * (g_((3, 2, 0.9), 17) - 0.36), 0, 1), lin(0x8C7F6E)[None])
    boya(egz * 0.95, lin(0x25211E)[None] * (1 + 0.5 * b2)[:, None])
    # Dudak: rüzgârın ovduğu açık metal; iç yüzü gölgeli gri
    boya(0.55 * dud * ~dud_ic * np.clip((Z - 3.44) / 0.05, 0, 1), lin(0xB8B7B4) * (1 + 0.1 * b2)[:, None])
    boya(0.8 * dud_ic, lin(0x8F8E8A) * (1 + 0.14 * b2)[:, None])

    # ---- Boyalı ve yalıtkan parçalar: karındaki radar kubbesi, dikey kuyruğun ucu, kara cam, uyarı ve talimat yazıları
    boyali(RAD * 0.94, lin(0x8F908C) * (1 + 0.10 * (n_bu - 0.5) + 0.08 * (n_or - 0.5))[:, None])
    uc_ = dik * orta(4.285 - Y, 0.004) * orta(Z + 8.95, 0.004) * orta(-9.20 - Z, 0.004)
    boyali(uc_ * 0.9, lin(0x988A74) * (1 + 0.12 * (n_or - 0.5) + 0.1 * (n_bu - 0.5))[:, None])
    CAMK = np.zeros(N_, np.float32)
    for yz_, sk_ in (('YL', ('k', 5.396, 5.513, -0.213, -0.135, 0.012)), ('YR', ('k', 5.383, 5.486, -0.207, -0.141, 0.012))):
        CAMK = np.maximum(CAMK, sekil_m(yz_, sk_))
        boya(0.45 * cerceve_m(yz_, sk_, 0.014, -0.010), KAH * 1.3)
    boyali(CAMK * 0.96, lin(0x15191C), 0.4)
    # Mandallar: kapağın üstünde ikişer yuva
    YARIK = np.zeros(N_, np.float32)
    for yz_, l_ in (('YL', [(5.905, -0.165), (6.03, -0.165), (-5.42, -0.035), (-5.30, -0.035), (-6.24, -0.232), (-6.01, -0.232), (-6.24, -0.345), (-6.01, -0.345)]), ('YR', [(5.905, -0.165), (6.02, -0.165), (-5.44, -0.045), (-5.32, -0.045)]),
                    ('Y', [(4.13, 0.79), (4.25, 0.79)]), ('ND', [(-1.64, -0.215), (-1.52, -0.215)])):
        for z_, y_ in l_:
            sk_ = ('k', z_ - 0.016, z_ + 0.016, y_ - 0.034, y_ + 0.034, 0.013)
            boya(0.40 * cerceve_m(yz_, sk_, 0.012, -0.007), KAH * 1.4)
            boya(0.55 * sekil_m(yz_, sk_), lin(0x6B655C)[None])
            YARIK = np.maximum(YARIK, 0.6 * sekil_m(yz_, ('k', z_ - 0.006, z_ + 0.006, y_ - 0.022, y_ + 0.022, 0.005)))
    for z_, y_, r_ in ((6.687, 0.44, 0.017),):
        YARIK = np.maximum(YARIK, sekil_m('YR', ('d', z_, y_, r_)))
    for z_, y_ in ((-5.289, -0.366), (-5.426, -0.366)):
        YARIK = np.maximum(YARIK, 0.5 * sekil_m('YL', ('d', z_, y_, 0.012)))
    for x_ in (0.24, -0.24):
        YARIK = np.maximum(YARIK, 0.75 * sekil_m('A', ('k', x_ - 0.009, x_ + 0.009, -0.065, 0.08, 0.008)))
    YARIK = np.maximum(YARIK, 0.7 * sekil_m('CL', ('k', -8.36, -8.17, 0.507, 0.53, 0.008)))
    boya(YARIK * 0.9, lin(0x1E1B18)[None])
    # Pencereli kapı: kuyruk nişancısının kapısındaki yuvarlak cam
    lomb = sekil_m('C', ('d', -7.29, 0.78, 0.026))
    boyali(lomb * 0.95, lin(0x1C2226), 0.4)
    # Kumanda yüzeylerinin önündeki yarık resimlerde boydan boya koyu: dümen ve kanatçık en belirgini, iç flap silik
    d_kn, d_yt = Z + 2.604 - 0.1675 * A, Z + 7.22 + 0.427 * (A - 0.37)
    MENT = np.maximum(dik * orta(np.abs(d_k2 - 0.009) - 0.015) * orta(1.2 - Y, 0.01) * orta(Y - 4.2, 0.004) * 0.62,
                      np.maximum(kan * orta(np.abs(d_kn - 0.002) - 0.010) * np.where(A > 4.16, 0.64, 0.34) * orta(1.1 - A) * orta(A - 10.4), yat * orta(np.abs(d_yt - 0.002) - 0.010) * 0.66 * orta(0.5 - A) * orta(A - 3.6)))
    boya(MENT, lin(0x2C2823)[None])
    K *= (1 + 0.06 * dik * orta(np.abs(d_k2 + 0.065) - 0.04, 0.01))[:, None]
    zt_ = np.interp(Y, IL_FIN[:, 0], IL_FIN[:, 2])
    K *= (1 + 0.09 * dik * orta(Z - zt_ - 0.084, 0.003) * orta(Y - 2.43, 0.003) * orta(1.2 - Y, 0.01))[:, None]
    YAZI = lin(0x37322B)
    for yz_, l_ in (('ND', [(2.52, 2.70, 0.03, 4), (-0.14, -0.045, -0.70, 3), (-0.58, -0.47, -0.70, 3), (-0.84, -0.735, -0.695, 3), (-1.66, -1.50, -0.30, 3), (-1.92, -1.78, -0.33, 4), (-1.92, -1.78, -0.03, 4)]),
                    ('YL', [(5.87, 6.06, -0.27, 3), (5.27, 5.37, -0.15, 3), (5.0, 5.20, -0.06, 4), (4.72, 4.86, 0.17, 4), (-5.46, -5.26, -0.14, 3), (-6.2, -6.05, -0.255, 2)]), ('YR', [(5.88, 6.04, -0.27, 3), (5.27, 5.36, -0.15, 3), (4.68, 4.80, 0.24, 4), (-5.48, -5.29, -0.15, 3), (-4.65, -4.52, -0.09, 3)]),
                    ('CL', [(-6.74, -6.53, 0.85, 3), (-5.55, -5.37, 0.90, 3)]), ('CR', [(-6.76, -6.55, 0.83, 3)]), ('FL', [(-8.47, -8.30, 3.62, 3), (-8.07, -7.96, 3.20, 3)]), ('FR', [(-8.36, -8.19, 3.62, 3), (-8.07, -7.96, 3.20, 3)])):
        for n_, (z0_, z1_, v0_, say_) in enumerate(l_):
            for q_ in range(say_):
                satir(yz_, z0_ + 0.012 * (q_ % 2), z1_ - 0.02 * ((q_ * 7 + n_) % 3), v0_ - 0.021 * q_, 0.011, YAZI, 17 * n_ + q_, 0.78)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi parça parça pas kahvesi; çizgi asıl kabartmadan, ışıktan okunur
    boyl = np.clip(BOY, 0, 1)
    metal = 1 - boyl
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    # Izgara her yerde aynı güçte değil: metre ölçeğinde bölge bölge kaybolur (resimlerdeki gibi)
    yer_ = 0.36 + 0.64 * np.clip((0.6 * g_((0.7, 1.1, 0.6), 41) + 0.4 * n_ta - 0.38) / 0.22, 0, 1)
    kir_g = np.where(gvd, 0.95, np.where(nas, 1.0, np.where(dik, 0.75, np.where(NY > 0, 0.95, 0.8)))).astype(np.float32) * (1 - 0.4 * boyl) * arm
    # Perçin sırasının çukurunda kir: ince karelerin sınırı
    boya(np.clip(yer_ * cek * np.where(dik, 0.030, np.where(kuy, 0.030, 0.044)) * (0.75 + 0.5 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - 0.5 * boyl) * arm, KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.015 + 0.050 * lek) * (0.45 + 0.55 * ky_) * kir_g, lin(0x5C5245) * 1.35)
    # Dikişlerin çevresinde geniş ve yumuşak kahverengi
    gh = cav2.reshape(TEX // 4, 4, TEX // 4, 4).mean((1, 3))
    gh = f1_(bula(np.repeat(np.repeat(bula(gh, 7), 4, 0), 4, 1), 6))
    gh = np.clip(gh * 5.0, 0, 1) * yum((g_((3.1, 3.1, 3.1), 6) - 0.38) / 0.24) * (1 - 0.5 * boyl) * arm
    K = K * (1 - (gh * np.where(kuy, 0.045, np.where(nas, 0.045, 0.035)))[:, None] * np.array([0.84, 1.0, 1.20], np.float32))
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.008 + 0.024 * lek) * kir_g * yer_, KAH * 1.5)
    guc_ = np.where(kan, 0.165, np.where(yat, 0.205, np.where(dik, 0.30, np.where(nas, 0.42, np.where(kab, 0.42, 0.39)))))
    boya(np.clip(cv * 1.7 - 0.22, 0, 1) * guc_ * (0.50 + 0.50 * ky_) * (0.75 + 0.45 * n_or) * (0.5 + 0.5 * arm) * (1 - 0.3 * boyl), KAH * 0.72)
    nk_ = np.clip(pr * 1.7, 0, 1)
    boya(yer_ * nk_ * np.clip(np.where(gvd | nas, 0.31, np.where(kuy, 0.19, 0.37)) * (0.7 + 0.5 * n_or), 0, 0.9) * (1 - 0.35 * boyl) * (0.6 + 0.4 * arm), KAH * 0.95)
    # Levha kenarı sürtünmeden parlar
    K *= (1 + 0.10 * np.clip(ken, 0, 1) * metal * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]
    # Kanadın iki parçasını birleştiren sıra (x 1,235): iki yanında pas halkalı uzun yuvalar
    fm_ = np.minimum(np.abs(A - 1.205), np.abs(A - 1.265))
    fz_ = np.abs(np.mod(Z, 0.085) - 0.0425)
    fr_ = np.hypot(np.maximum(fz_ - 0.012, 0), fm_)
    fk_ = kan * (np.abs(NY) > 0.3) * orta(Z - 0.72, 0.01) * orta(-2.28 - Z, 0.01)
    boya(fk_ * orta(np.abs(fr_ - 0.0085) - 0.003) * 0.24, lin(0x7A6248)[None])
    boya(fk_ * orta(fr_ - 0.0045) * 0.20, lin(0x47413A)[None])

    # ---- Akıntı ve bulaşık: çerçevelerin ardında yukarıdan aşağı, dikişlerin altından incelen izler, karında yağ
    sm_ = np.zeros(N_, np.float32)
    for z0_, gu_ in ((7.06, 0.6), (6.38, 0.4), (5.47, 0.6), (4.98, 0.6), (4.43, 0.7), (2.83, 0.8), (1.41, 0.7), (0.06, 0.6), (-1.87, 0.7), (-3.72, 0.8), (-5.6, 0.9), (-6.74, 0.9), (-7.56, 0.4)):
        sm_ = np.maximum(sm_, gvd * gu_ * (Z < z0_ + 0.004) * np.exp(-np.clip(z0_ - Z, 0, 1) / 0.026))
    for z0_, gu_ in ((2.49, 0.9), (1.45, 0.8), (-1.035, 0.8), (-2.03, 0.9), (-3.32, 0.8)):
        sm_ = np.maximum(sm_, nas * gu_ * (Z < z0_ + 0.004) * np.exp(-np.clip(z0_ - Z, 0, 1) / 0.030))
    cev_ = np.where(nas, fn_ * 0.72, fi_ * r_g).astype(np.float32)
    sm_ = sm_ * np.clip((0.55 * fbm(cev_ * 27, Z * 3.1, YAN * 3 + 1, 2).astype(np.float32) + 0.45 * fbm(cev_ * 61, Z * 5.3, YAN * 3 + 7, 2).astype(np.float32) - 0.43) / 0.14, 0, 1) * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.34) / 0.2, 0, 1)
    boya(0.23 * sm_ * (1 - 0.7 * boyl), lin(0x514A40)[None])
    # Yanlarda ince düşey izler; altta sıklaşır
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    d3 = fbm(Z * 62.0 + 3 * YAN, Y * 2.6 + 2, Z * 0 + 6, 2).astype(np.float32)
    dik_i = np.clip(1.15 - np.abs(NY) * 0.9, 0, 1) * (1 - 0.7 * boyl) * (gvd | nas)
    alt_ = np.where(nas, np.clip((0.1 - Y) / 0.8, 0, 1), np.clip((0.25 - Y) / 0.8, 0, 1)).astype(np.float32)
    dus = np.clip((0.5 * d1 + 0.3 * d2 + 0.2 * d3 - 0.45) / 0.17, 0, 1) * dik_i
    K = K * (1 - ((0.018 + 0.026 * alt_) * dus)[:, None] * np.array([0.88, 1.0, 1.15], np.float32))
    K *= (1 + 0.03 * dik_i * np.clip((0.44 - 0.6 * d1 - 0.4 * d3) / 0.14, 0, 1))[:, None]
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.48) / 0.16, 0, 1)
    sz_ = np.zeros(N_, np.float32)
    for m_, l_ in ((gvd, ((0.51, 5.45, 7.3, 0.3, 0.7), (-0.40, 5.5, 7.1, 0.30, 1.0), (-0.21, 2.9, 4.95, 0.35, 0.9), (0.40, 2.9, 4.8, 0.3, 0.5), (-0.55, 4.55, 5.25, 0.3, 0.9), (0.26, -5.6, -3.8, 0.32, 0.8), (-0.455, -8.3, -4.2, 0.28, 1.0), (0.50, -7.45, -6.95, 0.34, 0.9),
                          (0.38, -8.4, -6.95, 0.3, 0.8), (-0.08, 5.84, 6.10, 0.42, 0.8), (-0.21, 5.38, 5.52, 0.35, 1.0), (-0.275, -5.5, -5.22, 0.3, 0.9), (-0.39, -6.28, -5.97, 0.25, 0.9), (0.20, -8.2, -6.9, 0.3, 0.6))),
                  (nas, ((0.13, 1.5, 2.45, 0.34, 0.8), (0.09, -1.0, 1.4, 0.3, 0.8), (0.17, -3.2, -2.05, 0.3, 0.9), (-0.61, 1.1, 1.45, 0.3, 0.9), (-0.665, -2.0, 0.0, 0.3, 1.0), (-0.55, -3.2, -2.05, 0.2, 0.9), (-0.40, -1.7, -1.46, 0.26, 1.0), (-0.70, 2.5, 3.3, 0.3, 0.7), (0.40, 2.5, 3.4, 0.35, 0.5)))):
        for y0_, z0_, z1_, bo_, gu_ in l_:
            sz_ = np.maximum(sz_, m_ * gu_ * np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(np.clip(0.11 * sz_ * ak_, 0, 0.5) * (np.abs(NX) > 0.25) * (1 - 0.75 * boyl), lin(0x625849)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar
    bant = np.zeros(N_, np.float32)
    for z_, ge_, gu_ in ((4.43, 0.05, 0.6), (3.62, 0.04, 0.4), (2.83, 0.05, 0.8), (2.1, 0.04, 0.4), (1.41, 0.05, 0.8), (0.72, 0.04, 0.4), (0.06, 0.05, 0.8), (-0.9, 0.04, 0.4), (-1.87, 0.05, 0.8), (-2.8, 0.04, 0.4), (-3.72, 0.05, 0.7), (-5.6, 0.05, 0.7), (-6.8, 0.05, 0.6)):
        bant = np.maximum(bant, gvd * gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    for z_, ge_, gu_ in ((2.49, 0.05, 0.8), (1.45, 0.05, 0.7), (-2.03, 0.05, 0.8), (-3.32, 0.05, 0.8)):
        bant = np.maximum(bant, nas * gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1)) * (1 - 0.8 * boyl)
    K = K * (1 - (0.032 * bant)[:, None] * np.array([0.90, 1.0, 1.12], np.float32))
    # Karın ve naselin altı: silme bulutları, yağ ve hidrolik izleri; hepsi geriye akar
    s1 = fbm(XG * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = np.where(gvd, np.clip((-0.62 - Y) / 0.26, 0, 1), np.where(nas, np.clip((-0.60 - Y) / 0.3, 0, 1), 0)).astype(np.float32)
    boya(altm * (0.06 + 0.14 * np.clip((fbm(XG * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.7 * boyl), lin(0x625A4D)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for m_, a0_, z0_, w0_, b_, gu_ in ((gvd, 0, 4.7, 0.32, 1.7, 0.30), (gvd, 0, -2.55, 0.45, 2.4, 0.28), (gvd, 0, -6.4, 0.34, 1.6, 0.26), (nas, 1, -0.75, 0.36, 2.2, 0.30), (nas, 1, 2.4, 0.4, 1.2, 0.22)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * m_ * (NY < -0.3) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-((XN if a0_ else A) / w0_) ** 2), 0, 0.6), lin(0x3E342A)[None])
    # Burundaki iki topun ardında barut isi: geriye uzanan ince duman
    ge = 7.25 - Z
    q = gov * np.clip(1.25 - np.abs(Y + 0.53 + 0.05 * np.clip(ge, 0, 2)) / (0.05 + 0.055 * np.clip(ge, 0, 1.4)), 0, 1) * np.clip((ge + 0.1) / 0.15, 0, 1) * np.clip(1 - ge / 1.35, 0, 1) * (A > 0.2)
    boya(np.clip(q * 0.62 * (0.5 + 1.1 * (fbm(Y * 24 + 3, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32) - 0.3)), 0, 0.6), lin(0x322D27)[None])
    # Kuyruk taretinin yarıklarında is ve yağ
    boya(tar * np.clip(1 - np.abs(A - 0.108) / 0.075, 0, 1) * 0.35 * np.clip(0.4 + n_or, 0, 1), lin(0x4A443B)[None])

    # ---- Kanat ve yatay kuyruk: uçuş yönünde ince izler, dikişlerin ardında pas akıntısı, menteşenin önünde açık şerit, kökte basılan yer
    s3 = fbm(XG * 19 + 3, Z * 0.8 + 4 + 0.5 * XG, Z * 0 + 3, 3).astype(np.float32)
    s4 = fbm(XG * 41 + 1, Z * 1.6 + 2, Z * 0 + 7, 2).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.026 * iz3 * kuy * arm)[:, None] * np.array([0.90, 1.0, 1.15], np.float32))
    pas = np.zeros(N_, np.float32)
    for P_, m_, bo_, gu_ in ((IL_ON, kan, 0.22, 0.9), (IL_OR, kan, 0.20, 0.8), (IL_AR, kan, 0.18, 0.6), (IL_Y1, yat, 0.20, 0.8), (IL_Y2, yat, 0.16, 0.8), (IL_Y3, yat, 0.14, 0.7)):
        ge = -cg_(P_)
        pas = np.maximum(pas, m_ * gu_ * np.clip(ge / 0.008, 0, 1) * np.clip(1 - ge / (bo_ * (0.4 + 1.2 * n_ta)), 0, 1))
    for m_, ge in ((kan, -2.504 + 0.1675 * A - Z), (yat, -(Z + 7.22 + 0.427 * (A - 0.37)))):
        pas = np.maximum(pas, m_ * 0.9 * np.clip(ge / 0.008, 0, 1) * np.clip(1 - ge / 0.16, 0, 1))
    pas = pas * np.clip((0.55 * s3 + 0.45 * s4 - 0.46) / 0.13, 0, 1) * (NY > 0) * arm
    boya(np.clip(pas * 0.145, 0, 0.5), lin(0x6E6252)[None])
    mb_ = Z + 2.604 - 0.1675 * A
    K *= (1 + 0.07 * kanU * np.clip(mb_ / 0.004, 0, 1) * np.clip((0.10 - mb_) / 0.004, 0, 1))[:, None]
    boya(kanU * 0.18 * np.clip((1.9 - A) / 0.9, 0, 1) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1), lin(0x7E7768)[None])
    boya(kuy * (NY < 0) * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.14, lin(0x6E675B)[None])
    # Kökte ve naselin iki yanında kanadın üstüne sıvanan kir; nasel arkasından kanada vuran is
    kk_ = kanU * np.maximum(np.exp(-((A - 0.98) / 0.12) ** 2), np.exp(-((np.abs(A - 3.42) - 0.70) / 0.10) ** 2) * (Z < 0.8) * (Z > -2.7))
    boya(0.20 * kk_ * (1 - 0.8 * KOK) * np.clip((n_or * 0.6 + n_bu * 0.4 - 0.36) / 0.24, 0, 1), lin(0x665B49)[None])
    # Hücum kenarında toz ve ince aşınma
    le_ = np.clip((NZ2 - 0.6) / 0.3, 0, 1) * (kuy | dik)
    K *= (1 - 0.09 * le_ * np.clip((n_in - 0.4) / 0.2, 0, 1))[:, None]
    # Kanat ucundaki yama ve kapakların kendi kahvesi
    boya(0.14 * sekil_m('WU', ('k', -0.23, 0.16, 9.41, 9.88, 0.01), 0.002), lin(0x8D877B) * (1 + 0.2 * (n_or - 0.5))[:, None])
    for sk_ in (('c', [(7.365, -0.174), (7.665, -0.181), (7.60, -0.44), (7.362, -0.448)]), ('c', [(7.095, -0.162), (7.365, -0.174), (7.362, -0.448), (7.095, -0.405)])):
        boya(0.22 * sekil_m('YL', sk_, 0.002), lin(0x857E71) * (1 + 0.25 * (n_or - 0.5))[:, None])
    boya(0.22 * sekil_m('YR', ('c', [(7.09, -0.17), (7.38, -0.17), (7.38, -0.44), (7.09, -0.41)]), 0.002), lin(0x857E71) * (1 + 0.25 * (n_or - 0.5))[:, None])

    # ---- Dikey kuyruk: kirişin ardında kısa koyu yatay izler, yatık kir, dibinde sarımsı leke
    ge = -d_k1
    t1 = np.clip((fbm(Y * 17 + 3 * YAN, Z * 0.9, Z * 0 + 2, 3).astype(np.float32) - 0.47) / 0.12, 0, 1)
    boya(dik * 0.17 * arm * t1 * np.clip(ge / 0.01, 0, 1) * np.clip(1 - ge / (0.12 + 0.5 * n_ta), 0, 1), lin(0x5E5243)[None])
    kd2 = dik * np.clip((fbm((Z + 0.75 * Y) * 9, Y * 1.1, Z * 0 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.03 * kd2 * arm)[:, None] * np.array([0.88, 1.0, 1.15], np.float32))
    boya(dik * 0.12 * np.clip((1.55 - Y) / 0.4, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1), lin(0x74684F)[None])
    # Menteşe ayaklarının ardında geriye uzanan kısa is
    for y0_ in (4.088, 3.516, 2.546, 1.596):
        ge = -7.472 - 0.698 * (y0_ - 1.438) - 0.015 - Z
        q = dik * np.exp(-((Y - y0_ + 0.012 * np.clip(ge, 0, 1) - 0.008 * (n_in - 0.5)) / (0.011 + 0.03 * np.clip(ge, 0, 0.5))) ** 2) * np.clip(ge / 0.01, 0, 1) * np.clip(1 - ge / 0.42, 0, 1)
        boya(np.clip(q * 0.36 * (0.5 + 0.9 * fbm(Y * 70, Z * 2.0, Z * 0 + 9, 2).astype(np.float32)), 0, 0.5), lin(0x453C31)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(XG * 60, Y * 60, Z * 5, 2), fbm(XG * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1)
    K *= (1 + 0.12 * cx_ * arm)[:, None]
    # İnce kir lekeleri her yerde
    K *= (1 - arm * (0.06 * np.clip((n_in - 0.6) / 0.2, 0, 1) + 0.035 * np.clip((n_or - 0.55) / 0.2, 0, 1)))[:, None]

    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar): kanat ve kuyruk mat kaplama, yarı metal
    PAY1 = np.clip(BOY, 0, 1)
    PAY1 = np.maximum(PAY1, np.where(egz | dud_ic, 0.7, np.where(dik | kab, 0.505, np.where(kpk | tar, 0.48, np.where(kuy, 0.505, 0.495)))))
    PAY1 = np.maximum(PAY1, np.clip(0.495 + 0.06 * sm_ + 0.10 * altm * yg_ + 0.04 * sz_ * ak_, 0, 0.60) * (gvd | nas))  # kir metalin parlamasını örter
    PAY1 = np.maximum(PAY1, 0.46 * lul)
    KIR1 = np.clip(0.34 * altm + 0.14 * dus * (0.6 + 0.6 * alt_) + 0.30 * sm_ + 0.16 * bant + 0.16 * np.clip(halo * 2.2, 0, 1) * lek + 0.26 * sz_ * ak_ + 0.3 * pas + 0.25 * isi, 0, 1)

    # ---- Çıktı: adaların kenarı komşu boş piksellere taşar (açık metal bantların UV dikişinde koyu çizgi çıkmasın)
    def tasir(a_, bos):
        t_ = np.zeros((TEX * TEX,) + a_.shape[1:], np.float32)
        t_[ci2] = a_
        t_ = t_.reshape((TEX, TEX) + a_.shape[1:])
        dolu = cov0.copy()
        for _ in range(8 if KARO else 6):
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
    col = tasir(np.clip(K, 0, 1).astype(np.float32), lin(0xA3A29F))
    cov2[...] = True
    # ---- Parlaklık: cila levhadan levhaya ve bulut bulut değişir; kir ve mat boya söndürür (kullanıcı: "ayna gibi" olmasın)
    g1 = 0.635 + 0.13 * (hr_ - 0.5) + 0.02 * (hk_ - 0.5) + 0.10 * b1 + 0.07 * b2 + 0.04 * cz
    g1 = np.where(kuy, 0.585 + 0.10 * (hr_ - 0.5) + 0.02 * (hk_ - 0.5) + 0.09 * b1 + 0.06 * b2 + 0.06 * iz, np.where(dik | kab, 0.60 + 0.09 * (hr_ - 0.5) + 0.02 * (hk_ - 0.5) + 0.09 * b1 + 0.06 * b2, g1))
    g1 = g1 + (0.605 + 0.09 * b1 + 0.06 * b2 - g1) * KOK
    g1 = np.where(tar, 0.68 + 0.08 * b1 + 0.06 * b2, np.where(kpk, 0.60 + 0.09 * b1 + 0.07 * b2, g1))
    g1 = g1 * (1 - lul) + (0.54 + 0.12 * b1 + 0.12 * (ban_ - 0.45)) * lul
    g1 = np.where(dud & ~dud_ic, 0.70 + 0.1 * b1, g1)
    g1 = g1 * (1 - 0.36 * KIR1)
    bp_ = 0.40 + 0.14 * b1 + 0.10 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    bp_ = np.where((CAMK > 0.5) | (lomb > 0.5), 0.88, bp_)
    b0_ = np.clip(BOY, 0, 1)
    g1 = g1 * (1 - b0_) + bp_ * (1 - 0.3 * KIR1) * b0_
    g1 = np.where(egz, 0.12, np.where(dud_ic, 0.35, g1)) * (1 - 0.9 * YARIK)
    g1 = g1 * (1 - 0.10 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - np.where(kuy, 0.12, 0.20) * np.clip(cv * 1.4, 0, 1)) * (1 - 0.7 * np.clip(MENT, 0, 1))
    IL_PARLAK, IL_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
    # Takım kapakları açık pişer: kapalıyken gövdeyle bir olan yüzlerde ve yuvaların çevresinde gölge tutulmaz ('golge' adımı okur)
    IL_ACIK = np.zeros((TEX * TEX,), np.float32)
    IL_ACIK[ci2] = np.maximum(np.maximum(gov * np.clip((-0.62 - Y) / 0.08, 0, 1) * np.clip((6.85 - Z) / 0.12, 0, 1) * np.clip((Z - 4.35) / 0.12, 0, 1),
                                         nas * np.clip((-0.30 - Y) / 0.10, 0, 1) * np.clip((1.45 - Z) / 0.15, 0, 1) * np.clip((Z + 1.1) / 0.15, 0, 1)), kpk * 1.0)
    IL_ACIK = IL_ACIK.reshape(TEX, TEX)
    print('PARLAKLIK orta', round(float(np.median(g1)), 3), {k_: round(float(np.median(g1[m_])), 3) for k_, m_ in M.items() if m_.any()})
    del F, K

if ADIM == 'parlaklik':
    spec, PAINT2 = IL_PARLAK, IL_BOYA

    # Oyuklardaki gölge ('ao' adımı okur): resimlerde kanat ve kuyruk dikişleri gövdeninkinden silik
    IL_OYUK = np.full((TEX * TEX,), 0.34, np.float32)
    IL_OYUK[ci2] = np.where(kuy, 0.115, np.where(dik, 0.18, 0.245))
    IL_OYUK = IL_OYUK.reshape(TEX, TEX)

if ADIM == 'ao':
    _o = np.maximum(cav2, 0.8 * groove2)
    aov = aov / (1 - 0.4 * _o) * (1 - IL_OYUK * _o)

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    a_ = np.maximum(a_, 0.94 * IL_ACIK)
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
