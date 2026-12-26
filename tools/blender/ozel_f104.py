# F-104A Starfighter'ın kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis,
# son, parlaklik, golge); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda, dikey kuyrukta ve karın
# yüzgecinde y, sırtta ve karında x, kanatta ve yatay kuyrukta |x|. z burun, +x sol kanat. Dikişler bakım kitabının çizimlerinden; perçin
# sırası, kapak ve yazı yerleri görsellerden ölçüldü.
# Boya: hava savunmasının ilk düzeni: gövde cilalı çıplak metal, kanadın üstü beyaz, yatay kuyruk açık gri, radomun yanları beyaz, üstü ve
# kokpitin çevresi kara, kuyruğun önünde ince kırmızı kuşak. Yazı yalnız U.S. AIR FORCE, USAF ve bakım uyarıları: birlik, numara, pilot adı yok.
F4_CY = [(9.262, -0.085), (9, -0.0775), (8.5, -0.0595), (8, -0.0395), (7.5, -0.018), (7, 0.0015), (6.5, 0.02), (6, 0.04), (5.5, 0.06), (5, 0.09), (4.5, 0.11), (4, 0.125),
         (3.5, 0.14), (3, 0.15), (-1, 0.15), (-1.5, 0.155), (-2, 0.165), (-2.5, 0.18), (-3, 0.195), (-3.5, 0.22), (-4, 0.25), (-4.5, 0.286), (-5, 0.321), (-5.5, 0.356), (-6, 0.398), (-6.9, 0.43)]


def f4_ara(q, pts):
    # Kırık çizgi: q'ya göre ikinci değer (sıra fark etmez)
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def f4_cy(q):
    # Gövde kesitinin ortası (y)
    return f4_ara(q, F4_CY)


if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu kaplama birleşimlerinden bölünüp silindir gibi açılır,
    # görünmeyen yüzler küçülür, yanlar ve dikey kuyruk en ince pikseli alır. Sağdaki hareketli parçalar ve takım kapakları soldakinin
    # dokusunu paylaşır (üstlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')

    def f4_yuz(me):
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

    def f4_parcalar(tri, nv):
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

    F4Y = {o.name: f4_yuz(o.data) for o in objs}
    hepsi = np.concatenate([F4Y[o.name][0] for o in objs if not o.name.startswith(('j:kapak', 'j:takim'))]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def f4_acik(P, nn):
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
        P, c, nn, A, tri = F4Y[o.name]
        axc = np.abs(c[:, 0])
        acik = f4_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = f4_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            gv = pk_ == idler[np.argmax(alan)]
            # Kabuk ağının sütunları: orta bölümde (z 3,10 … −2,90) her kesitin yarım çevresinde 36 köşe; 9. sütun hava ağzı kaportasının altı,
            # 25. sütun üstü. Doku bu çizgilerden ve o iki kesitten bölünür: önde ve arkada sol ve sağ yarı, ortada sırt, karın ve iki kaporta
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1]
            sut, kv = np.full(len(co), -1), np.unique(tri[gv])
            aci_v, zr = np.degrees(np.arctan2(co[:, 1] - f4_cy(co[:, 2]), np.abs(co[:, 0]))), np.round(co[:, 2], 3)
            sinir = []
            for z0 in np.unique(zr[kv]):
                r_ = kv[zr[kv] == z0]
                if len(r_) == 70 and -3.1 < z0 < 3.2:
                    for s_ in (1, -1):
                        q = r_[co[r_, 0] * s_ > -1e-5]
                        q = q[np.argsort(aci_v[q])]
                        assert len(q) == 36, (z0, len(q))
                        sut[q] = np.arange(36)
                    sinir.append((z0, aci_v[q[9]], aci_v[q[25]]))
            sinir = np.array(sinir)
            sk, aci = sut[tri], np.degrees(np.arctan2(c[:, 1] - f4_cy(c[:, 2]), axc))
            tam = (sk >= 0).all(1)
            ustu = np.where(tam, sk.min(1) >= 25, aci > np.interp(c[:, 2], sinir[:, 0], sinir[:, 2]))
            alti = np.where(tam, sk.max(1) <= 9, aci < np.interp(c[:, 2], sinir[:, 0], sinir[:, 1]))
            sol_ = c[:, 0] > 0
            bol = np.where(c[:, 2] > 3.1, 0, np.where(c[:, 2] < -2.9, 2, 1))
            # Hava ağzının yanındaki gövde duvarı öndeki yarının devamıdır
            bol = np.where((bol == 1) & ~ustu & ~alti & (c[:, 2] > 2.2) & (axc < 0.615) & (nn[:, 0] * np.where(sol_, 1, -1) > 0.6), 0, bol)
            yer = np.where((bol == 1) & ustu, 0, np.where((bol == 1) & alti, 1, np.where(sol_, 2, 3)))
            harita = np.where(gv, 1 + yer + 10 * bol, 0)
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
            kan_f, dik_f = ~gv & (axc > 0.79), ~gv & (axc < 0.08) & (c[:, 1] > 0.93) & (c[:, 2] < -3.0)
            vent_f, cam_f = ~gv & (axc < 0.05) & (c[:, 1] < -0.4), ~gv & (c[:, 2] > 4.37)
            sinif = np.where(gv, harita, np.where(kan_f, 60 + (nn[:, 1] > 0), 62))
            # Gövdeyle birleşen dar köşelerdeki yüzler kısmen görünür, gizli sayılmaz
            acik = np.where(gv & (c[:, 2] < 2.6) & (c[:, 2] > -2.9) & (axc > 0.2) & (axc < 0.62) & (c[:, 1] > 0.4), np.maximum(acik, 0.2), acik)
            ag = np.where(bol == 0, 1.12, np.where(yer == 0, 1.0, np.where(yer == 1, 0.86, 1.05)))
            ag = np.where(gv, ag, np.where(kan_f, np.where(nn[:, 1] > 0, 1.02, 0.84), np.where(dik_f, 1.08, np.where(vent_f, 0.9, np.where(cam_f, 0.95, 0.9)))))
        elif o.name.startswith('j:elevator'):
            ag = np.where(nn[:, 1] > 0, 0.9, 0.74)
            sinif = (nn[:, 1] > 0) * 1
        elif o.name.startswith(('j:slat', 'j:flap', 'j:aileron')):
            ag = np.where(nn[:, 1] > 0, 1.02, 0.78)
        else:
            ag = np.full(len(A), 1.06 if o.name == 'j:rudder' else 0.9)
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

    def f4_paketle(adalar, G=1024, pay=1.0, tur=4):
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
    F4_CIFT = {o.name: o.name[:-1] + 'L' for o in objs if o.name in ('j:elevatorR', 'j:slat0R', 'j:airbrakeR', 'j:takimR', 'j:kapakR')}
    F4U, F4A = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        F4U[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in F4_CIFT:
            F4A += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(F4A))
    for (ad_, ada), q in zip(F4A, f4_paketle([F4U[a_][i_].astype(np.float64) for a_, i_ in F4A])):
        F4U[ad_][ada] = q
    for sag_, l_ in F4_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = F4Y[l_][0], F4Y[sag_][0] * [-1, 1, 1], F4U[l_], F4U[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', F4U[o.name].reshape(-1))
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
    f4_le = lambda a: np.interp(a, WR[:, 0], WR[:, 2])  # kanadın hücum kenarı (z) ve veteri
    f4_ve = lambda a: np.interp(a, WR[:, 0], WR[:, 3])
    f4_kz = lambda a, t: float(f4_le(a) - t * f4_ve(a))  # veter oranından z
    f4_tz = lambda a, t: float(np.interp(a, TR[:, 0], TR[:, 2]) - t * np.interp(a, TR[:, 0], TR[:, 3]))
    F4_FHK = [(0.889, -3.11), (0.937, -3.25), (1.026, -3.5), (1.13, -3.75), (1.267, -4.0), (1.465, -4.25), (1.708, -4.5), (1.953, -4.75), (2.2, -5.0), (2.375, -5.177),
              (2.446, -5.25), (2.55, -5.355), (2.62, -5.44), (2.655, -5.54), (2.67, -5.72)]  # dikey kuyruğun hücum kenarı (y, z)
    # Hava ağzının dudağı: (0,74, 0,13) çevresindeki açıya göre z
    F4_DUDAK = [(-180, 2.4), (-135, 2.386), (-120, 2.381), (-105, 2.355), (-90, 2.335), (-75, 2.321), (-60, 2.315), (-45, 2.315), (-30, 2.321), (0, 2.334), (15, 2.35), (30, 2.369), (45, 2.392),
                (60, 2.416), (75, 2.441), (90, 2.466), (105, 2.491), (120, 2.499), (180, 2.5)]

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği). Kanat, dikey kuyruk, sırt ve karın yüzgeci gövdenin dış yüzünden konumla ayrılır."""
        A = np.abs(X)
        hw, ht, hb = (np.interp(Z, HZ[:, 0], HZ[:, i_]) for i_ in (1, 2, 3))
        s1, s5 = P_ == 1, P_ == 5
        ky, kt = np.interp(A, WR[:, 0], WR[:, 1]), np.interp(A, WR[:, 0], WR[:, 4])
        m = dict(fren=s5 & (Z < -3.2), kapn=s5 & (Z > 3.8))
        m['kapa'] = s5 & (Z < -0.272) & (Z > -0.8) & (A > 0.68) & (A < 1.33) & (Y < ky - 0.06)  # ana takımın dışa açılan kapağı
        m['kapo'] = s5 & (A < 0.79) & (Y < -0.2) & (Z > -0.2725) & (Z < 1)  # öndeki uzun kapak
        m['kapak'] = m['kapn'] | m['kapa'] | m['kapo']
        m['slat'] = s5 & ~m['fren'] & ~m['kapak']
        m['kan'] = m['slat'] | (P_ == 2) | (P_ == 6) | s1 & (A > 0.795) & (np.abs(Y - ky) < 0.6 * kt + 0.014) & ((A > 1.09) | (np.abs(NX) < 0.6))
        m['yat'] = P_ == 3
        yt = ht - 0.5 * (A / np.maximum(hw, 0.1)) ** 2 * (ht - f4_cy(Z))
        m['dik'] = (P_ == 4) | s1 & (Z < -3.09) & ((Y > 1.095) | (A < 0.08) & (Y > yt + 0.012) & ((np.abs(NX) > 0.85) | (NZ_ > 0.45)))
        m['sirt'] = s1 & (A < 0.0725) & (Z > -3.09) & (Z < 4.375) & (Y > yt + 0.004)
        m['vent'] = s1 & (A < 0.04) & (Z < -1.55) & (Z > -4.06) & (Y < hb - 0.006)
        m['cam'] = s1 & (Z > 4.38) & (Z < 6.945) & (Y > f4_ara(Z, [(4.4, 0.675), (5.149, 0.607), (5.151, 0.52), (5.98, 0.437), (6.13, 0.462), (6.5, 0.426), (6.62, 0.41), (6.95, 0.345)]) + 0.003) & ((Z > 4.43) | (NZ_ > 0.3))
        m['gov'] = s1 & ~m['kan'] & ~m['dik'] & ~m['sirt'] & ~m['vent'] & ~m['cam']
        m['ic'] = m['gov'] & (Z < -6.0) & (NX * X + NY * (Y - 0.43) < 0)  # arka halkanın iç yüzü
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), T sırt, B karın, S sırt çıkıntısı, DL/DR dikey kuyruk, VL/VR karın yüzgeci,
        WU/WL kanat, SU/SL yatay kuyruk, F hava freni, N burun takımı kapağı, O ve C ana takımın iki kapağı."""
        A = np.abs(X)
        cev = np.arctan2(Y - f4_cy(Z), A) * np.interp(Z, HZ[:, 0], np.maximum((HZ[:, 1] + (HZ[:, 2] - HZ[:, 3]) / 2) / 2, 0.12))
        dis = m['gov'] & ~m['ic']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.22), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.5), Z, Y, NX)
            out['V' + ad] = Yuz(m['vent'] & t & (np.abs(NX) > 0.5), Z, Y, NX)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['S'] = Yuz(m['sirt'], Z, X, None)
        out['F'], out['N'] = Yuz(m['fren'] & (np.abs(NX) > 0.3), Z, Y, NX), Yuz(m['kapn'] & (np.abs(NX) > 0.5), Z, Y, NX)
        out['O'], out['C'] = Yuz(m['kapo'], Z, Y, None), Yuz(m['kapa'], Z, Y, NX)
        out['WU'], out['WL'] = Yuz(m['kan'] & (NY > 0.05), Z, A, NY), Yuz(m['kan'] & (NY < -0.05), Z, A, NY)
        out['SU'], out['SL'] = Yuz(m['yat'] & (NY > 0.05), Z, A, NY), Yuz(m['yat'] & (NY < -0.05), Z, A, NY)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'D': ('DL', 'DR'), 'V': ('VL', 'VR'), 'W': ('WU', 'WL'), 'SK': ('SU', 'SL')}.get(ad, (ad,))

    # doku.py'nin genel maskeleri kendi bölgelerimizden
    f4_m = bolgeler(x, y, z, nx, ny, nz, pid)
    tailplane = np.zeros_like(solid)
    fin = f4_m['dik'] & solid
    wing[...] = f4_m['kan'] & solid
    fus = solid & ~fin & ~wing
    del f4_m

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

    # ---- Radom ve burun
    c_('G', [(7.285, 0.55), (7.26, -0.55)], gen=1.5, k=1.1)
    c_('G', [(7.228, 0.55), (7.204, -0.55)], k=0, vida=0.055, vr=0.0055, kir=0.8)
    c_('G', [(6.925, 0.55), (6.90, -0.55)], k=0.85, vida=0.05, voff=(-0.019, 0.019), kir=0.8)
    F4_KARA = [(7.28, 0.262), (6.92, 0.326), (6.5, 0.366), (5.97, 0.43), (5.6, 0.456), (5.142, 0.488)]  # kara boyanın alt kenarı (kaplama dikişi)
    c_('Y', F4_KARA[1:], k=0.75, vida=0.05, voff=(-0.017,), kir=0.7)
    # ---- Kokpitin yanı
    kap('Y', ('d', 6.565, 0.28, 0.055), 0.02, k=0.8)
    kap('Y', ('k', 6.23, 6.325, 0.175, 0.367, 0.045), 0.0, k=0.9)
    kap('Y', ('d', 5.215, 0.39, 0.04), 0.0, k=0.8)
    kap('YR', ('k', 6.62, 6.74, -0.21, -0.12, 0.012), 0.02, k=0.6, vida=0.045)
    kap('YL', ('k', 6.6, 6.78, 0.115, 0.2, 0.012), 0.0, k=0.5)
    c_('Y', [(6.91, -0.065), (5.14, -0.065)], k=0.8, per=0.04, offs=(-0.017, 0.017), kir=0.8)
    c_('G', [(5.14, 0.55), (5.14, -0.55)], k=1.0, vida=0.05, voff=(-0.019, 0.019), kir=0.9)
    c_('Y', [(5.14, -0.10), (4.805, 0.018), (3.1, 0.018)], k=0.8, per=0.04, offs=(-0.017, 0.017), kir=0.8)
    c_('G', [(3.96, 0.018), (3.96, -0.55)], k=0.7, per=0.04, offs=(-0.016, 0.016), kir=0.8)
    c_('G', [(3.605, 0.585), (3.605, 0.018)], k=0.7, per=0.04, offs=(0.016,), kir=0.8)
    c_('G', [(3.73, 0.89), (3.73, 0.585)], k=0.8, vida=0.05, voff=(-0.018, 0.018), kir=0.8)
    c_('G', [(4.345, 0.885), (4.345, 0.56)], k=0.8, vida=0.05, voff=(0.018,), kir=0.8)
    kap('Y', ('k', 4.38, 4.50, 0.055, 0.255, 0.02), 0.02, vida=0.05, k=0.8)
    c_('Y', [(5.14, 0.525), (3.4, 0.595)], k=0.3, per=0.036, offs=(-0.015, 0.015), kir=0.9)
    c_('Y', [(3.4, 0.595), (3.1, 0.61)], k=0.3, per=0.036, offs=(-0.015, 0.015), kir=0.9)
    kap('Y', ('k', 5.14, 5.39, -0.46, -0.165, 0.012), -0.01, vida=0.055, k=0.7)
    # Karın omzu: solda topun oluğu kesintiye uğratır
    for ad_, za_, zb_ in (('YR', 6.9, 3.4), ('YL', 6.9, 6.24), ('YL', 5.38, 3.4)):
        ym_ = lambda q_: -0.25 - (6.9 - q_) * 0.0714
        c_(ad_, [(za_, ym_(za_)), (zb_, ym_(zb_))], k=0.7, per=0.04, offs=(0.016,), kir=0.7)
    # Top oluğunun çevresi: vidalı levha
    kap('YL', ('c', [(6.36, -0.18), (5.24, -0.205), (5.2, -0.40), (6.3, -0.40)]), -0.02, vida=0.07, k=0.7)
    # Sağda gömme hava ağzı, sola yakın alt yarık
    kap('YR', ('c', [(4.52, -0.332), (4.08, -0.30), (4.08, -0.372)]), 0.0, k=0.9)
    kap('Y', ('c', [(3.835, -0.365), (3.41, -0.385), (3.41, -0.435), (3.835, -0.41)]), 0.0, k=0.7)
    # Küçük kapsül kapaklar (sağda sırt dibinde), solda kırmızı halkalı yuvarlak kapak
    for z_ in (3.18, 3.52):
        kap('YR', ('k', z_ - 0.035, z_ + 0.035, 0.585, 0.695, 0.033), 0.05, k=0.8)
    kap('YL', ('k', 4.62, 4.72, 0.30, 0.41, 0.02), 0.03, vida=0.05, k=0.6)
    kap('YL', ('k', 3.25, 3.36, 0.21, 0.42, 0.045), 0.03, k=0.8)
    kap('YL', ('d', 2.89, 0.476, 0.11), 0.03, k=0.8)
    kap('YL', ('d', 2.89, 0.476, 0.055), 0.03, k=0.6)
    kap('Y', ('k', 2.92, 3.02, 0.10, 0.23, 0.02), 0.02, vida=0.05, k=0.6)
    # Öndeki ara çerçeveler
    sira_('G', [z_ for z_ in np.arange(6.70, 3.2, -0.236) if min(abs(z_ - q_) for q_ in (5.14, 3.96, 3.73, 3.605)) > 0.05], 0.60, -0.56, 0.038, kir=0.75, cek=0.5)
    sira_('G', [z_ for z_ in np.arange(6.58, 5.2, -0.236)], 0.42, -0.06, 0.038, kir=0.45, cek=0.35)
    sira_('G', (4.95, 4.72, 4.24, 4.12, 3.84, 3.48, 3.34, 3.22), 0.9, -0.5, 0.038, kir=0.5, cek=0.4)
    # ---- Orta bölüm: hava ağzının önündeki ana birleşim, kaportalar, kanadın üstü
    c_('G', [(3.1, 1.0), (3.1, -0.65)], k=1.0, vida=0.055, voff=(-0.021, 0.021), kir=0.9)
    c_('G', [(2.5, 1.0), (2.5, 0.62)], k=0.5, per=0.038, offs=(-0.015, 0.015))
    c_('G', [(2.5, -0.34), (2.5, -0.65)], k=0.5, per=0.038, offs=(-0.015, 0.015))
    c_('G', [(0.893, 1.0), (0.893, -0.65)], k=1.0, vida=0.055, voff=(-0.021, 0.021), kir=0.9)
    c_('G', [(1.024, 0.675), (1.024, -0.235)], k=0.45)
    c_('Y', [(1.4, 0.663), (0.5, 0.703), (0, 0.72), (-1, 0.715), (-1.8, 0.727), (-3.28, 0.75)], k=0.55, per=0.036, offs=(-0.015, 0.015), kir=0.9)
    c_('Y', [(0.893, 0.515), (-1.8, 0.292)], k=0.4, per=0.038, offs=(-0.014, 0.014), kir=0.9)
    c_('Y', [(0.477, 0.48), (0.477, -0.17)], k=0.7, per=0.04, offs=(-0.016, 0.016), kir=0.8)
    for sk_, t_ in ((('k', -0.37, -0.045, 0.445, 0.695, 0.05), 0.02), (('k', -0.80, -0.47, 0.41, 0.70, 0.05), -0.02), (('k', -1.195, -0.91, 0.377, 0.625, 0.05), 0.02)):
        kap('Y', sk_, t_, vida=0.06, k=0.8)
    kap('YL', ('k', -1.50, -1.37, 0.495, 0.67, 0.06), 0.06, k=0.9)
    kap('YR', ('k', -1.62, -1.40, 0.51, 0.63, 0.015), 0.02, vida=0.05, k=0.7)
    kap('Y', ('d', 0.785, 0.16, 0.06), 0.0, k=0.8)
    for z_ in (-0.10, -0.51, -1.60, -2.05):
        c_('G', [(z_, 0.46), (z_, 0.16)], k=0.35, per=0.038, offs=(-0.014, 0.014), kir=0.9)
    c_('Y', [(0.4, 0.235), (-2.7, 0.165)], k=0.5, per=0.038, offs=(-0.015,), kir=0.8)
    c_('G', [(-2.44, 0.95), (-2.44, 0.35)], k=0.8, vida=0.05, voff=(-0.018, 0.018), kir=0.8)
    kap('YL', ('k', -2.94, -2.42, 0.60, 0.745, 0.014), -0.02, vida=0.05, k=0.8)
    for z_ in (0.62, 0.32, -0.86, -1.32, -1.75, -2.2):
        kap('Y', ('d', z_, 0.565 if z_ < -1.7 else 0.60, 0.022), 0.0, k=0.6)
    # Kaportanın ağız çemberi ve ince ara çerçeveleri
    c_('Y', [(2.155, 0.62), (2.115, 0.2), (2.14, -0.36)], k=0.7, vida=0.05, voff=(-0.02,), kir=0.7)
    sira_('G', [z_ for z_ in np.arange(1.98, 1.05, -0.148)], 0.62, -0.34, 0.036, kir=0.55, cek=0.42)
    sira_('G', [z_ for z_ in np.arange(0.76, -3.2, -0.148) if min(abs(z_ - q_) for q_ in (0.477, -2.44)) > 0.045], 1.0, 0.27, 0.036, kir=0.6, cek=0.6)
    sira_('G', [z_ for z_ in np.arange(0.76, -3.2, -0.148) if abs(z_ - 0.477) > 0.045], 0.10, -0.62, 0.036, kir=0.55, cek=0.57)
    sira_('G', [z_ for z_ in np.arange(2.95, 1.0, -0.148) if abs(z_ - 2.5) > 0.04], 1.0, 0.62, 0.036, kir=0.6, cek=0.45)
    sira_('G', [z_ for z_ in np.arange(2.95, 1.0, -0.148) if abs(z_ - 2.5) > 0.04], -0.36, -0.62, 0.036, kir=0.5, cek=0.4)
    # Sırt: iki yanda boyuna dikiş, dolum kapakları, beyaz levhanın önü
    for x_ in (-0.33, 0.33):
        c_('T', [(3.1, x_), (-3.28, x_ * 0.94)], k=0.7, per=0.036, offs=(-0.015, 0.015), kir=0.9)
    for x_ in (-0.175, 0.175):
        c_('T', [(3.7, x_), (-3.0, x_)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    for z_, x_, r_ in ((2.95, 0.21, 0.075), (2.95, -0.21, 0.06), (2.66, 0.22, 0.06), (2.66, -0.22, 0.06), (1.1, 0.16, 0.085), (0.72, -0.21, 0.055), (-0.62, 0.2, 0.05), (-1.05, 0.22, 0.06), (-1.55, -0.18, 0.05)):
        kap('T', ('d', z_, x_, r_), 0.03, k=0.8)
    for z0_, z1_, x0_, x1_ in ((1.55, 1.9, 0.10, 0.29), (1.55, 1.9, -0.29, -0.10), (0.25, 0.6, 0.11, 0.3), (0.1, 0.42, -0.3, -0.11), (-0.32, 0.0, 0.1, 0.28), (-1.35, -1.12, -0.28, -0.1), (-2.02, -1.7, 0.1, 0.28), (-2.02, -1.7, -0.28, -0.1)):
        kap('T', ('k', z0_, z1_, x0_, x1_, 0.03), 0.015, vida=0.055, k=0.7)
    # Ana takım kapaklarının çevresi ve karın
    c_('Y', [(0.872, -0.236), (-0.38, -0.198)], k=0.8, vida=0.06, voff=(0.02,), kir=0.7)
    for z_ in (0.872, -0.80):
        c_('G', [(z_, -0.235 if z_ > 0 else -0.33), (z_, -0.62)], k=0.8)
    kap('Y', ('k', -1.21, -0.90, -0.558, -0.33, 0.02), 0.02, vida=0.05, k=0.8)
    kap('Y', ('k', -1.62, -1.30, -0.54, -0.36, 0.02), -0.01, vida=0.05, k=0.7)
    c_('B', [(3.4, 0.0), (0.88, 0.0)], k=0.6, per=0.04, offs=(-0.016, 0.016), kir=0.7)
    for x_ in (-0.3, 0.3):
        c_('B', [(3.4, x_), (0.88, x_ * 1.03)], k=0.6, per=0.038, offs=(-0.015, 0.015), kir=0.7)
        c_('B', [(-0.82, x_ * 1.03), (-3.28, x_ * 0.9)], k=0.6, per=0.038, offs=(-0.015, 0.015), kir=0.7)
    for z0_, z1_, x0_, x1_ in ((2.5, 2.95, 0.06, 0.25), (2.5, 2.95, -0.25, -0.06), (1.5, 2.2, -0.24, 0.24), (1.02, 1.32, 0.05, 0.25), (-1.4, -1.0, -0.24, -0.06), (-1.4, -1.0, 0.06, 0.24), (6.0, 6.5, -0.17, 0.17), (6.55, 6.85, -0.13, 0.13), (5.5, 5.9, -0.18, 0.18)):
        kap('B', ('k', z0_, z1_, x0_, x1_, 0.025), 0.015, vida=0.055, k=0.7)
    # ---- Arka gövde: hava freninin kuşağı, sökme çerçevesi, sık çember perçinleri, kapaklar
    c_('G', [(-3.28, 1.1), (-3.28, -0.6)], k=1.0, gen=1.1, vida=0.05, voff=(-0.019, 0.019), kir=0.9)
    c_('Y', [(-3.28, 0.535), (-4.17, 0.535)], k=0.7, per=0.04, offs=(0.016,), kir=0.6)
    c_('Y', [(-3.28, -0.16), (-4.17, -0.16)], k=0.7, per=0.04, offs=(-0.016,), kir=0.6)
    c_('G', [(-4.17, 1.1), (-4.17, -0.5)], k=1.1, gen=1.3, vida=0.045, voff=(-0.02, 0.02), kir=0.9)
    c_('G', [(-5.06, 1.1), (-5.06, -0.42)], k=0.7, per=0.036, offs=(-0.016, 0.016))
    c_('G', [(-5.80, 1.1), (-5.80, -0.3)], k=0.7, per=0.036, offs=(-0.016, 0.016))
    c_('G', [(-6.14, 1.1), (-6.14, -0.3)], k=0.8, vida=0.045, voff=(0.02,), kir=0.8)
    sira_('G', [z_ for z_ in np.arange(-4.31, -6.1, -0.148) if min(abs(z_ - q_) for q_ in (-5.06, -5.80)) > 0.045], 1.1, -0.5, 0.034, kir=0.75, cek=1.1)
    c_('Y', [(-4.17, 0.02), (-6.14, 0.13)], k=0.5, per=0.036, offs=(0.015,), kir=0.7)
    c_('Y', [(-4.17, 0.50), (-5.06, 0.52), (-6.14, 0.56)], k=0.4, per=0.036, offs=(0.0,), kir=0.7)
    kap('Y', ('d', -4.53, -0.146, 0.06), 0.04, vida=0.05, k=0.8)
    kap('Y', ('d', -4.57, 0.68, 0.055), 0.04, vida=0.05, k=0.8)
    kap('Y', ('k', -4.385, -4.215, 0.49, 0.63, 0.02), 0.03, vida=0.045, k=0.8)
    kap('Y', ('k', -3.895, -3.585, -0.27, -0.14, 0.012), 0.03, vida=0.055, k=0.7)
    kap('YR', ('d', -4.85, 0.66, 0.045), 0.04, k=0.8)
    kap('Y', ('k', -5.62, -5.46, -0.02, 0.10, 0.015), 0.02, vida=0.05, k=0.6)
    for x0_, x1_ in ((0.12, 0.33), (-0.33, -0.12)):
        kap('T', ('k', -3.92, -3.36, x0_, x1_, 0.012), -0.05, vida=0.05, k=0.8)
        kap('T', ('k', -4.44, -4.2, x0_, x1_, 0.012), 0.03, vida=0.045, k=0.7)
    c_('B', [(-3.28, 0.0), (-6.1, 0.0)], k=0.5, per=0.036, offs=(-0.015, 0.015), kir=0.7)
    # ---- Sırt çıkıntısı: kapak kapak
    for z_ in (3.85, 3.3, 2.75, 2.2, 1.65, 1.10, 0.36, -0.40, -1.10, -1.38, -1.95, -2.5):
        c_('S', [(z_, -0.09), (z_, 0.09)], k=0.8)
    for x_ in (-0.05, 0.05):
        c_('S', [(4.3, x_), (-3.05, x_)], k=0, vida=0.07, kir=0.8)
    # ---- Dikey kuyruk: ön kiriş boyunca iri vidalar, yatay kaburgalar, dümenin ince yüzü, uç birleşimi, kapaklar
    c_('D', [(-5.50, 2.27), (-4.60, 0.80)], k=0.8, vida=0.06, voff=(-0.022,), kir=0.8)
    c_('D', [(-5.07, 1.62), (-4.71, 1.87)], k=0.6, per=0.04, offs=(0.016,))
    c_('D', [(-5.05, 2.27), (-6.98, 2.27)], k=0.8, per=0.04, offs=(-0.015, 0.015))
    c_('D', [(-3.2, 0.965), (-4.3, 0.985), (-6.75, 1.045)], k=0.6, per=0.04, offs=(0.016,), kir=0.8)
    c_('D', [(-6.0, 2.24), (-5.86, 1.38)], k=0.7, vida=0.06, voff=(0.018,), kir=0.8)
    c_('D', [(-5.86, 1.38), (-6.05, 1.38)], k=0.6)
    kap('D', ('k', -6.15, -5.73, 1.075, 1.33, 0.012), 0.02, vida=0.05, k=0.7)
    kap('D', ('k', -3.995, -3.885, 1.0, 1.15, 0.05), 0.03, vida=0.05, k=0.7)
    kap('D', ('k', -5.505, -5.335, 1.435, 1.565, 0.012), 0.05, vida=0.045, k=0.7)
    for z_, y_ in ((-4.78, 1.70), (-4.65, 1.21), (-4.45, 1.11)):
        kap('DL', ('d', z_, y_, 0.054), 0.05, vida=0.05, k=0.8)
    for y_ in np.arange(1.13, 2.25, 0.112):
        zs_ = f4_ara(y_, [(0.80, -4.66), (2.27, -5.56)])
        c_('D', [(zs_, y_), (-6.74, y_)], k=0, per=0.038, offs=(0.0,), kir=0.5, cek=0.8)
    for y_ in np.arange(1.2, 2.2, 0.16):
        c_('D', [(f4_ara(y_, F4_FHK) - 0.03, y_), (f4_ara(y_, [(0.80, -4.62), (2.27, -5.52)]), y_)], k=0, per=0.042, offs=(0.0,), kir=0.4, cek=0.6)
    # ---- Karın yüzgeci
    c_('V', [(-1.62, -0.63), (-2.8, -0.60), (-4.0, -0.47)], k=0.7, vida=0.05, voff=(-0.018,))
    for z_ in (-2.25, -2.75, -3.25, -3.7):
        c_('V', [(z_, -0.5), (z_, -1.0)], k=0.5, per=0.04, offs=(0.015,))
    # ---- Kanat: ince ince çok kiriş (uca doğru), sık kaburga; menteşe yanlarında vidalar, uçta ve kökte birleşim
    for t_ in (0.195, 0.255, 0.315, 0.375, 0.435, 0.495, 0.555, 0.615, 0.675):
        c_('W', [(f4_kz(1.1, t_), 1.1), (f4_kz(3.2, t_), 3.2)], k=0, per=0.045, offs=(0.0,), kir=0.30, cek=0.45)
    c_('W', [(f4_kz(1.08, 0.165), 1.08), (f4_kz(3.2, 0.165), 3.2)], k=0, vida=0.06, vr=0.0055, kir=0.45, cek=0.2)
    c_('W', [(f4_kz(1.0, 0.703), 1.0), (f4_kz(3.2, 0.703), 3.2)], k=0, vida=0.06, vr=0.0055, kir=0.45, cek=0.2)
    for a_ in (1.36, 1.66, 1.98, 2.36, 2.66, 2.94):
        c_('W', [(f4_kz(a_, 0.155), a_), (f4_kz(a_, 0.71), a_)], k=0, per=0.045, offs=(0.0,), kir=0.35, cek=0.4)
    for a_ in (1.105, 3.165):
        c_('W', [(f4_kz(a_, 0.155), a_), (f4_kz(a_, 0.71), a_)], k=0.7, vida=0.06, voff=(0.018 if a_ < 2 else -0.018,), vr=0.0055, kir=0.6)
    c_('W', [(f4_kz(1.08, 0.075), 1.08), (f4_kz(3.2, 0.075), 3.2)], k=0, per=0.045, offs=(0.0,), kir=0.25, cek=0.3)
    for t_ in (0.80, 0.93):
        c_('W', [(f4_kz(1.0, t_), 1.0), (f4_kz(3.2, t_), 3.2)], k=0.25 if t_ > 0.9 else 0, per=0.045, offs=(0.0,), kir=0.35, cek=0.4)
    for a_ in (1.22, 1.45, 1.68, 1.91, 2.14, 2.52, 2.72, 2.92, 3.1):
        c_('W', [(f4_kz(a_, 0.73), a_), (f4_kz(a_, 0.985), a_)], k=0, per=0.045, offs=(0.0,), kir=0.3, cek=0.4)
    # Kanatçık servolarının kapakları (menteşenin önünde), öndeki düzensiz levha; altta yakıt ve askı kapakları
    kap('WU', ('c', [(-1.60, 2.40), (-1.595, 2.93), (-1.715, 2.92), (-1.765, 2.41)]), 0.01, vida=0.04, k=0.8)
    kap('WU', ('c', [(-1.24, 1.9), (-1.22, 2.42), (-1.5, 2.44), (-1.62, 2.1), (-1.6, 1.88)]), 0.01, vida=0.055, k=0.5)
    kap('WL', ('c', [(-1.60, 2.40), (-1.595, 2.93), (-1.715, 2.92), (-1.765, 2.41)]), 0.02, vida=0.04, k=0.8)
    for z0_, z1_, a0_, a1_ in ((-0.55, -0.2, 1.25, 1.55), (-1.25, -0.85, 1.25, 1.6), (-0.95, -0.55, 2.05, 2.2), (-1.4, -1.1, 2.7, 2.95)):
        kap('WL', ('k', z0_, z1_, a0_, a1_, 0.04), 0.03, vida=0.055, k=0.7)
    # ---- Yatay kuyruk: uçuş yönünde sık kaburga, ortada kiriş, göbeğin çevresinde levha, hücum ve firar şeridi
    for a_ in np.arange(0.30, 1.76, 0.162):
        c_('SK', [(f4_tz(a_, 0.03), a_), (f4_tz(a_, 0.97), a_)], k=0.28, per=0.04, offs=(-0.012, 0.012), kir=0.55, cek=0.8)
    c_('SK', [(f4_tz(0.3, 0.44), 0.3), (f4_tz(1.74, 0.44), 1.74)], k=0.6, per=0.04, offs=(-0.015, 0.015), kir=0.6)
    c_('SK', [(f4_tz(0.0, 0.30), 0.0), (f4_tz(0.62, 0.40), 0.62), (f4_tz(0.62, 0.48), 0.62), (f4_tz(0.0, 0.52), 0.0)], k=0.6, per=0.04, offs=(0.015,), kir=0.6)
    for t_ in (0.12, 0.90):
        c_('SK', [(f4_tz(0.1, t_), 0.1), (f4_tz(1.74, t_), 1.74)], k=0.25, per=0.042, offs=(0.0,), kir=0.4, cek=0.5)
    # ---- Hava freni ve takım kapakları: düz levha, kenarı ve kaburgaları perçinli
    for y_ in (-0.105, 0.02, 0.185, 0.35, 0.475):
        c_('F', [(-3.33, y_), (-3.96, y_)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (-3.335, -3.955):
        c_('F', [(z_, 0.49), (z_, -0.12)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.6)
    for y_ in (-0.53, -0.76):
        c_('N', [(3.95, y_), (5.4, y_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
    for z_ in (3.96, 4.32, 4.68, 5.04, 5.39):
        c_('N', [(z_, -0.51), (z_, -0.78)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
    for y_ in (-0.27, -0.5, -0.74):
        c_('O', [(-0.25, y_), (0.84, y_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
        c_('C', [(-0.77, y_), (-0.29, y_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
    for z_ in (-0.25, 0.1, 0.47, 0.84):
        c_('O', [(z_, -0.24), (z_, -0.78)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)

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
    ds_ = m4['gov'] & (d4[2] < -3.3)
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
    gov, ic_h, sirt, dik, vent, kan, yat, kapak, fren, cam, slat = (M[a_] for a_ in ('gov', 'ic', 'sirt', 'dik', 'vent', 'kan', 'yat', 'kapak', 'fren', 'cam', 'slat'))
    kapn, kapo, kapa = M['kapn'], M['kapo'], M['kapa']
    ust = NY > 0
    dis = gov & ~ic_h
    gvd = dis | sirt | kapak | fren | vent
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
        i0 = a_.sec(z0 - r_, z0 + r_, abs(x0) - r_, abs(x0) + r_) if yuz[0] == 'W' else a_.sec(z0 - r_, z0 + r_, x0 - r_, x0 + r_)
        j = i0[X[a_.i[i0]] * x0 > 0]
        sg_, zg_ = (1 if yuz[-1] == 'L' else -1) * (X[a_.i[j]] - x0), a_.u[j] - z0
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

    # Millî işaretin koyu yerleri (armayı gölgelendirici çizer): orada perçin başları ovulmuş
    def arma_(px, py, pz, r, tx, ty_, tz, bx, by, bz):
        q1 = ((X - px) * tx + (Y - py) * ty_ + (Z - pz) * tz) / r
        q2 = ((X - px) * bx + (Y - py) * by + (Z - pz) * bz) / r
        rr = np.hypot(q1, q2)
        an = np.mod(np.arctan2(q1, q2), 2 * np.pi / 5)
        an = np.minimum(an, 2 * np.pi / 5 - an)
        ax_, ay_ = 0.3556 * math.cos(math.pi / 5) - 0.889, 0.3556 * math.sin(math.pi / 5)
        yildiz = ax_ * rr * np.sin(an) - ay_ * (rr * np.cos(an) - 0.889) > 0
        cubuk = (np.abs(q1) < 1.889) & (np.abs(q2) < 0.333) & (rr >= 1)
        ak_ = (np.abs(q1) < 1.778) & (np.abs(q2) < 0.222) & (np.abs(q2) > 0.074)
        return (rr < 1) & ~yildiz | cubuk & ~ak_, (rr < 1) | cubuk

    MAVI, ARMA = np.zeros(len(X), bool), np.zeros(len(X), bool)
    for s_ in (1, -1):
        for m_, q_ in ((dis & (YAN == s_) & (np.abs(NX) > 0.3), (1.07 * s_, 0.14, 1.54, 0.335, 0, 0, -s_, 0, 1, 0)),
                       (kan & (YAN == s_) & (ust if s_ > 0 else ~ust), (2.2 * s_, -0.1, f4_kz(2.2, 0.5), 0.3, -1, 0, 0, 0, 0, 1))):
            a_, b_ = arma_(*q_)
            MAVI |= m_ & a_
            ARMA |= m_ & b_

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek dikişlerde), çerçeve aralığınca belli belirsiz kolon farkı
    sn1 = f4_ara(Z, [(-6.14, 0.13), (-4.17, 0.02), (-4.16, 0.165), (-2.7, 0.165), (0.4, 0.2), (0.9, 0.018), (4.805, 0.018), (5.14, -0.1), (5.141, -0.065), (6.9, -0.065)])
    sn2 = f4_ara(Z, [(-6.14, 0.56), (-5.06, 0.52), (-4.17, 0.5), (-4.16, 0.535), (-3.28, 0.535), (-3.27, 0.75), (-1.8, 0.727), (0, 0.72), (0.5, 0.703), (1.4, 0.663), (3.1, 0.61), (3.4, 0.595), (5.14, 0.525), (5.97, 0.43), (6.9, 0.32)])
    iz_ = np.searchsorted([-6.14, -5.80, -5.06, -4.17, -3.28, -2.44, -0.8, 0.893, 2.13, 3.1, 3.73, 4.345, 5.14, 6.0, 6.915], Z)
    karin, tepe_ = NY < -0.78, (NY > 0.55) & (A < 0.32) & (Z < 3.1)
    iy_ = (Y > sn1).astype(np.int64) + (Y > sn2) + 3 * karin + 5 * tepe_
    yn_ = np.where(karin, 0, YAN).astype(np.int64)
    h_, hr_ = hash3(iz_ + 11, iy_ + 3, yn_ + 5).astype(np.float32), hash3(iz_ + 211, iy_ + 13, yn_ + 25).astype(np.float32)
    ara_ = np.where(Z > 3.1, 0.236, 0.148)
    hk_ = hash3(np.floor(Z / ara_).astype(np.int64) + 90, iy_ + 7, yn_ + 3).astype(np.float32)
    K = renk_(Z, [(9.3, 0xBDBBB5), (3.1, 0xBCBAB4), (0.9, 0xB9B7B1), (-3.27, 0xB6B4AD), (-3.29, 0xA1A3A6), (-4.16, 0x9C9D9F), (-4.18, 0xAAA49B), (-5.0, 0xA69E94), (-5.8, 0xA0978C), (-6.14, 0x968D83), (-6.4, 0x877E74), (-6.9, 0x7C736A)])
    kusak = np.clip((Z + 4.17) / 0.01, 0, 1) * np.clip((-3.28 - Z) / 0.01, 0, 1) * (dis | fren)  # hava freninin cilalı, mavimsi koyu kuşağı
    ark = np.clip((-4.17 - Z) / 0.012, 0, 1) * dis
    # Gövdeyi saran dikey bantların gücü: burundan yıldıza yarı (sık ve koyu bant oluklu sac gibi duruyordu), kırmızı kuşağın ardında tam
    onb = f4_ara(Z, [(-4.17, 1.0), (-3.28, 0.7), (0.9, 0.5)]).astype(np.float32)
    K = K * (1 + 0.20 * (h_ - 0.5) + 0.18 * b1 + 0.12 * b2 + onb * (0.06 * (hk_ - 0.5) + 0.08 * cz + 0.26 * kol))[:, None]
    K = K * (1 + (0.05 * (hr_ - 0.45) + 0.05 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
    # Kuşakta dik cila bantları: koyu ve parlak kolonlar
    ku_ = fbm(Z * 5.2 + 1, np.arctan2(Y - 0.2, A) * 0.8, YAN * 3 + 2, 3).astype(np.float32) - 0.5
    K = K * (1 + 0.42 * ku_ * kusak)[:, None]

    # ---- Motorun çevresi: çelik ve titanyum levhalar cilalı; çemberler arasında açık ve kahverengi kolonlar, yer yer ısı isi
    ince = fbm(Z * 26, np.arctan2(Y - 0.4, A) * 1.3 + 3 * YAN, Z * 0 + 2, 3).astype(np.float32) - 0.5
    gen_ = fbm(Z * 6.8 + 5, np.arctan2(Y - 0.4, A) * 0.7 + 2 * YAN, Z * 0 + 9, 3).astype(np.float32) - 0.5
    K = K * (1 + ark * (0.30 * ince + 0.34 * gen_))[:, None]
    K = K * (1 - (ark * np.clip(-(0.6 * gen_ + 0.4 * ince) * 2.6, 0, 1))[:, None] * np.array([0.10, 0.17, 0.25], np.float32))
    for z0_, y0_, rz_, ry_, c_1, gu_ in ((-5.35, 0.62, 0.22, 0.20, 0x6B5A4A, 0.42), (-5.75, 0.50, 0.18, 0.26, 0x62523F, 0.46), (-5.95, 0.72, 0.16, 0.20, 0x57483A, 0.50), (-5.05, 0.75, 0.16, 0.16, 0x786754, 0.36), (-4.45, 0.14, 0.16, 0.12, 0x74624E, 0.40),
                                         (-4.75, 0.06, 0.20, 0.13, 0x6A5946, 0.40), (-5.5, 0.10, 0.25, 0.14, 0x74634F, 0.34), (-6.05, 0.25, 0.14, 0.34, 0x5C4E41, 0.42), (-5.7, -0.08, 0.35, 0.12, 0x5E5142, 0.42), (-4.9, -0.18, 0.40, 0.10, 0x5E5346, 0.40),
                                         (-5.22, 0.36, 0.10, 0.24, 0x8D8FA2, 0.26), (-5.9, 0.34, 0.09, 0.2, 0x8587A0, 0.28)):
        lk_ = (ark * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * gu_ * np.clip(0.35 + 2.4 * (g_((4, 3, 5), z0_ * 7) - 0.38), 0, 1.3)).astype(np.float32)
        boya(lk_, lin(c_1) * (1 + 0.3 * (n_in - 0.5))[:, None])
    # Arka halkanın kenarı ve içi: yanık
    boya(dis * np.clip((-6.2 - Z) / 0.35, 0, 1) * 0.45, lin(0x4E463D) * (1 + 0.5 * b2)[:, None])
    boya(ic_h * 0.95, lin(0x2C2824) * (1 + 0.5 * b2)[:, None])

    # ---- Kapaklar, sırt çıkıntısı, karın yüzgeci
    K = np.where(kapn[:, None], lin(0xC4C7C8) * (1 + 0.14 * b1 + 0.12 * b2)[:, None], K)
    K = np.where(kapo[:, None], lin(0xB9BABA) * (1 + 0.16 * b1 + 0.13 * b2)[:, None], K)
    K = np.where(kapa[:, None], lin(0x9BA5AD) * (1 + 0.16 * b1 + 0.14 * b2)[:, None], K)
    K = np.where(sirt[:, None], lin(0xB4B2AB) * (1 + 0.18 * b1 + 0.14 * b2 + 0.14 * (hash3(np.searchsorted([-2.5, -1.95, -1.38, -1.1, -0.4, 0.36, 1.1, 1.65, 2.2, 2.75, 3.3, 3.85], Z) + 5, 0 * yn_, 0 * yn_ + 2).astype(np.float32) - 0.5))[:, None], K)
    vz_ = np.interp(Y, [-0.98, -0.45], [-1.95, -1.6])
    K = np.where(vent[:, None], lin(0xA9AFA8) * (1 + 0.14 * b1 + 0.12 * b2)[:, None], K)
    boya(vent * orta(vz_ - Z - 0.05, 0.02) * 0.75, lin(0x4B4C49) * (1 + 0.3 * b2)[:, None])

    # ---- Dikey kuyruk: sarımsı gri vernikli metal; ön kirişin önü biraz yeşil, dümen koyu; levhalar arasında ton farkı
    kir1 = f4_ara(Y, [(0.80, -4.60), (2.27, -5.50)])  # ön kiriş (z)
    on_k = dik & (Z > kir1)
    dum_ = PI2 == 4
    d_h = hash3(on_k.astype(np.int64) + 2 * (Y > 2.27) + 4 * dum_ + 8 * (Z < -5.9) + 61, (Y > 1.05).astype(np.int64) + (Y > 1.62) * on_k, yn_ + 3).astype(np.float32)
    fm = np.where(on_k[:, None], lin(0xB5B4A4), lin(0xB8B4A6))
    fm = np.where((dum_ | (Z < -5.93) & (Y < 2.27) & (Y > 1.05))[:, None], lin(0x9A9486), fm)
    dk1 = fbm(Z * 1.3 + 2, Y * 15 + 4 * YAN, Z * 0 + 6, 3).astype(np.float32) - 0.5  # yatay kaburga izleri
    dk2 = fbm((Z + 0.62 * Y) * 6, Y * 0.9, YAN * 3 + 7, 3).astype(np.float32) - 0.5
    fm = fm * (1 + 0.10 * (d_h - 0.5) + 0.16 * b1 + 0.12 * b2 + 0.22 * dk1 + 0.16 * dk2)[:, None] * (1 + (0.12 * b2 + 0.05 * dk1)[:, None] * np.array([1, 0.1, -1.1], np.float32))
    K = np.where(dik[:, None], fm, K)
    boya(dik * np.clip((dk1 - 0.05) / 0.2, 0, 1) * np.clip((-5.2 - Z) / 0.5, 0, 1) * 0.30, lin(0x6E6250) * (1 + 0.3 * b2)[:, None])
    # Dümenin burnu ve kapakları, kuyruğun arka duvarı: yalnız menteşe aralığından görünür
    mz_ = -6.07 - (Y - 1.413) * 0.137
    arl = dum_ & ((np.abs(NX) < 0.6) & (NZ2 > 0.3) & (Z > mz_ - 0.05) | (np.abs(NY) > 0.8)) | dik & ~dum_ & (np.abs(NX) < 0.6) & (Z < mz_ + 0.03) & (Y > 1.405) & (Y < 2.38) & ((NZ2 < -0.4) | (np.abs(NY) > 0.8)) & (Z > -6.75)
    boyali(arl * 1.0, lin(0x1F1D1A))

    # ---- Yatay kuyruk: açık mavimsi gri boya; kaburga aralarında belli belirsiz ton, uçuş yönünde ince izler
    y_h = hash3(np.floor((A - 0.30) / 0.162).astype(np.int64) + 30, (Z < np.interp(A, TR[:, 0], TR[:, 2]) - 0.44 * np.interp(A, TR[:, 0], TR[:, 3])).astype(np.int64), 0 * yn_ + ust).astype(np.float32)
    yz_i = fbm(A * 13, Z * 0.8 + 3, Z * 0 + 8, 3).astype(np.float32) - 0.5
    K = np.where(yat[:, None], (lin(0xAEB2B6) if True else 0) * (1 + 0.07 * (y_h - 0.5) + 0.12 * b1 + 0.09 * b2 + 0.12 * yz_i)[:, None] * (1 + 0.05 * b2[:, None] * np.array([1, 0, -1], np.float32)), K)
    BOY = np.where(yat, 1.0, BOY).astype(np.float32)

    # ---- Kanat: üstü beyaz, altı çıplak metal
    w_xc = (f4_le(A) - Z) / f4_ve(A)
    w_i = np.where(slat, 1, np.where(PI2 == 2, 2, np.where(PI2 == 6, 3, np.where(A > 3.206, 4, 0)))).astype(np.int64)
    w_h = hash3(w_i + 70, np.floor(w_xc * 5).astype(np.int64) * (w_i == 0) + 3, yn_ + 2 * ust).astype(np.float32)
    w_iz = fbm(X * 11, Y * 3, Z * 0.55, 3).astype(np.float32) - 0.5
    alt_ = lin(0xB4B4B1) * (1 + 0.12 * (w_h - 0.5) + 0.18 * b1 + 0.13 * b2 + 0.3 * w_iz)[:, None] * (1 + 0.12 * b2[:, None] * np.array([1, 0, -1], np.float32))
    kb_ = np.clip((fbm(X * 1.9 + 3, Y, Z * 0.7 + 5, 4).astype(np.float32) - 0.44) / 0.2, 0, 1) * (0.35 + 0.65 * np.exp(-np.clip(A - 1.0, 0, 9) / 1.0))
    alt_ = alt_ * (1 - 0.25 * kb_[:, None]) + lin(0x82786A) * 0.25 * kb_[:, None]
    K = np.where(kanA[:, None], alt_, K)
    bey = lin(0xE6E5DF) * (1 + 0.035 * (w_h - 0.5) + 0.05 * b1 + 0.05 * b2 + 0.05 * w_iz + 0.03 * (n_in - 0.5))[:, None]
    # Beyaz boya güneşte ve kirden sararır: kökte ve menteşe çizgilerinin yanında sıcak gri bulutlar
    sr_ = np.clip((0.55 * n_bu + 0.45 * n_or - 0.42) / 0.2, 0, 1) * (0.35 + 0.65 * np.exp(-np.clip(A - 1.0, 0, 9) / 0.9))
    bey = bey * (1 - (0.30 * sr_)[:, None]) + lin(0xCBC5B5) * (0.30 * sr_)[:, None]
    ustm = orta(-NY * 0.05, 0.004) * kan  # sınır hücum kenarının ortasında
    boya(ustm, bey)
    BOY = np.where(kan, ustm, BOY).astype(np.float32)
    # Menteşe aralıklarında kalan yüzler (kesik uçlar, kapakçıkların burnu, kanadın arka duvarı): gölgede ve kirli
    aral = (PI2 == 2) | (PI2 == 6)
    aral = aral & ((np.abs(NX) > 0.75) | (NZ2 > 0.45) & (w_xc < 0.76)) | slat & ((np.abs(NX) > 0.8) | (NZ2 < -0.5)) | kan & (PI2 == 1) & (A < 3.205) & (np.abs(NY) < 0.6) & (w_xc > 0.6) | kan & (PI2 == 1) & (A < 3.205) & (NZ2 > 0.6) & (w_xc > 0.10) & (w_xc < 0.2)
    boyali(aral * 0.95, lin(0x24221E))

    # ---- Boyalı yerler: radom, kara parlama önleyici ve kokpit çevresi, hava ağzının ön şeridi, sırttaki beyaz levhalar, kırmızı kuşak
    SIYAH, KIRMIZI, AK, SARI = lin(0x1F1F20), lin(0xB5322B), lin(0xDFDDD5), lin(0xDDB62A)
    rad_ = dis * orta(f4_ara(Y, [(-0.40, 7.26), (0.375, 7.285)]) - Z, 0.004)
    boyali(rad_, lin(0xDFDED7))
    boya(rad_ * np.clip((0.5 * n_bu + 0.5 * n_or - 0.44) / 0.2, 0, 1) * 0.22, lin(0xB9B4A6)[None])
    aci_ = np.degrees(np.arctan2(Y - f4_cy(Z), A))
    ks_ = np.where(Z > 7.28, (aci_ - f4_ara(Z, [(9.27, 40), (8.4, 42), (7.28, 42.5)])) * np.interp(Z, HZ[:, 0], HZ[:, 1]) * 0.0175, Y - f4_ara(Z, F4_KARA))
    kara = (dis | cam) * orta(-ks_, 0.004) * orta(5.142 - Z, 0.004)
    # Camın arkasında eşik ve çerçeveler; arka camın altındaki dar şerit
    kara = np.maximum(kara, cam * 1.0)
    kara = np.maximum(kara, dis * orta(f4_ara(Z, [(4.36, 0.655), (5.149, 0.588)]) - Y, 0.004) * orta(Z - 5.142, 0.004) * orta(4.40 - Z, 0.004)).astype(np.float32)
    boyali(kara, lin(0x4B4641) * (1 + 0.20 * (n_bu - 0.5) + 0.14 * (n_or - 0.5) + 0.10 * np.clip((Z - 7.0) / 2.0, 0, 1))[:, None], 0.8)
    # Hava ağzı kaportasının önü: dudak boyunca koyu gri şerit
    da_ = np.degrees(np.arctan2(Y - 0.13, A - 0.74))
    dud_ = f4_ara(da_, F4_DUDAK)
    agz = dis * (A > 0.44) * (Z < 2.51) * orta(dud_ - 0.115 - Z, 0.004) * ((A > 0.62) | (np.abs(NX) < 0.85) | (np.abs(NY) > 0.4)) * ((Y > 0.13) | (Y < -0.2) | (A > 0.62)) * (Z > 2.1)
    # Kaportanın gövdeyle birleştiği oluklara kadar (üstte 116°, altta -112°); ötesi gövde kabuğu
    agz = agz * orta(np.maximum(da_ - 116, -112 - da_) * 0.0175 * np.hypot(A - 0.74, Y - 0.13), 0.004)
    boyali(agz * 0.96, lin(0x3D3A38))
    # Kaportanın arkasında kalan gövde duvarı: kanalın gölgesinde is
    dvr = (dis & (Z < 2.62) & (Z > 2.2) & (A < 0.612) & (A > 0.5) & (np.abs(NX) > 0.7)) * orta(np.maximum(Y - 0.47, -0.26 - Y), 0.03)
    boya(dvr * np.clip((2.62 - Z) / 0.25, 0, 1) * 0.75, lin(0x2B2927)[None])
    for sg_ in (1, -1):
        for a_, j in ((F['T'], F['T'].kutu(3.07, 3.70, min(0.075 * sg_, 0.25 * sg_), max(0.075 * sg_, 0.25 * sg_), 0.006)),):
            t_ = orta(j[1]) * 0.95
            bas(a_, j[0], t_, lin(0xE3E1DA) * (1 + 0.1 * b2[a_.i[j[0]]])[:, None])
            BOY[a_.i[j[0]]] = np.maximum(BOY[a_.i[j[0]]], t_)
    # Kırmızı ince kuşak: hava freninin hemen ardında, kuyruğun dibinden de geçer
    kir_k = (dis | dik & (Y < 1.4)) * orta(np.abs(Z + 4.045) - 0.024, 0.004)
    boyali(kir_k * (1 - 0.35 * asinm), KIRMIZI, 1.2)

    # ---- Yazılar: gövdede servis adı, sağ kanadın üstünde ve solun altında USAF, kanatta basma uyarısı
    KOYU = lin(0x232322)
    yazi_('Y', 'usairforce', 4.94, -0.005, 0.30, KOYU, 0.97, 2.74, 0.0, 0.05, True)
    yazi_d('WU', 'usaf', -2.075, -1.03, 1.83, 0.62, KOYU, 0.97, 0.0, 0.05, True)
    yazi_d('WL', 'usaf', 2.075, -1.03, 1.83, 0.62, KOYU, 0.97, 0.0, 0.05, True)
    GRI_Y = lin(0x77756F)
    for s_ in (1, -1):
        for x_, t_, e_ in ((1.72, 0.185, 0.0), (1.66, 0.85, 0.0), (2.76, 0.86, 0.0)):
            yazi_d('WU', 'f104_basma', x_ * s_, f4_kz(x_, t_ + (0.02 if t_ < 0.5 else 0)), 0.33, 0.062, GRI_Y, 0.85, (26.0 if t_ < 0.5 else 0.0) * s_, 0.25)

    def kalip(yuz, sk, renk, mix=0.95, asn=0.5):
        # Boyalı küçük etiket: şekil + solma + altındaki metalin aşınması
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk)
            i = a_.i[j]
            t_ = orta(sd) * mix * (1 - asn * asinm[i])
            bas_i(i, t_, renk * (1 + 0.14 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])
            BOY[i] = np.maximum(BOY[i], t_)

    def ok_(ad_, z0, y0, z1, y1, h, w):
        # Kurtarma oku: (z0, y0) kuyruğu, (z1, y1) ucu; sarı, içinde siyah yazı (hep soldan sağa okunur)
        L = math.hypot(z1 - z0, y1 - y0)
        tz, ty = (z1 - z0) / L, (y1 - y0) / L
        p_ = lambda s_, t_: (z0 + s_ * tz - t_ * ty, y0 + s_ * ty + t_ * tz)
        b_ = L - 0.8 * w
        kalip(ad_, ('c', [p_(0, -h / 2), p_(b_, -h / 2), p_(L, 0), p_(b_, h / 2), p_(0, h / 2)]), SARI)
        m_ = p_(b_ * 0.5 + 0.01, 0)
        yazi_(ad_, 'f8u_rescue', m_[0], m_[1], h * 0.6, SIYAH, 0.92, b_ * 0.82, math.degrees(math.atan2((y1 - y0) * (1 if z1 > z0 else -1), abs(z1 - z0))) * (1 if ad_[-1] == 'L' else 1), 0.2)

    KIRY = lin(0xA8332C)
    # ---- Sol yan: sarı kurtarma okları, kara talimat levhası, koltuk üçgeni, kırmızı çerçeveli metin
    ok_('YL', 6.83, 0.296, 6.37, 0.318, 0.088, 0.088)
    ok_('YL', 5.74, 0.352, 6.18, 0.328, 0.088, 0.088)
    kalip('YL', ('c', [(6.335, 0.375), (6.22, 0.38), (6.225, 0.30), (6.278, 0.255), (6.33, 0.30)]), SARI)
    kalip('YL', ('k', 6.35, 6.83, 0.04, 0.245, 0.006), lin(0x201F1D))
    for r_, (e0_, e1_) in enumerate(((6.72, 6.46), (6.80, 6.40), (6.79, 6.43), (6.80, 6.38), (6.78, 6.5))):
        satir('YL', e0_, e1_, 0.218 - 0.037 * r_, 0.021 if r_ else 0.026, SARI, 11 + r_, 0.85)
    for ad_, z0_, z1_, zu_ in (('YL', 5.60, 5.365, 5.485), ('YR', 5.52, 5.345, 5.435)):
        ya_, yb_ = (0.488, 0.345) if ad_ == 'YL' else (0.468, 0.315)
        kalip(ad_, ('c', [(z0_, ya_), (z1_, ya_ + 0.004), (zu_, yb_)]), AK)
        m_ = lambda q_, c0_: c0_ + (q_ - c0_) * 0.78
        kalip(ad_, ('c', [(m_(z0_, zu_), ya_ - 0.012), (m_(z1_, zu_), ya_ - 0.009), (zu_, yb_ + 0.024)]), lin(0xC3362E))
        satir(ad_, z0_ - 0.05, z1_ + 0.05, ya_ - 0.034, 0.016, AK, 3, 0.8)
        satir(ad_, z0_ - 0.07, z1_ + 0.07, ya_ - 0.058, 0.014, AK, 5, 0.7)
    for ad_, z0_, z1_, y0_, y1_ in (('YL', 5.54, 5.71, 0.01, 0.272), ('YR', 5.50, 5.665, 0.02, 0.27)):
        for ad2_ in (ad_,):
            a_ = F[ad2_]
            j, sd, _, _ = a_.kutu(z0_, z1_, y0_, y1_, 0.004)
            bas(a_, j, orta(np.abs(sd + 0.005) - 0.004) * (1 - 0.5 * asinm[a_.i[j]]), KIRY, 0.85)
            for r_ in range(9):
                satir(ad2_, z0_ + 0.015, z1_ - 0.015 - 0.03 * (r_ % 3 == 2), y1_ - 0.025 - 0.0265 * r_, 0.014, KIRY, 20 + r_, 0.75)
    # ---- Sağ yan: sarı kurtarma levhası, kokpit camının kolu
    kalip('YR', ('k', 6.48, 6.92, 0.008, 0.263, 0.006), SARI)
    yazi_('YR', 'f8u_rescue', 6.70, 0.215, 0.062, SIYAH, 0.92, 0.27, 0.0, 0.2)
    for r_, (e0_, e1_) in enumerate(((6.88, 6.52), (6.88, 6.55), (6.86, 6.52), (6.88, 6.66))):
        satir('YR', e0_, e1_, 0.155 - 0.038 * r_, 0.02, SIYAH, 31 + r_, 0.85)
    cerceve('YR', ('d', 6.185, 0.335, 0.075), 0.012, AK, 0.8)
    cerceve('YR', ('d', 6.185, 0.335, 0.050), 0.014, SARI, 0.9)
    kalip('YR', ('c', [(6.21, 0.25), (6.16, 0.25), (6.16, 0.13), (6.14, 0.13), (6.185, 0.07), (6.23, 0.13), (6.21, 0.13)]), SARI)
    kalip('YR', ('k', 6.30, 6.46, 0.255, 0.30, 0.004), SARI)
    satir('YR', 6.44, 6.32, 0.277, 0.022, SIYAH, 41, 0.8)
    kalip('YR', ('k', 5.98, 6.11, 0.20, 0.245, 0.004), SARI)
    satir('YR', 6.10, 5.99, 0.222, 0.02, SIYAH, 42, 0.8)

    # ---- Halkalı kapaklar: yangın ve yakıt uyarısı
    for yz_, z0_, v0_, r_ in (('YL', 2.89, 0.476, 0.085), ('T', 2.95, 0.21, 0.07), ('T', 1.1, 0.16, 0.08)):
        cerceve(yz_, ('d', z0_, v0_, r_), 0.045 if yz_ == 'YL' else 0.036, KIRY, 0.85)
        for ad_ in yuz_(yz_):
            j, sd, _, _ = F[ad_].daire(z0_, v0_, r_)
            bas(F[ad_], j, orta(sd + 0.024) * 0.8, lin(0xD9D6CC))
    kalip('YL', ('k', 2.855, 2.925, 0.466, 0.488, 0.003), KIRY)
    # ---- Arka gövde: sarı çerçeveli levha, kırmızı uyarı metinleri ve oklar
    for ad_ in ('YL', 'YR'):
        a_ = F[ad_]
        j, sd, _, _ = a_.kutu(-3.895, -3.585, -0.27, -0.14, 0.008)
        bas(a_, j, orta(sd) * 0.55, lin(0xBDB9AC) * (1 + 0.2 * (n_or[a_.i[j]] - 0.5))[:, None])
        bas(a_, j, orta(np.abs(sd + 0.007) - 0.006) * (1 - 0.5 * asinm[a_.i[j]]), SARI, 0.9)
        for r_ in range(3):
            satir(ad_, -3.62, -3.86 + 0.04 * r_, -0.178 - 0.026 * r_, 0.014, lin(0x4A4438), 50 + r_, 0.75)
        for y0_ in (0.29, 0.115):
            for r_ in range(4):
                satir(ad_, -4.28 - 0.02 * (r_ % 2), -4.52 + 0.03 * (r_ == 3), y0_ + 0.042 - 0.028 * r_, 0.015, KIRY, 60 + r_ + int(y0_ * 100), 0.7)
        serit(ad_, [(-4.25, -0.035), (-4.555, -0.035)], 0.011, KIRY, 0.8)
        serit(ad_, [(-4.555, -0.03), (-4.555, -0.085)], 0.011, KIRY, 0.8)
        serit(ad_, [(-4.8, -0.005), (-4.77, -0.135)], 0.022, KIRY, 0.8)
        serit(ad_, [(-5.9, 0.12), (-5.865, -0.01)], 0.022, KIRY, 0.8)
        satir(ad_, -4.62, -4.76, -0.12, 0.014, KIRY, 71, 0.6)
        satir(ad_, -5.72, -5.85, 0.0, 0.014, KIRY, 72, 0.6)
    # ---- Bakım yazıları: okunmayacak kadar küçük, yer yer koyu gri ve kırmızı
    ky3 = lin(0x4A4740)
    for ad_, z0_, z1_, y0_, sat_, c_3, h_3 in (('YL', 7.17, 7.0, 0.20, 3, ky3, 0.014), ('YL', 7.10, 6.95, -0.21, 4, ky3, 0.014), ('YL', 6.62, 6.42, -0.17, 3, ky3, 0.014), ('YL', 5.05, 4.80, 0.42, 3, ky3, 0.013), ('YL', 4.35, 4.20, 0.26, 4, ky3, 0.013),
                                               ('YL', 4.05, 3.80, -0.31, 3, ky3, 0.014), ('YL', 3.60, 3.42, 0.50, 3, KIRY, 0.013), ('YL', 3.34, 3.2, -0.10, 5, ky3, 0.012), ('YL', 2.80, 2.66, 0.53, 4, ky3, 0.013), ('YL', 4.98, 4.72, -0.30, 2, ky3, 0.014),
                                               ('YL', 0.60, 0.42, 0.31, 4, KIRY, 0.012), ('YL', -0.10, -0.30, 0.33, 3, ky3, 0.013), ('YL', -1.55, -1.72, 0.46, 4, ky3, 0.012), ('YL', -2.5, -2.86, 0.70, 2, lin(0xD2CFC6), 0.02), ('YL', -2.55, -2.75, 0.52, 3, ky3, 0.013),
                                               ('YL', -5.0, -5.14, 0.44, 4, ky3, 0.012), ('YL', 0.05, -0.2, -0.38, 3, ky3, 0.013), ('YL', 5.05, 4.88, -0.36, 5, KIRY, 0.012),
                                               ('YR', 7.16, 7.02, 0.16, 3, ky3, 0.013), ('YR', 7.05, 6.9, -0.22, 5, ky3, 0.013), ('YR', 4.95, 4.72, 0.40, 3, ky3, 0.013), ('YR', 4.62, 4.46, 0.455, 3, ky3, 0.013), ('YR', 3.66, 3.36, 0.475, 1, KIRY, 0.018),
                                               ('YR', 3.62, 3.40, -0.06, 4, KIRY, 0.013), ('YR', 3.34, 3.2, 0.14, 4, KIRY, 0.012), ('YR', 3.0, 2.86, -0.22, 5, KIRY, 0.012), ('YR', 2.02, 1.72, 0.405, 2, ky3, 0.013), ('YR', 0.55, 0.38, 0.30, 4, ky3, 0.012),
                                               ('YR', -0.12, -0.30, 0.33, 3, ky3, 0.013), ('YR', -1.0, -1.22, 0.70, 2, ky3, 0.013), ('YR', -2.52, -2.74, 0.50, 4, ky3, 0.013), ('YR', -5.0, -5.14, 0.44, 4, ky3, 0.012), ('YR', 5.05, 4.88, -0.36, 5, KIRY, 0.012)):
        for r_ in range(sat_):
            ks2 = 0.75 + 0.25 * math.sin(r_ * 2.3 + z0_ * 5)
            satir(ad_, z0_, z0_ + (z1_ - z0_) * ks2, y0_ - 1.9 * h_3 * r_, h_3, c_3, int(abs(z0_) * 31) + r_, 0.7)
    for z0_, z1_, y0_ in ((-4.62, -4.80, 1.42), (-4.50, -4.62, 1.23), (-5.32, -5.5, 1.62), (-5.36, -5.52, 2.33)):
        for r_ in range(2):
            satir('D', z0_, z1_, y0_ - 0.026 * r_, 0.013, ky3, 80 + r_ + int(-z0_ * 10), 0.65)
    for yz_, z0_, z1_, y0_, sat_ in (('N', 5.2, 4.9, -0.60, 3), ('N', 4.45, 4.15, -0.62, 4), ('O', 0.66, 0.36, -0.44, 4), ('O', 0.05, -0.15, -0.46, 3), ('F', -3.45, -3.75, 0.26, 3)):
        for r_ in range(sat_):
            satir(yz_, z0_, z1_ + 0.04 * (r_ % 2), y0_ - 0.027 * r_, 0.014, KIRY if yz_ == 'N' and z0_ > 5 else ky3, 90 + r_, 0.7)
    # Kanat uçlarında kısa kara çizgiler: hücum kenarı kapağının açı işaretleri; kökte ve uçta küçük metin
    for x_, t0_, t1_ in ((3.06, 0.165, 0.215), (3.10, 0.165, 0.215), (3.06, 0.745, 0.80), (3.10, 0.745, 0.80), (3.14, 0.95, 0.985)):
        serit('WU', [(f4_kz(x_, t0_), x_), (f4_kz(x_, t1_), x_)], 0.012, KOYU, 0.75)
    # Beyaz levhaların önündeki kara kapaklar, sağda gömme hava ağzı, solda top oluğunun çevresi
    kalip('YR', ('c', [(4.50, -0.332), (4.09, -0.305), (4.09, -0.367)]), lin(0x1D1C1A), 0.95, 0.1)
    kalip('YL', ('k', -2.90, -2.48, 0.655, 0.705, 0.02), lin(0x2A2927), 0.9, 0.2)
    kalip('T', ('k', -2.30, -1.98, 0.36, 0.46, 0.02), lin(0x2A2927), 0.9, 0.2)
    for z_ in (-2.06, -2.14, -2.22):
        serit('T', [(z_, 0.375), (z_, 0.445)], 0.012, lin(0x8F8D86), 0.8)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; cilalı metalde çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
    boyl = np.clip(BOY, 0, 1)
    metal = 1 - boyl
    acik_b = boyl * (K.sum(-1) > 1.2)  # beyaz ve açık gri boya
    koyu_b = np.clip(boyl * (K.sum(-1) < 0.35), 0, 1)
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, onb, np.where(dik, 0.7, np.where(kanU, 0.36, np.where(yat, 0.42, 0.6)))).astype(np.float32)
    # Perçin sırasının çukurunda kir: çerçeve aralığınca yumuşak kahve kolonlar (arka gövdede en belirgin)
    boya(np.clip(cek * np.where(ark > 0.5, 0.17, np.where(dik, 0.20, np.where(gvd, 0.12 * onb, np.where(yat, 0.10, 0.06)))) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b), KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.10 + 0.26 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.7)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.14 + 0.20 * lek) * (1 - koyu_b) * kir_g, KAH * 1.5)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.34 * ky_ + 0.06) * (0.72 + 0.55 * n_or), 0, 0.6) * np.where(koyu_b > 0.5, 0.5, 1) * np.where(kanU | yat, 0.75, 1), KAH * np.where(gvd, 0.9, 1.3)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    boya(nk_ * np.clip(np.where(gvd, 0.42 * (0.2 + 0.8 * onb), np.where(dik, 0.40, np.where(kanU | yat, 0.26, 0.36))) * (0.55 + 0.8 * n_or), 0, 0.9) * np.clip(1 - koyu_b - ISR, 0, 1) * ~MAVI, KAH * 0.95)
    boya(nk_ * np.maximum(0.45 * koyu_b * (1 - ISR) * (0.4 + np.clip((n_or - 0.34) / 0.2, 0, 1)), 0.45 * ISR * np.clip((n_or - 0.60) / 0.06, 0, 1)), lin(0xBDBBB2)[None])
    boya(nk_ * np.where(kan, 0.5, 0.85) * MAVI * np.clip((n_or - 0.26) / 0.2, 0, 1), lin(0xF4F2EC)[None])
    # Levha kenarı metalde sürtünmeden parlar
    K *= (1 + 0.10 * np.clip(ken, 0, 1) * metal * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, kapakların altından incelen izler, karında yağ
    sm_ = np.zeros(len(X), np.float32)
    for z0_, gu_ in ((6.92, 0.6), (5.95, 0.4), (5.14, 1.0), (4.345, 0.6), (3.96, 0.6), (3.73, 0.7), (3.1, 1.0), (2.5, 0.5), (0.893, 0.9), (0.477, 0.4), (-0.42, 0.45), (-0.8, 0.5), (-1.2, 0.45), (-1.8, 0.45), (-2.44, 0.7), (-3.28, 0.7), (-4.17, 0.7), (-5.06, 0.8), (-5.8, 0.9)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
    sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    sm_ = sm_ * onb
    boya(0.42 * sm_ * gvd * (1 - 0.6 * boyl) * (1 - 0.9 * ISR), lin(0x5A4F41)[None])
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = onb * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * dis * np.clip(1 - np.abs(NY) * 0.6, 0, 1) * (1 - 0.7 * boyl)
    K = K * (1 - (0.11 * dus)[:, None] * np.array([0.85, 1.0, 1.22], np.float32))
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.32, 5.2, 6.9, 0.30), (0.52, 3.4, 5.1, 0.36), (0.60, 3.1, 3.72, 0.4), (0.0, 3.15, 5.1, 0.34), (-0.08, 5.2, 6.9, 0.3), (0.60, 0.95, 2.1, 0.3), (0.44, -0.4, 0.0, 0.3), (0.40, -1.2, -0.45, 0.3), (0.70, -2.4, -1.3, 0.34), (0.50, -6.1, -4.2, 0.4), (0.03, -6.0, -4.2, 0.3), (0.10, -2.9, 0.85, 0.32)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(0.36 * onb * sz_ * ak_ * dis * (np.abs(NX) > 0.25) * (1 - 0.7 * boyl) * (1 - 0.8 * ARMA) * (1 - 0.7 * ISR), lin(0x5F5341)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar ve çıkıntının dibinde kir
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((2.95, 0.05, 0.5), (2.5, 0.04, 0.6), (1.9, 0.05, 0.4), (0.9, 0.05, 0.7), (0.5, 0.04, 0.4), (0.05, 0.05, 0.5), (-0.42, 0.04, 0.55), (-0.85, 0.05, 0.4), (-1.25, 0.04, 0.6), (-1.65, 0.05, 0.45), (-2.1, 0.04, 0.5), (-2.46, 0.05, 0.7), (-2.9, 0.04, 0.5), (-4.2, 0.05, 0.7), (-4.62, 0.05, 0.5), (-5.06, 0.05, 0.8), (-5.45, 0.05, 0.6), (-5.82, 0.05, 0.9)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * onb * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1)) * (1 - 0.8 * boyl)
    K = K * (1 - (0.30 * bant)[:, None] * np.array([0.88, 1.0, 1.16], np.float32))
    boya(np.clip(0.36 * dis * (NY > 0.4) * np.exp(-((A - 0.075) / 0.045) ** 2) * np.clip((4.3 - Z) / 0.3, 0, 1) * (0.3 + 1.0 * n_or), 0, 0.5) * (1 - 0.7 * boyl), lin(0x57503F)[None])
    # Karın: silme bulutları, yağ ve hidrolik izleri (takım yuvalarının ardında), hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = gvd * np.clip((f4_ara(Z, [(9, -0.30), (3, -0.30), (1, -0.32), (-3, -0.25), (-6.5, 0.12)]) - Y) / 0.28, 0, 1)
    boya(altm * (0.10 + 0.28 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyl) * (1 - 0.9 * ISR), lin(0x5C564E)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((5.45, 0.20, 1.6, 0.40), (3.93, 0.22, 1.3, 0.45), (-0.78, 0.55, 1.6, 0.55), (-3.95, 0.40, 1.6, 0.45), (0.86, 0.5, 0.7, 0.35)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3A3026)[None])
    # Top oluğunun çevresinde ve ardında barut isi
    ge = 5.75 - Z
    ey_ = -0.315 - 0.05 * np.clip(ge, 0, 3)
    q = np.clip(1.25 - np.abs(Y - ey_) / (0.055 + 0.055 * np.clip(ge, 0, 1.6)), 0, 1) * np.clip((ge + 0.45) / 0.35, 0, 1) * np.clip(1 - ge / 1.9, 0, 1) * dis * (X > 0) * (np.abs(NX) > 0.2)
    boya(np.clip(q * 0.62 * (0.5 + 1.1 * (fbm(Y * 24 + 3, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32) - 0.3)), 0, 0.7), lin(0x34302A)[None])
    # Kanadın üstü: menteşe çizgilerinin yanında gri kir, uçuş yönünde ince izler; kökte basılan yer
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.045 * iz3 * (kan | yat))[:, None] * np.array([0.85, 1.0, 1.25], np.float32))
    mf_, ms_ = (w_xc - 0.718) * f4_ve(A), (w_xc - 0.15) * f4_ve(A)
    boya(kanU * np.clip((0.34 * np.exp(-(np.abs(mf_ - 0.02) / 0.05) ** 1.3) + 0.22 * np.exp(-(np.abs(ms_ - 0.012) / 0.03) ** 1.3)) * (0.25 + 1.2 * np.clip((0.6 * n_or + 0.4 * n_in - 0.3) / 0.35, 0, 1)), 0, 0.5) * (A < 3.21), lin(0x6F6B62)[None])
    boya(kanU * 0.20 * np.clip(mf_ / 0.02, 0, 1) * np.clip(1 - mf_ / 0.45, 0, 1) * np.clip((fbm(A * 26 + 7 * YAN, Z * 0.7, Z * 0 + 29, 3).astype(np.float32) - 0.53) / 0.12, 0, 1), lin(0x7A7160)[None])
    boya(kanU * 0.22 * (A < 1.45) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1), lin(0x8C8878)[None])
    boya(kanA * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.16, lin(0x6E675B)[None])
    # Dikey kuyruk: yatık kir izleri, dibinde sarı leke; yatay kuyrukta kaburga dipleri
    kd2 = dik * np.clip((fbm((Z + 0.75 * Y) * 9, Y * 1.1, Z * 0 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.09 * kd2)[:, None] * np.array([0.8, 0.97, 1.28], np.float32))
    boya(dik * 0.30 * np.clip((1.12 - Y) / 0.16, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1), lin(0x6E6148)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.13 * cx_ * (1 - MAVI))[:, None]
    # Dökülme: boyalı yerin kenarında ve perçinlerde altındaki metal görünür
    hx_ = g_((30, 30, 30), 5)
    dok = boyl * (hx_ > 0.86 + 0.05 * ISR - 0.07 * np.clip(cv * 1.4, 0, 1) - 0.05 * np.clip(ken, 0, 1)) * ~yat * (1 - 0.8 * kanU) * ~(aral | arl)
    boya(dok * 0.8, lin(0xA9A8A4) * (1 + 0.2 * b2)[:, None])
    BOY = BOY * (1 - dok)

    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar): dikey kuyruk vernikli, yarı metal
    PAY1 = np.clip(BOY, 0, 1)
    PAY1 = np.maximum(PAY1, np.where(dik, 0.56, np.where(vent, 0.60, np.where(kanA, 0.52, 0))))
    PAY1 = np.maximum(PAY1, np.clip(0.55 * sm_ * gvd + 0.5 * bant + 0.4 * altm * yg_, 0, 0.55))  # kir metalin parlamasını örter
    PAY1 = np.where(ic_h, 0.62, PAY1)
    PAY1 = np.where((ISR > 0.02) & ~kanU, np.minimum(PAY1, 0.38), PAY1)
    KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.5 * np.clip(halo * 2.2, 0, 1) * lek, 0, 1)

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
    # ---- Parlaklık: cila levhadan levhaya ve bulut bulut değişir; kuşak ve arka gövde en parlak, kirli yer mat, boya yarı parlak
    g1 = 0.75 + 0.18 * (hr_ - 0.5) + 0.20 * b1 + 0.12 * b2 + onb * (0.05 * (hk_ - 0.5) + 0.10 * cz)
    g1 = np.where(ark > 0.5, 0.74 + 0.16 * (hr_ - 0.5) + 0.18 * b1 + 0.12 * b2 + 0.18 * ince, g1)
    g1 = g1 + 0.09 * kusak
    g1 = np.where(dik, 0.60 + 0.16 * b1 + 0.12 * b2, np.where(kanA, 0.62 + 0.18 * b1 + 0.12 * b2 + 0.12 * w_iz, g1))
    g1 = np.where(vent, 0.5, g1)
    g1 = g1 * (1 - 0.40 * KIR1)
    bp_ = np.where(yat, 0.44, np.where(kan, 0.50, np.where(rad_ > 0.5, 0.52, 0.42))) + 0.16 * b1 + 0.12 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    bp_ = np.where(kara > 0.5, 0.30 + 0.12 * (n_or - 0.5) + 0.1 * b1, bp_)
    bp_ = bp_ * (1 - ISR) + (0.24 + 0.08 * b1 + 0.05 * (n_or - 0.5)) * ISR  # yazının boyası mat
    b0_ = np.clip(BOY, 0, 1)
    g1 = g1 * (1 - b0_) + bp_ * (1 - 0.3 * KIR1) * b0_
    g1 = np.where(ic_h | arl | aral, 0.12, g1)
    g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
    F4_PARLAK, F4_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)

if ADIM == 'parlaklik':
    spec, PAINT2 = F4_PARLAK, F4_BOYA

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    # Takım kapakları açık pişer: kapalıyken gövdeyle bir olan yüzlerde ve yuvanın çevresinde gölge tutulmaz
    kp2 = np.zeros((TEX * TEX,), np.float32)
    kp2[ci2] = np.maximum(gov * np.clip((-0.14 - Y) / 0.08, 0, 1) * np.maximum(np.clip((1.05 - Z) / 0.12, 0, 1) * np.clip((Z + 1.0) / 0.12, 0, 1), np.clip((5.6 - Z) / 0.12, 0, 1) * np.clip((Z - 3.75) / 0.12, 0, 1)), kapak * 1.0)
    a_ = np.maximum(a_, 0.94 * kp2.reshape(TEX, TEX))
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
