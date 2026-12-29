# G.91 R/3'ün (Batı Almanya, 1961) kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge,
# dikis, son, parlaklik, golge); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda ve dikey kuyrukta y,
# sırtta ve karında x, kanatta ve yatay kuyrukta |x|. z burun, +x sol kanat. Ortak adımlar F-104G'nin tarifinden (ozel_f104g.py); kamuflajın
# sınırları, dikiş, kapak ve yazı yerleri kullanıcının beş görselinden, modelin üstüne geri yansıtılıp metreyle ölçüldü.
# Boya: üstte keskin kenarlı zeytin yeşili ve gri, altta açık gri, burnun üstünde koyu parlama önleyici, kuyruk ağzında ısıdan renk almış
# çelik gömlek. Bakım uyarıları Almanca ve İngilizce; birlik, numara, pilot adı yok.
G9_KES = [  # gövde kesitleri [z, yarı en, üst, alt, en geniş yer, dolgunluk üst, alt] (models.ts GIN_NOSE, GIN_HULL ve ağız kaportası)
    (5.25, 0.001, 0.119, 0.117, 0.118, 2, 2), (5.243, 0.053, 0.165, 0.075, 0.12, 2, 2), (5.22, 0.083, 0.195, 0.057, 0.125, 2, 2), (5.19, 0.102, 0.215, 0.022, 0.118, 2, 2), (5.15, 0.122, 0.228, -0.006, 0.112, 2, 2),
    (5.1, 0.14, 0.241, -0.025, 0.11, 2, 2), (5.02, 0.162, 0.262, -0.042, 0.11, 2, 2), (4.93, 0.185, 0.29, -0.066, 0.112, 2, 2), (4.83, 0.21, 0.317, -0.092, 0.113, 2, 2), (4.74, 0.235, 0.344, -0.115, 0.115, 2, 2),
    (4.63, 0.262, 0.373, -0.138, 0.115, 2, 2), (4.54, 0.287, 0.397, -0.157, 0.115, 2, 2), (4.45, 0.31, 0.42, -0.172, 0.115, 2, 2), (4.30, 0.348, 0.455, -0.19, 0.11, 2, 2), (4.285, 0.37, 0.458, -0.512, -0.2, 2.2, 2.6),
    (4.2, 0.405, 0.478, -0.549, -0.2, 2.2, 2.6), (4.1, 0.436, 0.505, -0.566, -0.22, 2.3, 2.7), (4.0, 0.463, 0.525, -0.577, -0.24, 2.5, 2.75), (3.86, 0.487, 0.557, -0.592, -0.238, 2.58, 2.85),
    (3.6, 0.512, 0.612, -0.611, -0.235, 2.55, 2.95), (3.3, 0.542, 0.647, -0.637, -0.23, 2.7, 3.0), (3.0, 0.572, 0.672, -0.658, -0.23, 2.92, 3.05), (2.7, 0.597, 0.685, -0.677, -0.23, 3.05, 3.1),
    (2.3, 0.624, 0.69, -0.698, -0.228, 3.08, 3.15), (1.9, 0.652, 0.69, -0.713, -0.222, 3.0, 3.15), (1.4, 0.683, 0.686, -0.7235, -0.21, 2.8, 3.2), (0.9, 0.69, 0.684, -0.7225, -0.195, 2.65, 3.25),
    (0.2, 0.672, 0.684, -0.7065, -0.17, 2.55, 3.5), (-0.6, 0.654, 0.675, -0.684, -0.13, 2.55, 3.85), (-1.21, 0.645, 0.667, -0.66, -0.09, 2.5, 3.9), (-1.58, 0.622, 0.655, -0.642, -0.06, 2.5, 3.5),
    (-1.8, 0.608, 0.643, -0.63, -0.05, 2.4, 3.3), (-2.2, 0.58, 0.615, -0.604, -0.035, 2.25, 3.1), (-2.6, 0.538, 0.567, -0.57, -0.032, 2.3, 2.95), (-3.07, 0.474, 0.5, -0.517, -0.032, 2.45, 2.85),
    (-3.4, 0.43, 0.455, -0.485, -0.032, 2.5, 2.75), (-3.85, 0.38, 0.385, -0.434, -0.032, 2.55, 2.55), (-4.15, 0.335, 0.335, -0.39, -0.032, 2.5, 2.35), (-4.36, 0.304, 0.322, -0.36, -0.032, 2.0, 2.15),
    (-4.5, 0.287, 0.336, -0.332, -0.032, 1.55, 2.05), (-4.8, 0.287, 0.336, -0.332, -0.032, 1.55, 2.05)]
G9_CY = [(5.26, 0.118), (4.45, 0.115), (4.31, 0.11), (4.285, -0.03), (3.5, -0.01), (1.5, -0.018), (-0.6, -0.005), (-1.8, 0.006), (-3.1, -0.008), (-4.8, 0.0)]


def g9_kes(q, i):
    # Kesit tablosunun i. sütunu
    return np.interp(q, [r[0] for r in G9_KES[::-1]], [r[i] for r in G9_KES[::-1]])


def g9_dol(A, Y, Z):
    # Kesitin içindeki yer: yüzeyde 1, içeride küçük (hava kanalının duvarları ~0,55)
    w, t, b, m, p, q = (g9_kes(Z, i) for i in range(1, 7))
    u = Y > m
    e = np.where(u, p, q)
    return (A / w) ** e + (np.abs(Y - m) / np.maximum(np.where(u, t - m, m - b), 1e-4)) ** e


def g9_sirt(A, Z):
    # Gövdenin üst yüzünün yüksekliği (sırt yüzgeci ve kokpit çevresi hariç)
    w, t, m, p = g9_kes(Z, 1), g9_kes(Z, 2), g9_kes(Z, 4), g9_kes(Z, 5)
    return m + (t - m) * np.clip(1 - np.clip(A / w, 0, 1) ** p, 0, 1) ** (1 / p)


def g9_ara(q, pts):
    # Kırık çizgi: q'ya göre ikinci değer (sıra fark etmez)
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def g9_cy(q):
    # Gövde kesitinin ortası (y)
    return g9_ara(q, G9_CY)


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu altı parçaya bölünüp silindir gibi açılır,
    # görünmeyen yüzler küçülür, gövde ve dikey kuyruk en ince pikseli alır. Sağdaki yatay dümen, fren ve takım kapakları soldakinin
    # dokusunu paylaşır (üstlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')

    def g9_yuz(me):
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

    def g9_parcalar(tri, nv):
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

    G9Y = {o.name: g9_yuz(o.data) for o in objs}
    hepsi = np.concatenate([G9Y[o.name][0] for o in objs if not o.name.startswith(('j:kapak', 'j:takim'))]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def g9_acik(P, nn):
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
        P, c, nn, A, tri = G9Y[o.name]
        axc = np.abs(c[:, 0])
        acik = g9_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = g9_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            kab = pk_ == idler[np.argmax(alan)]
            tur_ = np.zeros(len(A), np.int64)  # öbeğin ne olduğu: 1 kanat, 2 yatay kuyruk, 3 dikey kuyruk, 4 sırt yüzgeci ve kuyruk kirişi, 5 askı ve karın yüzgeci, 6 kokpitin çevresi
            for i in idler:
                f_ = pk_ == i
                x1_, y0_, y1_, z0_, z1_ = axc[f_].max(), c[f_, 1].min(), c[f_, 1].max(), c[f_, 2].min(), c[f_, 2].max()
                tur_[f_] = 1 if x1_ > 4 else 2 if x1_ > 1.6 and z1_ < -2.9 else 3 if y1_ > 2.2 else 4 if z1_ < -1.3 and y1_ > 0.9 and x1_ < 0.5 else 5 if y1_ < -0.29 and np.ptp(axc[f_]) < 0.1 else 6 if z0_ > 0.5 and y0_ > 0.45 else 0
            tur_[kab] = 9
            # Kabuğun dış yüzü (hava kanalı ve dudağın kıvrımı hariç): z 1,60 ve −1,55'teki halkalardan ve ortadan (sırt ve karın) bölünür
            cy_ = g9_cy(c[:, 2])
            d_ = (nn[:, 0] * c[:, 0] + nn[:, 1] * (c[:, 1] - cy_)) / np.maximum(np.hypot(c[:, 0], c[:, 1] - cy_), 1e-6)
            gv = kab & ((d_ > 0.15) & (g9_dol(axc, c[:, 1], np.minimum(c[:, 2], 4.284)) > 0.68) & (c[:, 2] < 4.285) | (c[:, 2] >= 4.285) & (d_ > -0.3))
            kv_ = (tur_ == 4) & (nn[:, 2] > -0.75)
            sol_ = c[:, 0] > 0
            bol = np.where(c[:, 2] > 1.6, 0, np.where(c[:, 2] < -1.55, 2, 1))
            harita = np.where(gv, 1 + 1 * ~sol_ + 10 * bol, np.where(kv_, 41 + 1 * ~sol_, 0))
            ac_ = harita > 0
            kenar = {}
            for f, (a, b, d) in enumerate(tri.tolist()):
                if ac_[f]:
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
            me.polygons.foreach_set('select', ac_)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, correct_aspect=True, margin=0.0)
            bpy.ops.object.mode_set(mode='OBJECT')
            me.edges.foreach_set('use_seam', np.zeros(len(me.edges), bool))
            sinif = np.where(ac_, harita, np.where(tur_ == 1, 60 + (nn[:, 1] > 0), np.where(tur_ == 2, 64 + (nn[:, 1] > 0), np.where(tur_ == 3, 68 + (nn[:, 0] > 0), 70 + tur_))))
            # Gövdeyle birleşen dar köşelerdeki yüzler (kanat dibi, kirişin altı) kısmen görünür, gizli sayılmaz
            acik = np.where(ac_ & (acik > 0.012), np.maximum(acik, 0.2), acik)
            ag = np.choose(tur_, [0.9, 1.0, 0.9, 1.05, 1.05, 0.8, 0.95, 0.9, 0.9, 0.9])
            ag = np.where(gv, np.where(bol == 0, 1.10, 1.02), ag)
            ag = np.where((tur_ == 1) & (nn[:, 1] <= 0), 0.78, np.where((tur_ == 2) & (nn[:, 1] <= 0), 0.72, ag))
        elif o.name.startswith('j:elevator'):
            ag = np.where(nn[:, 1] > 0, 0.9, 0.72)
            sinif = (nn[:, 1] > 0) * 1
        elif o.name.startswith(('j:flap', 'j:aileron')):
            ag = np.where(nn[:, 1] > 0, 1.0, 0.78)
            sinif = (nn[:, 1] > 0) * 1
        else:
            ag = np.full(len(A), 1.05 if o.name == 'j:rudder' else 0.85)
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

    def g9_paketle(adalar, G=1024, pay=1.0, tur=4):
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
    G9_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name in ('j:elevatorR', 'j:airbrakeR', 'j:takimR', 'j:kapak6R')}
    G9U, G9A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        G9U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in G9_CIFT:
            G9A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(G9A))
    for (ad_, ada), q in zip(G9A, g9_paketle([G9U[a_][i_].astype(np.float64) for a_, i_ in G9A])):
        G9U[ad_][ada] = q
    for sag_, l_ in G9_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = G9Y[l_][0], G9Y[sag_][0] * [-1, 1, 1], G9U[l_], G9U[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', G9U[o.name].reshape(-1))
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
    g9_le = lambda a: np.interp(a, WR[:, 0], WR[:, 2])  # kanadın hücum kenarı (z) ve veteri
    g9_ve = lambda a: np.interp(a, WR[:, 0], WR[:, 3])
    g9_kz = lambda a, t: float(g9_le(a) - t * g9_ve(a))  # veter oranından z
    g9_tz = lambda a, t: float(np.interp(a, TR[:, 0], TR[:, 2]) - t * np.interp(a, TR[:, 0], TR[:, 3]))
    G9_FKG = [(-2.94, 0.965), (-3.19, 0.922), (-4.15, 0.77), (-5.1, 0.64)]  # dikey kuyruğun gövdeyle birleştiği çizgi (z, y)

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği). Kanat, kuyruklar, askılar, sınır tabakası çitleri ve kokpitin çevresi gövdeden konumla ayrılır."""
        A = np.abs(X)
        s1, s5 = P_ == 1, P_ == 5
        ky, kt = np.interp(A, WR[:, 0], WR[:, 1]), np.interp(A, WR[:, 0], WR[:, 4])
        ty, tt = np.interp(A, TR[:, 0], TR[:, 1]), np.interp(A, TR[:, 0], TR[:, 4])
        m = dict(kapn=s5 & (Z > 1.5), fren=s5 & (A < 0.6) & (Z < 1.5))
        m['kapo'] = s5 & (A > 1.0) & (Y < -0.795)  # ana takımın tekeri örten büyük kapağı
        m['kapa'] = s5 & (A > 1.0) & ~m['kapo']  # üstteki dış kapak
        m['kapak'] = m['kapn'] | m['kapo'] | m['kapa']
        a1, a2 = np.abs(A - 2.01) < 0.036, np.abs(A - 2.80) < 0.036
        m['aski'] = s1 & (a1 | a2) & (Y < ky) & (Z < 1.1) & (Z > -1.5) & ((np.abs(NX) > 0.6) | (Y < ky - 0.5 * kt - 0.02))
        m['cit'] = s1 & a2 & (Y > ky) & (Z < 0.0) & (Z > -1.45) & ((np.abs(NX) > 0.6) | (Y > ky + 0.5 * kt + 0.012))
        m['kan'] = (P_ == 2) | (P_ == 6) | s1 & (A > 0.66) & (np.abs(Y - ky) < 0.6 * kt + 0.014) & (Z < 1.9) & (Z > -2.6) & ((A > 0.70) | (np.abs(NX) < 0.6)) & ~m['aski'] & ~m['cit']
        m['yat'] = (P_ == 3) | s1 & (A > 0.2) & (np.abs(Y - ty) < 0.55 * tt + 0.01) & (Z < -2.98) & ((A > 0.42) | (np.abs(NY) > 0.6))
        m['vent'] = s1 & (A < 0.014) & (Z > -3.87) & (Z < -2.33) & (Y < g9_kes(Z, 3) + 0.01) & ((np.abs(NX) > 0.6) | (Y < g9_kes(Z, 3) - 0.012))
        m['dik'] = (P_ == 4) | s1 & (Z < -2.94) & (A < 0.105) & (Y > g9_ara(Z, G9_FKG) + 0.003)
        m['cam'] = s1 & (Z > 0.60) & (Z < 3.84) & (Y > 0.5) & (Y > g9_sirt(A, Z) + 0.003) & ~m['kan']
        m['gov'] = s1 & ~m['kan'] & ~m['yat'] & ~m['dik'] & ~m['vent'] & ~m['cam'] & ~m['aski'] & ~m['cit']
        dl = g9_dol(A, Y, np.minimum(Z, 4.284))
        m['ic'] = m['gov'] & ((Z < 4.29) & (Z > 2.8) & (dl < 0.86) & (NX * X + NY * (Y + 0.29) < 0) | (Z < -4.35) & (NX * X + NY * Y < 0) & (dl < 0.99) & (Y < 0.30))  # hava kanalının duvarı, lülenin çevresindeki kenarın içi
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), T sırt, B karın, C kokpitin çevresi (üstten), DL/DR dikey kuyruk, V karın yüzgeci,
        WL/WR kanadın üstü sol ve sağ, WA altı, SL/SR yatay kuyruğun üstü, SA altı, A askılar, F fren, N burun takımının yan, K ön kapağı, O ve P ana takımın kapakları."""
        A = np.abs(X)
        cev = np.arctan2(Y - g9_cy(Z), A) * np.maximum((g9_kes(Z, 1) + (g9_kes(Z, 2) - g9_kes(Z, 3)) / 2) / 2, 0.1)
        dis = m['gov'] & ~m['ic']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.22), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['W' + ad] = Yuz(m['kan'] & t & (NY > 0.03), Z, A, NY)
            out['S' + ad] = Yuz(m['yat'] & t & (NY > 0.03), Z, A, NY)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['C'] = Yuz(m['cam'], Z, X, None)
        out['WA'], out['SA'] = Yuz(m['kan'] & (NY < -0.03), Z, A, NY), Yuz(m['yat'] & (NY < -0.03), Z, A, NY)
        out['V'], out['A'] = Yuz(m['vent'] & (np.abs(NX) > 0.5), Z, Y, NX), Yuz(m['aski'] & (np.abs(NX) > 0.5), Z, Y, NX)
        out['F'] = Yuz(m['fren'], Z, X, NY)
        out['N'], out['K'] = Yuz(m['kapn'] & (np.abs(NX) > 0.5), Z, Y, NX), Yuz(m['kapn'] & (NZ_ > 0.5), Y, X, NZ_)
        out['O'], out['P'] = Yuz(m['kapo'] & (np.abs(NX) > 0.4), Z, Y, NX), Yuz(m['kapa'] & (np.abs(NX) > 0.4), Z, Y, NX)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'D': ('DL', 'DR'), 'W': ('WL', 'WR'), 'S': ('SL', 'SR'), 'WW': ('WL', 'WR', 'WA'), 'SS': ('SL', 'SR', 'SA')}.get(ad, (ad,))

    # doku.py'nin genel maskeleri kendi bölgelerimizden
    g9_m = bolgeler(x, y, z, nx, ny, nz, pid)
    tailplane = np.zeros_like(solid)
    fin = g9_m['dik'] & solid
    wing[...] = g9_m['kan'] & solid
    fus = solid & ~fin & ~wing
    del g9_m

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

    # Tek tek vida başları: görselde görünen yerlerine (yalnız ışıktan değil, boyada da koyu)
    G9_NOK = []

    def nok_(yuz, pts, r=0.0065, guc=0.6, kir=1.0):
        for z_, v_ in pts:
            c_(yuz, [(z_ + 0.016, v_), (z_ - 0.016, v_)], k=0, vida=0.032, vr=r, kir=kir, cek=0.0)
            G9_NOK.append((yuz, z_, v_, r, guc))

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
    # ---- Burun: uç dikişi, çerçeve, kamera levhaları, dudak ve öndeki birleşimler (hepsi görselden okunan yerinde)
    c_('G', [(5.19, 0.6), (5.19, -0.6)], k=0.9, kir=0.7)
    c_('Y', [(4.93, 0.26), (4.905, 0.10), (4.90, -0.07)], k=0.9, kir=0.8)
    nok_('Y', [(4.945, 0.238), (4.94, 0.20), (4.927, 0.155), (4.922, 0.112), (4.922, 0.067), (4.92, 0.025), (4.918, -0.014)], 0.0065, 0.7)
    c_('G', [(4.55, 0.39), (4.535, 0.20), (4.522, 0.0), (4.512, -0.16)], k=0.95, kir=0.9)
    c_('G', [(4.447, 0.39), (4.428, 0.19), (4.416, 0.0), (4.408, -0.09), (4.395, -0.12), (4.34, -0.135)], k=0.9, kir=0.85)
    c_('Y', [(4.52, 0.0), (3.81, 0.0)], k=1.1, gen=1.2, kir=0.9)
    c_('Y', [(3.81, 0.0), (2.96, 0.0)], k=0.55, kir=0.85)
    for s_ in (1, -1):  # burnun altında dudağa inen V, dudağın üst köşelerinde kısa ek
        c_('B', [(5.18, 0.055 * s_ + 0.008), (4.95, 0.032 * s_ + 0.004), (4.571, 0.0)], k=1.1, gen=1.3, kir=1.0)
        c_('B', [(4.46, 0.183 * s_), (4.30, 0.190 * s_)], k=0.8, kir=0.9)
        c_('B', [(4.28, 0.284 * s_), (3.765, 0.376 * s_)], k=0.9, kir=0.9)
    c_('B', [(4.205, -0.33), (4.22, -0.20), (4.22, 0.20), (4.205, 0.33)], k=0.95, kir=0.9)
    c_('GL', [(4.17, 0.0), (4.17, -0.56)], k=0.95, kir=0.9)
    c_('GR', [(4.185, 0.0), (4.185, -0.56)], k=0.95, kir=0.9)
    c_('Y', [(4.27, -0.46), (3.80, -0.533)], k=0.55, kir=0.8)
    c_('G', [(3.805, 0.6), (3.805, -0.62)], k=1.0, kir=1.0)
    c_('Y', [(3.68, 0.535), (3.68, 0.447)], k=0.7, kir=0.9)
    c_('Y', [(3.81, 0.437), (3.68, 0.447), (3.4, 0.468), (3.05, 0.492), (2.9, 0.505), (2.6, 0.53), (2.47, 0.545), (2.2, 0.56), (1.95, 0.575), (1.65, 0.58), (1.12, 0.583)], k=0.8, kir=0.95)
    c_('YL', [(3.80, 0.100), (3.4, 0.108), (2.97, 0.104)], k=0.7, kir=0.9)
    c_('YR', [(3.80, 0.077), (3.4, 0.088), (2.97, 0.084)], k=0.7, kir=0.9)
    c_('Y', [(3.80, -0.349), (3.4, -0.356), (2.957, -0.364)], k=0.8, kir=1.0)
    for y_, z0_, z1_ in ((-0.045, 3.8, 3.33), (-0.288, 3.7, 3.17), (-0.33, 3.7, 3.17)):  # sağda sık, küçük, açık renkli perçinler
        c_('YR', [(z0_, y_), (z1_, y_)], k=0, per=0.036, offs=(0.0,), kir=0.35, cek=0.5)
    # Yan kameralar: koyu kare levhanın dış çizgisi ve on iki vidası
    kap('YL', ('k', 4.670, 4.800, 0.045, 0.170, 0.02), 0.0, k=0.7)
    kap('YR', ('k', 4.494, 4.623, 0.046, 0.168, 0.02), 0.0, k=0.7)
    nok_('YL', [(4.8165, 0.174), (4.766, 0.181), (4.714, 0.18), (4.666, 0.1795), (4.81, 0.128), (4.81, 0.083), (4.659, 0.134), (4.656, 0.084), (4.81, 0.042), (4.762, 0.035), (4.71, 0.033), (4.659, 0.042)], 0.007, 0.62)
    nok_('YR', [(4.483, 0.172), (4.53, 0.181), (4.585, 0.183), (4.637, 0.175), (4.479, 0.13), (4.478, 0.08), (4.636, 0.13), (4.634, 0.08), (4.481, 0.035), (4.529, 0.03), (4.577, 0.032), (4.63, 0.037)], 0.007, 0.7)
    # Mandallar: solda iki dar koyu, iki dökük; sağda silik
    for z0_, z1_, k_ in ((4.378, 4.397, 1.0), (3.973, 4.006, 1.0), (4.292, 4.345, 0.6), (3.905, 3.945, 0.6)):
        kap('YL', ('k', z0_, z1_, 0.005, 0.10, 0.005), 0.0, k=k_)
    for z0_, z1_ in ((4.30, 4.345), (3.865, 3.935)):
        kap('YR', ('k', z0_, z1_, 0.0, 0.06, 0.008), 0.0, k=0.5)
    kap('YL', ('c', [(4.112, 0.28), (3.967, 0.318), (3.967, 0.272)]), 0.0, k=0.8)
    kap('YR', ('c', [(4.137, 0.28), (3.99, 0.318), (3.99, 0.277)]), 0.0, k=0.8)
    for sk_ in (('k', 2.028, 2.078, -0.017, 0.167, 0.004), ('k', 1.875, 1.921, -0.220, -0.053, 0.004)):  # kovan atma yarıkları
        kap('Y', sk_, 0.0, k=1.1, gen=1.3)
    kap('YL', ('k', 2.999, 3.018, 0.135, 0.243, 0.004), 0.0, k=0.9)
    kap('YR', ('k', 3.015, 3.030, 0.135, 0.243, 0.004), 0.0, k=0.9)
    # ---- Kokpitin yanı
    c_('Y', [(3.045, 0.49), (3.056, 0.29), (2.96, 0.29)], k=0.85, kir=0.9)
    c_('G', [(2.96, 0.30), (2.96, -0.64)], k=1.0, kir=1.0)
    c_('Y', [(2.957, 0.303), (1.53, 0.303)], k=0.85, kir=0.95)
    c_('Y', [(2.957, -0.40), (1.64, -0.412)], k=0.8, kir=0.9)
    c_('G', [(2.815, -0.41), (2.815, -0.66)], k=0.7, kir=0.8)
    c_('Y', [(1.993, -0.545), (2.24, -0.513), (2.483, -0.479), (2.654, -0.470), (2.68, -0.50)], k=0.6, kir=0.8)  # karın kaportasının çevresi
    c_('Y', [(2.473, 0.545), (2.473, 0.303)], k=0.75, kir=0.9)
    c_('Y', [(1.977, 0.572), (1.985, 0.303)], k=0.8, kir=0.9)
    kap('YL', ('c', [(2.345, 0.458), (2.090, 0.50), (2.088, 0.418)]), 0.0, k=0.8)
    kap('YR', ('c', [(2.365, 0.468), (2.097, 0.51), (2.097, 0.42)]), 0.0, k=0.8)
    c_('YR', [(2.097, 0.42), (1.97, 0.42)], k=0.6, kir=0.8)
    kap('YR', ('d', 1.848, 0.46, 0.036), 0.0, k=1.0)
    kap('YL', ('k', 1.6385, 1.998, -0.008, 0.301, 0.006), 0.0, k=0.5)
    kap('YR', ('k', 1.6546, 2.016, 0.05, 0.304, 0.006), 0.0, k=0.5)
    c_('G', [(1.64, 0.305), (1.642, -0.42)], k=0.9, kir=0.95)
    c_('Y', [(1.53, 0.31), (1.531, -0.27)], k=0.9, kir=0.95)
    c_('G', [(1.352, 0.72), (1.352, 0.58), (1.363, 0.29), (1.36, -0.25)], k=0.9, kir=0.9)
    c_('Y', [(1.64, 0.31), (1.527, 0.31)], k=0.7, kir=0.9)
    c_('Y', [(1.51, 0.29), (1.36, 0.29)], k=0.7, kir=0.9)
    c_('Y', [(1.635, -0.35), (1.60, -0.32), (1.56, -0.29), (1.50, -0.267), (1.42, -0.255), (1.355, -0.245)], k=0.7, kir=0.9)
    kap('Y', ('k', 1.373, 1.474, -0.028, 0.165, 0.012), 0.02, k=0.7)
    kap('Y', ('d', 1.424, 0.059, 0.040), 0.0, k=0.9)
    # ---- Orta bölüm: kanadın üstü
    c_('Y', [(1.352, -0.003), (-0.80, -0.01)], k=0.75, kir=0.9)
    c_('G', [(0.138, 0.72), (0.138, 0.59), (0.148, 0.10), (0.156, -0.25)], k=0.9, kir=0.95)
    c_('G', [(-0.822, 0.72), (-0.82, 0.54), (-0.81, 0.0), (-0.805, -0.165)], k=0.9, kir=0.95)
    c_('G', [(-1.293, 0.72), (-1.293, 0.53), (-1.296, 0.30), (-1.288, -0.40)], k=1.0, kir=1.0)
    G9_OMZ = [(0.5, 0.595), (0.2, 0.583), (-0.2, 0.568), (-0.6, 0.555), (-0.82, 0.54), (-1.29, 0.52), (-1.6, 0.505), (-2.1, 0.467)]  # omuz dikişi; hemen üstünde bombeli vidalar
    c_('Y', G9_OMZ, k=0.9, gen=1.1, kir=0.95)
    for ad_, r_, g_9 in (('YL', 0.0055, 0.25), ('YR', 0.006, 0.6)):
        nok_(ad_, [(float(z_), float(g9_ara(z_, G9_OMZ)) + 0.019) for z_ in np.arange(0.45, -2.05, -0.085)], r_, g_9)
    yuv_ = [(0.746 + 0.096 * math.cos(q_), 0.089 + 0.096 * math.sin(q_)) for q_ in np.linspace(math.radians(-66), math.radians(246), 27)]
    kap('Y', ('c', yuv_), 0.04, k=1.1, gen=1.5)  # altı düz yuvarlak kapak
    # Kanat köküne oturan iki "∩" kapak
    for z0_, z1_ in ((-0.75, -0.48), (-1.19, -0.904)):
        r_, yt_ = 0.085, -0.088
        kos_ = [(z1_ - r_ * (1 - math.sin(q_)), yt_ - r_ * (1 - math.cos(q_))) for q_ in np.linspace(math.pi / 2, 0, 7)]
        ks2_ = [(z0_ + r_ * (1 - math.sin(q_)), yt_ - r_ * (1 - math.cos(q_))) for q_ in np.linspace(0, math.pi / 2, 7)]
        kap('Y', ('c', [(z1_, -0.42)] + kos_ + ks2_ + [(z0_, -0.42)]), 0.03, vida=0.05, vr=0.0052, k=1.0)
    c_('Y', [(-1.60, -0.02), (-2.10, -0.028)], k=0.45, kir=0.7)
    # Yumurta biçimli kapak ve iki T kolu
    yum_ = [(-1.649, 0.363), (-1.675, 0.375), (-1.755, 0.373), (-1.867, 0.372), (-1.899, 0.357), (-1.934, 0.292), (-1.957, 0.216), (-1.950, 0.151), (-1.918, 0.091), (-1.870, 0.049), (-1.811, 0.027), (-1.746, 0.039), (-1.686, 0.078), (-1.638, 0.141), (-1.618, 0.211), (-1.630, 0.294)]
    kap('Y', ('c', yum_), 0.035, k=1.1, gen=1.5)
    kap('Y', ('k', -1.53, -1.43, -0.078, 0.024, 0.008), 0.0, k=0.9)
    kap('YR', ('c', [(-1.822, 0.487), (-1.602, 0.498), (-1.602, 0.42), (-1.822, 0.405)]), 0.0, k=0.5)
    # ---- Arka gövde: birleşimler, kapaklar, boru ağızları
    c_('G', [(-2.31, 0.9), (-2.312, 0.75), (-2.305, 0.65), (-2.282, 0.56), (-2.285, 0.53), (-2.298, 0.48), (-2.298, 0.30), (-2.292, 0.0), (-2.275, -0.30), (-2.275, -0.62)], k=1.0, kir=1.0)
    c_('G', [(-3.622, 0.285), (-3.623, -0.35), (-3.623, -0.45)], k=0.8, kir=0.9)
    G9_GOM = [(0.34, -4.115), (0.285, -4.112), (0.1, -4.10), (0.0, -4.096), (-0.15, -4.092), (-0.27, -4.084), (-0.365, -4.06), (-0.43, -4.04)]  # çelik gömleğin ön kenarı (y, z)
    c_('G', [(z_, y_) for y_, z_ in G9_GOM], k=1.1, gen=1.3, kir=1.0)
    c_('Y', [(-4.10, -0.255), (-4.42, -0.205)], k=1.1, gen=1.7, kir=1.0)
    c_('G', [(-4.56, 0.33), (-4.56, -0.33)], k=0.5, kir=0.8)
    for l_ in ([(-4.09, -0.258), (-3.85, -0.30), (-3.38, -0.385)], [(-3.85, -0.30), (-3.62, -0.312), (-3.1, -0.335)], [(-3.845, -0.30), (-3.82, -0.39)]):
        c_('Y', l_, k=0.6, kir=0.8)
    c_('Y', [(-1.9, 0.48), (-2.3, 0.452), (-2.345, 0.45), (-2.358, 0.43), (-2.367, 0.413), (-2.64, 0.355), (-2.80, 0.32), (-2.88, 0.305), (-2.92, 0.287), (-2.97, 0.25), (-3.03, 0.213), (-3.07, 0.203), (-3.15, 0.203), (-3.22, 0.235), (-3.32, 0.288)], k=0.9, kir=1.0)  # yatay kuyruğun kök kaportası
    c_('Y', [(-3.32, 0.288), (-4.5, 0.29)], k=0.8, kir=0.95)
    c_('Y', [(-4.062, 0.345), (-4.062, 0.29)], k=0.7, kir=0.9)
    nok_('Y', [(z_, 0.312) for z_ in (-3.195, -3.268, -3.34, -3.41, -3.482, -3.555, -3.63, -3.705, -3.772, -3.843, -3.915, -3.985, -4.03, -4.105, -4.31, -4.38, -4.45)], 0.0075, 0.75)
    kap('YL', ('k', -3.843, -3.695, 0.035, 0.172, 0.004), 0.0, k=0.8)
    kap('YR', ('k', -3.834, -3.685, 0.084, 0.222, 0.004), 0.0, k=0.8)
    # Batık hava ağzı ve arkasındaki yuvarlak köşeli kapak
    kap('Y', ('c', [(-2.72, -0.030), (-2.943, 0.014), (-2.943, -0.080)]), 0.0, k=1.0)
    kap('Y', ('c', [(-2.945, 0.036), (-3.17, 0.042), (-3.20, 0.025), (-3.217, -0.01), (-3.217, -0.05), (-3.20, -0.08), (-3.17, -0.093), (-2.945, -0.097)]), 0.0, k=0.7)
    # Sırt yüzgeci: kök çizgisi, üç yazılı levha, eğik kuşak, kuyruğun dibindeki birleşim
    c_('Y', [(-1.6, 0.652), (-1.8, 0.635), (-2.0, 0.60), (-2.28, 0.555), (-2.55, 0.52), (-2.68, 0.505), (-3.05, 0.496), (-3.14, 0.50)], k=0.85, kir=0.95)
    c_('Y', [(-1.96, 0.81), (-1.96, 0.665), (-2.31, 0.662)], k=0.75, kir=0.9)
    kap('Y', ('c', [(-2.305, 0.548), (-2.325, 0.62), (-2.338, 0.68), (-2.352, 0.692), (-2.57, 0.69), (-2.587, 0.676), (-2.577, 0.62), (-2.552, 0.565), (-2.549, 0.522)]), 0.02, k=0.9)
    c_('Y', [(-2.62, 0.97), (-2.62, 0.68), (-2.605, 0.62), (-2.585, 0.55), (-2.577, 0.515)], k=0.8, kir=0.95)
    kap('Y', ('c', [(-2.66, 0.51), (-2.655, 0.535), (-2.69, 0.64), (-2.70, 0.715), (-2.712, 0.73), (-2.80, 0.747), (-2.96, 0.765), (-2.983, 0.755), (-2.985, 0.70), (-2.975, 0.60), (-2.96, 0.545), (-2.935, 0.50)]), 0.02, k=0.9)
    for yz_ in ('Y', 'D'):
        c_(yz_, [(-2.62, 0.92), (-2.9, 0.985), (-3.08, 1.035), (-3.19, 1.06)], k=0.6, kir=0.85)
        c_(yz_, [(-3.187, 1.1), (-3.19, 1.0), (-3.185, 0.9), (-3.183, 0.75), (-3.17, 0.6), (-3.155, 0.55), (-3.14, 0.51), (-3.15, 0.49), (-3.17, 0.465), (-3.18, 0.437), (-3.12, 0.43), (-3.095, 0.415), (-3.085, 0.395), (-3.095, 0.375), (-3.15, 0.355)], k=0.95, kir=1.0)
        c_(yz_, [(-3.19, 0.92), (-3.54, 0.873), (-3.78, 0.828), (-4.07, 0.775), (-4.145, 0.77)], k=1.1, gen=1.4, kir=1.0)
        c_(yz_, [(-4.085, 0.765), (-4.068, 0.68), (-4.067, 0.60), (-4.075, 0.49)], k=0.8, kir=0.9)
        nok_(yz_, [(-3.157, 1.02), (-3.16, 0.948), (-3.16, 0.865), (-3.158, 0.787), (-3.15, 0.712), (-3.147, 0.637), (-3.137, 0.562), (-3.118, 0.507), (-3.208, 0.88), (-3.208, 0.805), (-3.20, 0.725), (-3.197, 0.64), (-3.183, 0.562), (-3.167, 0.508),
                    (-3.285, 0.878), (-3.377, 0.863), (-3.46, 0.855), (-3.54, 0.845), (-3.62, 0.83), (-3.70, 0.817), (-3.862, 0.79), (-3.942, 0.779), (-4.005, 0.765), (-3.447, 0.78), (-3.44, 0.702), (-3.667, 0.77), (-3.662, 0.692), (-3.658, 0.61), (-3.652, 0.543), (-3.995, 0.69), (-3.993, 0.63), (-3.995, 0.57),
                    (-3.50, 0.51), (-3.595, 0.51), (-3.675, 0.51), (-3.845, 0.51), (-3.935, 0.51), (-4.005, 0.51), (-4.05, 0.51), (-4.125, 0.51), (-2.648, 0.898), (-2.652, 0.815), (-2.653, 0.738), (-2.645, 0.665), (-2.625, 0.59), (-2.60, 0.53)], 0.0072, 0.72)
    c_('Y', [(-4.07, 0.602), (-4.265, 0.603)], k=0.7, kir=0.9)
    c_('Y', [(-4.255, 0.64), (-4.27, 0.50)], k=0.7, kir=0.9)
    # ---- Yüzeyin gergin sacı: yaklaşık her 23,5 cm'de ara çerçeve; perçinler yalnız ışıkta belli olur
    G9_ANA = (4.92, 4.525, 4.42, 4.17, 3.805, 2.96, 2.815, 1.64, 1.53, 1.355, 0.146, -0.815, -1.295, -2.30, -3.18, -3.622, -4.1)
    uzak_ = lambda z_: min(abs(z_ - q_) for q_ in G9_ANA) > 0.055
    sira_('G', [z_ for z_ in np.arange(4.76, 3.0, -0.176) if uzak_(z_)], 0.62, -0.60, 0.036, kir=0.25, cek=0.6)
    sira_('G', [z_ for z_ in np.arange(1.80, -4.05, -0.1175) if uzak_(z_)], 0.72, -0.62, 0.034, kir=0.25, cek=0.85)
    sira_('G', [z_ for z_ in np.arange(2.84, 2.0, -0.118) if uzak_(z_)], 0.55, 0.32, 0.034, kir=0.22, cek=0.6)
    sira_('G', [z_ for z_ in np.arange(2.84, 1.6, -0.118) if uzak_(z_)], -0.42, -0.66, 0.034, kir=0.22, cek=0.6)
    # ---- Sırt: iki yanda uzun dikiş, vida sıraları, enine birleşimler, dolum kapakları
    c_('T', [(1.52, 0.405), (0.0, 0.405), (-1.30, 0.40)], k=1.0, gen=1.15, per=0.036, offs=(-0.016, 0.016), kir=1.0)
    c_('T', [(1.52, -0.385), (0.0, -0.385), (-1.30, -0.38)], k=1.0, gen=1.15, per=0.036, offs=(-0.016, 0.016), kir=1.0)
    c_('T', [(-1.30, 0.40), (-2.35, 0.37)], k=0.8, per=0.036, offs=(-0.015,), kir=0.9)
    c_('T', [(-1.30, -0.38), (-2.35, -0.355)], k=0.8, per=0.036, offs=(0.015,), kir=0.9)
    for x_ in (0.03, -0.02):
        c_('T', [(0.60, x_), (-1.29, x_)], k=0, vida=0.05, vr=0.0052, kir=0.8)
    c_('T', [(1.0, 0.31), (0.06, 0.31)], k=0, vida=0.05, vr=0.005, kir=0.7)
    for z_ in (0.775, -0.43):
        c_('T', [(z_, -0.385), (z_, 0.405)], k=0.8, per=0.036, offs=(-0.015, 0.015), kir=0.95)
    c_('T', [(0.20, 0.62), (0.135, 0.42), (0.11, 0.0), (0.135, -0.42), (0.20, -0.62)], k=0.7, per=0.036, offs=(-0.015,), kir=0.9)
    kap('T', ('k', -0.393, 0.071, -0.21, 0.218, 0.012), 0.0, vida=0.05, k=0.9)  # koyu levha
    for z_, x_, r_ in ((0.20, -0.255, 0.035), (0.965, -0.25, 0.035), (-0.98, 0.20, 0.05), (-0.98, -0.20, 0.05)):
        kap('T', ('d', z_, x_, r_), 0.03, k=0.9)
    for z0_, z1_, x0_, x1_ in ((-1.22, -0.90, 0.09, 0.32), (-1.22, -0.90, -0.32, -0.09), (-0.78, -0.50, 0.10, 0.31), (-0.78, -0.50, -0.31, -0.10), (0.36, 0.70, 0.11, 0.33)):
        kap('T', ('k', z0_, z1_, x0_, x1_, 0.02), 0.02, vida=0.05, k=0.75)
    c_('T', [(-1.9, 0.52), (-1.97, 0.30), (-1.99, 0.20)], k=0.7, per=0.036, offs=(-0.014,), kir=0.8)
    c_('T', [(-1.9, -0.52), (-1.97, -0.30), (-1.99, -0.20)], k=0.7, per=0.036, offs=(-0.014,), kir=0.8)
    c_('T', [(1.52, 0.55), (1.05, 0.55), (0.62, 0.50)], k=0, vida=0.05, vr=0.005, kir=0.7)
    c_('C', [(1.585, -0.30), (1.585, 0.30)], k=0.6, vida=0.045, voff=(-0.014,), vr=0.005, kir=0.8)  # kokpitin arkasındaki kaporta
    for x_ in (0.27, -0.27):
        c_('C', [(1.56, x_), (1.13, x_)], k=0, vida=0.045, vr=0.005, kir=0.8)
    # Kiriş (yatay kuyruğun üstü)
    c_('T', [(-3.2, -0.3), (-3.2, 0.3)], k=0.8, per=0.036, offs=(-0.015, 0.015), kir=0.9)
    for x_ in (0.215, -0.215):
        c_('T', [(-3.21, x_), (-4.04, x_ * 0.95)], k=0, vida=0.05, vr=0.0055, kir=0.8)
    for z_ in (-4.05, -4.26):
        c_('T', [(z_, -0.3), (z_, 0.3)], k=0.8, per=0.036, offs=(-0.015,), kir=0.85)
    # ---- Karın: orta dikiş, takım yuvasının çevresi, büyük motor kapakları
    c_('B', [(4.15, 0.0), (3.12, 0.0)], k=0.5, per=0.036, offs=(-0.015, 0.015), kir=0.7)
    c_('B', [(1.85, 0.0), (0.24, 0.0)], k=0.7, per=0.036, offs=(-0.016, 0.016), kir=0.8)
    c_('B', [(-0.70, 0.0), (-2.34, 0.0)], k=0.7, per=0.036, offs=(-0.016, 0.016), kir=0.8)
    for x_ in (-0.44, 0.44):
        c_('B', [(1.85, x_), (0.24, x_)], k=0.7, per=0.036, offs=(-0.015, 0.015), kir=0.75)
        c_('B', [(-0.70, x_), (-2.32, x_ * 0.85)], k=0.7, per=0.036, offs=(-0.015, 0.015), kir=0.75)
        c_('B', [(3.10, x_ * 0.82), (1.88, x_ * 0.82)], k=0.6, vida=0.05, voff=(-0.016,), kir=0.75)
    for z0_, z1_, x0_, x1_ in ((1.10, 1.45, 0.08, 0.36), (1.10, 1.45, -0.36, -0.08), (0.45, 0.85, 0.08, 0.36), (0.45, 0.85, -0.36, -0.08), (-1.75, -1.40, 0.07, 0.30), (-1.75, -1.40, -0.30, -0.07), (-1.18, -0.90, 0.07, 0.32), (-1.18, -0.90, -0.32, -0.07), (-2.25, -1.90, -0.30, -0.07), (-2.25, -1.90, 0.07, 0.30), (3.45, 3.78, -0.16, 0.16)):
        kap('B', ('k', z0_, z1_, x0_, x1_, 0.025), 0.02, vida=0.05, k=0.8)
    for z_ in (-0.70, 0.23, 1.86, 3.11):
        c_('B', [(z_, -0.55), (z_, 0.55)], k=0.8, vida=0.05, voff=(0.018 if z_ in (1.86, -0.70) else -0.018,), kir=0.8)
    # ---- Dikey kuyruk: ön kiriş, uç kaportası, kapaklar; dümende fletner
    c_('D', [(-3.54, 0.873), (-3.748, 1.126), (-4.25, 1.674), (-4.481, 1.95)], k=1.0, kir=1.0)
    c_('D', [(-3.435, 1.32), (-3.75, 1.13)], k=0.7, kir=0.85)
    c_('D', [(-4.20, 1.962), (-4.80, 1.962)], k=0.8, kir=0.9)
    c_('D', [(-4.29, 2.073), (-4.87, 2.073)], k=0.8, kir=0.9)
    c_('D', [(-4.34, 2.125), (-4.90, 2.125)], k=0.8, kir=0.85)
    c_('D', [(-4.37, 1.958), (-4.37, 2.072)], k=1.0, gen=1.5)
    c_('D', [(-4.61, 1.958), (-4.61, 2.072)], k=0.8)
    c_('D', [(-4.785, 1.955), (-4.82, 2.07)], k=0.8)
    men_ = lambda y_: -4.156 - 0.5135 * (y_ - 0.711)  # dümenin menteşesi
    on_ = lambda y_: -3.54 - (y_ - 0.875) * 0.874  # ön kiriş
    hk_ = lambda y_: g9_ara(y_, [(0.965, -2.95), (1.06, -3.18), (1.30, -3.42), (2.32, -4.67)])  # hücum kenarı
    for y_ in np.arange(1.02, 1.92, 0.128):
        c_('D', [(on_(y_) - 0.02, y_), (men_(y_) + 0.02, y_)], k=0, per=0.036, offs=(0.0,), kir=0.22, cek=0.9)
        c_('D', [(hk_(y_) - 0.05, y_), (on_(y_) + 0.03, y_)], k=0, per=0.036, offs=(0.0,), kir=0.2, cek=0.7)
    c_('DR', [(-3.74, 1.57), (-4.02, 1.40)], k=0, vida=0.045, vr=0.0055, kir=0.8)
    c_('D', [(men_(0.70) + 0.028, 0.70), (men_(1.95) + 0.028, 1.95)], k=0.5, kir=0.8)
    kap('D', ('c', ykr_([(-3.845, 1.595), (-3.88, 1.565), (-3.965, 1.652), (-3.93, 1.683)], 0.012)), 0.0, k=1.0)
    kap('D', ('c', ykr_([(-4.095, 1.297), (-4.217, 1.233), (-4.153, 1.12), (-4.03, 1.198)], 0.012)), 0.04, vida=0.05, vr=0.0055, k=0.95)
    kap('DL', ('c', [(-4.63, 1.885), (-4.735, 1.885), (-4.70, 1.805), (-4.585, 1.805)]), 0.04, k=0.8)
    kap('DR', ('c', [(-4.645, 1.897), (-4.745, 1.897), (-4.715, 1.81), (-4.585, 1.812)]), 0.04, k=0.8)
    kap('D', ('c', [(-4.60, 1.205), (-4.475, 0.91), (-4.568, 0.909), (-4.69, 1.205)]), 0.02, k=1.1)  # fletner
    for y_ in np.arange(0.78, 1.93, 0.115):
        c_('D', [(men_(y_) - 0.03, y_), (men_(y_) - 0.03 - 0.36 * (1 - 0.34 * (y_ - 0.7)), y_)], k=0, per=0.036, offs=(0.0,), kir=0.2, cek=0.9)
    # ---- Karın yüzgeci ve askılar
    c_('V', [(-2.45, -0.60), (-3.80, -0.50)], k=0.5, per=0.036, offs=(-0.014,), kir=0.8)
    for z_ in (-2.75, -3.12, -3.45):
        c_('V', [(z_, -0.45), (z_, -0.68)], k=0, per=0.036, offs=(0.0,), kir=0.6)
    c_('A', [(0.80, -0.40), (-1.25, -0.42)], k=0.5, vida=0.05, voff=(0.016,), vr=0.0052, kir=0.8)
    for z_ in (0.55, 0.12, -0.35, -0.78):
        c_('A', [(z_, -0.36), (z_, -0.62)], k=0.6, vida=0.045, voff=(0.015,), vr=0.005, kir=0.8)
    # ---- Kanat: iki uzun kiriş, eğik kısa ekler, uç kaportası, kapaklar (güneşli sağ kanattan okundu, iki kanatta aynı)
    on_k = lambda a_: 0.915 - 0.8043 * (a_ - 0.97)
    ark_k = lambda a_: 0.17 - 0.678 * (a_ - 0.72)
    c_('WW', [(on_k(0.95), 0.95), (on_k(4.01), 4.01)], k=0.85, kir=0.9)
    c_('WW', [(ark_k(0.72), 0.72), (ark_k(4.03), 4.03)], k=0.85, kir=0.9)
    for t_ in (0.30, 0.415, 0.53):  # kiriş aralarında boyuna kuşaklar
        c_('WW', [(g9_kz(0.80, t_), 0.80), (g9_kz(4.0, t_), 4.0)], k=0, per=0.036, offs=(0.0,), kir=0.2, cek=0.8)
    for a_ in np.arange(1.02, 4.0, 0.247):
        c_('WW', [(on_k(a_) - 0.02, a_), (ark_k(a_) + 0.02, a_)], k=0, per=0.036, offs=(0.0,), kir=0.2, cek=0.85)
        c_('WW', [(g9_kz(a_, 0.03), a_), (on_k(a_) + 0.02, a_)], k=0, per=0.036, offs=(0.0,), kir=0.2, cek=0.7)
    for l_ in ([(-0.955, 3.31), (-0.80, 3.42)], [(-1.29, 3.72), (-1.14, 3.83)], [(-0.18, 1.23), (-0.535, 1.035)], [(-0.87, 2.257), (-1.10, 2.257)], [(-1.53, 4.01), (-1.53, 4.19)]):
        c_('W', l_, k=0.8, kir=0.85)
    for a_, k_ in ((4.025, 0.8), (4.037, 0.6)):
        c_('W', [(-1.36, a_), (-2.28, a_)], k=k_, kir=0.85)
    c_('WA', [(-1.52, 4.03), (-2.18, 4.03)], k=0.9, vida=0.046, voff=(-0.016,), vr=0.0055, kir=0.6)
    kap('W', ('c', ykr_([(0.238, 1.822), (0.358, 1.912), (0.244, 2.056), (0.124, 1.972)], 0.03)), 0.02, k=0.9)
    for l_ in ([(1.06, 1.24), (0.985, 1.20), (0.89, 1.31), (0.935, 1.37)], [(0.406, 1.93), (0.43, 1.955), (0.335, 2.065), (0.31, 2.04)], [(0.28, 2.134), (0.244, 2.104), (0.124, 2.22), (0.16, 2.266)], [(-0.375, 2.60), (-0.285, 2.665), (-0.36, 2.77)], [(-0.42, 2.62), (-0.52, 2.77)]):
        c_('W', ykr_(l_, 0.03, False) if len(l_) > 2 else l_, k=0.85, kir=0.9)
    c_('WA', [(-0.86, 1.88), (-1.10, 1.88)], k=0.6, kir=0.6)
    elp_ = lambda zc_, ac_, u_, w_, q_, n_=24: ('c', [(zc_ + u_ * math.sin(t_) * math.cos(q_) + w_ * math.cos(t_) * math.sin(q_), ac_ + w_ * math.cos(t_) * math.cos(q_) - u_ * math.sin(t_) * math.sin(q_)) for t_ in np.linspace(0, 2 * math.pi, n_, endpoint=False)])
    kap('W', elp_(0.862, 1.180, 0.066, 0.092, math.radians(-28)), 0.02, k=1.0, gen=1.3)  # dolum kapağı: yatık halka, altında küçük halka
    kap('W', elp_(0.757, 1.165, 0.030, 0.024, 0.0), 0.0, k=0.8)
    kap('W', ('d', -0.178, 2.40, 0.025), 0.0, k=0.8)
    kap('W', ('d', -1.75, 3.905, 0.073), 0.02, k=1.0, gen=1.3)
    kap('W', ('d', -1.75, 3.905, 0.055), 0.0, k=0.9)
    nok_('W', [(-0.737, 2.006), (-0.788, 2.075), (-0.80, 1.972), (-0.848, 2.043), (-0.90, 2.476), (-0.923, 2.515), (-0.94, 2.48), (-0.958, 2.447), (-0.982, 2.487), (-1.432, 3.142), (-1.452, 3.17), (-1.477, 3.096), (-1.52, 3.152)], 0.008, 0.5)
    for z0_, z1_, a0_, a1_ in ((-0.75, -0.42, 2.45, 2.62), (0.05, 0.42, 1.72, 1.90), (-1.55, -1.28, 3.45, 3.65), (0.62, 0.90, 0.95, 1.10), (-0.40, -0.12, 2.12, 2.30)):
        kap('WA', ('k', z0_, z1_, a0_, a1_, 0.03), 0.02, vida=0.05, k=0.75)
    c_('WA', [(0.46, 0.80), (0.46, 1.66), (-0.36, 1.70), (-0.42, 1.10)], k=0.8, vida=0.05, voff=(0.018,), kir=0.8)  # takım yuvasının çevresi
    # Flap ve kanatçık: sık kaburga perçinleri
    for a_ in np.arange(0.80, 2.22, 0.158):
        c_('WW', [(-0.52 - 0.50 * (a_ - 0.72) - 0.05, a_), (-0.849 - 0.5087 * (a_ - 0.675) + 0.02, a_)], k=0, per=0.034, offs=(0.0,), kir=0.2, cek=0.85)
    for a_ in np.arange(2.38, 4.2, 0.165):
        c_('WW', [(ark_k(a_) - 0.09, a_), (-0.849 - 0.5087 * (a_ - 0.675) + 0.02, a_)], k=0, per=0.034, offs=(0.0,), kir=0.2, cek=0.85)
    # ---- Yatay kuyruk: hücum kenarına koşut dikiş, kaburgalar, menteşe sırası, uçta iki ek yeri
    c_('SS', [(g9_tz(0.40, 0.0) - 0.09, 0.40), (g9_tz(1.72, 0.0) - 0.075, 1.72)], k=0.7, per=0.036, offs=(-0.014, 0.014), kir=0.8)
    c_('SS', [(-3.76, 0.34), (-4.52, 1.59)], k=0.6, vida=0.046, voff=(0.016,), vr=0.0055, kir=0.9)
    for a_ in np.arange(0.52, 1.70, 0.168):
        c_('SS', [(g9_tz(a_, 0.0) - 0.10, a_), (g9_ara(a_, [(0.34, -3.79), (1.59, -4.55)]) + 0.02, a_)], k=0, per=0.036, offs=(0.0,), kir=0.55, cek=0.9)
        c_('SS', [(g9_ara(a_, [(0.34, -3.79), (1.59, -4.55)]) - 0.03, a_), (g9_tz(a_, 0.975), a_)], k=0, per=0.036, offs=(0.0,), kir=0.5, cek=0.9)
    for a_ in (1.71, 1.74):
        c_('SS', [(g9_tz(a_, 0.02), a_), (g9_tz(a_, 0.98), a_)], k=0.6, vida=0.045 if a_ < 1.72 else 0, voff=(0.014,), vr=0.005, kir=0.7)
    c_('SS', [(g9_tz(0.92, 0.25), 0.92), (-4.14, 0.92)], k=0.6, per=0.036, offs=(-0.014, 0.014), kir=0.7)
    # ---- Hava freni ve takım kapakları: düz levha, kenarı ve kaburgaları perçinli
    for x_ in (0.065, 0.16, 0.255, 0.35, 0.40):
        c_('F', [(0.17, x_), (-0.63, x_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
        c_('F', [(0.17, -x_), (-0.63, -x_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (0.17, -0.10, -0.36, -0.63):
        for i_ in (1, -1):
            c_('F', [(z_, 0.06 * i_), (z_, 0.41 * i_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.7)
    for y_ in (-0.67, -0.82, -0.97):
        c_('N', [(1.90, y_), (2.73, y_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (1.90, 2.11, 2.32, 2.53, 2.73):
        c_('N', [(z_, -0.66), (z_, -0.98)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
    for x_ in (-0.12, 0.22):
        c_('K', [(-0.67, x_), (-0.95, x_ * 0.8)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    for y_ in (-0.86, -1.02, -1.27):
        c_('O', [(0.32, y_), (-0.40, y_)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (0.32, 0.10, -0.18, -0.40):
        c_('O', [(z_, -0.85), (z_, -1.27)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (0.24, 0.02, -0.18):
        c_('P', [(z_, -0.46), (z_, -0.76)], k=0, per=0.036, offs=(0.0,), kir=0.7, cek=0.8)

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
    ds_ = m4['gov'] & (d4[2] < -1.9)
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
    gov, ic_h, dik, vent, kan, yat, kapak, fren, cam, aski, cit = (M[a_] for a_ in ('gov', 'ic', 'dik', 'vent', 'kan', 'yat', 'kapak', 'fren', 'cam', 'aski', 'cit'))
    kapn, kapo, kapa = M['kapn'], M['kapo'], M['kapa']
    ust = NY > 0
    dis = gov & ~ic_h
    gvd = dis | kapak | fren | vent | cam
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

    # ---- Kamuflaj: keskin kenarlı dalgalı zeytin yeşili ve gri, altı açık gri. Sınırlar görsellerden modele yansıtılıp metreyle okundu
    K = np.zeros((len(X), 3), np.float32)
    BOY[...] = 1  # her yeri mat örtme boya
    ZEY, GRI, ALT = lin(0x6E6A51), lin(0x7B7C73), lin(0xB0B1AB)
    ustk = dis & (Z < -1.33) & (Y > 0.2) & (g9_dol(A, Y, Z) > 1.035)  # sırt yüzgeci ve kuyruk kirişi (gövde kabuğunun dışında)

    def egri(pts, n=3):
        # Okunan noktalardan geçen yumuşak eğri (Catmull-Rom)
        p_ = np.array([pts[0]] + list(pts) + [pts[-1]], float)
        out = []
        for a_, b_, c_3, d_ in zip(p_[:-3], p_[1:-2], p_[2:-1], p_[3:]):
            for t_ in np.arange(n) / n:
                out.append(tuple(0.5 * (2 * b_ + (c_3 - a_) * t_ + (2 * a_ - 5 * b_ + 4 * c_3 - d_) * t_ ** 2 + (3 * b_ - a_ - 3 * c_3 + d_) * t_ ** 3)))
        return out + [tuple(pts[-1])]

    def uzak_(a_, polis):
        # Çokgenlere işaretli uzaklık (içi eksi), en yakını; 30 cm'de kesilir
        sd_ = np.full(len(X), 0.3, np.float32)
        for p_ in polis:
            j, s_, _, _ = a_.cokgen(p_, 0.3)
            i = a_.i[j]
            sd_[i] = np.minimum(sd_[i], s_)
        return np.maximum(sd_, -0.3)
    zx_ = lambda l_: [(b_, a_) for a_, b_ in l_]  # (x, z) -> (z, x)
    # Yandan okunan gri alanlar (z, y): burun, armanın çevresi, kuyruk
    G9_LA = egri([(3.62, 0.60), (3.55, 0.53), (3.49, 0.47), (3.40, 0.375), (3.30, 0.285), (3.185, 0.18), (3.09, 0.085), (3.01, -0.005), (2.965, -0.10), (2.925, -0.18), (2.885, -0.27), (2.855, -0.355)])
    G9_LB = egri([(1.006, 0.59), (0.996, 0.504), (0.971, 0.35), (0.954, 0.215), (0.938, 0.06), (0.923, -0.07), (0.919, -0.227)])
    G9_LC = egri([(-0.298, 0.548), (-0.385, 0.48), (-0.452, 0.385), (-0.51, 0.26), (-0.548, 0.154), (-0.571, 0.058), (-0.587, 0.0), (-0.585, -0.1), (-0.57, -0.2)])
    G9_LD = egri([(-2.21, 0.90), (-2.195, 0.80), (-2.215, 0.74), (-2.27, 0.69), (-2.34, 0.63), (-2.42, 0.56), (-2.5, 0.49), (-2.607, 0.44), (-2.704, 0.298), (-2.77, 0.178), (-2.796, 0.07), (-2.824, -0.083), (-2.857, -0.213), (-2.874, -0.289)])
    G9_LK = egri([(-3.502, 1.387), (-3.627, 1.36), (-3.742, 1.342), (-3.819, 1.323), (-3.877, 1.294), (-3.915, 1.246), (-3.944, 1.169), (-3.973, 1.073), (-4.0, 0.977), (-4.03, 0.88), (-4.05, 0.785), (-4.08, 0.70), (-4.10, 0.5), (-4.13, 0.25)])
    G9_RA = egri([(3.69, 0.465), (3.74, 0.41), (3.79, 0.345), (3.85, 0.275), (3.92, 0.205), (4.0, 0.15), (4.06, 0.105), (4.095, 0.06), (4.115, 0.0), (4.14, -0.07), (4.17, -0.14), (4.215, -0.21), (4.26, -0.26), (4.295, -0.31)])
    G9_RB = egri([(1.435, -0.21), (1.431, -0.073), (1.419, 0.023), (1.406, 0.10), (1.387, 0.177), (1.358, 0.235), (1.329, 0.292), (1.281, 0.34), (1.204, 0.398), (1.108, 0.446), (0.992, 0.475), (0.877, 0.488), (0.685, 0.508), (0.492, 0.519), (0.304, 0.523), (0.11, 0.519), (-0.08, 0.504),
                  (-0.273, 0.485), (-0.408, 0.465), (-0.56, 0.442), (-0.677, 0.413), (-0.773, 0.375), (-0.85, 0.327), (-0.917, 0.27), (-0.965, 0.21), (-0.994, 0.144), (-1.008, 0.058), (-1.004, -0.02), (-0.994, -0.115), (-0.975, -0.2)], 2)
    G9_RC = egri([(-1.735, -0.208), (-1.783, -0.154), (-1.85, -0.096), (-1.927, -0.029), (-2.004, 0.0385), (-2.0565, 0.08), (-2.165, 0.135), (-2.274, 0.167), (-2.404, 0.233), (-2.491, 0.276), (-2.546, 0.33), (-2.567, 0.385), (-2.557, 0.45), (-2.513, 0.493), (-2.502, 0.526), (-2.437, 0.58),
                  (-2.404, 0.635), (-2.383, 0.678), (-2.345, 0.75), (-2.32, 0.83), (-2.30, 0.90)], 2)
    G9_RK = egri([(-3.35, 1.31), (-3.42, 1.30), (-3.515, 1.313), (-3.631, 1.294), (-3.727, 1.256), (-3.823, 1.198), (-3.938, 1.121), (-4.015, 1.054), (-4.063, 0.996), (-4.087, 0.938), (-4.083, 0.86), (-4.067, 0.798), (-4.024, 0.733), (-4.002, 0.656), (-3.98, 0.58), (-3.915, 0.543), (-3.796, 0.526), (-3.578, 0.509), (-3.2, 0.495)], 2)
    G9_RL = egri([(-3.839, -0.202), (-3.817, -0.17), (-3.752, -0.13), (-3.622, -0.104), (-3.491, -0.083), (-3.383, -0.04), (-3.296, 0.015), (-3.225, 0.09), (-3.19, 0.17), (-3.18, 0.26), (-3.2, 0.34), (-3.15, 0.42), (-3.14, 0.47)])
    yan_ = dis | dik | cam
    sdS = np.where(X >= 0,
                   uzak_(Yuz(yan_ & (X >= 0), Z, Y, NX), [[(3.62, 1.2)] + G9_LA + [(2.855, -0.9), (5.4, -0.9), (5.4, 1.2)],
                                                         [(1.006, 1.2)] + G9_LB + [(0.915, -0.9), (-0.57, -0.9)] + G9_LC[::-1] + [(-0.298, 1.2)],
                                                         [(-2.2, 1.5)] + G9_LD + [(-2.9, -0.9), (-4.13, -0.9)] + G9_LK[::-1] + [(-3.3, 1.5)]]),
                   uzak_(Yuz(yan_ & (X < 0), Z, Y, NX), [[(3.69, 1.2)] + G9_RA + [(4.295, -0.9), (5.4, -0.9), (5.4, 1.2)],
                                                        G9_RB + [(-0.975, -0.9), (1.435, -0.9)],
                                                        [(-1.735, -0.9)] + G9_RC + [(-2.30, 1.5), (-3.25, 1.5)] + G9_RK + G9_RL[::-1] + [(-3.839, -0.9)]]))
    # Sırttan okunan gri alanlar (x, z)
    G9_TL = zx_(egri([(0.7, 0.99), (0.407, 0.97), (0.264, 1.0), (0.15, 0.985), (0.06, 0.94), (0.032, 0.9), (0.007, 0.686), (-0.004, 0.47), (0.007, 0.33), (0.043, 0.186), (0.104, 0.043), (0.193, -0.082), (0.282, -0.17), (0.407, -0.28), (0.514, -0.35), (0.7, -0.45)]))
    G9_TR = zx_(egri([(-0.6, 1.2), (-0.55, 1.0), (-0.515, 0.8), (-0.495, 0.6), (-0.485, 0.4), (-0.483, 0.2), (-0.49, 0.0), (-0.505, -0.2), (-0.51, -0.35), (-0.52, -0.5), (-0.55, -0.65), (-0.58, -0.75), (-0.605, -0.85)]))
    G9_TA = zx_(egri([(0.0, -2.2), (0.1, -2.25), (0.2, -2.36), (0.3, -2.47), (0.33, -2.52), (0.42, -2.65), (0.5, -2.8), (0.56, -2.95)])) + [(-2.95, 1.0), (-3.6, 1.0), (-3.6, -1.0), (-2.1, -1.0)] \
        + zx_(egri([(0.0, -2.13), (-0.05, -2.13), (-0.1, -2.3), (-0.2, -2.47), (-0.25, -2.53), (-0.35, -2.58), (-0.42, -2.585), (-0.47, -2.54), (-0.5, -2.45), (-0.53, -2.3), (-0.56, -2.1)]))[::-1]
    sdT = uzak_(Yuz(dis | cam, Z, X, NY), [G9_TL + [(-0.45, 1.0), (0.99, 1.0)], G9_TR + [(-0.85, -1.0), (1.2, -1.0)], G9_TA])
    wT = yum((NY - 0.75) / 0.15) * (dis & ~ustk & (Z > -2.9) & (Z < 3.0) | cam & (Z < 1.12))
    pur_ = 0.010 * (n_in - 0.5) + 0.006 * (n_to - 0.5)  # püskürtmenin kenarı: neredeyse keskin
    gri = orta(wT * sdT + (1 - wT) * sdS + pur_, 0.0075)
    # Kanat ve yatay kuyruk üstten okunur: zeytin yeşili alanlar (|x|, z)
    OL1 = zx_(egri([(2.323, 0.15), (2.283, -0.05), (2.277, -0.25), (2.31, -0.40), (2.383, -0.55), (2.443, -0.717), (2.45, -0.883), (2.433, -0.983), (2.483, -1.083), (2.583, -1.157), (2.683, -1.19), (2.783, -1.203), (2.883, -1.223), (3.017, -1.26), (3.117, -1.323), (3.217, -1.45), (3.317, -1.617),
                    (3.417, -1.75), (3.517, -1.85), (3.683, -1.927), (3.85, -1.96), (4.017, -1.96), (4.233, -1.943)]) + [(4.6, -1.9), (4.6, 1.0), (2.33, 1.0), (2.34, 0.35)])
    OL2 = zx_(egri([(1.75, 0.64), (1.70, 0.53), (1.633, 0.433), (1.533, 0.373), (1.417, 0.367), (1.283, 0.40), (1.2, 0.467), (1.133, 0.583), (1.067, 0.717), (0.983, 0.85), (0.9, 1.0), (0.7, 1.1)]) + [(0.5, 1.1), (0.5, 1.9), (1.75, 1.9)])
    OL3 = zx_([(1.523, -0.3)] + egri([(1.523, -0.917), (1.583, -0.967), (1.683, -1.033), (1.767, -1.117), (1.85, -1.217), (1.9, -1.317), (1.967, -1.417), (2.05, -1.533)]) + [(2.05, -2.2), (0.5, -2.2), (0.5, -0.3)])
    OR1 = zx_(egri([(0.917, 1.25), (1.05, 1.117), (1.183, 0.967), (1.333, 0.783), (1.45, 0.633), (1.517, 0.5), (1.567, 0.35), (1.607, 0.15), (1.61, 0.017), (1.59, -0.133), (1.57, -0.283), (1.573, -0.517), (1.6, -0.717), (1.643, -0.867), (1.717, -1.0), (1.833, -1.11), (2.017, -1.223), (2.15, -1.31), (2.257, -1.4),
                    (2.367, -1.477), (2.517, -1.523), (2.683, -1.523), (2.79, -1.5), (2.85, -1.477), (2.95, -1.533), (3.083, -1.593), (3.217, -1.623), (3.35, -1.623), (3.483, -1.577), (3.567, -1.483), (3.593, -1.35), (3.567, -1.217), (3.5, -1.117), (3.4, -0.983), (3.343, -0.917), (3.323, -0.833), (3.343, -0.757), (3.367, -0.71)], 2)
              + [(3.5, 0.2), (2.0, 1.9), (0.9, 1.9), (0.9, 1.6)])
    sk1 = uzak_(Yuz(kan & (X > 0) & (PI2 != 6) & (PI2 != 2), Z, A, NY), [OL1, OL2])
    sk2 = uzak_(Yuz(kan & (X > 0) & (PI2 == 6), Z, A, NY), [OL3])
    sk3 = uzak_(Yuz(kan & (X < 0), Z, A, NY), [OR1])
    zk_ = np.where(X < 0, sk3, np.where(PI2 == 6, sk2, sk1))
    gri = np.where(kan, 1 - orta(zk_ + pur_, 0.0075), gri)
    sy_ = uzak_(Yuz(yat & (X > 0), Z, A, NY), [zx_([(0.80, -3.43), (0.70, -3.54), (0.60, -3.64), (0.50, -3.73), (0.42, -3.80), (0.34, -3.87), (0.2, -3.87), (0.2, -3.0), (0.8, -3.0)])])
    gri = np.where(yat, orta(sy_ + pur_, 0.0075), gri)
    gri = np.where(cam & (Z > 1.12) | cit, 0, gri).astype(np.float32)
    # Açık gri alt: yanda düz kenarlı, kanatta ve kuyrukta kenardan döner; askı, yüzgeç, fren ve takım kapakları tümüyle
    G9_AL = [(4.285, -0.321), (3.81, -0.335), (3.377, -0.356), (2.954, -0.3635), (2.7, -0.375), (2.4, -0.385), (2.0, -0.40), (1.7, -0.41), (1.64, -0.41), (1.615, -0.37), (1.6, -0.345), (-0.85, -0.33), (-2.35, -0.31), (-2.8, -0.295), (-3.2, -0.27), (-3.63, -0.241), (-4.08, -0.224)]
    G9_AR = [(4.30, -0.315), (4.1, -0.325), (3.82, -0.34), (2.96, -0.36), (1.7, -0.41), (1.6, -0.345), (-0.85, -0.33), (-2.5, -0.29), (-3.0, -0.265), (-3.6, -0.235), (-4.08, -0.21)]
    agz_ = ic_h & (Z > 2.8)  # hava ağzının dudağının iç yüzü: gövdenin boyası dudaktan döner
    gri = np.where(agz_, 1, gri).astype(np.float32)
    alt = np.where(dis | agz_, orta(Y - np.where(X > 0, g9_ara(Z, G9_AL), g9_ara(Z, G9_AR)) + pur_, 0.006), np.where(kan | yat, np.clip(0.5 - (NY + 0.06 * (n_or - 0.5)) / 0.10, 0, 1), (vent | aski | kapak | fren) * 1.0)).astype(np.float32)
    sol3 = 0.55 * b1 + 0.45 * (n_bu - 0.5) + 0.30 * (n_or - 0.5)  # güneşte solma: öbek öbek
    ak3 = fbm(Z * 1.1 + 3, X * 9 + 5 * YAN, Y * 9, 3).astype(np.float32) - 0.5  # uçuş yönünde ince izler
    ko3 = (g_((0.7, 0.7, 5.5), 83, 3) - 0.5) * (dis | dik)  # gövdede çerçeve çerçeve dik solma kuşakları
    R3 = GRI * (1 + 0.28 * sol3 + 0.13 * ak3 + 0.36 * ko3)[:, None]
    R3 = R3 * gri[:, None] + (ZEY * (1 + 0.32 * sol3 + 0.15 * ak3 + 0.28 * ko3)[:, None]) * (1 - gri)[:, None]
    R3 = R3 * (1 - alt)[:, None] + (ALT * (1 + 0.20 * sol3 + 0.10 * ak3 + 0.22 * ko3)[:, None]) * alt[:, None]
    boya(np.ones(len(X), np.float32), R3)
    # Levhadan levhaya hafif açıklık farkı: kapaklar ayrı günlerde boyanmış
    for yz_, sk_, ton_, _ in KAP:
        if ton_:
            for ad_ in yuz_(yz_):
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + ton_ * 1.5 * orta(sd))[:, None]
    for z1_, z0_, y0_, y1_, t_ in ((3.81, 2.958, 0.108, 0.7, 0.025), (2.958, 1.965, -0.40, 0.305, -0.02), (1.355, 0.146, -0.4, 0.31, 0.02), (0.146, -0.815, 0.0, 0.31, -0.02), (-0.815, -1.295, -0.4, 0.72, 0.025), (-1.295, -2.30, -0.4, 0.5, -0.025), (-2.30, -3.18, 0.05, 0.6, 0.02), (-3.18, -3.625, -0.5, 0.35, -0.02), (-3.625, -4.12, -0.5, 0.35, 0.025), (4.17, 3.81, -0.6, 0.5, -0.02), (4.525, 4.17, -0.2, 0.6, 0.02)):
        K *= (1 + t_ * dis * orta(np.maximum(np.maximum(z0_ - Z, Z - z1_), np.maximum(y0_ - Y, Y - y1_))))[:, None]
    # ---- Koyu parlama önleyici: burnun üstünden ön camın önüne, oradan cam çerçevesinin altında ince şerit
    KOYU3 = lin(0x4F4840)
    G9_KU = [(5.185, 0.194), (4.97, 0.21), (4.815, 0.27), (4.546, 0.342), (4.238, 0.41), (3.93, 0.45), (3.8, 0.4635), (3.69, 0.485), (3.60, 0.505), (2.97, 0.505)]
    # Uç kaportası koyu zeytin; siyah şerit onun üstünde dar sürer
    uc9 = dis * orta(5.180 + 0.027 * np.clip((0.108 - Y) / 0.06, 0, 1) - Z, 0.004)
    boya(uc9 * 0.85, lin(0x5B5C4E) * (1 + 0.3 * sol3 + 0.10 * (n_in - 0.5))[:, None])
    kara = dis * orta(np.where(Z > 5.187, 0.168, g9_ara(Z, G9_KU)) - Y + pur_) * np.where(Z > 5.17, orta(A - 0.055) * orta(Z - 5.235), 1) * orta(2.97 - Z) * np.where(Z < 3.66, orta(Y - 0.537), 1)
    kara = np.maximum(kara, cam * orta(3.690 - Z) * orta(np.abs(Y - 0.575) - 0.05) * (A < 0.23))  # camın önündeki çerçevenin dibi
    # Kokpitin arkasındaki koyu kaporta ve yan levhaları, sırttaki koyu levha
    kap3 = (cam | dis & (A < 0.387) & (NY > 0.5)) * orta(Z - 1.602) * orta(1.108 - Z)
    lev3 = dis * (NY > 0.5) * orta(np.maximum(np.abs(Z + 0.161) - 0.232, np.abs(X - 0.004) - 0.214))
    koy3 = np.clip(np.maximum(np.maximum(kara, kap3), lev3), 0, 1).astype(np.float32)
    boya(koy3, KOYU3 * (1 + 0.42 * sol3 + 0.30 * ak3 + 0.10 * (n_in - 0.5))[:, None])
    # Cam çerçevesi: güneşte açılmış zeytin
    boya(cam * (Z > 1.605) * (1 - kara) * 0.80, lin(0x79775F) * (1 + 0.25 * sol3)[:, None])
    # ---- Dikey kuyruğun ucunda koyu kuşak (içinde açık bölmeler)
    # Arkası geniş, önü dar ve kenarları açık; bölme çizgileri koyu, en arkadaki yatık
    kus = dik * np.where(Z < -4.367, orta(np.abs(Y - 2.0155) - 0.0575), orta(np.abs(Y - 2.0175) - 0.0375))
    boya(dik * (Z >= -4.367) * (Z < -4.17) * orta(np.abs(np.abs(Y - 2.0175) - 0.0475) - 0.007) * 0.45, lin(0x8E8A75) * (1 + 0.3 * sol3)[:, None])
    boya(kus * 0.95, lin(0x534F48) * (1 + 0.4 * sol3 + 0.10 * (n_in - 0.5))[:, None])
    for zs_, w_ in ((np.full(len(X), -4.37, np.float32), 0.007), (np.full(len(X), -4.61, np.float32), 0.004), (-4.785 - (Y - 1.955) * 0.304, 0.004)):
        boya(kus * orta(np.abs(Z - zs_) - w_, 0.003) * 0.8, lin(0x24211C)[None])
    # ---- Kuyruk ağzı: ısıdan renk almış çelik gömlek (üstte mor mavi, altta pembe kahve), içi isli
    gomz = g9_ara(Y, [(p_[0], p_[1]) for p_ in G9_GOM])
    gom = (dis & ~ustk & (Z < -3.9)) * orta(Z - gomz, 0.004)
    gs_ = np.clip((gomz - Z) / 0.42, 0, 1)
    gr_ = renk_(Y + 0.10 * (n_or - 0.5) + 0.05 * b1, [(-0.40, 0x6A5D54), (-0.22, 0x7A685E), (-0.02, 0x806C62), (0.10, 0x857579), (0.20, 0x807A84), (0.33, 0x77747C)])
    gr_ = gr_ * (1.08 - 0.30 * gs_ ** 1.6 + 0.22 * b2 + 0.14 * (fbm(Z * 5, np.arctan2(Y, A) * 5 + YAN, Z * 0 + 2, 3).astype(np.float32) - 0.5))[:, None]
    gr_ = gr_ * (1 - 0.35 * np.exp(-((gomz - Z) / 0.03) ** 2))[:, None]
    boya(gom, gr_)
    boya(ic_h * (Z < 0) * 1.0, lin(0x2B2420) * (1 + 0.4 * b2)[:, None])
    boya(ustk * (NZ2 < -0.7) * (Z < -4.55) * 0.85, lin(0x84877B) * (1 + 0.3 * sol3)[:, None])
    # ---- Hava ağzının içi: dudağın dönüşünden sonra yumuşakça kararır (4 cm sonra kararan kanal duvarı başlar)
    boya((dis | ic_h) * (Z > 2.8) * (Z < 4.33) * (NX * X + NY * (Y + 0.29) < 0.0) * np.clip((4.284 - Z) / 0.045, 0, 1) * 0.8, lin(0x4E4E4B)[None])
    boya((dis | ic_h) * (Z > 4.262) * (Z < 4.33) * (Y < -0.075) * np.clip((g_((26, 26, 26), 91, 2) - 0.60) / 0.05, 0, 1) * 0.45, lin(0xBCC2C6)[None])  # dudakta taş izi
    # Çenenin altındaki koyu levha: ağzın ardından burun takımının yuvasına kadar
    j, sd, _, _ = F['B'].sekil(('c', [(3.955, -0.19), (3.955, 0.19), (3.935, 0.26), (3.865, 0.325), (3.75, 0.356), (3.40, 0.362), (3.115, 0.365), (3.115, -0.365), (3.40, -0.362), (3.75, -0.356), (3.865, -0.325), (3.935, -0.26)]))
    cene = np.zeros(len(X), np.float32)
    cene[F['B'].i[j]] = orta(sd)
    boya(cene * 0.94, lin(0x5C564B) * (1 + 0.35 * sol3 + 0.25 * ak3)[:, None])

    ARMA = np.zeros(len(X), bool)
    for ad_ in ('YL', 'YR'):  # gövde armasının yeri (armayı gölgelendirici çizer)
        ARMA[F[ad_].i[F[ad_].sec(-0.144 - 0.33, -0.144 + 0.33, 0.165 - 0.33, 0.165 + 0.33)]] = True
    ARMA[F['WL'].i[F['WL'].sec(-1.275 - 0.28, -1.275 + 0.28, 3.366 - 0.28, 3.366 + 0.28)]] = True
    # ---- İşaretler, kapak uyarıları ve bakım yazıları (Almanca ve İngilizce; birlik ve numara yok)
    KIRM, AKB, SIYB, SARI, MAVY, BOZY = lin(0xBE322E), lin(0xD0CCC0), lin(0x1D1C1A), lin(0xC8A650), lin(0x2C3550), lin(0x292826)
    yz_r = np.where(X > 0, 0.0, 1.0)

    def kalip(yuz, sk, renk, mix=0.97, asn=0.25, ic=0.0):
        # Boyalı küçük etiket: şekil + solma; perçin başında ve levha kenarında alttaki örtme boya görünür
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk)
            i = a_.i[j]
            bas_i(i, orta(sd + ic) * mix * (1 - asn * asinm[i]), renk * (1 + 0.16 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])

    def bant_(yuz, pts, gen, renk, mix=0.97, asn=0.2, sil=0.12):
        # Boya şeridi: basıldıkça ve silindikçe yer yer açılmış
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=gen + 0.03)
                i = a_.i[j]
                t_ = orta(np.abs(d) - gen / 2) * m * mix * (1 - asn * asinm[i]) * (1 - sil * np.clip((0.55 * n_or[i] + 0.45 * n_in[i] - 0.47) / 0.10, 0, 1))
                bas_i(i, t_, renk * (1 + 0.16 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])

    def yaz_(yuz, u0, u1, v0, h, renk, tohum=0, mix=0.92, eg=0.0, dik_=False):
        # Okunmayacak kadar küçük talimat satırı, eğimli de olabilir; dik_: satır v boyunca gider
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            if dik_:
                j = a_.sec(v0 - h, v0 + h, min(u0, u1), max(u0, u1))
                bo_, en_ = a_.v[j], a_.u[j] - v0
            else:
                pay = abs(eg * (u1 - u0)) / 2
                j = a_.sec(min(u0, u1), max(u0, u1), v0 - h - pay, v0 + h + pay)
                bo_, en_ = a_.u[j], (a_.v[j] - v0 - eg * (a_.u[j] - (u0 + u1) / 2)) * a_.s[j]
            q_ = bo_ / (0.70 * h)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            i = a_.i[j]
            t_ = orta(np.abs(en_) - h / 2, 0.0035) * np.where(q < 0.17, 0.04, 0.55 + 0.45 * q) * (0.8 + 0.2 * np.cos(2 * np.pi * (q_ - hc - 0.5)))
            bas_i(i, t_ * mix * (1 - 0.4 * asinm[i]) * (1 - 0.18 * np.clip((n_or[i] - 0.5) / 0.15, 0, 1)), renk)

    def yazilar(liste):
        # (yüz, z0, z1, üst satırın y'si, satır sayısı, renk, harf boyu[, satır aralığı]): boyları farklı satırlar
        for ad_, z0_, z1_, y0_, sat_, c_9, h_, *ar_ in liste:
            for r_ in range(sat_):
                ks2 = 0.76 + 0.24 * math.sin(r_ * 2.3 + z0_ * 5)
                o_, e_ = (z0_ + z1_) / 2, abs(z1_ - z0_) / 2 * (ks2 if sat_ > 1 else 1)
                yaz_(ad_, o_ - e_, o_ + e_, y0_ - (ar_[0] if ar_ else 1.75 * h_) * r_, h_, c_9, int(abs(z0_) * 31) + r_)
    # Kırmızı kuşaklar: motorun ve yakıtın önündeki kesme yerleri; öndeki kanadın ardında, arkadaki kuyruğun dibinde
    for tab_, gen_ in (([(-0.4, -1.565), (-0.2, -1.570), (0.0, -1.579), (0.1, -1.583), (0.3, -1.585), (0.5, -1.58), (0.6, -1.575), (0.65, -1.583), (0.73, -1.593)], 0.0175),
                       ([(-0.3, -3.053), (-0.1, -3.0505), (0.0, -3.051), (0.1, -3.056), (0.2, -3.058), (0.3, -3.059), (0.4, -3.063), (0.46, -3.065), (0.49, -3.046), (0.51, -3.034), (0.55, -3.042), (0.6, -3.054), (0.7, -3.065), (0.8, -3.071), (0.9, -3.075), (1.0, -3.081), (1.1, -3.083)], 0.0155)):
        boya((dis | vent | dik) * orta(np.abs(Z - g9_ara(Y, tab_)) - gen_, 0.0032) * (1 - 0.22 * asinm) * (1 - 0.10 * np.clip((n_or - 0.5) / 0.12, 0, 1)) * 0.98, KIRM * (1 + 0.16 * (n_bu - 0.5) + 0.10 * (n_or - 0.5))[:, None])

    # ---- Kanat kökü: basma yeri (sarı çerçeveli koyu pürüzlü yüzey), dışında kırmızı çizgi ve çaprazlar
    BAS_ = [(1.040, 0.712), (0.855, 0.926), (-0.130, 0.924), (0.035, 0.712)]
    for ad_ in ('WL', 'WR'):
        a_ = F[ad_]
        for (x0_, z0_), (x1_, z1_), g_9, m_9 in (((0.935, 1.335), (0.935, -0.50), 0.037, 0.98), ((0.935, -0.50), (0.929, -1.07), 0.037, 0.98), ((0.735, 1.50), (0.81, 1.235), 0.036, 0.88), ((0.81, 1.235), (0.935, 0.92), 0.036, 0.96), ((0.935, 1.335), (0.81, 1.235), 0.036, 0.95), ((0.72, 1.06), (0.93, 0.88), 0.028, 0.78), ((0.715, -0.01), (0.94, -0.17), 0.030, 0.97),
                                                 ((0.72, -0.03), (0.81, -0.40), 0.036, 0.97), ((0.81, -0.40), (0.94, -0.93), 0.036, 0.98), ((0.94, -0.21), (0.81, -0.47), 0.036, 0.97), ((0.81, -0.47), (0.715, -0.76), 0.036, 0.98)):
            bant_(ad_, [(z0_, x0_), (z1_, x1_)], g_9, KIRM, m_9)
        j, sd, _, _ = a_.sekil(('c', BAS_))
        i = a_.i[j]
        ic_ = orta(sd)
        # Pürüzlü kaplama: köke doğru ayakkabı iziyle açılmış, pul pul dökülmüş
        dip_ = np.clip((0.86 - A[i]) / 0.14, 0, 1)
        pul9 = np.clip((0.55 * fbm(X[i] * 34, Y[i] * 34, Z[i] * 26, 3).astype(np.float32) + 0.45 * fbm(X[i] * 90, Y[i] * 90, Z[i] * 70, 2).astype(np.float32) - 0.565 + 0.055 * dip_) / 0.03, 0, 1)
        bas_i(i, ic_ * 0.90, lin(0x635E55) * (1 + 0.35 * b2[i] + 0.30 * (fbm(X[i] * 120, Y[i] * 120, Z[i] * 120, 2).astype(np.float32) - 0.5) + 0.10 * dip_)[:, None])
        bas_i(i, ic_ * pul9 * (0.10 + 0.38 * dip_), lin(0x9A9FA6)[None])
        t_ = orta(np.abs(sd + 0.010) - 0.010, 0.0036) * 0.98 * (1 - 0.2 * asinm[i]) * (1 - 0.14 * np.clip((0.5 * n_or[i] + 0.5 * n_in[i] - 0.5) / 0.08, 0, 1))
        bas_i(i, t_, lin(0xD8B838) * (1 + 0.14 * (n_or[i] - 0.5))[:, None])

    # ---- Burnun solu ve sağı: hava alığı uyarısı, kamera yazıları, mandallar, yarıklar, küçük hava ağızları
    for ad_, lev_, x1_, x2_, kc_ in (('YL', [(4.158, -0.187), (3.818, -0.187), (3.818, -0.286), (4.158, -0.286)], ((4.062, -0.208, 0.144, 0.033), (4.064, -0.249, 0.173, 0.031)), ((3.978, 3.818, -0.219), (3.944, 3.859, -0.249)), 4.729),
                                     ('YR', [(4.172, -0.211), (3.821, -0.204), (3.821, -0.302), (4.172, -0.309)], ((3.914, -0.236, 0.140, 0.032), (3.913, -0.277, 0.166, 0.031)), ((4.164, 4.006, -0.244), (4.121, 4.036, -0.272)), 4.552)):
        kalip(ad_, ('c', lev_), AKB, 0.97, 0.2)
        for png_, (z_, y_, w_, h_) in zip(('g91_beware', 'g91_intake'), x1_):
            yazi_(ad_, png_, z_, y_, h_, KIRM, 1.0, w_, 0.0, 0.05)
        for r_, (z0_, z1_, y_) in enumerate(x2_):
            yaz_(ad_, z0_, z1_, y_, 0.015, KIRM, 7 + r_, 0.97)
    # Kamera penceresinin (camı modelde) üstünde kırmızı ve siyah satırlar, altında iki satır; iki sıra üçer yarık
    for ad_, liste_, yar_ in (('YL', ((4.77, 4.69, 0.285, 0.014, KIRM), (4.80, 4.655, 0.263, 0.013, BOZY), (4.78, 4.70, 0.231, 0.014, KIRM), (4.81, 4.67, 0.205, 0.014, BOZY), (4.81, 4.605, 0.023, 0.014, BOZY), (4.88, 4.54, -0.008, 0.016, BOZY)), (3.908, 3.880, 3.851)),
                              ('YR', ((4.505, 4.595, 0.305, 0.014, KIRM), (4.484, 4.625, 0.284, 0.013, BOZY), (4.50, 4.615, 0.258, 0.004, BOZY), (4.517, 4.607, 0.236, 0.014, KIRM), (4.488, 4.634, 0.210, 0.014, BOZY), (4.63, 4.84, 0.012, 0.014, BOZY), (4.55, 4.90, -0.016, 0.016, BOZY)), (3.927, 3.900, 3.870))):
        for z0_, z1_, y_, h_, c_9 in liste_:
            yaz_(ad_, z0_, z1_, y_, h_, c_9, int(y_ * 700) + 40, 0.95)
        for z_ in yar_:
            for y0_, y1_ in ((0.283, 0.325), (0.398, 0.438)):
                kalip(ad_, ('k', z_ - 0.0065, z_ + 0.0065, y0_, y1_, 0.003), lin(0x1A1918), 0.95, 0)
        cerceve(ad_, ('k', 4.670, 4.800, 0.045, 0.170, 0.02) if ad_ == 'YL' else ('k', 4.494, 4.623, 0.046, 0.168, 0.02), 0.006, lin(0x3A3732), 0.7)
    # Mandallar: solda iki dar kara yarık, iki kenarı sıyrık levha; sağda kara lekeler
    for z0_, z1_ in ((4.378, 4.397), (3.973, 4.006)):
        kalip('YL', ('k', z0_, z1_, 0.005, 0.10, 0.004), lin(0x2A2824), 0.88, 0.1)
    for z0_, z1_ in ((4.292, 4.345), (3.905, 3.945)):
        cerceve('YL', ('k', z0_, z1_, 0.005, 0.10, 0.008), 0.008, lin(0xB9AF98), 0.62)
        kalip('YL', ('k', z0_ + 0.010, z1_ - 0.010, 0.018, 0.088, 0.006), lin(0x54504A), 0.5, 0.2)
    # Yan yüzde boya ile verilen delikler: kovan atma yarıkları, üç köşeli hava ağızları, yuvarlak ağız, batık hava alığı
    KAR_ = lin(0x100F0F)
    for sk_ in (('k', 2.028, 2.078, -0.017, 0.167, 0.004), ('k', 1.875, 1.921, -0.220, -0.053, 0.004)):
        kalip('Y', sk_, KAR_, 0.97, 0)
        for ad_ in ('YL', 'YR'):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk_)
            i = a_.i[j]
            bas_i(i, orta(np.abs(sd - 0.005) - 0.005) * np.clip((n_in[i] + 0.5 * n_to[i] - 0.80) / 0.08, 0, 1) * 0.55, lin(0x9A9A90)[None])
            bas_i(i, orta(sd) * np.clip((a_.u[j] - (sk_[1] + 0.036)) / 0.012, 0, 1) * 0.6, lin(0x35332F)[None])  # ön duvar ışık alır

    def ramp_(ad_, uc, ark0, ark1, koyu=0.62, son=0.020):
        # Üç köşeli hava ağzı: ucundan arkaya batan rampa, sonunda kara ağız; ince koyu kenar
        a_ = F[ad_]
        j, sd, _, _ = a_.sekil(('c', [uc, ark0, ark1]))
        i = a_.i[j]
        zb_ = np.interp(a_.v[j], sorted((ark0[1], ark1[1])), [q_[0] for q_ in sorted((ark0, ark1), key=lambda q_: q_[1])])
        t_ = np.clip((uc[0] - a_.u[j]) / np.maximum(uc[0] - zb_, 1e-3), 0, 1)
        bas_i(i, orta(sd) * koyu * t_ ** 1.6, lin(0x24231F)[None])
        bas_i(i, orta(np.abs(sd + 0.002) - 0.002, 0.003) * 0.55 * np.clip(0.3 + t_, 0, 1), lin(0x2A2823)[None])
        bas_i(i, orta(sd) * np.clip((zb_ + son - a_.u[j]) / 0.006, 0, 1) * 0.95, KAR_[None])
    ramp_('YL', (4.112, 0.280), (3.967, 0.318), (3.967, 0.272), 0.80, 0.016)
    ramp_('YR', (4.137, 0.280), (3.990, 0.318), (3.990, 0.277), 0.80, 0.016)
    ramp_('YL', (2.345, 0.458), (2.090, 0.500), (2.088, 0.418), 0.70, 0.028)
    ramp_('YR', (2.365, 0.468), (2.097, 0.510), (2.097, 0.420), 0.70, 0.028)
    for ad_ in ('YL', 'YR'):
        ramp_(ad_, (-2.720, -0.030), (-2.943, 0.014), (-2.943, -0.080), 0.80, 0.022)
    SIYR = lin(0xBDB6A6)  # sıyrılmış kenar: alttaki açık astar
    for p_ in ([(-2.712, -0.034), (-2.722, -0.021), (-2.752, -0.021)], [(-2.712, -0.034), (-2.724, -0.046), (-2.765, -0.053)], [(-2.80, -0.006), (-2.835, -0.003)], [(-2.80, -0.058), (-2.82, -0.063)], [(-2.953, 0.0), (-2.957, -0.065)]):
        serit('YL', p_, 0.0055, SIYR, 0.75, 0.003)
    for p_ in ([(2.403, 0.095), (2.403, 0.06)], [(2.54, -0.085), (2.50, -0.075)], [(2.47, -0.068), (2.43, -0.058)], [(2.40, -0.05), (2.36, -0.04)], [(-1.77, 0.027), (-1.81, 0.017)], [(-1.84, 0.028), (-1.90, 0.064)]):
        serit('YL', p_, 0.0045, SIYR, 0.70, 0.003)
    for p_ in ([(2.36, -0.04), (2.41, -0.055)], [(2.45, -0.06), (2.52, -0.075)], [(2.56, -0.09), (2.60, -0.10)], [(2.70, -0.02), (2.72, -0.035)]):
        serit('YR', p_, 0.0045, SIYR, 0.62, 0.003)
    kalip('YL', ('k', 0.665, 0.688, 0.083, 0.098, 0.004), SIYR, 0.7)
    kalip('YL', ('k', 3.020, 3.045, 0.295, 0.340, 0.006), SIYR, 0.45)
    kalip('DL', ('c', [(-3.195, 0.927), (-3.195, 0.995), (-3.208, 1.002), (-3.235, 0.930)]), lin(0xACACA2), 0.65)
    for z_, y_ in ((-3.53, 0.888), (-3.70, 0.866)):
        kalip('DR', ('k', z_ - 0.012, z_ + 0.012, y_ - 0.006, y_ + 0.006, 0.004), lin(0xACACA2), 0.55)
    kalip('YR', ('d', 1.848, 0.460, 0.030), KAR_, 0.96, 0)
    # Kurtarma okları (solda): gövdedeki kolu gösterir, yazı okun boyunca
    def ok_(ad_, kuy, uc, h, w, bas9, png, egim, yb):
        L = math.hypot(uc[0] - kuy[0], uc[1] - kuy[1])
        tz, ty = (uc[0] - kuy[0]) / L, (uc[1] - kuy[1]) / L
        p_ = lambda s_, t_: (kuy[0] + s_ * tz - t_ * ty, kuy[1] + s_ * ty + t_ * tz)
        b_ = L - bas9
        cg_ = [p_(0, -h / 2), p_(b_, -h / 2), p_(b_, -w / 2), p_(L, 0), p_(b_, w / 2), p_(b_, h / 2), p_(0, h / 2)]
        kalip(ad_, ('c', cg_), SARI, 0.98, 0.15)
        cerceve(ad_, ('c', cg_), 0.005, lin(0x343A50), 0.6)
        m_ = p_(b_ * 0.52, 0)
        yazi_(ad_, png, m_[0], m_[1], h * 0.54, SIYB, 1.0, yb, egim, 0.05)
    ok_('YL', (1.646, 0.427), (1.477, 0.163), 0.060, 0.104, 0.078, 'f104g_notfall', 57.4, 0.165)
    ok_('YL', (1.202, 0.427), (1.375, 0.163), 0.060, 0.104, 0.078, 'f104g_kurtar', -56.8, 0.145)
    kalip('YL', ('d', 1.424, 0.059, 0.040), lin(0xD2AC46), 0.97, 0.2)
    kalip('YL', ('d', 1.424, 0.059, 0.005), SIYB, 0.8, 0)
    # Kara talimat levhası: ince sarı çerçeve, açık yazı
    kalip('YL', ('k', 1.6385, 1.998, -0.008, 0.301, 0.004), lin(0xC9A24A), 0.97, 0.2)
    kalip('YL', ('k', 1.6385, 1.998, -0.008, 0.301, 0.004), lin(0x1E1F20), 0.98, 0.15, 0.007)
    KRE = lin(0xC8B98C)
    for png_, z0_, z1_, y_, h_ in (('g91_kabin1', 1.9625, 1.722, 0.278, 0.025), ('g91_kabin2', 1.9625, 1.737, 0.244, 0.025), ('g91_kabin3', 1.9625, 1.672, 0.095, 0.027)):
        yazi_('YL', png_, (z0_ + z1_) / 2, y_, h_, KRE, 1.0, z0_ - z1_, 0.0, 0.05)
    for z1_, y_, h_ in ((1.7415, 0.199, 0.014), (1.885, 0.180, 0.013), (1.746, 0.146, 0.015), (1.658, 0.050, 0.014), (1.86, 0.033, 0.013), (1.80, 0.0135, 0.013)):
        yaz_('YL', 1.9625, z1_, y_, h_, KRE, int(y_ * 900), 0.95)
    # Sağdaki sarı-kara kurtarma levhası
    cerceve('YR', ('k', 1.6546, 2.016, 0.050, 0.304, 0.004), 0.007, SIYB, 0.75, -0.002)
    kalip('YR', ('k', 1.6546, 2.016, 0.050, 0.304, 0.003), lin(0xD6B450), 0.98, 0.15)
    kalip('YR', ('k', 1.659, 2.012, 0.132, 0.222, 0.003), lin(0x232323), 0.98, 0.15)
    kalip('YR', ('k', 1.824, 1.836, 0.130, 0.224, 0.001), lin(0xD6B450), 0.97, 0.15)
    yazi_('YR', 'f104g_notfall', 1.839, 0.2605, 0.038, SIYB, 1.0, 0.186, 0.0, 0.05)
    yazi_('YR', 'f104g_kurtar', 1.8335, 0.0885, 0.038, SIYB, 1.0, 0.155, 0.0, 0.05)
    for r_ in range(3):
        yaz_('YR', 1.672, 1.814 - 0.03 * (r_ % 2), 0.203 - 0.026 * r_, 0.016, lin(0xC9A440), 51 + r_, 0.9)
        yaz_('YR', 1.846, 2.000 - 0.10 * (r_ == 2), 0.203 - 0.026 * r_, 0.016, lin(0xC9A440), 57 + r_, 0.9)

    def ucgen(ad_, z0_, z1_, y_, zu_, yu_):
        # Fırlatma koltuğu uyarısı: beyaz üçgen, içinde kırmızı üçgen; kenarlarda kırmızı, ortada beyaz küçük yazı
        zo_, yo_ = (z0_ + z1_ + zu_) / 3, (2 * y_ + yu_) / 3
        p_ = lambda k_: [(zo_ + (a_ - zo_) * k_, yo_ + (b_ - yo_) * k_) for a_, b_ in ((z0_, y_), (z1_, y_), (zu_, yu_))]
        kalip(ad_, ('c', p_(1.0)), AKB, 0.95, 0.4)
        kalip(ad_, ('c', p_(0.58)), lin(0xA62A33), 0.95, 0.3)
        yaz_(ad_, zo_ - 0.040, zo_ + 0.040, y_ - 0.013, 0.009, KIRM, 3, 0.8)
        for (a0, b0), (a1, b1_) in ((p_(0.80)[0], p_(0.80)[2]), (p_(0.80)[1], p_(0.80)[2])):
            for t0_, t1_ in ((0.16, 0.30), (0.36, 0.48), (0.54, 0.70), (0.76, 0.86)):
                serit(ad_, [(a0 + (a1 - a0) * t0_, b0 + (b1_ - b0) * t0_), (a0 + (a1 - a0) * t1_, b0 + (b1_ - b0) * t1_)], 0.010, KIRM, 0.65)
        yaz_(ad_, zo_ - 0.032, zo_ + 0.032, yo_ + 0.019, 0.011, AKB, 3, 0.85)
        yaz_(ad_, zo_ - 0.018, zo_ + 0.018, yo_ + 0.003, 0.011, AKB, 5, 0.85)
    ucgen('YL', 2.842, 2.644, 0.494, 2.748, 0.350)
    ucgen('YR', 2.665, 2.867, 0.500, 2.770, 0.354)
    # Yuvarlak yapıştırma ve hava ağzının altındaki yeşil damga (sağda)
    kalip('YR', ('d', 3.466, -0.415, 0.040), lin(0xD6BC50), 0.97, 0.2)
    cerceve('YR', ('d', 3.466, -0.415, 0.040), 0.005, lin(0x8E7B3A), 0.6)
    yaz_('YR', 3.436, 3.496, -0.396, 0.020, KIRM, 3, 1.0)
    kalip('YR', ('c', [(3.466, -0.408), (3.472, -0.420), (3.488, -0.422), (3.476, -0.430), (3.480, -0.446), (3.466, -0.437), (3.452, -0.446), (3.456, -0.430), (3.444, -0.422), (3.460, -0.420)]), lin(0x4A4228), 0.85, 0.1)
    cerceve('YR', ('k', 3.985, 4.160, -0.545, -0.460, 0.042), 0.009, lin(0x2C4A38), 0.92)
    for r_ in range(3):
        yaz_('YR', 4.012 + 0.012 * (r_ != 1), 4.134 - 0.012 * (r_ != 1), -0.482 - 0.022 * r_, 0.013, lin(0x2F4A3A), 60 + r_, 0.85)
    # ---- Orta ve arka gövde: yumurta kapaktaki iki T kol, yakıt levhası, egzoz uyarısı
    for (z0_, y0_), (z1_, y1_), (z2_, y2_), (z3_, y3_) in (((-1.730, 0.197), (-1.676, 0.140), (-1.649, 0.161), (-1.700, 0.110)), ((-1.854, 0.195), (-1.911, 0.138), (-1.892, 0.109), (-1.940, 0.160))):
        for p_, g_9 in (([(z0_, y0_), (z1_, y1_)], 0.020), ([(z2_, y2_), (z3_, y3_)], 0.024)):
            serit('Y', p_, g_9 + 0.006, lin(0x2B2A25), 0.72, 0.003)
        for p_, g_9 in (([(z0_, y0_), (z1_, y1_)], 0.012), ([(z2_, y2_), (z3_, y3_)], 0.015)):
            serit('Y', p_, g_9, lin(0x5E5B49), 0.8, 0.003)
    kalip('YR', ('c', [(-1.822, 0.487), (-1.602, 0.498), (-1.602, 0.420), (-1.822, 0.405)]), AKB, 0.97, 0.2)
    for r_, (z0_, z1_) in enumerate(((-1.80, -1.63), (-1.79, -1.65), (-1.80, -1.62))):
        yaz_('YR', z0_, z1_, 0.476 - 0.0225 * r_, 0.015, lin(0x8E3430), 70 + r_, 0.88, 0.06)
    for ad_, z0_, z1_, y1_, sat9 in (('YL', -3.843, -3.695, 0.172, ((0.155, 0.011), (0.1355, 0.011))), ('YR', -3.834, -3.685, 0.222, ((0.2045, 0.011), (0.183, 0.011)))):
        zo_ = (z0_ + z1_) / 2
        kalip(ad_, ('k', z0_, z1_, y1_ - 0.138, y1_, 0.003), lin(0xC8AC4C), 0.97, 0.2)
        for r_, (y_, h_) in enumerate(sat9):
            yaz_(ad_, zo_ - 0.055 + 0.008 * r_, zo_ + 0.055 - 0.008 * r_, y_, h_, lin(0x9A2A26), 81 + r_, 0.95)
        yazi_(ad_, 'g91_beware', zo_, y1_ - 0.080, 0.028, lin(0x9A2A26), 1.0, 0.118, 0.0, 0.08)
        yazi_(ad_, 'g91_blast', zo_, y1_ - 0.117, 0.024, lin(0x9A2A26), 1.0, 0.126, 0.0, 0.08)
    # ---- Küçük bakım yazıları: solda mavimsi, sağda koyu gri
    yazilar([('YL', 1.867, 1.708, 0.408, 2, MAVY, 0.011), ('YL', 1.867, 1.708, 0.360, 2, MAVY, 0.011), ('YL', 1.49, 1.37, 0.400, 3, MAVY, 0.010), ('YL', 1.47, 1.38, 0.240, 3, MAVY, 0.010, 0.026), ('YL', 1.63, 1.525, -0.015, 2, MAVY, 0.011), ('YL', 1.63, 1.525, -0.070, 2, MAVY, 0.011), ('YL', 1.49, 1.37, -0.050, 2, BOZY, 0.011), ('YL', 1.47, 1.39, -0.105, 2, BOZY, 0.011),
             ('YL', 1.33, 1.14, 0.160, 1, MAVY, 0.012), ('YL', 1.33, 1.17, 0.125, 1, MAVY, 0.012), ('YL', 1.33, 1.23, 0.055, 1, MAVY, 0.012), ('YL', 1.33, 1.18, 0.012, 1, MAVY, 0.012), ('YL', 1.21, 1.02, -0.072, 1, BOZY, 0.013), ('YL', 1.20, 1.06, -0.112, 1, BOZY, 0.012),
             ('YR', 1.53, 1.694, 0.408, 2, BOZY, 0.011), ('YR', 1.53, 1.694, 0.360, 2, BOZY, 0.011), ('YR', 1.86, 1.93, 0.388, 1, BOZY, 0.011), ('YR', 1.86, 1.92, 0.352, 1, BOZY, 0.011), ('YR', 0.944, 1.079, 0.104, 2, BOZY, 0.011), ('YR', 0.944, 1.05, 0.056, 2, BOZY, 0.011), ('YR', 1.146, 1.348, 0.138, 3, BOZY, 0.012), ('YR', 1.146, 1.30, 0.060, 3, BOZY, 0.012),
             ('YL', 0.80, 0.70, 0.118, 2, MAVY, 0.010), ('YR', 0.70, 0.80, 0.118, 2, BOZY, 0.010), ('YL', -1.688, -1.850, 0.343, 1, MAVY, 0.012), ('YL', -1.688, -1.845, 0.324, 1, MAVY, 0.012), ('YL', -1.692, -1.828, 0.307, 1, MAVY, 0.011), ('YL', -1.694, -1.87, 0.274, 1, MAVY, 0.012), ('YL', -1.694, -1.874, 0.254, 1, MAVY, 0.012), ('YL', -1.694, -1.86, 0.234, 1, MAVY, 0.012), ('YL', -1.694, -1.83, 0.217, 1, MAVY, 0.011),
             ('YR', -1.87, -1.70, 0.334, 2, BOZY, 0.011), ('YR', -1.87, -1.70, 0.268, 3, BOZY, 0.011), ('YL', -2.31, -2.46, 0.281, 1, MAVY, 0.014), ('YL', -2.31, -2.53, 0.260, 1, MAVY, 0.013), ('YL', -2.32, -2.42, 0.240, 1, MAVY, 0.004), ('YL', -2.32, -2.46, 0.216, 1, MAVY, 0.014), ('YL', -2.32, -2.54, 0.193, 1, MAVY, 0.013), ('YL', -2.305, -2.52, 0.086, 1, MAVY, 0.012), ('YL', -2.305, -2.525, 0.068, 1, MAVY, 0.012), ('YL', -2.33, -2.43, 0.040, 1, MAVY, 0.004), ('YL', -2.305, -2.53, 0.010, 1, MAVY, 0.012), ('YL', -2.305, -2.525, -0.010, 1, MAVY, 0.012), ('YL', -2.305, -2.455, -0.110, 1, BOZY, 0.015), ('YL', -2.32, -2.405, -0.137, 1, BOZY, 0.004), ('YL', -2.305, -2.455, -0.162, 1, BOZY, 0.015), ('YR', -2.55, -2.33, 0.190, 3, BOZY, 0.012), ('YR', -2.55, -2.35, 0.020, 4, BOZY, 0.012), ('YR', -2.53, -2.33, -0.18, 3, BOZY, 0.011),
             ('YL', -2.03, -2.19, 0.826, 4, MAVY, 0.010, 0.0125), ('YL', -2.06, -2.14, 0.770, 1, MAVY, 0.003), ('YL', -2.02, -2.25, 0.746, 4, MAVY, 0.010, 0.0115), ('YL', -2.37, -2.52, 0.660, 1, MAVY, 0.013), ('YL', -2.41, -2.48, 0.642, 1, MAVY, 0.004), ('YL', -2.36, -2.55, 0.620, 1, MAVY, 0.014), ('YL', -2.76, -2.99, 0.665, 4, MAVY, 0.010, 0.0118), ('YL', -2.79, -2.90, 0.603, 1, MAVY, 0.007), ('YL', -2.74, -2.91, 0.581, 4, MAVY, 0.010, 0.012), ('YL', -3.23, -3.40, 0.632, 3, MAVY, 0.012, 0.0155), ('YL', -3.22, -3.38, 0.574, 3, MAVY, 0.011, 0.0145),
             ('YR', -2.19, -2.03, 0.826, 4, BOZY, 0.010, 0.0125), ('YR', -2.25, -2.02, 0.746, 4, BOZY, 0.010, 0.0115), ('YR', -2.52, -2.37, 0.660, 1, BOZY, 0.013), ('YR', -2.55, -2.36, 0.620, 1, BOZY, 0.014), ('YR', -2.99, -2.76, 0.665, 4, BOZY, 0.010, 0.0118), ('YR', -2.91, -2.74, 0.581, 4, BOZY, 0.010, 0.012), ('YR', -3.40, -3.23, 0.632, 3, BOZY, 0.012, 0.0155), ('YL', -0.52, -0.71, -0.140, 2, BOZY, 0.010, 0.022), ('YR', -0.71, -0.52, -0.140, 2, BOZY, 0.010, 0.022), ('YL', 0.62, 0.40, 0.040, 2, BOZY, 0.011), ('YR', 0.36, 0.56, 0.030, 2, BOZY, 0.011),
             ])
    for v0_, eg_, z0_, z1_, h_ in ((0.5065, 0.135, -2.495, -2.755, 0.011), (0.4925, 0.135, -2.55, -2.70, 0.009), (0.424, 0.247, -2.505, -2.76, 0.012), (0.408, 0.247, -2.52, -2.66, 0.010)):  # yatay kuyruğun kök kaportasında yatık satırlar
        yaz_('YL', z0_, z1_, v0_, h_, MAVY, int(v0_ * 400), 0.85, eg_)
        yaz_('YR', z0_, z1_, v0_, h_, BOZY, int(v0_ * 300), 0.80, eg_)
    for z_ in (-0.615, -1.06):  # kanat kökü kapaklarının dibinde küçük kırmızı işaret
        kalip('Y', ('k', z_ - 0.012, z_ + 0.012, -0.232, -0.214, 0.002), KIRM, 0.8)
    # Sırttaki yazı sütunları
    for x_ in (-0.22, -0.26, -0.30):
        yaz_('T', -1.36, -1.56, x_, 0.012, MAVY, int(-x_ * 300), 0.8)
    yaz_('T', 1.03, 0.91, -0.33, 0.012, BOZY, 5, 0.8)
    for x_ in (0.13, 0.16, 0.19, 0.22):
        for s_ in (1, -1):
            yaz_('T', -3.27, -3.47 + 0.05 * (x_ in (0.16, 0.22)), x_ * s_, 0.011, BOZY, int(x_ * 300), 0.8)
    # Kanat ucunda, dolum kapağında ve menteşede yazılar
    for x_, z0_, z1_, m_9 in ((4.055, -1.625, -1.87, 0.92), (4.081, -1.67, -1.87, 0.85), (4.105, -1.72, -1.82, 0.45), (4.130, -1.55, -1.875, 0.92), (4.155, -1.595, -1.875, 0.92)):
        yaz_('W', z0_, z1_, x_, 0.012, BOZY, int(x_ * 90), m_9)
    for z0_, z1_, a_9 in ((-1.62, -1.72, 3.78), (0.80, 0.68, 1.30), (-0.62, -0.80, 1.40), (-1.28, -1.40, 2.62), (-0.35, -0.47, 1.95)):
        yaz_('WA', z0_ + 0.1, z1_ + 0.05, a_9 + 0.05, 0.011, BOZY, int(a_9 * 57), 0.7)
    for x_, z_ in ((0.62, -3.55), (0.90, -3.80), (1.25, -4.02)):
        yaz_('SS', z_, z_ - 0.12, x_, 0.011, BOZY, int(x_ * 97), 0.7)
    yazilar([('B', 1.40, 1.16, 0.30, 3, BOZY, 0.011), ('B', 0.80, 0.52, -0.14, 3, BOZY, 0.011), ('B', -1.45, -1.70, 0.24, 3, BOZY, 0.011), ('B', -0.95, -1.12, -0.12, 3, BOZY, 0.011), ('B', 3.72, 3.52, 0.10, 3, BOZY, 0.011), ('A', 0.42, 0.22, -0.45, 2, BOZY, 0.011), ('A', -0.45, -0.65, -0.45, 2, BOZY, 0.011), ('F', -0.05, -0.25, 0.30, 2, BOZY, 0.011), ('F', -0.05, -0.25, -0.20, 2, BOZY, 0.011)])
    # ---- Takım kapakları: burnun yan kapaklarında sekiz satır uyarı, ön kapakta iki öbek; tekeri örten kapakta göbek deliği ve dört delik
    for r_, (z0_, z1_, y_, h_, z2_, z3_, y2_) in enumerate(((2.508, 2.441, -0.664, 0.013, 2.115, 2.185, -0.682), (2.514, 2.416, -0.684, 0.014, 2.112, 2.214, -0.7025), (2.595, 2.243, -0.717, 0.017, 2.028, 2.421, -0.730), (2.600, 2.150, -0.7635, 0.018, 2.026, 2.523, -0.776),
                                                           (2.598, 2.177, -0.8105, 0.018, 2.029, 2.491, -0.8295), (2.601, 2.248, -0.8305, 0.018, 2.028, 2.411, -0.855), (2.603, 2.280, -0.877, 0.017, 2.031, 2.384, -0.909), (2.602, 2.255, -0.9015, 0.018, 2.030, 2.413, -0.9355))):
        a_ = F['N']
        for s_, u0_, u1_, v_ in ((1, z0_, z1_, y_), (-1, z2_, z3_, y2_)):
            j = a_.sec(min(u0_, u1_), max(u0_, u1_), v_ - 0.05, v_ + 0.05)
            j = j[X[a_.i[j]] * s_ > 0]
            en_ = a_.v[j] - v_ - 0.042 * (a_.u[j] - (u0_ + u1_) / 2)
            q_ = a_.u[j] / (0.70 * h_)
            hc = np.floor(q_).astype(np.int64)
            q = hash3(hc, hc * 0 + r_ + 20, hc * 0 + 5)
            bas_i(a_.i[j], orta(np.abs(en_) - h_ / 2, 0.0035) * np.where(q < 0.15, 0.04, 0.5 + 0.45 * q) * 0.88, BOZY)
    for y_, x0_, x1_ in ((-0.681, -0.062, 0.133), (-0.698, -0.062, 0.088), (-0.710, -0.062, 0.112), (-0.726, -0.062, 0.103), (-0.897, -0.095, 0.100), (-0.910, -0.095, 0.058), (-0.925, -0.095, 0.079), (-0.941, -0.095, 0.070)):
        yaz_('K', x0_, x1_, y_, 0.0095, BOZY, int(-y_ * 900), 0.9, dik_=True)
    yaz_('K', -0.017, 0.064, -0.749, 0.003, BOZY, 1, 0.8, dik_=True)
    kalip('O', ('d', -0.066, -1.189, 0.026), KAR_, 0.97, 0)
    for dz_, dy_ in ((-0.052, -0.004), (-0.030, 0.052), (0.029, 0.045), (0.052, -0.010)):
        kalip('O', ('d', -0.066 - dz_, -1.189 + dy_, 0.0055), lin(0x262522), 0.9, 0)
    cerceve('Y', ('c', yuv_), 0.008, lin(0x2B2822), 0.62)
    cerceve('Y', ('c', yum_), 0.006, lin(0x2F2C25), 0.50)
    # Kuyruk dibindeki levhanın kalın üst kenarı, gömleğin altındaki çizgi, ekler: görselde en koyu çizgiler
    for yz_ in ('Y', 'D'):
        serit(yz_, [(-3.19, 0.92), (-3.54, 0.873), (-3.78, 0.828), (-4.07, 0.775), (-4.145, 0.77)], 0.0085, lin(0x2C2A25), 0.72, 0.0035)
    serit('Y', [(-4.10, -0.255), (-4.42, -0.205)], 0.010, lin(0x2C2622), 0.72, 0.0035)
    serit('Y', [(4.52, 0.0), (3.81, 0.0)], 0.006, lin(0x33302A), 0.55, 0.0035)
    for s_ in (1, -1):
        serit('B', [(5.18, 0.055 * s_ + 0.008), (4.95, 0.032 * s_ + 0.004), (4.571, 0.0)], 0.0085, lin(0x2E2B26), 0.72, 0.0035)
    serit('DL', [(-4.395, 1.012), (-4.565, 0.967)], 0.016, lin(0x2B2A27), 0.85, 0.004)  # fletnerin itme çubuğu (yalnız solda)
    kalip('D', ('c', ykr_([(-3.845, 1.595), (-3.88, 1.565), (-3.965, 1.652), (-3.93, 1.683)], 0.012)), lin(0x4A4941), 0.55, 0.1)
    # Sırıtan tek vidalar ve burun ucunun cıvataları
    for yz_, z_, v_, r_, g_9 in G9_NOK:
        for ad_ in yuz_(yz_):
            j, sd, _, _ = F[ad_].sekil(('d', z_, v_, r_))
            bas_i(F[ad_].i[j], orta(sd, 0.0035) * g_9, lin(0x2E2B26)[None])
    for x_, y_, z_ in ((-0.072, 0.090, 5.219), (-0.050, 0.055, 5.207), (-0.017, 0.036, 5.201), (0.025, 0.038, 5.201), (0.060, 0.054, 5.201), (0.080, 0.093, 5.213), (0.076, 0.127, 5.225), (-0.069, 0.124, 5.231)):
        boya(dis * orta(np.sqrt((X - x_) ** 2 + (Y - y_) ** 2 + (Z - z_) ** 2) - 0.0065, 0.004) * 0.8, lin(0x26251F)[None])

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
    koyu_b = np.clip(1.0 * (K.sum(-1) < 0.16), 0, 1).astype(np.float32)
    ky_ = 0.22 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, 0.62, np.where(dik, 0.62, np.where(kanU, 0.62, np.where(yat, 0.55, 0.55)))).astype(np.float32)
    boya(np.clip(cek * np.where(dik, 0.11, np.where(gvd, 0.08, np.where(yat, 0.08, 0.06))) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b), KAH * 1.5)
    boya(np.clip(halo * 1.3, 0, 1) * (0.10 + 0.26 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.35)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.12 + 0.18 * lek) * (1 - koyu_b) * kir_g, KAH * 1.3)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.45 * ky_ + 0.30) * (0.78 + 0.45 * n_or), 0, 0.85) * np.where(koyu_b > 0.5, 0.6, 1), KAH * np.where(gvd, 0.62, 0.78)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    acp_ = np.clip((g_((2.2, 2.2, 1.8), 57, 3) - 0.47) / 0.12, 0, 1)  # perçin başları kimi yerde açılmış, kimi yerde kirli
    boya(nk_ * np.clip(np.where(gvd, 0.46, np.where(dik, 0.46, 0.26)) * (0.55 + 0.8 * n_or) * (1 - 0.75 * acp_), 0, 0.9) * np.clip(1 - koyu_b, 0, 1), KAH * 0.85)
    boya(nk_ * 0.26 * acp_ * (1 - alt * 0.6) * (1 - koyu_b) * np.clip((n_or - 0.30) / 0.2, 0, 1), lin(0x908C76)[None])
    boya(nk_ * 0.30 * koyu_b * np.clip((n_or - 0.40) / 0.15, 0, 1), lin(0x86847B)[None])

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, kapakların altından incelen izler, karında yağ
    sm_ = np.zeros(len(X), np.float32)
    for z0_, gu_ in ((4.525, 0.7), (4.42, 0.6), (4.17, 0.9), (3.81, 1.0), (2.958, 1.0), (1.64, 0.8), (1.53, 0.7), (1.355, 0.8), (0.146, 0.8), (-0.815, 0.8), (-1.295, 1.0), (-2.30, 1.0), (-3.625, 0.7), (-4.10, 0.9)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
    sm_ = 0.8 * sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    boya(0.20 * sm_ * dis, lin(0x3F3A31)[None])
    d1 = fbm(Z * 34.0 + 2 * YAN, Y * 1.1 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 83.0 + 7 * YAN, Y * 1.9 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = 0.62 * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * dis * np.clip(1 - np.abs(NY) * 0.6, 0, 1)
    K = K * (1 - (0.070 * dus)[:, None] * np.array([0.95, 1.0, 1.08], np.float32))
    ak_ = np.clip((0.55 * fbm(Z * 64, Y * 1.3, YAN * 5 + 3, 3).astype(np.float32) + 0.45 * fbm(Z * 9 + 4, Y * 0.8, YAN * 3 + 7, 2).astype(np.float32) - 0.49) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.01, 4.30, 4.39, 0.16), (0.01, 3.91, 4.0, 0.2), (0.30, 1.65, 2.9, 0.30), (-0.01, 2.0, 2.1, 0.26), (-0.21, 1.86, 1.93, 0.16), (0.41, 2.04, 2.36, 0.26), (-0.01, 0.62, 0.86, 0.2), (0.31, -1.29, 0.14, 0.30), (0.02, -1.98, -1.62, 0.26), (0.05, -3.17, -2.31, 0.28), (0.23, -1.30, 1.30, 0.22),
                               (0.50, -3.1, -1.9, 0.30), (0.03, -3.85, -3.69, 0.2), (-0.06, -2.84, -2.60, 0.2), (0.105, 2.97, 3.80, 0.22), (0.0, 4.18, 4.88, 0.12), (0.44, 1.81, 1.88, 0.35), (0.31, -4.09, -3.2, 0.26)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.05, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.03, 0, 1) * np.clip((z1_ - Z) / 0.03, 0, 1))
    boya(0.17 * sz_ * ak_ * dis * (np.abs(NX) > 0.25) * (1 - 0.8 * ARMA), lin(0x39342B)[None])
    # Sağda mandalların çevresinde koyu bulaşık, topların ağzında is
    for z0_, y0_, rz_, ry_, gu_, s_ in ((4.305, 0.020, 0.014, 0.030, 1.0, -1), (4.335, 0.060, 0.016, 0.018, 0.9, -1), (4.365, 0.025, 0.018, 0.022, 0.8, -1), (4.15, 0.047, 0.018, 0.018, 0.7, -1), (3.86, 0.040, 0.014, 0.022, 0.9, -1), (3.885, 0.005, 0.026, 0.014, 1.0, -1), (3.935, 0.050, 0.014, 0.022, 0.8, -1), (4.345, 0.04, 0.05, 0.05, 0.18, 1), (3.96, 0.04, 0.05, 0.05, 0.18, 1), (3.89, -0.087, 0.024, 0.024, 1.0, -1), (3.90, -0.10, 0.05, 0.035, 0.25, 1), (0.746, 0.089, 0.15, 0.14, 0.30, 1), (0.746, 0.089, 0.14, 0.13, 0.16, -1), (2.05, 0.45, 0.05, 0.05, 0.22, -1), (4.02, -0.16, 0.10, 0.03, 0.25, 1), (4.02, -0.16, 0.10, 0.03, 0.25, -1), (3.55, -0.10, 0.25, 0.05, 0.18, -1), (3.55, -0.10, 0.25, 0.05, 0.18, 1)):
        boya(dis * (X * s_ > 0) * gu_ * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * np.clip(0.15 + 2.4 * (0.6 * n_in + 0.4 * n_or - 0.36), 0, 1.1), lin(0x25231F)[None])
    # Batık hava ağızlarının ardında kahve iz, kuyruk ağzının önünde sıcak is
    for z0_, y0_, bo_, ge_, gu_ in ((-3.235, -0.03, 0.55, 0.045, 0.40), (-2.12, 0.18, 0.18, 0.04, 0.30), (-3.27, 0.165, 0.30, 0.04, 0.30), (-1.55, -0.03, 0.20, 0.05, 0.35), (1.872, -0.135, 0.36, 0.085, 0.55), (2.024, 0.075, 0.20, 0.075, 0.25), (0.65, 0.08, 0.20, 0.022, 0.50), (0.65, 0.018, 0.42, 0.018, 0.45)):
        ge = z0_ - Z
        boya(dis * (np.abs(NX) > 0.2) * gu_ * np.clip(ge / 0.02, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.exp(-((Y - y0_ + 0.04 * ge) / (ge_ + 0.06 * np.clip(ge, 0, 1))) ** 2) * np.clip(0.3 + 1.6 * (fbm(Y * 34, Z * 1.4, YAN * 3 + 5, 3).astype(np.float32) - 0.32), 0, 1), lin(0x3E352A)[None])
    for p_ in ([(-3.76, 0.105), (-3.99, 0.100)], [(-3.76, -0.057), (-3.97, -0.062)]):
        serit('YL', p_, 0.007, lin(0x3E3A30), 0.42, 0.006)
    # Sırtta çerçeve hizalarında enine koyu bantlar, uzun dikişlerin dibinde kir, ortada sürtünme
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((0.775, 0.05, 0.7), (0.12, 0.05, 0.6), (-0.43, 0.05, 0.6), (-0.82, 0.05, 0.5), (-1.30, 0.05, 0.9), (-1.95, 0.06, 0.5), (-2.31, 0.05, 0.8), (-3.19, 0.05, 0.8), (-4.05, 0.05, 0.7), (1.05, 0.06, 0.4)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = 0.55 * bant * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1))
    K = K * (1 - (0.30 * bant)[:, None] * np.array([0.94, 1.0, 1.08], np.float32))
    uzn = dis * (NY > 0.5) * (Z < 1.5) * (Z > -2.35) * np.maximum(np.exp(-((X - 0.40) / 0.026) ** 2), np.exp(-((X + 0.38) / 0.026) ** 2))
    boya(np.clip(0.30 * uzn * (0.2 + 1.2 * n_or), 0, 0.45), lin(0x37332B)[None])
    uzs = dis * ~ustk * (Z < -1.35) * (Z > -4.0) * np.exp(-(np.abs(Y - g9_ara(Z, [(-1.4, 0.655), (-1.9, 0.607), (-2.3, 0.545), (-3.2, 0.497), (-4.0, 0.33)])) / 0.028) ** 1.6) * (np.abs(NX) < 0.97)
    boya(np.clip(0.26 * uzs * (0.2 + 1.2 * n_or), 0, 0.4), lin(0x37332B)[None])
    # Karın: silme bulutları, yağ ve hidrolik izleri (takım yuvalarının ardında), hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = (dis | vent | fren) * np.clip((g9_ara(Z, [(9, -0.36), (3, -0.38), (-1, -0.36), (-3, -0.30), (-5.5, -0.22)]) - Y) / 0.22, 0, 1) * alt
    boya(altm * (0.08 + 0.30 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)), lin(0x6A6255)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((1.86, 0.30, 1.3, 0.42), (-0.24, 0.40, 1.2, 0.34), (-0.70, 0.45, 1.6, 0.50), (-2.32, 0.40, 1.5, 0.42)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3A3026)[None])
    boya((fren | kapak | aski | vent) * 0.30 * np.clip((fbm(X * 3, Y * 5, Z * 1.6 + 2, 4).astype(np.float32) - 0.44) / 0.2, 0, 1), lin(0x5B5448)[None])
    boya(aski * 0.34 * np.clip((fbm(Z * 2.2, Y * 20, YAN * 3 + 2, 3).astype(np.float32) - 0.47) / 0.12, 0, 1), lin(0x5A4B38)[None])
    # Büyük teker kapağının üstü gölgeli kirli, karalanmış çizikler
    boya(kapo * np.clip((Y + 0.93) / 0.10, 0, 1) * 0.30, lin(0x4A4B4E)[None])
    cz9 = np.clip((np.maximum(fbm(Z * 40, Y * 5, X * 0 + 3, 2), fbm((Z + Y) * 30, (Z - Y) * 4, X * 0 + 9, 2)).astype(np.float32) - 0.70) / 0.05, 0, 1) * np.clip((g_((3, 5, 5), 51, 2) - 0.45) / 0.1, 0, 1)
    boya((kapak | fren) * cz9 * 0.07, lin(0x4E4C46)[None])
    # ---- Kanat: menteşenin ve kirişlerin ardında kahve akıntılar, uçuş yönünde ince izler, çitin ardında kir
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (np.where(kanA, 0.03, 0.050) * iz3 * (kan | yat))[:, None] * np.array([0.92, 1.0, 1.12], np.float32))
    # Görselde akıntı yalnız flapla kanatçığın menteşesinden çıkar: tek tek, ince ve soluk; kirişlerin ardında yok
    men9 = np.where(A < 2.257, -0.427 - 0.597 * (A - 0.854), -1.184 - 0.672 * (A - 2.472))  # flap ve kanatçığın ön kenarı (modelden)
    ter9 = fbm(A * 30 + 11 * YAN, Z * 0.7, Z * 0 + 29, 3).astype(np.float32)
    ter8 = fbm(A * 11 + 5 * YAN, Z * 0.4, Z * 0 + 37, 3).astype(np.float32)
    ge = men9 - Z
    kah9 = np.zeros(len(X), np.float32)
    for a0_, gn_, bo_, gu_ in ((1.185, 0.013, 0.24, 0.62), (1.52, 0.025, 0.10, 0.25), (2.42, 0.016, 0.20, 0.35), (2.66, 0.018, 0.55, 0.62), (2.79, 0.009, 0.24, 0.80), (2.93, 0.010, 0.22, 0.36), (3.01, 0.022, 0.17, 0.46), (3.07, 0.020, 0.17, 0.42), (3.15, 0.013, 0.28, 0.50), (3.34, 0.060, 0.18, 0.26), (3.585, 0.011, 0.22, 0.85), (3.80, 0.040, 0.12, 0.22), (4.02, 0.024, 0.16, 0.46)):
        kah9 = np.maximum(kah9, gu_ * np.exp(-(np.abs(A - a0_ + 0.012 * (ter8 - 0.5)) / gn_) ** 1.7) * np.clip(1 - ge / (bo_ * (0.8 + 0.5 * np.clip(ter9, 0, 1))), 0, 1) ** 0.8)
    kah9 = np.maximum(kah9, 0.24 * np.exp(-(np.clip(ge, 0, 1) / 0.055) ** 1.4) * (0.35 + 1.0 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.36) / 0.25, 0, 1))) * np.clip(ge / 0.006, 0, 1)
    boya(kanU * np.clip(0.62 * kah9, 0, 0.6) * (A < 4.15), lin(0x54442F)[None])
    for a0_, r_ in ((1.185, 0.016), (3.585, 0.015), (1.57, 0.012)):  # menteşenin yağlı yerleri
        boya(kanU * 0.6 * np.exp(-((A - a0_) / r_) ** 2 - (np.clip(ge - 0.012, -1, 1) / (r_ * 1.5)) ** 2), lin(0x33291C)[None])
    boya(kanA * np.clip(0.22 * kah9, 0, 0.3), lin(0x54452F)[None])
    for a0_, z0_, bo_, gu_ in ((1.17, 0.76, 0.42, 0.42), (3.90, -1.825, 0.26, 0.55), (4.08, -1.40, 0.60, 0.40), (2.72, -0.42, 0.5, 0.20)):  # dolum kapakları, pitotun kaportası, çitin dibi
        ge = z0_ - Z
        boya(kanU * gu_ * np.exp(-(np.abs(A - a0_) / (0.035 + 0.05 * np.clip(ge, 0, 1))) ** 1.6) * np.clip(ge / 0.03, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.clip((ter9 - 0.40) / 0.14, 0, 1), lin(0x3A3022)[None])
    bk_ = np.clip((g_((1.9, 1.9, 1.5), 47, 4) - 0.47) / 0.2, 0, 1)
    boya((kanU | yat & ust) * bk_ * 0.10, lin(0x45423A)[None])
    boya(kanU * 0.20 * (A < 1.05) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.44) / 0.2, 0, 1), lin(0x4F4B42)[None])
    # Yatay kuyruk: dümenin menteşesinden geriye kahve akıntı
    ge = -3.846 - 0.590 * (A - 0.36) - Z
    te8 = fbm(A * 92 + 5 * YAN, Z * 0.9, Z * 0 + 31, 3).astype(np.float32)
    kah8 = np.clip(ge / 0.03, 0, 1) * np.clip(1 - ge / (0.26 * (0.25 + 1.3 * np.clip(te8, 0, 1))), 0, 1) * np.clip((0.55 * te8 + 0.45 * ter8 - 0.50) / 0.10, 0, 1)
    boya(yat * ust * np.clip(0.34 * np.maximum(kah8, 0.4 * np.exp(-(np.abs(ge - 0.004) / 0.018) ** 1.3)), 0, 0.30), lin(0x4A3C2A)[None])
    # Dikey kuyruk: yatık kir izleri, menteşede ve dibinde koyuluk
    kd2 = dik * np.clip((fbm((Z + 0.9 * Y) * 9, Y * 1.1, YAN * 3 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.09 * kd2)[:, None] * np.array([0.92, 1.0, 1.12], np.float32))
    ge = -4.156 - 0.5135 * (Y - 0.711) - Z
    for z_, y_, r_, bo_, g_9, s_ in ((-4.785, 1.905, 0.013, 0.09, 0.75, 0), (-4.73, 1.80, 0.013, 0.08, 0.75, 0), (-4.54, 1.39, 0.028, 0.05, 0.28, 1), (-4.60, 1.52, 0.030, 0.05, 0.24, 1)):  # dümenin üst menteşeleri, elle bulaşmış yerler
        d_ = np.where(Z > z_, z_ - Z, np.clip(z_ - Z - bo_, 0, 1))
        boya(dik * ((s_ == 0) | (X * s_ > 0)) * g_9 * np.exp(-(d_ / r_) ** 2 - ((Y - y_ + 0.15 * np.clip(z_ - Z, 0, 0.1)) / r_) ** 2) * np.clip(1 - np.clip(z_ - Z, 0, 1) / (bo_ + 0.03), 0, 1), lin(0x2B2720)[None])
    boya(dik * 0.26 * np.exp(-(np.abs(ge) / 0.022) ** 1.4) * np.clip((n_or - 0.28) / 0.25, 0, 1), lin(0x2F2A21)[None])
    boya(dik * 0.24 * np.clip(ge / 0.01, 0, 1) * np.clip(1 - ge / 0.30, 0, 1) * np.clip((fbm(Z * 1.2, Y * 24, YAN * 2 + 3, 3).astype(np.float32) - 0.49) / 0.1, 0, 1), lin(0x3A3022)[None])
    boya((dik * np.clip((g9_ara(Z, G9_FKG) + 0.10 - Y) / 0.10, 0, 1) + ustk * (Z < -3.0) * 0.8) * 0.24 * np.clip((n_or - 0.33) / 0.25, 0, 1), lin(0x3A352A)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.13 * cx_)[:, None]
    # ---- Dökülme: hücum kenarlarında, kapak köşelerinde ve basılan yerlerde alttaki açık astar görünür; dikişler boydan boya değil öbek öbek
    on3 = np.where(dik, g9_ara(Y, [(0.965, -2.95), (1.06, -3.18), (1.30, -3.42), (2.32, -4.67)]) - Z, np.where(kan, g9_le(A) - Z, np.where(yat, np.interp(A, TR[:, 0], TR[:, 2]) - Z, 9))).astype(np.float32)
    pu3 = 0.55 * g_((15, 15, 15), 71, 4) + 0.45 * g_((60, 60, 60), 77, 3)
    as3 = np.clip((pu3 - 0.545 - 5.0 * np.clip(on3 - 0.004, 0, 1)) / 0.035, 0, 1) * (on3 < 0.03)
    boya(np.clip(0.16 * as3, 0, 1), lin(0x9B9C96) * (1 + 0.3 * b2)[:, None])
    hx_ = 0.55 * g_((30, 30, 30), 5) + 0.45 * g_((95, 95, 95), 6, 2) + 0.16 * (g_((2.6, 2.6, 2.6), 89, 2) - 0.5)
    obek = np.clip((g_((1.9, 1.9, 1.9), 131, 2) - 0.54) / 0.08, 0, 1)
    yer3 = np.zeros(len(X), np.float32)  # görsellerde dökük duran yerler (yan, z, y, yarıçap, güç)
    for s_, z0_, y0_, r_, gu_ in ((1, 2.45, 0.02, 0.16, 0.10), (1, 2.66, -0.10, 0.10, 0.10), (1, 2.06, 0.51, 0.10, 0.12), (1, 1.88, -0.13, 0.07, 0.12), (1, -1.66, 0.34, 0.05, 0.14), (1, -1.90, 0.34, 0.05, 0.14), (1, -1.80, 0.04, 0.10, 0.12), (1, 3.55, 0.20, 0.12, 0.08), (1, 1.30, 0.30, 0.20, 0.05), (-1, 2.3, 0.02, 0.12, 0.08), (-1, 2.06, 0.42, 0.08, 0.10), (-1, 3.15, 0.55, 0.12, 0.08),
                                  (-1, 1.90, -0.13, 0.07, 0.12), (-1, 4.05, 0.10, 0.12, 0.06), (1, 0.10, 0.60, 0.25, 0.05), (-1, 0.10, 0.60, 0.25, 0.05)):
        yer3 = np.maximum(yer3, gu_ * dis * (X * s_ > 0) * np.exp(-((Z - z0_) ** 2 + (Y - y0_) ** 2) / r_ ** 2))
    dok = (hx_ > 0.800 + 0.10 * (koyu_b > 0.4) - yer3 - (0.05 * obek - 0.03 * (1 - obek)) * np.clip(cv * 1.4, 0, 1) - 0.05 * np.clip(ken, 0, 1) - 0.02 * dis * (NY > 0.8)) * (1 - ic_h) * (1 - gom)
    boya(dok * 0.42, lin(0xAAA99F) * (1 + 0.2 * b2)[:, None])

    # Parça aralarının iç yüzleri (kanat-flap, kuyruk-dümen): koyuca; kapkara olunca uzaktan kesik çizgi oluyor
    ARALIK = (kan & ((np.isin(PI2, (2, 6)) & (NZ2 > 0.3)) | ((PI2 == 1) & (NZ2 < -0.5) & (Z > g9_le(A) - g9_ve(A) + 0.10)))) | (yat & (((PI2 == 3) & (NZ2 > 0.3)) | ((PI2 == 1) & (NZ2 < -0.5) & (A < 1.62)))) | (dik & (((PI2 == 4) & (NZ2 > 0.3)) | ((PI2 == 1) & (NZ2 < -0.5) & (Y < 1.96))))
    K = K * np.where(ARALIK, 0.70, 1)[:, None]
    PAY1 = np.ones(len(X), np.float32)  # hepsi boya (mat gölgelendirici metal payını okumaz)
    KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.8 * np.clip(kah9 * kan, 0, 1) + 0.5 * np.clip(halo * 2.2, 0, 1) * lek, 0, 1)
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
    # ---- Parlaklık: yarı mat örtme. Pürüz = 0,9 - 0,85 G: G ~0,4 yumuşak ışık verir (görsellerde güneşli yanda geniş, yumuşak parlama)
    g1 = 0.410 + 0.15 * b1 + 0.10 * b2 + 0.10 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    g1 = g1 + 0.050 * (dis | dik | cam) * (1 - alt) + 0.02 * alt
    g1 = g1 * (1 - koy3) + (0.34 + 0.12 * b1 + 0.08 * (n_or - 0.5)) * koy3
    basy = np.zeros(len(X), np.float32)
    for ad_ in ('WL', 'WR'):
        j, sd, _, _ = F[ad_].sekil(('c', BAS_))
        basy[F[ad_].i[j]] = orta(sd + 0.027)
    g1 = g1 * (1 - basy) + 0.14 * basy
    g1 = g1 * (1 - gom) + (0.50 + 0.16 * b1 + 0.14 * b2 - 0.12 * gs_) * gom
    g1 = g1 * (1 - 0.42 * KIR1)
    g1 = np.where(ic_h, 0.14, np.where(ARALIK, 0.6 * g1, g1))
    g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
    G9_PARLAK, G9_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
    print('PARLAKLIK ortanca gövde', round(float(np.median(g1[dis])), 3), 'kanat', round(float(np.median(g1[kan])), 3), 'hepsi', round(float(np.median(g1)), 3))
    for ad_, m_ in (('gri', dis & (gri > 0.9) & (alt < 0.1)), ('zeytin', dis & (gri < 0.1) & (alt < 0.1) & (koy3 < 0.1)), ('alt', dis & (alt > 0.9)), ('kanat gri', kanU & (gri > 0.9)), ('kanat zeytin', kanU & (gri < 0.1)), ('koyu', koy3 > 0.9), ('gömlek', gom > 0.9)):
        if not m_.any():
            continue  # 4K karosunda o bölge hiç olmayabilir
        q_ = np.clip(np.median(K[m_], 0), 0, 1)
        print('RENK', ad_, [int(round(255 * (1.055 * c_9 ** (1 / 2.4) - 0.055 if c_9 > 0.0031308 else 12.92 * c_9))) for c_9 in q_.tolist()], int(m_.sum()))

    # Gölge adımının maskeleri burada hazırlanır: o adımda doku.py'nin kendi X/Y/Z haritaları aynı adlardadır
    kp2 = np.zeros((TEX * TEX,), np.float32)
    kp2[ci2] = np.maximum(np.maximum(gov * np.clip((-0.50 - Y) / 0.08, 0, 1) * (A < 0.40) * np.clip((3.20 - Z) / 0.10, 0, 1) * np.clip((Z - 1.78) / 0.10, 0, 1), (kanA | gov & (NY < -0.3)) * np.clip((A - 0.40) / 0.12, 0, 1) * np.clip((1.80 - A) / 0.12, 0, 1) * np.clip((0.55 - Z) / 0.12, 0, 1) * np.clip((Z + 0.50) / 0.12, 0, 1)), (kapak | fren) * 1.0)
    ara_ = np.zeros((TEX * TEX,), np.float32)
    ara_[ci2] = ARALIK
    G9_KP, G9_ARA = kp2.reshape(TEX, TEX), ara_.reshape(TEX, TEX)

if ADIM == 'parlaklik':
    spec, PAINT2 = G9_PARLAK, G9_BOYA
if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    # Takım kapakları açık pişer: kapalıyken gövdeyle ve kanat altıyla bir olan yüzlerde, yuvaların çevresinde gölge tutulmaz
    a_ = np.maximum(a_, 0.94 * G9_KP)
    a_ = np.maximum(a_, 0.36 * G9_ARA)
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
