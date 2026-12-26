# B-66B'nin kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis, boya,
# parlaklik, ao); değişkenler doku.py ile ortaktır. z ileri, y yukarı (y = −2,2 yer), +x sol kanat. Uçak yerde burnu 2,6° yukarıda durur:
# gövdenin çerçeveleri s = z + 0,0452 y'de sabittir. Dikiş, kapak ve yazı yerleri fotoğraflardan ve üç görünüş çiziminden. Birlik ve pilot
# işareti yoktur.
# Kanat satırları (models.ts DES_WING): x, hücum kenarı z, y, firar kenarı z, y, kalınlık oranı
B6_W = np.array([
    [0, 4.05, 1.146, -1.7, 0.69, 0.096], [0.82, 4.05, 1.146, -1.7, 0.69, 0.096], [1.1, 3.82, 1.13, -1.7, 0.69, 0.1], [4.06, 1.443, 0.955, -2.25, 0.66, 0.0855],
    [6.37, -0.412, 0.782, -3.4, 0.543, 0.0835], [10.77, -3.946, 0.314, -5.591, 0.182, 0.082], [10.87, -4.05, 0.302, -5.64, 0.175, 0.078],
    [10.96, -4.25, 0.286, -5.68, 0.172, 0.07], [11.02, -4.55, 0.262, -5.7, 0.17, 0.056], [11.05, -5, 0.226, -5.7, 0.17, 0.03]], np.float64)
# Nasel (DES_POD): z, yarı en, üst, alt, en geniş yer
B6_P = np.array([
    [-1.47, 0.335, -0.26, -0.93, -0.595], [-1, 0.425, -0.13, -0.99, -0.56], [-0.5, 0.51, -0.02, -1.07, -0.52], [0, 0.565, 0.04, -1.15, -0.49], [1, 0.6, 0.1, -1.23, -0.46],
    [2, 0.61, 0.16, -1.25, -0.44], [3, 0.595, 0.205, -1.2, -0.42], [3.5, 0.57, 0.215, -1.14, -0.41], [4, 0.54, 0.22, -1.06, -0.39], [4.5, 0.48, 0.17, -0.95, -0.36], [4.75, 0.43, 0.1, -0.8, -0.345]], np.float64)
B6_PX = 4.153
# Dikey kuyruk (y, z): hücum kenarı, firar kenarı, dümen menteşesi
B6_KH = [(0.7, -1.2), (1.0, -3.0), (1.22, -4.0), (1.5, -5.0), (1.93, -6.0), (2.55, -7.0), (3.33, -8.0), (4.07, -9.0), (4.45, -9.545), (4.6, -9.735), (4.75, -9.94), (4.86, -10.13), (4.935, -10.36), (4.968, -10.62)]
B6_KF = [(1.08, -10.09), (1.215, -10.215), (1.4, -10.3), (1.65, -10.4), (2.02, -10.545), (2.6, -10.765), (3.33, -11.04), (4.07, -11.3), (4.45, -11.445), (4.75, -11.48), (4.86, -11.44), (4.968, -11.05)]
B6_KM = [(0.7, -8.92), (1.0, -9.09), (1.22, -9.21), (1.5, -9.37), (1.93, -9.61), (2.55, -9.95), (3.33, -10.38), (4.07, -10.79), (4.45, -11.0)]
# Gövdenin kesit köşeleri (z, y): sırt ile yanın, yan ile karnın birleştiği yer
B6_ESIK = [(-10.2, 0.3), (-6, 0.5), (-3, 0.66), (0, 0.78), (3, 0.92), (5.6, 1.0), (8.3, 1.0), (8.6, 0.99), (8.9, 0.93), (9.35, 0.82), (10, 0.66), (10.5, 0.52), (11, 0.34), (11.2, 0.27), (11.42, 0.153)]
B6_DIP = [(-10.2, -0.72), (-6, -1.02), (-3.05, -1.09), (-0.25, -1.075), (5, -0.84), (9, -0.48), (10.5, -0.22), (11.2, 0.03), (11.42, 0.142)]


def b6_cz(v, pts):
    # Kırık çizgi: v'ye göre değer (noktalar her sırada verilebilir)
    q_ = sorted(pts)
    return np.interp(v, [p[0] for p in q_], [p[1] for p in q_])


def b6_kanat(a, z_):
    # Kanat profili: veter oranı, orta çizgi y, yarı kalınlık, veter (models.ts DES_FOIL)
    zl, yl, zt, yt, kal = (np.interp(a, B6_W[:, 0], B6_W[:, i]) for i in (1, 2, 3, 4, 5))
    c_ = zl - zt
    u_ = np.clip((zl - z_) / c_, 0, 1)
    k_ = 2.292 * np.sqrt(u_) - 1.5189 * u_ + 4.6089 * u_ ** 2 - 12.1147 * u_ ** 3 + 8.434 * u_ ** 4 - 1.6955 * u_ ** 5
    return u_, yl + (yt - yl) * u_ + 0.045 * np.clip((a - 1.1) / 2.5, 0, 1) * c_ * u_ * (1 - u_), c_ * kal * 0.5 * k_ + 0.003 * u_, c_


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra): gövde sırt, karın ve iki yan olarak gerçek köşelerinden, boyuna üç yerden bölünüp açılır
    # (servis yazısı ve yıldız bölünmez), burun iki yarım koni, naseller dış ve iç yarı. Sağdaki nasel, pilon, lüle, yatay kuyruk ve
    # hareketli parçalar soldakinin dokusunu paylaşır (üstlerinde okunur yazı yok). Başka parçanın içinde kalan yüzler küçülür
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')

    def b6_yuz(me):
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

    def b6_parcalar(tri, nv):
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

    B6Y = {o.name: b6_yuz(o.data) for o in objs}
    agac = BVHTree.FromPolygons([tuple(v) for v in B6Y['solid'][0].reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(B6Y['solid'][0]))])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def b6_acik(P, nn):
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

    for o in objs:
        me = o.data
        P, c, nn, A, tri = B6Y[o.name]
        acik = b6_acik(P, nn)
        ustu, sol = nn[:, 1] > 0, c[:, 0] > 0
        if o.name == 'solid':
            # Öbeklerin türü: 1 gövde, 2 kanat, 3 dikey kuyruk, 4 nasel, 5 pilon, 6 lüle, 7 yatay kuyruk, 0 küçük parçalar
            pk_ = b6_parcalar(tri, len(me.vertices))
            tur = np.zeros(len(A), np.int64)
            for i in np.unique(pk_):
                m = pk_ == i
                lo, hi, al = c[m].min(0), c[m].max(0), A[m].sum()
                ox = abs(lo[0] + hi[0]) / 2
                tur[m] = (1 if al > 60 and hi[2] > 10 else 2 if hi[0] > 9 and lo[0] < -9 else 3 if hi[1] > 4 and al > 5 else 4 if ox > 3.5 and al > 15 else
                          5 if ox > 3.9 and al > 4 and hi[2] > 2 else 6 if ox > 3.5 and hi[2] < -0.9 and al > 0.8 else 7 if al > 7 and lo[2] < -10 else 0)
            print('OBEKLER', {int(t): round(float(A[tur == t].sum()), 1) for t in np.unique(tur)})
            ust_f = (P[:, :, 1] - b6_cz(P[:, :, 2], B6_ESIK)).min(1) > -0.03
            alt_f = (P[:, :, 1] - b6_cz(P[:, :, 2], B6_DIP)).max(1) < 0.03
            bol = np.digitize(P[:, :, 2].max(1), [-3.04, 4.41, 9.21])
            yer = np.where(bol == 3, np.where(sol, 2, 3), np.where(ust_f, 0, np.where(alt_f, 1, np.where(sol, 2, 3))))
            icl = ((c[:, 0] - B6_PX) * nn[:, 0] + (c[:, 1] - np.interp(c[:, 2], B6_P[:, 0], B6_P[:, 4])) * nn[:, 1]) < 0
            sn = (tur == 4) & sol
            harita = np.where(tur == 1, 1 + yer + 10 * bol, np.where(sn, 60 + (c[:, 0] > B6_PX) + 2 * icl, 0))
            # Açma: harita sınırları dikiş
            kenar = {}
            for f in np.flatnonzero(harita > 0).tolist():
                a, b, d = tri[f].tolist()
                for e_ in ((a, b), (b, d), (d, a)):
                    kenar.setdefault((min(e_), max(e_)), []).append(f)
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
            me.polygons.foreach_set('select', harita > 0)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, correct_aspect=True, margin=0.0)
            bpy.ops.object.mode_set(mode='OBJECT')
            me.edges.foreach_set('use_seam', np.zeros(len(me.edges), bool))
            sinif = np.where(harita > 0, harita, 100 + 10 * tur + sol)
            gg = np.select([bol == 3, yer == 0, yer == 1, bol == 1], [0.86, np.where(bol == 2, 1.0, 0.92), 0.8, 1.0], 1.12)
            ag = np.select([tur == 1, tur == 2, tur == 3, tur == 4, tur == 5, tur == 6, tur == 7],
                           [gg, np.where(np.abs(c[:, 0]) < 1.05, 0.88, np.where(ustu, 1.0, 0.8)), 1.04, np.where(icl, 0.5, np.where(np.abs(c[:, 0]) > B6_PX, 1.04, 0.88)), 0.88, 0.8, np.where(ustu, 0.95, 0.8)], 0.88)
            ag = np.where(acik < 0.04, 0.15, np.where(acik < 0.14, np.minimum(ag, 0.55), ag))
            sinif = sinif + 1000 * (acik < 0.04)
            B6_KOP = (tur >= 4) & ~sol  # sağdakiler: soldakinin dokusu
            B6_ASL = (tur >= 4) & sol
        else:
            ag = {'j:rudder': np.full(len(A), 1.04), 'j:taret0': np.full(len(A), 0.95), 'j:ortuL': np.full(len(A), 1.0), 'j:kapak3L': np.full(len(A), 0.8),
                  'j:bayL': np.full(len(A), 0.8), 'j:kapakN': np.full(len(A), 0.8)}.get(o.name, np.where(ustu, 0.96, 0.8))
            ag = np.where(acik < 0.05, 0.35, np.where(acik < 0.2, np.minimum(ag, 0.6), ag))
            sinif = 1 * (acik < 0.05)
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2)
        if o.name == 'solid':
            # Kuyruk radarının kubbesi (models.ts desTurret) tek parça, dikişsiz: arka ucundan dışa açılan disk. Yarıçap yüzeydeki yol,
            # gövde kabuğunun altında kalan ön ucu kısaltılmış
            r_ = np.hypot(P[..., 0], P[..., 1] - 0.41)
            z_ = P[..., 2]
            m = (np.abs(r_ - np.interp(z_, [-10.518, -10.5072, -10.4754, -10.4249, -10.359, -10.2823, -10.2, -9.93, -9.62], [0, 0.0823, 0.159, 0.2249, 0.2754, 0.3072, 0.318, 0.316, 0.306])) < 0.002) & (z_ < -9.6) & (z_ > -10.53)
            m = m.all(1)
            print('KUBBE', int(m.sum()), 'yüz', round(float(A[m].sum()), 2), 'm2')
            yl_ = np.where(z_ < -10.2, 0.318 * np.arccos(np.clip((-10.2 - z_) / 0.318, 0, 1)), 0.4995 + np.minimum(z_ + 10.2, 0.34) + 0.15 * np.clip(z_ + 9.86, 0, 1))
            uv[m] = (np.stack([-P[..., 0], P[..., 1] - 0.41], -1) * (yl_ / np.maximum(r_, 1e-6))[..., None])[m]
            sinif[m], ag[m] = 990, 1.15
        uv = uv + (np.unique(sinif, return_inverse=True)[1] * 3.0)[:, None, None] * np.array([1.0, 0.0])
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
        me.update()
        for ada in mesh_utils.mesh_linked_uv_islands(me):
            ada = np.array(ada)
            q = uv[ada]
            au = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum() / 2
            g_ = math.sqrt(A[ada].sum() / max(au, 1e-12)) * float((ag[ada] * A[ada]).sum() / max(A[ada].sum(), 1e-12)) * 0.02
            m_ = q.reshape(-1, 2).mean(0)
            uv[ada] = (q - m_) * g_ + m_
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))

    def b6_paketle(adalar, G=1024, pay=1.0, tur=4):
        # Adaları karenin içine bit eşlem üzerinde yerleştirir: büyükten küçüğe, dört yönde denenip en alttaki boş yere. Blender'ın
        # paketleyicisi içbükey parçaların (kanat, gövde yanı) arasını boş bırakıyordu. adalar: [(yüz, 3, 2)]; dönen: aynı sırada 0..1 uv
        hz = []
        for q in adalar:
            p = np.unique(np.round(q.reshape(-1, 2), 7), axis=0)
            en = (1e9, None)
            for a in np.radians(np.arange(0, 90, 1.5)):
                R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
                e = np.ptp(p @ R, axis=0)
                if e[0] * e[1] < en[0] - 1e-12:
                    en = (e[0] * e[1], R)
            q = q @ en[1]
            hz.append(q - q.reshape(-1, 2).min(0))
        kutu = np.array([q.reshape(-1, 2).max(0) for q in hz])
        d = pay + 0.71
        H_ = G * 5 // 4

        def maske(q, s):
            p = q * s + pay + 1
            W, H = np.ceil(p.reshape(-1, 2).max(0) + pay + 1).astype(int)
            m = np.zeros((H, W), bool)
            lo, hi = np.maximum(np.floor(p.min(1) - d).astype(int), 0), np.ceil(p.max(1) + d).astype(int)
            for t, (x0, y0), (x1, y1) in zip(p, lo, hi):
                xs, ys = np.arange(x0, min(x1, W)) + 0.5, np.arange(y0, min(y1, H))[:, None] + 0.5
                e = np.roll(t, -1, 0) - t
                yon = 1.0 if e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0] >= 0 else -1.0
                ic = np.ones((len(ys), len(xs)), bool)
                for k in range(3):
                    L = math.hypot(*e[k])
                    if L > 1e-9:
                        ic &= (e[k, 0] * (ys - t[k, 1]) - e[k, 1] * (xs - t[k, 0])) * yon >= -d * L
                m[y0:y0 + len(ys), x0:x0 + len(xs)] |= ic
            return m, p

        def dene(s):
            dolu = np.zeros((H_, G), np.float32)
            yer = [None] * len(hz)
            ms = [maske(q, s) for q in hz]
            al = [m.sum() for m, p in ms]
            tepe = 0
            for i in sorted(range(len(hz)), key=lambda i: -al[i]):
                m = ms[i][0]
                en = None
                buyuk = max(m.shape) > 36
                if buyuk:
                    F = np.fft.rfft2(dolu)
                else:
                    T = np.zeros((H_ + 1, G + 1), np.float32)
                    T[1:, 1:] = dolu.cumsum(0).cumsum(1)
                for k in range(4 if buyuk else 2):
                    if k:
                        m = m[::-1].T
                    h, w = m.shape
                    if w > G or h > H_:
                        continue
                    if buyuk:
                        bos = np.fft.irfft2(F * np.conj(np.fft.rfft2(m.astype(np.float32), (H_, G))), (H_, G))[:H_ - h + 1, :G - w + 1] < 0.5
                    else:
                        bos = T[h:, w:] - T[:-h, w:] - T[h:, :-w] + T[:-h, :-w] < 0.5
                    j = int(np.argmax(bos))
                    if not bos.flat[j]:
                        continue
                    y, x = divmod(j, bos.shape[1])
                    if en is None or (y + h, x) < en[0]:
                        en = ((y + h, x), k, x, y, m)
                if en is None:
                    return None, H_
                _, k, x, y, m = en
                dolu[y:y + m.shape[0], x:x + m.shape[1]] += m
                yer[i] = (k, x, y)
                tepe = max(tepe, y + m.shape[0])
            cik = []
            for (m, p), (k, x, y) in zip(ms, yer):
                H, W = m.shape
                for _ in range(k):
                    p = np.stack([H - p[..., 1], p[..., 0]], -1)
                    H, W = W, H
                cik.append((p + [x, y]) / G)
            return cik, tepe

        s = G * math.sqrt(1.08 / (kutu.prod(1).sum()))
        en = None
        for t in range(tur):
            cik, tepe = dene(s)
            print('PAKET tur', t, 'ölçek', round(s, 2), 'yükseklik', round(tepe / G, 3))
            if cik is not None and tepe <= G and (en is None or s > en[0]):
                en = (s, cik)
            if en is not None and s == en[0] and tepe > 0.985 * G:
                break
            f = math.sqrt(G / tepe) if cik is not None else 0.88
            s *= f * (0.997 if f < 1 else 0.999)
            if en is not None and s < en[0]:
                s = (en[0] * 2 + s) / 3 if s > en[0] * 0.99 else en[0] * 1.01
        return en[1]

    # Paketleme: sağdakiler dışarıda, ardından soldakilerin yerini alırlar. Seçim boş kalır: doku.py'nin kendi paketlemesi bir şey değiştirmez
    B6_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name.endswith('R') and o.name != 'solid'}
    B6U, B6A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        B6U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in B6_CIFT:
            B6A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data) if o.name != 'solid' or not B6_KOP[a_[0]]]
    for (ad_, ada), q in zip(B6A, b6_paketle([B6U[a_][i_].astype(np.float64) for a_, i_ in B6A])):
        B6U[ad_][ada] = q

    def b6_esle(ad, PL, PR, uvl):
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PR = PR * [-1, 1, 1]
        uvr = np.empty((len(PR), 3, 2), np.float32)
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
        print('ORTAK DOKU', ad, 'yüz', len(PR), 'eşi yaklaşık', yok)
        return uvr

    for sag_, l_ in B6_CIFT.items():
        B6U[sag_] = b6_esle(sag_, B6Y[l_][0], B6Y[sag_][0], B6U[l_])
    B6U['solid'][B6_KOP] = b6_esle('solid', B6Y['solid'][0][B6_ASL], B6Y['solid'][0][B6_KOP], B6U['solid'][B6_ASL])
    for o in objs:
        o.data.uv_layers.active.data.foreach_set('uv', B6U[o.name].reshape(-1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş ve perçinler aşağıda gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
    B6_PRC = np.zeros((RES, RES), np.float32)  # perçin başları (boyada nokta nokta)

if ADIM == 'bolge':
    # Genel kural bu biçimi ayıramıyor (üstten geçen kanat, dihedralli kuyruk, pilonlu nasel): bölgeler yüzey tablolarından
    _u, _m, _h, _c = b6_kanat(ax, z)
    B6_KNT = solid & (ax < 11.08) & (np.abs(y - _m) < _h + 0.022) & (z < np.interp(ax, B6_W[:, 0], B6_W[:, 1]) + 0.03) & (z > np.interp(ax, B6_W[:, 0], B6_W[:, 3]) - 0.03)
    B6_KNT |= ail | flp | ((pid == 5) & (ax > 3.9) & (y > 0))
    B6_STB = (solid & (z < -6.4) & (ax > 0.2) & (np.abs(y - 1.68 - 0.17633 * (ax - 0.2) - 0.0452 * (z + 6.87)) < 0.17)) | elev
    _yt = np.interp(z, HZ[:, 0], HZ[:, 2])
    B6_KYR = (solid & (z < -1.15) & (ax < 0.25) & (y > _yt + 0.006) & ~B6_STB) | rud
    _p = [np.interp(z, B6_P[:, 0], B6_P[:, i]) for i in (1, 2, 3, 4)]
    _e = np.hypot((ax - B6_PX) / _p[0], (y - _p[3]) / np.where(y > _p[3], _p[1] - _p[3], _p[3] - _p[2]))
    B6_NAS = solid & (ax > 3) & (z > -1.52) & (z < 4.95) & (_e < 1.07)
    B6_PYL = solid & (np.abs(ax - B6_PX) < 0.2) & (z < 3.45) & (z > -1.25) & (y > -0.35) & ~B6_NAS & ~B6_KNT
    _r = np.hypot(ax, y - 0.41)
    B6_KUB = solid & (z < -9.6) & (y > 0) & (((_r < 0.3215) & ((nz > -0.9) | (_r < 0.2))) | ((z < -9.93) & (ax < 0.28) & (y < 0.27)))  # kabuğun dudağı (arkaya bakan halka) dışarıda
    B6_TAR = (pid == 5) & (z < -9.3) & (ax < 0.5) & (y < 0.12)
    B6_KPK = (pid == 5) & (((ax > 0.8) & (ax < 0.97) & (y < -1.085) & (z < 0)) | ((x > 0.335) & (x < 0.4) & (z > 7) & (y < -0.55)))
    B6_GOV = (solid | (pid == 5)) & ~(B6_KNT | B6_STB | B6_KYR | B6_NAS | B6_PYL | B6_KUB | B6_TAR | B6_KPK)
    tailplane, fin, fus = B6_STB & solid, B6_KYR & solid, B6_GOV & solid
    # Ön camın çerçevesi: doku yerleri kendi üçgenlerinden. Parlama önleyici boya çerçevenin alt kenarına dayanır: sınır, modelin düz kenarıdır
    B6_ONC = [np.array(p_) for p_ in ((0.0082, 1.0092, 9.3567), (0.8642, 1.0092, 8.3067), (0.6082, 1.4771, 8.1067), (0.0082, 1.4842, 8.7067),
                                      (0.0357, 1.0508, 9.266), (0.8045, 1.0508, 8.323), (0.5978, 1.4388, 8.1616), (0.036, 1.4465, 8.7251))]  # dış ve iç köşeler

    def b6_cizgi(P, p, q):
        # Doğru parçasına uzaklık ve parça boyunca yer (üç boyut; x aynalı)
        P = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)
        d_ = q - p
        L_ = np.linalg.norm(d_)
        t_ = np.clip(((P - p) @ d_) / (L_ * L_), 0, 1)
        return np.linalg.norm(P - p - t_[..., None] * d_, axis=-1), t_ * L_

    def b6_tara(ob, sec, pay=1.5):
        # Seçilen yüzlerin doku pikselleri (pay: kenardan taşma, piksel)
        me = ob.data
        n = len(me.polygons)
        co, lv, uv_ = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 2)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', lv)
        me.uv_layers.active.data.foreach_get('uv', uv_)
        P = (co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1])[lv].reshape(n, 3, 3)
        M = np.zeros((RES, RES), bool)
        for T in uv_.reshape(n, 3, 2)[sec(P)] * RES - 0.5:
            u0, v0 = np.clip(np.floor(T.min(0) - pay).astype(int), 0, RES)
            u1, v1 = np.clip(np.ceil(T.max(0) + pay).astype(int) + 1, 0, RES)
            if u1 <= u0 or v1 <= v0:
                continue
            uu, vv = np.meshgrid(np.arange(u0, u1), np.arange(v0, v1))
            k_ = np.sign((T[1, 0] - T[0, 0]) * (T[2, 1] - T[0, 1]) - (T[1, 1] - T[0, 1]) * (T[2, 0] - T[0, 0])) or 1.0
            ic_ = np.ones(uu.shape, bool)
            for a_, b_ in ((0, 1), (1, 2), (2, 0)):
                d_ = T[b_] - T[a_]
                ic_ &= k_ * (d_[0] * (vv - T[a_, 1]) - d_[1] * (uu - T[a_, 0])) / max(np.hypot(*d_), 1e-9) > -pay
            M[v0:v1, u0:u1] |= ic_
        return M

    def b6_onc(P):
        # Üç köşesi de çerçevenin köşesi olan yüzler
        Q_ = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)
        return np.min([np.linalg.norm(Q_ - p_, axis=-1) for p_ in B6_ONC], axis=0).max(1) < 0.003

    def b6_etek(P):
        # Çerçevenin dibinden gövdeye inen şerit: boyası gövdeyle aynı
        return (b6_cizgi(P, B6_ONC[0], B6_ONC[1])[0].max(1) < 0.085) & ~b6_onc(P)

    B6_CAM = b6_tara(objs[0], b6_onc) & ~b6_tara(objs[0], b6_etek, 0.0) & solid
    if B6_CAM.any():
        print('ON CAM', int(B6_CAM.sum()), 'piksel; y', round(float(y[B6_CAM].min()), 3), round(float(y[B6_CAM].max()), 3), 'z', round(float(z[B6_CAM].min()), 3), round(float(z[B6_CAM].max()), 3))
    print('BOLGE', {a_: round(float(m_.sum()) / cover.sum(), 3) for a_, m_ in dict(gov=B6_GOV, knt=B6_KNT, stb=B6_STB, kyr=B6_KYR, nas=B6_NAS, pyl=B6_PYL, kub=B6_KUB, tar=B6_TAR, kpk=B6_KPK).items()})
    del _u, _m, _h, _c, _p, _e, _yt

# Gövde çerçeve dikişleri: (s, y alt, y üst, belirginlik). Sırtta ayrıca B6_SCR
B6_CER = [(9.12, -9, 9, 1.1), (7.1, -9, 0.93, 1.0), (5.52, 0.31, 9, 1.0), (4.61, -9, 9, 1.15), (2.75, -9, 9, 0.9), (1.55, -9, 9, 0.85), (0.35, -9, 9, 0.9), (-3.8, -9, 9, 1.0), (-5.08, -9, 9, 1.1),
          (-7.02, -9, 9, 1.05), (-8.22, -9, 9, 0.95), (-8.77, -9, 9, 1.05), (-9.72, -9, 9, 0.8)]
B6_SCR = [(-0.67, 0.9), (-2.68, 0.9), (-4.03, 0.8), (-6.36, 0.9), (4.32, 0.8)]
# Boyuna dikişler: (noktalar [z, y], belirginlik; 0 yalnız perçin, perçin sıraları)
B6_L1, B6_L2 = [(9.12, 0.32), (4.61, 0.31), (-3.05, 0.22)], [(9.12, -0.42), (4.6, -0.5), (-0.3, -0.62)]
B6_LE, B6_LU, B6_LA = [(8.2, 0.93), (4.61, 0.93), (3.8, 0.86)], [(-3.05, 0.6), (-3.85, 0.58), (-5.1, 0.547), (-7.05, 0.41), (-8.25, 0.395), (-9.7, 0.37)], [(-3.05, -0.81), (-5.05, -0.84), (-7, -0.78), (-8.2, -0.72), (-9.6, -0.62)]
B6_BOY = [(B6_L1, 1.0, (-0.024, 0.024)), ([(9.12, 0.13), (6.05, 0.13)], 0.8, (0.02,)), (B6_L2, 1.0, (-0.024, 0.024)), (B6_LE, 0.95, (-0.024, 0.024)), (B6_LU, 1.0, (-0.024, 0.024)), (B6_LA, 1.0, (-0.024, 0.024)),
          ([(9.0, 0.7), (4.7, 0.72)], 0, (0,)), ([(9.0, -0.15), (-0.2, -0.24)], 0, (0,)), ([(4.5, 0.55), (-3.0, 0.42)], 0, (0,)), ([(9.0, -0.6), (0.4, -0.86)], 0, (0,)),
          ([(-3.1, 0.38), (-5.05, 0.33), (-7.0, 0.22), (-8.7, 0.18)], 0, (0,)), ([(-3.1, 0.05), (-8.7, -0.02)], 0, (0,)), ([(-3.1, -0.5), (-8.7, -0.42)], 0, (0,)), ([(-3.1, -0.24), (-8.7, -0.23)], 0, (0,)),
          ([(-3.1, 0.78), (-8.6, 0.6)], 0, (0,))]
# Köşeli kapaklar: yan (1 sol, −1 sağ, 0 ikisi), z0, z1, y0, y1, köşe yarıçapı
B6_KAPAK = [(0, 7.69, 8.68, -0.46, 0.12, 0.06), (0, 9.11, 9.41, 0.57, 0.73, 0.03), (0, 7.16, 7.47, -0.74, -0.62, 0.03), (0, 6.03, 6.61, 0.87, 1.35, 0.04), (0, -9.23, -8.83, -0.826, -0.65, 0.03), (0, 2.95, 3.35, -0.42, -0.12, 0.04),
            (0, 1.75, 2.45, -0.36, -0.08, 0.05), (0, -4.92, -4.55, 0.62, 0.8, 0.04), (0, -6.62, -6.18, 0.02, 0.27, 0.04), (0, -7.92, -7.45, -0.62, -0.42, 0.04), (1, 5.0, 5.36, -0.22, 0.06, 0.03), (0, 0.55, 0.92, -0.98, -0.7, 0.03)]
B6_OVAL = [(5.41, 0.95, 0.08, 0.06), (-8.476, -0.32, 0.237, 0.057), (-8.43, -0.68, 0.07, 0.035), (3.62, 0.08, 0.09, 0.06), (-6.0, -0.55, 0.1, 0.06), (-7.6, 0.3, 0.08, 0.05), (1.2, 0.02, 0.09, 0.06)]
# Kanadın kalın macunlu iki dikişi (x, z) ve kalın olduğu yerler
B6_ON, B6_AR = [(0, 2.95), (1.05, 2.95), (6.37, -1.0), (10.77, -4.27)], [(0, 0.75), (1.05, 0.75), (4.06, -1.04), (6.37, -2.42), (10.77, -5.05)]
# Nasel: çevre dikişleri (z) ve yandaki boyuna çizgiler [z, y]
B6_NC = (3.82, 2.93, 1.81, 0.62, -0.10)
B6_NA = [(3.82, -0.39), (2.93, -0.434), (1.8, -0.47), (0.62, -0.555), (-0.1, -0.56)]
B6_MND = [(3.71, 1), (3.01, 1), (2.2, 1), (1.81, 1), (1.45, 1), (1.04, 1), (0.64, 1), (0.06, 1), (3.82, 0), (-0.07, 0)]  # mandallar: z, dik mi
B6_KIRMIZI = [(2.31, -0.07, 0.27, 0.18), (0.885, -0.31, 0.27, 0.18), (2.34, -1.01, 0.27, 0.18), (0.90, -1.05, 0.27, 0.18)]  # nasel: kırmızı çerçeveli delikler
# Pilonun eğik dikişleri (z, y)
B6_PL = [((2.27, 0.2), (1.085, 0.757)), ((1.46, 0.19), (0.76, 0.69)), ((0.49, 0.11), (-0.27, 0.585)), ((-0.55, -0.02), (-0.655, 0.565))]
# Dikey kuyruk: hücum kenarı şeridinin arka sınırı (y, z), yatay çizgiler (y, z0, z1), dikler (z, y0, y1)
B6_KS = [(2.16, -7.30), (2.56, -7.57), (3.01, -8.15), (3.87, -9.15), (4.53, -9.84)]
B6_KY = [(4.53, -9.8, -11.5), (2.56, -7.57, -9.9), (2.04, -6.1, -7.2), (1.355, -4.3, -6.7), (1.11, -3.4, -9.0)]
B6_KD = [(-5.14, 1.1, 1.62), (-7.1, 1.1, 2.3), (-8.29, 1.1, 2.56)]


def b6_kutu(u, v, u0, u1, v0, v1, r):
    # Yuvarlak köşeli dikdörtgenin kenarına uzaklık (içeride artı)
    a, b = np.abs(u - (u0 + u1) / 2) - ((u1 - u0) / 2 - r), np.abs(v - (v0 + v1) / 2) - ((v1 - v0) / 2 - r)
    return r - np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - np.minimum(np.maximum(a, b), 0)


def b6_oval(u, v, u0, v0, a, b):
    return (1 - np.hypot((u - u0) / a, (v - v0) / b)) * min(a, b)


def b6_dogru(u, v, p, q):
    # Doğru parçasına uzaklık ve parça boyunca yer (m)
    du, dv = q[0] - p[0], q[1] - p[1]
    L = math.hypot(du, dv)
    t = np.clip(((u - p[0]) * du + (v - p[1]) * dv) / (L * L), 0, 1)
    return np.hypot(u - p[0] - t * du, v - p[1] - t * dv) * np.where((u - p[0]) * dv - (v - p[1]) * du > 0, 1, -1), t * L


if ADIM == 'dikis':
    class B6Bolge:
        # Bir bölgenin pikselleri tek boyutlu dizide (4096² dizide yüzlerce işlem yerine)
        def __init__(s, m, **k):
            s.i = np.flatnonzero(m)
            for ad, a in dict(x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, **k).items():
                setattr(s, ad, a.reshape(-1)[s.i])
            s.ax = np.abs(s.x)
            s.h, s.c, s.r = (np.zeros(len(s.i), np.float32) for _ in range(3))

        def dikis(s, d, m=1.0, k=1.0):
            g = seam(d) * m
            s.h -= 0.0005 * SG * k * g
            s.c = np.maximum(s.c, g * min(1.0, k))

        def percin(s, al, d, m=1.0, p=0.062, offs=(0.0,), k=1.0):
            a = np.mod(al, p) - p / 2
            r_ = 0.0032 * RW
            for o in offs:
                q = np.sqrt(a * a + (d - o) ** 2) / r_
                s.h -= 0.00016 * RG * np.clip(1 - q, 0, 1) * m * k
                s.r = np.maximum(s.r, np.clip(1.7 - 1.25 * q, 0, 1) * m * min(1.0, k))

        def kapak(s, u, v, u0, u1, v0, v1, m=1.0, k=1.0, r=0.03, vida=0.06):
            # Yuvarlak köşeli kapak: kenar dikişi, 22 mm içeride vida sırası
            e = b6_kutu(u, v, u0, u1, v0, v1, r)
            m = m * (e > -0.02)
            s.dikis(e, m, k)
            yatay = np.minimum(np.abs(v - v0), np.abs(v1 - v)) < np.minimum(np.abs(u - u0), np.abs(u1 - u))
            s.percin(np.where(yatay, u - u0, v - v0), e - 0.024, m, vida, k=0.9)

        def oval(s, u, v, u0, v0, a, b, m=1.0, k=1.0):
            e = b6_oval(u, v, u0, v0, a, b)
            m = m * (e > -0.02)
            s.dikis(e, m, k)
            if min(a, b) > 0.05:
                s.percin(np.arctan2((v - v0) / b, (u - u0) / a) * (a + b) / 2, e - 0.022, m, 0.05, k=0.9)

        def parca(s, u, v, p, q, m=1.0, k=1.0, offs=(-0.024, 0.024), prc=0.062):
            e, t = b6_dogru(u, v, p, q)
            if k:
                s.dikis(e, m, k)
            s.percin(t, e, m, prc, offs=offs)

        def bitir(s):
            H.reshape(-1)[s.i] = s.h
            cav.reshape(-1)[s.i] = s.c
            B6_PRC.reshape(-1)[s.i] = s.r

    # ---- Gövde (kapalı takım kabukları ve bomba kapaklarıyla)
    G = B6Bolge(B6_GOV)
    G.s = G.z + 0.0452 * G.y
    hw, hc = (np.interp(G.z, HZ[:, 0], HZ[:, i]) for i in (1, 4))
    G.al = np.where(G.y > hc, G.ax - G.y, 2 * hw - G.ax - G.y)  # çevre boyunca uzaklık
    ky, kx = (1 / np.sqrt(np.maximum(1 - n_ ** 2, 0.06)) for n_ in (G.ny, G.nx))
    yan = (G.nx * np.sign(G.x) > 0.2) * 1.0
    dis = ((G.nx * G.x + G.ny * (G.y - hc)) > 0) * 1.0
    sirt, karin = (G.ny > 0.35) * dis, (G.ny < -0.35) * dis
    for s0, y0, y1, k in B6_CER:
        m = dis * (G.y > y0) * (G.y < y1)
        G.dikis(G.s - s0, m, k)
        G.percin(G.al, G.s - s0, m, offs=(-0.024, 0.024), k=0.9)
    for s0, k in B6_SCR:
        G.dikis(G.s - s0, sirt, k)
        G.percin(G.al, G.s - s0, sirt, offs=(-0.024, 0.024), k=0.9)
    ana = np.array([c_[0] for c_ in B6_CER])
    for s0 in 5.6 - 0.42 * np.arange(-8, 36):
        if np.abs(ana - s0).min() > 0.12:
            G.percin(G.al, G.s - s0, dis, 0.066, k=0.55)
    for pts, k, of in B6_BOY:
        e = (G.y - b6_cz(G.z, pts)) * ky
        m = dis * yan * (G.z > min(p[0] for p in pts)) * (G.z < max(p[0] for p in pts))
        if k:
            G.dikis(e, m, k)
        G.percin(G.z, e, m, offs=of, k=0.9 if k else 0.55)
    # Karın: bomba kapakları (uçuşta kapalı), burun takımının kapağı, omurga çizgileri
    for x0, a, b, k in ((0.0, 0.4, 5.6, 1.5), (0.5, 0.36, 5.64, 1.4), (0.33, 7.1, 9.2, 1.3), (0.44, -3.05, 0.36, 0.9), (0.27, -8.3, -3.1, 0.9), (0.0, -8.3, -6.9, 0.8), (0.33, 5.64, 7.1, 0.8)):
        m = karin * (G.z > a) * (G.z < b)
        G.dikis((G.ax - x0) * kx, m, k)
        G.percin(G.z, (G.ax - x0) * kx, m, offs=(-0.026, 0.026) if x0 else (), k=0.8)
    for z0, w0, k in ((0.38, 0.5, 1.4), (5.62, 0.5, 1.4), (7.1, 0.33, 1.3), (9.2, 0.33, 1.2)):
        G.dikis(G.z - z0, karin * (G.ax < w0), k)
    for z0 in np.arange(0.9, 5.5, 0.52):
        G.percin(G.ax, G.z - z0, karin * (G.ax < 0.46), 0.06, offs=(-0.02, 0.02), k=0.7)
    # Ana takım yuvasının kabuğu ve üstündeki kemerli kapak
    m = dis * (G.z < -0.1) * (G.z > -3.2) * (G.y < -0.3)
    G.kapak(-G.z, G.y, 0.245, 3.055, -1.085, -0.36, m, 1.4, 0.02, 0.07)
    for z0 in (-0.95, -1.65, -2.35):
        G.percin(G.y, G.z - z0, m * (G.y > -1.06) * (G.y < -0.38) * (G.z < -0.27) * (G.z > -3.03), 0.06, k=0.8)
    G.kapak(-G.z, G.y, 1.75, 3.05, -0.33, 0.13, dis * yan, 0.9, 0.12)
    # Kapaklar ve ovaller
    for s_, z0, z1, y0, y1, r_ in B6_KAPAK:
        G.kapak(G.s - 0.0452 * (y0 + y1) / 2, G.y, z0, z1, y0, y1, dis * yan * ((s_ == 0) | (G.x * s_ > 0)), 1.0, r_)
    for z0, y0, a, b in B6_OVAL:
        G.oval(G.z, G.y, z0, y0, a, b, dis * yan)
    # Kabin çevresi: eğik dikiş, kapağın yanı
    G.parca(G.z, G.y, (6.06, 0.32), (5.68, 1.38), dis * yan, 0.9)
    G.parca(G.z, G.y, (6.02, 0.13), (6.02, 0.32), dis * yan, 0.9, ())
    G.parca(G.z, G.y, (8.62, -0.42), (8.95, 0.32), dis * yan, 0, (0,))
    # Sırt: orta çizgi, kaçış kapağı, ovaller, eğik perçin sıraları
    for x0, a, b, k in ((0.0, 4.25, 5.45, 0.9), (0.25, 5.5, 6.5, 1.0), (0.62, 4.3, 6.5, 0.7), (0.55, -6.4, 0.6, 0.85), (0.3, -8.6, -5.1, 0.8)):
        m = sirt * (G.z > a) * (G.z < b)
        G.dikis((G.ax - x0) * kx, m, k)
        G.percin(G.z, (G.ax - x0) * kx, m, offs=(-0.024, 0.024), k=0.8)
    for z0 in (5.5, 6.5):
        G.dikis(G.z - z0, sirt * (G.ax < 0.25), 1.0)
    for x0, z0, a, b in ((0.55, 4.75, 0.07, 0.1), (-0.4, -0.22, 0.09, 0.06), (-0.57, -0.97, 0.07, 0.1), (0.55, -1.6, 0.07, 0.1), (-0.56, -1.9, 0.07, 0.1), (-0.8, -2.1, 0.06, 0.09), (-0.56, -2.5, 0.07, 0.1), (-0.8, -2.65, 0.06, 0.09), (0.56, -2.55, 0.07, 0.1), (-0.72, -3.65, 0.09, 0.12), (0.6, 5.2, 0.075, 0.075), (0.7, -1.0, 0.075, 0.075)):
        G.oval(G.x, G.z, x0, z0, a, b, sirt)
    G.parca(G.ax, G.z, (0.1, -1.7), (0.55, -3.7), sirt, 0, (0,))
    # Kuyruk ucu: karındaki kapaklar
    for u0, u1, z0, z1 in ((-0.3, 0.3, -8.95, -8.75), (-0.21, 0.21, -8.42, -8.28)):
        G.kapak(G.x, G.z, u0, u1, z0, z1, karin, 1.0, 0.03)
    G.parca(G.ax, G.z, (0.27, -9.55), (0.17, -9.1), karin, 0.9, (0.02,))
    G.dikis(G.z + 9.1, karin * (G.ax < 0.17), 0.9)
    for y0 in (0.587, 0.157, -0.567):
        G.dikis((G.y - y0) * ky, dis * yan * (G.z < -8.77) * (G.z > -9.72), 0.8)
        G.percin(G.z, (G.y - y0) * ky, dis * yan * (G.z < -8.77) * (G.z > -9.72), offs=(0.022,), k=0.8)
    # Radom: çevre dikişi ve üst kenarı perçinli
    e = (G.y - b6_cz(G.z, [(9.12, 0.3), (11.0, 0.19)])) * ky
    G.dikis(e, dis * (G.s > 9.12) * (G.z < 11.0), 1.0)
    G.percin(G.z, e, dis * (G.s > 9.12) * (G.z < 11.0), 0.055, offs=(0.022,))
    G.dikis(G.z - 11.08, dis, 1.0)
    G.bitir()
    # Ön camın çerçevesi: kenarları boyunca vida sırası
    C_ = B6Bolge(B6_CAM)
    if len(C_.i):
        P_ = np.stack([C_.x, C_.y, C_.z], -1)
        cr_ = np.abs(np.abs(C_.nx) - 0.5863) < 0.06
        for a_ in range(4):
            e, t_ = b6_cizgi(P_, B6_ONC[a_], B6_ONC[(a_ + 1) % 4])
            C_.percin(t_, e - 0.021, cr_ * 1.0, 0.06, k=0.8)
        C_.bitir()

    # ---- Kanat: iki macunlu dikiş, aralarında yakıt kutusunun ince perçin sıraları; hücum kenarı parçaları
    K = B6Bolge(B6_KNT)
    ust = K.ny > 0
    ef, ea = (K.z - b6_cz(K.ax, B6_ON)) * 0.803, (K.z - b6_cz(K.ax, B6_AR)) * 0.859
    kutu = (ef < 0) & (ea > 0)
    for e in (ef, ea):
        K.dikis(e, 1.0, 1.2)
        K.percin(K.ax, e, 1.0, 0.055, offs=(-0.066, -0.036, 0.036, 0.066), k=0.85)
    q = np.clip(-ef / np.maximum(ea - ef, 0.1), 0, 1)  # kutuda önden arkaya oran
    for f_ in (0.2, 0.4, 0.6, 0.8):
        K.percin(K.ax, (q - f_) * (ea - ef), kutu * (K.ax > 1.1) * (K.ax < 10.7), 0.07, k=0.5)
    t_ = K.ax * 0.803 - K.z * 0.596  # kirişler boyunca uzaklık
    for t0 in np.arange(-0.9, 11.6, 0.56):
        K.percin(K.ax * 0.596 + K.z * 0.803, t_ - t0, kutu & (K.ax > 1.1), 0.07, k=0.55)
    for x0, k in ((1.05, 1.0), (10.77, 1.1)):
        K.dikis(K.ax - x0, 1.0, k)
        K.percin(K.z, K.ax - x0, 1.0, offs=(-0.024, 0.024), k=0.9)
    for x0 in (3.2, 6.4, 8.9):
        # Kutunun levha ekleri
        zz = b6_cz(np.array([x0]), B6_ON)[0]
        K.dikis(t_ - (x0 * 0.803 - zz * 0.596), kutu, 0.9)
        K.percin(K.ax * 0.596 + K.z * 0.803, t_ - (x0 * 0.803 - zz * 0.596), kutu, 0.06, offs=(-0.024, 0.024), k=0.8)
    ta = K.ax * 0.7797 - K.z * 0.6262  # hücum kenarı boyunca uzaklık
    for x0 in (1.75, 2.9, 4.0, 5.6, 7.3, 9.0):
        t0 = x0 * 0.7797 - np.interp(x0, B6_W[:, 0], B6_W[:, 1]) * 0.6262
        K.dikis(ta - t0, ef > 0, 0.95)
        K.percin(K.ax * 0.6262 + K.z * 0.7797, ta - t0, ef > 0.03, 0.05, offs=(-0.022, 0.022), k=0.8)
    K.percin(K.ax, (K.z - np.interp(K.ax, B6_W[:, 0], B6_W[:, 1])) * 0.78 + 0.16, (ef > 0.05) & (K.ax > 1.1), 0.06, k=0.7)
    # Kutunun ardı ve hareketli yüzeyler: uçuş yönünde kaburga perçinleri, firar kenarı şeridi
    zt = np.interp(K.ax, B6_W[:, 0], B6_W[:, 3])
    egim = 1 / np.sqrt(1 + np.interp(K.ax, [1.1, 4.06, 4.07, 6.37, 6.38, 10.77], [0.186, 0.186, 0.498, 0.498, 0.498, 0.498]) ** 2)
    for x0 in np.arange(1.35, 10.7, 0.38):
        K.percin(K.z, K.ax - x0, (ea < -0.04) & (K.z > zt + 0.06), 0.06, k=0.6)
    K.dikis((K.z - zt) * egim - 0.13, (K.ax > 1.15) & (K.ax < 10.7), 0.7)
    K.percin(K.ax, (K.z - zt) * egim - 0.10, (K.ax > 1.15) & (K.ax < 10.7), 0.06, k=0.7)
    # Üstte kapaklar; altta yakıt kutusunun el delikleri (oval), kumanda kapakları
    for x0, f0, a, b in ((1.55, 0.35, 0.09, 0.06), (2.15, 0.62, 0.075, 0.075), (3.1, 0.3, 0.09, 0.06), (4.6, 0.55, 0.09, 0.06), (6.0, 0.45, 0.08, 0.055), (8.6, 0.4, 0.08, 0.055), (9.7, 0.5, 0.07, 0.05)):
        z0 = b6_cz(np.array([x0]), B6_ON)[0] * (1 - f0) + b6_cz(np.array([x0]), B6_AR)[0] * f0
        K.oval(K.ax, K.z, x0, z0, a, b, ust, 1.0)
    for x0 in np.arange(1.55, 10.5, 0.86):
        if abs(x0 - B6_PX) > 0.45:
            z0 = (b6_cz(np.array([x0]), B6_ON)[0] + b6_cz(np.array([x0]), B6_AR)[0]) / 2
            c_, s_ = 0.83, 0.56
            K.oval((K.ax - x0) * c_ - (K.z - z0) * s_, (K.ax - x0) * s_ + (K.z - z0) * c_, 0, 0, 0.2, 0.125, ~ust, 1.0)
    for x0, u0, u1, v0, v1 in ((2.4, -0.28, 0.28, -0.12, 0.12), (5.3, -0.25, 0.25, -0.1, 0.1), (7.6, -0.22, 0.22, -0.09, 0.09)):
        z0 = b6_cz(np.array([x0]), B6_AR)[0] - 0.24
        K.kapak((K.ax - x0) * 0.87 - (K.z - z0) * 0.49, (K.ax - x0) * 0.49 + (K.z - z0) * 0.87, u0, u1, v0, v1, ~ust, 0.9)
    K.bitir()

    # ---- Yatay kuyruk
    E_ = B6Bolge(B6_STB)
    sl = np.interp(E_.ax, [0.1, 3.55, 3.68, 3.79, 3.87, 3.92], [-6.656, -9.903, -10.075, -10.32, -10.62, -10.93])
    sf = np.interp(E_.ax, [0.1, 3.55, 3.68, 3.79, 3.87, 3.92], [-9.271, -11.272, -11.35, -11.32, -11.2, -11.07])
    mh = -8.45 - 0.7083 * (E_.ax - 0.2)
    on_ = E_.z > mh
    e = (E_.z - (sl - 0.17 * (sl - sf))) * 0.72
    E_.dikis(e, (E_.ax < 3.5) * 1.0, 1.0)
    E_.percin(E_.ax, e, (E_.ax < 3.5) * 1.0, 0.055, offs=(-0.024, 0.024), k=0.9)
    for d0 in np.arange(0.14, 1.6, 0.15):
        E_.percin(E_.ax, (E_.z - mh) * 0.816 - d0, on_ & (e < -0.05) & (E_.ax < 3.45), 0.06, k=0.6)
    E_.percin(E_.ax, (E_.z - mh) * 0.816 - 0.045, on_, 0.05, k=0.8)
    for x0 in (1.55, 2.6):
        E_.dikis(E_.ax * 0.816 - E_.z * 0.578 - (x0 * 0.816 - (-8.45 - 0.7083 * (x0 - 0.2)) * 0.578), on_, 0.9)
        E_.percin(E_.z, E_.ax * 0.816 - E_.z * 0.578 - (x0 * 0.816 - (-8.45 - 0.7083 * (x0 - 0.2)) * 0.578), on_, offs=(-0.024, 0.024), k=0.8)
    E_.dikis(E_.ax - 3.45, 1.0, 1.0)
    E_.percin(E_.z, E_.ax - 3.45, 1.0, 0.055, offs=(-0.024, 0.024), k=0.9)
    for x0 in np.arange(0.5, 3.4, 0.33):
        E_.percin(E_.z, E_.ax - x0, ~on_ & (E_.z > sf + 0.12), 0.055, k=0.6)
    E_.dikis((E_.z - sf) * 0.86 - 0.11, ~on_ & (E_.ax < 3.5), 0.7)
    E_.dikis(E_.ax - 0.36, on_, 0.8)
    E_.bitir()

    # ---- Dikey kuyruk ve dümen
    V = B6Bolge(B6_KYR)
    vl, vf, vm = b6_cz(V.y, B6_KH), b6_cz(V.y, B6_KF), b6_cz(V.y, B6_KM)
    on_ = V.z > vm
    yz = np.abs(V.nx) > 0.35
    e = (V.z - b6_cz(V.y, B6_KS)) * 0.7
    m = yz & (V.y > 2.1) & (V.y < 4.53)
    V.dikis(e, m, 1.0)
    V.percin(V.y, e, m, 0.055, offs=(-0.024, 0.024), k=0.9)
    for y0, z0, z1 in B6_KY:
        m = yz & (V.z < z0) & (V.z > z1)
        V.dikis(V.y - y0 - (0.018 * (V.z + 6) if y0 < 1.2 else 0), m, 0.95)
        V.percin(V.z, V.y - y0 - (0.018 * (V.z + 6) if y0 < 1.2 else 0), m, offs=(-0.024, 0.024), k=0.85)
    for z0, y0, y1 in B6_KD:
        m = yz & (V.y > y0) & (V.y < y1)
        V.dikis(V.z - z0, m, 0.95)
        V.percin(V.y, V.z - z0, m, offs=(-0.024, 0.024), k=0.85)
    # Hücum kenarına dik kaburgalar, kirişler
    t_ = V.y * 0.7 - V.z * 0.714
    for t0 in np.arange(7.35, 11.0, 0.7):
        V.percin(V.y * 0.714 + V.z * 0.7, t_ - t0, yz & on_ & (V.y > 2.2) & (e < -0.05) & (V.y < 4.5), 0.06, k=0.65)
    for y0 in np.arange(1.62, 4.5, 0.3):
        V.percin(V.z, V.y - y0, yz & ~on_ & (V.z > vf + 0.14), 0.055, k=0.6)
    for d0 in (0.05, 0.42, 0.8):
        V.percin(V.y, (V.z - vm) * 0.9 - d0, yz & on_ & (V.y > 1.15) & (V.y < 4.5) & (V.z < b6_cz(V.y, B6_KS) - 0.05), 0.055, k=0.75)
    V.dikis((V.z - vf) * 0.93 - 0.12, yz & ~on_ & (V.y < 4.4), 0.7)
    ic_ = yz & (V.z > -10.3) & (V.z < -9.7) & (V.y > 3.57) & (V.y < 4.34)  # dielektrik panelin içinden perçin ve dikiş geçmez
    V.h, V.c, V.r = (np.where(ic_, 0, a_) for a_ in (V.h, V.c, V.r))
    V.kapak(V.z, V.y, -10.29, -9.71, 3.58, 4.33, yz, 0.9, 0.02, 0.06)
    for z0, z1, y0, y1 in ((-6.55, -6.15, 1.5, 1.72), (-8.0, -7.62, 1.3, 1.5), (-8.75, -8.45, 2.12, 2.4)):
        V.kapak(V.z, V.y, z0, z1, y0, y1, yz, 0.95, 0.04)
    V.bitir()

    # ---- Naseller: kaportanın çevre dikişleri, mandallı ana dikiş, kapaklar
    N_ = B6Bolge(B6_NAS)
    pc = np.interp(N_.z, B6_P[:, 0], B6_P[:, 4])
    N_.al = np.arctan2(N_.y - pc, np.abs(N_.ax - B6_PX)) * 0.57
    ky = 1 / np.sqrt(np.maximum(1 - N_.ny ** 2, 0.06))
    dy = np.abs(N_.nx) > 0.2
    for z0 in B6_NC:
        N_.dikis(N_.z - z0, 1.0, 1.1)
        N_.percin(N_.al, N_.z - z0, 1.0, 0.055, offs=(-0.024, 0.024), k=0.9)
    N_.dikis(N_.z + 0.99, 1.0, 1.3)
    N_.percin(N_.al, N_.z - 4.4, 1.0, 0.055, k=0.8)
    N_.dikis(N_.z - 4.7, 1.0, 1.0)
    for z0 in (3.35, 2.45, 1.2, 0.25, -0.55):
        N_.percin(N_.al, N_.z - z0, 1.0, 0.06, k=0.5)
    e = (N_.y - b6_cz(N_.z, B6_NA)) * ky
    N_.dikis(e, dy & (N_.z < 3.82) & (N_.z > -0.1), 1.2)
    for pts, k in (([(4.6, 0.05), (3.82, 0.05)], 0.9), ([(4.7, -0.8), (3.82, -0.8)], 0.9), ([(1.81, -0.92), (0.62, -0.92)], 0.9), ([(-0.1, -0.75), (-0.98, -0.72)], 0), ([(3.8, -0.03), (1.81, -0.06)], 0.8), ([(2.93, -0.86), (1.81, -0.88)], 0.8), ([(-0.1, -0.33), (-0.98, -0.38)], 0.8)):
        e = (N_.y - b6_cz(N_.z, pts)) * ky
        m = dy & (N_.z < pts[0][0]) & (N_.z > pts[1][0])
        if k:
            N_.dikis(e, m, k)
        N_.percin(N_.z, e, m, 0.055, offs=(-0.024, 0.024) if k else (0,), k=0.85)
    for z0, dik in B6_MND:
        y0 = b6_cz(np.array([z0]), B6_NA)[0]
        w0, h0 = (0.02, 0.085) if dik else (0.085, 0.02)
        e = b6_kutu(N_.z, N_.y, z0 - w0, z0 + w0, y0 - h0, y0 + h0, 0.0199)
        N_.h = np.where(dy & (e > 0), 0, N_.h)
        N_.dikis(e, dy & (np.abs(e) < 0.03), 1.2)
        N_.h += 0.0035 * np.sqrt(np.clip(1 - np.clip(1 - e / 0.02, 0, 1) ** 2, 0, 1)) * dy
    N_.oval(N_.z, N_.y, 3.16, -0.22, 0.11, 0.11, dy, 1.0)
    N_.kapak(N_.z, N_.y, 1.515, 1.685, -0.315, -0.025, dy, 1.0, 0.03)
    for z0, y0, w0, h0 in B6_KIRMIZI:
        e = b6_kutu(N_.z, N_.y, z0 - 0.075, z0 + 0.075, y0 - 0.055, y0 + 0.055, 0.025)
        N_.h = np.where(dy & (e > 0), -0.012, N_.h)
        N_.dikis(e, dy, 0.8)
    N_.bitir()

    # ---- Pilon: eğik levha ekleri, yuvarlak kapaklar
    Y_ = B6Bolge(B6_PYL)
    dy = np.abs(Y_.nx) > 0.5
    for p, q in B6_PL:
        Y_.parca(Y_.z, Y_.y, p, q, dy, 1.0)
    for z0, y0, a, b in ((0.99, 0.34, 0.12, 0.12), (0.45, 0.41, 0.12, 0.12), (1.41, 0.44, 0.06, 0.09), (-0.225, 0.28, 0.06, 0.09)):
        Y_.oval(Y_.z, Y_.y, z0, y0, a, b, dy, 1.1)
    for y0 in (0.18, 0.36, 0.54):
        Y_.percin(Y_.z, Y_.y - y0, dy, 0.06, k=0.45)
    Y_.bitir()

    # ---- Taret bilyesi: vida halkası, kulak kapakları
    T_ = B6Bolge(B6_TAR)
    q = np.hypot(T_.x, T_.y + 0.39)
    T_.dikis(q - 0.36, (T_.nz < 0) * 1.0, 0.9)
    T_.percin(np.arctan2(T_.y + 0.39, T_.x) * 0.4, q - 0.405, (T_.nz < 0) * 1.0, 0.09, k=1.0)
    T_.bitir()

    # ---- Levha kenarları: dikişe yaklaşırken sac hafifçe içe döner, perçinin çevresi çukurlaşır (çizgi boyadan değil ışıktan okunur)
    H -= 0.00024 * SG * np.clip(cav, 0, 1)
    _c = cover.astype(np.float32)
    for kaynak, tur, derin in ((cav, 9, 0.0009), (B6_PRC, 4, 0.0006)):
        q_ = np.clip(kaynak, 0, 1) * _c
        w_ = _c.copy()
        for t_ in range(tur):
            a_ = 1 + t_ // 3
            q_ = (q_ + np.roll(q_, a_, 0) + np.roll(q_, -a_, 0) + np.roll(q_, a_, 1) + np.roll(q_, -a_, 1)) / 5
            w_ = (w_ + np.roll(w_, a_, 0) + np.roll(w_, -a_, 0) + np.roll(w_, a_, 1) + np.roll(w_, -a_, 1)) / 5
        q_ = np.where(cover, q_ / np.maximum(w_, 0.2), 0)
        H -= derin * np.clip(q_ * (5.0 if kaynak is cav else 3.0), 0, 1.4)
    del q_, w_, _c

if ADIM in ('boya', 'parlaklik'):
    B6_ORT = np.flatnonzero(cov2)
    b6_fbm0 = fbm

    def fbm(a, b, c, o=4):
        # Gürültü yalnız örtülü piksellerde ve parça parça hesaplanır (sonuç aynı, 4-8 kat hızlı)
        a, b, c = (np.broadcast_to(q_, cov2.shape).reshape(-1)[B6_ORT] for q_ in (a, b, c))
        r_ = np.full(cov2.size, 0.5, np.float32)
        for k_ in range(0, len(B6_ORT), 65536):
            s_ = slice(k_, k_ + 65536)
            r_[B6_ORT[s_]] = b6_fbm0(a[s_], b[s_], c[s_], o)
        return r_.reshape(cov2.shape)

if ADIM == 'boya':
    ax2, yan2, s2 = np.abs(x2), np.sign(x2), z2 + 0.0452 * y2
    BOYA2 = np.zeros((TEX, TEX), np.float32)  # boyalı yer (gölgelendiricide metal sayılmaz)
    gov, knt, stb, kyr, nas, pyl, kub, tar, kpk = (down(m_.astype(np.float32)) > 0.5 for m_ in (B6_GOV, B6_KNT, B6_STB, B6_KYR, B6_NAS, B6_PYL, B6_KUB, B6_TAR, B6_KPK))
    ail2, elev2, rud2, flp2 = (down(m_.astype(np.float32)) > 0.5 for m_ in (ail, elev, rud, flp))
    oyn2 = down(((pid == 5) & (ax > 3.9) & (y > 0)).astype(np.float32)) > 0.5  # slat ve bozucu
    kn_ = lambda v, a, b, s=0.010: np.clip((v - a) / s + 0.5, 0, 1) * np.clip((b - v) / s + 0.5, 0, 1)
    kr_ = lambda m, c: col * (1 - m[..., None]) + c * m[..., None]
    ys_ = lambda a: a - np.floor(a)
    SIC = np.array([1, 0.12, -1.15], np.float32)  # sıcak–soğuk oynama
    hc2 = np.interp(z2, HZ[:, 0], HZ[:, 4])
    dis2 = (nx2 * x2 + ny2 * (y2 - hc2)) > 0
    ynl = gov * dis2 * (nx2 * yan2 > 0.2)
    kk_ = lambda a_: a_.astype(np.int64)

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek dikişlerde), bulut bulut donukluk, haddeleme çizgileri
    b1 = fbm(x2 * 0.95 + 4, y2 * 0.95, z2 * 0.8, 4) - 0.5
    b2 = fbm(x2 * 3.4, y2 * 3.4 + 7, z2 * 3.4, 3) - 0.5
    cz = fbm(x2 * 2.0, y2 * 2.0, z2 * 38, 2) - 0.5  # gövde çevresinde ince çizgiler (cila)
    kol = (fbm(z2 * 6.5 + 3, y2 * 0.45, yan2 * 4 + 1, 3) - 0.5) * np.clip(1.25 - np.abs(ny2) * 1.3, 0, 1)  # yanlarda yukarıdan aşağı yumuşak kolonlar
    cer = np.array(sorted([c_[0] for c_ in B6_CER] + [-0.25, -3.05]))
    iD = np.searchsorted(cer, s2)
    l1, l2, esk, lu, la = (b6_cz(z2, p) for p in (B6_L1, B6_L2, [(12, 0.93)] + B6_LE[1:] + [(-3.05, 0.6)], B6_LU, B6_LA))
    kat = np.where(z2 > -3.05, (y2 < esk) * 1 + (y2 < l1) * 1 + (y2 < l2) * 1, (y2 < lu) * 1 + (y2 < 0.05) * 1 + (y2 < la) * 1)
    kat = kat + 5 * (ny2 < -0.75) + 9 * (ny2 > 0.75)
    kim = (kk_(iD), kk_(kat), kk_(np.where(np.abs(ny2) > 0.75, 0, (yan2 > 0) * 1 + 3)))  # sırt ve karın levhası ortadan bölünmez
    p1, p2 = hash3(*kim), hash3(kim[0] + 11, kim[1] + 5, kim[2] + 23)
    alt_ = np.clip((0.1 - y2) / 1.0, 0, 1) * gov  # gövdenin alt yarısı koyulaşır
    gm = lin(0xBCBBB7) * (1 + 0.25 * (p1 - 0.5) + 0.19 * b1 + 0.13 * b2 + 0.08 * cz + 0.28 * kol)[..., None]
    gm = gm * (1 + (0.05 * (p2 - 0.42) + 0.05 * b2 + 0.025 * alt_)[..., None] * SIC) * (1 - 0.14 * alt_)[..., None]
    # Kapakların kendi tonu: yandaki büyük kapak hep koyu, ötekiler sırayla
    for i_, (sd_, z0, z1, y0, y1, r_) in enumerate(B6_KAPAK):
        e_ = b6_kutu(s2 - 0.0452 * (y0 + y1) / 2, y2, z0, z1, y0, y1, r_)
        gm = gm * (1 - (0.13 if i_ == 0 else [0.09, -0.07, 0.05][i_ % 3]) * (np.clip(e_ / 0.01, 0, 1) * ynl * ((sd_ == 0) | (yan2 * sd_ > 0)))[..., None])
    col = np.where((gov | kpk)[..., None], gm, col)

    # ---- Kanat: kutunun üstü mat, sıcak gri; hücum ve firar kenarları parlak; uçuş yönünde izler, kökte ve menteşelerin ardında kir
    iz = fbm(x2 * 9, y2 * 3, z2 * 0.5, 3) - 0.5
    ef, ea = (z2 - b6_cz(ax2, B6_ON)) * 0.803, (z2 - b6_cz(ax2, B6_AR)) * 0.859
    kutu = np.clip(-ef / 0.02 + 0.5, 0, 1) * np.clip(ea / 0.02 + 0.5, 0, 1)
    t2 = ax2 * 0.803 - z2 * 0.596
    ta2 = ax2 * 0.7797 - z2 * 0.6262
    eklr = np.array([x0 * 0.803 - b6_cz(np.array([x0]), B6_ON)[0] * 0.596 for x0 in (3.2, 6.4, 8.9)])
    onek = np.array([x0 * 0.7797 - np.interp(x0, B6_W[:, 0], B6_W[:, 1]) * 0.6262 for x0 in (1.75, 2.9, 4.0, 5.6, 7.3, 9.0)])
    pk = hash3(np.where(kutu > 0.5, kk_(np.searchsorted(eklr, t2)) + 40, np.where(ef > 0, kk_(np.searchsorted(onek, ta2)) + 60, kk_(np.floor(ax2 / 1.9)) + 80)), kk_(ail2 * 1 + flp2 * 2 + oyn2 * 3), kk_((yan2 > 0) * 1 + 9 * (ny2 > 0)))
    kir_ = np.clip((fbm(x2 * 1.5 + 3, y2, z2 * 0.6 + 5, 4) - 0.44) / 0.2, 0, 1)
    kb = kir_ * (0.3 + 0.7 * np.exp(-np.clip(ax2 - 1.0, 0, 9) / 2.2))
    ks_ = lambda c, a_: lin(c) * (1 + a_ * (pk - 0.5) + 0.13 * b1 + 0.1 * b2 + 0.13 * iz)[..., None] * (1 + 0.12 * b2[..., None] * SIC)
    km = ks_(0xC2C1BC, 0.13) * (1 - kutu[..., None]) + ks_(0xA5A39C, 0.07) * kutu[..., None]
    uc_ = np.clip((ax2 - 10.77) / 0.012 + 0.5, 0, 1)
    km = km * (1 - uc_[..., None]) + ks_(0xCACAC6, 0.02) * uc_[..., None]
    km = km * (1 - 0.1 * (ny2 < 0))[..., None]
    km = km * (1 - 0.22 * kb[..., None]) + lin(0x7F7666) * 0.22 * kb[..., None]
    col = np.where(knt[..., None], km, col)
    # Yatay kuyruk: kanattan parlak, menteşenin önünde sık perçinli ince levha
    sl2 = np.interp(ax2, [0.1, 3.55, 3.68, 3.79, 3.87, 3.92], [-6.656, -9.903, -10.075, -10.32, -10.62, -10.93])
    sf2 = np.interp(ax2, [0.1, 3.55, 3.68, 3.79, 3.87, 3.92], [-9.271, -11.272, -11.35, -11.32, -11.2, -11.07])
    mh2 = -8.45 - 0.7083 * (ax2 - 0.2)
    th2 = ax2 * 0.816 - z2 * 0.578
    onk_ = (z2 - (sl2 - 0.17 * (sl2 - sf2))) > 0
    ps = hash3(np.where(ax2 > 3.45, 9, np.where(onk_, 7, kk_(np.searchsorted([x0 * 0.816 - (-8.45 - 0.7083 * (x0 - 0.2)) * 0.578 for x0 in (1.55, 2.6)], th2)) + 3 * elev2)) + 200, kk_(ny2 > 0), kk_(yan2 * 0))
    sm_ = lin(0xB7B6B1) * (1 + 0.16 * (ps - 0.5) + 0.15 * b1 + 0.11 * b2 + 0.2 * iz)[..., None] * (1 + 0.1 * b2[..., None] * SIC)
    prk = np.clip(onk_ + (ax2 > 3.45), 0, 1)[..., None]
    sm_ = sm_ * (1 + 0.1 * prk) * (1 - 0.1 * (ny2 < 0))[..., None]
    col = np.where(stb[..., None], sm_, col)
    # Dikey kuyruk: yatayların ve diklerin arasındaki levhalar ayrı tonda
    vm2 = b6_cz(y2, B6_KM)
    srt_ = z2 > b6_cz(y2, B6_KS)
    pf = hash3(np.where(rud2, 30, np.where(srt_ & (y2 > 2.1), 31, kk_(np.searchsorted([1.11, 1.355, 2.04, 2.56, 4.53], y2)))) + 300, np.where(y2 < 2.56, kk_(np.searchsorted([-8.29, -7.1, -5.14], z2)), 7), kk_(yan2 > 0))
    fm = lin(0xBFBEBA) * (1 + 0.14 * (pf - 0.5) + 0.15 * b1 + 0.11 * b2 + 0.13 * iz + 0.16 * kol)[..., None] * (1 + 0.1 * b2[..., None] * SIC)
    fm = fm * (1 + 0.09 * (srt_ & (y2 > 2.1)))[..., None]
    col = np.where(kyr[..., None], fm, col)
    # Naseller: kaportanın halkaları; dikişin altı koyu, arkaya doğru ısıdan kahverengileşir
    iN = np.searchsorted(np.array([-0.99, -0.1, 0.62, 1.81, 2.93, 3.82]), z2)
    na2 = b6_cz(z2, B6_NA)
    ic2 = ax2 < B6_PX
    pn = hash3(kk_(iN) + 400, kk_((y2 < na2) * 1 + (y2 > 0) * 2), kk_(ic2))
    pc2 = np.interp(z2, B6_P[:, 0], B6_P[:, 4])
    kln = (fbm(z2 * 7 + 1, y2 * 0.6, ic2 * 3.0 + 9, 3) - 0.5) * np.clip(1.25 - np.abs(ny2) * 1.3, 0, 1)
    na_ = np.clip((pc2 - y2) / 0.8, 0, 1)
    nm = lin(0xBAB8B3) * (1 + 0.24 * (pn - 0.5) + 0.17 * b1 + 0.13 * b2 + 0.1 * cz + 0.28 * kln)[..., None]
    nm = nm * (1 + (0.06 * b2 + 0.05 * (pn - 0.4))[..., None] * SIC) * (1 - 0.16 * na_)[..., None]
    ark = np.clip((0.62 - z2) / 1.6, 0, 1)
    nm = nm * (1 - 0.16 * ark)[..., None] * (1 + 0.1 * ark[..., None] * SIC)
    col = np.where(nas[..., None], nm, col)
    # Pilon: eğik ekler arasında levhalar, ikinci ile üçüncü arası koyu
    def b6_ek(p, q):
        return (z2 - (p[0] + (y2 - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))) > 0
    e0, e1, e2, e3 = (b6_ek(p, q) for p, q in B6_PL)
    py_ = lin(0xB6B4AF) * (1 + 0.12 * b1 + 0.12 * b2 + 0.12 * kol)[..., None] * np.where(e0, 1.08, np.where(e1, 0.97, np.where(e2, 0.82, np.where(e3, 0.95, 0.9))))[..., None]
    col = np.where(pyl[..., None], py_, col)
    col = np.where(tar[..., None], lin(0xB9B8B4) * (1 + 0.2 * b1 + 0.16 * b2)[..., None], col)
    col = np.where((kpk & (nx2 * yan2 < 0))[..., None], lin(0x8E8D84) * (1 + 0.2 * b2)[..., None], col)
    met = col.copy()

    # ---- Aralıkta kalan yüzler (slatın arkası, flap ve kanatçığın burnu, uç kesitleri, menteşe duvarları): gölgede ve kirli
    aral = oyn2 & ((nz2 < -0.3) | (np.abs(nx2) > 0.9))
    aral |= (ail2 | flp2) & ((np.abs(nx2) > 0.9) | ((nz2 > 0.35) & (np.abs(ny2) < 0.85)))
    aral |= elev2 & (((nz2 > 0.35) & (np.abs(ny2) < 0.85) & (z2 > mh2 - 0.08)) | (np.abs(nx2) > 0.97)) & (ax2 < 3.4)
    aral |= rud2 & (np.abs(nx2) < 0.75) & (((nz2 > 0.3) & (z2 > vm2 - 0.08)) | (np.abs(ny2) > 0.9)) & (y2 < 4.4)
    col = np.where(aral[..., None], lin(0x23211D) * (1 + 0.4 * b2)[..., None], col)
    BOYA2 = np.maximum(BOYA2, aral * 1.0)

    # ---- Aşınma maskeleri: perçin başları (hep), dikiş ve kapak kenarları (yer yer). Harf ve kuşağın içinden metal görünür
    SIY, KIR, SAR, BEY = lin(0x1B1C1E), lin(0xA9302A), lin(0xD9B41E), lin(0xDCDAD2)
    sol_ = 1 + 0.1 * b1 + 0.09 * b2
    prc2 = down(B6_PRC)
    prb_ = np.clip(prc2 * 1.4, 0, 1)
    PX = max(1, int(round(0.0094 / TXO)))  # 4K dokuda bulanıklık adımı iki piksel: hale metrede aynı kalır
    kny = np.clip(cav2 * 1.5, 0, 1)
    for _ in range(2):
        kny = (kny + np.roll(kny, PX, 0) + np.roll(kny, -PX, 0) + np.roll(kny, PX, 1) + np.roll(kny, -PX, 1)) / 5
    asin_ = np.clip(0.8 * prb_ + np.clip(kny * 2.4, 0, 1) * np.clip((fbm(x2 * 30 + 2, y2 * 30, z2 * 30, 3) - 0.53) / 0.06, 0, 1), 0, 1)

    def b6_boya(m, c):
        global col, BOYA2
        m = np.clip(m, 0, 1)
        col = kr_(m, c * sol_[..., None])
        BOYA2 = np.maximum(BOYA2 * (1 - m), m)

    # ---- Macun: kanadın iki kalın dikişi (uçuş yönünde bulaşmış, eni oynar) ve kök çevresi
    en_ = 0.021 * (0.75 + 0.9 * np.clip(fbm(x2 * 5 + 1, y2, z2 * 5, 3) - 0.25, 0, 1))
    MAC = lin(0x4B4741) * (1 + 0.5 * b2)[..., None]
    for e_, yerler in ((ef, ((-1, 6.85), (8.85, 10.62))), (ea, ((-1, 6.45), (8.6, 10.62)))):
        kal = np.clip(sum(kn_(ax2, a, b, 0.05) for a, b in yerler), 0, 1)
        col = kr_(knt * kal * np.clip((en_ - np.abs(e_)) / 0.008 + 0.5, 0, 1) * 0.86, MAC)
    col = kr_(knt * np.clip((0.013 - np.abs(ax2 - 10.77)) / 0.008 + 0.5, 0, 1) * 0.6, MAC)

    # ---- Burun: parlak siyah radom, üstünde mat koyu parlama önleyici; aralarında çıplak metal şerit, uçta siyah koni
    kns = max(0.012, 1.5 * TXO)
    rdm = gov * dis2 * np.clip((s2 - 9.12) / kns + 0.5, 0, 1) * np.clip((b6_cz(z2, [(9.12, 0.3), (11.0, 0.19), (11.5, 0.19)]) - y2) / kns + 0.5, 0, 1)
    rdm = np.maximum(rdm, gov * np.clip((z2 - 11.08) / 0.01 + 0.5, 0, 1))
    RAD = lin(0x545250) * (1 + 0.22 * b1 + 0.16 * b2 - 0.25 * np.clip((fbm(x2 * 5, y2 * 5, z2 * 0.8, 3) - 0.5) / 0.2, 0, 1))[..., None]
    col = kr_(rdm, RAD)
    # Ön camın çerçevesine dayanan üst yüz: alt kenarı tek düzgün eğri, burnun konisine daralır, geride yan camın altında sivrilip biter
    gv_ = np.polyval(np.polyfit(np.array([8.1, 8.4, 9.1, 9.7, 10.38, 10.77, 11.0, 11.2]) - 9.6, [0.99, 0.94, 0.832, 0.72, 0.563, 0.44, 0.348, 0.262], 4), np.clip(z2, 7.8, 11.4) - 9.6)
    cam2 = down(B6_CAM.astype(np.float32)) > 0.3
    gbl = gov * ~cam2 * np.clip((y2 - gv_) * 0.985 / kns + 0.5, 0, 1) * np.clip((11.08 - z2) / 0.01 + 0.5, 0, 1) * (z2 > 7.95) * np.where(z2 > 8.59, y2 < 1.25, y2 < 1.012)
    b6_boya(gbl, lin(0x3B3B33) * (1 + 0.16 * b2)[..., None])

    # ---- Naseller: kırmızı dudak ve kuşaklar, iç üst çeyrek siyah, deliklerin kırmızı çerçeveleri, küçük etiketler
    nys = nas * (np.abs(nx2) > 0.2)
    b6_boya(nas * ic2 * np.clip((z2 - 2.32) / 0.012 + 0.5, 0, 1) * np.clip((y2 - b6_cz(z2, [(2.3, -0.02), (3.8, -0.1), (4.75, -0.2)])) / 0.014 + 0.5, 0, 1), lin(0x2A2A28))
    b6_boya(nas * np.clip((z2 - 4.7) / 0.01 + 0.5, 0, 1), KIR)
    for z0 in (0.49, 0.30):
        b6_boya(nas * kn_(z2, z0 - 0.04, z0 + 0.04), KIR)
    b6_boya(nys * kn_(z2, 3.495, 3.555) * (y2 < -0.53), KIR)
    for z0, y0, w0, h0 in B6_KIRMIZI:
        e_ = b6_kutu(z2, y2, z0 - w0 / 2, z0 + w0 / 2, y0 - h0 / 2, y0 + h0 / 2, 0.02)
        b6_boya(nys * np.clip(e_ / 0.01 + 0.5, 0, 1), KIR)
        b6_boya(nys * np.clip(b6_kutu(z2, y2, z0 - 0.075, z0 + 0.075, y0 - 0.055, y0 + 0.055, 0.025) / 0.01 + 0.5, 0, 1), lin(0x121212))
    for z0, y0, w0, h0 in ((1.21, 0.03, 0.21, 0.065), (1.62, -0.645, 0.17, 0.1), (-0.19, -0.14, 0.15, 0.14), (-0.165, -0.97, 0.14, 0.11)):
        b6_boya(nys * kn_(z2, z0 - w0 / 2, z0 + w0 / 2) * kn_(y2, y0 - h0 / 2, y0 + h0 / 2) * 0.92, KIR)
    b6_boya(nys * kn_(z2, 1.53, 1.67) * kn_(y2, -0.3, -0.04) * (ys_((y2 + 0.3) / 0.052) < 0.5) * 0.9, lin(0x1A1A1A))
    # Sıcak lüle: üstte koyu kahve, ortada altın, altında bakır, dipte mavimsi gri
    pip = nas * np.clip((-0.99 - z2) / 0.012 + 0.5, 0, 1)
    ys2 = np.clip((y2 - pc2) / 0.36 + 0.12 * (fbm(x2 * 3, y2 * 3, z2 * 3, 3) - 0.5) * 2, -1, 1)
    PIR = np.stack([np.interp(ys2, [-1, -0.62, -0.3, 0.12, 0.5, 1], [lin(c)[i_] for c in (0x6E7078, 0x7D6A5C, 0x9A6A48, 0xA98A50, 0x6C5236, 0x4A3A2B)]) for i_ in range(3)], -1)
    col = kr_(pip * 0.92, PIR * (1 + 0.3 * b2 + 0.25 * cz)[..., None])

    # ---- Dikey kuyrukta anten paneli (kızıl kahve dielektrik), kuyruk radarının kubbesi
    b6_boya(kyr * (np.abs(nx2) > 0.35) * kn_(z2, -10.29, -9.71) * kn_(y2, 3.58, 4.33) * 0.96, lin(0xA4674E) * (1 + 0.14 * b2)[..., None])
    b6_boya(kub * 1.0, lin(0xC8AC7C) * (1 + 0.14 * b1 + 0.1 * b2 - 0.45 * np.clip((z2 + 10.02) / 0.08, 0, 1))[..., None])

    # ---- Yazılar
    def b6_yazi(png, u, v, h_, mk, c, boy=None, asn=1.0):
        # u, v: yazı ekseninde uzaklık (m; ortadan), h_: harf boyu, boy: istenen uzunluk, asn: aşınma
        im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
        im_.colorspace_settings.name = 'Non-Color'
        W_, H_ = im_.size
        t_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
        w_ = boy or h_ * W_ / H_
        o_ = max(1, int(round(0.8 * TXO / (h_ / H_))))  # maske doku pikselinden ince: önce o boyda ortala
        t_ = np.pad(t_, ((o_, o_ + (-H_) % o_), (o_, o_ + (-W_) % o_)))
        t_ = t_.reshape(t_.shape[0] // o_, o_, t_.shape[1] // o_, o_).mean(axis=(1, 3))
        uu, vv = u / w_ + 0.5, v / h_ + 0.5
        fx_, fy_ = np.clip(uu * W_ / o_ + 0.5, 0, t_.shape[1] - 1.001), np.clip(vv * H_ / o_ + 0.5, 0, t_.shape[0] - 1.001)
        ix_, iy_ = fx_.astype(np.int64), fy_.astype(np.int64)
        ax_, ay_ = fx_ - ix_, fy_ - iy_
        s_ = (t_[iy_, ix_] * (1 - ax_) + t_[iy_, ix_ + 1] * ax_) * (1 - ay_) + (t_[iy_ + 1, ix_] * (1 - ax_) + t_[iy_ + 1, ix_ + 1] * ax_) * ay_
        s_ = np.clip((s_ - 0.12) / 0.76, 0, 1) * mk * (np.abs(uu - 0.5) < 0.52) * (np.abs(vv - 0.5) < 0.54)
        s_ = s_ * (1 - asn * asin_) * np.where(fbm(x2 * 27, y2 * 27, z2 * 27, 3) > 0.79, 1 - 0.7 * asn, 1)
        b6_boya(s_, c)

    YZ = lin(0x26272A)  # yazı siyahı: solmuş
    for sg in (1, -1):
        # Burnun iki yanında servis adı, kuyrukta seri numarası
        b6_yazi('b66_servis', sg * (7.175 - z2), y2 - 0.54 - 0.01 * (z2 - 5.3), 0.365, gov * dis2 * (yan2 == sg) * (nx2 * sg > 0.1) * (y2 < 0.9), YZ, 3.75, 0.9)
        b6_yazi('b66_seri', sg * (-9.165 - z2), y2 - 2.98, 0.30, kyr * (nx2 * sg > 0.25), YZ, 1.27, 0.6)
    ca, sa = math.cos(math.radians(-37)), math.sin(math.radians(-37))
    for up, xm in ((1, -7.7), (-1, 7.7)):
        # Kanatta USAF: sağın üstünde, solun altında (yıldızın karşı yanı); harflerin tepesi hücum kenarına bakar
        du, dv = up * (xm - x2), z2 + 2.5
        b6_yazi('f100_usaf', du * ca + dv * sa, dv * ca - du * sa, 0.66, knt * (ny2 * up > 0.25) * (x2 * up < 0), YZ, 2.3, 0.8)
    for sg in (1, -1):
        # Bozucuların ve flapların önünde küçük uyarı: basma
        for x0, z0 in ((2.6, -0.52), (5.2, -1.95)):
            du, dv = -(x2 - sg * x0), z2 - z0
            eg = math.radians(-31 if sg < 0 else 31)
            b6_yazi('b66_basma', du * math.cos(eg) + dv * math.sin(eg), dv * math.cos(eg) - du * math.sin(eg), 0.075, knt * (ny2 > 0.25) * (x2 * sg > 0), YZ, None, 0.3)

    # ---- Burnun yanındaki işaretler: kurtarma oku, uyarı levhası, üçgen, kırmızı daireler, solda kırmızı çerçeveli ağız
    for sg in (1, -1):
        m = ynl * (yan2 == sg)
        b6_boya(m * kn_(z2, 6.88, 7.08) * kn_(y2, 0.17, 0.335), SAR)
        b6_boya(m * (np.hypot((z2 - 6.98) / 0.05, (y2 - 0.29) / 0.012) < 1) * 0.8, SIY)
        ok_ = kn_(z2, 6.335, 6.72) * kn_(y2, 0.18, 0.305) + kn_(z2, 6.71, 6.87) * np.clip((0.0875 * (6.87 - z2) / 0.155 - np.abs(y2 - 0.2425)) / 0.01 + 0.5, 0, 1)
        b6_boya(m * np.clip(ok_, 0, 1), SAR)
        b6_yazi('a4_kurtar', sg * (6.545 - z2), y2 - 0.2425, 0.082, m, SIY, 0.36, 0.2)
        b6_boya(m * kn_(z2, 6.19, 6.90) * kn_(y2, -0.107, 0.10), SAR)
        b6_boya(m * kn_(z2, 6.215, 6.875) * kn_(y2, -0.082, 0.075), SIY)
        for i_, (z0, w0) in enumerate(((6.545, 0.44), (6.545, 0.54), (6.52, 0.5), (6.56, 0.4))):
            k_ = np.floor((z2 - 6.2) / 0.021)
            b6_boya(m * kn_(z2, z0 - w0 / 2, z0 + w0 / 2) * kn_(y2, 0.042 - 0.034 * i_ - 0.009, 0.042 - 0.034 * i_ + 0.009) * (hash3(kk_(k_), kk_(k_ * 0 + i_), kk_(k_ * 0 + 77)) > 0.24) * 0.85, SAR)
        # Koltuk uyarısı: beyaz zemin, içinde ters kırmızı üçgen
        uk = np.abs(z2 - 6.775)
        ug = lambda k: np.clip(np.minimum(1.262 - y2 - k * 0.6, (y2 - 0.965) * 0.52 - uk - k * 1.1) / 0.01 + 0.5, 0, 1)
        b6_boya(m * np.clip(kn_(z2, 6.616, 6.935) * kn_(y2, 0.92, 1.29) * np.clip(((y2 - 0.9) * 0.56 + 0.02 - uk) / 0.012 + 0.5, 0, 1), 0, 1), BEY)
        b6_boya(m * ug(0.016), KIR)
        b6_boya(m * kn_(z2, 6.70, 6.85) * (kn_(y2, 1.195, 1.212) + kn_(y2, 1.16, 1.175) * (uk < 0.055)) * 0.8, BEY)
        for z0, y0, r0 in ((9.53, 0.613, 0.06), (9.55, 0.387, 0.05), (9.45, 0.387, 0.05)):
            q = np.hypot(z2 - z0, y2 - y0)
            b6_boya(m * np.clip((r0 - q) / 0.008 + 0.5, 0, 1) * np.clip((q - r0 + 0.016) / 0.008 + 0.5, 0, 1) * 0.75, KIR)
    m = ynl * (yan2 > 0)
    b6_boya(m * kn_(z2, 7.10, 7.34) * kn_(y2, -0.467, -0.063), KIR)
    b6_boya(m * kn_(z2, 7.145, 7.295) * kn_(y2, -0.415, -0.115), lin(0xBDBBB4))
    b6_boya(m * kn_(z2, 7.175, 7.27) * kn_(y2, -0.375, -0.15), lin(0x0F0F10))
    m = ynl * (yan2 < 0)
    b6_boya(m * kn_(z2, 6.26, 6.48) * kn_(y2, -0.245, -0.155), lin(0x141414))
    b6_boya(ynl * kn_(z2, 9.02, 9.12) * kn_(y2, -0.53, -0.50) * 0.9, KIR)
    # Sırtta ve kanatta yakıt ağızları: ince kırmızı halka, çevresi sızıntıdan kahverengi
    for m, u_, v_ in ((gov * (ny2 > 0.4), x2 - 0.6, z2 - 5.2), (gov * (ny2 > 0.4), x2 - 0.7, z2 + 1.0), (knt * (ny2 > 0.4), ax2 - 2.15, z2 - 1.35)):
        q = np.hypot(u_, v_)
        akn = np.exp(-(u_ / (0.05 + 0.06 * np.clip(-v_, 0, 1))) ** 2) * np.clip(-v_ / 0.05, 0, 1) * np.clip(1 + v_ / 0.75, 0, 1)
        col = kr_(m * np.clip(np.exp(-(q / 0.13) ** 2) * 0.5 + akn * 0.42, 0, 1) * np.clip(0.5 + 1.2 * (b2 + 0.5), 0, 1), lin(0x7D6A4C))
        b6_boya(m * np.clip((0.115 - q) / 0.008 + 0.5, 0, 1) * np.clip((q - 0.086) / 0.008 + 0.5, 0, 1) * 0.85, KIR)

    def b6_satir(m, u, v, u0, v0, en, sat, c=0x303030, g=0.75):
        # Okunmayan küçük bakım yazısı: sat satır, her biri kelime kelime kesik (harf boyu ~20 mm)
        global col
        r_ = np.floor((v0 - v) / 0.034).astype(np.int64)
        k_ = np.floor((u - u0) / 0.012).astype(np.int64)
        kf = (u - u0) / 0.095 + 0.4 * np.sin((u - u0) * 25 + r_ * 1.7)
        kel = np.floor(kf).astype(np.int64)
        tohum = int(abs(u0 * 977) + abs(v0 * 1313)) % 9973
        son = en * (0.55 + 0.45 * hash3(r_, np.full_like(r_, tohum), np.full_like(r_, 3)))
        m = m * (r_ >= 0) * (r_ < sat) * (u > u0) * (u < u0 + son) * (ys_((v0 - v) / 0.034) < 0.58) * (0.45 + 0.55 * hash3(k_, r_ + 17, np.full_like(r_, tohum))) * (ys_(kf) > 0.14) * (hash3(kel, r_ + 5, np.full_like(r_, tohum)) > 0.06)
        col = kr_(m * g, lin(c))

    for z0, y0, en, sat in ((8.55, 0.09, 0.3, 2), (8.9, -0.2, 0.22, 3), (5.9, 0.85, 0.28, 2), (5.35, 0.86, 0.2, 2), (4.4, 0.12, 0.3, 3), (4.2, 0.75, 0.22, 2), (3.1, 0.02, 0.24, 2), (2.3, 0.15, 0.3, 2), (0.9, -0.05, 0.22, 3),
                            (-3.3, 0.5, 0.26, 2), (-5.3, 0.25, 0.24, 3), (-6.1, -0.05, 0.22, 2), (-7.2, 0.0, 0.3, 2), (-7.4, -0.36, 0.3, 2), (-8.0, 0.25, 0.2, 2), (-8.9, 0.1, 0.22, 3), (5.3, -0.45, 0.24, 2), (0.1, -0.7, 0.26, 2)):
        for sg in (1, -1):
            b6_satir(ynl * (yan2 == sg), -z2 * sg, y2, (-z0 if sg > 0 else z0 - en), y0, en, sat)
    for z0, y0, en, sat, c in ((3.6, 0.0, 0.3, 2, 0x303030), (2.8, -0.25, 0.26, 2, 0x303030), (1.35, -0.2, 0.2, 3, 0x9C2A2A), (0.5, -0.75, 0.24, 2, 0x303030), (2.7, -0.95, 0.26, 2, 0x303030), (4.4, -0.3, 0.2, 2, 0x303030)):
        b6_satir(nys, -z2, y2, -z0, y0, en, sat, c)
    for x0, z0, en, sat in ((1.7, 1.9, 0.34, 2), (2.6, 0.2, 0.3, 2), (4.9, -0.5, 0.3, 2), (8.2, -3.9, 0.26, 1), (3.3, -0.2, 0.3, 1)):
        for up in (1, -1):
            b6_satir(knt * (ny2 * up > 0.3), -x2 * up, z2, x0, z0, en, sat)
    for sg in (1, -1):
        b6_satir(kyr * (nx2 * sg > 0.3), -z2 * sg, y2, (7.3 if sg > 0 else -7.62), 1.95, 0.32, 2)
        b6_satir(kyr * (nx2 * sg > 0.3), -z2 * sg, y2, (8.4 if sg > 0 else -8.66), 1.25, 0.26, 2)

    # ---- Kir: dikişlerde kahverengi çizgi ve yumuşak hale, kapakların altından akan izler, karında yağ
    dk = np.clip(np.maximum(cav2 * 1.2, 0.85 * groove2 * np.clip(1 - 2 * prc2, 0, 1)), 0, 1)
    phl = np.clip(prc2 * 1.6, 0, 1)
    for _ in range(3):
        phl = (phl + np.roll(phl, PX, 0) + np.roll(phl, -PX, 0) + np.roll(phl, PX, 1) + np.roll(phl, -PX, 1)) / 5
    hal = np.clip(cav2 * 1.5, 0, 1)
    for _ in range(6):
        hal = (hal + np.roll(hal, PX, 0) + np.roll(hal, -PX, 0) + np.roll(hal, PX, 1) + np.roll(hal, -PX, 1)) / 5
    lek = np.clip((fbm(x2 * 1.5 + 8, y2 * 1.5, z2 * 1.5, 3) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x4A4136)
    boyali = np.clip(BOYA2, 0, 1)
    koyu = np.clip(boyali * (col.sum(-1) < 0.12) + gbl + rdm, 0, 1)
    ab = knt | stb
    col = kr_(np.clip(hal * 1.25, 0, 1) * (0.14 + 0.4 * lek) * (gov * 1.0 + 0.9 * nas + 0.7 * (pyl | tar) + 0.65 * ab + 0.6 * kyr) * (1 - 0.6 * boyali) * (1 - rdm), KAH * 1.6)
    col = kr_(np.clip(phl * 1.5, 0, 1) * (0.18 + 0.24 * lek) * cov2 * (1 - 0.5 * boyali) * (1 - rdm), KAH * 1.5)
    col = kr_(dk * (0.42 + 0.34 * lek) * cov2 * (1 - 0.4 * koyu), KAH * 0.85)
    kzl = boyali * (col[..., 0] > 2.4 * col[..., 1])
    acb = (boyali > 0.5) & (kzl < 0.5) & (koyu < 0.5)
    pg_ = np.where(ab, 0.42, np.where(kyr, 0.3, np.where(kzl > 0.5, 0.45, np.where(acb, 0.3, 0.5))))
    col = kr_(prb_ * pg_ * (1 - 0.7 * koyu) * (1 - 0.9 * gbl) * cov2 * ~kub, np.where(acb[..., None], KAH * 0.85, lin(0xEDEBE6)))
    BOYA2 = BOYA2 * (1 - 0.7 * prb_ * ((kzl > 0.5) | (boyali * (1 - koyu) > 0.5)) * ~kub)
    # Akıntı: boyuna dikişlerin ve kapakların altından aşağı incelen dikey izler
    ak = fbm(z2 * 16, y2 * 0.9, yan2 * 5 + 3, 3)
    ince = np.clip((ak - 0.49) / 0.15, 0, 1)
    iz_ = np.zeros_like(y2)
    for ust_, z0, z1, boy, g in ((l1, -3.0, 9.1, 0.55, 0.9), (l2, -0.3, 9.1, 0.35, 1.0), (esk, 3.8, 8.2, 0.45, 0.6), (lu, -9.7, -3.05, 0.6, 0.9), (la, -9.6, -3.05, 0.35, 1.0), (l1 * 0 + 0.62, -3.0, 2.0, 0.9, 1.0)):
        iz_ = np.maximum(iz_, g * kn_(z2, z0, z1, 0.03) * (y2 < ust_) * np.clip(1 - (ust_ - y2) / boy, 0, 1) ** 1.3)
    for sd_, z0, z1, y0, y1, r_ in B6_KAPAK:
        iz_ = np.maximum(iz_, ((sd_ == 0) | (yan2 * sd_ > 0)) * kn_(z2, z0, z1, 0.03) * (y2 < y0) * np.clip(1 - (y0 - y2) / 0.4, 0, 1) ** 1.3)
    col = kr_(iz_ * ince * 0.42 * ynl * (1 - 0.7 * boyali) * (1 - rdm), lin(0x635644))
    # Çerçeve dikişlerinin iki yanında yukarıdan aşağı koyu bulaşık, yer yer
    sm = np.zeros_like(y2)
    for s0, y0, y1, g in B6_CER:
        sm = np.maximum(sm, 0.75 * g * np.exp(-(np.abs(s2 - s0 + 0.014) / 0.055) ** 1.5))
    sm = sm * np.clip((fbm(x2 * 2.2 + 9, y2 * 1.5, z2 * 2.6, 4) - 0.42) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(z2 * 20, y2 * 1.9, yan2 * 3 + 1, 3), 0, 1)
    col = kr_(sm * 0.55 * gov * dis2 * (1 - 0.6 * boyali) * (1 - rdm), lin(0x544A3E))
    # Alt yüz: geniş, yumuşak koyu bulutlar; takım yuvalarının ve bomba bölmesinin ardında yağ ve hidrolik izleri
    altm = np.maximum(gov * np.clip((-0.15 - y2) / 0.75, 0, 1), nas * na_ * 0.8)
    col = kr_(altm * (0.12 + 0.34 * np.clip((fbm(x2 * 1.2, y2 * 1.2, z2 * 0.42 + 6, 4) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyali) * (1 - rdm), lin(0x5E574C))
    ya = np.clip((fbm(x2 * 11, y2 * 11, z2 * 0.6, 3) - 0.44) / 0.2, 0, 1)
    ym = gov * (ny2 < -0.4) * np.maximum.reduce([np.clip((z0 - z2) / 0.05, 0, 1) * np.clip(1 - (z0 - z2) / L0, 0, 1) * np.exp(-((ax2 - x0) / w0) ** 2) for z0, L0, x0, w0 in ((7.1, 1.4, 0, 0.3), (0.38, 1.6, 0, 0.45), (-3.05, 2.6, 0.75, 0.35), (-5.2, 1.8, 0.1, 0.3))])
    col = kr_(ym * ya * 0.6, lin(0x3A3026))
    ym = nas * np.clip(na_ * 1.4 - 0.3, 0, 1) * np.maximum(np.clip(1 - np.abs(z2 - 1.4) / 0.5, 0, 1), np.clip(1 - np.abs(z2 + 0.1) / 0.7, 0, 1))
    col = kr_(ym * ya * 0.5, lin(0x3A3026))
    # Yan yuvanın ardında ve kanat kökünün altında koyu iz; egzozun yaladığı gövde yanı hafif isli
    ym = ynl * kn_(y2, -1.05, -0.3, 0.2) * np.clip((-3.05 - z2) / 0.05, 0, 1) * np.clip(1 - (-3.05 - z2) / 1.7, 0, 1) * np.clip((fbm(z2 * 0.8, y2 * 13, 3.0 * yan2, 3) - 0.42) / 0.2, 0, 1)
    col = kr_(ym * 0.42, lin(0x4B4237))
    ym = ynl * np.exp(-((y2 + 0.35) / 0.5) ** 2) * np.clip((-1.6 - z2) / 2.2, 0, 1) * np.clip(1 - (-3.8 - z2) / 5.5, 0, 1)
    col = kr_(ym * 0.13 * np.clip(0.5 + 1.2 * fbm(z2 * 0.5, y2 * 5, 2.0, 3), 0, 1), lin(0x4A443C))
    # Kanat: macunun ve menteşelerin ardında uçuş yönünde ince koyu izler; altında takım ve pilon çevresi
    izk = np.clip((fbm(x2 * 19, y2, z2 * 0.7, 3) - 0.5) / 0.14, 0, 1)
    for e_, boy, g in ((ef, 0.6, 0.16), (ea, 0.5, 0.2)):
        col = kr_(knt * np.clip(-e_ / 0.03, 0, 1) * np.clip(1 + e_ / boy, 0, 1) * izk * g, KAH * 1.5)
    for x0 in (1.9, 3.3, 4.75, 5.7, 7.0, 8.2):
        zz = np.interp(x0, [1.2, 4.06, 6.37, 8.85], [-0.75, -1.656, -2.9, -4.15])
        gr = zz - z2
        i2 = np.exp(-((ax2 - x0 - 0.012 * np.sin(gr * 8)) / (0.014 + 0.018 * np.clip(gr, 0, 1))) ** 2) * np.clip(gr / 0.02, 0, 1) * np.clip(1 - gr / 0.8, 0, 1)
        col = kr_(knt * i2 * 0.34, KAH * 0.9)
    col = kr_(stb * np.clip((mh2 - z2) / 0.02, 0, 1) * np.clip(1 - (mh2 - z2) / 0.45, 0, 1) * izk * 0.28, KAH * 1.4)
    # Kuyruk: menteşenin ve yatayların altında akıntı, dipte koyu bulaşık
    izf = np.clip((fbm(z2 * 13, y2 * 0.8, yan2 * 7, 3) - 0.5) / 0.15, 0, 1)
    for y0, z0, z1 in B6_KY:
        col = kr_(kyr * (y2 < y0) * np.clip(1 - (y0 - y2) / 0.4, 0, 1) * izf * kn_(z2, z1, z0, 0.03) * 0.26 * (1 - 0.6 * boyali), lin(0x635644))
    col = kr_(kyr * np.clip((1.3 - y2) / 0.4, 0, 1) * (0.1 + 0.25 * lek), lin(0x5E574C))
    # Pilon ve naselin arkası: sızıntı ve ısı izi; kuyruk toplarının çevresinde barut isi
    col = kr_(pyl * np.clip((0.25 - z2) / 1.2, 0, 1) * (0.12 + 0.3 * ya), lin(0x4A4136))
    col = kr_(nas * ark * np.clip((fbm(x2 * 9, y2 * 9, z2 * 0.7, 3) - 0.45) / 0.2, 0, 1) * 0.3 * (1 - pip), lin(0x54483A))
    col = kr_(tar * np.exp(-((ax2 - 0.12) / 0.1) ** 2 - ((y2 + 0.36) / 0.2) ** 2) * (nz2 < -0.3) * 0.5, lin(0x2A2622))
    for k_ in range(10):
        a_ = math.radians((k_ // 2) * 34 - 68 + (180 if k_ % 2 else 0))
        q = np.hypot(x2 - 0.425 * math.cos(a_), y2 + 0.39 - 0.425 * math.sin(a_))
        col = kr_(tar * (nz2 < 0) * np.clip((0.022 - q) / 0.008 + 0.5, 0, 1) * 0.7, lin(0xDEDCD6))
    # Dökülme: kuşak kenarlarında ve hücum kenarında altındaki metal görünür
    hx = fbm(x2 * 24 + 5, y2 * 24, z2 * 24, 3)
    ken = np.clip(nas * kn_(z2, 4.64, 4.78, 0.02), 0, 1)
    dok = boyali * (hx > 0.87 - 0.13 * ken - 0.06 * np.clip(dk, 0, 1)) * ~kub * (1 - koyu * (1 - ken)) * ~aral
    col = kr_(dok * 0.85, met * 0.92)
    BOYA2 = BOYA2 * (1 - dok)
    cx = np.clip((fbm(x2 * 45, y2 * 45, z2 * 4, 2) - 0.72) / 0.05, 0, 1) * np.clip(hal * 3, 0, 1) * (1 - boyali)
    col = col * (1 + 0.16 * cx[..., None])

if ADIM == 'son':
    # Renk, doku adalarının dışına 12 teksel taşar: sıkıştırma rengi ikişer tekselde saklıyor, boş yerin grisi boyalı adaların kenarına
    # sızıp radar kubbesinde ince çizgiler bırakıyordu
    B6_KAY = np.arange(TEX * TEX).reshape(TEX, TEX)
    dol_ = cov2.copy()
    for _ in range(12):
        for d_, e_ in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            m = np.roll(dol_, d_, e_) & ~dol_
            B6_KAY[m] = np.roll(B6_KAY, d_, e_)[m]
            dol_ |= m
    col = col.reshape(-1, 3)[B6_KAY]
    cov2 |= dol_

if ADIM == 'parlaklik':
    # Cila levhadan levhaya ve bulut bulut değişir; kirli yer ve ısınmış lüle mat, boya yarı mat, radom cilalı
    pr = 0.75 + 0.24 * (p2 - 0.5) + 0.2 * b1 + 0.12 * b2 + 0.1 * cz
    pr = np.where(nas | pyl, 0.73 + 0.2 * (pn - 0.5) + 0.2 * b1 + 0.12 * b2, pr)
    pr = np.where(knt, (0.76 + 0.12 * (pk - 0.5)) * (1 - kutu) + (0.6 + 0.06 * (pk - 0.5)) * kutu + 0.16 * b1 + 0.1 * b2 + 0.14 * iz, pr)
    pr = np.where(stb, 0.7 + 0.12 * (ps - 0.5) + 0.18 * b1 + 0.12 * b2 + 0.12 * iz, pr)
    pr = np.where(kyr, 0.71 + 0.12 * (pf - 0.5) + 0.18 * b1 + 0.12 * b2, pr)
    pr = pr * (1 - 0.3 * np.clip(hal * 1.6, 0, 1) * lek) * (1 - 0.4 * dk) * (1 - 0.3 * altm) * (1 - 0.35 * pip)
    hkn = np.where(knt, (z2 - np.interp(ax2, B6_W[:, 0], B6_W[:, 1])) * 0.78, np.where(stb, (z2 - sl2) * 0.816, np.where(kyr, (z2 - b6_cz(y2, B6_KH)) * 0.7, -9.0)))
    pr = pr * (1 - 0.22 * np.clip((hkn + 0.09) / 0.05, 0, 1))
    pr = np.where(rdm > 0.5, 0.9 + 0.1 * b1, pr)
    spec = np.clip(np.where(cov2, pr, spec), 0.05, 0.92)
    # Kanat kutusunun üstü vernikli: yarı metal, yarı mat (0,6; gölgelendirici 0,45'te metal, 0,75'te boya sayar). Uca doğru parlar
    PAINT2 = np.maximum(np.clip(BOYA2, 0, 1), 0.6 * knt * kutu * np.interp(ax2, [6.6, 8.2], [1.0, 0.86])) * cov2
    spec, PAINT2 = (q_.reshape(-1)[B6_KAY] for q_ in (spec, PAINT2))

if ADIM == 'ao':
    # Takım kapakları yerde açık pişti; uçuşta kapalı: çevrelerinde ortam gölgesinin alt sınırı
    m = gov & (((z2 < 0.1) & (z2 > -3.4) & (y2 < -0.2)) | ((z2 > 6.8) & (z2 < 9.5) & (y2 < -0.35)))
    aov = np.where(m, np.maximum(aov, 0.8 * (1 - 0.4 * np.maximum(cav2, 0.8 * groove2))), aov)
