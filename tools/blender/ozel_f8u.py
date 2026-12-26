# F8U-2 Crusader'ın kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis, boya,
# son, parlaklik); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda ve dikey kuyrukta y, sırtta ve
# karında x, kanatta ve yatay kuyrukta |x|. z burun, +x sol kanat. Çerçeve, perçin sırası, kapak ve yazı yerleri görsellerden ölçüldü.
# Boya: donanmanın 1955 sonrası düzeni: üstü açık martı grisi, altı ve kumanda yüzeyleri beyaz; radom, burun üstü ve kuyruk tepesi kara,
# ağız kaportasında kırmızı uyarı oku, arka gövde ve hücum kenarları çıplak metal. Yazı yalnız NAVY ve bakım uyarıları: filo adı, kuyruk
# kodu ve numara yok.
F8_ESIK = [(8.4, 0.655), (8.12, 0.68), (7.78, 0.676), (7.46, 0.683), (7.2, 0.7), (7.04, 0.745), (6.94, 0.8), (6.2, 0.847), (5.9, 0.86), (5.4, 0.845), (4.6, 0.815),
           (3.8, 0.76), (3.2, 0.69), (2.86, 0.645), (1.9, 0.62), (0.7, 0.545), (-0.6, 0.54), (-1.5, 0.48), (-3.0, 0.35), (-4.5, 0.12), (-5.5, -0.02), (-6.7, -0.1)]


def f8_ara(q, pts):
    # Kırık çizgi: q'ya (azalan ya da artan ilk değer) göre ikinci değer
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu kaplama birleşimlerinden bölünüp silindir gibi açılır,
    # görünmeyen yüzler küçülür, yanlar ve dikey kuyruk en ince pikseli alır. Sağdaki hareketli parçalar ve takım kapakları soldakinin
    # dokusunu paylaşır (üstlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')
    f8_h = np.array(META['hull'], np.float64)
    f8_h = f8_h[np.argsort(f8_h[:, 0])]

    def f8_yuz(me):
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

    def f8_parcalar(tri, nv):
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

    F8Y = {o.name: f8_yuz(o.data) for o in objs}
    hepsi = np.concatenate([F8Y[o.name][0] for o in objs if not o.name.startswith('j:kapak')]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def f8_acik(P, nn):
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
        P, c, nn, A, tri = F8Y[o.name]
        axc = np.abs(c[:, 0])
        acik = f8_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = f8_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            gv = pk_ == idler[np.argmax(alan)]
            # Kabuk: 0 sırt, 1 karın, 2/3 sol/sağ yan, 4/5 radom, 6/7 hava kanalı, 8/9 kanalın ilk halkası; boyuna üç bölüm (çerçeve birleşimlerinde)
            w_y = np.interp(c[:, 2], f8_h[:, 0], f8_h[:, 4])
            sol_ = c[:, 0] > 0
            ic_f = ((nn[:, 0] * c[:, 0] + nn[:, 1] * (c[:, 1] - w_y)) < 0) & (c[:, 2] < 8.43) & (c[:, 2] > 5.5)
            aci = np.degrees(np.arctan2(c[:, 1] - w_y, axc))
            bol = np.digitize(-c[:, 2], [-4.48, 1.1])
            yer = np.where(c[:, 1] > f8_ara(c[:, 2], F8_ESIK), 0, np.where(aci < np.where(c[:, 2] > 5, -58, -65), 1, np.where(sol_, 2, 3)))
            yer = np.where(c[:, 2] > 8.4, np.where(sol_, 4, 5), yer)
            yer = np.where(ic_f, np.where(c[:, 2] > 8.15, 8, 6) + ~sol_, yer)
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
            # Soğutma kepçeleri dikişsiz açılır; kenarlarındaki gövde yüzleri kısmen görünür, gizli sayılmaz
            yakin = (axc > 0.2) & (c[:, 1] > 0) & (c[:, 2] < -5.42) & (c[:, 2] > -6.76)
            kf = ~gv & yakin & (axc < 0.6)
            # Yakıt borusu kabarığının kenarındaki gövde yüzleri de kısmen görünür
            prob_ = (c[:, 0] > 0.5) & (c[:, 1] > 0.2) & (c[:, 1] < 0.78) & (c[:, 2] > 3.2) & (c[:, 2] < 6.1)
            acik = np.where(kf | gv & yakin & (axc < 0.64) | gv & prob_, np.maximum(acik, 0.2), acik)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='DESELECT')
            bpy.ops.object.mode_set(mode='OBJECT')
            me.polygons.foreach_set('select', kf)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, correct_aspect=True, margin=0.0)
            bpy.ops.object.mode_set(mode='OBJECT')
            sinif = np.where(gv, harita, np.where(kf, 61, 60))
            ag = np.select([yer == 0, yer == 1, yer < 4, yer < 6], [0.95, 0.76, np.where(bol == 0, 1.2, 1.1), 0.85], np.where(c[:, 2] > 8.15, 1.0, np.where(c[:, 2] > 7.7, 0.55, 0.3)))
            dik_f = ~gv & (axc < 0.13) & (c[:, 1] > 0.3)
            vent_f = ~gv & (c[:, 1] < -0.6)
            ag = np.where(gv, ag, np.where(dik_f, 1.05, np.where(vent_f, np.where(nn[:, 1] > 0, 0.95, 0.62), 1.0)))
        elif o.name == 'j:kanat':
            ag = np.where(nn[:, 1] > 0, np.where(axc < 0.72, 0.92, 1.0), 0.66)
            sinif = (nn[:, 1] > 0) * 1
        else:
            ag = {'j:rudder': np.full(len(A), 1.05), 'j:airbrakeL': np.full(len(A), 0.8)}.get(o.name, np.where(nn[:, 1] > 0, 0.92, 0.68))
            if o.name.startswith('j:kapak'):
                ag = np.full(len(A), 0.8)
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

    def f8_paketle(adalar, G=1024, pay=1.0, tur=4):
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
    F8_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name in ('j:elevatorR', 'j:aileronR', 'j:flapR', 'j:slat0R', 'j:slat1R', 'j:kapakR')}
    F8U, F8A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        F8U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in F8_CIFT:
            F8A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(F8A))
    for (ad_, ada), q in zip(F8A, f8_paketle([F8U[a_][i_].astype(np.float64) for a_, i_ in F8A])):
        F8U[ad_][ada] = q
    for sag_, l_ in F8_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = F8Y[l_][0], F8Y[sag_][0] * [-1, 1, 1], F8U[l_], F8U[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', F8U[o.name].reshape(-1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')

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

    # Kanadın menteşe çizgileri: |x|'e göre z (iç ve dış inen hücum kenarı; flap ve kanatçık)
    f8_zI = lambda a: 1.232 - 0.945 * (a - 1.063)
    f8_zO = lambda a: -0.685 - 0.92 * (a - 3.385)
    f8_zT = lambda a: -0.805 - 0.482 * (a - 0.71)
    F8_HK = [(0.0, 3.4), (3.385, -0.262), (3.4, 0.163), (5.25, -2.113), (5.36, -2.62)]  # hücum kenarı (|x|, z)
    F8_FK = [(0.0, -1.605), (3.39, -2.858), (5.25, -3.545), (5.36, -3.58)]  # firar kenarı
    F8_DHK = [(0.44, -3.1), (0.6, -3.22), (0.85, -3.26), (1.236, -3.52), (1.44, -3.82), (1.735, -4.19), (2.18, -4.77), (2.47, -5.163), (2.81, -5.61), (3.05, -5.935), (3.2, -6.36)]  # dikey kuyruğun hücum kenarı (y, z)

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği): dikey kuyruk, karın yüzgeci, kepçe ve hava kanalı gövdenin dış yüzünden konumla ayrılır."""
        A, S = np.abs(X), np.sign(X)
        hw, ht, hb, hc = (np.interp(Z, HZ[:, 0], HZ[:, i_]) for i_ in (1, 2, 3, 4))
        s1, s5 = P_ == 1, P_ == 5
        m = dict(fren=s5 & (A < 0.335) & (Z > 0.93) & (Z < 2.3) & (Y < -0.8))
        m['kapak'] = s5 & (Y < -0.05) & ~m['fren']
        m['merk'] = s5 & (Y > 0) & (A <= 0.7155)
        m['kan'] = s5 & (Y > 0) & (A > 0.7155) | (P_ == 2) | (P_ == 6)
        yt = hc + (ht - hc) * np.sqrt(np.clip(1 - (A / hw) ** 2, 0, 1))
        m['dik'] = (P_ == 4) | s1 & (A < 0.125) & (Z < -0.2) & ((Y > yt + 0.012) | (np.abs(NX) > 0.75) & (Y > hc + 0.2))
        # Karın yüzgeci: e kökten uca koordinat, d yüzün normali yüzgecin düzlemine ne kadar dik
        e, d = 0.724 * A - 0.69 * Y, 0.69 * NX * S + 0.724 * NY
        # Yüzgeç hücum kenarının çizgisinde başlar; kökün hizasındaki gövde yanı yüzün yönüyle ayrılır
        kn = (np.abs(d) > 0.45) | (np.abs(NZ_) > 0.5) | (e > np.interp(Z, [-4.8, -4.2, -3.6, -3.0, -2.4, -1.8, -1.2], [0.958, 0.984, 1.002, 1.02, 1.036, 1.048, 1.058]))
        duz = np.abs(0.69 * A + 0.724 * Y + 0.168) < 0.078
        m['vent'] = s1 & duz & (Z < np.interp(e, [0.9, 1.0, 1.54], [-1.285, -1.34, -1.63]) + 0.02) & (Z > -5.0) & (Y < -0.6) & ((d > 0.6) & (e > 0.88) | (e > 0.935) & kn | (d < -0.6) & (e > 0.895))
        m['kepce'] = s1 & (Z < -5.46) & (Z > -6.76) & (A > 0.25) & (A < 0.533) & (Y > yt + 0.012)
        m['yat'] = P_ == 3
        m['gov'] = s1 & ~m['dik'] & ~m['vent'] & ~m['kepce']
        # Ağzın tavanı: burun elipsinin kaportanın içinde kalan altı (dış normalli olduğu için yalnız yönüyle ayrılmaz)
        kz_ = [7.05, 7.2, 7.37, 7.66, 7.85, 8.0, 8.27, 8.4]
        kw, kt, kb, ky = (np.interp(Z, kz_, q_) for q_ in ([0.543, 0.534, 0.523, 0.508, 0.505, 0.5, 0.484, 0.462], [0.1, 0.15, 0.22, 0.31, 0.325, 0.32, 0.295, 0.275],
                                                           [-0.585, -0.57, -0.555, -0.525, -0.51, -0.497, -0.465, -0.435], [-0.2, -0.19, -0.18, -0.17, -0.16, -0.155, -0.125, -0.11]))
        ic_ = (A / kw) ** 2 + ((Y - ky) / np.where(Y > ky, kt - ky, ky - kb)) ** 2 < 0.94
        nw = np.interp(Z, [7.05, 7.2, 7.38, 7.58, 8.0, 8.4, 8.5], [0.54, 0.52, 0.494, 0.465, 0.4, 0.342, 0.329])
        nt = np.interp(Z, [7.05, 7.2, 7.38, 7.58, 8.0, 8.4, 8.5], [1.205, 1.163, 1.108, 1.034, 0.858, 0.735, 0.714])
        na = np.interp(Z, [6.9, 7.2, 7.6, 8.0, 8.4, 8.5], [0.1, 0.0, -0.05, -0.03, 0.05, 0.08])
        m['tavan'] = m['gov'] & (Z > 6.85) & (Z < 8.44) & ic_ & (np.abs((A / nw) ** 2 + ((Y - (nt + na) / 2) / ((nt - na) / 2)) ** 2 - 1) < 0.12)
        m['kanal'] = m['gov'] & (Z > 5.4) & (Z < 8.435) & (NX * X + NY * (Y - hc) < 0) & ~((X > 0) & ((Y > 0.32) | (X > 0.5)) & (Z < 6.2))
        m['kanal'] = (m['kanal'] | m['tavan']) & ~(m['tavan'] & (Z > 8.365))
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR yanlar (gövde ve dikey kuyruk), GL/GR gövdenin bütün çevresi (çerçeveler), T sırt, B karın, C kanadın orta kesiti, WU/WL kanat,
        SU/SL yatay kuyruk, VL/VR karın yüzgeçleri (v kökten uca), ML/MR ana takımın dış kapağı (v menteşeden uzaklık), F hava freni."""
        A = np.abs(X)
        hc = np.interp(Z, HZ[:, 0], HZ[:, 4])
        cev = np.arctan2(Y - hc, A) * np.interp(Z, HZ[:, 0], np.maximum((HZ[:, 1] + (HZ[:, 2] - HZ[:, 3]) / 2) / 2, 0.15))
        dis = m['gov'] & ~m['kanal']
        yan = dis | m['dik'] | m['kepce']
        kd = np.hypot(A - 0.7, Y - (-0.25 + (Z - 0.96) * 0.053))
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(yan & t & (np.abs(NX) > 0.22), Z, Y, NX, np.where(m['dik'], Y, cev))
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['V' + ad] = Yuz(m['vent'] & t, Z, 0.724 * A - 0.69 * Y)
            out['M' + ad] = Yuz(m['kapak'] & t & (A > 0.6) & (Z < 1.1) & (Z > -0.8), Z, kd)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['C'], out['F'] = Yuz(m['merk'] & (NY > 0.1), Z, X, NY), Yuz(m['fren'] & (NY < -0.7), Z, X, NY)
        out['WU'], out['WL'] = Yuz(m['kan'] & (NY > 0.05), Z, A, NY), Yuz(m['kan'] & (NY < -0.05), Z, A, NY)
        out['SU'], out['SL'] = Yuz(m['yat'] & (NY > 0.05), Z, A, NY), Yuz(m['yat'] & (NY < -0.05), Z, A, NY)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'V': ('VL', 'VR'), 'W': ('WU', 'WL'), 'S': ('SU', 'SL'), 'M': ('ML', 'MR')}.get(ad, (ad,))

    # ---------------------------------------------------------------- yerler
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

    # ---- Burun: radomun ağzı, kaportanın perçinli levhaları, hava ağzı kaportasının birleşimi ve sık sırtları
    RADOM = [(8.43, 0.75), (8.43, 0.54), (8.46, 0.35), (8.5, 0.13), (8.51, 0.05)]
    c_('G', RADOM, gen=1.6)
    c_('G', [(8.9, 0.68), (8.9, 0.16)], k=0.6, vida=0.034, voff=(-0.012,), kir=0.7)
    c_('Y', [(8.21, 0.53), (8.21, 0.25)], k=0.5, vida=0.05, voff=(-0.018, 0.018))
    c_('Y', [(7.84, 0.56), (7.84, 0.245)], k=0.7, vida=0.05, voff=(-0.02, 0.02))
    c_('Y', [(8.26, 0.245), (7.84, 0.245)], k=0, vida=0.045)
    c_('YL', [(7.84, 0.42), (7.3, 0.385), (7.3, 0.165)], k=0.5, vida=0.05, voff=(0.016,))
    c_('YR', [(7.84, 0.4), (7.31, 0.375), (7.31, 0.2), (7.34, 0.15)], k=0.6, vida=0.05, voff=(-0.016,))
    AGIZ = [(8.39, 0.235), (7.83, 0.23), (7.62, 0.21), (7.46, 0.18), (7.25, 0.1), (7.06, 0.015)]
    c_('Y', AGIZ, gen=1.3)
    c_('Y', [(7.84, 0.25), (7.62, 0.232), (7.46, 0.2), (7.33, 0.15)], k=0, vida=0.055)
    for z_ in np.arange(7.15, 8.36, 0.066):
        c_('G', [(z_, 0.2), (z_, -0.75)], k=0.1, cek=0.75)
    c_('G', [(8.29, 0.2), (8.29, -0.72)], k=0.35, vida=0.06, kir=0.6)
    c_('Y', [(7.07, 0.14), (7.07, -0.52)], gen=1.3)
    kap('YR', ('k', 8.2, 8.31, 0.31, 0.495, 0.01), 0.02, vida=0.045, k=0.5)
    kap('YR', ('k', 8.58, 8.7, 0.32, 0.48, 0.01), 0.0, vida=0.04, k=0.8)
    for y_ in (0.272, 0.287, 0.302):
        c_('YR', [(8.33, y_), (8.23, y_ - 0.004)], k=0.5)
    kap('YL', ('k', 8.31, 8.44, 0.288, 0.312, 0.011), 0.0, k=0.7)
    # ---- Kokpitin yanı
    c_('Y', [(6.94, 0.63), (6.35, 0.68), (6.06, 0.7), (5.77, 0.74), (5.38, 0.78)], gen=1.1)
    c_('Y', [(6.9, 0.735), (6.2, 0.79), (5.95, 0.82)], k=0.4, per=0.045, offs=(0.012,), kir=0.7)
    c_('Y', [(5.63, 0.997), (5.51, 0.99), (5.455, 0.962), (5.458, 0.93), (5.5, 0.905), (5.63, 0.86)], k=0.8)
    c_('YL', [(6.16, 0.69), (6.4, 0.1)], gen=1.2, vida=0.085, voff=(0.03,))
    c_('YL', [(6.8, 0.43), (6.31, 0.34)], k=0.8)
    c_('YR', [(6.14, 0.71), (6.25, 0.46), (6.39, 0.1)], gen=1.2)
    c_('YR', [(6.32, 0.33), (6.41, 0.1)], k=0.8)
    c_('YR', [(6.77, 0.425), (6.31, 0.345)], k=0.8)
    c_('YR', [(6.775, 0.44), (6.79, 0.23)], k=0.7)
    c_('YL', [(6.8, 0.43), (6.8, 0.13)], k=0.45)
    c_('YL', [(6.28, 0.25), (5.75, 0.235)], k=0.7, vida=0.1, voff=(0.014,))
    c_('YL', [(5.75, 0.31), (5.75, 0.115)], k=0.7)
    kap('YL', ('k', 6.88, 7.0, 0.18, 0.34, 0.02), 0.025, vida=0.07)
    kap('YL', ('d', 6.94, 0.225, 0.018), 0.0, k=0.8)
    kap('YL', ('k', 6.08, 6.2, 0.317, 0.357, 0.019), 0.02, k=0.7)
    kap('YR', ('k', 5.41, 5.73, 0.31, 0.587, 0.02), 0.02, vida=0.07, k=0.6)
    kap('YR', ('c', [(5.73, 0.235), (6.3, 0.255), (6.12, 0.705), (5.73, 0.705)]), -0.01, vida=0.085, k=0.6)
    c_('Y', [(6.93, 0.105), (6.93, 0.15)], k=0.5)
    # Ön camın altı: kara boyada iki sıra perçin, öndeki kısa dik sıralar
    c_('Y', [(6.89, 0.682), (7.25, 0.668), (7.5, 0.653), (8.0, 0.645), (8.13, 0.641)], k=0, vida=0.0305, cek=0.3)
    c_('Y', [(6.89, 0.654), (7.25, 0.635), (7.5, 0.617), (7.7, 0.604), (8.0, 0.603), (8.3, 0.606)], k=0, vida=0.0305, cek=0.3)
    c_('Y', [(8.075, 0.66), (8.075, 0.6)], k=0, vida=0.03, cek=0.3)
    c_('Y', [(8.145, 0.68), (8.145, 0.6)], k=0, vida=0.03, cek=0.3)
    c_('Y', [(8.29, 0.66), (8.29, 0.6)], k=0, vida=0.03, cek=0.3)
    # ---- Topların yeri: üst ve alt kaporta, oluk levhaları, alt omuz
    c_('YL', [(7.07, 0.128), (6.42, 0.108), (5.42, 0.113)], gen=1.1)
    c_('YR', [(7.02, 0.128), (6.42, 0.108), (5.42, 0.113), (5.23, 0.17)], gen=1.1)
    c_('YR', [(7.02, 0.13), (6.995, 0.04), (7.07, 0.005)], k=0.7)
    c_('Y', [(7.07, 0.0), (6.8, 0.0)], k=0.5)
    c_('Y', [(6.33, -0.02), (6.05, -0.045), (5.765, -0.085)], k=0.8, vida=0.09, voff=(0.016,))
    c_('Y', [(5.765, 0.11), (5.765, -0.085)], k=0.8, vida=0.055, voff=(0.016,))
    c_('Y', [(6.07, 0.09), (6.07, -0.035)], k=0, vida=0.045)
    kap('Y', ('c', [(6.32, -0.15), (6.04, -0.158), (6.04, -0.292), (6.32, -0.28)]), 0.02, vida=0.075, k=0.6)
    c_('Y', [(7.07, -0.09), (6.6, -0.11), (5.45, -0.13)], k=0.25, cek=0.8)
    c_('Y', [(7.07, -0.255), (6.55, -0.268), (5.9, -0.31), (5.25, -0.348)], k=0.9)
    OMUZ = [(7.07, -0.36), (6.3, -0.42), (5.45, -0.472), (4.9, -0.478), (4.1, -0.475), (3.83, -0.467)]
    c_('Y', OMUZ, gen=1.2, vida=0.11, voff=(0.022,))
    c_('Y', [(3.83, -0.467), (3.785, -0.32), (3.735, -0.31)], gen=1.1)
    ALT_O = [(3.735, -0.31), (3.735, -0.445), (3.66, -0.45), (3.625, -0.485), (3.0, -0.508), (1.7, -0.56), (1.0, -0.585)]
    c_('Y', ALT_O, gen=1.2, per=0.04, offs=(-0.02,))
    c_('Y', [(3.6, -0.535), (3.0, -0.555), (1.7, -0.61), (1.05, -0.632)], k=0, per=0.036, offs=(0.0,))
    c_('Y', [(2.3, -0.7), (1.05, -0.735)], k=0.5, per=0.036, offs=(-0.014, 0.014))
    # ---- Gövde çerçeveleri: iki sıra perçin
    for z_, a_, b_ in ((5.4, 1.25, -0.47), (4.965, 1.22, 0.78), (4.515, 1.17, -0.47), (3.685, 1.1, -0.3), (2.615, 1.05, 0.62), (2.615, 0.55, -0.57)):
        c_('G', [(z_, a_), (z_, b_)], k=0.9, gen=1.1, vida=0.062, voff=(-0.023, 0.023), kir=0.9)
    c_('G', [(2.88, 0.86), (2.88, 0.6)], k=0.6, vida=0.055, voff=(-0.02, 0.02))
    for z_, a_, b_ in ((0.92, 0.4, -0.23), (-1.34, -0.19, -0.79), (-4.3, 0.42, -0.6), (-5.0, 0.36, -0.58)):
        c_('G', [(z_, a_), (z_, b_)], k=0.8, vida=0.062, voff=(-0.022, 0.022), kir=0.8)
    ARKA = [(-5.36, 0.4), (-5.345, 0.15), (-5.33, -0.2), (-5.31, -0.6), (-5.31, -0.98)]
    c_('G', ARKA, gen=1.8, vida=0.06, voff=(-0.022,))
    for z_ in (5.28, 4.75, 3.76, 3.14, 2.66):
        c_('G', [(z_, -0.5), (z_, -0.9)], k=0.7, vida=0.07, voff=(0.02,))
    # Aralarda ince perçin sıraları: yanlarda sık dizilmiş ara çerçeveler
    sira_('G', [z_ for z_ in np.arange(5.28, 2.7, -0.115) if min(abs(z_ - q_) for q_ in (5.4, 4.965, 4.515, 3.685, 2.88, 2.615)) > 0.05], 0.72, -0.44, 0.042, kir=0.35, cek=0.75)
    sira_('G', np.arange(2.5, -1.3, -0.112), 0.62, -0.5, 0.042, kir=0.4, cek=0.9)
    sira_('G', [z_ for z_ in np.arange(-1.46, -5.3, -0.128) if abs(z_ + 4.3) > 0.05 and abs(z_ + 5.0) > 0.05], 0.7, -0.76, 0.042, kir=0.35, cek=0.8)
    sira_('G', (6.72, 6.58, 6.45, 6.1, 5.93, 5.6), 0.62, -0.4, 0.045, kir=0.3, cek=0.6)
    # Boyuna sıralar: omuzda takviye şeridi
    c_('Y', [(5.4, 0.79), (4.5, 0.775), (2.95, 0.757)], gen=1.1, vida=0.1, voff=(0.02,))
    c_('YL', [(4.52, 0.875), (3.7, 0.86), (2.93, 0.845)], k=0.7, vida=0.1, voff=(-0.018,))
    c_('YL', [(4.52, 0.835), (3.7, 0.822), (2.93, 0.805)], k=0.6, per=0.045, offs=(-0.012,))
    c_('YL', [(5.0, 0.79), (4.97, 0.795)], k=0.6)
    c_('YR', [(4.125, 0.675), (3.3, 0.645)], k=0.7, vida=0.065, voff=(0.02,))
    c_('YR', [(4.12, 0.7), (4.125, 0.62)], k=0.7)
    c_('YR', [(4.49, 0.72), (4.32, 0.715), (4.32, 0.655), (4.49, 0.66)], k=0.7, vida=0.05, voff=(-0.014,))
    kap('YR', ('d', 4.2, 0.78, 0.048), 0.02, gen=1.3)
    # Solda yakıt ikmal borusunun kabarığı: çevresi, ortasındaki kapak birleşimi, mandallar
    PROB = [(5.88, 0.725), (6.02, 0.64), (6.076, 0.534), (6.05, 0.45), (5.984, 0.39), (5.87, 0.34), (5.747, 0.31), (5.4, 0.262), (5.2, 0.255), (4.8, 0.27), (4.4, 0.285), (3.9, 0.325), (3.54, 0.36),
            (3.38, 0.42), (3.27, 0.5), (3.26, 0.56), (3.34, 0.63), (3.525, 0.7)]
    c_('YL', PROB, gen=1.3, vida=0.12, voff=(-0.03,), cek=0.4)
    c_('YL', [(5.425, 0.46), (4.8, 0.375), (4.3, 0.42), (3.68, 0.47)], k=0.9)
    c_('YL', [(5.4, 0.7), (4.9, 0.68), (4.3, 0.645), (3.58, 0.6), (3.58, 0.665), (3.52, 0.7)], k=0.9)
    c_('YL', [(5.425, 0.7), (5.425, 0.3)], k=0.8, vida=0.062, voff=(0.02,))
    c_('YL', [(3.69, 0.6), (3.69, 0.38)], k=0.4, vida=0.075, voff=(0.02,))
    for zc_ in (5.07, 4.54, 4.0):
        c_('YL', [(zc_ + 0.075, 0.672), (zc_ + 0.05, 0.735), (zc_ + 0.01, 0.73), (zc_ - 0.012, 0.69), (zc_ - 0.05, 0.64)], k=1.0, gen=1.3)
    # Solda kabarığın arkası: kulplu kapak, dökük köşeli levha, tutamak, yamuk ve perçinli levhalar
    kap('YL', ('k', 3.28, 3.54, 0.84, 0.975, 0.035), 0.05, gen=1.4)
    kap('YL', ('k', 3.06, 3.255, 0.638, 0.725, 0.043), 0.0, gen=1.2)
    kap('YL', ('k', 3.09, 3.225, 0.662, 0.702, 0.02), -0.05, k=0.8)
    kap('YL', ('c', [(3.175, 0.595), (3.025, 0.59), (3.035, 0.545), (3.075, 0.512), (3.125, 0.51)]), 0.03, k=0.8)
    kap('YL', ('c', [(3.09, 0.53), (2.6, 0.5), (2.6, 0.065), (2.975, 0.08), (3.11, -0.01)]), 0.012, vida=0.1, k=0.7)
    kap('YL', ('k', 2.985, 3.065, 0.325, 0.4, 0.012), -0.02, gen=1.2)
    kap('Y', ('k', 2.2, 2.405, 0.225, 0.42, 0.03), 0.012, k=0.8)
    kap('YL', ('d', 2.83, -0.36, 0.07), 0.02, gen=1.3, vida=0.09)
    kap('YL', ('k', 3.35, 3.46, -0.445, -0.37, 0.006), -0.03, k=0.8)
    kap('YL', ('c', [(3.71, 0.03), (3.3, 0.03), (3.29, -0.48), (3.62, -0.47), (3.71, -0.44)]), 0.01, vida=0.085, k=0.6)
    # Sağda: iki gömük havalandırma, köşeleri kesik iki levha, yakıt düzeninin levhası
    kap('YR', ('c', [(2.9, 0.403), (3.055, 0.405), (3.045, 0.285), (2.9, 0.277)]), -0.05, k=0.9)
    kap('YR', ('c', [(3.065, 0.405), (3.205, 0.41), (3.185, 0.285), (3.06, 0.282)]), -0.05, k=0.9)
    kap('YR', ('c', [(3.275, 0.0), (3.03, -0.005), (2.8, -0.17), (2.81, -0.45), (3.275, -0.43)]), 0.015, vida=0.085, k=0.7)
    kap('YR', ('c', [(3.72, 0.055), (3.28, 0.06), (3.28, -0.44), (3.4, -0.5), (3.6, -0.495), (3.72, -0.43)]), 0.02, vida=0.085, k=0.7)
    kap('YR', ('k', 2.99, 3.18, 0.695, 0.8, 0.045), 0.012, k=0.5)
    kap('Y', ('k', 2.59, 2.915, 0.56, 0.87, 0.02), 0.01, vida=0.08, k=0.7)
    # ---- Alt bant: bakım kapakları
    kap('Y', ('k', 4.725, 5.19, -0.645, -0.52, 0.03), 0.02, vida=0.09, k=0.8)
    kap('Y', ('k', 3.775, 4.1, -0.7, -0.612, 0.01), -0.015, vida=0.08, k=0.7)
    c_('Y', [(3.98, -0.665), (3.93, -0.655), (3.89, -0.665), (3.84, -0.655)], gen=1.5)
    c_('Y', [(2.3, -0.7), (2.3, -0.8)], k=0.8)
    # ---- Orta gövde: diskler, köşesi yuvarlak levha, takım yuvasının çevresi, üç yarıklı havalandırma
    kap('Y', ('d', -0.47, 0.088, 0.075), 0.02, gen=1.5)
    kap('Y', ('k', -1.85, -1.525, -0.04, 0.4, 0.06), 0.03, vida=0.095)
    kap('Y', ('k', -2.09, -1.9, -0.055, 0.03, 0.025), 0.0, k=0.45)
    c_('Y', [(1.01, -0.26), (1.01, -0.085), (0.96, -0.085), (0.86, -0.185)], k=0.8)
    c_('Y', [(0.965, -0.245), (0.15, -0.232), (0.08, -0.195), (0.05, -0.23), (-0.65, -0.236)], k=0.7, per=0.04, offs=(-0.014,))
    c_('Y', [(-0.65, -0.236), (-1.33, -0.2), (-4.0, -0.2)], k=0.4)
    kap('Y', ('c', [(-0.735, -0.49), (-0.82, -0.45), (-1.33, -0.37), (-1.33, -0.79), (-0.735, -0.79)]), 0.01, vida=0.075, k=0.8)
    c_('Y', [(-0.74, -0.755), (-1.32, -0.755)], k=0, vida=0.045)
    kap('Y', ('d', -1.08, -0.6, 0.107), 0.02, gen=1.5)
    c_('Y', [(-1.35, -0.77), (-2.6, -0.785), (-5.0, -0.8)], gen=1.2)
    # ---- Arka gövde: NAVY yazısının çevresi, kemerli kapak, dengeleyicinin altındaki sık vidalı bant
    c_('Y', [(-2.31, -0.27), (-2.8, -0.38), (-3.26, -0.5)], k=0.5, per=0.045, offs=(-0.012, 0.012))
    kap('Y', ('k', -3.44, -3.3, -0.535, -0.295, 0.006), 0.012, vida=0.065, k=0.4)
    kap('Y', ('k', -3.92, -3.59, -0.545, -0.295, 0.012), 0.015, vida=0.075, k=0.6)
    kap('Y', ('c', [(-2.62, -0.785), (-2.62, -0.58), (-2.645, -0.53), (-2.69, -0.505), (-2.74, -0.505), (-2.785, -0.53), (-2.81, -0.58), (-2.81, -0.785)]), 0.012, vida=0.062, k=0.8)
    c_('Y', [(-3.3, -0.55), (-3.97, -0.55)], k=0.5)
    c_('Y', [(-3.3, -0.56), (-3.3, -0.77)], k=0.5)
    c_('Y', [(-3.97, -0.53), (-3.97, -0.63), (-5.3, -0.68)], k=0.7)
    c_('Y', [(-4.0, -0.585), (-5.42, -0.6)], k=0, vida=0.062, voff=(-0.016, 0.016))
    kap('Y', ('k', -4.45, -4.31, -0.78, -0.63, 0.01), 0.02, vida=0.05, gen=1.3)
    kap('Y', ('c', [(-5.01, -0.77), (-5.3, -0.76), (-5.3, -0.965), (-5.1, -0.955), (-5.035, -0.9)]), 0.05, gen=1.3)
    kap('Y', ('k', -5.31, -5.01, -0.37, -0.115, 0.01), 0.03, vida=0.06, k=0.5)
    kap('Y', ('d', -4.657, -0.44, 0.085), 0.015, k=0.7)
    c_('Y', [(-4.32, 0.02), (-5.33, 0.0)], k=0.5, vida=0.06, voff=(-0.014,))
    # ---- Sırt: çerçeve bantları, ortada perçin sıraları, perçinli levhalar, kubbeler
    for z_ in (4.5, 3.9):
        c_('T', [(5.4, 0.04), (4.52, 0.04)] if z_ > 4 else [(4.5, 0.115), (2.92, 0.11)], k=0, vida=0.1)
        c_('T', [(5.4, -0.04), (4.52, -0.04)] if z_ > 4 else [(4.5, -0.115), (2.92, -0.11)], k=0, vida=0.1)
    c_('T', [(6.62, -0.02), (6.4, -0.02)], gen=1.5)
    for z_, k_1 in ((-2.05, 0.6), (-3.25, 0.7), (-3.72, 0.7), (-4.31, 0.9), (-4.94, 0.9)):
        c_('T', [(z_, 0.72), (z_, -0.72)], k=k_1, gen=1.2, per=0.045, offs=(0.018,), cek=1.3)
    for s_ in (1, -1):
        kap('T', ('k', -3.47, -3.35, 0.52 * s_, 0.6 * s_, 0.01), 0.02, vida=0.06, k=0.6)
        kap('T', ('k', -3.72, -3.55, 0.13 * s_, 0.57 * s_, 0.01), 0.015, vida=0.045, k=0.6)
        c_('T', [(-1.95, 0.655 * s_), (-5.33, 0.645 * s_)], k=0.6, per=0.05, offs=(-0.016 * s_,))
        kap('T', ('d', -5.18, 0.375 * s_, 0.1), 0.0, k=0.6)
        c_('T', [(-5.74, 0.0), (-5.74, 0.66 * s_)], k=0.8, per=0.04, offs=(0.016,))
        c_('T', [(-6.24, 0.0), (-6.24, 0.62 * s_)], k=0.8, per=0.04, offs=(0.016,))
    # ---- Çıplak metal kuyruk: levha birleşimleri, küçük kapak
    for z_ in (-5.74, -6.24):
        c_('G', [(z_, 0.22), (z_, -0.93)], k=0.9, gen=1.1, per=0.036, offs=(0.018,))
    c_('Y', [(-5.36, -0.06), (-6.68, -0.055)], k=0.7, per=0.04, offs=(0.014,))
    kap('Y', ('k', -5.99, -5.84, -0.81, -0.69, 0.006), -0.12, gen=1.4)
    sira_('G', np.arange(-5.45, -6.68, -0.08), 0.2, -0.9, 0.03, kir=0.5, cek=1.3)
    # ---- Karın: ortada omurga, çerçeveler, kapaklar (görsellerde az görünür; fotoğraflara göre)
    c_('B', [(3.7, 0.0), (2.35, 0.0)], k=0.8, per=0.045)
    c_('B', [(-1.4, 0.0), (-5.2, 0.0)], k=0.8, per=0.045)
    for z_ in (6.9, 6.2, 5.5, 3.72, 3.14, 2.4, -1.36, -1.95, -2.62, -3.3, -3.97, -4.62, -5.05):
        c_('B', [(z_, -0.5), (z_, 0.5)], k=0.7, per=0.04, offs=(-0.018, 0.018))
    for s_ in (1, -1):
        c_('B', [(7.0, 0.3 * s_), (5.5, 0.34 * s_)], k=0.6, per=0.045, offs=(0.016 * s_,))
        c_('B', [(3.7, 0.36 * s_), (1.05, 0.38 * s_)], k=0.6, per=0.045, offs=(0.016 * s_,))
        c_('B', [(-1.36, 0.4 * s_), (-5.25, 0.36 * s_)], k=0.6, per=0.045, offs=(0.016 * s_,))
        kap('B', ('k', 6.35, 6.75, 0.06 * s_, 0.25 * s_, 0.02), 0.02, vida=0.06)
        kap('B', ('k', 3.2, 3.6, 0.05 * s_, 0.28 * s_, 0.02), 0.02, vida=0.06)
        kap('B', ('k', -2.5, -2.05, 0.06 * s_, 0.3 * s_, 0.02), 0.02, vida=0.06)
        kap('B', ('k', -3.85, -3.42, 0.06 * s_, 0.28 * s_, 0.02), 0.02, vida=0.06)
    kap('B', ('k', 8.56, 8.72, -0.07, 0.07, 0.012), 0.0, vida=0.045)
    c_('B', [(-3.3, 0.03), (-6.2, 0.03)], k=0.6)
    c_('B', [(-3.3, -0.03), (-6.2, -0.03)], k=0.6)
    # Hava freni: çevre boyunca vida, ortada iki kiriş
    for v_ in (-0.29, -0.1, 0.1, 0.29):
        c_('F', [(2.25, v_), (0.98, v_)], k=0, vida=0.06)
    for z_ in (2.25, 1.62, 0.98):
        c_('F', [(z_, -0.3), (z_, 0.3)], k=0, vida=0.06)

    # ---- Kapalı takım kapaklarının çevresi (takım açıkken altında koyu yuva levhaları durur)
    c_('Y', [(0.965, -0.25), (0.965, -0.8)], gen=1.3, vida=0.07, voff=(-0.022,))
    c_('Y', [(-0.72, -0.339), (-0.72, -0.86)], gen=1.3, vida=0.07, voff=(0.022,))
    c_('Y', [(0.965, -0.795), (-0.72, -0.862)], gen=1.3, vida=0.07, voff=(0.022,))
    for s_ in (1, -1):
        c_('B', [(1.015, 0.236 * s_), (-0.61, 0.236 * s_)], gen=1.2, vida=0.08, voff=(0.02 * s_,))
        c_('B', [(-0.75, 0.38 * s_), (-1.27, 0.38 * s_)], gen=1.2)
        c_('B', [(5.42, 0.2 * s_), (3.785, 0.2 * s_)], gen=1.2, vida=0.08, voff=(0.02 * s_,))
    for z_, w_ in ((1.015, 0.55), (-0.72, 0.55), (-1.29, 0.42), (5.42, 0.2), (3.785, 0.2)):
        c_('B', [(z_, -w_), (z_, w_)], gen=1.2)
    c_('B', [(5.42, 0.0), (3.785, 0.0)], gen=1.2)
    # ---- Dikey kuyruk
    c_('Y', [(-2.31, 0.9), (-3.357, 1.007), (-3.886, 1.407), (-4.13, 1.6), (-4.7, 2.02), (-5.2, 2.42), (-5.7, 2.8)], k=0.8, per=0.05, offs=(0.014,))
    c_('Y', [(-0.7, 0.86), (-1.5, 0.875), (-2.31, 0.92)], k=0, vida=0.075)
    c_('Y', [(-5.643, 2.827), (-7.02, 2.75)], gen=1.5, vida=0.055, voff=(0.02,), kir=0.6)
    c_('Y', [(-6.812, 2.785), (-6.965, 3.13)], k=0, vida=0.032, vr=0.0055, voff=(0.0, 0.028))
    c_('Y', [(-5.8, 2.86), (-6.07, 3.075), (-6.14, 3.13)], k=0, vida=0.03, vr=0.005, voff=(0.0, 0.02))
    L1 = [(-6.23, 2.78), (-5.40, 2.093), (-5.34, 2.12), (-5.28, 2.075), (-5.34, 2.03), (-4.73, 1.28), (-4.68, 1.33), (-4.64, 1.29), (-4.7, 1.24), (-4.43, 0.91), (-4.14, 0.53)]
    c_('Y', L1, gen=1.3)
    L2 = [(-6.466, 2.764), (-6.17, 2.36), (-6.13, 2.3), (-6.08, 2.28), (-5.83, 1.907), (-5.89, 1.84), (-5.77, 1.83), (-5.743, 1.79), (-5.43, 1.05), (-5.5, 0.97), (-5.38, 0.95), (-5.14, 0.436)]
    c_('Y', L2, gen=1.1)
    HM = lambda y_: -5.518 - 0.42 * (y_ - 0.441)  # dümenin menteşesi
    for d_ in (0.065, 0.18):
        c_('Y', [(HM(2.55) + d_, 2.55), (HM(0.45) + d_, 0.45)], k=0, vida=0.085, vr=0.0075)
    c_('Y', [(-6.6, 2.76), (-6.55, 2.6), (-6.56, 2.5)], k=0.7)
    for q_ in np.arange(0.0, 1.0, 0.085):
        # Nervürler: hücum kenarı şeridinden L1'e; menteşenin önünden arkaya kısa sıralar
        a_ = (-4.2 - 1.42 * q_, 1.57 + 1.13 * q_)
        c_('Y', [a_, (a_[0] - 0.33 - 0.12 * (1 - q_), a_[1] - 0.17 - 0.06 * (1 - q_))], k=0.18, per=0.05, offs=(0.0,), kir=0.7, cek=0.8)
    c_('Y', [(-4.13, 1.585), (-4.657, 1.364)], k=0.9)
    c_('Y', [(-4.75, 1.25), (-5.42, 0.97)], k=0.3, per=0.05, offs=(0.0,), kir=0.7)
    c_('Y', [(-5.42, 2.05), (-5.8, 1.87)], k=0.3, per=0.05, offs=(0.0,), kir=0.7)
    for q_ in (0.2, 0.42, 0.64, 0.86):
        c_('Y', [(-4.72 - 0.66 * q_ * 1.0, 0.5 + 0.0 * q_), (-5.3 - 0.75 * q_, 1.9 + 0.35 * q_)], k=0, per=0.045, offs=(0.0,), kir=0.6)
    c_('Y', [(-3.886, 1.407), (-4.41, 0.94), (-4.73, 0.664)], gen=1.2, vida=0.085, voff=(-0.03, 0.03), vr=0.0075)
    c_('Y', [(-3.357, 0.607), (-4.143, 1.193)], gen=1.2, vida=0.085, voff=(-0.03, 0.03), vr=0.0075)
    c_('Y', [(-4.14, 0.53), (-4.43, 0.91)], k=0, vida=0.085, voff=(-0.032, 0.032), vr=0.0075)
    c_('Y', [(-4.71, 0.66), (-4.71, 0.48)], k=0, vida=0.08, vr=0.0075)
    c_('Y', [(-3.386, 0.607), (-4.0, 0.545), (-4.714, 0.464)], k=0.9, vida=0.075, voff=(0.024,), vr=0.0075)
    c_('Y', [(-3.36, 0.62), (-3.36, 0.98)], k=0.9, vida=0.075, voff=(-0.018, 0.018), vr=0.0075)
    kap('Y', ('c', [(-3.12, 0.985), (-3.12, 0.84), (-3.15, 0.785), (-3.2, 0.755), (-3.345, 0.75), (-3.345, 0.99)]), 0.02, vida=0.08)
    c_('Y', [(-5.29, 0.9), (-5.12, 0.45)], k=0.3, per=0.05, offs=(0.0,))
    c_('Y', [(-5.6, 0.94), (-5.72, 0.88), (-5.71, 0.85), (-5.585, 0.91), (-5.6, 0.94)], k=0.9)
    # Dümen: sık nervürler, ardındaki kiriş
    for y_ in np.arange(0.52, 2.44, 0.115):
        c_('Y', [(HM(y_) - 0.02, y_), (HM(y_) - 0.235, y_ - 0.075)], k=0.12, per=0.045, offs=(0.0,), kir=0.7, cek=1.3)
    c_('Y', [(-6.67, 2.464), (-5.97, 0.864), (-5.79, 0.46)], k=0.7, per=0.045, offs=(-0.014,))
    for y_ in (1.62, 0.907):
        kap('Y', ('c', [(HM(y_) + 0.03, y_ + 0.04), (HM(y_) - 0.09, y_ - 0.02), (HM(y_) - 0.075, y_ - 0.055), (HM(y_) + 0.045, y_ + 0.005)]), 0.03, k=0.9)
    kap('Y', ('d', -6.678, 2.643, 0.054), 0.03, gen=1.3)
    kap('Y', ('d', -6.678, 2.643, 0.03), 0.0, gen=1.2)
    # ---- Karın yüzgeçleri: hücum kenarına koşut dikiş, ortada kiriş, uçta yumuşak burun
    c_('V', [(-1.42, 0.98), (-1.74, 1.54)], k=0.8, per=0.045, offs=(-0.014,))
    c_('V', [(-1.5, 1.12), (-4.86, 1.08)], k=0.5, per=0.05, offs=(0.0,))
    c_('V', [(-1.68, 1.44), (-4.78, 1.23)], k=0.7, per=0.05, offs=(0.012,))
    for z_ in (-2.1, -2.7, -3.3, -3.9, -4.5):
        c_('V', [(z_, 0.93), (z_ - 0.02, 1.42 - 0.068 * (-1.7 - z_))], k=0.25, per=0.045, offs=(0.0,), kir=0.7)
    for z_ in (-4.27, -4.52):
        kap('V', ('k', z_ - 0.08, z_ + 0.08, 0.95, 0.985, 0.006), 0.0, k=0.7)

    # ---- Kanat: inen hücum kenarının menteşesi, kirişler, katlama yeri, kaburgalar; flap ve kanatçıkta sık sıralar
    c_('W', [(f8_zI(0.75) - 0.012, 0.75), (f8_zI(3.37) - 0.012, 3.37)], k=1.0, gen=1.5, vida=0.09, voff=(0.03,), kir=0.55)
    c_('W', [(f8_zO(3.41) - 0.012, 3.41), (f8_zO(5.3) - 0.012, 5.3)], k=1.0, gen=1.5, vida=0.09, voff=(0.03,), kir=0.55)
    c_('W', [(-0.175, 0.74), (-1.31, 3.37)], k=0.7, per=0.045, offs=(-0.016, 0.016))
    c_('W', [(-0.7, 0.74), (-1.6, 3.0), (-1.73, 3.37)], k=0.6, per=0.045, offs=(-0.016, 0.016))
    c_('W', [(-1.36, 3.4), (-2.62, 5.26)], k=0.6, per=0.045, offs=(-0.016, 0.016))
    c_('W', [(-1.78, 3.4), (-2.98, 5.3)], k=0.5, per=0.045, offs=(0.0,))
    c_('W', [(-2.72, 3.41), (-3.43, 5.3)], k=0.8, per=0.045, offs=(0.014,))
    c_('W', [(0.4, 0.74), (-1.02, 3.3)], k=0, per=0.045, offs=(0.0,), kir=0.7)
    c_('WU', [(-0.72, 3.18), (-1.5, 3.18)], k=0.5, vida=0.078, vr=0.011, cek=1.5)
    c_('W', [(-0.98, 3.345), (-2.08, 3.345)], k=0, per=0.04, offs=(0.0,))
    c_('W', [(-0.75, 3.425), (-2.86, 3.425)], k=0, per=0.04, offs=(0.0,))
    for x_ in np.arange(0.98, 3.3, 0.36):
        # Kaburgalar menteşeye dik: hücum kenarında, kutuda uçuş yönüne yakın
        zh_ = f8_zI(x_)
        c_('W', [(zh_ + 0.02, x_), (zh_ + 0.36 * 0.69 + 0.05, x_ + 0.36 * 0.725)], k=0.25, per=0.045, offs=(0.0,), kir=0.6)
        c_('W', [(zh_ - 0.04, x_), (f8_zT(x_) + 0.06, x_)], k=0, per=0.045, offs=(0.0,), kir=0.6)
    for x_ in np.arange(3.66, 5.2, 0.33):
        zh_ = f8_zO(x_)
        c_('W', [(zh_ + 0.02, x_), (zh_ + 0.17, x_ + 0.16)], k=0.25, per=0.045, offs=(0.0,), kir=0.6)
        c_('W', [(zh_ - 0.04, x_), (-2.72 - 0.376 * (x_ - 3.41) + 0.03, x_)], k=0, per=0.045, offs=(0.0,), kir=0.6)
    for x_ in np.arange(3.5, 5.3, 0.1):
        c_('W', [(-2.72 - 0.376 * (x_ - 3.41) - 0.02, x_), (-2.858 - 0.37 * (x_ - 3.39) + 0.02, x_)], k=0, per=0.05, offs=(0.0,), kir=0.5, cek=0.9)
    zf_ = lambda a: -1.605 - 0.37 * a
    for x_ in np.arange(0.84, 3.34, 0.19):
        if abs(x_ - 1.235) > 0.04:
            c_('W', [(f8_zT(x_) - 0.05, x_), (zf_(x_ + 0.1) + 0.03, x_ + 0.1)], k=0.1, per=0.05, offs=(0.0,), kir=0.5, cek=0.9)
    c_('W', [(zf_(0.74) + 0.1, 0.74), (zf_(3.36) + 0.1, 3.36)], k=0.6, per=0.045, offs=(0.012,))
    c_('W', [(f8_zT(0.74) - 0.07, 0.74), (f8_zT(3.36) - 0.07, 3.36)], k=0, per=0.04, offs=(0.0,))
    kap('WU', ('d', -1.17, 3.525, 0.06), 0.015, gen=1.2)
    kap('WU', ('d', -1.45, 3.9, 0.055), 0.015, gen=1.2)
    kap('WU', ('k', -0.95, -0.72, 2.0, 2.28, 0.03), 0.01, vida=0.06, k=0.6)
    for x_, z_ in ((1.35, 0.25), (2.05, -0.15), (2.75, -0.62), (3.9, -1.75), (4.5, -2.3)):
        kap('WL', ('k', z_ - 0.11, z_ + 0.11, x_ - 0.08, x_ + 0.08, 0.04), 0.03, vida=0.05)
    # Orta kesit: ön ve arka çerçeve, menteşe levhası, kanadın kökü boyunca dikişler
    c_('C', [(2.57, 0.6), (2.57, -0.6)], k=0.9, vida=0.06, voff=(-0.02, 0.02))
    c_('C', [(1.5, 0.62), (1.5, -0.62)], k=0.8, per=0.045)
    for s_ in (1, -1):
        c_('C', [(2.35, 0.665 * s_), (1.75, 0.66 * s_), (1.52, 0.6 * s_)], k=0.8, vida=0.08, voff=(0.018 * s_,))
        c_('C', [(1.5, 0.62 * s_), (-0.12, 0.62 * s_)], k=0.6, per=0.045, offs=(0.016 * s_,))
        c_('C', [(-0.115, 0.03 * s_), (-0.115, 0.62 * s_), (-0.78, 0.62 * s_), (-0.8, 0.7 * s_)], gen=1.3, per=0.045, offs=(0.018,))
        c_('C', [(-0.78, 0.62 * s_), (-1.72, 0.56 * s_)], k=0.6, per=0.045, offs=(0.016 * s_,))
        c_('C', [(-0.6, 0.08 * s_), (-1.3, 0.24 * s_)], k=0.5)
    for z_ in (1.0, 0.5, -1.2):
        c_('C', [(z_, 0.6), (z_, -0.6)], k=0, per=0.045, offs=(0.0,), kir=0.6)

    # ---- Yatay kuyruk: hücum kenarı, ucun birleşimi, kökten uca yelpaze gibi açılan kirişler, firar kenarına dik kaburgalar
    c_('S', [(-4.17, 0.72), (-6.24, 2.44)], k=0.8, per=0.045, offs=(-0.014,))
    c_('S', [(-6.22, 2.45), (-6.8, 2.45)], gen=1.2, per=0.045, offs=(-0.016,))
    for a_, b_ in ((-4.95, (-6.45, 2.44)), (-5.18, (-6.56, 2.44)), (-5.42, (-6.66, 2.44))):
        c_('S', [(a_, 0.72), b_], k=0.35, per=0.045, offs=(0.0,), kir=0.8)
    c_('S', [(-6.03, 0.72), (-6.7, 2.44)], k=0.5, per=0.05, offs=(0.012,))
    for x_ in np.arange(0.82, 2.42, 0.2):
        c_('S', [(-4.2 - 1.203 * (x_ - 0.72), x_), (-5.0 - 0.8 * (x_ - 0.72), x_ + 0.24)], k=0.12, per=0.05, offs=(0.0,), kir=0.6)
        c_('S', [(-5.46 - 0.72 * (x_ - 0.72), x_), (-6.03 - 0.39 * (x_ - 0.72), x_)], k=0, per=0.05, offs=(0.0,), kir=0.5, cek=0.8)
    # ---- Dış takım kapağı: kenar boyunca vidalar
    for p_ in ([(0.93, 0.03), (0.93, 0.5)], [(-0.69, 0.03), (-0.69, 0.5)], [(0.93, 0.03), (-0.69, 0.03)], [(0.93, 0.5), (-0.69, 0.5)], [(0.15, 0.03), (0.15, 0.5)]):
        c_('M', p_, k=0, vida=0.07)

    # doku.py'nin genel maskeleri: dikey kuyruk kendi bölgesinden (genel yatay kuyruk maskesi gövdenin yanını da alıyordu)
    tailplane = np.zeros_like(solid)
    fin = bolgeler(x, y, z, nx, ny, nz, pid)['dik'] & solid
    fus = solid & ~fin

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
    # Armanın altından geçen eğik dikişler ve sağda arka çubuğun ucundaki kapak (görsellerde armanın mavisi en çok bunlarda aşınmış)
    c_('YR', [(3.647, 0.434), (3.9, 0.388), (4.22, 0.322), (4.42, 0.32), (4.763, 0.274), (5.24, 0.172), (5.4, 0.13)], k=0.55, per=0.04, offs=(-0.013,))
    c_('YR', [(3.67, -0.124), (3.9, -0.01), (4.15, 0.058), (4.49, 0.183), (4.763, 0.286)], k=0.55, per=0.036, offs=(0.013,))
    c_('YL', [(4.748, 0.277), (4.437, 0.21), (4.1, 0.1), (3.75, 0.0)], k=0.55, per=0.038, offs=(0.013,))
    kap('YR', ('k', 3.76, 3.99, 0.08, 0.195, 0.025), 0.0, k=0.7)
    ci4 = np.flatnonzero(cover)
    d4 = [a_.reshape(-1)[ci4] for a_ in (x, y, z, nx, ny, nz, pid)]
    m4 = bolgeler(*d4)
    Y4 = yuzler(*d4, m4)
    for yz_, pts_, k_ in CIZ:
        # Kanat ve kuyruktaki sık küçük perçinler gövdenin vidalarından silik: 30 m'den kesik çizgi gibi duruyorlardı
        if yz_[0] in 'WSV' or yz_[0] == 'Y' and pts_[0][0] < -2.3 and min(p_[1] for p_ in pts_) > 0.42:
            k_ = dict(k_, kir=k_.get('kir', 1.0) * (0.42 if 'per' in k_ else 0.75))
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
    # ---- AN/ALE-29: karında art arda iki atıcı, 30'ar fişek dümdüz aşağı bakar (1966'dan beri). Tam çerçevesi belgelerde bulunamadı, yeri
    # yaklaşık: ana takım yuvasının ardı, karın yüzgeçlerinin arası. Gömük levha: ince kalkık çerçeve, vidalar, 5 × 6 yuvarlak fişek ağzı
    ALE, ALE_A, ALE_C = ((-1.12, 0.0), (-1.54, 0.0)), 0.042, 0.018  # yerleri (z, x), ağızların aralığı ve yarıçapı

    def ale_(a_, z0, x0):
        # Levhanın pikselleri: işaretli uzaklık, kenar boyunca koordinat, yarı boy, en yakın ağzın ortasına uzaklık (ağızların dışında 9), ağız başına 0–1
        j, sd, al, yb = a_.kutu(z0 - 0.148, z0 + 0.148, x0 - 0.127, x0 + 0.127, 0.008)
        u_, v_ = (a_.u[j] - z0) / ALE_A, (a_.v[j] - x0) / ALE_A + 0.5
        ku, kv = np.floor(u_), np.floor(v_)
        r_ = np.where((np.abs(ku + 0.5) < 3) & (np.abs(kv) < 2.6), np.hypot(u_ - ku - 0.5, v_ - kv - 0.5) * ALE_A, 9.0)
        return j, sd, al, yb, r_, hash3(ku.astype(np.int64) + 9, kv.astype(np.int64) + 5, ku.astype(np.int64) * 0 + int(-z0 * 100))

    for z0_, x0_ in ALE:
        a_ = Y4['B']
        j, sd, al, yb, r_, _ = ale_(a_, z0_, x0_)
        for q_ in (a_.h, a_.g, a_.c, a_.p, a_.b, a_.e):
            q_[j] *= 1 - np.clip(0.5 - sd / 0.004, 0, 1)  # karının dikişi ve perçinleri levhanın kenarında biter
        a_.oluk(j, seam(sd, 0.0022), 0.9)
        a_.b[j] = np.maximum(a_.b[j], 0.0012 * np.clip(-sd / 0.003, 0, 1) * np.clip((sd + 0.018) / 0.003, 0, 1))
        a_.h[j] = np.minimum(a_.h[j], -0.0024 * np.clip((ALE_C - r_) / 0.003 + 0.5, 0, 1))
        n_ = np.maximum(np.rint(2 * yb / 0.07), 1)
        a_.nokta(j, np.mod(al + yb, 2 * yb / n_) - yb / n_, sd + 0.009, max(0.0048, 0.0026 * RW), 1.6)
    h4, g4, c4, p4, b4, e4 = (np.zeros(len(ci4), np.float32) for _ in range(6))
    for a_ in Y4.values():
        h4[a_.i], g4[a_.i] = np.minimum(h4[a_.i], a_.h), np.minimum(g4[a_.i], a_.g)
        c4[a_.i], p4[a_.i] = np.maximum(c4[a_.i], a_.c), np.maximum(p4[a_.i], a_.p)
        b4[a_.i], e4[a_.i] = np.maximum(b4[a_.i], a_.b), np.maximum(e4[a_.i], a_.e)
    del Y4
    # İnce kaplama çerçeveler arasında hafif dalgalı: parlama düz plastik gibi kaymasın; ısınan kuyruk levhaları daha çok
    ds_ = (d4[6] == 1) & (d4[2] < -5.33) & ~m4['dik']
    h4 += g4 + b4 + ((0.0011 + 0.0012 * ds_) * (fbm(d4[0] * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5)).astype(np.float32)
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
    gov, kanal, dik, vent, kepce, kan, merk, yat, kapak, fren = (M[a_] for a_ in ('gov', 'kanal', 'dik', 'vent', 'kepce', 'kan', 'merk', 'yat', 'kapak', 'fren'))
    ust = NY > 0
    dis = gov & ~kanal
    tavan = M['tavan']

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

    ISR = np.zeros(len(X), np.float32)  # koyu yazı ve kırmızı ok: üstlerinde perçin başları ovulup açılmış

    def yazi_(yuz, png, z0, v0, h, renk, mix=0.94, en=None, egim=0.0, asin=0.3):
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
            V = (ge * s_e + yu * c_e) / h + 0.5
            i = a_.i[j]
            sol_ = (1 - asin * np.clip((0.6 * n_in[i] + 0.4 * n_to[i] - 0.5) / 0.12, 0, 1)) * (1 - min(1.0, 2.2 * asin) * asinm[i]) * np.where(pul_[i], 1 - min(0.8, 1.8 * asin), 1)
            t_ = maske(png, U, V, w, h) * sol_
            bas(a_, j, t_, renk * (1 + 0.16 * (n_or[i] - 0.5))[:, None], mix)
            if png == 'f8u_navy':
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

    # Millî işaretin koyu yerleri (arma gölgelendiricide çizilir, skin.ts nat 11): orada perçin başları ovulmuş, sıyrıklar açık durur
    def arma_(px, py, pz, r, tx, ty_, tz, bx, by, bz):
        q1 = ((X - px) * tx + (Y - py) * ty_ + (Z - pz) * tz) / r
        q2 = ((X - px) * bx + (Y - py) * by + (Z - pz) * bz) / r
        rr = np.hypot(q1, q2)
        an = np.mod(np.arctan2(q1, q2), 2 * np.pi / 5)
        an = np.minimum(an, 2 * np.pi / 5 - an)
        ax, ay = 0.3556 * math.cos(math.pi / 5) - 0.889, 0.3556 * math.sin(math.pi / 5)
        yildiz = ax * rr * np.sin(an) - ay * (rr * np.cos(an) - 0.889) > 0
        cubuk = (np.abs(q1) < 1.889) & (np.abs(q2) < 0.333) & (rr >= 1)
        ak_ = (np.abs(q1) < 1.778) & (np.abs(q2) < 0.222) & (np.abs(q2) > 0.074)
        return (rr < 1) & ~yildiz | cubuk & ~ak_, (rr < 1) | cubuk

    MAVI, ARMA = np.zeros(len(X), bool), np.zeros(len(X), bool)
    for s_ in (1, -1):
        for m_, q_ in ((dis & (YAN == s_) & (np.abs(NX) > 0.3), (0.7078 * s_, 0.115, 4.33, 0.478, 0, 0, -s_, 0, 1, 0)),
                       (kan & (YAN == s_) & (ust if s_ > 0 else ~ust), (3.42 * s_, 0.4325, -1.35, 0.64, -0.788, 0, 0.6157 * s_, 0.6157 * s_, 0, 0.788))):
            a_, b_ = arma_(*q_)
            MAVI |= m_ & a_
            ARMA |= m_ & b_
    hw_, ht_, hb_, hc_ = (np.interp(Z, HZ[:, 0], HZ[:, i_]) for i_ in (1, 2, 3, 4))
    kd_ = np.hypot(A - 0.7, Y - (-0.25 + (Z - 0.96) * 0.053))  # dış takım kapağında menteşeden uzaklık
    dkap = kapak & (A > 0.6) & (Z < 1.1) & (Z > -0.8)
    # Kapaklar kapalıyken gövdenin altındadır: boyaları orası gibi (dış kapağın üst yarısı gri, altı beyaz)

    # ---- Zemin: üstü ve yanları açık martı grisi, altı kirli beyaz; güneşte sararmış, levhalar ayrı tonda
    # Açıklık kullanıcının görsellerinden: gri, armanın beyazının 0,75–0,8'i (kirden sonra); flap ondan belirgin açık
    GRI, SICAK, SOGUK = lin(0xC7C7BE), lin(0xCECBBD), lin(0xBEC1BD)
    BEYAZ, KREM = lin(0xE1E1DB), lin(0xD8D4C5)
    AKKY = lin(0xE4E3DE)
    sn_ = np.interp(Z, [-5.3, -3, -1, 1, 2.5, 4, 5.5, 7, 8.3], [-0.74, -0.72, -0.68, -0.58, -0.5, -0.40, -0.35, -0.36, -0.42])
    alt_ = dis * yum((sn_ - Y) / 0.05 + 0.5 + 0.8 * (n_or - 0.5)) + 0.0
    alt_ = np.where(dkap, yum((kd_ - 0.30) / 0.03 + 0.5), alt_)
    alt_ = np.where(vent | fren | (kapak & ~dkap) | (kan & ~ust), 1.0, alt_)
    alt_ = np.where(yat & ~ust, 1.0, alt_).astype(np.float32)
    # Levhalar gerçek dikişlerle ayrılır
    iz_ = np.searchsorted([-5.0, -4.3, -3.3, -1.34, 0.92, 2.615, 3.685, 4.515, 4.965, 5.4, 6.3, 7.07, 7.84], Z)
    oz_ = np.interp(Z, [q_[0] for q_ in OMUZ[::-1]], [q_[1] for q_ in OMUZ[::-1]])
    oz_ = np.where(Z < 3.8, np.interp(Z, [q_[0] for q_ in ALT_O[::-1]], [q_[1] for q_ in ALT_O[::-1]]), oz_)
    iy_ = (Y > oz_).astype(np.int64) + (Y > np.interp(Z, [-1.3, 5.4, 5.5, 7.1], [0.5, 0.78, 0.11, 0.12])) + (Y > np.interp(Z, [-1.3, 5.4, 7.1], [9, 9, 0.68]))
    yn_ = YAN.astype(np.int64)
    on_i, on_d = Z - f8_zI(A), Z - f8_zO(A)
    slat = kan & (PI2 == 5) & np.where(A < 3.392, on_i > 0, on_d > 0)
    ik_ = np.where(A < 3.392, np.searchsorted([-0.1, 0.55, 1.05], (np.interp(A, [0.74, 3.37], [-0.175, -1.31]) - Z) + 0.0), 5 + (Z < np.interp(A, [3.4, 5.3], [-1.36, -2.62])) + (Z < np.interp(A, [3.41, 5.3], [-2.72, -3.43])))
    ik_ = np.where(PI2 == 2, 9, np.where(PI2 == 6, 10, np.where(slat, 11 + (A > 3.39), ik_))).astype(np.int64)

    def levha(t):
        # Levha başına 0–1 (t: ayrı bir dağılım)
        g_l = hash3(iz_ + 11 + t, iy_ + 3, yn_ * (iy_ < 3) + 5)
        k_l = hash3(np.searchsorted([1.7, 2.55, 3.39, 4.4], A) * (PI2 == 5) + 21 + t, ik_ + 7, yn_ + 2 * ust)
        y_l = hash3((A > 2.45).astype(np.int64) + (Z > -4.17 - 1.203 * (A - 0.72)) + 31 + t, yn_, 0 * yn_ + ust)
        d_l = hash3((PI2 == 4).astype(np.int64) + 2 * (Z > -3.36) + 41 + t, (Z < -5.43 - 0.42 * (Y - 1.05)).astype(np.int64) + (Z < -4.43 - 0.81 * (Y - 0.91)), yn_)
        m_l = hash3(np.searchsorted([-0.78, -0.115, 1.5, 2.57], Z) + 51 + t, (A > 0.62).astype(np.int64), yn_ * (A > 0.62))
        return np.where(kan, k_l, np.where(yat, y_l, np.where(dik, d_l, np.where(merk, m_l, g_l)))).astype(np.float32)

    h_, hr_ = levha(0), levha(200)
    ton = np.clip(0.5 + 0.9 * (n_ta - 0.5) + 0.25 * (hr_ - 0.5), 0, 1)[:, None]
    K = SOGUK * (1 - ton) + SICAK * ton
    K = 0.45 * GRI + 0.55 * K
    b_ton = np.clip(0.25 + 1.6 * (n_bu - 0.42) + 0.6 * np.clip((-0.42 - Y) / 0.3, 0, 1) * dis, 0, 1)[:, None]
    bz_ = BEYAZ * (1 - b_ton) + KREM * b_ton
    K = K * (1 - alt_[:, None]) + bz_ * alt_[:, None]
    # Flap ve kanatçığın üstü de beyaz (1955 düzeni): gri kanadın arkasında açık şerit
    kum = ((PI2 == 2) | (PI2 == 6)) & ust
    boya(0.92 * kum, AKKY)
    # Hava ağzının kaportası, uyarı okunun içinde beyaz; tepeye doğru griye döner
    okic = dis * (Z > 7.0) * orta(np.maximum(Y - np.interp(Z, [7.005, 7.25, 7.747, 8.25, 8.39], [-0.17, -0.12, 0.035, 0.185, 0.2]), np.interp(Z, [7.005, 7.25, 7.5, 7.747, 8.0, 8.25, 8.39], [-0.17, -0.195, -0.255, -0.31, -0.357, -0.385, -0.397]) - Y), 0.02)
    boya(okic * np.interp(Z, [7.1, 7.4, 8.1, 8.4], [0.6, 0.8, 0.93, 0.95]), lin(0xDEDCD3))
    boya(0.35 * dis * (Z > 7.07) * (Y < np.interp(Z, [q_[0] for q_ in AGIZ[::-1]], [q_[1] for q_ in AGIZ[::-1]])) * (1 - okic) * np.interp(Z, [7.07, 8.4], [0.2, 1.0]), lin(0xDAD9D1))
    # Yanlarda yukarıdan aşağı yumuşak kolonlar, sırtta enine: çerçeve aralarında kir ve güneş ayrı işler
    kol = (fbm(Z * 7.5 + 3, np.where(np.abs(NY) > 0.7, X, Y) * 0.55, YAN * 4 + 1, 3).astype(np.float32) - 0.5) * (dis | dik)
    K = K * (1 + 0.09 * (n_ge - 0.5) + 0.15 * (n_bu - 0.5) + 0.10 * (h_ - 0.5) * (1 - 0.4 * alt_) + 0.10 * kol)[:, None]
    K = K * (1 + (n_ta - 0.5)[:, None] * np.array([0.03, 0.0, -0.05], np.float32) + (hr_ - 0.5)[:, None] * np.array([0.015, 0.0, -0.022], np.float32))
    # Güneş gören üst yüzler sararıp açılır, yanlar biraz soğuk
    K = K * (1 + 0.05 * np.clip(NY, 0, 1) * (1 - alt_))[:, None]
    K = (K * (1 + 0.055 * (n_or - 0.5) + 0.045 * (n_in - 0.5) + 0.035 * (n_to - 0.5))[:, None] * np.array([1.006, 0.997, 0.975], np.float32)).astype(np.float32)
    # Yakıt borusunun kabarığı krem rengi; omuzun altındaki bant sararmış
    doldur('YL', ('c', PROB), lin(0xBDB6A0), 0.35, 0.03)
    om_ = dis * (Z < 7.07) * (Z > 0.95) * yum((oz_ - Y) / 0.03 + 0.5) * yum((Y - oz_ + 0.22) / 0.06)
    boya(0.30 * om_, lin(0xC6BC9F))
    for yz_, sk_, ton_, _ in KAP:
        if ton_:
            for ad_ in yuz_(yz_):
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + orta(sd) * ton_ * 1.7)[:, None]

    # ---- Hava kanalı: gri zeytin çıplak metal, içeri doğru kararır; dudağı bej, tavanı (radomun altı) kara
    ici = yum((8.42 - Z) / 1.15)
    kn_ = lin(0x7E7C73) * (1 + 0.30 * (n_or - 0.5) + 0.22 * (n_bu - 0.5) + 0.12 * (n_in - 0.5))[:, None]
    kn_ = kn_ * (1 - 0.45 * np.clip((g_((9, 9, 1.6), 25) - 0.5) / 0.2, 0, 1))[:, None]
    kn_ = kn_ * (1 - 0.95 * ici[:, None]) + lin(0x1C1C1A) * 0.95 * ici[:, None]
    boya(kanal * 1.0, kn_)
    boya(tavan * orta(Z - 8.365, 0.006), lin(0x1D1E1F))
    dudak = gov * orta(8.392 - Z, 0.004) * (Z < 8.46) * (Y < 0.235)
    boya(0.95 * dudak, lin(0xD8D5C8) * (1 + 0.2 * (n_in - 0.5))[:, None])

    # ---- Çıplak metal kuyruk: ısı levhaları kahve ve mavi menevişler, düşey bantlar, güneşte parlak
    ark_ = np.interp(Y, [-0.98, -0.6, -0.2, 0.15, 0.4], [-5.31, -5.31, -5.33, -5.345, -5.36])
    kuy = gov * orta(Z - ark_, 0.004)
    SER = ((-5.30, 0xB3AAA0), (-5.46, 0xC9C1B7), (-5.60, 0xB0A69B), (-5.74, 0xC6BEB4), (-5.88, 0xB2A89D), (-6.02, 0xC3BBB1), (-6.13, 0xADA398), (-6.24, 0xC7BFB5), (-6.38, 0xB5AB9F), (-6.52, 0xBFB6AB), (-6.63, 0xA69B8F), (-6.72, 0x94887C))
    zs_ = Z + 0.03 * (n_or - 0.5) + 0.03 * (g_((2.2, 2.2, 0.4), 31) - 0.5)
    mt_ = np.stack([np.interp(-zs_, [-q_[0] for q_ in SER], [float(lin(q_[1])[c_i]) for q_ in SER]) for c_i in range(3)], -1)
    mt_ = mt_ * np.array([1.02, 0.98, 0.92])
    mt_ = mt_ * (1 - np.clip((NY - 0.12) / 0.6, 0, 1) * np.interp(Z, [-6.7, -6.3, -5.6, -5.36], [0.14, 0.24, 0.34, 0.38]) * (0.7 + 0.6 * n_bu))[:, None]
    mt_ = mt_ * (1 - 0.34 * np.exp(-((Z - ark_ + 0.05) / 0.12) ** 2) * np.clip(0.3 + NY, 0, 1) * (0.6 + 0.8 * n_or))[:, None]
    mt_ = mt_ * (1 - 0.38 * np.exp(-((A - 0.235) / 0.055) ** 2) * (NY > 0.5) * np.clip((Z + 6.62) / 0.25, 0, 1) * np.clip((-5.42 - Z) / 0.08, 0, 1))[:, None]
    us_ = np.clip((Y + 0.06) / 0.04 + 0.5, 0, 1)  # y −0,06 dikişinin üstü açık, altı aşağı doğru kahveye döner
    al_ = yum((-0.18 - Y) / 0.6)
    mt_ = mt_ * (1 + us_[:, None] * np.array([0.11, 0.11, 0.14]) - np.clip((0.1 - Y) / 0.4, 0, 1)[:, None] * np.array([0.08, 0.07, 0.04])) * (1 - al_[:, None] * np.array([0.20, 0.19, 0.14]))
    ince = fbm(Z * 34, np.arctan2(Y + 0.4, A) * 1.4 + 3 * YAN, Z * 0 + 2, 3)
    mt_ = mt_ * (1 + 0.42 * (ince - 0.5) + 0.34 * (n_bu - 0.5) + 0.24 * (n_or - 0.5) + 0.10 * (n_in - 0.5))[:, None]
    # Isı lekeleri: [z, açı y, yarıçap z, yarıçap y, renk, güç]
    for z0_, y0_, rz_, ry_, c_1, gu_ in ((-5.5, 0.12, 0.10, 0.14, 0x8C90A0, 0.34), (-5.68, 0.05, 0.08, 0.2, 0x979BAB, 0.28), (-6.05, 0.1, 0.12, 0.2, 0x9498A8, 0.28), (-5.55, -0.3, 0.09, 0.3, 0x96816E, 0.36), (-5.98, -0.42, 0.10, 0.34, 0x7F6B5A, 0.40),
                                         (-6.35, -0.25, 0.10, 0.3, 0x9A8370, 0.34), (-6.48, 0.02, 0.09, 0.2, 0x9FA2B0, 0.26), (-6.58, -0.55, 0.12, 0.3, 0x6F5D4F, 0.42), (-5.42, -0.62, 0.08, 0.3, 0x5C5248, 0.48), (-6.25, -0.75, 0.3, 0.16, 0x64574C, 0.36)):
        lk_ = np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * gu_ * np.clip(0.35 + 2.4 * (g_((4, 4, 4), z0_ * 7) - 0.38), 0, 1.3)
        mt_ = mt_ * (1 - lk_[:, None]) + lin(c_1) * (1 + 0.3 * (n_in - 0.5))[:, None] * lk_[:, None]
    kuy_m = kuy
    boya(kuy, mt_)
    # Boyanın kenarı: metalin hemen önünde koyu, yanık ince çizgi
    K *= (1 - 0.3 * np.exp(-((Z - ark_ - 0.002) / 0.006) ** 2) * dis * (np.abs(Z + 5.33) < 0.1))[:, None]
    # Lüle dudağı: parlak halka, gerisinde is
    boya(gov * orta(Z + 6.694, 0.004) * 0.85, lin(0xB9AFA6) * (1 + 0.3 * (n_in - 0.5) + 0.3 * (ince - 0.5))[:, None])
    ic_k = gov * (NX * X + NY * (Y + 0.4) < -0.3) * (Z < -5.5)
    boya(ic_k * 0.95, lin(0x37322D) * (1 + 0.4 * (n_or - 0.5))[:, None])
    # Soğutma kepçeleri kuyrukla aynı mat metal, uçları kahve
    kp_ = lin(0xB4ACA2) * (1 + 0.18 * (n_or - 0.5) + 0.12 * (n_in - 0.5) + 0.16 * (n_bu - 0.5))[:, None]
    kq_ = yum((-5.95 - Z) / 0.6)[:, None]
    kp_ = kp_ * (1 - 0.55 * kq_) + lin(0x82776C) * 0.55 * kq_
    boya(kepce * 1.0, kp_)

    # ---- Hücum kenarları: kanat, kuyruk, yatay kuyruk ve karın yüzgecinde boyasız ince şerit; sınırı düz, ufak ufak dökük
    METAL = lin(0x8D8E95)
    ml_ = METAL * (1 + 0.14 * (n_or - 0.5) + 0.12 * (n_in - 0.5) + 0.10 * (g_((3, 3, 30), 6) - 0.5))[:, None]
    ml_ = ml_ * (1 - 0.35 * np.clip((n_bu - 0.52) / 0.2, 0, 1)[:, None] * np.array([0.8, 0.9, 1.0], np.float32))
    hk_ = np.where(A < 3.392, np.interp(A, [0.5, 3.392], [2.86, -0.269]), np.interp(A, [3.392, 5.25, 5.36], [0.173, -2.113, -2.62]))
    kn1 = np.where(A < 3.392, (hk_ - Z) * 0.679, (hk_ - Z) * np.interp(A, [3.4, 5.2, 5.3], [0.63, 0.63, 0.25]))
    kenar = np.where(kan | merk & (A > 0.45), kn1, 9.0)
    kenar = np.where(yat, (np.interp(A, [0.5, 2.44, 2.6, 2.75], [-3.83, -6.2, -6.385, -6.7]) - Z) * 0.64, kenar)
    fz_ = np.interp(Y, [q_[0] for q_ in F8_DHK], [q_[1] for q_ in F8_DHK])
    kenar = np.where(dik & (Y > 1.2), (fz_ - Z) * 0.61, kenar)
    # Sırt yüzgecinin ön kenarı: üstte, perçin sırasına kadar
    sirt_y = np.interp(Z, [-3.886, -3.357, -2.31, -0.7], [1.407, 1.007, 0.9, 0.86])
    kenar = np.where(dik & (Z > -3.886), np.where(Z > -2.31, 0.3, (sirt_y - Y) * 0.9 + 0.036), kenar)
    ev_ = 0.724 * A - 0.69 * Y
    kenar = np.where(vent, (np.interp(ev_, [1.0, 1.54], [-1.34, -1.63]) - Z) * 0.88, kenar)
    gen_ = np.where(dik, 0.036, np.where(yat, 0.026, np.where(vent, 0.03, 0.03)))
    dok = 0.006 * np.clip((n_in - 0.56) / 0.12, 0, 1) + 0.005 * np.clip((n_to - 0.6) / 0.1, 0, 1)
    met = orta(kenar - gen_ - dok, 0.0045) * np.where(vent, np.clip((n_bu - 0.38) / 0.1, 0, 1), 1.0)
    # Kuyruk tepesinin önü boyayla kararmış; yatay kuyruğun ucu mat gri, en ucu kahverengi yanık
    met = met * (1 - 0.65 * (dik & (Y > np.interp(Z, [-7.02, -5.643], [2.75, 2.827]))))
    uc_ = yat * orta(2.45 - A)
    met = np.maximum(met, uc_)
    ml_ = ml_ * (1 - uc_[:, None]) + lin(0xA7A6A3) * (1 + 0.16 * (n_or - 0.5) + 0.12 * (n_bu - 0.5))[:, None] * uc_[:, None]
    uc2 = yat * orta(2.69 - A, 0.006)
    ml_ = ml_ * (1 - uc2[:, None]) + lin(0x8B7F73) * (1 + 0.6 * (n_in - 0.5) + 0.5 * (n_or - 0.5))[:, None] * uc2[:, None]
    boya(met, ml_)
    K *= (1 - 0.40 * np.exp(-((kenar - gen_ - 0.005) / 0.004) ** 2) * (1 - met))[:, None]

    # ---- Kara yerler: radom, burnun üstündeki parlama önleyici, dikey kuyruğun tepesi
    rz_ = np.interp(Y, [0.05, 0.13, 0.35, 0.54, 0.75], [8.51, 8.5, 8.46, 8.43, 8.43])
    radom = gov * orta(rz_ - Z) * (Z > 8.35)
    ra_ = lin(0x43433F) * (1 + 0.20 * (n_bu - 0.5) + 0.12 * (n_or - 0.5) + 0.10 * (n_in - 0.5) - 0.12 * (Z < 8.9))[:, None]
    ra_ = ra_ * (1 + 0.12 * np.clip((Y - 0.3) / 0.3, -1, 1))[:, None]
    boya(radom, ra_)
    # Radomun arkasında bej conta
    boya(gov * orta(np.abs(rz_ - Z - 0.014) - 0.012, 0.004) * (Y < 0.53) * (Z > 8.3) * 0.7, lin(0xC4C1B4))
    pay_ = np.interp(Z, [6.9, 7.25, 7.5, 7.75, 8.0, 8.43], [0.634, 0.618, 0.6, 0.575, 0.553, 0.532])
    # Kayan kapağın ön kemeri gövde renginde: kara boya yalnız önünde ve altında
    kem_ = orta(np.interp(Z, [6.863, 6.938, 6.993, 7.038, 7.071, 7.103, 7.131, 7.153, 7.173, 7.176], [0.711, 0.72, 0.744, 0.785, 0.842, 0.927, 1.007, 1.087, 1.167, 9.0]) - Y, 0.004)
    mat = dis * orta(pay_ - Y, 0.004) * orta(6.886 - Z, 0.004) * (1 - radom) * (1 - kem_)
    boya(mat, lin(0x262624) * (1 + 0.24 * (n_or - 0.5) + 0.2 * (n_in - 0.5) + 0.2 * (n_bu - 0.5))[:, None])
    tz_ = np.interp(Z, [-7.02, -5.643], [2.75, 2.827])
    tepe = dik * orta(tz_ - Y, 0.004)
    boya(tepe, lin(0x67625B) * (1 + 0.26 * (n_or - 0.5) + 0.14 * (n_in - 0.5) + 0.34 * (n_bu - 0.5) + 0.25 * np.clip((Z + 6.35) / 0.4, 0, 1) * (Y < 3.1))[:, None])

    # ---- Hava ağzının kırmızı uyarı oku, içindeki yazılar
    KIRMIZI, AK, SIYAH = lin(0xB4392C), lin(0xE2E0D6), lin(0x35342F)
    ky_ = KIRMIZI * (1 + 0.16 * (n_or - 0.5) + 0.12 * (n_in - 0.5) - 0.12 * np.clip((n_bu - 0.5) / 0.2, 0, 1))[:, None]
    OK_ = {'YL': [(7.0, -0.163), (7.247, -0.081), (7.5, -0.005), (7.747, 0.0737), (8.0, 0.152), (8.25, 0.212), (8.392, 0.224), (8.392, 0.19), (8.25, 0.163), (8.0, 0.0895), (7.747, 0.0074), (7.5, -0.0737), (7.237, -0.1525),
                  (7.5, -0.2158), (7.747, -0.2737), (8.0, -0.321), (8.25, -0.349), (8.392, -0.356), (8.392, -0.391), (8.25, -0.387), (8.0, -0.3737), (7.747, -0.3316), (7.5, -0.279), (7.247, -0.2158)],
           'YR': [(7.005, -0.179), (7.253, -0.097), (7.747, 0.063), (8.0, 0.138), (8.253, 0.202), (8.392, 0.212), (8.392, 0.178), (8.253, 0.153), (8.0, 0.082), (7.747, -0.002), (7.221, -0.165),
                  (7.5, -0.2295), (7.747, -0.289), (8.0, -0.342), (8.253, -0.3737), (8.392, -0.385), (8.392, -0.422), (8.253, -0.4126), (8.0, -0.3916), (7.747, -0.34), (7.5, -0.289), (7.253, -0.2295)]}
    for ad_, pts_ in OK_.items():
        a_ = F[ad_]
        j, sd, _, _ = a_.cokgen(pts_)
        i = a_.i[j]
        t_ = orta(sd) * (1 - 0.5 * np.clip((0.4 * n_in[i] + 0.6 * n_to[i] - 0.66) / 0.03, 0, 1)) * (1 - 0.55 * asinm[i]) * (dis[i] & ~tavan[i])
        bas_i(i, 0.97 * t_, ky_[i])
        ISR[i] = np.maximum(ISR[i], 0.8 * t_)
    yazi_('YL', 'f8u_jet', 8.005, 0.123, 0.052, AK, 0.94, 0.16, 16.5, 0.15)
    yazi_('YR', 'f8u_jet', 8.0, 0.111, 0.052, AK, 0.94, 0.15, 16.5, 0.15)
    yazi_('YL', 'f8u_intake', 7.985, -0.344, 0.047, AK, 0.92, 0.33, -8.0, 0.25)
    yazi_('YR', 'f8u_intake', 7.995, -0.364, 0.047, AK, 0.92, 0.35, -8.0, 0.25)
    yazi_('YL', 'f8u_danger', 8.053, -0.128, 0.056, KIRMIZI, 0.95, 0.33, 6.3, 0.12)
    yazi_('YR', 'f8u_danger', 8.055, -0.144, 0.056, KIRMIZI, 0.95, 0.32, 6.3, 0.12)
    for ad_, dy_ in (('YL', -0.004), ('YR', -0.018)):
        doldur(ad_, ('c', [(8.232, dy_ - 0.093), (8.262, dy_ - 0.091), (8.262, dy_ - 0.081), (8.292, dy_ - 0.097), (8.262, dy_ - 0.117), (8.262, dy_ - 0.107), (8.232, dy_ - 0.109)]), KIRMIZI, 0.95)

    # ---- Kokpitin yanı: koltuk uyarısının iki üçgeni, kurtarma oku
    for ad_ in ('YL', 'YR'):
        a_ = F[ad_]
        for z0_, z1_, zu_, yt_, yu_ in ((6.642, 6.845, 6.75, 0.578, 0.43), (6.38, 6.59, 6.48, 0.583, 0.44)):
            j, sd, _, _ = a_.cokgen([(z1_, yt_ - 0.006), (z0_, yt_ + 0.006), (zu_, yu_)])
            i = a_.i[j]
            kn_1 = np.clip(1 + sd / 0.012, 0, 1)[:, None]
            bas_i(i, 0.95 * orta(sd) * (1 - 0.12 * np.clip((n_to[i] - 0.55) / 0.1, 0, 1)), (lin(0xC44C41) * (1 - kn_1) + lin(0xBA3B32) * kn_1) * (1 + 0.10 * (n_in[i] - 0.5))[:, None])
    SARI = lin(0xE2C02C)

    def ok_(ad_, z0, y0, z1, y1, h, w):
        # Kurtarma oku: (z0, y0) kuyruğu, (z1, y1) ucu; sarı, siyah çerçeveli, içinde yazı
        L = math.hypot(z1 - z0, y1 - y0)
        tz, ty = (z1 - z0) / L, (y1 - y0) / L
        p_ = lambda s_, t_: (z0 + s_ * tz - t_ * ty, y0 + s_ * ty + t_ * tz)
        b_ = L - 1.05 * w
        cz_ = [p_(0, -h / 2), p_(b_, -h / 2), p_(b_ - 0.012, -w / 2), p_(L, 0), p_(b_ - 0.012, w / 2), p_(b_, h / 2), p_(0, h / 2)]
        doldur(ad_, ('c', cz_), SARI, 0.96)
        cerceve(ad_, ('c', cz_), 0.009, SIYAH, 0.9, 0.003)
        m_ = p_(b_ * 0.5 + 0.006, 0)
        yazi_(ad_, 'f8u_rescue', m_[0], m_[1], h * 0.66, SIYAH, 0.92, b_ * 0.84, math.degrees(math.atan2(y1 - y0, z1 - z0)), 0.2)

    ok_('YL', 5.575, 0.562, 6.0, 0.615, 0.078, 0.112)
    ok_('YR', 5.51, 0.475, 5.92, 0.612, 0.08, 0.115)
    doldur('YR', ('k', 6.47, 6.56, 0.682, 0.698, 0.008), lin(0x17181A), 0.95)
    for z0_, z1_, y0_ in ((8.05, 8.125, 0.571), (7.95, 7.99, 0.567)):
        doldur('YR', ('k', z0_, z1_, y0_ - 0.005, y0_ + 0.005, 0.003), lin(0xB6B4AB), 0.8)

    # ---- Yazılar ve işaretler: NAVY, bakım uyarıları
    yazi_('YL', 'f8u_navy', -3.39, -0.232, 0.336, lin(0x35322C), 0.97, 1.16, 2.0, 0.27)
    yazi_('YR', 'f8u_navy', -3.428, -0.23, 0.336, lin(0x35322C), 0.97, 1.16, 2.0, 0.27)
    yazi_('YR', 'f8u_fuel', 3.472, -0.107, 0.036, SIYAH, 0.9, 0.305, -1.0, 0.1)
    yazi_('YR', 'f8u_vent', 3.472, -0.152, 0.036, SIYAH, 0.9, 0.3, -1.0, 0.1)
    cerceve('YR', ('d', 3.475, -0.245, 0.057), 0.011, lin(0xB4412F), 0.9)
    yazi_('YR', 'f8u_lower', 1.695, -0.115, 0.036, SIYAH, 0.9, 0.185, asin=0.1)
    yazi_('YR', 'f8u_missile', 1.7, -0.16, 0.036, SIYAH, 0.9, 0.2, asin=0.1)
    yazi_('YR', 'f8u_warning', -3.87, -0.606, 0.05, lin(0xB8372E), 0.97, 0.28, 1.5, 0.05)
    # Kanadın üstünde katlama yerinin iki yanında kırmızı WARNING: harflerin tepesi öne, okunuş yönü sağa (−x)
    if 'f8u_warning' not in YZ_:
        maske('f8u_warning', np.zeros(1), np.zeros(1), 1, 1)
    for sg_ in (1, -1):
        for xm_, zm_ in ((2.92, -1.345), (3.53, -1.64)):
            i = np.flatnonzero(kan & ust & (YAN == sg_) & (np.abs(A - xm_) < 0.2) & (np.abs(Z - zm_) < 0.14))
            eg_ = math.radians(26.5)
            da, dz_ = A[i] - xm_, Z[i] - zm_
            u_ = da * math.cos(eg_) - dz_ * math.sin(eg_)
            v_ = da * math.sin(eg_) + dz_ * math.cos(eg_)
            t_ = maske('f8u_warning', -sg_ * u_ / 0.3 + 0.5, v_ / 0.052 + 0.5, 0.3, 0.052)
            bas_i(i, 0.96 * t_ * (1 - 0.08 * np.clip((n_in[i] - 0.5) / 0.1, 0, 1)), lin(0xBC3E34))
    # Küçük talimat satırları
    for k_ in range(3):
        satir('YL', 5.33, 5.18, 0.915 - 0.022 * k_, 0.015, SIYAH, 3 + k_, 0.5)
        satir('YR', 5.05, 4.9, 0.9 - 0.022 * k_, 0.015, SIYAH, 13 + k_, 0.5)
    satir('Y', 6.18, 6.1, 0.305, 0.015, SIYAH, 7, 0.55)
    satir('Y', 6.98, 6.9, 0.17, 0.015, SIYAH, 8, 0.5)
    satir('Y', 3.42, 3.33, -0.395, 0.014, SIYAH, 9, 0.5)
    satir('Y', -4.33, -4.43, -0.61, 0.015, SIYAH, 10, 0.5)
    satir('Y', -1.56, -1.7, 0.02, 0.015, SIYAH, 11, 0.45)
    satir('M', 0.7, 0.45, 0.44, 0.016, SIYAH, 12, 0.5)
    satir('M', -0.2, -0.45, 0.44, 0.016, SIYAH, 15, 0.5)
    # Gömük havalandırmaların içi, üç yarıklı kapağın yarıkları, kuyruk lambalarının camı
    KOYU = lin(0x1B1C1B)
    for sk_ in (('c', [(2.93, 0.392), (3.045, 0.395), (3.036, 0.3), (2.985, 0.297)]), ('c', [(3.09, 0.395), (3.192, 0.4), (3.174, 0.3), (3.13, 0.297)])):
        doldur('YR', sk_, KOYU, 0.55, 0.012)
    for ac_ in (90, 210, 330):
        a_1, a_2 = -1.08 + 0.055 * math.cos(math.radians(ac_)), -0.6 + 0.055 * math.sin(math.radians(ac_))
        d_1, d_2 = 0.028 * math.cos(math.radians(ac_)), 0.028 * math.sin(math.radians(ac_))
        serit('Y', [(a_1 - d_1, a_2 - d_2), (a_1 + d_1, a_2 + d_2)], 0.02, KOYU, 0.75)
    doldur('Y', ('d', -6.678, 2.643, 0.029), lin(0xBDBCB2), 0.6)
    doldur('Y', ('k', -6.717, -6.637, 2.521, 2.567, 0.022), lin(0xDDDDD8), 0.9)
    doldur('Y', ('k', 3.1, 3.215, 0.67, 0.694, 0.012), KOYU, 0.45, 0.008)
    # Radomun iki yanındaki perçinli levha: sağda gövde renginde değil, radomla aynı, kenarı açık
    cerceve('YR', ('k', 8.58, 8.7, 0.32, 0.48, 0.01), 0.008, lin(0x5C5E60), 0.6)
    doldur('B', ('k', 8.56, 8.72, -0.07, 0.07, 0.012), lin(0x9B9C9A), 0.8)

    # ---- AN/ALE-29 atıcıları: mat gri fenolik blok, ağızları koyu, kenarları ince açık halka
    ALEM = np.zeros(len(X), np.float32)
    for z0_, x0_ in ALE:
        a_ = F['B']
        j, sd, _, _, r_, q_ = ale_(a_, z0_, x0_)
        i = a_.i[j]
        ALEM[i] = np.maximum(ALEM[i], orta(sd))
        bas_i(i, 0.92 * orta(sd), lin(0xBDBBB2) * (1 + 0.2 * (n_in[i] - 0.5))[:, None])
        bas_i(i, 0.95 * orta(sd + 0.018, 0.003), lin(0x918F87) * (1 + 0.3 * (n_or[i] - 0.5))[:, None])
        bas_i(i, 0.85 * orta(np.abs(r_ - ALE_C - 0.0012) - 0.0022, 0.0026), lin(0xB9B7AE))
        bas_i(i, 0.95 * orta(r_ - ALE_C + 0.0022, 0.0026), lin(0x6B6962) * (0.8 + 0.4 * q_)[:, None])

    # ---- Dikiş ve perçin: ortası koyu, çevresi kirli (2026-12-26, F-100D'nin reçetesi: çizgi boyanın içinde kaybolmaz, kir ona yaslanır)
    kara = np.maximum(np.maximum(radom, mat), tepe)
    gvd_ = dis | kapak | fren | merk
    # Kanat ve kuyrukta çizgiler daha belirsiz (görsellerde güneş gören levhalarda ince, kahve gri)
    cz_ = np.where(kuy_m > 0.5, 0.42, np.where(gvd_, 0.56, np.where(dik, 0.38, 0.38))).astype(np.float32)
    pz_ = np.where(kuy_m > 0.5, 0.46, np.where(gvd_, 0.68, np.where(dik, 0.50, 0.43))).astype(np.float32)
    # Kir her dikişe eşit dolmaz: yarım metrelik parçalar soluk, parçalar koyu (baştan sona aynı koyulukta çember, fıçı gibi duruyordu)
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)
    acik = np.clip(1 - kara - ISR, 0, 1) * ~MAVI  # açık boya: perçin başı kirli koyu; kara boyada, yazıda ve armanın mavisinde ovulmuş açık
    # Perçin sırasının çukurunda kir: çerçeve aralığınca yumuşak koyu kolonlar; dümende ve ağzın kaportasında en belirgin
    boya(np.clip(cek * np.where(kuy_m > 0.5, 0.15, np.where(dis & (Z > 7.0), 0.15, np.where(gvd_, 0.08, np.where(dik, 0.10, 0.07)))) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - kara), KAH * 1.9)
    boya(np.clip(halo * 1.35, 0, 1) * (0.08 + 0.25 * lek) * (0.45 + 0.55 * ky_) * (1 - kara) * np.where(gvd_, 1.0, 0.55) * (1 - 0.4 * kuy_m), KAH * 1.7)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.12 + 0.18 * lek) * acik * np.where(gvd_, 1.0, 0.6), KAH * 1.5)
    boya(np.clip(cv * 1.5, 0, 1) * np.clip(cz_ * ky_ * (0.72 + 0.55 * n_or), 0, 0.9) * np.where(kara > 0.5, 0.6, 1), KAH * np.where(gvd_, 0.8, 1.25)[:, None])
    # Çerçevelerin ardında yukarıdan aşağı bulaşık: rüzgâr ve yağmur dikişin kirini geriye sürer
    sm_ = np.zeros(len(X), np.float32)
    for z0_, gu_ in ((7.07, 0.7), (6.28, 0.45), (5.4, 1.0), (4.965, 0.7), (4.515, 0.9), (3.685, 0.9), (2.88, 0.45), (2.615, 1.0), (0.92, 0.7), (-0.72, 0.5), (-1.34, 0.8), (-1.9, 0.5), (-2.62, 0.5), (-3.3, 0.45), (-3.97, 0.6), (-4.3, 0.9), (-5.0, 0.8)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.012) / 0.05) ** 1.5))
    sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    boya(0.28 * sm_ * dis * (1 - kara) * (1 - kuy), lin(0x5F584B)[None])
    # Vida ve perçin başları: açık boyada kirli koyu nokta, kara boyada, yazıda, kırmızı okta ve armanın mavisinde ovulmuş açık metal
    nk_ = np.clip(pr * 1.75, 0, 1)
    boya(nk_ * np.clip(pz_ * (0.70 + 0.6 * n_or), 0, 0.95) * acik * (1 - 0.6 * ALEM), KAH * 0.8)
    boya(nk_ * np.maximum.reduce([0.62 * mat * (0.4 + np.clip((n_or - 0.34) / 0.2, 0, 1)), 0.75 * tepe, 0.30 * radom, 0.72 * ISR * np.clip((n_or - 0.30) / 0.2, 0, 1)]), lin(0xBDBBB2)[None])
    boya(nk_ * np.where(kan, 0.62, 0.9) * MAVI * np.clip((n_or - 0.26) / 0.2, 0, 1), lin(0xF4F2EC)[None])

    # ---- Dökülmüş boya: altından mavimsi parlak metal; alt gövdede koyu, yağlı
    DOK, DOKK = lin(0x7F828C), lin(0x4B4841)
    chip = np.zeros(len(X), np.float32)

    def siyrik(yuz, pts, gen=0.006, guc=0.9, koyu=False):
        gen = gen * (0.85 if koyu else 0.95)
        for ad_ in yuz_(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = F[ad_].dogru(p0_, p1_, pay=gen * 2.5 + 0.02)
                i = F[ad_].i[j]
                q = np.clip((1.0 - np.abs(d) / gen + 3.2 * (n_in[i] - 0.52) + 1.6 * (n_to[i] - 0.5)) / 0.3, 0, 1) * m * guc
                bas_i(i, q * 0.95, DOKK if koyu else DOK)
                if not koyu:
                    chip[i] = np.maximum(chip[i], q)

    # Solda: kokpitin arkasındaki çerçevelerin köşeleri, dökük köşeli kapak, top kaportasının üst kenarı
    for p_, g_1 in (([(5.37, 0.93), (5.37, 0.8), (5.29, 0.785)], 0.017), ([(4.97, 0.97), (4.97, 0.82)], 0.012), ([(5.0, 0.965), (5.1, 0.96), (5.13, 1.08)], 0.011), ([(5.12, 1.03), (5.16, 0.99)], 0.008),
                    ([(3.55, 0.95), (3.54, 0.975), (3.4, 0.98)], 0.012), ([(3.27, 0.95), (3.26, 0.86), (3.31, 0.835)], 0.014), ([(5.37, 0.55), (5.37, 0.72)], 0.009), ([(4.78, 0.672), (4.72, 0.667)], 0.012),
                    ([(4.42, 0.655), (4.24, 0.65)], 0.007), ([(5.77, 0.1), (5.44, 0.108)], 0.018), ([(5.62, 0.05), (5.58, 0.03)], 0.009), ([(2.56, 0.6), (2.31, 0.59)], 0.013), ([(3.07, 0.42), (3.0, 0.31)], 0.01),
                    ([(2.63, 0.13), (2.615, 0.08)], 0.01), ([(2.57, 0.94), (2.5, 0.88)], 0.012), ([(5.9, 0.7), (5.95, 0.665)], 0.009), ([(6.07, 0.59), (6.08, 0.5)], 0.006), ([(4.0, 0.66), (4.0, 0.62)], 0.009),
                    ([(3.42, 0.03), (3.3, 0.035)], 0.008)):
        siyrik('YL', p_, g_1)
    # Sağda: ayrı yerlerde
    for p_, g_1 in (([(4.53, 1.12), (4.48, 0.98)], 0.018), ([(5.37, 0.8), (5.33, 0.755)], 0.013), ([(5.375, 0.66), (5.36, 0.6)], 0.01), ([(4.97, 1.02), (4.96, 0.9)], 0.011), ([(3.65, 1.02), (3.63, 0.92)], 0.01),
                    ([(6.25, 0.46), (6.31, 0.36)], 0.009), ([(6.77, 0.44), (6.775, 0.36)], 0.012), ([(6.8, 0.23), (6.87, 0.2)], 0.007), ([(7.84, 0.4), (7.76, 0.4)], 0.013), ([(7.84, 0.3), (7.87, 0.23)], 0.011),
                    ([(4.25, 0.83), (4.17, 0.835)], 0.01), ([(2.56, 0.9), (2.5, 0.88)], 0.011)):
        siyrik('YR', p_, g_1)
    for p_, g_1 in (([(7.03, 0.12), (7.04, 0.03)], 0.012), ([(6.1, 0.05), (6.13, -0.04)], 0.014), ([(5.78, -0.1), (5.76, -0.07)], 0.014), ([(5.42, -0.09), (5.41, -0.2)], 0.012)):
        siyrik('YR', p_, g_1, 0.85, True)
    # Alt omuz ve bandın köşeleri: koyu, yağlı L biçimli dökülmeler
    for p_, g_1 in (([(7.05, -0.27), (7.05, -0.36), (6.99, -0.365)], 0.013), ([(6.52, -0.3), (6.44, -0.3), (6.43, -0.36)], 0.012), ([(5.24, -0.42), (5.24, -0.462), (5.14, -0.465)], 0.013), ([(4.8, -0.465), (4.56, -0.463)], 0.009),
                    ([(4.5, -0.38), (4.5, -0.465)], 0.012), ([(3.72, -0.44), (3.64, -0.45), (3.6, -0.49), (3.46, -0.49)], 0.011), ([(5.46, -0.55), (5.45, -0.6)], 0.013), ([(5.2, -0.53), (5.19, -0.6), (5.13, -0.63)], 0.011),
                    ([(4.74, -0.52), (4.73, -0.56)], 0.01), ([(2.2, -0.6), (2.14, -0.6)], 0.009), ([(1.97, -0.615), (1.9, -0.625)], 0.011), ([(2.31, -0.77), (2.42, -0.78)], 0.009), ([(3.74, -0.65), (3.74, -0.72)], 0.011),
                    ([(-4.32, -0.655), (-4.32, -0.77), (-4.42, -0.775)], 0.012), ([(-4.44, -0.65), (-4.38, -0.64)], 0.008), ([(1.01, -0.74), (1.02, -0.78)], 0.012), ([(-0.74, -0.755), (-0.82, -0.76)], 0.007), ([(-1.3, -0.77), (-1.31, -0.82)], 0.009)):
        siyrik('Y', p_, g_1, 0.9, True)
    # Takım kapağının kenarları mavi metal
    for p_, g_1 in (([(0.95, 0.02), (0.72, 0.015)], 0.012), ([(0.62, 0.02), (0.45, 0.02)], 0.009), ([(-0.7, 0.04), (-0.71, 0.4)], 0.009), ([(-0.7, 0.02), (-0.45, 0.02)], 0.009), ([(0.95, 0.5), (0.93, 0.44)], 0.011), ([(-0.68, 0.51), (-0.5, 0.51)], 0.009),
                    ([(0.22, 0.26), (0.13, 0.31), (0.13, 0.4)], 0.008), ([(0.01, 0.17), (-0.07, 0.23)], 0.009), ([(0.18, 0.02), (0.14, 0.06)], 0.009)):
        siyrik('M', p_, g_1)
    # Karın yüzgeçleri: hücum kenarında dökülme, yüzünde kısa çizikler
    for p_, g_1 in (([(-1.42, 1.06), (-1.5, 1.2)], 0.02), ([(-1.62, 1.44), (-1.7, 1.54)], 0.018), ([(-2.2, 1.0), (-2.32, 1.01)], 0.007), ([(-2.75, 1.34), (-2.85, 1.33)], 0.007), ([(-3.3, 1.18), (-3.42, 1.2)], 0.007), ([(-4.05, 1.12), (-4.13, 1.14)], 0.007),
                    ([(-3.62, 1.29), (-3.72, 1.28)], 0.006), ([(-4.66, 1.26), (-4.78, 1.24)], 0.012), ([(-1.85, 1.02), (-1.95, 1.015)], 0.008)):
        siyrik('V', p_, g_1, 0.62, True)
    # Kanadın üstü: orta kesidin kenarı, inen kenarın iç ucu, menteşe boyunca tek tük, uçta
    for sg_, li_ in ((1, (([(2.45, 0.7), (2.0, 0.695), (1.82, 0.675), (1.73, 0.6), (1.72, 0.53)], 0.012), ([(1.5, 0.63), (1.47, 0.56), (1.475, 0.47)], 0.013), ([(1.47, 0.36), (1.45, 0.31), (1.4, 0.3)], 0.016))),
                     (-1, (([(2.35, -0.54), (2.45, -0.6), (2.47, -0.68)], 0.012), ([(1.9, -0.66), (1.72, -0.62), (1.55, -0.57), (1.5, -0.5)], 0.014), ([(2.3, -0.7), (2.15, -0.7)], 0.01)))):
        for p_, g_1 in li_:
            siyrik('C', p_, g_1)
    for sg_, li_ in ((1, (([(-0.02, 0.82), (-0.16, 0.77)], 0.014), ([(1.05, 1.82), (0.96, 1.79)], 0.012), ([(-0.03, 2.4), (-0.08, 2.38)], 0.011), ([(0.14, 2.19), (0.17, 2.17)], 0.01), ([(-0.95, 2.05), (-0.99, 2.18)], 0.01), ([(-0.93, 1.9), (-0.96, 1.86)], 0.009), ([(-0.35, 1.36), (-0.37, 1.41)], 0.008),
                          ([(-0.68, 3.68), (-0.86, 3.62)], 0.012), ([(-1.02, 4.3), (-1.3, 4.05)], 0.008), ([(0.67, 0.92), (0.58, 0.95)], 0.009), ([(1.38, 0.73), (1.42, 0.75)], 0.01), ([(1.18, 1.68), (1.12, 1.7)], 0.008))),
                     (-1, (([(1.42, 0.8), (1.36, 0.88)], 0.012), ([(1.12, 1.0), (1.07, 1.1)], 0.012), ([(0.94, 1.2), (0.92, 1.28)], 0.01), ([(1.12, 1.88), (1.03, 1.9)], 0.01), ([(-0.5, 3.8), (-0.55, 3.92)], 0.01), ([(-0.9, 1.72), (-0.94, 1.95)], 0.01), ([(-1.12, 2.22), (-1.14, 2.3)], 0.009),
                           ([(0.65, 0.74), (0.6, 0.75)], 0.008), ([(-1.05, 4.12), (-1.1, 4.2)], 0.01)))):
        a_ = F['WU']
        for p_, g_1 in li_:
            for p0_, p1_ in zip(p_[:-1], p_[1:]):
                j, d, _, m = a_.dogru(p0_, p1_, pay=0.05)
                i = a_.i[j]
                q = np.clip((1.0 - np.abs(d) / g_1 + 3.2 * (n_in[i] - 0.52) + 1.6 * (n_to[i] - 0.5)) / 0.3, 0, 1) * m * (YAN[i] == sg_)
                bas_i(i, q * 0.95, DOK)
                chip[i] = np.maximum(chip[i], q)
    # Sırt: kuyruğun önünde, arkadaki kenarlarda
    siyrik('T', [(-2.38, 0.36), (-2.42, 0.46)], 0.022)
    siyrik('T', [(-2.6, 0.27), (-2.64, 0.31)], 0.011)
    # Armanın üstü: eğik dikişte ovulmuş boya, arka çubuğun ucundaki kapağın açık çerçevesi, kırmızı çubukta sıyrık (sağ ve sol ayrı)
    def ovuk(yuz, pts, gen, guc=0.95, sik=0.52, renk=0xF6F4EE):
        for ad_ in yuz_(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = F[ad_].dogru(p0_, p1_, pay=gen * 2.5 + 0.02)
                i = F[ad_].i[j]
                q = np.clip((1.0 - np.abs(d) / gen + 3.2 * (n_in[i] - sik) + 1.8 * (n_to[i] - 0.5)) / 0.3, 0, 1) * m * guc
                bas_i(i, q, lin(renk))

    cerceve('YR', ('k', 3.76, 3.99, 0.08, 0.195, 0.028), 0.017, lin(0xECEAE3), 0.9)
    ovuk('YR', [(4.02, 0.362), (4.1, 0.352), (4.17, 0.334), (4.23, 0.322)], 0.013)
    ovuk('YR', [(4.03, 0.318), (4.07, 0.312)], 0.009)
    ovuk('YR', [(4.52, 0.31), (4.72, 0.284)], 0.006, 0.8)
    ovuk('YR', [(3.92, -0.004), (4.14, 0.056)], 0.005, 0.8, 0.5)
    ovuk('YR', [(5.02, 0.146), (5.06, 0.158), (5.09, 0.174)], 0.007)
    ovuk('YL', [(4.74, 0.274), (4.55, 0.236)], 0.007, 0.8)
    ovuk('YL', [(4.08, 0.095), (3.86, 0.035)], 0.006, 0.85, 0.5)
    ovuk('YL', [(5.21, 0.1), (5.21, 0.13)], 0.009)
    ovuk('YL', [(3.62, 0.105), (3.57, 0.107)], 0.007)
    ovuk('Y', [(4.545, -0.1), (4.545, 0.02)], 0.006, 0.7, 0.55)
    # Kanattaki armada katlama yerinin cıvata sırası ve kirişe koşut ince sıyrıklar
    for z0_, z1_, x_ in ((-0.74, -1.48, 3.18), (-0.9, -1.36, 3.215)):
        ovuk('WU', [(z0_, x_), (z1_, x_)], 0.011, 0.85, 0.55, 0x8B8D95)
    cz2_ = np.clip((fbm((X * 0.6157 + Z * 0.788 * YAN) * 74, (X * 0.788 - Z * 0.6157 * YAN) * 9, Z * 0 + 17, 2).astype(np.float32) - 0.72) / 0.05, 0, 1)
    boya(0.55 * cz2_ * MAVI * kan * np.clip((n_bu - 0.42) / 0.12, 0, 1), lin(0xF4F2EC)[None])
    # Levha ve kapak kenarlarında kendiliğinden dökülme: köşelerde daha çok, öbek öbek; üstte mavimsi metal, altta koyu ve yağlı, çevresi kirli
    yp_ = np.where(dis, np.interp(Z, [-5.3, -1.5, 2.4, 3.2, 8.4], [0.66, 0.6, 0.72, 1.0, 1.0]), np.where(merk, 0.8, np.where(vent | dkap, 0.8, np.where(dik, 0.42, np.where(kan & ust, 0.52, 0.4)))))
    yp_ = yp_ * (0.25 + 0.85 * np.clip((g_((1.3, 1.3, 1.1), 57) - 0.40) / 0.16, 0, 1)) * (1 - kara) * (1 - met) * (1 - kuy) * (1 - ALEM) * (1 - 0.75 * ARMA)
    kd_q = np.clip((0.42 * ken * yp_ + 1.5 * (n_in - 0.5) + 0.9 * (n_to - 0.5) - 0.50) / 0.07, 0, 1) * (ken > 0.06) * (yp_ > 0.05)
    kd_q = kd_q.astype(np.float32)
    alt_k = np.clip((oz_ + 0.03 - Y) / 0.05, 0, 1) * dis + 1.0 * (vent | (fren > 0))
    K *= (1 - 0.2 * np.clip(4 * kd_q * (1 - kd_q), 0, 1))[:, None]
    boya(0.93 * kd_q, DOK * (1 - alt_k[:, None]) * (1 + 0.5 * (n_to - 0.5))[:, None] + DOKK * alt_k[:, None])
    chip = np.maximum(chip, kd_q * (1 - alt_k))
    # Serpilmiş küçük dökülmeler: basılan ve sürtünen yerlerde öbek öbek
    yer = np.maximum.reduce([0.40 * merk * ust, 0.35 * (dis & (Z > 2.6) & (Z < 5.6) & (Y > 0.55)), 0.38 * (kan & ust & (kenar > 0) & (kenar < 0.09)), 0.25 * (kan & ust & (np.abs(np.where(A < 3.39, on_i, on_d)) < 0.05)), 0.32 * (vent | dkap)]).astype(np.float32)
    yer = yer * np.clip((g_((2.0, 2.0, 1.7), 55) - 0.5) / 0.16, 0, 1)
    sc = np.clip((g_((40, 40, 34), 61) - (0.835 - 0.16 * yer)) / 0.05, 0, 1) * (yer > 0.03) * (1 - met)
    boya(0.85 * sc, DOK[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - kara)
    K *= (1 + 0.13 * cx_ * (1 - MAVI))[:, None]
    chip = np.maximum(chip, sc)

    # ---- Akış izleri, kir ve is
    cev_ = np.arctan2(Y - hc_, A)
    en_ = np.where(gov | dik, Y * 1.0 + 0.5 * A, A)  # akışa dik koordinat
    s1 = fbm(en_ * 24 + 3 * YAN, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32)
    s2 = fbm(en_ * 62 + 5 * YAN, Z * 1.6 + 9, Z * 0 + 7, 2).astype(np.float32)
    iz = np.clip((0.6 * s1 + 0.4 * s2 - 0.47) / 0.16, 0, 1) * yum((g_((1.3, 1.3, 0.7), 70) - 0.36) / 0.3)
    K = K * (1 - (0.045 * iz * np.where(kan | yat, 0.6, 1.0))[:, None] * (1 - kara)[:, None] * np.array([0.92, 1.0, 1.14], np.float32))
    # Gövde yanlarında çerçeve aralığınca sık düşey kir şeritleri (yağmur ve yıkama)
    d1 = fbm(Z * 13.0 + 2 * YAN, cev_ * 1.1 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, cev_ * 1.9 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * (dis & (Z < 8.4)) * np.clip(1 - np.abs(NY) * 0.55, 0, 1)
    dus = dus * np.interp(Z, [-5.3, -3, 0, 2.6, 5.2, 7.0, 7.2, 8.4], [0.8, 0.85, 1.0, 0.9, 0.7, 0.7, 1.0, 0.9])
    K = K * (1 - (0.08 * dus * (1 - kara) * (1 - 0.7 * kuy) * (1 - 0.6 * ISR))[:, None] * np.array([0.93, 1.0, 1.10], np.float32))
    # Kapakların ve dikişlerin altından süzülen ince kir çizgileri
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.8, 2.95, 5.4, 0.34), (0.56, 2.59, 2.92, 0.3), (-0.2, -4.0, -1.33, 0.3), (0.02, -5.3, -4.3, 0.36), (-0.55, -3.97, -3.3, 0.18), (0.42, -4.3, -1.4, 0.34), (0.45, 5.45, 6.9, 0.3), (-0.05, 5.45, 6.4, 0.22), (0.62, 0.1, 2.5, 0.3)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(0.22 * sz_ * ak_ * dis * (np.abs(NX) > 0.25) * (1 - 0.6 * ISR) * (1 - 0.7 * ARMA), lin(0x6B6050)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((-1.95, 0.05, 0.5), (-2.06, 0.03, 0.6), (-2.5, 0.05, 0.35), (-2.85, 0.06, 0.4), (-3.25, 0.035, 0.75), (-3.46, 0.03, 0.4), (-3.73, 0.035, 0.75), (-3.96, 0.04, 0.45), (-4.32, 0.035, 0.85), (-4.6, 0.05, 0.4), (-4.94, 0.03, 0.95), (-5.1, 0.05, 0.5), (4.51, 0.04, 0.8), (3.69, 0.035, 0.6),
                         (5.42, 0.035, 0.6), (2.92, 0.05, 0.6)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1))
    K = K * (1 - (0.35 * bant)[:, None] * np.array([0.94, 1.0, 1.08], np.float32))
    # Kuyruğun dibinde sırt: is ve yağ, geriye doğru koyulaşır
    boya(np.clip(0.42 * dis * np.clip((NY - 0.25) / 0.3, 0, 1) * np.exp(-((A - 0.12) / 0.17) ** 2) * np.interp(Z, [-5.3, -4.2, -2.9, -2.3], [1.0, 0.85, 0.35, 0.0]) * (0.25 + 1.1 * np.clip((0.5 * n_or + 0.5 * n_bu - 0.36) / 0.24, 0, 1)), 0, 0.55) * (1 - kuy), lin(0x5C584F)[None])
    # Karın: yağ ve toz, sarı kahve; omuzun altından başlar, geriye doğru artar
    kf = yum((oz_ - 0.02 - Y) / 0.35) * (dis | fren) * np.interp(Z, [-5.3, -3, -1, 2, 5, 7.0, 8.4], [0.9, 0.85, 0.8, 0.75, 0.7, 0.5, 0.25])
    kf = kf * (0.45 + 0.9 * np.clip((0.5 * s1 + 0.5 * n_or - 0.38) / 0.25, 0, 1))
    boya(np.clip(0.15 * kf, 0, 0.32) * (1 - kuy) * (1 - 0.6 * ALEM), lin(0x857F73)[None])
    boya(np.clip(0.12 * yum((-0.75 - NY) / 0.25) * (dis | fren) * (0.45 + 0.9 * np.clip((0.6 * s1 + 0.4 * n_or - 0.40) / 0.22, 0, 1)) * np.interp(Z, [-5.3, 0, 3, 7], [1, 0.9, 0.5, 0.3]), 0, 0.5) * (1 - kuy), lin(0x5F5B53)[None])
    # Atıcıların ardında dümdüz geriye zayıf gri is
    for z0_, x0_ in ALE:
        ge = z0_ - 0.146 - Z
        boya(np.clip(0.42 * (dis & (NY < -0.6)) * np.clip(ge / 0.02, 0, 1) * np.clip(1 - ge / 0.42, 0, 1) ** 1.3 * np.clip(1.3 - np.abs(X - x0_) / 0.115, 0, 1) * (0.35 + 1.1 * np.clip((fbm(X * 40, Z * 1.5, Z * 0 + 23, 2).astype(np.float32) - 0.36) / 0.3, 0, 1)), 0, 0.5), lin(0x57564F)[None])
    # Kanat: uçuş yönünde ince izler, menteşe ve katlama yerinin arkasında kir; altında yağ
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
    kwu = (kan & ust | merk) * np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.05 * kwu)[:, None] * np.array([0.9, 1.0, 1.2], np.float32))
    mz_ = np.where(A < 3.39, -on_i, -on_d)
    K = K * (1 - (0.26 * (kan & ust & (PI2 == 5)) * np.clip(1 - np.abs(mz_ - 0.03) / 0.07, 0, 1) * (0.3 + 1.1 * n_or))[:, None])
    K = K * (1 - (0.30 * (kan & ust) * np.exp(-((A - 3.392) / 0.02) ** 2) * (Z > -2.9))[:, None])
    # Menteşelerden ve flap yarığından geriye sızan yağ: ince, akış yönünde
    gz_ = np.where(A < 3.39, np.minimum(mz_ - 0.02, 9), 9.0)
    boya(0.18 * (kan & ust & (PI2 == 5)) * np.clip(gz_ / 0.02, 0, 1) * np.clip(1 - gz_ / 0.32, 0, 1) * np.clip((fbm(A * 26 + 7 * YAN, Z * 0.7, Z * 0 + 29, 3).astype(np.float32) - 0.55) / 0.12, 0, 1), lin(0x6A604E)[None])
    kwl = (kan & ~ust) * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.13 + (yat & ~ust) * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.10
    boya(kwl * (1 - 0.5 * met), lin(0x87837A)[None])
    # Kanat kökü ve kapağın üstü: basılan yer, ayak izleri
    kok_ = (kan & ust & (A < 1.25) | merk & (A > 0.5)) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1) * np.interp(Z, [-1.8, -0.8, 1.2, 2.4], [0.8, 1, 0.8, 0.3])
    boya(0.20 * kok_, lin(0x8C8878)[None])
    # Yatay kuyruk: kökten uca yelpaze izler, uçta is
    ky2 = yat * np.clip((fbm((A * 0.8 + Z) * 14, A * 1.2, Z * 0 + 6, 3) - 0.45) / 0.2, 0, 1)
    K = K * (1 - (0.05 * ky2 * ust)[:, None] * np.array([0.88, 1.0, 1.2], np.float32))
    # Dikey kuyruk: kirişler arasında yatık kir izleri, dipte sarı leke
    kd2 = dik * np.clip((fbm((Z + 0.75 * Y) * 9, Y * 1.1, Z * 0 + 11, 3) - 0.44) / 0.2, 0, 1) * (1 - tepe) * (1 - met)
    K = K * (1 - (0.055 * kd2)[:, None] * np.array([0.85, 0.97, 1.25], np.float32))
    # Dikişlerden sızan yağ: yanlarda aşağı ve geriye
    for z0_, y0_, bz_, by_, gu_ in ((5.4, -0.35, 0.35, 0.3, 0.35), (4.5, -0.47, 0.3, 0.35, 0.45), (2.6, -0.52, 0.45, 0.35, 0.4), (0.9, -0.55, 0.35, 0.4, 0.4), (-1.35, -0.4, 0.5, 0.4, 0.35), (-2.62, -0.6, 0.35, 0.25, 0.4), (-4.3, -0.6, 0.45, 0.35, 0.5), (3.7, -0.48, 0.35, 0.35, 0.35),
                                   (6.2, -0.42, 0.35, 0.3, 0.3)):
        a_ = np.clip(1 - (y0_ - Y) / by_, 0, 1) * (Y < y0_) * np.clip((z0_ - Z) / 0.05, 0, 1) * np.clip(1 - (z0_ - Z) / bz_, 0, 1) * dis * (np.abs(NX) > 0.2)
        sz = fbm((Z + 0.35 * (y0_ - Y)) * 30, Y * 2.2 + 5 * YAN, Z * 0 + 3, 3)
        boya(np.clip(a_ * np.clip((sz - 0.42) / 0.18, 0, 1) * gu_, 0, 0.6), lin(0x3A352B)[None])
    # Top isi: dört ağzın gerisinde olukların çevresinde koyu, geriye uzayan çizgi (sağ altta belirgin)
    for y0_, z0_, b_, eg_, gu_ in ((0.015, 6.62, 1.3, 0.055, 0.6), (-0.225, 6.88, 2.3, 0.06, 0.75)):
        ge = z0_ - Z
        ey_ = y0_ - eg_ * np.clip(ge, 0, 3)
        r_ = np.abs(Y - ey_) / (0.032 + 0.035 * np.clip(ge, 0, 1.5))
        q = np.clip(1.2 - r_, 0, 1) * np.clip(ge / 0.2, 0, 1) * np.clip(1 - ge / b_, 0, 1) ** 0.9 * dis * (np.abs(NX) > 0.4)
        boya(np.clip(q * gu_ * (0.55 + 1.0 * (s1 - 0.3)), 0, 0.75), lin(0x34322C)[None])
    serit('YR', [(6.55, -0.268), (5.9, -0.312), (5.4, -0.34), (4.7, -0.375)], 0.02, lin(0x2B2A26), 0.55, 0.012)
    serit('YR', [(6.34, -0.025), (6.05, -0.045), (5.8, -0.08)], 0.018, lin(0x2B2A26), 0.5, 0.012)
    # Kuyrukta metalin önü yanık; dengeleyicinin altındaki bant gölgeli, kirli
    boya(np.clip(0.35 * dis * (1 - kuy) * np.clip((-4.95 - Z) / 0.4, 0, 1) * np.clip((0.3 - Y) / 0.5, 0.2, 1) * (0.3 + 1.1 * (s1 - 0.2)), 0, 0.5), lin(0x6E604E)[None])
    boya(np.clip(0.38 * dis * (1 - kuy) * (Z < -3.97) * orta(np.abs(Y + 0.6) - 0.05, 0.02) * (0.5 + n_or), 0, 0.5), lin(0x4A443A)[None])
    # Kanca, tampon ve boşaltma ağızları: karında siyaha yakın is
    boya(np.clip(0.55 * gov * (Y < -0.9) * (A < 0.09) * (Z < -3.2) * (1 - kuy) * (0.6 + 0.8 * n_or), 0, 0.8), lin(0x2A2722)[None])

    # Metal payı (gölgelendirici): kuyruk, kepçe, hücum kenarları ve dökükler; kir ve is örter
    # Hücum kenarı ve kuyruk: pay 0,45–0,75 arasında açılır
    is_k = gov * np.clip((-6.58 - Z) / 0.12, 0, 1) * 0.35
    MET1 = np.clip(np.maximum.reduce([0.60 * met * (1 - 0.15 * iz) * (1 - uc_), 0.55 * uc_, 0.56 * chip, (0.575 + 0.09 * (n_bu - 0.5) + 0.10 * (ince - 0.5)) * kuy * (1 - ic_k) * (1 - 0.12 * al_) - is_k, 0.61 * kepce]), 0, 1)
    KIR1 = np.clip(0.7 * kf + 0.5 * iz + 0.5 * dus + 0.6 * kir_ * np.clip(halo * 2.6, 0, 1), 0, 1)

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
    col = tasir(np.clip(K, 0, 1), GRI)
    cov2[...] = True

    # ---- Parlaklık: eski parlak boya yer yer matlaşmış; metal parlak, parlama önleyici ve is mat
    g1 = 0.50 + 0.26 * (g_((1.9, 1.9, 1.5), 90) - 0.5) + 0.10 * (h_ - 0.5) + 0.14 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    g1 = g1 + 0.10 * (kan & ust) + 0.05 * (kum | vent)
    g1 = g1 * (1 - 0.42 * KIR1)
    mlk = np.clip(np.maximum.reduce([met, 0.8 * chip, kuy, kepce * 1.0]), 0, 1)
    g1 = g1 * (1 - mlk) + (np.where(kepce, 0.64, np.where(kuy > 0.5, 0.54, 0.58)) + 0.24 * (n_or - 0.5) + 0.16 * (n_bu - 0.5)) * mlk
    g1 = g1 * (1 - mat) + 0.08 * mat
    g1 = g1 * (1 - tepe) + 0.36 * tepe
    g1 = g1 * (1 - radom) + (0.52 + 0.2 * (n_bu - 0.5)) * radom
    g1 = g1 * (1 - 0.6 * ALEM) * (1 - 0.35 * np.clip(halo * 1.6, 0, 1) * lek * (1 - mlk)) * (1 - 0.4 * np.clip(cv * 1.5, 0, 1))
    g1 = np.where(kanal, 0.30 * (1 - ici), g1)
    F8_PARLAK, F8_METAL = tasir(np.clip(g1, 0, 1).astype(np.float32), 0.5), tasir(MET1.astype(np.float32), 0.0)

if ADIM == 'parlaklik':
    spec, PAINT2 = F8_PARLAK, F8_METAL

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    kn2 = np.zeros((TEX * TEX,), np.float32)
    kn2[ci2] = kanal * ici
    a_ = a_ * (1 - 0.9 * kn2.reshape(TEX, TEX))
    kp2 = np.zeros((TEX * TEX,), np.float32)
    kp2[ci2] = gov * np.clip((-0.12 - Y) / 0.1, 0, 1) * np.maximum(np.clip((1.45 - Z) / 0.15, 0, 1) * np.clip((Z + 1.3) / 0.12, 0, 1), (Y < -0.4) * np.clip((5.6 - Z) / 0.15, 0, 1) * np.clip((Z - 3.55) / 0.12, 0, 1))
    a_ = np.maximum(a_, 0.94 * kp2.reshape(TEX, TEX))
    dolu = cov0 & ((a_ > 0.14) | (kn2.reshape(TEX, TEX) > 0))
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
