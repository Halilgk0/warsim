# F-100D'nin kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla beş yerde çalıştırır (ADIM: uv, bolge, dikis,
# boya, parlaklik);
# değişkenler doku.py ile ortaktır. D: hava girişi dudağından uzaklık (m, z = 7,6 − D), y: lüle ekseninden yükseklik, +x sol kanat.
# Dikişler uçuş el kitabının çiziminden, kapak ve yazı yerleri fotoğraflardan. Birlik, filo ve pilot işareti yoktur.
if ADIM == 'bolge':
    # Yatay kuyruk bütünüyle hareketli (elev): genel kuralın yatay kuyruk saydığı şerit arka gövdenin alt köşesidir. Dikey kuyruk sırtın
    # üstünden başlar. Kanadın önündeki yakıt alma borusu gövde sayılmaz (servis yazısı boruya da düşüyordu)
    _yt = np.interp(z, HZ[:, 0], HZ[:, 2])
    tailplane = np.zeros_like(solid)
    fin = solid & (z < -1.94) & (ax < 0.24) & (y > _yt + 0.012) & ((z > -5.43) | (y > 0.72))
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
    (0, 12.24, 12.42, -0.14, 0.03), (0, 1.3, 1.62, 0.3, 0.42), (0, 3.02, 3.24, 0.18, 0.27), (0, 11.62, 11.95, 0.1, 0.42), (0, 3.4, 3.55, -0.245, -0.126),
]
# Isınmış levhaların alüminyuma göre koyuluğu ve sıcak tonu: sıcak bölme, en arkadaki halka
F1_ISI, F1_HALKA = np.array([0.79, 0.68, 0.535], np.float32), np.array([0.92, 0.86, 0.78], np.float32)
# Kabarık dar kapaklar (uçları yuvarlak, dik): (D, y0, y1, en, kabarıklık)
F1_HAP = [(1.162, 0.055, 0.257, 0.034, 0.0035), (2.01, 0.04, 0.24, 0.034, 0.0035), (4.15, 0.05, 0.2, 0.036, 0.0012), (4.4, 0.05, 0.2, 0.036, 0.0012)]


def f1_hap(D_, y_, h_):
    # Kapağın kenarına uzaklık (içeride artı)
    d0, y0, y1, en_, _ = h_
    return en_ / 2 - np.hypot(D_ - d0, np.maximum(np.abs(y_ - (y0 + y1) / 2) - (y1 - y0 - en_) / 2, 0))


def f1_oluk(D_, y_, ax_, yn_, ny_):
    # Top oluğu: önde yüzeyle bir, namlunun bulunduğu arkada derin. Dönen: içindelik (kenardan m), 0 ön – 1 arka, enine −1 alt – 1 üst kenar
    e_, v_ = np.full_like(D_, -9.0), np.zeros_like(D_)
    hh = np.interp(D_, [1.62, 1.85, 2.385], [0.03, 0.043, 0.05])
    for v, yer in (((y_ - np.interp(D_, [1.62, 2.385], [-0.41, -0.438])) * 1.2, (yn_ > 0.3) & (y_ < -0.3)), (ax_ - 0.325, ny_ < -0.55)):
        a = np.abs(v) - (hh - 0.036)
        b = np.abs(D_ - 2.0025) - (0.3825 - 0.036)
        e = np.where(yer, 0.036 - np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - np.minimum(np.maximum(a, b), 0), -9.0)
        v_ = np.where(e > e_, v / hh, v_)
        e_ = np.maximum(e_, e)
    return e_, np.clip((D_ - 1.62) / 0.765, 0, 1), np.clip(v_, -1, 1)


# Yuvarlak kapaklar: (yan, D, y, yarıçap)
F1_YUVAR = [(1, 6.4, 0.12, 0.07), (-1, 6.41, 0.142, 0.07), (-1, 5.93, 0.154, 0.106), (-1, 5.93, 0.356, 0.07), (-1, 5.48, 0.152, 0.07), (0, 10.0, 0.09, 0.09), (-1, 7.25, 0.62, 0.04), (-1, 3.4, -0.1, 0.07), (0, 5.72, 0.36, 0.05)]

if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kaplaması silindir gibi açılır, uzun adalar gerçek birleşim
    # yerlerinden bölünür (kareye sığsın), başka parçanın içinde kalan yüzler ve az görünen iç yüzler küçülür. Görünen yüzün pikseli
    # 9,2 mm'den ~7 mm'ye iner; sağ kanadın hareketli parçaları soldakinin dokusunu paylaşır (üzerlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')
    f1_h = np.array(META['hull'], np.float64)
    f1_h = f1_h[np.argsort(f1_h[:, 0])]

    def f1_yuz(me):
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

    def f1_parcalar(tri, nv):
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

    F1Y = {o.name: f1_yuz(o.data) for o in objs}
    agac = BVHTree.FromPolygons([tuple(v) for v in F1Y['solid'][0].reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(F1Y['solid'][0]))])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def f1_acik(P, c, nn):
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
        P, c, nn, A, tri = F1Y[o.name]
        D_, axc = 7.6 - P[:, :, 2].max(1), np.abs(c[:, 0])  # bir dörtgenin iki üçgeni aynı sınıfta kalsın: köşelerin en önü
        acik = f1_acik(P, c, nn)
        ag = np.ones(len(A))
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = f1_parcalar(tri, len(me.vertices))
            idler, alan = np.unique(pk_), None
            alan = np.array([A[pk_ == i].sum() for i in idler])
            gv = pk_ == idler[np.argmax(alan)]
            # Gövde: iç yüz (hava kanalı, egzoz halkası), üstte sırt, altta karın, iki yanda yan levha; boyuna üç bölüm
            ic_f = (nn[:, 0] * c[:, 0] + nn[:, 1] * c[:, 1]) < 0
            wy = np.interp(P[:, :, 2], f1_h[:, 0], f1_h[:, 4])
            aci = np.degrees(np.arctan2(P[:, :, 1] - wy, np.abs(P[:, :, 0])))
            bol = np.digitize(D_, [5.2, 9.5])
            ust_f = np.where(D_ > 1.6, (P[:, :, 1] - f1_cizgi(7.6 - P[:, :, 2], F1_SIRT)).min(1) > -0.03, aci.min(1) > 60)
            aci = aci.min(1)
            yer = np.where(ust_f, 0, np.where(aci < -44, 1, np.where(c[:, 0] > 0, 2, 3)))
            yer = np.where(ic_f, np.where(D_ < 0.8, 4, 6) + (c[:, 0] > 0), yer)
            harita = np.where(gv, 1 + yer + 10 * bol * (yer < 4), 0)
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
            sinif = np.where(gv, harita, 60 + (axc > 3.0) * 1)
            ag = np.where(gv, np.select([yer == 0, yer == 1, yer < 4, yer < 6], [1.0, 0.92, 1.14, 0.7], 0.35), np.where(axc > 1.0, np.where(nn[:, 1] > 0, 1.0, 0.86), 1.0))
            kuy_ = ~gv & (axc < 0.2) & (c[:, 1] > 0.6)
            ag = np.where(kuy_, 1.08, ag)
            # Yarık yuvası (yarık kapalıyken görünmez): kanadın önündeki dar parça
            yuva = np.isin(pk_, idler[(alan > 2.5) & (alan < 4)]) & (axc > 1.4)
            ag = np.where(yuva, 0.5, ag)
            ag = np.where(acik < 0.04, 0.18, np.where(acik < 0.14, np.minimum(ag, 0.6), ag))
            sinif = sinif + 100 * (acik < 0.04)
        else:
            alt_y = nn[:, 1] < 0
            ag = {'j:airbrakeL': np.where(alt_y, 0.85, 0.6), 'j:rudder': np.full(len(A), 1.08)}.get(o.name, np.where(alt_y, 0.82, 0.95))
            ag = np.where(acik < 0.05, 0.4, np.where(acik < 0.2, np.minimum(ag, 0.6), ag))
            sinif = 1 * (acik < 0.05)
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
    def f1_paketle(adalar, G=1024, pay=1.0, tur=4):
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

    # Paketleme: sağ yandaki hareketli parçalar dışarıda; ardından soldakilerin yerini alırlar (üstlerinde yazı yok; yarıkta var, o ayrı).
    # Seçim boş kalır: doku.py'nin kendi paketlemesi bir şey değiştirmez
    F1_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name in ('j:elevatorR', 'j:aileronR', 'j:flapR', 'j:takimR')}
    F1U, F1A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        F1U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in F1_CIFT:
            F1A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    for (ad_, ada), q in zip(F1A, f1_paketle([F1U[a_][i_].astype(np.float64) for a_, i_ in F1A])):
        F1U[ad_][ada] = q
    for sag_, l_ in F1_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = F1Y[l_][0], F1Y[sag_][0] * [-1, 1, 1], F1U[l_], F1U[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', F1U[o.name].reshape(-1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')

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
            r_ = 0.0034 * RW  # fotoğraflarda ~12 mm'lik parlak nokta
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
    # Dar kapaklar ve top olukları
    for h_ in F1_HAP:
        e = f1_hap(G.D, G.y, h_)
        G.dikis(e, yan_ * (np.abs(e) < 0.03), 1.0)
        G.h += h_[4] * np.sqrt(np.clip(1 - np.clip(1 - e / (h_[3] / 2), 0, 1) ** 2, 0, 1)) * yan_
    e, t, v = f1_oluk(G.D, G.y, G.ax, G.nx * np.sign(G.x), G.ny)
    ic = np.clip(e / 0.034, 0, 1)
    G.h = np.where(e > 0.004, 0, G.h) - 0.013 * (0.12 + 0.88 * t) * ic * ic * (3 - 2 * ic)
    G.c, G.r = np.where(e > 0.004, 0, G.c), np.where(e > 0.004, 0, G.r)
    G.dikis(e, (np.abs(e) < 0.03) * 1.0, 0.8)
    # Arka çerçevede kuyruk konisinin sökme yeri: yalnız sol yanda, halkayı küçük plakalara bölen düz dikişler, her plakanın ortasında vida
    # (açıyla bölünür: yay uzunluğu daralan konide kayıyor, çizgiler zikzak oluyordu)
    m = (G.x > 0) & (G.D > 12.99) & (G.D < 13.16) & (G.y > -0.2) & (G.y < 0.5)
    t = np.arctan2(G.y, G.ax) * 0.62
    G.dikis(np.mod(t, 0.062) - 0.031, m, 0.9)
    G.percin(t + 0.031, G.D - 13.075, m, 0.062)
    # Çapraz perçin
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

    # ---- Levha kenarları: dikişe yaklaşırken sac hafifçe içe döner, perçinin çevresi çukurlaşır. Çizgi artık boyadan değil ışıktan okunur
    # (2026-12-26, kullanıcı: "png giydirme gibi")
    H -= 0.00024 * SG * np.clip(cav, 0, 1)
    _c = cover.astype(np.float32)
    for kaynak, tur, derin in ((cav, 9, 0.0009), (F1_PRC, 4, 0.0006)):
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
    gvf = gov | fren2  # karındaki hava freni gövdeyle birlikte kirlenir, yoksa altta tertemiz bir levha gibi duruyor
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
    kim = (iD.astype(np.int64), kat.astype(np.int64), np.where(karin | kapak_, 5, (yan2 > 0) * 1 + 3).astype(np.int64))
    p1, p2 = hash3(*kim), hash3(kim[0] + 11, kim[1] + 5, kim[2] + 23)
    b1 = fbm(x2 * 1.1 + 4, y2 * 1.1, z2 * 0.9, 4) - 0.5
    b2 = fbm(x2 * 3.6, y2 * 3.6 + 7, z2 * 3.6, 3) - 0.5
    cz = fbm(x2 * 2.0, y2 * 2.0, z2 * 44, 2) - 0.5  # gövde çevresinde ince çizgiler (cila)
    kol = (fbm(z2 * 7.5 + 3, y2 * 0.55, yan2 * 4 + 1, 3) - 0.5) * np.clip(1.25 - np.abs(ny2) * 1.3, 0, 1)  # yanlarda yukarıdan aşağı yumuşak kolonlar
    gm = lin(0xBABBBB) * (1 + 0.27 * (p1 - 0.5) + 0.2 * b1 + 0.13 * b2 + 0.09 * cz + 0.3 * kol)[..., None]
    gm = gm * (1 + (0.05 * (p2 - 0.45) + 0.05 * b2)[..., None] * np.array([1, 0.15, -1.2], np.float32))
    col = np.where(gov[..., None], gm, col)
    # Kanat ve yatay kuyruk: gövdeden mat ve nötr gri; levha farkı, uçuş yönünde izler, kökte ve hücum kenarında kahverengi kir bulutları
    q = math.sqrt(0.5)
    iz = fbm(x2 * 11, y2 * 3, z2 * 0.55, 3) - 0.5
    pk = hash3(np.floor((ax2 * q - z2 * q) / 0.86).astype(np.int64) + 40, np.floor(np.where(knt, xc_2(ax2, z2), 0.5) * 3.2).astype(np.int64), (yan2 > 0).astype(np.int64) + 9 * (ny2 > 0))
    km = lin(0xB6B6B4) * (1 + 0.06 * (pk - 0.5) + 0.18 * b1 + 0.13 * b2 + 0.3 * iz)[..., None] * (1 + 0.14 * b2[..., None] * np.array([1, 0, -1], np.float32))
    kb = np.clip((fbm(x2 * 1.9 + 3, y2, z2 * 0.7 + 5, 4) - 0.44) / 0.2, 0, 1) * (0.35 + 0.65 * np.exp(-np.clip(ax2 - 1.0, 0, 9) / 1.4) + 0.3 * (xc_2(ax2, z2) < 0.2))
    km = km * (1 - 0.27 * kb[..., None]) + lin(0x82786A) * 0.27 * kb[..., None]
    col = np.where((knt | tp2 | tkp2)[..., None], km, col)
    col = np.where(fren2[..., None], gm * 0.94, col)
    # Hücum yarığının, flabın ve kanatçığın aralığında kalan yüzler (kesik uçlar, menteşe burnu, kanadın arka duvarı): gölgede ve kirli
    ail2, flp2 = down(ail.astype(np.float32)) > 0.5, down(flp.astype(np.float32)) > 0.5
    xk = xc_2(ax2, z2)
    aral = slat2 & ~tkp2 & (np.abs(nx2) > 0.9)
    aral |= (ail2 | flp2) & ((np.abs(nx2) > 0.7) | ((nz2 > 0.35) & (np.abs(ny2) < 0.85) & (xk < 0.8)))
    aral |= knt & ~slat2 & ~ail2 & ~flp2 & (ax2 < 5.4) & (np.abs(ax2 - 4.59) > 0.06) & (xk > 0.6) & (xk < 0.97) & (np.abs(ny2) < 0.7)
    col = np.where(aral[..., None], lin(0x1F1D1A) * (1 + 0.4 * b2)[..., None], col)
    BOYA2 = np.maximum(BOYA2, aral * 1.0)
    pf = hash3(np.floor((y2 * 0.632 - z2 * 0.775) / 0.72).astype(np.int64) + 70, (yan2 > 0).astype(np.int64), (y2 > 2.215).astype(np.int64))
    fm = lin(0xCBCCCA) * (1 + 0.05 * (pf - 0.5) + 0.14 * b1 + 0.1 * b2 + 0.14 * iz)[..., None] * (1 + 0.1 * b2[..., None] * np.array([1, 0, -1], np.float32))
    col = np.where(fin2[..., None], fm, col)
    # Dümenin burnu ve uç kapakları, dikey kuyruğun arka duvarı: yalnız menteşe aralığından görünür (açık griyken aralık bembeyaz çizgiydi)
    rud2 = down(rud.astype(np.float32)) > 0.5
    mz_ = -4.792 - 0.706 * (y2 - 0.89)
    afin = rud2 & (np.abs(nx2) < 0.6) & (((nz2 > 0.3) & (z2 > mz_ - 0.06)) | ((np.abs(ny2) > 0.8) & (np.minimum(np.abs(y2 - 0.897), np.abs(y2 - 2.216)) < 0.03)))
    afin |= fin2 & ~rud2 & (np.abs(nx2) < 0.6) & (z2 < mz_ + 0.03) & (y2 > 0.86) & (y2 < 2.25) & ((nz2 < -0.4) | (np.abs(ny2) > 0.8)) & (z2 > -5.9)
    col = np.where(afin[..., None], lin(0x1F1D1A) * (1 + 0.4 * b2)[..., None], col)

    # ---- Arka gövde: ana birleşimin (D 9,63) ardında sıcak bölmenin çelik ve titanyum levhaları. Isı onları bronz-kahveye boyar, her levha
    # şeridi başka tonda; lülenin önünde küçük mor-mavi meneviş. Sırt dikişinin üstü alüminyumdur, açık kalır (gerçek fotoğraflarda da böyle)
    arka = gov * np.clip((D2 - 9.63) / 0.012, 0, 1)
    yk = np.clip((y2 - kok) / np.maximum(sirt - kok, 0.2), -0.6, 1.4)  # 0 alt kaplama, 1 sırt dibi
    sirt_ = np.clip((y2 - sirt) / 0.012 + 0.5, 0, 1)
    SER = ((9.63, 10.0, 0xA8A49C), (10.0, 10.42, 0xA6A095), (10.42, 10.83, 0xA8A298), (10.83, 11.05, 0xA39E94), (11.05, 11.24, 0x978D7F), (11.24, 11.5, 0xA49C8C), (11.5, 11.74, 0x9A8D7B),
           (11.74, 11.98, 0x8C7867), (11.98, 12.1, 0xA29D8B), (12.1, 12.3, 0x917C68), (12.3, 12.49, 0x8E7E74), (12.49, 12.72, 0x8C7F80), (12.72, 12.91, 0x938A7D), (12.91, 12.99, 0xA19C92),
           (12.99, 13.16, 0x958D81), (13.16, 13.28, 0x9C968D), (13.28, 13.37, 0x8F8A84), (13.37, 13.7, 0x968F86))
    iS = np.clip(np.searchsorted(np.array([s_[0] for s_ in SER]), D2) - 1, 0, len(SER) - 1)
    ser = np.stack([lin(s_[2]) for s_ in SER])[iS] * np.where((D2 < 13.16)[..., None], F1_ISI, F1_HALKA)
    p3 = hash3(iS.astype(np.int64) + 60, (yan2 > 0).astype(np.int64), np.full_like(iS, 2, np.int64))
    # Şeritlerin içinde ısı bulut bulut: kahve ile gri-yeşil arasında gezer, çevre boyunca ince cila izleri
    bu = fbm(x2 * 2.2 + 2, y2 * 2.2, z2 * 1.7, 4) - 0.5
    ser = ser * 0.56 + ser.mean(-1, keepdims=True) * 0.52  # ısı tonu soluklaşır: asıl görünüş metalin yansıması
    ser = ser * (1 + 0.1 * (p3 - 0.5) + 0.2 * b1 + 0.14 * b2 + 0.2 * cz)[..., None] * (1 + (0.2 * bu)[..., None] * np.array([1.0, 0.1, -1.1], np.float32))
    isi = arka * np.interp(D2, [9.63, 10.42, 11.05, 11.8], [0.5, 0.62, 0.85, 0.95]) * (1 - 0.72 * sirt_)
    col = kr_(isi, ser)
    # Meneviş lekeleri [D, y, yarıçap D, yarıçap y, renk, güç]: mor-mavi yan ortada, çevresinde pembe-kahve ve saman sarısı
    for d0, y0, rd, ry, c, g in ((12.61, 0.36, 0.14, 0.25, 0x7D7BAF, 0.62), (12.41, 0.22, 0.12, 0.3, 0x8C7793, 0.5), (12.62, 0.12, 0.13, 0.2, 0x8A6E78, 0.45), (12.2, 0.4, 0.1, 0.22, 0x9A7F8E, 0.35), (12.8, 0.44, 0.1, 0.16, 0x7F8FB4, 0.45),
                                 (11.86, 0.2, 0.16, 0.36, 0x80604C, 0.45), (11.4, 0.42, 0.14, 0.2, 0xA88E62, 0.4), (11.15, 0.1, 0.12, 0.3, 0x8A7356, 0.35), (12.2, -0.42, 0.8, 0.2, 0x564B40, 0.5), (10.55, -0.4, 0.8, 0.22, 0x6A6054, 0.4)):
        m = np.exp(-((D2 - d0) / rd) ** 2 - ((y2 - y0) / ry) ** 2) * g * np.clip(0.4 + 2.6 * (fbm(x2 * 4 + d0, y2 * 4, z2 * 4, 3) - 0.38), 0, 1.35)
        col = kr_(np.clip(0.75 * arka * m * (1 - 0.6 * sirt_), 0, 1), lin(c) * (1 + 0.35 * b2)[..., None])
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
    # Boyanın aşındığı yerler: perçin başları (hep) ve dikiş ile kapak kenarları (yer yer). Harf, kuşak ve armanın içinden metal görünür
    prc2 = down(F1_PRC)
    prb_ = np.clip(prc2 * 1.4, 0, 1)
    PX = max(1, int(round(0.0074 / TXO)))  # 4K dokuda bulanıklık adımı iki piksel: hale metrede aynı kalır
    kny = np.clip(cav2 * 1.5, 0, 1)
    for _ in range(2):
        kny = (kny + np.roll(kny, PX, 0) + np.roll(kny, -PX, 0) + np.roll(kny, PX, 1) + np.roll(kny, -PX, 1)) / 5
    asin_ = np.clip(0.9 * prb_ + np.clip(kny * 2.6, 0, 1) * np.clip((fbm(x2 * 38 + 2, y2 * 38, z2 * 38, 3) - 0.53) / 0.06, 0, 1), 0, 1)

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
    def f1_ok(u, v, L, hh, hl, n):
        # İnce kuyruklu beyaz ok: u uçtan geriye, v eksenden uzaklık; L boy, hh ve hl başın eni ve boyu, n boynun eni
        a_ = np.abs(v)
        bas = np.minimum((u * hh / 2 / hl - a_) * hl / math.hypot(hl, hh / 2), hl * (0.72 + 0.28 * np.clip((a_ - n / 2) / (hh / 2 - n / 2), 0, 1)) - u)
        kuy_ = np.minimum.reduce([n / 2 * (L - u) / (L - 0.6 * hl) + 0.003 - a_, u - 0.6 * hl, L - u])
        return np.clip(np.maximum(bas, kuy_) / 0.006 + 0.5, 0, 1)

    # Kırmızı kuşaklarda ileri bakan beyaz oklar: kuyrukta altta üç, üstte iki; burunda omuzlarda, yanların altında ve karında ikişer
    for zt, yo, L, hh, hl, n in ((-3.65, 1.427, 0.584, 0.19, 0.139, 0.095), (-4.45, 1.427, 0.584, 0.19, 0.139, 0.095), (-5.25, 1.427, 0.584, 0.19, 0.139, 0.095), (-5.51, 3.035, 0.56, 0.175, 0.135, 0.085), (-6.13, 3.035, 0.56, 0.175, 0.135, 0.085)):
        f1_boya(kuy * f1_ok(zt - z2, y2 - yo, L, hh, hl, n), BEY)
    hz_ = np.array(META['hull'], np.float64)
    hz_ = hz_[np.argsort(hz_[:, 0])]
    ha, hu, hl_ = (np.interp(z2, hz_[:, 0], hz_[:, i]) for i in (1, 2, 3))
    hc, hb = (hu + hl_) / 2, (hu - hl_) / 2
    for sec, hed in ((lambda i: (ny2.flat[i] > 0.2) * 1.0, lambda i: ax2.flat[i] / ha.flat[i] - 0.75), (lambda i: (ax2.flat[i] / ha.flat[i] > 0.6) * 1.0, lambda i: (y2.flat[i] - hc.flat[i]) / hb.flat[i] + 0.42), (lambda i: (ny2.flat[i] < -0.4) * 1.0, lambda i: ax2.flat[i] / ha.flat[i] - 0.33)):
        aday = np.flatnonzero((brn > 0) & (np.abs(D2 - 0.41) < 0.015) & cov2)
        aday = aday[sec(aday) > 0]
        if len(aday):
            i0 = aday[np.argmin(np.abs(hed(aday)))]
            nx_, ny_ = abs(float(nx2.flat[i0])), float(ny2.flat[i0])
            v = (ax2 - ax2.flat[i0] / ha.flat[i0] * ha) * -ny_ + (y2 - hc - (y2.flat[i0] - hc.flat[i0]) / hb.flat[i0] * hb) * nx_
            f1_boya(brn * f1_ok(D2 - 0.187, v, 0.45, 0.16, 0.125, 0.077) * (nx2 * yan2 * nx_ + ny2 * ny_ > 0.7), BEY)
    # Sırtta uçları öne kıvrılan ince kırmızı çizgi
    f1_boya(gov * (ny2 > 0.1) * (y2 > sirt) * kn_(D2 + 1.7 * np.clip(ax2 - 0.13, 0, 1), 6.76, 6.785) * (ax2 < 0.205), KIR)
    # Tepede hücum kenarı boyunca siyah dielektrik şerit
    f1_boya(fin2 * kn_(y2, 3.15, 3.5) * np.clip((z2 - vl2 + 0.115) / 0.008, 0, 1), SIY)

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
    for d0, w0, y0, y1 in ((4.33, 0.028, 0.5, 0.67), (4.53, 0.028, 0.5, 0.67), (3.57, 0.026, -0.5, -0.3), (4.25, 0.024, -0.57, -0.49)):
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
    def f1_yazi(png, u, v, h_, mk, c, boy=None, asn=1.0):
        # u, v: yazı ekseninde uzaklık (m; ortadan), h_: harf boyu, boy: istenen uzunluk, asn: aşınma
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
        s_ = s_ * (1 - asn * asin_) * np.where(fbm(x2 * 34, y2 * 34, z2 * 34, 3) > 0.8, 1 - 0.7 * asn, 1)
        f1_boya(s_, c)

    for sg in (1, -1):
        # Burnun iki yanında servis adı; alt çizgisi gövdenin altına koşut (geriye 1,1° iner)
        eg = math.radians(1.1) * sg
        f1_yazi('f100_servis', sg * (7.6 - 2.56 - z2), y2 + 0.112 + 0.0192 * (D2 - 2.56), 0.385, ynl * (yan2 == sg), SIY, 3.68)
        f1_yazi('f100_seri', sg * (-4.065 - z2), y2 - 1.112, 0.29, fin2 * (nx2 * sg > 0.25), SIY, None, 0.35)
    ca, sa = math.cos(math.radians(-47.5)), math.sin(math.radians(-47.5))
    for up, xm in ((1, -3.43), (-1, 3.43)):
        # Kanatta USAF: sağın üstünde, solun altında (yıldızın karşı yanı); harflerin tepesi hücum kenarına bakar
        du, dv = up * (xm - x2), z2 + 1.24
        f1_yazi('f100_usaf', du * ca + dv * sa, dv * ca - du * sa, 0.54, knt * (ny2 * up > 0.25) * (x2 * up < 0), SIY, 2.12)

    # Yakıt alma borusu açık gri boyalı, ek yerleri koyu; kapak kemerinin ince önü ve kuyruk köşesinin dar üst kenarı metal gibi parlamaz
    prb = (np.abs(x2 + 2.01) < 0.09) & (z2 > -0.6) & ((z2 > 1.32) | (y2 < -0.39))
    f1_boya(prb * 0.8, lin(0xA6A9A8))
    f1_boya(prb * (kn_(z2, 4.664, 4.684) + kn_(z2, 2.33, 2.35) + kn_(z2, 2.62, 2.635)) * 0.8, lin(0x393A3A))
    f1_boya(((y2 > 0.85) & (D2 > 2.5) & (D2 < 4.7) & (ny2 < -0.15) & (np.abs(nz2) > 0.3)) * 0.85, lin(0x8E908D))
    f1_boya(((D2 > 12.2) & (np.abs(y2 + 0.2085) < 0.012) & (ny2 > 0.7) & (ax2 > 0.4)) * 1.0, lin(0x4A4740))
    # Burun takımının kapağında öne bakan uyarı: kırmızı başlık, altında küçük yazı
    kpk = tkp2 * (z2 > 3.7) * (nz2 > 0.5)
    f1_yazi('f100_dikkat', x2, y2 + 0.873, 0.048, kpk, KIR, None, 0.3)

    # ---- Küçük işaretler: sarı kurtarma oku ve etiketler, ters üçgen koltuk uyarısı, bakım yazıları
    SAR = lin(0xD9B41E)
    m = gov * (y2 > 0.55) * (ny2 < 0.93)
    ky2 = 1 / np.sqrt(np.maximum(1 - ny2 ** 2, 0.1))
    v = (y2 - 0.862 - 0.115 * (D2 - 3.85)) * ky2  # kokpit camının alt kenarına koşut
    ok_ = kn_(D2, 3.785, 4.035) * kn_(v, -0.033, 0.033) + kn_(D2, 3.68, 3.79) * np.clip(((D2 - 3.68) / 0.11 * 0.056 - np.abs(v)) / 0.004, 0, 1)
    f1_boya(m * (yan2 > 0) * np.clip(ok_, 0, 1), SAR)
    k_ = np.floor((D2 - 3.8) / 0.03).astype(np.int64)
    f1_boya(m * (yan2 > 0) * kn_(D2, 3.8, 4.01) * kn_(v, -0.012, 0.012) * (ys_((D2 - 3.8) / 0.03) < 0.72) * (0.55 + 0.4 * (np.abs(v) > 0.005) * (hash3(k_, k_ * 0 + 3, k_ * 0 + 8) > 0.35)), SIY)
    f1_boya(m * (yan2 > 0) * kn_(D2, 3.26, 3.4) * kn_(v, -0.021, 0.021), SAR)
    f1_boya(ynl * (yan2 < 0) * kn_(D2, 3.0, 3.24) * kn_(y2, 0.49, 0.585), SIY)
    f1_boya(ynl * (yan2 < 0) * kn_(D2, 3.01, 3.23) * (kn_(y2, 0.556, 0.58) + kn_(D2, 3.06, 3.18) * (kn_(y2, 0.498, 0.516) + kn_(y2, 0.527, 0.545))), SAR)
    # Üçgen: beyaz zemin, içinde kırmızı üçgen; üstünde siyah etiket
    uk = np.abs(D2 - 3.035)
    ug = lambda k: np.clip((np.minimum(0.49 - y2 - k * 0.6, (y2 - 0.3) * 0.68 - uk - k * 1.2)) / 0.005 + 0.5, 0, 1)
    f1_boya(ynl * (yan2 > 0) * ug(0), BEY)
    f1_boya(ynl * (yan2 > 0) * ug(0.022), KIR)
    f1_boya(ynl * (yan2 > 0) * kn_(D2, 2.92, 3.17) * kn_(y2, 0.5, 0.56), SIY)

    # Kokpit camını yerden atma yeri: kırmızı halka içinde iki delik
    for d0 in (2.862, 2.951):
        q = np.hypot(D2 - d0, y2 + 0.366)
        f1_boya(ynl * (yan2 > 0) * np.clip((0.045 - q) / 0.005 + 0.5, 0, 1) * np.clip((q - 0.023) / 0.005 + 0.5, 0, 1), KIR)
        f1_boya(ynl * (yan2 > 0) * np.clip((0.011 - q) / 0.005 + 0.5, 0, 1), SIY)

    def f1_satir(m, u, v, u0, v0, en, sat, c=0x303030, g=0.8):
        # Okunmayan küçük bakım yazısı: sat satır, her biri kelime kelime kesik (harf boyu ~14 mm)
        global col
        r_ = np.floor((v0 - v) / 0.026).astype(np.int64)
        k_ = np.floor((u - u0) / 0.0085).astype(np.int64)
        kf = (u - u0) / 0.075 + 0.4 * np.sin((u - u0) * 31 + r_ * 1.7)
        kel = np.floor(kf).astype(np.int64)  # kelime ve arasındaki boşluk
        tohum = int(abs(u0 * 977) + abs(v0 * 1313)) % 9973
        son = en * (0.55 + 0.45 * hash3(r_, np.full_like(r_, tohum), np.full_like(r_, 3)))
        m = m * (r_ >= 0) * (r_ < sat) * (u > u0) * (u < u0 + son) * (ys_((v0 - v) / 0.026) < 0.55) * (0.45 + 0.55 * hash3(k_, r_ + 17, np.full_like(r_, tohum))) * (ys_(kf) > 0.13) * (hash3(kel, r_ + 5, np.full_like(r_, tohum)) > 0.06)
        col = kr_(m * g, lin(c))

    for s_, d0, y0, en, sat in ((1, 1.99, 0.41, 0.18, 4), (1, 2.45, 0.26, 0.2, 3), (1, 2.5, 0.54, 0.3, 2), (1, 3.4, 0.53, 0.44, 5), (1, 3.88, 0.62, 0.12, 2), (1, 4.74, 0.24, 0.28, 6), (1, 4.8, 0.57, 0.28, 5),
                                (1, 4.69, -0.32, 0.26, 8), (1, 3.8, -0.33, 0.18, 2), (1, 2.85, -0.425, 0.12, 2), (1, 5.05, 0.56, 0.2, 1), (1, 5.95, 0.53, 0.4, 2), (1, 7.95, 0.41, 0.08, 3), (1, 9.0, -0.17 + 0.16, 0.25, 3), (1, 9.05, 0.6, 0.2, 2), (1, 10.45, 0.02, 0.07, 1), (1, 10.0, -0.02, 0.2, 2),
                                (-1, 1.72, 0.41, 0.2, 5), (-1, 3.55, 0.6, 0.42, 4), (-1, 3.62, 0.19, 0.3, 3), (-1, 3.62, -0.06, 0.24, 3), (-1, 4.7, 0.6, 0.24, 4), (-1, 4.7, 0.24, 0.3, 4), (-1, 4.75, -0.32, 0.24, 8), (-1, 5.5, 0.54, 0.24, 2), (-1, 5.86, 0.55, 0.28, 4), (-1, 6.24, 0.55, 0.26, 4),
                                (-1, 8.02, 0.55, 0.3, 8), (-1, 5.6, 0.23, 0.18, 3), (-1, 9.36, 0.6, 0.15, 2), (-1, 9.72, 0.12, 0.2, 7), (-1, 10.4, -0.02, 0.2, 2), (-1, 10.75, 0.0, 0.18, 2)):
        f1_satir(ynl * (yan2 == s_), D2 if s_ > 0 else -D2, y2, d0 if s_ > 0 else -d0 - en, y0, en, sat)
    f1_satir(ynl * (yan2 < 0), -D2, y2, -9.53, 0.55, 0.16, 2, 0x9C2A2A, 0.8)
    f1_satir(kpk, x2, y2, -0.1, -0.912, 0.2, 2, 0x2A2A2A)
    f1_satir(ynl * (yan2 > 0), D2, y2, 9.38, 0.46, 0.14, 2, 0x9C2A2A, 0.8)
    for up in (1, -1):
        for x0, z0, en, sat in ((1.7, 0.9, 0.3, 2), (1.75, -0.7, 0.3, 2), (4.05, -2.12, 0.24, 2), (2.0, -2.0, 0.25, 1)):
            f1_satir(knt * (ny2 * up > 0.3), ax2, z2, x0, z0, en, sat)
    f1_satir(fin2 * (nx2 > 0.3), -z2, y2, 3.5, 0.94, 0.2, 2)
    f1_satir(fin2 * (nx2 > 0.3), -z2, y2, 4.3, 0.92, 0.3, 2)
    f1_satir(fin2 * (nx2 < -0.3), z2, y2, -4.6, 0.93, 0.24, 2)
    f1_satir(fin2 * (nx2 < -0.3), z2, y2, -3.2, 1.2, 0.14, 2)

    # ---- Kir: dikişlerde kahverengi çizgi ve yumuşak hale, kapakların altından akan izler, top ağızlarında yanık, karında yağ
    dk = np.clip(np.maximum(cav2 * 1.2, 0.85 * groove2 * np.clip(1 - 2 * prc2, 0, 1)), 0, 1)
    phl = np.clip(prc2 * 1.6, 0, 1)
    for _ in range(3):
        phl = (phl + np.roll(phl, PX, 0) + np.roll(phl, -PX, 0) + np.roll(phl, PX, 1) + np.roll(phl, -PX, 1)) / 5
    hal = np.clip(cav2 * 1.5, 0, 1)
    for _ in range(7):
        hal = (hal + np.roll(hal, PX, 0) + np.roll(hal, -PX, 0) + np.roll(hal, PX, 1) + np.roll(hal, -PX, 1)) / 5
    lek = np.clip((fbm(x2 * 1.9 + 8, y2 * 1.9, z2 * 1.9, 3) - 0.3) / 0.35, 0, 1)
    KAH = lin(0x4A4136)
    boyali = np.clip(BOYA2, 0, 1)
    col = kr_(np.clip(hal * 1.3, 0, 1) * (0.2 + 0.4 * lek) * (gvf * 1.0 + 0.6 * (knt | tp2) + 0.55 * fin2) * (1 - 0.5 * boyali), KAH * 1.6)
    col = kr_(np.clip(phl * 1.6, 0, 1) * (0.32 + 0.22 * lek) * cov2 * (1 - 0.4 * boyali) * (1 - 0.6 * fin2), KAH * 1.3)
    col = kr_(dk * (0.44 + 0.34 * lek) * cov2, KAH * 0.9)
    ab = knt | tp2 | tkp2
    kzl = boyali * (col[..., 0] > 2.4 * col[..., 1])
    syh = boyali * (col.sum(-1) < 0.12)
    col = kr_(np.clip(phl * 1.8, 0, 1) * (0.14 + 0.22 * lek) * ab, lin(0x77665C))
    acb = (boyali > 0.5) & (kzl < 0.5) & (syh < 0.5)  # beyaz ve açık gri boyada perçin koyu nokta, öbür yerlerde aşınıp parlamış metal
    pg_ = np.where(ab, 0.74, np.where(kzl > 0.5, 0.5, np.where(acb, 0.3, 0.72 - 0.2 * arka)))
    pg_ = np.where(fin2, np.where(kzl > 0.5, 0.2, 0.15), pg_)  # kuyruğun boyası kalın: perçin yalnız belli belirsiz
    col = kr_(prb_ * pg_ * ~((D2 > 5.6) & (D2 < 6.2) & (syh > 0.5)) * cov2, np.where((acb | (fin2 & (kzl < 0.5)))[..., None], KAH * 0.85, lin(0xF0EEE9)))
    BOYA2 = BOYA2 * (1 - 0.8 * prb_ * ((kzl > 0.5) | (syh > 0.5)))
    # Akıntı: kapak ve sırt dikişinin altından aşağı incelen dikey izler
    ak = fbm(z2 * 21, y2 * 1.1, yan2 * 5 + 3, 3)
    ince = np.clip((ak - 0.5) / 0.16, 0, 1)
    iz_ = np.zeros_like(y2)
    yat_ = np.where(D2 < 2.43, yaz_, 0.285)
    for s_, d0, d1, y0, y1 in F1_KAPAK + [(0, 5.4, 9.6, 0, None), (0, 9.65, 13.0, 0, None), (0, 0.8, 4.46, 0, -0.02)]:
        ust_ = (sirt if y1 is None else y0 if y1 > 0 else yat_)
        boy = 0.34 if y1 is not None else 0.5
        iz_ = np.maximum(iz_, ((s_ == 0) | (yan2 * s_ > 0)) * kn_(D2, d0, d1, 0.02) * (y2 < ust_) * np.clip(1 - (ust_ - y2) / boy, 0, 1) ** 1.3)
    col = kr_(iz_ * ince * 0.45 * ynl * (1 - 0.6 * boyali), lin(0x635644))
    # Çerçeve dikişlerinin iki yanında yukarıdan aşağı koyu bulaşık (burunda belirgin)
    sm = np.zeros_like(y2)
    for d0, g in ((1.17, 0.8), (1.595, 0.4), (2.06, 0.75), (2.43, 0.9), (3.37, 0.5), (4.48, 0.8), (5.38, 0.75), (9.63, 0.6), (10.83, 0.7), (11.5, 0.6), (12.3, 0.7), (12.99, 0.5)):
        sm = np.maximum(sm, g * np.exp(-(np.abs(D2 - d0 - 0.012) / 0.05) ** 1.5))
    sm = sm * np.clip((fbm(x2 * 2.6 + 9, y2 * 1.7, D2 * 3.1, 4) - 0.42) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(z2 * 26, y2 * 2.2, yan2 * 3 + 1, 3), 0, 1)
    col = kr_(sm * 0.56 * gov * (1 - 0.6 * boyali), lin(0x544A3E))
    # Yıkama ve silme: geniş, yumuşak koyu bulutlar altta
    altm = gvf * np.clip((-0.1 - y2) / 0.5, 0, 1)
    col = kr_(altm * (0.14 + 0.32 * np.clip((fbm(x2 * 1.4, y2 * 1.4, z2 * 0.5 + 6, 4) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyali), lin(0x5C564E))
    # Top olukları: önü parlak metal, arkaya ve üst kenara doğru kararır; dört M39'un isi ağızdan arkaya akar
    e_, t_, v_ = f1_oluk(D2, y2, ax2, nx2 * yan2, ny2)
    m = gov * np.clip(e_ / 0.005 + 0.5, 0, 1)
    col = kr_(m * 0.8, lin(0xA29E96) * (1 + 0.3 * b2)[..., None])
    q = np.clip((t_ + 0.12 * v_ - 0.1) / 0.74, 0, 1)
    col = kr_(m * q * q * (3 - 2 * q), lin(0x14161B))
    col = kr_(gov * np.clip(1 - np.abs(e_ - 0.001) / 0.005, 0, 1) * (v_ < -0.3) * 0.5, lin(0xD8D6CF))
    yan = np.zeros_like(y2)
    for x0, y0 in ((0.325, None), (None, -0.445)):
        b_ = D2 - 2.37
        e_ = np.abs(ax2 - x0) if x0 else np.abs(y2 - y0)
        yer = (ny2 < -0.55) if x0 else (nx2 * yan2 > 0.3)
        gn = 0.045 + 0.075 * np.clip(b_ / 1.1, 0, 1)
        yan = np.maximum(yan, gov * yer * np.clip(b_ / 0.02, 0, 1) * np.clip(1 - b_ / 1.3, 0, 1) ** 1.3 * np.exp(-(e_ / gn) ** 2))
    yan = np.clip(yan * (0.5 + 1.1 * fbm(x2 * 9, y2 * 9, z2 * 1.4, 3)), 0, 1)
    col = kr_(yan * 0.75, lin(0x24211E))
    yan = np.maximum(yan, 0.7 * m * t_)
    # Karında yağ ve hidrolik izleri (takım yuvalarının ve hava freninin ardında), kanat altında yuvanın arkası
    ya = np.clip((fbm(x2 * 13, y2 * 13, z2 * 0.7, 3) - 0.44) / 0.2, 0, 1)
    ym = gvf * (ny2 < -0.45) * np.maximum.reduce([np.clip(1 - np.abs(D2 - d0 - 0.7) / 0.9, 0, 1) * np.exp(-(ax2 / w0) ** 2) for d0, w0 in ((4.65, 0.2), (6.7, 0.4), (8.8, 0.5), (10.2, 0.45), (11.6, 0.4))])
    col = kr_(ym * ya * 0.6, lin(0x3A3026))
    ym = knt * (ny2 < -0.3) * kn_(ax2, 0.95, 1.95, 0.1) * np.clip((-0.86 - z2) / 0.05, 0, 1) * np.clip(1 - (-0.86 - z2) / 1.4, 0, 1)
    col = kr_(ym * ya * 0.3, lin(0x3A3026))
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
    dok = boyali * (hx > 0.87 - 0.14 * ken * (syh < 0.5) - 0.07 * np.clip(dk, 0, 1)) * ~((D2 > 5.6) & (D2 < 6.2))
    col = kr_(dok * 0.85, met * 0.92)
    BOYA2 = BOYA2 * (1 - dok)
    # İnce çizikler: kapakların çevresinde açık renkli
    cx = np.clip((fbm(x2 * 60, y2 * 60, z2 * 5, 2) - 0.72) / 0.05, 0, 1) * np.clip(hal * 3, 0, 1) * (1 - boyali)
    col = col * (1 + 0.18 * cx[..., None])

if ADIM == 'parlaklik':
    # Cila levhadan levhaya ve bulut bulut değişir; kirli yer ve menevişli bölge mat, boya yarı mat
    pr = 0.76 + 0.26 * (p2 - 0.5) + 0.2 * b1 + 0.12 * b2 + 0.1 * cz
    pr = np.where(knt | tp2, 0.66 + 0.05 * (pk - 0.5) + 0.2 * b1 + 0.12 * b2 + 0.14 * iz, pr)
    pr = np.where(fin2, 0.66 + 0.05 * (pf - 0.5) + 0.18 * b1 + 0.12 * b2, pr)
    pr = pr * (1 - 0.12 * isi) * (1 - 0.35 * np.clip(hal * 1.6, 0, 1) * lek) * (1 - 0.4 * dk) * (1 - 0.7 * yan) * (1 - 0.35 * altm)
    spec = np.clip(np.where(cov2, pr, spec), 0.05, 0.92)
    # Kanat ve yatay kuyruk alüminyum vernikli: yarı metal, yarı mat (0,6; gölgelendirici 0,45'te metal, 0,75'te boya sayar)
    PAINT2 = np.maximum(np.clip(BOYA2, 0, 1), np.maximum(0.54 * (knt | tp2 | tkp2), 0.6 * fin2)) * cov2
