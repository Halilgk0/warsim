# MiG-19S'in (Doğu Almanya, 1959) kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge,
# dikis, son, parlaklik, golge); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda, sırt borusunda, sınır
# tabakası çitinde ve dikey kuyrukta y, sırtta ve karında x, kanatta ve yatay kuyrukta |x|. z burun, +x sol kanat. Ortak adımlar F-104G'nin
# tarifinden (ozel_f104g.py); dikiş, perçin, kapak ve leke yerleri kullanıcının beş görselinden, modelin üstüne geri yansıtılıp metreyle ölçüldü.
# Boya: baştan sona çıplak, yumuşak satine alüminyum; topların yanında koyu çelik levha, arkada ısı ve is. Birlik, numara, pilot adı yok.
# MiG-19PT (N9_PT) aynı uçak, burnu ayrı: 37 cm uzun, üst dudağında yeşil radar kapağı, burun topu yok; yerler kendi beş görselinden.
N9_PT = KIND == 'mig19pt'
N9_DZ = 0.37 if N9_PT else 0.0  # ağızdaki yerlerin kayması
N9_KES = [  # gövde kesitleri [z, yarı en, üst, alt] (models.ts NIN_HULL)
    (6.035, 0.453, 0.441, -0.446), (5.96, 0.48, 0.473, -0.487), (5.85, 0.503, 0.502, -0.519), (5.7, 0.527, 0.534, -0.546), (5.5, 0.555, 0.569, -0.569), (5.22, 0.598, 0.617, -0.592), (4.93, 0.632, 0.665, -0.618),
    (4.71, 0.66, 0.712, -0.645), (4.46, 0.682, 0.72, -0.671), (4.1, 0.706, 0.72, -0.688), (3.7, 0.728, 0.722, -0.707), (3.3, 0.745, 0.727, -0.713), (2.9, 0.755, 0.729, -0.719), (2.48, 0.761, 0.732, -0.728),
    (2.26, 0.763, 0.737, -0.768), (2.07, 0.764, 0.742, -0.792), (1.72, 0.766, 0.749, -0.803), (1.03, 0.768, 0.748, -0.777), (0.23, 0.768, 0.738, -0.727), (-0.45, 0.765, 0.724, -0.704), (-1.05, 0.748, 0.715, -0.71),
    (-1.6, 0.743, 0.703, -0.704), (-2.08, 0.739, 0.68, -0.688), (-2.6, 0.735, 0.645, -0.664), (-3.0, 0.731, 0.613, -0.638), (-3.4, 0.727, 0.576, -0.575), (-3.8, 0.718, 0.494, -0.475), (-4.1, 0.707, 0.415, -0.405), (-4.45, 0.701, 0.362, -0.343)]
if N9_PT:
    N9_KES = [(6.405, 0.49, 0.494, -0.486), (6.34, 0.512, 0.52, -0.514), (6.24, 0.535, 0.545, -0.537), (6.1, 0.558, 0.573, -0.558), (5.9, 0.583, 0.598, -0.583), (5.65, 0.606, 0.624, -0.61), (5.4, 0.624, 0.642, -0.628),
              (5.15, 0.64, 0.66, -0.64), (4.93, 0.651, 0.676, -0.65), (4.71, 0.667, 0.7, -0.66)] + [r_ for r_ in N9_KES if r_[0] < 4.5]
N9_BORU = [(2.12, 0.056), (0.7, 0.058), (-0.35, 0.066), (-0.7, 0.088), (-1.0, 0.12), (-1.45, 0.165), (-1.88, 0.2), (-2.34, 0.232), (-2.6, 0.248), (-2.82, 0.26), (-3.0, 0.268), (-3.2, 0.264), (-3.4, 0.252), (-3.8, 0.236), (-4.4, 0.21)]  # sırt borusunun eteği (z, |x|)
N9_CY = [(8.0, 0.0), (-7.0, 0.0)]


def n9_kes(q, i):
    # Kesit tablosunun i. sütunu
    return np.interp(q, [r[0] for r in N9_KES[::-1]], [r[i] for r in N9_KES[::-1]])


def n9_ara(q, pts):
    # Kırık çizgi: q'ya göre ikinci değer (sıra fark etmez)
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def n9_dikis(y):
    # Burun başlığının gerideki dikişi (z): MiG-19S'te düz halka, PT'de üstte geride
    return n9_ara(y, [(-0.56, 5.947), (-0.33, 5.953), (-0.13, 5.965), (0.15, 5.987), (0.40, 6.015), (0.58, 6.045)]) if N9_PT else 5.74


def n9_cy(q):
    # Gövde kesitinin ortası (y)
    return n9_ara(q, N9_CY)


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu altı parçaya bölünüp silindir gibi açılır,
    # görünmeyen yüzler küçülür, gövde ve dikey kuyruk en ince pikseli alır. Sağdaki yatay kuyruk ve takım kapakları soldakinin
    # dokusunu paylaşır (üstlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')

    def n9_yuz(me):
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

    def n9_parcalar(tri, nv):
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

    N9Y = {o.name: n9_yuz(o.data) for o in objs}
    hepsi = np.concatenate([N9Y[o.name][0] for o in objs if not o.name.startswith(('j:kapak', 'j:takim'))]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def n9_acik(P, nn):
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
        P, c, nn, A, tri = N9Y[o.name]
        axc = np.abs(c[:, 0])
        acik = n9_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = n9_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            kab = pk_ == idler[np.argmax(alan)]
            prc = np.full(len(A), 25, np.int64)
            for i in idler:
                f_ = pk_ == i
                q_ = P[f_]
                x0_, x1_ = np.abs(q_[..., 0]).min(), np.abs(q_[..., 0]).max()
                y0_, y1_, z0_, z1_ = q_[..., 1].min(), q_[..., 1].max(), q_[..., 2].min(), q_[..., 2].max()
                if kab[f_][0]:
                    t_ = 10
                elif x1_ > 4.4 and x0_ < 1 and z1_ - z0_ > 4:
                    t_ = 11
                elif z0_ < -6.3 and y0_ < 1.5:
                    t_ = 12
                elif z1_ > 1.9 and z0_ < -4.2 and x1_ < 0.4:
                    t_ = 13
                elif x0_ > 2.55 and x1_ < 2.75 and z1_ - z0_ > 1:
                    t_ = 14
                elif x0_ > 0.4 and x1_ < 0.85 and z1_ < -2 and z0_ < -4 and y0_ > 0.2:
                    t_ = 15
                elif y1_ < -0.5 and x1_ < 0.06 and z1_ < 0 and z0_ < -3:
                    t_ = 16
                elif x0_ > 0.7 and x1_ < 1.05 and z0_ > 3.0:
                    t_ = 17
                elif y0_ > 2.1 and z1_ < -4.5:
                    t_ = 18
                elif x0_ > 0.2 and x1_ < 0.45 and y1_ < -0.4 and z0_ > 4.1 and z1_ - z0_ > 0.8:
                    t_ = 19
                elif y0_ > 0.55 and z0_ > 1.88 and z1_ < 4.9 and x1_ < 0.42:
                    t_ = 20
                elif z1_ > 7:
                    t_ = 21
                elif z0_ > 5.85 + N9_DZ and x1_ > 0.3 and x0_ < 0.3:
                    t_ = 22
                elif x0_ > 0.6 and x1_ < 0.9 and z0_ > 0 and z1_ - z0_ > 2.5:
                    t_ = 23
                elif x0_ > 1.0:
                    t_ = 24
                else:
                    t_ = 25
                prc[f_] = t_
            for t_ in np.unique(prc):
                f_ = prc == t_
                print('PARCA', t_, 'öbek', len(np.unique(pk_[f_])), 'yüz', int(f_.sum()), 'alan', round(float(A[f_].sum()), 2), 'z', round(float(P[f_][..., 2].min()), 2), round(float(P[f_][..., 2].max()), 2))
            # Kabuğun dış yüzü: burun, orta, arka (z 2,0 ve -2,8'deki kesitlerden) ve sol, sağ yarı; dudağın içi, lülelerin içi ve aradaki kamalar kendi adalarında
            d_ = (nn[:, 0] * c[:, 0] + nn[:, 1] * c[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1]), 1e-6)
            r_ = np.hypot(c[:, 0], c[:, 1]) / np.maximum(np.hypot(n9_kes(c[:, 2], 1) * c[:, 0], np.where(c[:, 1] > 0, n9_kes(c[:, 2], 2), -n9_kes(c[:, 2], 3)) * c[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1]), 1e-6), 1e-6)
            gv = kab & (d_ > 0.12) & (c[:, 2] > -4.40) & (r_ > 0.8)
            sol_ = c[:, 0] > 0
            bol = np.where(c[:, 2] > 2.0, 0, np.where(c[:, 2] < -2.8, 2, 1))
            harita = np.where(gv, 1 + 1 * ~sol_ + 10 * bol, 0)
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
            sinif = np.where(gv, harita, np.where(prc == 11, 60 + (nn[:, 1] > 0), np.where(prc == 12, 64 + (nn[:, 0] > 0), 70 + prc)))
            acik = np.where(gv & (acik > 0.012), np.maximum(acik, 0.2), acik)
            ag = np.array([0.95, 1.0, 1.08, 1.05, 0.95, 0.8, 0.9, 0.95, 0.9, 0.95, 0.95, 0.9, 0.7, 0.85, 0.9, 0.9])[prc - 10]
            ag = np.where(gv, np.where(bol == 0, 1.12, 1.05), np.where(kab, 0.62, ag))
            ag = np.where((prc == 11) & (nn[:, 1] <= 0), 0.76, ag)
        elif o.name.startswith('j:elevator'):
            prc = np.full(len(A), 3)
            ag = np.where(nn[:, 1] > 0, 0.95, 0.70)
            sinif = (nn[:, 1] > 0) * 1
        elif o.name.startswith(('j:flap', 'j:aileron')):
            prc = np.full(len(A), 6 if 'flap' in o.name else 2)
            ag = np.where(nn[:, 1] > 0, 1.0, 0.76)
            sinif = (nn[:, 1] > 0) * 1
        else:
            prc = np.full(len(A), 4 if o.name == 'j:rudder' else 30 if 'takim' in o.name else 34 if o.name.endswith('N') else 32 if '2' in o.name else 33)
            ag = np.full(len(A), 1.08 if o.name == 'j:rudder' else 0.85)
        me.attributes.new('parca', 'FLOAT', 'FACE').data.foreach_set('value', (prc / 10.0).astype(np.float32))  # yüz başına parça numarası (doku.py id_fn)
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
            uv[ada] = (q - m_) * g_ + m_
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))

    def n9_paketle(adalar, G=1024, pay=1.0, tur=4):
        # Adaları karenin içine bit eşlem üzerinde yerleştirir: büyükten küçüğe, dört yönde denenip en alttaki boş yere (Blender'ın
        # paketleyicisi içbükey parçaların arasını boş bırakıyor). adalar: [(yüz, 3, 2)]; dönen: aynı sırada 0..1 uv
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

    # Paketleme: sağ yandaki hareketli parçalar dışarıda, ardından soldakilerin yerini alırlar. Seçim boş kalır: doku.py'nin kendi
    # paketlemesi bir şey değiştirmez
    N9_CIFT = {'j:elevatorR': 'j:elevatorL', 'j:takimRC': 'j:takimLC', 'j:kapak2R': 'j:kapak2L', 'j:kapakR': 'j:kapakL', 'j:kapak2N': 'j:kapakN'}
    N9U, N9A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        N9U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in N9_CIFT:
            N9A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(N9A))
    for (ad_, ada), q in zip(N9A, n9_paketle([N9U[a_][i_].astype(np.float64) for a_, i_ in N9A])):
        N9U[ad_][ada] = q
    for sag_, l_ in N9_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = N9Y[l_][0], N9Y[sag_][0] * [-1, 1, 1], N9U[l_], N9U[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', N9U[o.name].reshape(-1))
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
    n9_le = lambda a: np.interp(a, WR[:, 0], WR[:, 2])  # kanadın hücum kenarı (z) ve veteri
    n9_ve = lambda a: np.interp(a, WR[:, 0], WR[:, 3])
    n9_kz = lambda a, t: float(n9_le(a) - t * n9_ve(a))  # veter oranından z
    n9_tz = lambda a, t: float(np.interp(a, TR[:, 0], TR[:, 2]) - t * np.interp(a, TR[:, 0], TR[:, 3]))
    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri. P_: 'uv' adımının yüzlere yazdığı parça numarası (10 gövde, 11 kanat, 12 dikey kuyruk, 13 sırt borusu, 14 çit, 15 yatay kuyruğun
        kökü, 16 karın yüzgeci, 17 ve 19 top kaportaları, 18 kuyruk ucundaki boru, 20 kokpit çerçeveleri, 21 pitot, 22 ağız halkası, 23 kanat kökü, 24 ve 25 küçük parçalar)."""
        A = np.abs(X)
        m = {ad: np.isin(P_, no) for ad, no in (('kan', (11, 2, 6)), ('dik', (12, 4)), ('sirt', (13,)), ('cit', (14,)), ('yat', (3, 15)), ('vent', (16,)), ('topk', (17, 19)), ('boru', (18, 21)), ('cam', (20,)),
                                                ('kok', (23,)), ('ufak', (24, 25)), ('gov', (10, 22)), ('kapa', (30,)), ('kapo', (32,)), ('kapy', (33,)), ('kapn', (34,)))}
        m['kapak'] = m['kapa'] | m['kapo'] | m['kapy'] | m['kapn']
        lx, ly = A - 0.356, Y
        # Hava ağzının içi, lülelerin içi; lülelerin arasındaki kamalar
        m['ic'] = m['gov'] & ((P_ == 22) | (Z > 5.2) & (NX * X + NY * Y < -0.12 * np.hypot(X, Y)) | (Z < -4.10) & (np.hypot(lx, ly) < 0.352) & (NX * np.sign(X) * lx + NY * ly < 0.02))
        m['kama'] = m['gov'] & ~m['ic'] & ((Z < -4.44) | (Z < -4.30) & (A < 0.33) & (np.hypot(lx, ly) < 0.40) & (np.abs(NY) < 0.7))
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), T sırt, B karın, HL/HR sırt borusunun yanları, HT üstü, EL/ER çitler, DL/DR dikey kuyruk,
        V karın yüzgeci, C kokpit çerçeveleri, R kanat kökü, WL/WR kanadın üstü, WA altı, SL/SR yatay kuyruğun üstü, SA altı; O, P, Q, N takım kapakları."""
        A = np.abs(X)
        cev = np.arctan2(Y, A) * np.maximum((n9_kes(Z, 1) + (n9_kes(Z, 2) - n9_kes(Z, 3)) / 2) / 2, 0.1)
        dis = m['gov'] & ~m['ic'] & ~m['kama']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.22), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['H' + ad] = Yuz(m['sirt'] & t & (np.abs(NX) > 0.25), Z, Y, NX)
            out['C' + ad] = Yuz(m['cam'] & t & (np.abs(NX) > 0.2), Z, Y, NX)
            out['E' + ad] = Yuz(m['cit'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['W' + ad] = Yuz(m['kan'] & t & (NY > 0.03), Z, A, NY)
            out['S' + ad] = Yuz(m['yat'] & t & (NY > 0.03), Z, A, NY)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['HT'] = Yuz(m['sirt'] & (NY > 0.25), Z, X, NY)
        out['C'], out['R'] = Yuz(m['cam'], Z, X, None), Yuz(m['kok'], Z, Y, None)
        out['WA'], out['SA'] = Yuz(m['kan'] & (NY < -0.03), Z, A, NY), Yuz(m['yat'] & (NY < -0.03), Z, A, NY)
        out['V'] = Yuz(m['vent'] & (np.abs(NX) > 0.4), Z, Y, NX)
        out['O'], out['P'] = Yuz(m['kapa'] & (np.abs(NX) > 0.4), Z, Y, NX), Yuz(m['kapo'], Z, Y, None)
        out['Q'], out['N'] = Yuz(m['kapy'] & (np.abs(NX) > 0.4), Z, Y, NX), Yuz(m['kapn'] & (np.abs(NX) > 0.4), Z, Y, NX)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'D': ('DL', 'DR'), 'H': ('HL', 'HR'), 'CC': ('CL', 'CR'), 'E': ('EL', 'ER'), 'W': ('WL', 'WR'), 'S': ('SL', 'SR'), 'WW': ('WL', 'WR', 'WA'), 'SS': ('SL', 'SR', 'SA')}.get(ad, (ad,))

    # doku.py'nin genel maskeleri kendi bölgelerimizden
    n9_m = bolgeler(x, y, z, nx, ny, nz, PARCA)
    tailplane = np.zeros_like(solid)
    fin = n9_m['dik'] & solid
    wing[...] = n9_m['kan'] & solid
    fus = solid & ~fin & ~wing
    del n9_m

if ADIM == 'dikis':
    CIZ, KAP = [], []

    def c_(yuz, pts, **k):
        CIZ.append((yuz, pts, k))

    def sira_(yuz, zs, a, b, p=0.036, **k):
        # Yalnız perçin: dik sıralar (ara çerçeveler)
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **k)

    def kap(yuz, sk, ton=0.0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı
        KAP.append((yuz, sk, ton, k))

    N9_NOK, N9_VID, N9_KVD = [], [], []  # boyada da koyu duran vidalar: tek tek, çizgi boyunca, kapak çevresinde

    def nok_(yuz, pts, r=0.0065, guc=0.6, kir=1.0):
        for z_, v_ in pts:
            c_(yuz, [(z_ + 0.016, v_), (z_ - 0.016, v_)], k=0, vida=0.032, vr=r, kir=kir, cek=0.0)
            N9_NOK.append((yuz, z_, v_, r, guc))

    def vid_(yuz, pts, adim=0.057, r=0.0065, guc=0.5, k=0, cek=0.25, voff=(0.0,), **kw):
        # Çizgi boyunca iri vidalar
        c_(yuz, pts, k=k, vida=adim, vr=r, cek=cek, voff=voff, **kw)
        for o_ in voff:
            N9_VID.append((yuz, pts, adim, r, guc, o_))

    def kvd_(yuz, sk, ton=0.0, vida=0.05, ic=0.018, vr=0.0062, guc=0.5, **k):
        # Çevresi vidalı kapak
        kap(yuz, sk, ton, vida=vida, ic=ic, vr=vr, **k)
        N9_KVD.append((yuz, sk, vida, ic, vr, guc))

    def ova_(z, v, rz, rv, n=28, egim=0.0):
        # Oval: egim derece (z ekseninden v'ye)
        c1_, s1_ = math.cos(math.radians(egim)), math.sin(math.radians(egim))
        q_ = [(rz * math.cos(t_), rv * math.sin(t_)) for t_ in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        return ('c', [(z + a_ * c1_ - b_ * s1_, v + a_ * s1_ + b_ * c1_) for a_, b_ in q_])

    def ykr_(pts, r=0.02, kapali=True):
        # Köşeleri yuvarlatılmış çokgen ya da kırık çizgi
        n_ = len(pts)
        out = []
        for i_ in range(n_):
            if not kapali and i_ in (0, n_ - 1):
                out.append(pts[i_])
                continue
            a_, b_, c_3 = pts[i_ - 1], pts[i_], pts[(i_ + 1) % n_]
            for q_, o_ in ((a_, 1), (c_3, 0)):
                L_ = math.hypot(q_[0] - b_[0], q_[1] - b_[1])
                t_ = min(r / L_, 0.45)
                p_ = (b_[0] + (q_[0] - b_[0]) * t_, b_[1] + (q_[1] - b_[1]) * t_)
                if o_:
                    p0_ = p_
                else:
                    out += [p0_, ((p0_[0] + p_[0]) / 4 + b_[0] / 2, (p0_[1] + p_[1]) / 4 + b_[1] / 2), p_]
        return out
    zx_ = lambda l_: [(b_, a_) for a_, b_ in l_]  # (|x|, z) -> (z, |x|)

    # ---- Burun: dudak halkası, üst levha, topların yanındaki oval çelik levha
    if not N9_PT:
        c_('G', [(5.715, 0.55), (5.74, 0.2), (5.745, 0.0), (5.735, -0.25), (5.69, -0.56)], k=1.0, kir=1.0)
        sira_('G', (5.765, 5.70), 0.55, -0.56, 0.034, kir=0.7, cek=0.4)
        c_('Y', [(6.02, -0.02), (5.745, -0.02)], k=0.7, kir=0.7)
        c_('Y', [(5.71, 0.505), (5.4, 0.48), (5.1, 0.455), (4.69, 0.445)], k=0.9, kir=0.9)
        c_('Y', [(4.69, 0.445), (4.62, 0.68)], k=0.9, kir=0.9)
        c_('Y', [(4.66, 0.44), (4.2, 0.452), (3.7, 0.465), (3.15, 0.475)], k=0.75, kir=0.85, per=0.038, offs=(-0.014,), cek=0.3)
        c_('Y', [(4.6, 0.645), (4.3, 0.61), (4.18, 0.595), (4.05, 0.55), (3.72, 0.575), (3.71, 0.61)], k=0.7, kir=0.8)
        for z_, y_ in ((5.24, 0.49), (4.72, 0.475)):
            kap('Y', ('k', z_ - 0.02, z_ + 0.02, y_ - 0.03, y_ + 0.03, 0.008), 0.0, k=0.9)
        kap('YR', ('k', 5.62, 5.66, 0.49, 0.55, 0.008), 0.0, k=0.9)
        N9_OVAL = ova_(4.30, -0.05, 0.835, 0.445, 56)
        kap('Y', N9_OVAL, 0.0, k=1.0, gen=1.2)
        c_('Y', [(4.30 + 0.815 * math.cos(t_), -0.05 + 0.427 * math.sin(t_)) for t_ in np.linspace(0, 2 * math.pi, 73)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.3)
        # Solda burunda: yazı çerçevesi, orta noktalı yuvarlak kapak
        kap('YL', ('d', 5.855, -0.305, 0.06), 0.0, k=1.0)
        nok_('YL', [(5.855, -0.305)], 0.008, 0.7)
        c_('Y', [(5.65, -0.52), (4.95, -0.59)], k=0.9, kir=1.0)
        kap('YL', ('k', 4.795, 4.865, -0.583, -0.547, 0.017), 0.0, k=1.0)
        kap('YL', ('k', 4.51, 4.71, -0.595, -0.535, 0.012), 0.0, k=0.8)
        # Sağda burun topunun oluğu
        c_('YR', [(4.65, -0.46), (4.7, -0.42), (4.78, -0.405), (5.3, -0.385), (5.73, -0.36)], k=0.9, kir=1.0)
        c_('YR', [(4.70, -0.49), (4.735, -0.45), (4.9, -0.435), (5.25, -0.425), (5.58, -0.45), (5.72, -0.47)], k=0.9, kir=1.0)
        kap('YR', ('k', 3.13, 3.45, -0.565, -0.515, 0.012), 0.0, k=1.2, gen=1.4)
        kap('YR', ova_(3.72, -0.53, 0.05, 0.028, 18), 0.05, k=0.9)
    else:
        # MiG-19PT: başlığın eğik dikişi, yeşil radar kapağının düz alt kenarı, üstte iki yana açılan aygıt kapağı
        N9_BAS = [(6.045, 0.58), (6.015, 0.40), (5.987, 0.15), (5.965, -0.13), (5.953, -0.33), (5.947, -0.57)]
        c_('G', N9_BAS, k=1.0, gen=1.1, kir=1.0, per=0.036, offs=(-0.018, 0.018), cek=0.5)
        c_('Y', [(6.445, 0.135), (5.987, 0.15)], k=0.95, gen=1.1, kir=0.8, per=0.032, offs=(0.016,), cek=0.3)
        c_('Y', [(6.0, 0.392), (5.62, 0.396), (5.25, 0.403), (4.73, 0.424), (4.66, 0.44)], k=0.95, kir=1.0)
        c_('Y', [(4.66, 0.44), (4.2, 0.452), (3.7, 0.465), (3.15, 0.475)], k=0.75, kir=0.85, per=0.038, offs=(-0.014,), cek=0.3)
        c_('Y', [(4.6, 0.645), (4.3, 0.61), (4.18, 0.595), (4.05, 0.55), (3.72, 0.575), (3.71, 0.61)], k=0.7, kir=0.8)
        c_('Y', [(5.70, 0.399), (5.60, 0.554), (5.585, 0.60)], k=0.9, kir=0.9, per=0.034, offs=(0.015,), cek=0.3)
        c_('Y', [(4.775, 0.424), (4.64, 0.62), (4.625, 0.67)], k=0.9, kir=0.9, per=0.034, offs=(-0.015,), cek=0.3)
        for s_ in (1, -1):
            c_('T', [(5.59, 0.26 * s_), (5.575, 0.0)], k=0.9, kir=0.9)
            c_('T', [(4.63, 0.28 * s_), (4.62, 0.17 * s_)], k=0.9, kir=0.9)
        for z_, y_ in ((5.625, 0.42), (5.255, 0.43), (4.745, 0.455)):
            kap('Y', ('c', [(z_ - 0.018, y_ + 0.045), (z_ + 0.010, y_ + 0.045), (z_ + 0.022, y_ - 0.022), (z_ - 0.010, y_ - 0.022)]), 0.0, k=1.1)
            nok_('Y', [(z_ + 0.02, y_ - 0.045), (z_ - 0.02, y_ - 0.045)], 0.006, 0.6)
        kvd_('YL', ova_(5.496, 0.535, 0.062, 0.028, 24, -12), 0.0, vida=0.045, k=0.9)
        kvd_('YR', ova_(4.872, 0.555, 0.062, 0.028, 24, -12), 0.0, vida=0.045, k=0.9)
        N9_OVAL = ('c', [(4.795, -0.045), (4.775, 0.005), (4.722, 0.055), (4.62, 0.119), (4.50, 0.153), (4.40, 0.166), (4.30, 0.165), (4.20, 0.150), (4.125, 0.128), (4.095, 0.09), (4.082, 0.02), (4.076, -0.06),
                          (4.080, -0.17), (4.10, -0.218), (4.15, -0.240), (4.22, -0.254), (4.35, -0.269), (4.47, -0.258), (4.60, -0.205), (4.71, -0.130), (4.775, -0.085)])
        kap('Y', N9_OVAL, 0.0, k=1.0, gen=1.2)
        c_('Y', [(4.31 + 0.93 * (z_ - 4.31), -0.05 + 0.92 * (y_ + 0.05)) for z_, y_ in N9_OVAL[1] + N9_OVAL[1][:1]], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.3)
        # Solda: kapağın üstünde köşesi yuvarlak küçük kapak, altta orta noktalı yuvarlak kapak; sağda kameranın kaidesi ve önündeki kutu
        kap('YL', ('k', 6.215, 6.31, 0.20, 0.275, 0.026), 0.0, k=1.0)
        kap('YL', ('d', 6.238, -0.415, 0.062), 0.0, k=1.0)
        nok_('YL', [(6.238, -0.415)], 0.008, 0.7)
        kap('YR', ('k', 6.38, 6.45, -0.025, 0.05, 0.008), 0.0, k=1.0)
        kvd_('YR', ('c', ykr_([(6.42, -0.058), (6.385, -0.055), (6.05, -0.085), (6.028, -0.128), (5.90, -0.160), (5.868, -0.225), (5.99, -0.290), (6.0, -0.326), (6.30, -0.315), (6.42, -0.285)], 0.02)), 0.0, vida=0.07, k=1.1, gen=1.2)
        vid_('Y', [(5.93, -0.52), (4.65, -0.505)], 0.21, 0.0085, 0.65, k=0.85, cek=0.0)
        kap('YL', ('k', 4.51, 4.63, -0.635, -0.565, 0.014), 0.0, k=0.9)
        kap('YR', ova_(4.70, -0.585, 0.055, 0.03, 18), 0.05, k=0.9)
        c_('Y', [(4.49, -0.52), (4.47, -0.70)], k=0.8, kir=0.9, per=0.036, offs=(-0.015,), cek=0.3)
        kap('YR', ova_(3.72, -0.53, 0.05, 0.028, 18), 0.05, k=0.9)
    # ---- Alt yan: uzun dikişler, kanadın altı
    if not N9_PT:
        c_('Y', [(5.7, -0.505), (4.65, -0.505)], k=0.7, kir=0.9)
    vid_('Y', [(4.65, -0.505), (3.09, -0.505)], 0.185, 0.0085, 0.65, k=0.95, cek=0.0)
    c_('Y', [(3.16, -0.25), (3.16, -0.505)], k=0.8, kir=0.9, per=0.036, cek=0.4)
    vid_('G', [(3.09, -0.505), (3.09, -0.72)], 0.05, 0.0065, 0.5, k=0.9)
    vid_('G', [(2.02, -0.55), (2.02, -0.80)], 0.05, 0.0065, 0.5, k=0.9)
    vid_('Y', [(3.09, -0.57), (1.95, -0.57)], 0.2, 0.008, 0.6, k=0.9, cek=0.0)
    kap('Y', ('d', 2.79, -0.515, 0.05), 0.0, k=0.9)
    kvd_('Y', ('k', 1.92, 2.09, -0.50, -0.33, 0.012), 0.03, vida=0.05, k=0.9)
    for z0_, z1_ in ((0.35, 0.52), (0.10, 0.24)):
        kap('Y', ('k', z0_, z1_, -0.478, -0.452, 0.012), 0.0, k=1.0)
    c_('Y', [(0.10, -0.47), (-0.28, -0.47)], k=1.3, gen=1.6, kir=1.2)
    kap('Y', ('d', -0.26, -0.555, 0.03), 0.0, k=1.0)
    for z_ in (0.09, -0.20):
        c_('G', [(z_, -0.48), (z_, -0.74)], k=0.8, kir=0.9, per=0.036, offs=(-0.015,), cek=0.3)
    c_('Y', [(-0.87, -0.45), (-0.86, -0.56), (-0.93, -0.59), (-1.65, -0.58), (-1.8, -0.53)], k=0.8, kir=0.9)
    c_('Y', [(-1.95, -0.50), (-2.857, -0.47)], k=0.6, kir=0.8)
    # Karın yüzgeci
    c_('V', [(-0.7, -0.735), (-2.2, -0.69)], k=0.8, kir=0.9, per=0.04, offs=(-0.014,), cek=0.2)
    kap('V', ('k', -2.18, -2.13, -0.81, -0.71, 0.022), 0.0, k=1.2, gen=1.3)
    c_('V', [(-2.23, -0.66), (-2.23, -0.87)], k=0.9, kir=0.9)
    sira_('V', (-1.0, -1.4, -1.8, -2.6, -2.95), -0.66, -0.86, 0.036, kir=0.5, cek=0.2)
    # Karın (görsellerde görünmeyen yer): burun takımının ardından uzun orta dikiş, çerçeve birleşimleri, vidalı muayene kapakları
    for s_ in (1, -1):
        c_('B', [(5.70 + 0.65 * N9_DZ, 0.24 * s_), (5.45, 0.245 * s_)], k=0.8, kir=0.8)
        c_('B', [(4.50, 0.24 * s_), (3.09, 0.26 * s_)], k=0.8, kir=0.9, per=0.038, cek=0.3)
        c_('B', [(1.35, 0.30 * s_), (0.09, 0.30 * s_)], k=0.8, kir=0.9, per=0.038, cek=0.3)
        c_('B', [(-0.2, 0.32 * s_), (-2.0, 0.32 * s_), (-2.857, 0.30 * s_)], k=0.7, kir=0.9, per=0.038, cek=0.3)
        for z_, x_, rz_, rx_ in ((4.05, 0.13, 0.11, 0.075), (0.72, 0.15, 0.12, 0.08), (-1.35, 0.17, 0.10, 0.075), (-2.35, 0.16, 0.10, 0.075), (-3.35, 0.22, 0.09, 0.07)):
            kvd_('B', ova_(z_, x_ * s_, rz_, rx_), 0.03, vida=0.05, k=0.9)
    # ---- Yanlar, ön ve orta: çerçeve birleşimleri, uzun perçin sıraları, kapaklar, muayene kapağı
    c_('Y', [(3.13, 0.645), (3.13, 0.475)], k=0.9, kir=0.95, per=0.036, offs=(-0.015,), cek=0.4)
    c_('Y', [(3.16, 0.475), (3.16, 0.12)], k=0.95, kir=1.0, per=0.036, offs=(-0.015, 0.016), cek=0.4)
    c_('Y', [(3.12, 0.615), (2.0, 0.615)], k=0.9, kir=1.1)
    c_('Y', [(3.12, 0.6375), (-1.7, 0.6375)], k=0, per=0.036, offs=(-0.0125, 0.0125), kir=0.8, cek=0.5)
    for y_, z1_, k_ in ((0.49, 2.0, 0.6), (0.395, 2.0, 0.6), (0.28, 2.0, 0.6)):
        c_('Y', [(3.1, y_), (z1_, y_)], k=0, per=0.036, offs=(0.0,), kir=k_, cek=0.5)
    c_('Y', [(1.15, 0.39), (-2.8, 0.39)], k=0, per=0.036, offs=(0.0,), kir=0.4, cek=0.35)
    c_('Y', [(1.15, 0.30), (-2.2, 0.30)], k=0, per=0.036, offs=(0.0,), kir=0.4, cek=0.35)
    for z_, y_, r_ in ((2.91, 0.305, 0.033), (2.445, 0.535, 0.03), (1.695, 0.54, 0.03)):
        kap('Y', ('d', z_, y_, r_), 0.0, k=1.0, gen=1.1)
        nok_('Y', [(z_, y_)], 0.0055, 0.55)
    for z0_, z1_ in ((2.67, 2.86), (2.28, 2.47)):
        kap('Y', ('k', z0_, z1_, 0.1975, 0.2525, 0.027), 0.02, k=1.1, gen=1.2)
    # Kanadın kökü boyunca somunlu şerit
    N9_KOKS = [(3.5, 0.11), (3.1, 0.155), (2.7, 0.165), (2.0, 0.17), (1.0, 0.17), (0.0, 0.165), (-0.9, 0.12), (-1.45, 0.05)]
    vid_('Y', N9_KOKS, 0.058, 0.0085, 0.72, cek=0.5)
    c_('Y', [(z_, y_ + 0.030) for z_, y_ in N9_KOKS], k=0.7, kir=0.95)
    vid_('R', [(3.45, 0.04), (3.1, 0.075), (2.4, 0.085), (0.35, 0.085)], 0.058, 0.0075, 0.55, cek=0.4)
    c_('G', [(2.01, 0.78), (2.01, 0.12)], k=1.0, kir=1.0, per=0.036, offs=(-0.015, 0.015), cek=0.4)
    N9_KAPI = ('k', 1.49, 2.005, 0.18, 0.465, 0.03)
    kvd_('Y', N9_KAPI, 0.0, vida=0.057, ic=0.017, vr=0.0095, guc=0.85, k=1.0)
    nok_('Y', [(1.775, y_) for y_ in (0.42, 0.36, 0.30, 0.25)], 0.0095, 0.8)
    for z_ in (1.20, 1.16):
        c_('G', [(z_, 0.78), (z_, 0.12)], k=0.95, kir=1.0, per=0.036, offs=(-0.014,), cek=0.4)
    c_('Y', [(1.16, 0.45), (-0.09, 0.45)], k=0.9, kir=0.95)
    nok_('Y', [(z_, 0.468) for z_ in (1.11, 0.86, 0.65, 0.40, 0.19, -0.02)], 0.009, 0.75)
    for z_ in (-0.09, -0.19):
        c_('G', [(z_, 0.78), (z_, 0.13)], k=1.0, gen=1.1, kir=1.1)
    vid_('G', [(-0.14, 0.76), (-0.14, 0.15)], 0.06, 0.0065, 0.45, cek=0.0)
    for z0_, z1_ in ((0.42, 0.63), (0.13, 0.37)):
        kap('Y', ('k', z0_, z1_, 0.59, 0.63, 0.012), 0.05, k=0.8)
    kap('Y', ('d', -0.55, 0.575, 0.07), 0.02, k=1.0, gen=1.2)
    nok_('Y', [(-0.55, 0.575)] + [(-0.55 + 0.04 * math.cos(q_), 0.575 + 0.04 * math.sin(q_)) for q_ in (0.8, 2.37, 3.94, 5.5)], 0.0075, 0.8)
    for z_, y_ in ((-0.33, 0.69), (-0.25, 0.64)):
        kap('Y', ova_(z_, y_, 0.034, 0.022, 16), 0.02, k=0.9)
    # ---- Yanlar, arka
    kap('YL', ('d', -1.415, 0.525, 0.065), 0.02, k=1.0, gen=1.2)
    nok_('YL', [(-1.415, 0.525)], 0.010, 0.8)
    c_('Y', [(-1.65, 0.005), (-2.857, 0.005)], k=0.95, kir=1.0, per=0.036, offs=(0.016,), cek=0.4)
    c_('Y', [(-2.1, 0.19), (-2.857, 0.165)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.5)
    c_('Y', [(-1.9, -0.065), (-3.9, -0.065)], k=0, per=0.036, offs=(-0.011, 0.011), kir=0.7, cek=0.5)
    N9_KKOK = [(-2.857, 0.545), (-2.7, 0.54), (-2.5, 0.53), (-2.3, 0.50), (-2.225, 0.465), (-2.2, 0.42), (-2.225, 0.38), (-2.3, 0.35), (-2.5, 0.29), (-2.7, 0.265), (-2.857, 0.255)]
    c_('Y', N9_KKOK, k=0.95, kir=1.0)
    kap('Y', ova_(-2.77, 0.50, 0.045, 0.028, 18), 0.0, k=1.0)
    c_('G', [(-2.857, 0.70), (-2.853, 0.60), (-2.865, 0.42), (-2.857, 0.0), (-2.857, -0.70)], k=1.15, gen=1.3, kir=1.15, per=0.036, offs=(-0.018, 0.018), cek=0.6)
    c_('G', [(-3.94, 0.47), (-3.94, -0.47)], k=1.1, gen=1.2, kir=1.1, per=0.036, offs=(-0.017, 0.017), cek=0.6)
    c_('Y', [(-2.857, 0.0), (-3.94, 0.0), (-4.42, 0.0)], k=0.9, kir=1.0, per=0.036, offs=(0.016,), cek=0.4)
    c_('Y', [(-2.9, -0.30), (-3.9, -0.27)], k=0, per=0.036, offs=(0.0,), kir=0.6, cek=0.5)
    c_('Y', [(-2.9, 0.20), (-3.9, 0.17)], k=0, per=0.036, offs=(0.0,), kir=0.6, cek=0.5)
    # Ara çerçevelerin perçin kolonları
    sira_('G', (5.86, 5.76, 5.66, 5.545, 5.43, 5.32, 5.21, 5.10, 4.99, 4.88, 4.785, 4.68) if N9_PT else (5.55, 5.42, 5.30, 5.18, 4.68), 0.72, -0.70, 0.035, kir=0.65, cek=0.6)
    sira_('G', ( 4.52, 4.42, 4.30, 4.26, 4.20, 4.14, 3.97, 3.93, 3.86, 3.81, 3.72, 3.61, 3.5, 3.4, 3.29), 0.72, -0.70, 0.035, kir=0.65, cek=0.6)
    sira_('G', (2.77, 2.73, 2.38, 2.34, 1.47, 0.98, 0.94, 0.83, 0.66, 0.44, 0.39, 0.23), 0.72, 0.18, 0.035, kir=0.65, cek=0.6)
    sira_('G', (2.77, 2.38, 1.47, 0.98, 0.66, 0.39), -0.20, -0.78, 0.035, kir=0.65, cek=0.6)
    sira_('G', (-0.28, -0.43, -0.57, -0.70, -0.83, -0.87, -1.0, -1.13, -1.17, -1.3, -1.43, -1.55, -1.68, -1.72), 0.70, 0.10, 0.035, kir=0.65, cek=0.6)
    sira_('G', (-0.43, -0.70, -1.0, -1.3, -1.55), -0.25, -0.70, 0.035, kir=0.65, cek=0.6)
    sira_('G', (-1.85, -2.0, -2.15, -2.27, -2.31, -2.43, -2.57, -2.60, -2.72), 0.70, -0.68, 0.035, kir=0.7, cek=0.65)
    sira_('G', [float(z_) for z_ in np.arange(-3.0, -3.92, -0.13)] + [-4.1, -4.25], 0.60, -0.62, 0.035, kir=0.7, cek=0.65)

    # ---- Sırt borusu ve etekleri
    c_('H', [(2.05, 0.765), (-0.90, 0.765)], k=0.6, kir=0.8)
    nok_('H', [(z_ + o_, 0.80) for z_ in (0.65, -0.13, -0.57) for o_ in (0.03, -0.03)], 0.006, 0.55)
    N9_ETEK = [(z_, x_ - 0.012) for z_, x_ in N9_BORU]
    for s_ in (1, -1):
        vid_('HT', [(z_, x_ * s_) for z_, x_ in N9_ETEK if z_ < -0.6], 0.057, 0.0065, 0.55, cek=0.3)
        vid_('T', [(z_, (x_ + 0.016) * s_) for z_, x_ in N9_BORU if z_ > -1.1], 0.057, 0.006, 0.5, cek=0.3)
    c_('H', [(-0.95, 0.755), (-1.27, 0.825)], k=0.8, kir=0.9)
    c_('H', [(-1.27, 0.66), (-1.27, 0.93)], k=0.9, kir=0.95)
    c_('H', [(-1.945, 0.62), (-1.945, 0.96)], k=1.0, kir=1.0)
    nok_('H', [(-1.925, y_) for y_ in (0.91, 0.865, 0.81, 0.76, 0.71)], 0.0065, 0.6)
    vid_('H', [(-2.77, 0.60), (-2.77, 1.06)], 0.055, 0.0065, 0.6)
    c_('H', [(-2.755, 0.60), (-2.755, 1.07)], k=1.0, gen=1.1, kir=1.0)
    sira_('H', (-2.15, -2.35, -2.55, -3.0, -3.15), 0.62, 0.99, 0.036, kir=0.6, cek=0.5)
    c_('H', [(-1.95, 0.80), (-2.75, 0.83)], k=0, per=0.036, offs=(0.0,), kir=0.5, cek=0.4)
    kap('HL', ('d', -1.775, 0.805, 0.045), 0.0, k=0.8, gen=1.1)

    # ---- Kanopinin arkasındaki kaporta: cam kenarını izleyen vidalar, eğik derz, dipte vida sırası, arka ucunda ek yeri
    c_('CC', [(2.152, 0.878), (2.18, 0.845), (2.215, 0.815), (2.25, 0.78), (2.297, 0.728)], k=0.9, kir=0.9)
    nok_('CC', [(2.435, 0.893), (2.46, 0.853), (2.483, 0.797), (2.515, 0.746), (2.567, 0.722), (2.62, 0.715), (2.187, 0.852), (2.212, 0.812), (2.242, 0.768), (1.945, 0.767), (2.025, 0.768), (2.10, 0.768), (2.175, 0.757)], 0.0085, 0.72)
    nok_('H', [(1.83, 0.775), (1.885, 0.80), (1.883, 0.772)], 0.0085, 0.65)
    c_('H', [(1.893, 0.845), (1.917, 0.75)], k=0.8, kir=0.9)

    # ---- Sırt (x işaretli): zincir gibi iki menteşe, vidalı kapaklar
    vid_('T', [(1.175, 0.60), (1.175, -0.60)], 0.055, 0.006, 0.5, cek=0.2)
    nok_('T', [(-0.06, s_ * x_) for s_ in (1, -1) for x_ in (0.59, 0.49, 0.40, 0.26)], 0.008, 0.7)
    for s_ in (1, -1):
        vid_('T', [(1.16, 0.175 * s_), (-0.08, 0.175 * s_)], 0.028, 0.0075, 0.55, k=0.6, cek=0.2, voff=(-0.010, 0.010))
        kap('T', ('d', -0.29, 0.31 * s_, 0.06), 0.02, k=1.0, gen=1.2)
        nok_('T', [(-0.29, 0.31 * s_)], 0.009, 0.75)
        kvd_('T', ('k', -0.525, -0.375, 0.19 * s_ - 0.075, 0.19 * s_ + 0.075, 0.03), 0.03, vida=0.05, k=1.0)
        kap('T', ('d', -0.64, 0.19 * s_, 0.068), 0.03, k=1.0, gen=1.2)
        kvd_('T', ('d', -0.835, 0.19 * s_, 0.08), 0.03, vida=0.052, k=1.0)
        kvd_('T', ova_(-1.40, 0.29 * s_, 0.135, 0.065), 0.03, vida=0.05, k=1.0)
        kap('T', ('d', -2.28, (0.345 if s_ > 0 else -0.33), 0.06), 0.02, k=1.0, gen=1.2)
        nok_('T', [(-2.28, (0.345 if s_ > 0 else -0.33))], 0.010, 0.75)
        kap('T', ('d', -2.73, 0.335 * s_, 0.06), 0.02, k=1.0, gen=1.1)
        kap('T', ('d', -2.75, 0.507 * s_, 0.028), 0.0, k=1.0)
        kvd_('T', ova_(-2.95, 0.335 * s_, 0.113, 0.063), 0.03, vida=0.045, k=1.0)
        kvd_('T', ('d', -3.52, 0.228 * s_, 0.065), 0.02, vida=0.068, k=1.0)
        c_('T', [(-2.857, 0.42 * s_), (-3.35, 0.425 * s_), (-3.55, 0.465 * s_), (-3.8, 0.495 * s_), (-4.4, 0.50 * s_)], k=0.9, kir=1.0, per=0.036, offs=(-0.014, 0.014), cek=0.4)
        kvd_('T', ('k', -3.93, -3.80, *sorted((0.21 * s_, 0.50 * s_)), 0.02), 0.04, vida=0.05, k=1.0)
        kvd_('T', ova_(-4.03, 0.35 * s_, 0.065, 0.12), 0.04, vida=0.048, k=1.0)
        c_('T', [(z_ - 0.30, 0.41 * s_) for z_ in (0.2, -2.5)], k=0, per=0.036, offs=(-0.011, 0.011), kir=0.6, cek=0.5)
    kvd_('T', ('k', 1.53, 1.71, 0.18, 0.30, 0.015), 0.03, vida=0.045, k=1.0)
    kvd_('T', ('k', 1.31, 1.43, 0.22, 0.31, 0.012), 0.03, vida=0.04, k=1.0)
    kvd_('T', ova_(1.585, -0.13, 0.095, 0.05), 0.03, vida=0.045, k=1.0)
    for x_, z_ in ((0.42, -0.23), (0.19, -0.22), (-0.16, -0.22)):
        kap('T', ('d', z_, x_, 0.028), 0.0, k=1.0)
    kap('T', ('d', -1.135, 0.30, 0.06), 0.03, k=1.0)
    kvd_('T', ova_(-2.0, -0.30, 0.13, 0.065), 0.03, vida=0.05, k=1.0)
    kvd_('T', ova_(-2.53, 0.35, 0.09, 0.055), 0.03, vida=0.045, k=1.0)
    kap('T', ('d', -3.19, 0.325, 0.065), 0.03, k=1.0)

    # ---- Dikey kuyruk
    N9_SER = [(-3.19, 1.075), (-3.81, 1.49), (-4.3, 1.80), (-4.9, 2.19)]
    zs_ = lambda y_: float(np.interp(y_, [1.075, 1.49, 1.80, 2.19], [-3.19, -3.81, -4.3, -4.9])) if y_ > 1.075 else -3.19 + (1.075 - y_) * 1.494
    zh_ = lambda y_: -4.582 - 1.0349 * (y_ - 0.853)
    zt_ = lambda y_: -4.95 - 0.8748 * (y_ - 0.471)
    c_('D', [(-3.02, 1.135), (-3.21, 1.07), (-3.31, 1.01), (-3.345, 0.93), (-3.345, 0.62)], k=1.0, kir=1.0, per=0.05, offs=(-0.016,), cek=0.4)
    c_('D', N9_SER, k=1.0, gen=1.1, kir=1.0, per=0.034, offs=(-0.016,), cek=0.5)
    for a_, b_ in (((-3.80, 1.48), (-3.725, 1.6)), ((-4.165, 1.72), (-4.11, 1.80)), ((-4.785, 2.12), (-4.755, 2.18))):
        c_('D', [a_, b_], k=0.9, kir=0.9)
    nok_('D', [(-3.835, 1.51), (-3.88, 1.54), (-3.92, 1.565), (-3.97, 1.595), (-4.015, 1.63), (-4.065, 1.655), (-4.11, 1.69), (-4.15, 1.72), (-3.80, 1.56), (-3.78, 1.60)], 0.0065, 0.65)
    c_('D', [(-4.9, 2.19), (-5.8, 2.19), (-6.3, 2.19)], k=0.9, kir=0.95)
    kvd_('D', ('k', -5.38, -5.02, 1.92, 2.13, 0.09), 0.03, vida=0.062, ic=0.03, vr=0.0075, guc=0.7, k=1.0)
    kap('D', ova_(-5.43, 2.285, 0.05, 0.03, 16), 0.0, k=0.8)
    kap('D', ('c', ykr_([(-3.89, 0.585), (-4.0, 0.70), (-4.06, 0.715), (-4.12, 0.65), (-4.14, 0.53), (-3.95, 0.55)], 0.03)), 0.03, k=1.0)
    nok_('D', [(-3.925, 0.595), (-3.97, 0.645), (-4.015, 0.688), (-4.06, 0.692), (-4.10, 0.64), (-4.117, 0.575), (-4.02, 0.56)], 0.007, 0.65)
    for l_, v0_, v1_ in (([(-4.235, 0.55), (-4.565, 0.875)], (-4.3, 0.585), (-4.57, 0.835)), ([(-4.46, 0.53), (-4.71, 0.77)], (-4.51, 0.575), (-4.66, 0.73))):
        c_('D', l_, k=0.9, kir=1.0)
        n_9 = max(2, int(round(math.hypot(v1_[0] - v0_[0], v1_[1] - v0_[1]) / 0.05)))
        nok_('D', [(v0_[0] + (v1_[0] - v0_[0]) * i_ / n_9, v0_[1] + (v1_[1] - v0_[1]) * i_ / n_9) for i_ in range(n_9 + 1)], 0.0068, 0.65)
    # Baklava perçin düzeni: A ailesi hücum kenarı şeridiyle menteşe arasında sabit oranda, B ailesi öne yatık
    KPT = dict(k=0, per=0.027, offs=(-0.0065, 0.0065), kir=0.42, cek=1.25)
    ys_ = np.arange(0.60, 2.195, 0.04)
    for t_ in (0.115, 0.245, 0.376, 0.50, 0.633, 0.777, 0.90):
        l_ = [(zs_(y_) + t_ * (zh_(y_) - zs_(y_)), float(y_)) for y_ in ys_]
        c_('D', [p_ for p_ in l_ if p_[0] < -3.36][::8] + [l_[-1]], **KPT)
    N9_KB = [-3.45, -3.70, -3.95, -4.20, -4.51, -4.76] + [-5.01 - 0.25 * i_ for i_ in range(9)]
    for z0_ in N9_KB:
        l_ = [(z0_ + (y_ - 0.9) / 1.12, float(y_)) for y_ in np.arange(0.60, 2.19, 0.01)]
        i_ = [p_ for p_ in l_ if zh_(p_[1]) < p_[0] < min(zs_(p_[1]), -3.36)]
        if len(i_) > 3:
            c_('D', [i_[0], i_[-1]], **KPT)
        d_ = [p_ for p_ in l_ if zt_(p_[1]) + 0.02 < p_[0] < zh_(p_[1]) - 0.10 and 0.79 < p_[1] < 2.12]
        if len(d_) > 3:
            c_('D', [d_[0], d_[-1]], **KPT)
    # Dümen: menteşenin 10 cm ardındaki çizgi, veter oranındaki sıralar, menteşe kolları, boynuz, kapaklar, fletner
    c_('D', [(zh_(y_) - 0.105, y_) for y_ in (0.80, 1.45, 2.02)], k=0.9, kir=1.0, per=0.034, offs=(-0.014,), cek=0.4)
    for t_ in (0.45, 0.75):
        c_('D', [(zh_(y_) + t_ * (zt_(y_) - zh_(y_)), y_) for y_ in (0.80, 1.45, 2.12)], **KPT)
    for pts_ in ([(-5.88, 1.945), (-5.815, 1.895), (-5.90, 1.86)], [(-5.155, 1.25), (-5.09, 1.195), (-5.18, 1.16)]):
        kap('D', ('c', pts_), 0.0, k=1.0)
    c_('D', [(-6.3, 2.135), (-5.75, 2.125), (-5.70, 2.10), (-5.73, 2.07), (-5.80, 2.05), (-5.80, 2.02)], k=1.0, kir=1.0)
    nok_('D', [(-5.04, 1.07), (-5.0, 1.04), (-4.97, 1.0), (-4.94, 0.97), (-4.97, 0.94), (-5.0, 0.91), (-5.03, 0.885), (-5.06, 0.84), (-5.1, 0.81), (-5.07, 1.035), (-5.1, 1.0), (-5.13, 0.97), (-5.155, 0.935), (-5.19, 0.90)], 0.0065, 0.6)
    N9_FLT = [(zt_(0.76) + 0.10, 0.765), (zt_(1.05) + 0.10, 1.05), (zt_(1.05), 1.05)]
    c_('D', N9_FLT, k=1.0, kir=1.0)
    c_('D', [(-4.97, 1.2), (-4.83, 1.09)], k=0.8, kir=0.8)
    c_('D', [(-4.63, 0.77), (-4.58, 0.82), (-4.585, 0.87)], k=0.8, kir=0.8)
    # ---- Sınır tabakası çitleri: dik perçin kolonları, kökte iri vidalar
    sira_('E', (0.83, 0.73, 0.62, 0.38, 0.32, 0.18, 0.02, -0.14, -0.30, -0.45, -0.57, -0.70, -0.82, -1.0, -1.1, -1.2, -1.32, -1.45), 0.45, -0.25, 0.034, kir=0.55, cek=0.35)
    for z_ in (0.372, -0.296, -0.793):
        c_('E', [(z_, -0.05), (z_, 0.4)], k=0.7, kir=0.8)
    vid_('E', [(-1.1, -0.150), (-1.55, -0.165)], 0.05, 0.0085, 0.7, cek=0.2)

    # ---- Kanadın üstü ((|x|, z) yazıldı): hücum kenarı şeridi, kirişler, kapaklar
    le_ = lambda x_: 2.83 - 1.466 * (x_ - 1.32)
    N9_HKS = [(le_(x_) - 0.115, x_) for x_ in (0.98, 1.95, 2.62)], [(le_(x_) - 0.115, x_) for x_ in (2.68, 3.33, 4.44)]
    for l_ in N9_HKS:
        c_('WW', l_, k=1.0, kir=1.0, per=0.034, offs=(0.016,), cek=0.4)
        for ad_ in ('WL', 'WR'):
            vid_(ad_, [(z_ + 0.030, x_) for z_, x_ in l_], 0.057, 0.0078, 0.7, cek=0.2)
        vid_('WA', [(z_ + 0.026, x_) for z_, x_ in l_], 0.057, 0.0078, 0.7, cek=0.2)
        vid_('WA', [(z_ + 0.066, x_) for z_, x_ in l_], 0.057, 0.0078, 0.7, cek=0.2)
    for x_ in (0.98, 1.95, 3.33, 4.42):
        c_('WW', [(le_(x_), x_), (le_(x_) - 0.115, x_)], k=1.0, kir=1.0)
    N9_ANA = zx_([(0.87, 1.15), (1.2, 0.79), (1.58, 0.38), (2.0, -0.1), (2.36, -0.5), (2.6, -0.76)])
    N9_DIS = zx_([(2.92, -0.17), (3.2, -0.55), (3.55, -1.1), (4.0, -1.78), (4.45, -2.5)])
    N9_CPR = [zx_([(1.0, 2.25), (1.3, 1.74), (1.53, 1.35), (2.0, 0.65)]), zx_([(2.52, 1.0), (2.0, 0.66), (1.58, 0.38)]), zx_([(3.19, 0.03), (2.92, -0.17), (2.36, -0.5)])]
    for l_ in [N9_ANA, N9_DIS] + N9_CPR:
        c_('WW', l_, k=0.95, kir=1.0, per=0.034, offs=(-0.016, 0.016), cek=0.6)
    vid_('W', zx_([(0.86, 0.646), (2.55, -1.272)]), 0.045, 0.0068, 0.6, k=0.0, cek=0.3)  # kapakçığın menteşe vidaları
    kvd_('W', ('c', zx_([(0.82, 2.78), (1.0, 2.78), (1.18, 2.52), (1.18, 2.30), (0.82, 2.30)])), 0.0, vida=0.07, k=1.0)
    kvd_('W', ('d', 2.05, 0.90, 0.07), 0.03, vida=0.073, k=1.0, vr=0.0075, guc=0.65)
    kvd_('W', ova_(2.13, 1.73, 0.10, 0.07, 28, -35), 0.02, vida=0.055, k=1.0)
    kvd_('W', ('d', 0.62, 2.07, 0.11), 0.03, vida=0.086, k=1.0, vr=0.0075, guc=0.65)
    for x_, z_, r_ in ((2.36, 0.14, 0.065), (2.48, -0.06, 0.075), (2.28, -0.19, 0.065)):
        kvd_('W', ('d', z_, x_, r_), 0.03, vida=0.062, k=1.0)
    kap('W', ('d', 0.10, 2.55, 0.03), 0.0, k=1.0)
    kvd_('W', ova_(-2.48, 4.31, 0.06, 0.11, 28, 45), 0.03, vida=0.052, k=1.0)
    vid_('WW', [(-2.0, 4.475), (-3.15, 4.475)], 0.055, 0.0068, 0.55, cek=0.2)
    # Kaburgalar: kirişlere dik perçin sıraları (uçuş yönünde), belli belirsiz
    for x_ in (1.32, 1.78, 2.24, 3.05, 3.42, 3.80, 4.18):
        ar_ = max(0.70 - 1.06 * (x_ - 0.83), -9) if x_ < 2.6 else -1.1 - 1.06 * (x_ - 2.706) + 0.03
        c_('WW', [(le_(x_) - 0.14, x_), (ar_, x_)], k=0, per=0.034, offs=(0.0,), kir=0.4, cek=0.6)
        if x_ > 2.6:
            c_('WW', [(ar_ - 0.10, x_), (-1.64 - 0.884 * (x_ - 2.653) + 0.03, x_)], k=0, per=0.034, offs=(0.0,), kir=0.35, cek=0.5)
        else:
            c_('W', [(ar_, x_), (0.104 - 0.92 * (x_ - 0.8) + 0.04, x_)], k=0, per=0.034, offs=(0.0,), kir=0.35, cek=0.5)
            c_('WA', [(ar_ - 0.05, x_), (0.104 - 0.92 * (x_ - 0.8) + 0.04, x_)], k=0, per=0.034, offs=(0.0,), kir=0.35, cek=0.5)
    c_('WW', [(-1.1 - 1.06 * (x_ - 2.706) + 0.035, x_) for x_ in (2.71, 4.42)], k=0, per=0.034, offs=(-0.012, 0.0), kir=0.6, cek=0.4)
    c_('W', [(-1.1 - 1.06 * (x_ - 2.706) - 0.11, x_) for x_ in (2.74, 4.40)], k=0, per=0.034, offs=(-0.012, 0.012), kir=0.5, cek=0.5)
    c_('W', [(0.104 - 0.92 * (x_ - 0.8) + 0.13, x_) for x_ in (0.86, 2.6)], k=0, per=0.034, offs=(-0.012, 0.012), kir=0.5, cek=0.4)
    # Altta: ana takımın yuvası çevresi, muayene kapakları
    for z_, x_, rz_, rx_ in ((2.02, 1.10, 0.10, 0.08), (0.30, 2.42, 0.08, 0.08), (-0.10, 2.83, 0.08, 0.08), (-1.02, 3.35, 0.09, 0.07), (-1.75, 3.86, 0.09, 0.07)):
        kvd_('WA', ova_(z_, x_, rz_, rx_), 0.03, vida=0.055, k=1.0)

    # ---- Yatay kuyruk
    lt_ = lambda x_: -2.62 - 1.55 * (x_ - 0.793)
    c_('SS', [(lt_(x_) - 0.14, x_) for x_ in (0.72, 1.4, 2.2)], k=1.0, kir=1.0, per=0.034, offs=(-0.015, 0.015), cek=0.5)
    c_('SS', [(lt_(2.2), 2.2), (lt_(2.2) - 0.14, 2.2)], k=1.0, kir=1.0)
    c_('SS', [(lt_(2.28) - 0.02, 2.28), (-5.97, 2.28)], k=1.0, kir=1.0, per=0.034, offs=(-0.016,), cek=0.3)
    N9_KKR = zx_([(0.73, -4.01), (1.5, -4.87), (2.28, -5.74)])
    c_('SS', N9_KKR, k=1.0, kir=1.0, per=0.034, offs=(-0.015, 0.015), cek=0.6)
    kvd_('S', ('d', -3.30, 0.915, 0.07), 0.03, vida=0.073, k=1.0, vr=0.0075, guc=0.65)
    nok_('S', [(-3.45, 0.83), (-3.48, 0.85), (-3.51, 0.87), (-3.54, 0.89)], 0.007, 0.6)
    for t_ in (0.30, 0.55, 0.80):
        l_ = [(lt_(x_) - 0.14 + t_ * (float(np.interp(x_, [0.73, 1.5, 2.28], [-4.01, -4.87, -5.74])) - lt_(x_) + 0.14), x_) for x_ in (0.72, 1.5, 2.26)]
        c_('SS', l_, **dict(KPT, kir=0.3, cek=0.8))
    for x_ in (0.98, 1.24, 1.50, 1.76, 2.02):
        c_('SS', [(lt_(x_) - 0.15, x_), (-4.49 - 0.918 * (x_ - 0.675), x_)], **dict(KPT, kir=0.3, cek=0.8))

    # ---- Takım kapakları: kenar boyunca perçin, ortada bir iki sıra
    for yz_, z0_, z1_, y0_, y1_, dz_, dy_ in (('O', -0.12, 0.86, -1.25, -0.41, 0.16, 0.20), ('P', 0.75, 1.25, -0.83, -0.26, 0.14, 0.17), ('Q', 1.38, 1.90, -0.94, -0.20, 0.13, 0.18), ('N', 4.58, 5.72, -0.84, -0.53, 0.14, 0.13)):
        sira_(yz_, [float(q_) for q_ in np.arange(z0_ + 0.05, z1_, dz_)], y0_, y1_, 0.036, kir=0.6, cek=0.5)
        for q_ in np.arange(y0_ + 0.04, y1_, dy_):
            c_(yz_, [(z1_, float(q_)), (z0_, float(q_))], k=0, per=0.036, offs=(0.0,), kir=0.6, cek=0.5)

    # ---- İşleme
    ci4 = np.flatnonzero(cover)
    d4 = [a_.reshape(-1)[ci4] for a_ in (x, y, z, nx, ny, nz, PARCA)]
    m4 = bolgeler(*d4)
    Y4 = yuzler(*d4, m4)
    for yz_, pts_, k_ in CIZ:
        for ad_ in yuz_(yz_):
            Y4[ad_].cizgi(pts_, **k_)
    for yz_, sk_, _, k_ in KAP:
        for ad_ in yuz_(yz_):
            Y4[ad_].kapak(sk_, **k_)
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
    ds_ = m4['gov'] & (d4[2] < -2.857)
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
    pid2 = PARCA.reshape(TEX, k, TEX, k).max(axis=(1, 3))
    X, Y, Z, NX, NY, NZ2, PI2 = (a_.reshape(-1)[ci2] for a_ in (x2, y2, z2, nx2, ny2, nz2, pid2))
    A, YAN = np.abs(X), np.sign(X)
    M = bolgeler(X, Y, Z, NX, NY, NZ2, PI2)
    F = yuzler(X, Y, Z, NX, NY, NZ2, PI2, M)
    gov, ic_h, kama, sirt, dik, vent, kan, yat, cit, kapak, cam, topk, boru, kok, ufak = (M[a_] for a_ in ('gov', 'ic', 'kama', 'sirt', 'dik', 'vent', 'kan', 'yat', 'cit', 'kapak', 'cam', 'topk', 'boru', 'kok', 'ufak'))
    kapn, kapo, kapa, kapy = M['kapn'], M['kapo'], M['kapa'], M['kapy']
    ust = NY > 0
    dis = gov & ~ic_h & ~kama
    gvd = dis | sirt | kapak | vent | topk | boru | cam | kok | ufak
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
        i0 = a_.sec(z0 - r_, z0 + r_, abs(x0) - r_, abs(x0) + r_) if yuz[0] in 'WS' else a_.sec(z0 - r_, z0 + r_, x0 - r_, x0 + r_)
        j = i0[X[a_.i[i0]] * x0 > 0]
        sg_, zg_ = (1 if yuz[-1] in 'AB' else -1) * (X[a_.i[j]] - x0), a_.u[j] - z0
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

    # Millî işaretin yeri (armayı gölgelendirici çizer): kuyrukta ve kanadın iki yüzünde eşkenar dörtgen; içi temiz kalır
    ARMA = dik & (np.hypot(Z + 4.33, Y - 1.39) < 0.36) | kan & (np.hypot(A - 3.27, Z + 0.865) < 0.35) if N9_PT else dik & (np.abs(Z + 4.5) + np.abs(Y - 1.40) < 0.41) | kan & (np.abs(A - 3.28) + np.abs(Z + 0.86) < 0.40)

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek dikişlerde), çerçeve aralığınca belli belirsiz kolon farkı
    sn1 = n9_ara(Z, [(-4.5, 0.0), (-3.94, 0.0), (-2.857, 0.005), (-1.66, 0.005), (-1.65, 0.19), (3.14, 0.19), (3.16, -0.505), (5.7 + 0.65 * N9_DZ, -0.505), (5.75 + 0.6 * N9_DZ, 0.145 if N9_PT else -0.02), (6.1 + N9_DZ, 0.14 if N9_PT else -0.02)])
    sn2 = n9_ara(Z, [(-4.5, 0.42), (-3.94, 0.50), (-2.857, 0.56), (-1.66, 0.6375), (-0.2, 0.6375), (-0.19, 0.45), (1.16, 0.45), (1.17, 0.615), (3.13, 0.615), (3.14, 0.475), (4.66, 0.44), (5.1, 0.405 if N9_PT else 0.455), (5.71 + 0.65 * N9_DZ, 0.392 if N9_PT else 0.505), (5.75 + 0.65 * N9_DZ, 0.7 if N9_PT else 0.62), (6.1 + N9_DZ, 0.7 if N9_PT else 0.62)])
    iz_ = np.searchsorted([-3.94, -2.857, -1.27, -0.14, 1.18, 2.01, 3.145, 5.73], Z - (n9_dikis(Y) - 5.74 if N9_PT else 0))
    karin = NY < -0.72
    iy_ = (Y > sn1).astype(np.int64) + (Y > sn2) + 3 * karin
    yn_ = np.where(karin, 0, YAN).astype(np.int64)
    h_, hr_ = hash3(iz_ + 17, iy_ + 3, yn_ + 5).astype(np.float32), hash3(iz_ + 217, iy_ + 13, yn_ + 25).astype(np.float32)
    hk_ = hash3(np.floor(Z / 0.13).astype(np.int64) + 90, iy_ + 7, yn_ + 3).astype(np.float32)
    K = renk_(Z, [(6.1, 0xC8C5BE), (5.0, 0xC4C0B8), (3.1, 0xC0BCB3), (1.2, 0xBDB8AF), (-1.2, 0xBAB5AC), (-2.85, 0xB6B1A8), (-2.865, 0xAFAAA2), (-3.93, 0xA5A099), (-3.95, 0x98938C), (-4.45, 0x8A857F)])
    # Yatay kuyruğun üstünde kalan sırt temiz; koyulaşma yalnız altta
    us9 = np.clip((Y - 0.12) / 0.20, 0, 1) * np.clip((-2.857 - Z) / 0.01, 0, 1) * dis
    K = K * (1 - us9)[:, None] + renk_(Z, [(-2.86, 0xB1ACA3), (-3.93, 0xADA89F), (-3.95, 0xAAA59C), (-4.45, 0xA49F96)]) * us9[:, None]
    # Gövdeyi saran dikey haddeleme izlerinin gücü: burunda yumuşak, ortada ve arkada belirgin
    onb = n9_ara(Z, [(-4.45, 0.75), (-2.8, 0.8), (1.0, 0.7), (3.1, 0.62), (5.7, 0.5), (6.1, 0.35)]).astype(np.float32)
    # Haddeleme izi ve akıntı daha zayıf: b1'de burun ahşap damarı gibi duruyordu
    onk = onb * n9_ara(Z, [(-4.45, 0.62), (1.0, 0.55), (3.1, 0.46), (5.0, 0.32), (6.1, 0.28)]).astype(np.float32)
    K = K * (1 + 0.12 * (h_ - 0.5) + 0.12 * b1 + 0.09 * b2 + onk * (0.06 * (hk_ - 0.5) + 0.06 * cz + 0.24 * kol))[:, None]
    K = K * (1 + (0.035 * (hr_ - 0.45) + 0.04 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
    # Dikey izler sütun sütun koyulaşır: yağmur ve elle silme
    iz1 = np.clip((fbm(Z * 11.5 + 9 * YAN, Y * 0.7 + 2, Z * 0 + 14, 3).astype(np.float32) - 0.47) / 0.17, 0, 1) * np.clip(1.3 - np.abs(NY) * 1.2, 0, 1)
    iz1 = iz1 * np.clip((g_((0.9, 1.4, 0.8), 71) - 0.36) / 0.24, 0, 1) * dis
    boya(0.17 * onk * iz1, lin(0x85796A)[None])

    # ---- Topların yanındaki oval çelik levha: üstü mavimsi, altı kahverengi; namlunun çevresi isli
    celik = np.zeros(len(X), np.float32)
    for ad_ in ('YL', 'YR'):
        j, sd, _, _ = F[ad_].sekil(N9_OVAL)
        celik[F[ad_].i[j]] = orta(sd)
    kc_ = renk_(Y - 0.10 * (Z - 4.3), [(0.42, 0x97999C), (0.22, 0x8A8C8E), (0.04, 0x73726F), (-0.12, 0x625E58), (-0.32, 0x5B554D), (-0.5, 0x575047)])
    kol2 = (fbm(Z * 9.0 + 5, Y * 0.5 + 2, YAN * 4 + 6, 3).astype(np.float32) - 0.5)
    if N9_PT:
        # Kısa namlu levhanın içinde: ortası bastırılmış barut isi, üstü yine açık metal
        kc_ = renk_(Y, [(0.17, 0xA09E99), (0.08, 0x96928A), (0.0, 0x857F76), (-0.12, 0x7E7870), (-0.27, 0x8A8378)])
    boya(celik, kc_ * (1 + 0.20 * b1 + 0.16 * b2 + 0.10 * cz + 0.42 * kol2)[:, None])
    isn_ = celik * np.exp(-((Z - 4.62) / 0.42) ** 2 - ((Y + 0.10) / 0.13) ** 2) * np.clip(0.55 + 1.6 * (n_or - 0.35), 0, 1.2)
    if N9_PT:
        isn_ = np.maximum(celik, 0.35 * dis) * (0.95 * np.exp(-((Z - 4.42) / 0.20) ** 2 - ((Y + 0.055) / 0.115) ** 2) + 0.45 * np.exp(-((Z - 4.36) / 0.30) ** 2 - ((Y + 0.09) / 0.17) ** 2)) * np.clip(0.75 + 1.3 * (n_or - 0.4), 0, 1.25)
    boya(np.clip((0.80 if N9_PT else 0.50) * isn_, 0, 0.78 if N9_PT else 0.6), lin(0x2B2723)[None])
    boya(celik * (0.0 if N9_PT else 1.0) * 0.30 * np.exp(-((Z - 4.05) / 0.5) ** 2 - ((Y + 0.27) / 0.12) ** 2) * np.clip(0.4 + 1.6 * (n_bu - 0.35), 0, 1.2), lin(0x3A332B)[None])

    # ---- Motorların çevresi: ince çelik levhalar; altı ve lülelere doğru isli, koyu mavimsi gri benekler
    ark = np.clip((-2.857 - Z) / 0.012, 0, 1) * dis
    son_ = np.clip((-3.94 - Z) / 0.012, 0, 1) * dis
    ince = fbm(Z * 26, np.arctan2(Y, A) * 1.3 + 3 * YAN, Z * 0 + 2, 3).astype(np.float32) - 0.5
    K = K * (1 + ark * (0.13 * ince + 0.10 * kol2))[:, None]
    alt9 = np.clip((0.22 - Y) / 0.34, 0, 1)  # yatay kuyruğun altında kalan yer
    boya(ark * alt9 * np.clip(0.32 + 0.28 * (n_bu - 0.5) + 0.16 * son_, 0, 0.62), lin(0x575759)[None])
    for z0_, y0_, rz_, ry_, c_1, gu_ in ((-3.16, -0.20, 0.13, 0.12, 0x46474A, 0.42), (-3.42, -0.17, 0.14, 0.13, 0x424346, 0.46), (-3.70, -0.22, 0.15, 0.13, 0x3E3E41, 0.50), (-3.30, -0.42, 0.35, 0.10, 0x4B4946, 0.36), (-4.12, -0.10, 0.14, 0.20, 0x3F3C39, 0.46), (-4.25, 0.12, 0.10, 0.16, 0x4A443E, 0.38),
                                         (-4.10, -0.32, 0.22, 0.10, 0x36332F, 0.46), (-3.05, 0.10, 0.12, 0.10, 0x5C5A57, 0.26), (-2.62, -0.14, 0.24, 0.12, 0x66625C, 0.24), (-3.85, 0.36, 0.25, 0.09, 0x5A554D, 0.30)):
        lk_ = (dis * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * gu_ * 1.4 * np.clip(0.55 + 2.2 * (g_((4, 3, 5), z0_ * 7) - 0.38), 0, 1.3)).astype(np.float32)
        boya(lk_ * np.clip(0.6 + 1.1 * (fbm(Z * 24 + 3, Y * 1.2, YAN * 2 + 3, 2).astype(np.float32) - 0.35), 0.2, 1.2), lin(c_1) * (1 + 0.3 * (n_in - 0.5))[:, None])
    # Lülelerin kenarına son 12 santimde yoğunlaşan is
    boya(dis * np.clip((-4.20 - Z) / 0.22, 0, 1) ** 1.3 * np.clip(0.50 + 0.6 * (n_or - 0.4), 0, 0.75) * (1 - 0.8 * us9), lin(0x39352F) * (1 + 0.4 * b2)[:, None])
    # Lülelerin arasındaki kamalar gövdenin sacından: lüleye bakan yüzü ve iki lülenin arasındaki dar yer isli
    kx_, ky3 = A - 0.356, Y
    kr_ = np.maximum(np.hypot(kx_, ky3), 0.05)
    kb_ = np.clip((-(NX * np.sign(X) * kx_ + NY * ky3) / kr_ - 0.10) / 0.5, 0, 1)  # lüle eksenine bakma payı
    boya(kama * 1.0, lin(0xA9A49B) * (1 + 0.14 * b1 + 0.14 * b2 + 0.10 * (n_in - 0.5))[:, None])
    boya(kama * np.clip(0.80 * kb_ + 0.10 * (n_or - 0.4), 0, 0.85), lin(0x3A3836)[None])
    boya(kama * 0.62 * np.exp(-(Y / 0.12) ** 2), lin(0x45433F)[None])
    boya(kama * np.clip(0.10 + 0.9 * (n_or - 0.42) + 0.22 * (Y < 0), 0, 0.42), lin(0x5B574F)[None])
    boya(kama * 0.40 * np.exp(-np.abs(kr_ - 0.345) / 0.022), lin(0x35322E)[None])
    onic = ic_h & (Z > 0)
    boya((ic_h & (Z < 0)) * 0.96, lin(0x2A2724) * (1 + 0.5 * b2)[:, None])
    boya(onic * 1.0, renk_(Z, [(6.10 + N9_DZ, 0xC6C3BC), (6.00 + N9_DZ, 0xB4B1AB), (5.93 + N9_DZ, 0x86837E), (5.80 + N9_DZ, 0x4A4845), (5.5 + N9_DZ, 0x2B2927), (5.0 + N9_DZ, 0x1D1C1B)]) * (1 + 0.10 * b1 + 0.10 * b2)[:, None])
    # Ağzın ortasındaki bölme: yalnız yuvarlak ön kenarı açık metal, yanları hemen kararır
    bol_ = onic & (A < 0.06) & (np.abs(Y) < 0.40)
    if bol_.any():
        zo_ = float(np.percentile(Z[bol_], 99.7))
        boya(bol_ * 1.0, renk_(Z - zo_, [(0.0, 0xB6B2A9), (-0.022, 0xA39F97), (-0.045, 0x6A6762), (-0.10, 0x3A3836), (-0.35, 0x262422), (-1.0, 0x1B1A19)]) * (1 + 0.10 * b2)[:, None])
        print('BOLME on kenar z', round(zo_, 3), int(bol_.sum()))
    # Dudak: elle silinmiş, en parlak ve en temiz yer
    dud = dis * np.clip((Z - n9_dikis(Y)) / 0.01, 0, 1)
    boya(dud * (0.22 if N9_PT else 0.45), lin(0xCBC8C1) * (1 + 0.10 * b1 + 0.08 * b2)[:, None])

    # ---- Sırt borusu, kanat kökü, top kaportaları, borular, çerçeveler, takım kapakları
    s_h = hash3(np.searchsorted([-2.755, -1.945, -1.27], Z) + 5, 0 * yn_, 0 * yn_ + 2).astype(np.float32)
    kol3 = fbm(Z * 6.0 + 2, Y * 0.8, YAN * 3 + 4, 3).astype(np.float32) - 0.5
    met_ = lambda c_9, a_9=0.15, b_9=0.12, k_9=0.12: lin(c_9) * (1 + a_9 * b1 + b_9 * b2 + k_9 * kol3)[:, None]
    K = np.where(sirt[:, None], renk_(Z, [(-2.45, 0xBDB8AE), (-2.95, 0xB1ACA3), (-3.93, 0xADA89F), (-4.45, 0xA49F96)]) * (1 + 0.15 * b1 + 0.12 * b2 + 0.16 * kol3)[:, None] * (1 + 0.10 * (s_h - 0.5))[:, None], K)
    K = np.where(kok[:, None], met_(0xB9B4AB), K)
    K = np.where(topk[:, None], met_(0xA6A29A, 0.18, 0.16) * np.where(X < -0.2, np.where(Z > 4.1, np.where(A < 0.5, 0.80, 1), 1), 1)[:, None], K)
    boya(topk * (0.25 if N9_PT else 1.0) * np.where(A > 0.6, np.clip((Z - 3.72) / 0.34, 0, 1), np.clip((Z - 4.75) / 0.5, 0, 1)) * 0.55, lin(0x47423B) * (1 + 0.4 * b2)[:, None])
    K = np.where(boru[:, None], met_(0xB8B5AE), K)
    K = np.where(cam[:, None], met_(0xB9B5AC, 0.12, 0.10, 0.08), K)
    K = np.where(ufak[:, None], met_(0xBEBAB1), K)
    K = np.where(kapa[:, None], met_(0xBBB7AE, k_9=0.2), K)
    K = np.where(kapo[:, None], met_(0xABA9A4), K)
    K = np.where(kapy[:, None], met_(0x5F6871, 0.12, 0.10, 0.05), K)
    K = np.where(kapn[:, None], met_(0xB2AEA6), K)
    BOY = np.where(kapy, 0.85, BOY).astype(np.float32)
    vh_ = np.clip((-2.85 - Z) / 0.03, 0, 1)
    K = np.where(vent[:, None], met_(0xB3AEA5) * (1 - 0.32 * vh_)[:, None], K)

    # ---- Dikey kuyruk: baklava düzeninin gözleri belli belirsiz farklı; hücum kenarı şeridi açık, dümen bir ton koyu
    dum_ = PI2 == 4
    zsY = np.where(Y > 1.075, np.interp(Y, [1.075, 1.49, 1.80, 2.19], [-3.19, -3.81, -4.3, -4.9]), -3.19 + (1.075 - Y) * 1.494).astype(np.float32)
    zhY = -4.582 - 1.0349 * (Y - 0.853)
    ztY = -4.95 - 0.8748 * (Y - 0.471)
    fr_ = np.where(dum_, 1 + (Z - zhY) / np.minimum(ztY - zhY, -0.05), (Z - zsY) / np.minimum(zhY - zsY, -0.05))
    fa_ = np.searchsorted([0.0, 0.115, 0.245, 0.376, 0.50, 0.633, 0.777, 0.90, 1.0, 1.45, 1.75], fr_)
    fb_ = np.searchsorted(sorted(N9_KB), Z - (Y - 0.9) / 1.12)
    kpz = Z > -3.345  # öndeki kök levhası
    f_h = hash3(np.where(kpz, 40, fa_) + 3, np.where(kpz, 1, fb_) + 5, yn_ * 0 + 9).astype(np.float32)
    ucu = dik & ~dum_ & (Y > 2.19)
    ser_ = dik & ~dum_ & (Z > zsY) & ~kpz & ~ucu
    qb_ = Z - Y / 1.12
    dk1 = fbm(qb_ * 9 + 4 * YAN, Y * 0.8, Z * 0 + 6, 3).astype(np.float32) - 0.5  # öne yatık izler (B ailesi boyunca)
    dk2 = fbm(qb_ * 24 + 2 * YAN, Y * 1.3, Z * 0 + 7, 3).astype(np.float32) - 0.5
    fm = np.where(ser_[:, None], lin(0xC6C2B9), np.where(dum_[:, None], lin(0xB9B4A9), np.where(ucu[:, None], lin(0xC3BFB6), lin(0xBFBAAF))))
    fm = fm * (1 + 0.075 * (f_h - 0.5) * ~ser_ + 0.13 * b1 + 0.10 * b2 + (0.20 * dk1 + 0.10 * dk2) * np.where(ser_ | ucu, 0.4, 1))[:, None] * (1 + (0.05 * b2 + 0.04 * dk1)[:, None] * np.array([1, 0.1, -1.1], np.float32))
    K = np.where(dik[:, None], fm, K)
    # Perçin sıralarının çukurunda tutulan boz kir ve bulut bulut lekeler
    kd_ = np.clip((0.55 * g_((2.4, 2.0, 2.4), 117) + 0.45 * n_or - 0.44) / 0.16, 0, 1)
    boya(dik * kd_ * np.where(ser_ | ucu, 0.04, 0.11), lin(0x7A7161)[None])
    # Dümende menteşe kollarının ardında koyu sürüntüler
    for y0_, z0_, z1_, gu_ in ((1.975, -5.755, -6.22, 0.62), (1.295, -5.05, -5.62, 0.55), (2.06, -5.82, -6.15, 0.22), (1.62, -5.40, -5.75, 0.20), (1.00, -4.78, -5.10, 0.24)):
        ge_ = z0_ - Z
        boya(dum_ * gu_ * np.exp(-(np.abs(Y - y0_ + 0.03 * ge_) / (0.011 + 0.030 * np.clip(ge_, 0, 1))) ** 1.6) * np.clip(ge_ / 0.02, 0, 1) * np.clip(1 - ge_ / (z0_ - z1_), 0, 1) ** 1.2 * np.clip(0.6 + 1.1 * (n_or - 0.35), 0, 1.1), lin(0x36322C)[None])
    boya(dik * 0.34 * np.exp(-(np.abs(Z - zhY + 0.004) / 0.028) ** 1.4) * (Y > 0.77) * (Y < 2.16) * np.clip(0.25 + 1.5 * (n_or - 0.3), 0, 1), lin(0x5C5445)[None])
    flt = dum_ & (Y < 1.05) & (Z < ztY + 0.10)
    boya(flt * 0.5, lin(0xCAC6BC)[None])
    K = np.where(cit[:, None], met_(0xC9C5BB, 0.12, 0.09, 0.10), K)

    # ---- Kanat ve yatay kuyruk: üstten hafif mavimsi, altta ılık gri; hücum kenarı şeridi bir ton açık
    lez = 2.83 - 1.466 * (A - 1.32)
    arz = np.where(A < 2.653, 0.104 - 0.92 * (A - 0.8), -1.64 - 0.884 * (A - 2.653))
    w_xc = np.clip((lez - Z) / np.maximum(lez - arz, 0.1), 0, 1)
    ana_z = np.where(A < 2.64, np.interp(A, [0.87, 1.2, 1.58, 2.0, 2.36, 2.6], [1.15, 0.79, 0.38, -0.1, -0.5, -0.76]), np.interp(A, [2.65, 2.92, 3.2, 3.55, 4.0, 4.45], [0.2, -0.17, -0.55, -1.1, -1.78, -2.5]))
    w_s = kan & (Z > lez - 0.115)
    w_i = np.where(w_s, 1, np.where(PI2 == 2, 2, np.where(PI2 == 6, 3, np.where(Z > ana_z, 4, 5)))).astype(np.int64)
    w_h = hash3(w_i + 70, np.searchsorted([1.32, 1.95, 2.65, 3.33, 4.42], A) * (w_i > 3) + 3, yn_ * 0 + 2 * ust).astype(np.float32)
    w_iz = fbm(A * 12 + 3 * YAN, Y * 3, Z * 0.6 + 0.5 * A, 3).astype(np.float32) - 0.5
    kab_ = fbm(A * 2.6 + 0.4 * Z, Z * 5.0 + 5 * A, Z * 0 + 3, 3).astype(np.float32) - 0.5  # hücum kenarına koşut yumuşak kuşaklar
    kt_ = np.where(ust[:, None], lin(0xBCBEBF), lin(0xB4B2AE)) * np.where(w_s, 1.05, 1)[:, None]
    kt_ = kt_ * (1 + 0.08 * (w_h - 0.5) + 0.09 * b1 + 0.08 * b2 + 0.09 * w_iz + 0.07 * kab_)[:, None] * (1 + 0.04 * b2[:, None] * np.array([1, 0, -1], np.float32))
    K = np.where(kan[:, None], kt_, K)
    ltz = -2.62 - 1.55 * (A - 0.793)
    y_s = yat & (Z > ltz - 0.14)
    y_h = hash3(np.where(y_s, 9, (Z < np.interp(A, [0.73, 1.5, 2.28], [-4.01, -4.87, -5.74])).astype(np.int64)) + 30, np.searchsorted([0.98, 1.5, 2.02, 2.28], A) * ~y_s, yn_ * 0 + ust).astype(np.float32)
    ky2 = np.where(ust[:, None], lin(0xB7BABD), lin(0xAFAEAB)) * np.where(y_s, 1.04, 1)[:, None]
    ky2 = ky2 * (1 + 0.07 * (y_h - 0.5) + 0.085 * b1 + 0.08 * b2 + 0.08 * w_iz + 0.06 * kab_)[:, None]
    K = np.where(yat[:, None], ky2, K)
    # Kumanda yüzeylerinin aralığında kalan yüzler: gölgede ve kirli
    ARALIK = (PI2 == 2) & ((np.abs(NX) > 0.75) | (NZ2 > 0.45) & (Z > -1.1 - 1.06 * (A - 2.706) - 0.05)) | (PI2 == 11) & (A > 2.66) & (A < 4.45) & (NZ2 < -0.45) & (np.abs(NY) < 0.85) & (Z > arz + 0.12)
    ARALIK = ARALIK | (PI2 == 6) & (np.abs(NX) > 0.75) | dum_ & ((np.abs(NX) < 0.6) & (NZ2 > 0.3) & (Z > zhY - 0.06) | (np.abs(NY) > 0.8)) | (PI2 == 12) & (np.abs(NX) < 0.6) & (NZ2 < -0.4) & (np.abs(Z - zhY) < 0.06) & (Y > 0.75) & (Y < 2.17)
    boya(ARALIK * 0.9, lin(0x4C473F)[None])

    # Bütün çıplak metal bir ton koyu: fotoğrafla yan yana ölçüldü
    K = np.where((ic_h | (celik > 0.5) | kapy | ARALIK)[:, None], K, K * 0.915)

    # Kapakların kendi tonu: aynı sac değil, kimi açık kimi koyu
    for yz_, sk_, ton_, _ in KAP:
        for ad_ in yuz_(yz_) if ton_ else ():
            j, sd, _, _ = F[ad_].sekil(sk_)
            K[F[ad_].i[j]] *= (1 + 2.2 * ton_ * orta(sd))[:, None]
    # Muayene kapağı ve arkasındaki levha bir ton açık, birleşim bileziği koyu
    for sk_, t_9 in ((N9_KAPI, 0.045), (('k', -0.09, 1.16, 0.45, 0.66, 0.004), 0.05), (('k', -0.19, -0.09, 0.13, 0.75, 0.004), -0.06)):
        for ad_ in ('YL', 'YR'):
            j, sd, _, _ = F[ad_].sekil(sk_)
            K[F[ad_].i[j]] *= (1 + t_9 * orta(sd))[:, None]

    KOYU, MAVY = lin(0x2A2927), lin(0x4F5E74)

    def kalip(yuz, sk, renk, mix=0.95, asn=0.5):
        # Boyalı küçük etiket: şekil + solma + altındaki metalin aşınması
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk)
            i = a_.i[j]
            t_ = orta(sd) * mix * (1 - asn * asinm[i])
            bas_i(i, t_, renk * (1 + 0.14 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])
            BOY[i] = np.maximum(BOY[i], t_)

    # ---- Bakım yazıları (okunmayacak kadar küçük; görseldeki yerlerinde). Birlik, numara, pilot adı yok
    if N9_PT:
        # Üst dudaktaki yeşil radar kapağı: dudağın içine de döner; iki yanda düz alt kenar, gerisi eğik dikişte
        YSL = lin(0x5F7D47)
        ys_k = gov & ((dis & (Z > n9_dikis(Y) + 0.002)) | onic & (Z > 6.36)) & (Y > 0.137 + 0.03 * np.clip(6.44 - Z, 0, 0.5))
        boyali(ys_k * 1.0, YSL[None] * (1 + 0.16 * b2 + 0.10 * (n_or - 0.5) - 0.10 * np.clip((Y - 0.35) / 0.2, 0, 1) * n_bu)[:, None], 0.8)
        boya(ys_k * 0.30 * np.clip((n_bu - 0.42) / 0.2, 0, 1) * np.clip(0.4 + n_or, 0, 1), lin(0x4A5A38)[None])
        cerceve('YL', ('k', 6.215, 6.31, 0.20, 0.275, 0.026), 0.005, lin(0x33412A), 0.7)
        for r_ in range(2):
            satir('YL', 6.293, 6.232, 0.250 - 0.024 * r_, 0.010, lin(0x33412A), 11 + r_, 0.6)
        for r_, (z0_, z1_) in enumerate(((6.33, 6.255), (6.325, 6.165), (6.29, 6.17))):
            satir('YL', z0_, z1_, -0.302 - 0.02 * r_, 0.012, KOYU, 21 + r_, 0.8)
    else:
        cerceve('YL', ('k', 5.805, 5.915, 0.22, 0.30, 0.012), 0.005, KOYU, 0.75)
        for r_ in range(3):
            satir('YL', 5.900, 5.822, 0.283 - 0.0225 * r_, 0.012, KOYU, 11 + r_, 0.75)
        for r_, (z0_, z1_) in enumerate(((5.95, 5.83), (5.945, 5.82), (5.94, 5.84))):
            satir('YL', z0_, z1_, -0.17 - 0.02 * r_, 0.012, KOYU, 21 + r_, 0.75)
        serit('YL', [(5.945, -0.200), (5.82, -0.200)], 0.004, KOYU, 0.6)
        for r_ in range(3):
            satir('YR', 4.92, 4.74, 0.40 - 0.022 * r_, 0.012, MAVY, 31 + r_, 0.7)
    for r_ in range(2):
        satir('Y', 1.42, 1.24, 0.40 - 0.024 * r_, 0.013, KOYU, 41 + r_, 0.55)
        satir('Y', -0.75, -0.98, 0.36 - 0.024 * r_, 0.013, KOYU, 45 + r_, 0.5)
        satir('Y', -1.98, -2.13, 0.12 - 0.022 * r_, 0.012, KOYU, 49 + r_, 0.5)
    for r_ in range(2):  # sırtta solda iki kısa yazı çubuğu
        doldur('T', ('k', -1.91, -1.76, 0.352 + 0.022 * r_, 0.364 + 0.022 * r_, 0.002), KOYU, 0.45)
    # Yuvarlak pencere solda, sırt borusunun yanında: koyu cam
    kalip('HL', ('d', -1.775, 0.805, 0.036), lin(0x3A3C3D), 0.85, 0.1)
    kalip('HL', ova_(-3.06, 0.90, 0.115, 0.022, 24), lin(0x8F8B82), 0.35, 0.1)
    for z_ in (-2.99, -3.03, -3.085, -3.125):
        kalip('HL', ('d', z_, 0.90, 0.0125), lin(0x211F1C), 0.95, 0.0)
    # Yuvarlak kapakların ortasındaki koyu girintiler, yarıklar
    for z0_, z1_ in ((2.67, 2.86), (2.28, 2.47)):
        kalip('Y', ('k', z0_ + 0.012, z1_ - 0.012, 0.209, 0.241, 0.016), lin(0x9C978E), 0.5, 0.1)
    if not N9_PT:
        kalip('YR', ('k', 3.145, 3.435, -0.556, -0.524, 0.008), lin(0x2C2925), 0.9, 0.0)
    serit('Y', [(0.10, -0.47), (-0.28, -0.47)], 0.016, lin(0x2B2824), 0.85)
    for z0_, z1_ in ((0.35, 0.52), (0.10, 0.24)):
        kalip('Y', ('k', z0_ + 0.006, z1_ - 0.006, -0.473, -0.457, 0.006), lin(0x4A453E), 0.75, 0.0)
    kalip('V', ('k', -2.173, -2.137, -0.803, -0.717, 0.017), lin(0x3B3935), 0.85, 0.0)
    kalip('YL', ('k', 4.53, 4.60, -0.606, -0.594, 0.005) if N9_PT else ('k', 4.545, 4.675, -0.573, -0.557, 0.006), lin(0x57524A), 0.7, 0.0)
    # Sağ altta burun topunun oluğu: koyu çelik, önünde is
    if not N9_PT:
        kalip('YR', ('c', [(4.72, -0.462), (4.80, -0.425), (5.3, -0.405), (5.72, -0.385), (5.72, -0.462), (5.58, -0.443), (5.25, -0.418), (4.9, -0.428)]), lin(0x6F6A62), 0.7, 0.2)

    # ---- Boyada da koyu duran vidalar: tek tek, çizgi boyunca, kapakların çevresinde (kimi silinmiş, kimi kirli)
    def vida_bas(a_, j, q, r, guc):
        i = a_.i[j]
        bas_i(i, orta(q - r, 0.0034) * guc * np.clip(0.55 + 1.3 * (n_or[i] - 0.3), 0.25, 1.15) * (1 - 0.6 * ARMA[i]), VDK)
    VDK = lin(0x302D28)[None]
    for yz_, z_, v_, r_, g_9 in N9_NOK:
        for ad_ in yuz_(yz_):
            j, sd, _, _ = F[ad_].sekil(('d', z_, v_, r_))
            vida_bas(F[ad_], j, sd + r_, r_, g_9)
    for yz_, pts_, ad9_, r_, g_9, o_ in N9_VID:
        for ad_ in yuz_(yz_):
            for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                j, d, al, m = F[ad_].dogru(p0_, p1_, pay=0.03)
                q = np.hypot(np.mod(al, ad9_) - ad9_ / 2, np.where(m, d - o_, 9))
                vida_bas(F[ad_], j, q, r_, g_9)
    for yz_, sk_, vd_, ic_, r_, g_9 in N9_KVD:
        for ad_ in yuz_(yz_):
            j, sd, al, yb = F[ad_].sekil(sk_)
            p = 2 * yb / np.maximum(np.rint(2 * yb / vd_), 1)
            vida_bas(F[ad_], j, np.hypot(np.mod(al + yb, p) - p / 2, sd + ic_), r_, g_9)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; metalde çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
    boyl = np.clip(BOY, 0, 1)
    koyu_b = np.clip(boyl * (K.sum(-1) < 0.35), 0, 1)
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, 0.15 + 0.75 * onb, np.where(dik, 0.54, np.where(cit, 0.5, np.where(kanU, 0.72, np.where(yat, 0.66, 0.6))))).astype(np.float32)
    boya(np.clip(cek * np.where(dik, 0.085, np.where(gvd, 0.13 * onb, np.where(yat, 0.08, 0.07))) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b), KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.10 + 0.26 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.7)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.12 + 0.19 * lek) * (1 - koyu_b) * kir_g, KAH * 1.5)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.36 * ky_ + 0.08) * (0.72 + 0.55 * n_or), 0, 0.6) * np.where(koyu_b > 0.5, 0.5, 1), KAH * np.where(gvd, 0.9, 1.15)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    boya(nk_ * np.clip(np.where(gvd, 0.55 * (0.25 + 0.75 * onb), np.where(dik, 0.31, np.where(kanU | yat, 0.34, 0.24))) * (0.55 + 0.8 * n_or), 0, 0.9) * np.clip(1 - koyu_b, 0, 1) * (1 - 0.6 * ARMA), KAH * 0.95)
    # Levha kenarı sürtünmeden parlar
    K *= (1 + 0.06 * np.clip(ken, 0, 1) * (1 - boyl) * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, kapakların altından incelen izler, karında yağ
    sm_ = np.zeros(len(X), np.float32)
    for z0_, gu_ in ((5.96 if N9_PT else 5.735, 0.7), (4.68, 0.4), (3.86, 0.4), (3.15, 1.0), (2.75, 0.4), (2.01, 1.0), (1.18, 0.9), (0.66, 0.35), (-0.14, 1.0), (-0.70, 0.5), (-1.27, 0.7), (-1.945, 0.7), (-2.29, 0.5), (-2.857, 1.0), (-3.39, 0.6), (-3.94, 1.0)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
    sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    sm_ = sm_ * (0.12 + 0.70 * onb)
    boya(0.36 * sm_ * (dis | sirt | vent) * (1 - 0.6 * boyl), lin(0x5C5245)[None])
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = onk * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * (dis | sirt) * np.clip(1 - np.abs(NY) * 0.6, 0, 1) * (1 - 0.7 * boyl)
    K = K * (1 - (0.11 * dus)[:, None] * np.array([0.90, 1.0, 1.14], np.float32))
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.44, 3.2, 5.68, 0.34), (0.61, 2.05, 3.10, 0.46), (0.45, -0.05, 1.14, 0.30), (0.17, 1.52, 1.98, 0.10), (0.64, -1.7, -0.2, 0.40), (0.005, -2.84, -1.68, 0.34), (0.35, -2.85, -2.25, 0.20), (0.0, -4.35, -2.9, 0.34), (-0.505, 3.2, 5.6, 0.16), (-0.57, 2.0, 3.05, 0.16)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(0.32 * (0.1 + 0.9 * onb) * sz_ * ak_ * dis * (np.abs(NX) > 0.25) * (1 - 0.7 * boyl), lin(0x5F5545)[None])
    # Kapaklardan aşağı sızan ince yağ izleri (yandan): başı, yönü, boyu
    for ad_, z0_, y0_, bo_, w_, gu_ in (('YL', -1.415, 0.465, 0.34, 0.016, 0.50), ('Y', -0.55, 0.50, 0.26, 0.018, 0.36), ('Y', 2.91, 0.27, 0.13, 0.012, 0.32), ('Y', 2.445, 0.505, 0.25, 0.012, 0.30), ('Y', 1.695, 0.51, 0.06, 0.011, 0.3), ('Y', 0.52, 0.585, 0.12, 0.014, 0.3),
                                        ('YR', 4.72, 0.44, 0.24, 0.014, 0.34), ('Y', -2.16, 0.60, 0.30, 0.016, 0.34), ('Y', -2.45, 0.24, 0.24, 0.018, 0.34), ('Y', 1.16, 0.44, 0.24, 0.014, 0.38), ('Y', -0.10, 0.44, 0.26, 0.014, 0.42)):
        for a9_ in yuz_(ad_):
            a_ = F[a9_]
            j = a_.sec(z0_ - 0.12, z0_ + 0.12, y0_ - bo_, y0_ + 0.01)
            i = a_.i[j]
            g9_ = (y0_ - a_.v[j]) / bo_
            egr = 0.012 * np.sin(9 * g9_ + z0_ * 5)
            bas_i(i, np.clip(gu_ * np.exp(-(np.abs(a_.u[j] - z0_ - egr + 0.02 * g9_) / (w_ * (1 - 0.4 * g9_))) ** 1.5) * np.clip(1 - g9_, 0, 1) ** 0.8 * np.clip(0.45 + 1.4 * (n_in[i] - 0.3), 0, 1.1), 0, 0.7), lin(0x40382D)[None])
    # Sırtta kapakların ardında kahverengi sızıntı, çerçeve hizalarında enine koyu bantlar, borunun dibinde kir
    for z0_, x0_, bo_, w_, gu_ in ((-0.35, 0.31, 0.30, 0.040, 0.42), (-0.35, -0.31, 0.32, 0.040, 0.42), (-2.33, 0.345, 0.26, 0.040, 0.42), (-2.33, -0.33, 0.24, 0.040, 0.42), (-0.90, 0.19, 0.28, 0.05, 0.30), (-0.90, -0.19, 0.28, 0.05, 0.30), (-2.60, 0.35, 0.16, 0.04, 0.26), (-3.02, 0.335, 0.20, 0.045, 0.30), (-3.02, -0.335, 0.20, 0.045, 0.30),
                                   (-3.56, 0.228, 0.24, 0.045, 0.34), (-3.56, -0.228, 0.24, 0.045, 0.34), (1.30, 0.26, 0.28, 0.05, 0.24), (-1.52, 0.29, 0.26, 0.05, 0.28), (-1.52, -0.29, 0.26, 0.05, 0.28), (-4.08, 0.35, 0.3, 0.09, 0.34), (-4.08, -0.35, 0.3, 0.09, 0.34)):
        ge = z0_ - Z
        boya(np.clip(gu_ * dis * (NY > 0.2) * np.clip(ge / 0.03, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.exp(-(np.abs(X - x0_) / w_) ** 2) * np.clip(0.35 + 1.5 * (fbm(X * 34, Z * 1.6, Z * 0 + 5, 3).astype(np.float32) - 0.32), 0, 1.2), 0, 0.6), lin(0x4F4334)[None])
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((1.17, 0.05, 0.6), (0.66, 0.04, 0.35), (0.2, 0.04, 0.35), (-0.14, 0.05, 0.8), (-0.70, 0.04, 0.5), (-1.27, 0.05, 0.6), (-1.7, 0.04, 0.4), (-1.945, 0.05, 0.6), (-2.29, 0.04, 0.5), (-2.857, 0.06, 0.9), (-3.26, 0.04, 0.5), (-3.65, 0.04, 0.6), (-3.94, 0.06, 0.9), (-4.25, 0.05, 0.7)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * (0.15 + 0.65 * onb) * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1))
    K = K * (1 - (0.28 * bant)[:, None] * np.array([0.90, 1.0, 1.12], np.float32))
    etk = dis * (NY > 0.4) * np.clip((2.2 - Z) / 0.2, 0, 1) * np.exp(-((A - n9_ara(Z, N9_BORU) - 0.012) / 0.030) ** 2)
    boya(np.clip(0.44 * etk * (0.25 + 1.1 * n_or), 0, 0.5), lin(0x5A4F3F)[None])
    # Karın: silme bulutları, yağ ve hidrolik izleri, hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = (dis | vent) * np.clip((-0.36 - Y) / 0.26, 0, 1)
    boya(altm * (0.10 + 0.28 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyl), lin(0x5E5850)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((4.55, 0.20, 1.5, 0.40), (1.35, 0.5, 1.6, 0.42), (-0.2, 0.34, 1.6, 0.40), (-2.3, 0.45, 1.8, 0.48)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3E352B)[None])
    # Sağda burun topunun ağzında is (PT'de top yok)
    n9_bt = 0.0 if N9_PT else 1.0
    q = np.exp(-((Z - 5.55) / 0.22) ** 2 - ((Y + 0.36) / 0.055) ** 2) * dis * (X < 0)
    boya(n9_bt * np.clip(q * 0.75 * (0.5 + 1.1 * (n_or - 0.3)), 0, 0.7), lin(0x37322B)[None])
    ge = 5.85 - Z
    q = np.clip(1.2 - np.abs(Y + 0.46 + 0.04 * np.clip(ge, 0, 3)) / (0.08 + 0.05 * np.clip(ge, 0, 1.6)), 0, 1) * np.clip((ge + 0.1) / 0.2, 0, 1) * np.clip(1 - ge / 2.2, 0, 1) * dis * (X < 0) * (np.abs(NX) > 0.15)
    boya(n9_bt * np.clip(q * 0.42 * (0.5 + 1.1 * (fbm(Y * 24 + 3, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32) - 0.3)), 0, 0.5), lin(0x3A342C)[None])
    # Kanadın ve yatay kuyruğun üstü: uçuş yönünde ince izler, kirişlerin ve menteşenin ardında sızıntı, kökte basılan yer
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.07 * iz3 * (kan | yat))[:, None] * np.array([0.9, 1.0, 1.15], np.float32))
    dml = np.clip((fbm(A * 27 + 5 * YAN, Z * 0.6 + 2, Z * 0 + 23, 3).astype(np.float32) - 0.48) / 0.14, 0, 1)
    tz_ = np.interp(A, [0.73, 1.5, 2.28], [-4.01, -4.87, -5.74])
    for m_, q_, bo_, gu_ in ((kanU, lez - 0.115 - Z, 0.16, 0.20), (kanU, ana_z - Z, 0.26, 0.30), (kanU & (A > 2.7), -1.1 - 1.06 * (A - 2.706) - Z, 0.24, 0.34), (kanU & (A < 2.6), 0.68 - 1.135 * (A - 0.83) - Z, 0.22, 0.26), (yat & ust, ltz - 0.14 - Z, 0.24, 0.40), (yat & ust, tz_ - Z, 0.26, 0.30)):
        boya(np.clip(m_ * gu_ * np.clip(q_ / 0.012, 0, 1) * np.clip(1 - q_ / bo_, 0, 1) * dml, 0, 0.6), lin(0x5B5244)[None])
        boya(np.clip(m_ * gu_ * 0.9 * np.exp(-(np.abs(q_ - 0.004) / 0.022) ** 1.3) * (0.25 + 1.2 * np.clip((0.6 * n_or + 0.4 * n_in - 0.3) / 0.35, 0, 1)), 0, 0.5), lin(0x665C4D)[None])
    for x0_, z0_, w_, bo_, gu_ in ((0.90, 1.97, 0.06, 0.5, 0.34), (1.00, 2.28, 0.16, 0.45, 0.30), (2.07, 0.52, 0.09, 0.45, 0.34), (2.36, 0.08, 0.05, 0.35, 0.3), (2.48, -0.13, 0.06, 0.35, 0.3), (2.28, -0.25, 0.05, 0.3, 0.3), (1.42, 1.25, 0.12, 0.55, 0.34), (4.31, -2.55, 0.10, 0.3, 0.26)):
        ge = z0_ - Z
        boya(np.clip(kanU * gu_ * np.clip(ge / 0.04, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.exp(-((A - x0_) / w_) ** 2) * np.clip(0.3 + 1.3 * dml, 0, 1.2), 0, 0.6), lin(0x564C3D)[None])
    boya(np.clip((kanU & (Z < 1.45) & (Z > -1.75)) * 0.30 * np.exp(-((A - 2.65) / 0.045) ** 2) * (0.4 + 1.0 * n_or), 0, 0.5), lin(0x4F483D)[None])  # çitin dibi
    boya(kanU * 0.18 * (A < 1.30) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1), lin(0x7E786C)[None])
    boya((kanA | yat & ~ust) * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.16, lin(0x6E675B)[None])
    # Dikey kuyruk: öne yatık ince kir izleri, dibinde boz leke
    kd2 = dik * np.clip((dk1 + 0.06) / 0.2, 0, 1)
    K = K * (1 - (0.09 * kd2 * np.where(ser_, 0.3, 1))[:, None] * np.array([0.85, 0.98, 1.20], np.float32))
    boya(dik * 0.26 * np.clip((0.86 - Y) / 0.22, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1), lin(0x6A6050)[None])
    boya(cit * 0.24 * np.clip((-0.02 - 0.10 - Y) / 0.10, 0, 1) * np.clip((n_or - 0.3) / 0.3, 0, 1), lin(0x6A6050)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.12 * cx_)[:, None]

    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar): yıpranmış satine alüminyum yarı metal yansıtır
    PAY1 = np.clip(BOY, 0, 1)
    gm_ = 0.578 + 0.05 * np.clip(b1, -1, 1) + 0.03 * ark + 0.05 * son_
    PAY1 = np.maximum(PAY1, np.where(dik, np.where(ser_ | ucu, 0.58, 0.605), np.where(kan | yat, 0.60, np.where(cit, 0.60, gm_))) + 0.03 * b2)
    PAY1 = np.maximum(PAY1, np.where(celik > 0.5, 0.56 + 0.05 * b2, 0))
    PAY1 = np.maximum(PAY1, np.clip(0.55 * sm_ * gvd + 0.5 * bant + 0.4 * altm * yg_ + 0.35 * iz1, 0, 0.55))
    PAY1 = np.where(ic_h | ARALIK, 0.70, np.where(kama, 0.62, PAY1))
    KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.35 * iz1 + 0.5 * np.clip(halo * 2.2, 0, 1) * lek + 0.35 * son_ + 0.4 * iz3 * (kan | yat), 0, 1)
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
    # ---- Parlaklık: yumuşak satine metal. Levhadan levhaya ve bulut bulut değişir; dudak en parlak, isli arka ve kirli yer mat
    g1 = 0.60 + 0.12 * (hr_ - 0.5) + 0.17 * b1 + 0.11 * b2 + onk * (0.05 * (hk_ - 0.5) + 0.09 * cz)
    g1 = np.where(ark > 0.5, 0.56 + 0.12 * (hr_ - 0.5) + 0.16 * b1 + 0.12 * b2 + 0.16 * ince, g1)
    g1 = g1 - 0.16 * son_ + 0.06 * dud
    g1 = np.where(celik > 0.5, 0.50 + 0.14 * b1 + 0.12 * b2 + 0.10 * kol2, g1)
    g1 = np.where(dik, 0.52 + 0.15 * b1 + 0.11 * b2 + 0.06 * dk1, g1)
    g1 = np.where(kan | yat, 0.52 + 0.16 * b1 + 0.11 * b2 + 0.10 * w_iz, g1)
    g1 = np.where(cit | kapak | vent, 0.50 + 0.14 * b1 + 0.10 * b2, g1)
    g1 = g1 * (1 - 0.40 * KIR1)
    b0_ = np.clip(BOY, 0, 1)
    g1 = g1 * (1 - b0_) + (0.38 + 0.12 * b1 + 0.10 * (n_or - 0.5)) * (1 - 0.3 * KIR1) * b0_
    g1 = np.where(ic_h & (Z < 0) | ARALIK, 0.12, np.where(kama, 0.40 + 0.12 * b2 - 0.22 * kb_, g1))
    g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
    N9_PARLAK, N9_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
    print('PARLAKLIK ortanca gövde', round(float(np.median(g1[dis])), 3), 'kanat', round(float(np.median(g1[kan])), 3), 'hepsi', round(float(np.median(g1)), 3), 'boya payı', round(float(np.median(PAY1)), 3))
    for ad_, m_ in (('gövde ön', dis & (Z > 3.2)), ('gövde orta', dis & (Z < 3) & (Z > -2.8)), ('gövde arka', ark > 0.5), ('çelik', celik > 0.9), ('kanat üst', kanU), ('kanat alt', kanA), ('kuyruk', dik & ~dum_), ('dümen', dum_), ('yatay', yat & ust), ('çit', cit), ('boru', sirt)):
        if not m_.any():
            continue  # 4K karosunda o bölge hiç olmayabilir
        q_ = np.clip(np.median(K[m_], 0), 0, 1)
        print('RENK', ad_, [int(round(255 * (1.055 * c_9 ** (1 / 2.4) - 0.055 if c_9 > 0.0031308 else 12.92 * c_9))) for c_9 in q_.tolist()], int(m_.sum()))

    # Gölge adımının maskeleri burada hazırlanır: o adımda doku.py'nin kendi X/Y/Z haritaları aynı adlardadır
    def har_(a_):
        t_ = np.zeros((TEX * TEX,), np.float32)
        t_[ci2] = a_
        return t_.reshape(TEX, TEX)
    ara9 = lambda q, a_, b_: np.clip((q - a_) / 0.12, 0, 1) * np.clip((b_ - q) / 0.12, 0, 1)
    N9_KP = har_(np.maximum(np.maximum(dis * np.clip((-0.40 - Y) / 0.08, 0, 1) * (A < 0.50) * ara9(Z, 4.30, 6.0), dis * np.clip((-0.05 - Y) / 0.12, 0, 1) * ara9(Z, 1.0, 2.35)),
                            np.maximum(kanA * np.maximum(ara9(A, 1.55, 2.75) * ara9(Z, -0.5, 1.65), ara9(A, 0.6, 1.4) * ara9(Z, 1.0, 2.4)), kapak * 1.0)))
    N9_ARA2 = har_(ARALIK)

if ADIM == 'parlaklik':
    spec, PAINT2 = N9_PARLAK, N9_BOYA

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    # Takım kapakları açık pişer: yuvaların çevresinde ve kapaklarda gölge tutulmaz
    a_ = np.maximum(a_, 0.94 * N9_KP)
    a_ = np.maximum(a_, 0.36 * N9_ARA2)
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
