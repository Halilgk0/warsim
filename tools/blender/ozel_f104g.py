# F-104G (Batı Almanya, 1961) ve F-104J (Japonya, 1963; JPN) Starfighter'ın kendi doku yerleşimi, bölge, dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM:
# uv, bolge, dikis, son, parlaklik, golge); değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yanda, dikey
# kuyrukta ve karın yüzgecinde y, sırtta ve karında x, kanatta ve yatay kuyrukta |x|. z burun, +x sol kanat. Ortak adımlar F-104A'nın
# tarifinden (ozel_f104.py); dikiş, kapak, yazı ve bayrak yerleri kullanıcının beş görselinden, modelin üstüne geri yansıtılıp metreyle ölçüldü.
# Boya: yıpranmış çıplak metal (ılık açık gri), kanadın üstü beyaz, yatay kuyruk açık mavimsi gri, radom krem, burnun üstünden kokpitin
# eşiğine koyu şerit, arkada ince kırmızı kuşak, kuyrukta bayrak. Bakım uyarıları Almanca ve İngilizce; birlik, numara, pilot adı yok.
F4_CY = [(9.262, -0.085), (9, -0.0775), (8.5, -0.0595), (8, -0.0395), (7.5, -0.018), (7, 0.0015), (6.5, 0.02), (6, 0.04), (5.5, 0.06), (5, 0.09), (4.5, 0.11), (4, 0.125),
         (3.5, 0.14), (3, 0.15), (-1, 0.15), (-1.5, 0.155), (-2, 0.165), (-2.5, 0.18), (-3, 0.195), (-3.5, 0.22), (-4, 0.25), (-4.5, 0.286), (-5, 0.321), (-5.5, 0.356), (-6, 0.398), (-6.9, 0.43)]


JPN = KIND == 'f104j'  # F-104J: aynı gövde, aynı yıpranmış metal; işaret, yazı ve uyarılar Japonya'nınki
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

    # Karşı tedbir kutusunun altındaki gövde kabuğunun (0; 0,43) eksenine göre yarıçapı: satır z, sütun açı (−60, −45, −30, −20, −10, 0 derece)
    F4_KR = np.array([[0.696, 0.687, 0.672, 0.659, 0.644, 0.626], [0.683, 0.675, 0.662, 0.651, 0.637, 0.621], [0.670, 0.664, 0.651, 0.642, 0.629, 0.615], [0.650, 0.645, 0.636, 0.629, 0.619, 0.606],
                      [0.629, 0.626, 0.619, 0.615, 0.607, 0.597], [0.606, 0.606, 0.603, 0.600, 0.595, 0.587], [0.590, 0.592, 0.591, 0.590, 0.586, 0.580]], np.float32)

    def f4_kutu_mu(A, Y, Z):
        # Gövdeden 8 mm'den çok taşan yer kutunundur
        a_ = np.clip(np.degrees(np.arctan2(Y - 0.43, np.maximum(A, 1e-6))), -60, 0)
        zi, ai = np.interp(-Z, [5.2, 5.3, 5.4, 5.55, 5.7, 5.85, 5.95], np.arange(7)), np.interp(a_, [-60, -45, -30, -20, -10, 0], np.arange(6))
        z0, a0 = np.minimum(zi.astype(np.int64), 5), np.minimum(ai.astype(np.int64), 4)
        fz, fa = zi - z0, ai - a0
        r_ = (F4_KR[z0, a0] * (1 - fa) + F4_KR[z0, a0 + 1] * fa) * (1 - fz) + (F4_KR[z0 + 1, a0] * (1 - fa) + F4_KR[z0 + 1, a0 + 1] * fa) * fz
        return (Z < -5.24) & (Z > -5.945) & (Y < 0.27) & (Y > -0.2) & (np.hypot(A, Y - 0.43) > r_ + 0.008)

    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri (P_: parça kimliği). Kanat, dikey kuyruk, sırt ve karın yüzgeci gövdenin dış yüzünden konumla ayrılır."""
        A = np.abs(X)
        hw, ht, hb = (np.interp(Z, HZ[:, 0], HZ[:, i_]) for i_ in (1, 2, 3))
        s1, s5 = P_ == 1, P_ == 5
        ky, kt = np.interp(A, WR[:, 0], WR[:, 1]), np.interp(A, WR[:, 0], WR[:, 4])
        m = dict(fren=s5 & (Z < -3.0), kapn=s5 & (Z > 3.7))
        m['kapa'] = s5 & (Z < -0.272) & (Z > -0.8) & (A > 0.68) & (A < 1.33) & (Y < ky - 0.06)  # ana takımın dışa açılan kapağı
        m['kapo'] = s5 & (A < 0.79) & (Y < -0.2) & (Z > -0.2725) & (Z < 1)  # öndeki uzun kapak
        m['kapak'] = m['kapn'] | m['kapa'] | m['kapo']
        m['slat'] = s5 & ~m['fren'] & ~m['kapak']
        m['kan'] = m['slat'] | (P_ == 2) | (P_ == 6) | s1 & (A > 0.795) & (np.abs(Y - ky) < 0.6 * kt + 0.014) & ((A > 1.09) | (np.abs(NX) < 0.6))
        m['yat'] = P_ == 3
        yt = ht - 0.5 * (A / np.maximum(hw, 0.1)) ** 2 * (ht - f4_cy(Z))
        m['dik'] = (P_ == 4) | s1 & (Z < -3.0) & ((Y > 1.095) | (A < 0.08) & (Y > yt + 0.012) & ((np.abs(NX) > 0.85) | (NZ_ > 0.45)))
        m['sirt'] = s1 & (A < 0.0725) & (Z > -3.09) & (Z < 4.375) & (Y > yt + 0.004) & ~m['dik']
        m['vent'] = s1 & (A < 0.04) & (Z < -1.55) & (Z > -4.06) & (Y < hb - 0.006)
        m['cam'] = s1 & (Z > 4.38) & (Z < 6.945) & (Y > f4_ara(Z, [(4.4, 0.675), (5.149, 0.607), (5.151, 0.52), (5.98, 0.437), (6.13, 0.462), (6.5, 0.426), (6.62, 0.41), (6.95, 0.345)]) + 0.003) & ((Z > 4.43) | (NZ_ > 0.3))
        m['kutu'] = s1 & f4_kutu_mu(A, Y, Z)  # karşı tedbir kutusu
        m['gov'] = s1 & ~m['kan'] & ~m['dik'] & ~m['sirt'] & ~m['vent'] & ~m['cam'] & ~m['kutu']
        m['ic'] = m['gov'] & (Z < -6.0) & (NX * X + NY * (Y - 0.43) < 0)  # arka halkanın iç yüzü ve dümenin altındaki uzantının altı
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), T sırt, B karın, S sırt çıkıntısı, DL/DR dikey kuyruk, VL/VR karın yüzgeci,
        WU/WL kanat, SU/SL yatay kuyruk, F hava freni, N burun takımı kapağı, O ve C ana takımın iki kapağı, KL/KR karşı tedbir kutusu."""
        A = np.abs(X)
        cev = np.arctan2(Y - f4_cy(Z), A) * np.interp(Z, HZ[:, 0], np.maximum((HZ[:, 1] + (HZ[:, 2] - HZ[:, 3]) / 2) / 2, 0.12))
        dis = m['gov'] & ~m['ic']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.22), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.5), Z, Y, NX)
            out['V' + ad] = Yuz(m['vent'] & t & (np.abs(NX) > 0.5), Z, Y, NX)
            out['K' + ad] = Yuz(m['kutu'] & t & (np.abs(NX) > 0.6), Z, Y, NX)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['S'] = Yuz(m['sirt'], Z, X, None)
        out['F'], out['N'] = Yuz(m['fren'] & (np.abs(NX) > 0.3), Z, Y, NX), Yuz(m['kapn'] & (np.abs(NX) > 0.5), Z, Y, NX)
        out['O'], out['C'] = Yuz(m['kapo'], Z, Y, None), Yuz(m['kapa'], Z, Y, NX)
        out['WU'], out['WL'] = Yuz(m['kan'] & (NY > 0.05), Z, A, NY), Yuz(m['kan'] & (NY < -0.05), Z, A, NY)
        out['SU'], out['SL'] = Yuz(m['yat'] & (NY > 0.05), Z, A, NY), Yuz(m['yat'] & (NY < -0.05), Z, A, NY)
        return out

    def yuz_(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'D': ('DL', 'DR'), 'V': ('VL', 'VR'), 'K': ('KL', 'KR'), 'W': ('WU', 'WL'), 'SK': ('SU', 'SL')}.get(ad, (ad,))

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
    c_('G', [(7.262, 0.55), (7.24, -0.1), (7.2, -0.55)], gen=1.5, k=1.1)
    c_('G', [(7.207, 0.55), (7.187, -0.1), (7.147, -0.55)], k=0, vida=0.055, vr=0.0055, kir=0.8)
    c_('G', [(6.895, 0.55), (6.86, 0.0), (6.84, -0.55)], k=0.85, vida=0.05, voff=(-0.019, 0.019), kir=0.8)
    F4_KARA = [(8.0, 0.152), (7.5, 0.225), (7.28, 0.25), (6.9, 0.30), (6.6, 0.325), (6.2, 0.365), (6.0, 0.395), (5.5, 0.43), (5.08, 0.458)]  # koyu boyanın alt kenarı
    c_('Y', F4_KARA[3:], k=0.6, vida=0.05, voff=(-0.017,), kir=0.6)
    F4_SAY = [(6.262, 0.342), (6.25, 0.355), (6.185, 0.355), (6.172, 0.342), (6.172, 0.275), (6.2, 0.225), (6.236, 0.225), (6.262, 0.275)]  # kolun kapağı (solda)
    kap('YL', ('c', F4_SAY), 0.0, k=0.9)
    for ad_, a_ in (('YL', 0.0), ('YR', 0.005)):
        kap(ad_, ('k', 6.785 + a_, 6.845 + a_, -0.325, -0.245, 0.012), 0.02, k=0.8)
    kap('YL', ('k', 6.99, 7.09, -0.415, -0.355, 0.008), 0.0, k=0.8)
    kap('YR', ('k', 6.94, 7.08, -0.415, -0.345, 0.008), 0.0, k=0.8)
    kap('YR', ('d', 6.045, 0.285, 0.05), 0.02, k=0.8)
    # ---- Kokpitin yanı
    c_('YL', [(6.85, -0.045), (5.08, -0.058)], k=0.7, per=0.04, offs=(-0.015,), kir=0.7)
    c_('YR', [(6.85, -0.03), (5.08, -0.03)], k=0.7, per=0.04, offs=(-0.015,), kir=0.7)
    for ad_, za_, zb_ in (('YR', 6.8, 3.6), ('YL', 6.8, 6.16), ('YL', 5.16, 3.96)):
        ym_ = lambda q_: f4_ara(q_, [(6.8, -0.315), (5.9, -0.36), (4.9, -0.41), (3.5, -0.46)])
        c_(ad_, [(za_, ym_(za_)), (zb_, ym_(zb_))], k=0.7, per=0.04, offs=(0.016,), kir=0.7)
    c_('G', [(5.075, 0.47), (5.075, -0.55)], k=1.0, vida=0.045, voff=(-0.02, 0.02), kir=1.0)
    c_('G', [(5.14, 0.55), (5.14, 0.46)], k=0.7)
    # Topun ve elektronik bölmenin büyük kapağı: kenarı iri perçinli
    kap('YL', ('c', [(5.055, -0.075), (4.81, 0.025), (3.965, 0.03), (3.965, -0.435), (5.055, -0.435)]), -0.03, vida=0.045, k=0.8)
    kap('YR', ('c', [(5.055, -0.075), (4.79, 0.032), (3.57, 0.03), (3.57, -0.49), (5.055, -0.45)]), -0.03, vida=0.045, k=0.8)
    c_('G', [(3.955, 0.03), (3.955, -0.55)], k=0.6, per=0.04, offs=(-0.016,), kir=0.8)
    c_('G', [(3.56, 0.585), (3.56, 0.03)], k=0.45, per=0.04, offs=(0.0,), kir=0.8)
    c_('G', [(3.73, 0.89), (3.73, 0.59)], k=0.8, vida=0.05, voff=(-0.018, 0.018), kir=0.8)
    c_('G', [(4.33, 0.885), (4.33, 0.56)], k=0.8, vida=0.05, voff=(0.018,), kir=0.8)
    c_('Y', [(5.05, -0.5), (3.1, -0.505)], k=0.45, per=0.026, offs=(0.0,), kir=1.0)  # sık koyu perçin dizisi
    c_('Y', [(5.06, 0.39), (4.1, 0.40), (3.4, 0.43), (3.16, 0.55)], k=0, per=0.036, offs=(0.0,), kir=0.95)
    c_('Y', [(5.0, 0.53), (3.55, 0.54), (3.2, 0.555)], k=0, per=0.036, offs=(0.0,), kir=0.95)
    c_('Y', [(4.3, 0.56), (4.05, 0.57), (4.03, 0.59), (3.07, 0.605)], k=0.8, per=0.036, offs=(0.015,), kir=0.8)
    c_('YL', [(3.95, 0.045), (3.07, 0.025), (3.07, -0.22)], k=0.6, per=0.038, offs=(-0.015,), kir=0.8)
    # Kapaklar: solda yuvarlak mandallı kapak, açık levha, halkalı kapak; sağda kapsüller, vidalı levhalar; iki yanda alt yarık
    kap('Y', ('d', 5.19, 0.40, 0.026), 0.06, k=0.9)
    kap('YL', ('k', 3.205, 3.36, 0.145, 0.37, 0.045), 0.05, k=1.0)
    kap('YL', ('k', 3.05, 3.13, 0.155, 0.28, 0.01), 0.07, vida=0.05, k=0.6)
    kap('YL', ('d', 2.87, 0.48, 0.115), 0.03, k=0.8)
    kap('YL', ('d', 2.87, 0.48, 0.062), 0.03, k=0.6)
    kap('Y', ('k', 2.675, 2.925, -0.54, -0.465, 0.012), 0.02, vida=0.05, k=0.7)
    kap('YR', ('k', 3.07, 3.19, 0.19, 0.295, 0.02), 0.05, k=0.8)
    kap('YR', ('k', 3.21, 3.395, -0.105, 0.015, 0.012), 0.04, vida=0.05, k=1.0)
    kap('YR', ('k', 4.905, 5.03, -0.395, -0.29, 0.008), 0.03, vida=0.05, k=0.7)
    kap('YR', ('k', 3.80, 4.09, 0.50, 0.555, 0.008), 0.05, k=0.6)
    for z_ in (3.265, 3.585):
        kap('YR', ('k', z_ - 0.05, z_ + 0.05, 0.63, 0.73, 0.035), 0.06, k=0.8)
    # Öndeki ara çerçeveler
    sira_('G', [z_ for z_ in np.arange(6.70, 3.2, -0.236) if min(abs(z_ - q_) for q_ in (5.075, 3.955, 3.73, 3.56)) > 0.05], 0.60, -0.56, 0.038, kir=0.75, cek=0.5)
    sira_('G', [z_ for z_ in np.arange(6.58, 5.2, -0.236)], 0.39, -0.03, 0.038, kir=0.45, cek=0.35)
    sira_('G', (4.95, 4.72, 4.24, 4.12, 3.84, 3.46, 3.34, 3.2), 0.9, 0.05, 0.038, kir=0.5, cek=0.4)
    # ---- Orta bölüm: hava ağzının önündeki ana birleşim, kaportalar, kanadın üstü
    c_('G', [(3.075, 1.0), (3.075, -0.65)], k=1.0, vida=0.055, voff=(-0.021, 0.021), kir=0.95)
    c_('G', [(2.5, 1.0), (2.5, 0.62)], k=0.5, per=0.038, offs=(-0.015, 0.015))
    c_('G', [(2.5, -0.34), (2.5, -0.65)], k=0.5, per=0.038, offs=(-0.015, 0.015))
    c_('G', [(0.995, 1.0), (0.995, -0.65)], k=1.0, vida=0.055, voff=(0.02,), kir=0.95)
    c_('G', [(0.895, 0.60), (0.895, -0.65)], k=0.7, vida=0.055, voff=(-0.02,), kir=0.85)
    c_('Y', [(3.08, 0.68), (-0.4, 0.68), (-1.8, 0.715), (-3.05, 0.74)], k=0.55, per=0.036, offs=(-0.015, 0.015), kir=0.95)
    c_('Y', [(0.87, 0.49), (0.6, 0.475), (-0.4, 0.40), (-1.0, 0.32), (-1.5, 0.285), (-2.6, 0.17)], k=0.3, per=0.042, offs=(0.0,), kir=1.0)  # kanadın üstünde iri perçin dizisi
    for sk_, t_ in ((('k', -0.385, -0.09, 0.42, 0.66, 0.05), 0.02), (('k', -0.80, -0.505, 0.41, 0.66, 0.05), -0.02), (('k', -1.20, -0.905, 0.36, 0.60, 0.05), 0.02)):
        kap('Y', sk_, t_, vida=0.055, k=0.85)
    kap('YR', ('k', 0.05, 0.155, 0.53, 0.62, 0.02), 0.04, vida=0.045, k=0.8)
    kap('Y', ('d', -1.43, 0.56, 0.088), 0.08, k=1.0)
    for z_, a_, b_ in ((0.01, 0.44, 0.14), (-0.385, 0.40, 0.18), (-1.60, 0.27, 0.16), (-2.05, 0.22, 0.14)):
        c_('G', [(z_, a_), (z_, b_)], k=0.35, per=0.038, offs=(-0.014, 0.014), kir=0.9)
    # Kaporta: dudak şeridi, kahverengi dikiş, tapalar, çift çerçeveli kapak, dik ince levha, seyir lambası
    c_('Y', [(2.315, 0.62), (2.255, 0.13), (2.25, -0.36)], k=0.7, vida=0.05, voff=(-0.02,), kir=0.7)
    c_('Y', [(2.24, 0.15), (1.42, 0.15)], k=0.6, per=0.036, offs=(-0.014,), kir=1.0)
    for z_, y_, r_ in ((1.705, 0.37, 0.027), (1.705, -0.135, 0.022), (1.92, -0.435, 0.038)):
        kap('Y', ('d', z_, y_, r_), 0.03, k=0.8)
    kap('Y', ('c', [(1.415, -0.06), (1.415, 0.355), (1.03, 0.46), (1.02, -0.06)]), 0.02, vida=0.05, k=0.8)
    kap('Y', ('c', [(1.375, -0.02), (1.375, 0.325), (1.07, 0.40), (1.065, -0.02)]), 0.03, k=0.7)
    kap('Y', ('k', 0.91, 0.982, -0.13, 0.20, 0.006), -0.03, vida=0.04, k=0.9)
    kap('Y', ('d', 0.785, 0.165, 0.066), 0.0, k=0.8)
    # Sol arkada hava çıkışı ızgarası, sağda yazılı levha; kanat dibinin levhası; sarı çerçeveli levhalar
    kap('YL', ('k', -2.87, -2.40, 0.595, 0.70, 0.012), -0.02, k=0.9)
    kap('YR', ('k', -2.58, -2.28, 0.555, 0.68, 0.008), 0.06, k=0.6)
    c_('Y', [(-2.25, 0.32), (-2.65, 0.25), (-3.05, 0.19), (-3.05, 0.05), (-2.9, 0.02), (-2.62, 0.02)], k=0.7)
    c_('YL', [(-2.285, 0.58), (-2.25, 0.32)], k=0.5)
    c_('Y', [(-3.24, 0.39), (-3.2, -0.12)], k=0.55)
    kap('YL', ('k', -2.92, -2.64, -0.385, -0.25, 0.006), -0.04, vida=0.05, k=0.7)
    kap('YR', ('k', -3.02, -2.75, -0.385, -0.25, 0.006), -0.04, vida=0.05, k=0.7)
    kap('Y', ('k', -3.70, -3.42, -0.285, -0.145, 0.006), 0.06, vida=0.05, k=0.7)
    c_('G', [(-2.26, 0.95), (-2.26, 0.6)], k=0.7, vida=0.05, voff=(-0.018, 0.018), kir=0.8)
    # İnce ara çerçeveler
    sira_('G', [z_ for z_ in np.arange(1.98, 1.45, -0.148)], 0.62, -0.34, 0.036, kir=0.55, cek=0.42)
    sira_('G', [z_ for z_ in np.arange(0.76, -3.0, -0.148) if abs(z_ + 2.26) > 0.045], 1.0, 0.24, 0.036, kir=0.6, cek=0.6)
    sira_('G', [z_ for z_ in np.arange(0.76, -3.0, -0.148)], 0.08, -0.62, 0.036, kir=0.55, cek=0.57)
    sira_('G', [z_ for z_ in np.arange(2.95, 1.05, -0.148) if abs(z_ - 2.5) > 0.04], 1.0, 0.62, 0.036, kir=0.6, cek=0.45)
    sira_('G', [z_ for z_ in np.arange(2.95, 1.05, -0.148) if abs(z_ - 2.5) > 0.04], -0.36, -0.62, 0.036, kir=0.5, cek=0.4)
    # Sırt: iki yanda boyuna dikiş, enine bantlar, dolum kapakları
    for x_ in (-0.345, 0.36):
        c_('T', [(3.07, x_), (-3.05, x_ * 0.95)], k=0.8, per=0.036, offs=(-0.015, 0.015), kir=1.0)
    for x_ in (-0.215, 0.215):
        c_('T', [(3.0, x_), (-3.0, x_)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    for z_ in (0.5, 0.05, -0.42, -0.8, -1.4):
        c_('G', [(z_, 1.0), (z_, 0.71)], k=0.55, per=0.036, offs=(-0.015, 0.015), kir=0.8)
    for z_, x_, r_ in ((2.98, 0.17, 0.102), (0.76, 0.18, 0.102), (2.68, 0.18, 0.066), (2.68, -0.18, 0.066), (-0.62, -0.2, 0.05), (-1.85, 0.2, 0.05)):
        kap('T', ('d', z_, x_, r_), 0.03, k=0.8)
    for z0_, z1_, x0_, x1_, r_ in ((-1.51, -1.39, 0.125, 0.245, 0.055), (-2.94, -2.63, 0.10, 0.20, 0.012), (1.55, 1.9, -0.29, -0.10, 0.03), (0.12, 0.44, -0.3, -0.11, 0.03), (-2.02, -1.7, -0.28, -0.1, 0.03)):
        kap('T', ('k', z0_, z1_, x0_, x1_, r_), 0.02, vida=0.055, k=0.7)
    kap('T', ('k', -2.60, -2.26, -0.60, -0.46, 0.012), 0.04, vida=0.05, k=0.7)
    # Ana takım kapaklarının çevresi ve karın
    c_('Y', [(0.872, -0.236), (-0.38, -0.198)], k=0.8, vida=0.06, voff=(0.02,), kir=0.7)
    for z_ in (0.872, -0.80):
        c_('G', [(z_, -0.235 if z_ > 0 else -0.33), (z_, -0.62)], k=0.8)
    kap('Y', ('k', -1.21, -0.90, -0.558, -0.33, 0.02), 0.02, vida=0.05, k=0.8)
    kap('Y', ('k', -1.62, -1.30, -0.54, -0.36, 0.02), -0.01, vida=0.05, k=0.7)
    c_('B', [(3.4, 0.0), (0.88, 0.0)], k=0.6, per=0.04, offs=(-0.016, 0.016), kir=0.7)
    for x_ in (-0.3, 0.3):
        c_('B', [(3.4, x_), (0.88, x_ * 1.03)], k=0.6, per=0.038, offs=(-0.015, 0.015), kir=0.7)
        c_('B', [(-0.82, x_ * 1.03), (-3.05, x_ * 0.9)], k=0.6, per=0.038, offs=(-0.015, 0.015), kir=0.7)
    for z0_, z1_, x0_, x1_ in ((2.5, 2.95, 0.06, 0.25), (2.5, 2.95, -0.25, -0.06), (1.5, 2.2, -0.24, 0.24), (1.02, 1.32, 0.05, 0.25), (-1.4, -1.0, -0.24, -0.06), (-1.4, -1.0, 0.06, 0.24), (6.0, 6.5, -0.17, 0.17), (6.55, 6.85, -0.13, 0.13), (5.45, 5.85, -0.18, 0.18)):
        kap('B', ('k', z0_, z1_, x0_, x1_, 0.025), 0.015, vida=0.055, k=0.7)
    # ---- Arka gövde: hava freninin çevresi, sık çember perçinleri, kapaklar
    c_('G', [(-3.09, 1.1), (-3.09, -0.6)], k=1.0, gen=1.1, vida=0.05, voff=(0.019,), kir=0.9)
    c_('Y', [(-3.09, 0.493), (-3.925, 0.493)], k=0.8, per=0.04, offs=(0.016,), kir=0.7)
    c_('Y', [(-3.09, -0.113), (-3.925, -0.113)], k=0.8, per=0.04, offs=(-0.016,), kir=0.7)
    c_('G', [(-3.93, 1.1), (-3.93, -0.5)], k=1.1, gen=1.3, vida=0.045, voff=(-0.02,), kir=0.95)
    for z_ in (-5.06, -5.44, -5.73):
        c_('G', [(z_, 1.1), (z_, -0.45)], k=0.7, per=0.036, offs=(-0.016, 0.016), kir=0.9)
    c_('G', [(-6.08, 1.1), (-6.08, -0.3)], k=0.8, vida=0.045, voff=(0.02,), kir=0.85)
    sira_('G', [z_ for z_ in np.arange(-4.08, -6.0, -0.148) if min(abs(z_ - q_) for q_ in (-5.06, -5.44, -5.73)) > 0.045], 1.1, -0.5, 0.034, kir=0.8, cek=1.1)
    c_('Y', [(-3.93, 0.02), (-6.08, 0.13)], k=0.4, per=0.036, offs=(0.015,), kir=0.7)
    c_('Y', [(-3.93, 0.50), (-5.06, 0.52), (-6.08, 0.56)], k=0.35, per=0.036, offs=(0.0,), kir=0.7)
    kap('YL', ('k', -4.17, -4.0, 0.49, 0.635, 0.05), 0.07, vida=0.045, k=1.0)
    kap('Y', ('d', -4.37, 0.68, 0.06), 0.06, vida=0.055, k=1.0)
    kap('Y', ('d', -4.35, -0.147, 0.056), 0.06, k=1.0)
    for x0_, x1_ in ((0.12, 0.33), (-0.33, -0.12)):
        kap('T', ('k', -3.85, -3.2, x0_, x1_, 0.012), -0.05, vida=0.05, k=0.7)
        kap('T', ('k', -4.79, -4.43, x0_ * 1.0, x1_ * 1.0, 0.012), 0.05, vida=0.05, k=0.6)
    c_('B', [(-3.1, 0.0), (-6.05, 0.0)], k=0.5, per=0.036, offs=(-0.015, 0.015), kir=0.7)
    # Karşı tedbir kutusu: ön ve arka parçanın birleşimi, çevre perçinleri
    c_('K', [(-5.74, 0.25), (-5.74, -0.2)], k=1.0, vida=0.045, voff=(0.016,), kir=0.9)
    c_('K', [(-5.33, 0.055), (-5.9, 0.12)], k=0, vida=0.05, vr=0.005, kir=0.9)
    c_('K', [(-5.36, -0.03), (-5.68, -0.095), (-5.9, -0.065)], k=0, vida=0.05, vr=0.005, kir=0.9)
    # ---- Sırt çıkıntısı: kapak kapak
    for z_ in (3.85, 3.3, 2.75, 2.2, 1.65, 1.10, 0.36, -0.40, -1.10, -1.38, -1.95, -2.5):
        c_('S', [(z_, -0.09), (z_, 0.09)], k=0.8)
    for x_ in (-0.05, 0.05):
        c_('S', [(4.3, x_), (-3.05, x_)], k=0, vida=0.07, kir=0.8)
    # ---- Dikey kuyruk: ön kiriş boyunca iri vidalar, hücum kenarı şeridi, orta levha, uç birleşimi, kapaklar
    F4_KIR = [(1.0, -4.73), (1.65, -5.15), (2.05, -5.40), (2.33, -5.57)]  # ön kiriş (y, z)
    F4_ARK = [(1.06, -5.84), (1.75, -6.0), (2.33, -6.17)]  # orta levhanın arkası (y, z)
    c_('D', [(z_, y_) for y_, z_ in F4_KIR], k=0.8, vida=0.055, voff=(-0.022,), kir=1.0)
    c_('D', [(-4.05, 1.07), (-4.83, 1.87)], k=0.6, per=0.04, offs=(0.016,), kir=0.8)
    c_('D', [(-4.11, 1.30), (-4.18, 1.20)], k=0.6)
    c_('D', [(-4.75, 1.925), (-5.15, 1.65)], k=0.7, per=0.04, offs=(0.016,), kir=0.8)
    c_('D', [(z_, y_) for y_, z_ in F4_ARK], k=0.8, per=0.04, offs=(-0.016,), kir=0.9)
    c_('D', [(-5.13, 2.37), (-6.87, 2.37)], k=0.8, per=0.04, offs=(0.016,), kir=0.8)
    c_('D', [(-5.17, 2.335), (-6.2, 2.335)], k=0.5, vida=0.05, voff=(0.016,), kir=1.0)
    c_('D', [(-6.05, 2.5), (-6.12, 2.66)], k=0.7)
    c_('D', [(-3.1, 0.965), (-5.0, 1.0), (-5.84, 1.06), (-6.7, 1.1)], k=0.6, per=0.04, offs=(0.016,), kir=0.8)
    c_('DR', [(-6.48, 1.56), (-5.96, 1.51)], k=0.6)
    c_('D', [(-5.94, 1.305), (-6.4, 1.385)], k=0, vida=0.05, vr=0.0065, kir=1.2)
    kap('D', ('k', -4.0, -3.885, 0.92, 1.135, 0.05), 0.03, vida=0.05, k=0.8)
    kap('DL', ('k', -5.605, -5.435, 1.47, 1.60, 0.006), 0.06, vida=0.055, k=0.8)
    kap('D', ('k', -6.60, -6.38, 1.74, 1.91, 0.022), 0.08, vida=0.06, k=1.0)
    kap('D', ('k', -6.655, -6.475, 1.19, 1.355, 0.022), 0.08, vida=0.06, k=1.0)
    kap('DL', ('k', -6.4, -6.2, 1.385, 1.51, 0.06), 0.06, vida=0.042, k=0.8)
    kap('D', ('k', -6.65, -6.46, 1.03, 1.08, 0.004), 0.05, k=0.5)
    for z_, y_ in ((-4.83, 1.74), (-4.69, 1.23), (-4.48, 1.12)):
        kap('DL', ('d', z_, y_, 0.055), 0.10, k=1.0)
    men_ = lambda y_: -6.619 - (2.288 - y_) * 0.0956  # dümenin menteşesi
    for y_ in np.arange(1.13, 2.3, 0.112):
        c_('D', [(f4_ara(y_, F4_KIR), y_), (men_(y_), y_)], k=0, per=0.038, offs=(0.0,), kir=0.5, cek=0.8)
    for y_ in np.arange(1.2, 2.3, 0.16):
        c_('D', [(f4_ara(y_, F4_FHK) - 0.03, y_), (f4_ara(y_, F4_KIR) + 0.04, y_)], k=0, per=0.042, offs=(0.0,), kir=0.4, cek=0.6)
        c_('D', [(men_(y_) - 0.03, y_), (-6.86 - (2.293 - y_) * 0.325, y_)], k=0, per=0.04, offs=(0.0,), kir=0.5, cek=0.9)
    # ---- Karın yüzgeci: ön üçgen ayrı levha, kulplu kapak
    c_('V', [(-1.62, -0.63), (-2.8, -0.60), (-4.0, -0.47)], k=0.7, vida=0.05, voff=(-0.018,))
    c_('V', [(-1.64, -0.69), (-1.98, -0.92)], k=0.7, per=0.04, offs=(0.016,))
    c_('V', [(-3.17, -0.52), (-2.93, -0.65), (-2.93, -0.75)], k=0.7, per=0.04, offs=(0.016,))
    kap('V', ('c', [(-2.42, -0.70), (-2.45, -0.765), (-2.735, -0.71), (-2.75, -0.675), (-2.72, -0.655), (-2.45, -0.68)]), 0.05, k=0.9)
    for z_ in (-2.25, -3.25, -3.7):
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
    # ---- Yatay kuyruk: uçuş yönünde kaburgalar, arkada kiriş, göbekten uzanan kama levha, hücum ve firar şeridi
    for a_ in (0.25, 0.44, 0.62, 0.83, 1.02, 1.23, 1.43, 1.62):
        c_('SK', [(f4_tz(a_, 0.03), a_), (f4_tz(a_, 0.97), a_)], k=0.28, per=0.04, offs=(-0.012, 0.012), kir=0.55, cek=0.8)
    c_('SK', [(-6.28, 0.82), (-6.35, 1.4), (-6.38, 1.8)], k=0.6, per=0.04, offs=(-0.015, 0.015), kir=0.6)
    c_('SK', [(-6.11, 0.0), (-6.26, 0.82), (-6.31, 0.82), (-6.30, 0.0)], k=0.7, per=0.04, offs=(0.012,), kir=0.7)
    for t_ in (0.12, 0.90):
        c_('SK', [(f4_tz(0.1, t_), 0.1), (f4_tz(1.74, t_), 1.74)], k=0.25, per=0.042, offs=(0.0,), kir=0.4, cek=0.5)
    # ---- Hava freni ve takım kapakları: düz levha, kenarı ve kaburgaları perçinli
    for y_ in (-0.08, 0.03, 0.18, 0.33, 0.455):
        c_('F', [(-3.13, y_), (-3.885, y_)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.8)
    for z_ in (-3.125, -3.885):
        c_('F', [(z_, 0.465), (z_, -0.09)], k=0, per=0.04, offs=(0.0,), kir=0.7, cek=0.6)
    for y_ in (-0.525, -0.755):
        c_('N', [(3.84, y_), (5.1, y_)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
    for z_ in (3.84, 4.2, 4.56, 4.92):
        c_('N', [(z_, -0.51), (z_, -0.78)], k=0, per=0.045, offs=(0.0,), kir=0.7, cek=0.7)
    kap('N', ('k', 3.89, 4.21, -0.73, -0.635, 0.006), 0.03, k=0.4)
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
        # Haç: kolların yarı genişliği uca doğru açılır (skin.ts'teki ölçü); dönen: siyahı, beyaz kenarıyla bütünü
        q1 = np.abs((X - px) * tx + (Y - py) * ty_ + (Z - pz) * tz) / r
        q2 = np.abs((X - px) * bx + (Y - py) * by + (Z - pz) * bz) / r
        w1, w2 = 0.175 + 0.2 * q1 * q1, 0.175 + 0.2 * q2 * q2
        return (q1 < 1) & (q2 < w1) | (q2 < 1) & (q1 < w2), (q1 < 1) & (q2 < w1 + 0.18) | (q2 < 1) & (q1 < w2 + 0.18)

    kutu = M['kutu']
    MAVI, ARMA = np.zeros(len(X), bool), np.zeros(len(X), bool)
    for s_ in (1, -1):
        for m_, q_ in ((dis & (YAN == s_) & (np.abs(NX) > 0.3), (0.61 * s_, -0.012, 4.3, 0.345, 0, 0, -s_, 0, 1, 0)),
                       (kan & (YAN == s_), (2.447 * s_, -0.1, -1.19, 0.452, -1, 0, 0, 0, 0, 1))):
            a_, b_ = arma_(*q_)
            MAVI |= m_ & a_
            ARMA |= m_ & b_

    # ---- Çıplak metal: levha başına alaşım tonu (sınırlar gerçek dikişlerde), çerçeve aralığınca belli belirsiz kolon farkı
    sn1 = f4_ara(Z, [(-6.08, 0.13), (-3.931, 0.02), (-3.93, -0.113), (-3.09, -0.113), (-3.089, 0.02), (-2.6, 0.17), (-1.5, 0.285), (-1.0, 0.32), (-0.4, 0.40), (0.6, 0.475), (0.894, 0.49), (0.895, 0.15), (2.3, 0.15), (3.07, 0.025), (4.81, 0.025), (5.055, -0.075), (5.08, -0.058), (6.85, -0.045)])
    sn2 = f4_ara(Z, [(-6.08, 0.56), (-5.06, 0.52), (-3.931, 0.50), (-3.93, 0.493), (-3.09, 0.493), (-3.089, 0.74), (-1.8, 0.715), (-0.4, 0.68), (3.07, 0.68), (3.075, 0.605), (4.03, 0.59), (4.3, 0.56), (5.08, 0.53), (5.14, 0.46), (6.0, 0.395), (6.9, 0.30)])
    iz_ = np.searchsorted([-6.08, -5.73, -5.44, -5.06, -3.93, -3.09, -2.26, -0.8, 0.895, 0.995, 2.3, 3.075, 3.73, 4.33, 5.075, 6.0, 6.87], Z)
    karin, tepe_ = NY < -0.78, (NY > 0.55) & (A < 0.35) & (Z < 3.075)
    iy_ = (Y > sn1).astype(np.int64) + (Y > sn2) + 3 * karin + 5 * tepe_
    yn_ = np.where(karin, 0, YAN).astype(np.int64)
    h_, hr_ = hash3(iz_ + 11, iy_ + 3, yn_ + 5).astype(np.float32), hash3(iz_ + 211, iy_ + 13, yn_ + 25).astype(np.float32)
    ara_ = np.where(Z > 3.075, 0.236, 0.148)
    hk_ = hash3(np.floor(Z / ara_).astype(np.int64) + 90, iy_ + 7, yn_ + 3).astype(np.float32)
    K = renk_(Z, [(9.3, 0xC6C1B5), (5.0, 0xC6C1B5), (3.07, 0xC3BEB1), (0.9, 0xC0BAAD), (-3.08, 0xBCB6A9), (-3.92, 0xB8B1A3), (-3.94, 0xB5ADA0), (-5.0, 0xB2A99B), (-5.73, 0xAAA193), (-6.08, 0x9D9384), (-6.3, 0x90877A), (-7.3, 0x9C9484)])
    ust_k = np.clip((Y - 0.493) / 0.006, 0, 1)
    kusak = np.clip((Z + 3.93) / 0.01, 0, 1) * np.clip((-3.09 - Z) / 0.01, 0, 1) * ust_k * dis  # frenin üstündeki cilalı, mavimsi levhalar
    ark = np.clip((-3.93 - Z) / 0.012, 0, 1) * dis
    # Gövdeyi saran dikey izlerin gücü: önde yarı (sık ve koyu bant oluklu sac gibi duruyor), motorun çevresinde tam
    onb = f4_ara(Z, [(-6.0, 0.40), (-3.93, 0.46), (-3.09, 0.62), (0.9, 0.55)]).astype(np.float32)
    K = K * (1 + 0.18 * (h_ - 0.5) + 0.17 * b1 + 0.12 * b2 + onb * (0.06 * (hk_ - 0.5) + 0.08 * cz + 0.28 * kol))[:, None]
    K = K * (1 + (0.05 * (hr_ - 0.45) + 0.05 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
    ku_ = fbm(Z * 5.2 + 1, np.arctan2(Y - 0.2, A) * 0.8, YAN * 3 + 2, 3).astype(np.float32) - 0.5
    K = K * (1 - (0.75 * kusak)[:, None]) + (0.75 * kusak)[:, None] * lin(0xA7AAAE) * (1 + 0.30 * ku_)[:, None]
    # Dikey izler sütun sütun kahverengiye çalar: yağmur ve elle silme (görsellerde bütün gövdede, en çok kaportada ve kanadın üstünde)
    iz1 = np.clip((fbm(Z * 11.5 + 9 * YAN, Y * 0.7 + 2, Z * 0 + 14, 3).astype(np.float32) - 0.47) / 0.17, 0, 1) * np.clip(1.3 - np.abs(NY) * 1.2, 0, 1)
    iz1 = iz1 * np.clip((g_((0.9, 1.4, 0.8), 71) - 0.36) / 0.24, 0, 1) * dis
    boya(0.20 * onb * iz1, lin(0x8C7E69)[None])

    # ---- Motorun çevresi: çelik ve titanyum levhalar cilalı; çemberler arasında açık ve kahverengi kolonlar, yer yer ısı isi
    ince = fbm(Z * 26, np.arctan2(Y - 0.4, A) * 1.3 + 3 * YAN, Z * 0 + 2, 3).astype(np.float32) - 0.5
    gen_ = fbm(Z * 6.8 + 5, np.arctan2(Y - 0.4, A) * 0.7 + 2 * YAN, Z * 0 + 9, 3).astype(np.float32) - 0.5
    K = K * (1 + ark * (0.12 * ince + 0.09 * gen_))[:, None]
    K = K * (1 - (ark * np.clip(-(0.6 * gen_ + 0.4 * ince) * 2.6, 0, 1))[:, None] * np.array([0.05, 0.10, 0.17], np.float32))
    # Frenin hemen ardında kahverengi ısı lekesi, kuyruğun dibinde koyu dikey isler (görsellerdeki yerleri)
    for z0_, y0_, rz_, ry_, c_1, gu_ in ((-4.12, 0.24, 0.16, 0.24, 0x5C4B3C, 0.52), (-4.16, 0.0, 0.18, 0.12, 0x55453A, 0.55), (-4.42, 0.06, 0.22, 0.14, 0x6E5C4A, 0.40), (-4.72, 0.03, 0.26, 0.10, 0x74624E, 0.34), (-5.05, 0.02, 0.22, 0.09, 0x7A6954, 0.30),
                                         (-5.30, 0.82, 0.20, 0.13, 0x4C4740, 0.46), (-5.62, 0.76, 0.17, 0.17, 0x4A453E, 0.50), (-5.95, 0.70, 0.13, 0.22, 0x453F38, 0.54), (-5.02, 0.86, 0.20, 0.08, 0x5A544B, 0.38), (-5.52, 0.36, 0.24, 0.10, 0x85765F, 0.26),
                                         (-5.98, 0.30, 0.12, 0.26, 0x655849, 0.36), (-5.6, -0.12, 0.35, 0.09, 0x5E5142, 0.36), (-4.9, -0.20, 0.40, 0.08, 0x5E5346, 0.38), (-3.55, -0.33, 0.35, 0.10, 0x5B5044, 0.36), (-4.62, 0.62, 0.30, 0.10, 0x8D8FA2, 0.18)):
        lk_ = (dis * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * gu_ * 1.45 * np.clip(0.55 + 2.2 * (g_((4, 3, 5), z0_ * 7) - 0.38), 0, 1.3)).astype(np.float32)
        boya(lk_ * np.clip(0.6 + 1.1 * (fbm(Z * 24 + 3, Y * 1.2, YAN * 2 + 3, 2).astype(np.float32) - 0.35), 0.2, 1.2), lin(c_1) * (1 + 0.3 * (n_in - 0.5))[:, None])
    # Arka halkanın kenarı ve içi: yanık; dümenin altındaki uzantının altı koyu
    boya(dis * np.clip((-6.10 - Z) / 0.12, 0, 1) * np.clip((0.93 - Y) / 0.03, 0, 1) * 0.40, lin(0x4E463D) * (1 + 0.5 * b2)[:, None])
    boya(ic_h * 0.92, lin(0x2C2824) * (1 + 0.5 * b2)[:, None])

    # ---- Takım kapakları, sırt çıkıntısı, karın yüzgeci (ön ve arka parçası koyu)
    K = np.where(kapn[:, None], lin(0xB2B3B1) * (1 + 0.16 * b1 + 0.13 * b2)[:, None], K)
    K = np.where(kapo[:, None], lin(0x9D998F) * (1 + 0.16 * b1 + 0.13 * b2 + 0.10 * kol)[:, None], K)
    K = np.where(kapa[:, None], lin(0x76828F) * (1 + 0.14 * b1 + 0.12 * b2)[:, None], K)
    K = np.where(sirt[:, None], lin(0xB7B4AB) * (1 + 0.18 * b1 + 0.14 * b2 + 0.14 * (hash3(np.searchsorted([-2.5, -1.95, -1.38, -1.1, -0.4, 0.36, 1.1, 1.65, 2.2, 2.75, 3.3, 3.85], Z) + 5, 0 * yn_, 0 * yn_ + 2).astype(np.float32) - 0.5))[:, None], K)
    BOY = np.where(kapn | kapa, 0.85, BOY).astype(np.float32)
    K = np.where(vent[:, None], lin(0xA7ABA5) * (1 + 0.14 * b1 + 0.12 * b2)[:, None], K)
    varka = orta(np.where(Y > -0.65, Z - f4_ara(Y, [(-0.65, -2.93), (-0.52, -3.17)]), Z + 2.93), 0.005)
    boya(vent * varka * 0.85, lin(0x625F56) * (1 + 0.3 * b2)[:, None])
    # Ön alt üçgen: (−1,64; −0,69) ile (−1,98; −0,92) arasındaki dikişin altı ve önü
    d_v = ((Z + 1.64) * (-0.92 + 0.69) - (Y + 0.69) * (-1.98 + 1.64)) / math.hypot(0.34, 0.23)
    boya(vent * orta(d_v, 0.005) * (Z > -2.02) * 0.80, lin(0x827F75) * (1 + 0.3 * b2)[:, None])

    # ---- Dikey kuyruk: önü açık gri, ortadaki levha bej, arkası ve dümen koyu ılık gri; levhaların kenarında kir
    kir1, ark1 = f4_ara(Y, F4_KIR), f4_ara(Y, F4_ARK)
    dum_ = PI2 == 4
    uc_ = dik & ~dum_ & (Y > 2.37)
    on_k = dik & ~dum_ & ~uc_ & (Z > kir1)
    ort_k = dik & ~dum_ & ~uc_ & ~on_k & (Z > ark1) & (Y > f4_ara(Z, [(-6.7, 1.1), (-5.84, 1.06), (-5.0, 1.0)]))
    ayak = dik & ~dum_ & (Y < f4_ara(Z, [(-7.3, 1.1), (-6.7, 1.1), (-5.84, 1.06), (-5.0, 1.0), (-3.1, 0.965)]))
    ser_ = on_k & (Z > f4_ara(Y, [(1.07, -4.05), (1.87, -4.83)]))
    d_h = hash3(on_k.astype(np.int64) + 2 * uc_ + 4 * dum_ + 8 * ort_k + 16 * ayak + 32 * ser_ + 61, (Y > 1.65).astype(np.int64) * on_k, yn_ + 3).astype(np.float32)
    fm = np.where(on_k[:, None], lin(0xB7B3A6), lin(0xA19D90))
    fm = np.where(ort_k[:, None], lin(0xBBB19B), fm)
    fm = np.where(uc_[:, None], lin(0xC6C1B3), fm)
    fm = np.where(dum_[:, None], lin(0x98927F), fm)
    fm = np.where(ayak[:, None], lin(0xB3AD9E), fm)
    dk1 = fbm(Z * 1.3 + 2, Y * 15 + 4 * YAN, Z * 0 + 6, 3).astype(np.float32) - 0.5  # yatay kaburga izleri
    dk2 = fbm((Z + 0.62 * Y) * 6, Y * 0.9, YAN * 3 + 7, 3).astype(np.float32) - 0.5
    fm = fm * (1 + 0.10 * (d_h - 0.5) + 0.15 * b1 + 0.12 * b2 + (0.16 + 0.14 * dum_) * dk1 + 0.14 * dk2)[:, None] * (1 + (0.12 * b2 + 0.05 * dk1)[:, None] * np.array([1, 0.1, -1.1], np.float32))
    K = np.where(dik[:, None], fm, K)
    # Bulut bulut kir: elle tutulan, yağın süründüğü yerler (görsellerde ön levhanın altı, orta levha ve dümen)
    kd_ = np.clip((0.55 * g_((3.4, 2.6, 2.6), 117) + 0.45 * n_or - 0.44) / 0.16, 0, 1)
    boya(dik * kd_ * np.where(on_k, 0.22 * np.clip((1.75 - Y) / 0.5, 0.25, 1), np.where(dum_, 0.30, np.where(ort_k, 0.26, 0.18))), lin(0x6F6655)[None])
    for y_, gu_ in ((1.25, 0.8), (1.45, 1.0), (1.65, 0.8), (1.9, 0.6), (1.1, 0.7)):
        boya(ort_k * 0.34 * gu_ * np.exp(-((Y - y_ - 0.02 * dk2) / 0.018) ** 2) * np.clip((n_or - 0.32) / 0.3, 0, 1), lin(0x7C6B52)[None])
    boya(ort_k * 0.30 * np.exp(-((Y - 2.28) / 0.10) ** 2) * np.clip((-5.5 - Z) / 0.15, 0, 1) * np.clip(0.4 + 1.4 * (n_or - 0.3), 0, 1), lin(0x57503F)[None])
    boya((dik & ~on_k & ~uc_) * np.clip((dk1 - 0.05) / 0.2, 0, 1) * np.clip((-5.6 - Z) / 0.6, 0, 1) * 0.26, lin(0x6E6250) * (1 + 0.3 * b2)[:, None])
    # Levha sınırlarında birikmiş kir: ön kiriş, orta levhanın arkası, dümenin menteşesi
    men1 = -6.619 - (2.288 - Y) * 0.0956
    for q_, ge_, gu_ in ((Z - kir1, 0.03, 0.42), (Z - ark1, 0.022, 0.36), (Z - men1, 0.035, 0.46)):
        boya(dik * (Y > 1.05) * (Y < 2.36) * gu_ * np.exp(-(np.abs(q_ + 0.006) / ge_) ** 1.4) * np.clip(0.25 + 1.5 * (n_or - 0.3), 0, 1), lin(0x5F5545)[None])
    # Dümenin burnu ve kapakları, kuyruğun arka duvarı: yalnız menteşe aralığından görünür
    arl = dum_ & ((np.abs(NX) < 0.6) & (NZ2 > 0.3) & (Z > men1 - 0.06) | (np.abs(NY) > 0.8)) | dik & ~dum_ & (np.abs(NX) < 0.6) & (Z < men1 + 0.03) & (Y > 1.10) & (Y < 2.38) & (NZ2 < -0.4) & (Z > -6.8)
    boyali(arl * 1.0, lin(0x453F36))
    # Menteşeden dümene doğru kısa, koyu yatay sürüntüler
    boya(dum_ * 0.52 * np.exp(-np.clip(men1 - Z, 0, 9) / 0.085) * np.clip((fbm(Z * 1.4 + 5, Y * 27 + 6 * YAN, Z * 0 + 17, 3).astype(np.float32) - 0.45) / 0.14, 0, 1), lin(0x4F473A)[None])

    # ---- Yatay kuyruk: açık mavimsi gri boya; kaburga aralarında belli belirsiz ton, uçuş yönünde ince izler, ortadaki kama levha açık
    y_h = hash3(np.searchsorted([0.25, 0.44, 0.62, 0.83, 1.02, 1.23, 1.43, 1.62], A) + 30, (Z < f4_ara(A, [(0, -6.2), (0.82, -6.28), (1.4, -6.35), (1.8, -6.38)])).astype(np.int64), 0 * yn_ + ust).astype(np.float32)
    yz_i = fbm(A * 13, Z * 0.8 + 3, Z * 0 + 8, 3).astype(np.float32) - 0.5
    K = np.where(yat[:, None], lin(0x95999E) * (1 + 0.05 * (y_h - 0.5) + 0.11 * b1 + 0.09 * b2 + 0.06 * yz_i)[:, None] * (1 + 0.05 * b2[:, None] * np.array([1, 0, -1], np.float32)), K)
    kam_ = yat * orta(Z - f4_ara(A, [(0, -6.11), (0.82, -6.26)]), 0.004) * orta(f4_ara(A, [(0, -6.30), (0.82, -6.31)]) - Z, 0.004) * (A < 0.82)
    boya(kam_ * 0.5, lin(0xB4B8BC)[None])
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
    bey = lin(0xE4E3DC) * (1 + 0.035 * (w_h - 0.5) + 0.05 * b1 + 0.05 * b2 + 0.05 * w_iz + 0.03 * (n_in - 0.5))[:, None]
    # Beyaz boya güneşte ve kirden sararır: kökte, kaburga hizalarında ve menteşe çizgilerinin yanında sıcak gri bulutlar
    sr_ = np.clip((0.55 * n_bu + 0.45 * n_or - 0.42) / 0.2, 0, 1) * (0.35 + 0.65 * np.exp(-np.clip(A - 1.0, 0, 9) / 0.9))
    bey = bey * (1 - (0.30 * sr_)[:, None]) + lin(0xCBC5B5) * (0.30 * sr_)[:, None]
    kbr = np.zeros(len(X), np.float32)
    for a_ in (1.22, 1.95, 2.9, 3.18):
        kbr = np.maximum(kbr, np.exp(-((A - a_) / 0.012) ** 2))
    bey = bey * (1 - (0.22 * kbr * np.clip((n_or - 0.3) / 0.3, 0, 1))[:, None]) + lin(0xB9AE97) * (0.22 * kbr * np.clip((n_or - 0.3) / 0.3, 0, 1))[:, None]
    ustm = orta(-NY * 0.05, 0.004) * kan  # sınır hücum kenarının ortasında
    boya(ustm, bey)
    BOY = np.where(kan, ustm, BOY).astype(np.float32)
    # Menteşe aralıklarında kalan yüzler (kesik uçlar, kapakçıkların burnu, kanadın arka duvarı): gölgede ve kirli
    aral = (PI2 == 2) | (PI2 == 6)
    aral = aral & ((np.abs(NX) > 0.75) | (NZ2 > 0.45) & (w_xc < 0.76)) | slat & ((np.abs(NX) > 0.8) | (NZ2 < -0.5)) | kan & (PI2 == 1) & (A < 3.205) & (np.abs(NY) < 0.6) & (w_xc > 0.6) | kan & (PI2 == 1) & (A < 3.205) & (NZ2 > 0.6) & (w_xc > 0.10) & (w_xc < 0.2)
    boyali(aral * 0.95, lin(0x8E8A7E))  # beyaz kanatta kapkara aralık kalem çizgisi gibi duruyor: kirli gri

    # Kapakların kendi tonu: aynı sac değil, kimi açık kimi koyu
    for yz_, sk_, ton_, _ in KAP:
        for ad_ in yuz_(yz_) if ton_ else ():
            j, sd, _, _ = F[ad_].sekil(sk_)
            K[F[ad_].i[j]] *= (1 + 2.4 * ton_ * orta(sd))[:, None]

    # ---- Karşı tedbir kutusu: önü koyu gri yeşil, arkası boz; içi ve yanları aynı boya
    boyali(kutu * 1.0, np.where((Z < -5.74)[:, None], lin(0x87857A), lin(0x6B6D65)) * (1 + 0.16 * b2 + 0.10 * (n_or - 0.5))[:, None])

    # ---- Boyalı yerler: radom, burundan kokpitin eşiğine koyu şerit, hava ağzının ön şeridi, sırttaki beyaz levhalar, kırmızı kuşak
    SIYAH, KIRMIZI, AK, SARI = lin(0x1F1F20), lin(0xB5322B), lin(0xE4E2DA), lin(0xE0AF2C)
    rad_ = dis * orta(f4_ara(Y, [(-0.55, 7.2), (-0.1, 7.24), (0.55, 7.262)]) - Z, 0.004)
    boyali(rad_, lin(0xE1DFD1))
    boya(rad_ * np.clip((0.5 * n_bu + 0.5 * n_or - 0.44) / 0.2, 0, 1) * 0.22, lin(0xBDB6A2)[None])
    aci_ = np.degrees(np.arctan2(Y - f4_cy(Z), A))
    ks_ = np.where(Z > 8.0, (aci_ - f4_ara(Z, [(9.27, 40), (8.0, 41.7)])) * np.interp(Z, HZ[:, 0], HZ[:, 1]) * 0.0175, Y - f4_ara(Z, F4_KARA))
    kara = (dis | cam) * orta(-ks_, 0.004) * orta(5.08 - Z, 0.004)
    kara = np.maximum(kara, cam * (Z > 5.085)).astype(np.float32)  # ön camın çerçevesi, eşik ve kapağın arka kemeri; arka camın çevresi çıplak metal
    esk_ = cam & (Z < 5.085)
    boya(esk_ * 0.95, lin(0x87857E) * (1 + 0.16 * b1 + 0.12 * b2)[:, None])
    boyali(kara, lin(0x52565A) * (1 + 0.18 * (n_bu - 0.5) + 0.12 * (n_or - 0.5) + 0.08 * np.clip((Z - 7.0) / 2.0, 0, 1))[:, None], 0.8)
    # Hava ağzı kaportasının önü: dudak boyunca koyu gri şerit
    da_ = np.degrees(np.arctan2(Y - 0.13, A - 0.74))
    agz = dis * (A > 0.44) * (Z < 2.51) * orta(f4_ara(Y, [(-0.36, 2.25), (0.13, 2.255), (0.62, 2.315)]) - Z, 0.004) * ((A > 0.62) | (np.abs(NX) < 0.85) | (np.abs(NY) > 0.4)) * ((Y > 0.13) | (Y < -0.2) | (A > 0.62)) * (Z > 2.1)
    # Kaportanın gövdeyle birleştiği oluklara kadar (üstte 116°, altta -112°); ötesi gövde kabuğu
    agz = agz * orta(np.maximum(da_ - 116, -112 - da_) * 0.0175 * np.hypot(A - 0.74, Y - 0.13), 0.004)
    boyali(agz * 0.96, lin(0x3F3D3B))
    # Kaportanın arkasında kalan gövde duvarı: kanalın gölgesinde is
    dvr = (dis & (Z < 2.62) & (Z > 2.2) & (A < 0.612) & (A > 0.5) & (np.abs(NX) > 0.7)) * orta(np.maximum(Y - 0.47, -0.26 - Y), 0.03)
    boya(dvr * np.clip((2.62 - Z) / 0.25, 0, 1) * 0.75, lin(0x2B2927)[None])
    for x0_, x1_ in ((0.07, 0.24), (-0.215, -0.06)):
        a_ = F['T']
        j, sd, _, _ = a_.kutu(3.08, 3.68, x0_, x1_, 0.006)
        t_ = orta(sd) * 0.95
        bas(a_, j, t_, lin(0xDEDCD4) * (1 + 0.1 * b2[a_.i[j]])[:, None])
        BOY[a_.i[j]] = np.maximum(BOY[a_.i[j]], t_)
    # Kırmızı ince kuşak: hava freninin üstünden ve kuyruğun dibinden geçer
    kir_k = (dis | fren | dik & (Y < 1.13)) * orta(np.abs(Z - f4_ara(Y, [(1.12, -3.742), (0.85, -3.72), (0.45, -3.718), (-0.4, -3.70)])) - 0.0185, 0.004)
    boyali(kir_k * (1 - 0.35 * asinm), KIRMIZI, 1.2)

    KOYU, KIRY, GRI_Y, ky3 = lin(0x262625), lin(0xAE352D), lin(0x7D7B74), lin(0x4A4740)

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
        # Kurtarma oku: (z0, y0) kuyruğu, (z1, y1) ucu; koyu kenarlı turuncu sarı, içinde siyah yazı (hep soldan sağa okunur)
        L = math.hypot(z1 - z0, y1 - y0)
        tz, ty = (z1 - z0) / L, (y1 - y0) / L
        p_ = lambda s_, t_: (z0 + s_ * tz - t_ * ty, y0 + s_ * ty + t_ * tz)
        b_ = L - 0.8 * w
        cg_ = [p_(0, -h / 2), p_(b_, -h / 2), p_(b_, -w / 2), p_(L, 0), p_(b_, w / 2), p_(b_, h / 2), p_(0, h / 2)]
        cerceve(ad_, ('c', cg_), 0.008, SIYAH, 0.75, -0.003)
        kalip(ad_, ('c', cg_), lin(0xD9992A))
        m_ = p_(b_ * 0.52, 0)
        if JPN:  # Japonca yazı görselde okunmuyor: iki küçük satır
            satir(ad_, m_[0] + b_ * 0.06, m_[0] + b_ * 0.34, m_[1] + 0.010, h * 0.24, SIYAH, 7, 0.85)
            satir(ad_, m_[0] - b_ * 0.36, m_[0] - b_ * 0.05, m_[1] - 0.006, h * 0.34, SIYAH, 9, 0.85)
            return
        yazi_(ad_, 'f104g_kurtar', m_[0], m_[1], h * 0.52, SIYAH, 0.9, b_ * 0.62, 0.0, 0.2)

    def yazilar(liste):
        # (yüz, z0, z1, üst satırın y'si, satır sayısı, renk, harf boyu[, satır aralığı]): boyları farklı satırlar
        for ad_, z0_, z1_, y0_, sat_, c_, h_, *ar_ in liste:
            for r_ in range(sat_):
                ks2 = 0.76 + 0.24 * math.sin(r_ * 2.3 + z0_ * 5)
                o_, e_ = (z0_ + z1_) / 2, (z1_ - z0_) / 2 * (ks2 if sat_ > 1 else 1)
                satir(ad_, o_ - e_, o_ + e_, y0_ - (ar_[0] if ar_ else 1.9 * h_) * r_, h_, c_, int(abs(z0_) * 31) + r_, 0.75)

    # ---- Kanatta: basma uyarıları, ucunda kısa kara çizgiler, küçük damgalar
    for s_ in (1, -1):
        for x_, z_, e_ in ((1.67, -1.935, 0.0), (2.71, -1.92, 0.0), (1.97, -0.27, 26.0)):
            yazi_d('WU', 'f104_basma', x_ * s_, z_, 0.29, 0.052, GRI_Y, 0.85, e_ * s_, 0.25)
    for z_, x_ in ((-0.86, 2.04), (-1.49, 1.10), (-0.62, 1.36), (-1.36, 2.98)):
        kalip('WU', ('k', z_ - 0.03, z_ + 0.03, x_ - 0.011, x_ + 0.011, 0.003), GRI_Y, 0.55)
    for z_ in np.arange(-1.22, -1.6, -0.08):
        serit('WU', [(z_, 1.86), (z_ - 0.045, 1.86)], 0.012, GRI_Y, 0.7)
    serit('WU', [(-1.22, 1.86), (-1.22, 1.93)], 0.012, GRI_Y, 0.7)
    serit('WU', [(-1.6, 1.86), (-1.6, 1.93)], 0.012, GRI_Y, 0.7)
    satir('WU', -1.42, -1.56, 2.0, 0.014, GRI_Y, 3, 0.7)
    serit('WU', [(-0.97, 3.215), (-0.97, 3.32)], 0.012, KOYU, 0.6)
    satir('WU', -1.18, -1.34, 3.235, 0.014, GRI_Y, 4, 0.7)
    for x_ in (3.225, 3.255):
        serit('WU', [(-1.98, x_), (-2.15, x_)], 0.011, KOYU, 0.65)

    # ---- Burnun solu: kurtarma okları, sarı kol kapağı, kara talimat levhası, kırmızı çerçeveli metin, koltuk üçgeni
    if not JPN:
        ok_('YL', 6.77, 0.258, 6.29, 0.263, 0.074, 0.115)
    ok_('YL', 5.67, 0.272, 6.13, 0.266, 0.074, 0.11)
    cerceve('YL', ('c', F4_SAY), 0.007, SIYAH, 0.5, -0.003)
    kalip('YL', ('c', F4_SAY), lin(0xDDA62E) if JPN else lin(0xDDC06A))
    if JPN:
        # Kolun altında kara talimat levhası (iki sütun), önünde kesik kara çerçeve
        kalip('YL', ('k', 5.66, 6.15, 0.055, 0.158, 0.004), lin(0x232423))
        for s0_, s1_, n_ in ((6.125, 6.005, 3), (5.975, 5.685, 3)):
            for r_ in range(n_):
                satir('YL', s0_ - 0.012 * (r_ % 2), s1_ + 0.02 * ((r_ * 2) % 3), 0.139 - 0.031 * r_, 0.019, lin(0xD9A53A), 11 + r_ + int(s0_ * 10), 0.9)
        for (a0_, a1_), (b0_, b1_) in (((6.455, 0.238), (6.385, 0.238)), ((6.355, 0.238), (6.265, 0.238)), ((6.235, 0.238), (6.19, 0.238)), ((6.455, 0.058), (6.42, 0.058)), ((6.405, 0.058), (6.235, 0.058)), ((6.215, 0.058), (6.19, 0.058)),
                                       ((6.455, 0.238), (6.455, 0.20)), ((6.458, 0.185), (6.458, 0.115)), ((6.46, 0.10), (6.46, 0.058)), ((6.19, 0.238), (6.19, 0.20)), ((6.19, 0.18), (6.19, 0.11)), ((6.19, 0.095), (6.19, 0.058))):
            serit('YL', [(a0_, a1_), (b0_, b1_)], 0.012, SIYAH, 0.9)
        satir('YL', 6.40, 6.24, 0.216, 0.016, KOYU, 5, 0.8)
    else:
        serit('YL', [(6.15, 0.10), (6.178, 0.112), (6.203, 0.145)], 0.018, lin(0xD9992A), 0.9)
        kalip('YL', ('c', [(6.228, 0.186), (6.182, 0.158), (6.222, 0.128)]), lin(0xD9992A))
        kalip('YL', ('k', 5.665, 6.135, 0.0, 0.195, 0.005), lin(0x232423))
        for r_, (e0_, e1_) in enumerate(((6.02, 5.79), (5.98, 5.83), (6.03, 5.77), (5.99, 5.82), (6.0, 5.81), (6.10, 5.71))):
            satir('YL', e0_, e1_, 0.170 - 0.029 * r_, 0.017, lin(0xD9A53A), 11 + r_, 0.85)

    def ucgen(ad_, z0_, z1_, y_, zu_, yu_):
        # Koltuk uyarısı: beyaz üçgenin içinde kenara koşut kırmızı satırlar ve kırmızı küçük üçgen, içinde beyaz yazı
        zo_, yo_ = (z0_ + z1_ + zu_) / 3, (2 * y_ + yu_) / 3
        p_ = lambda k_: [(zo_ + (a_ - zo_) * k_, yo_ + (b_ - yo_) * k_) for a_, b_ in ((z0_, y_), (z1_, y_), (zu_, yu_))]
        cerceve(ad_, ('c', p_(1.0)), 0.007, ky3, 0.6, -0.003)
        kalip(ad_, ('c', p_(1.0)), AK)
        cerceve(ad_, ('c', p_(0.78)), 0.010, lin(0xC23A33), 0.62)
        kalip(ad_, ('c', p_(0.60)), lin(0xBE2F2B))
        satir(ad_, zo_ - 0.035, zo_ + 0.035, yo_ + 0.022, 0.011, AK, 3, 0.75)
        satir(ad_, zo_ - 0.022, zo_ + 0.022, yo_ + 0.002, 0.010, AK, 5, 0.7)
    ucgen('YL', 5.555, 5.27, 0.436, 5.395, 0.224)
    ucgen('YR', 5.27, 5.56, 0.440, 5.395, 0.230)
    if JPN:
        yazilar([('YL', 5.275, 5.02, 0.385, 3, KIRY, 0.013, 0.026)])
    for ad_, z0_, z1_ in (('YR', 5.445, 5.62),) if JPN else (('YL', 5.45, 5.625), ('YR', 5.445, 5.62)):
        a_ = F[ad_]
        j, sd, _, _ = a_.kutu(z0_, z1_, -0.02, 0.217, 0.004)
        bas(a_, j, orta(np.abs(sd + 0.005) - 0.004) * (1 - 0.4 * asinm[a_.i[j]]), KIRY, 0.9)
        for y_, k_, h_ in ((0.163, 0.9, 0.016), (0.135, 1.0, 0.016), (0.090, 0.8, 0.011), (0.070, 0.95, 0.013), (0.048, 0.7, 0.011), (0.030, 0.85, 0.012)):
            satir(ad_, (z0_ + z1_) / 2 - 0.06 * k_, (z0_ + z1_) / 2 + 0.06 * k_, y_, h_, KIRY, int(y_ * 900), 0.8)

    # ---- Burnun sağı: Almanca ve İngilizce kurtarma levhası, kapağı açan kolun çevresi
    F4_NOT = [(6.40, 0.323), (6.842, 0.321), (6.816, 0.089), (6.386, 0.091)]
    cerceve('YR', ('c', F4_NOT), 0.008, SIYAH, 0.8, -0.003)
    kalip('YR', ('c', F4_NOT), lin(0xEBCB2E))
    kalip('YR', ('c', [(6.394, 0.255), (6.834, 0.255), (6.824, 0.157), (6.389, 0.157)]), lin(0x232423))
    if JPN:
        # Üstte sarı zeminde RESCUE, altı baştan sona kara: üç satır İngilizce talimat
        kalip('YR', ('c', [(6.394, 0.255), (6.834, 0.255), (6.816, 0.089), (6.386, 0.091)]), lin(0x232423))
        yazi_('YR', 'f104g_kurtar', 6.618, 0.290, 0.044, SIYAH, 0.9, 0.285, 0.0, 0.1)
        for y_, t_, e_, o_ in ((0.226, 'f104j_giris', 0.40, 6.614), (0.172, 'f104j_kol', 0.40, 6.610), (0.120, 'f104j_yan', 0.115, 6.462)):
            yazi_('YR', t_, o_, y_, 0.031, lin(0xE0B53A), 0.95, e_, 0.0, 0.1)
    else:
        yazi_('YR', 'f104g_notfall', 6.612, 0.288, 0.034, SIYAH, 0.88, 0.26, 0.0, 0.15)
        yazi_('YR', 'f104g_kurtar', 6.598, 0.123, 0.034, SIYAH, 0.88, 0.22, 0.0, 0.15)
    for r_, (e0_, e1_) in enumerate(() if JPN else ((6.44, 6.74), (6.43, 6.78), (6.42, 6.77), (6.46, 6.72))):
        satir('YR', e0_, e1_, 0.240 - 0.022 * r_, 0.015, lin(0xE0B53A), 31 + r_, 0.88)
    kalip('YR', ('d', 6.05, 0.284, 0.052), lin(0xD8D6CC), 0.9)
    cerceve('YR', ('d', 6.05, 0.284, 0.064), 0.008, SIYAH, 0.85)
    kalip('YR', ('c', [(6.092, 0.318), (6.205, 0.392), (6.213, 0.379), (6.10, 0.305)]), SIYAH, 0.9, 0.1)
    kalip('YR', ('c', [(6.062, 0.305), (6.042, 0.305), (6.033, 0.09), (6.050, 0.09)]), lin(0xDBA22C), 0.95, 0.2)
    for z0_, z1_, y0_, y1_, c_, d_, n_, h_ in ((6.115, 6.272, 0.218, 0.277, 0x232423, 0xDAD8CF, 2, 0.012), (6.08, 6.222, 0.128, 0.170, 0x232423, None, 1, 0.017), (5.86, 6.002, 0.133, 0.171, 0x232423, None, 1, 0.016),
                                              (5.95, 6.14, -0.010, 0.066, 0x232423, None, 2, 0.020), (5.77, 5.937, 0.274, 0.296, 0x3A3A36, None, 1, 0.012), (5.79, 5.905, 0.198, 0.262, 0xDEDCD3, 0xDEDCD3, 1, 0.012)):
        kalip('YR', ('k', z0_, z1_, y0_, y1_, 0.003), lin(c_))
        if d_:
            kalip('YR', ('k', z0_ + 0.009, z1_ - 0.009, y0_ + 0.008, y1_ - 0.008, 0.003), lin(d_))
        for r_ in range(n_):
            yo_ = (y0_ + y1_) / 2 + (0.5 * (n_ - 1) - r_) * 1.5 * h_
            satir('YR', z0_ + 0.022, z1_ - 0.022, yo_, h_, ky3 if d_ else lin(0xE0AF35), 41 + r_ + int(z0_ * 10), 0.85)

    # ---- F-104J: hava girişinin önünde kırmızı uyarı kaşlı ayracı; kollarında "tehlike" ve "hava girişi"
    if JPN:
        UC_, GR_, EN_ = (3.15, 0.055), 2.50, 0.115
        for ust_, y1_ in ((True, 0.292), (False, -0.158)):
            sg_ = 1 if ust_ else -1
            L_ = math.hypot(UC_[0] - GR_, y1_ - UC_[1])
            tz_, ty_ = (GR_ - UC_[0]) / L_, (y1_ - UC_[1]) / L_
            ic_ = EN_ / abs(tz_)  # kolun dikey eni
            kol_ = [UC_, (GR_, y1_), (GR_, y1_ - sg_ * ic_), (UC_[0] - ic_ / abs(ty_ / tz_), UC_[1])]
            kalip('Y', ('c', kol_), lin(0xB3262C), 0.96, 0.35)
        for ad_ in ('YL', 'YR'):
            s_ = 1 if ad_ == 'YL' else -1
            yazi_(ad_, 'jp_tehlike', 2.83, 0.122, 0.050, AK, 0.95, None, -18.0 * s_, 0.15)
            yazi_(ad_, 'jp_hava', 2.79, -0.022, 0.048, AK, 0.95, None, 18.0 * s_, 0.15)
            satir(ad_, 2.66, 2.45, -0.215, 0.014, KOYU, 3, 0.8)
            satir(ad_, 2.69, 2.43, -0.238, 0.013, KOYU, 4, 0.8)

    # ---- Kırmızı halkalı kapaklar: solda oksijen/yangın, sırtta yakıt
    cerceve('YL', ('d', 2.87, 0.48, 0.095), 0.020, KIRY, 0.9)
    cerceve('YL', ('d', 2.87, 0.48, 0.072), 0.014, lin(0x3A3732), 0.6)
    kalip('YL', ('d', 2.87, 0.48, 0.060), lin(0xBE2F2B))
    kalip('YL', ('k', 2.815, 2.925, 0.470, 0.494, 0.003), AK, 0.9)
    for z_, x_ in ((2.98, 0.17), (0.76, 0.18)):
        cerceve('T', ('d', z_, x_, 0.089), 0.020, KIRY, 0.88)
    # ---- Kaporta: seyir lambasının krem halkası (solda kırmızı, sağda mavi ayrı parça), koyu yarıklar, dik ince levha
    kalip('Y', ('d', 0.785, 0.165, 0.063), lin(0xD9D2BE), 0.85)
    kalip('YL', ('d', 0.785, 0.165, 0.035), lin(0xC03A30), 0.95, 0.1)
    kalip('YR', ('d', 0.785, 0.165, 0.035), lin(0x2F6FA8), 0.95, 0.1)
    for sk_ in (('k', 1.300, 1.320, 0.21, 0.30, 0.008), ('k', 1.300, 1.320, 0.03, 0.115, 0.008), ('k', 1.58, 1.88, -0.55, -0.49, 0.015)):
        kalip('Y', sk_, lin(0x2B2926), 0.85, 0.2)
    kalip('YL', ('k', 3.41, 3.62, -0.009, 0.009, 0.004), lin(0x2B2926), 0.85, 0.2)
    for sk_ in (('k', 3.645, 3.685, -0.47, -0.275, 0.012), ('k', 4.085, 4.30, -0.425, -0.35, 0.02)):
        kalip('YR', sk_, lin(0x33302C), 0.8, 0.2)
    kalip('YL', ('k', 6.995, 7.085, -0.41, -0.36, 0.006), lin(0x1D1D1D), 0.9, 0.2)
    kalip('YR', ('k', 6.945, 7.075, -0.41, -0.35, 0.006), lin(0x1D1D1D), 0.9, 0.2)
    kalip('B', ('k', 6.12, 6.42, -0.12, 0.12, 0.008), lin(0xB3A88F), 0.6)
    # Mandallı kapaklar, düğmeler: çevrelerinde koyu halka
    for yz_, sk_, g_c in (('YL', ('k', 3.205, 3.36, 0.145, 0.37, 0.045), 0.016), ('Y', ('d', 5.19, 0.40, 0.026), 0.012), ('Y', ('d', -1.43, 0.56, 0.088), 0.014), ('Y', ('d', -4.37, 0.68, 0.062), 0.016),
                         ('Y', ('d', -4.35, -0.147, 0.058), 0.014), ('YL', ('k', -4.17, -4.0, 0.49, 0.635, 0.05), 0.014), ('YR', ('k', 3.21, 3.395, -0.105, 0.015, 0.012), 0.012), ('YL', ('k', 6.785, 6.845, -0.325, -0.245, 0.012), 0.009),
                         ('YR', ('k', 6.79, 6.85, -0.325, -0.245, 0.012), 0.009), ('DL', ('d', -4.83, 1.74, 0.056), 0.018), ('DL', ('d', -4.69, 1.23, 0.056), 0.018), ('DL', ('d', -4.48, 1.12, 0.056), 0.018),
                         ('D', ('k', -6.60, -6.38, 1.74, 1.91, 0.022), 0.014), ('D', ('k', -6.655, -6.475, 1.19, 1.355, 0.022), 0.014), ('DL', ('k', -5.605, -5.435, 1.47, 1.60, 0.006), 0.010)):
        cerceve(yz_, sk_, g_c, lin(0x3B362F), 0.62, -0.004)
    serit('Y', [(-1.345, 0.56), (-1.515, 0.56)], 0.022, lin(0x33302C), 0.85)
    for z_, y_ in ((-4.375, 0.67), (-4.345, -0.140)):
        doldur('Y', ('d', z_, y_, 0.016), lin(0x3A2A22), 0.85)

    # ---- Arka gövde: hava çıkışı ızgarası, sarı çerçeveli levhalar, kırmızı uyarı metinleri
    for z0_ in (-2.57, -2.74):
        kalip('YL', ('k', z0_, z0_ + 0.12, 0.60, 0.678, 0.006), lin(0x2C3036), 0.92, 0.1)
        for k_ in range(3):
            serit('YL', [(z0_ + 0.03 + 0.03 * k_, 0.604), (z0_ + 0.03 + 0.03 * k_, 0.674)], 0.010, lin(0x8B98A6), 0.8)
    for z_, y1_ in ((-2.53, 0.27), (-2.665, 0.29)):  # ızgaradan akan kir
        serit('YL', [(z_, 0.60), (z_ + 0.012, 0.44), (z_ - 0.004, y1_)], 0.020, lin(0x4B443A), 0.55, 0.010)
    for ad_, z0_, z1_, y0_, y1_, c_ in (('YL', -2.92, -2.64, -0.385, -0.25, 0xA2937C), ('YR', -3.02, -2.75, -0.385, -0.25, 0xA2937C), ('Y', -3.70, -3.42, -0.285, -0.145, 0xCFC9B6)):
        kalip(ad_, ('k', z0_, z1_, y0_, y1_, 0.006), lin(c_), 0.7)
        cerceve(ad_, ('k', z0_, z1_, y0_, y1_, 0.006), 0.012, lin(0xD9A02E), 0.92, 0.007)
        for r_ in range(3):
            satir(ad_, z0_ + 0.05 + 0.02 * r_, z1_ - 0.05, y1_ - 0.045 - 0.026 * r_, 0.013, ky3, 50 + r_, 0.75)
    for y0_, n_ in ((0.340, 6), (0.170, 5)):
        for r_ in range(n_):
            satir('Y', -4.0 - 0.015 * ((r_ * 7) % 3), -4.24 + 0.02 * ((r_ * 5) % 3), y0_ - 0.024 * r_, 0.015, KIRY, 60 + r_ + int(y0_ * 100), 0.8)
    serit('Y', [(-3.98, -0.025), (-4.34, 0.0)], 0.011, KIRY, 0.85)
    serit('Y', [(-4.34, 0.004), (-4.34, -0.045)], 0.013, KIRY, 0.85)
    kalip('Y', ('c', [(-4.322, -0.042), (-4.358, -0.042), (-4.34, -0.072)]), KIRY)
    serit('Y', [(-4.603, 0.022), (-4.597, -0.132)], 0.021, KIRY, 0.9)
    yazilar([('Y', -4.09, -4.25, 0.028, 1, KIRY, 0.013), ('Y', -4.05, -4.2, -0.045, 1, KIRY, 0.012), ('Y', -4.46, -4.56, -0.067, 1, KIRY, 0.013), ('Y', -4.655, -4.745, -0.045, 1, KIRY, 0.015), ('Y', -4.66, -4.73, -0.070, 1, KIRY, 0.012)])
    # Karşı tedbir kutusunun kırmızı damgaları
    for y0_ in (0.105, -0.035):
        kalip('K', ('k', -5.905, -5.78, y0_ - 0.055, y0_ + 0.012, 0.004), lin(0xB03A32), 0.62)
        for r_ in range(3):
            satir('K', -5.785, -5.90, y0_ - 0.021 * r_, 0.016, lin(0xB8382F), 80 + r_ + int(y0_ * 50), 0.9)
    serit('K', [(-5.51, 0.022), (-5.61, 0.018)], 0.014, lin(0xB8382F), 0.85)
    serit('K', [(-5.556, 0.02), (-5.560, -0.048)], 0.011, lin(0xB8382F), 0.85)

    # ---- Kuyruktaki bayrak: siyah, kırmızı, altın
    for y0_, y1_, c_ in () if JPN else ((2.0365, 2.125, 0x1F2022), (1.948, 2.0365, 0xAB2427), (1.86, 1.948, 0xDBBB28)):
        q_ = lambda z_, y_: (z_ - 0.05 * (y_ - 1.99), y_)
        kalip('D', ('c', [q_(-5.752, y1_), q_(-6.182, y1_), q_(-6.182, y0_), q_(-5.752, y0_)]), lin(c_), 0.97, 0.06)

    # ---- Bakım yazıları: okunmayacak kadar küçük, yer yer koyu gri ve kırmızı
    yazilar([('YL', 7.115, 7.03, 0.186, 1, ky3, 0.012), ('YL', 7.16, 6.97, 0.138, 3, KOYU, 0.021, 0.030), ('YL', 6.975, 6.875, -0.250, 3, KOYU, 0.018, 0.031), ('YL', 6.79, 6.60, -0.096, 1, KOYU, 0.015), ('YL', 6.75, 6.655, -0.121, 1, ky3, 0.014), ('YL', 6.79, 6.60, -0.148, 1, KOYU, 0.013),
             ('YL', 6.49, 6.305, -0.209, 1, KOYU, 0.020), ('YL', 6.45, 6.34, -0.243, 1, ky3, 0.015), ('YL', 6.49, 6.30, -0.277, 1, KOYU, 0.020), ('YL', 4.50, 4.17, 0.478, 2, ky3, 0.014), ('YL', 4.92, 4.78, -0.100, 2, ky3, 0.013), ('YL', 4.77, 4.66, -0.262, 2, ky3, 0.013),
             ('YL', 4.90, 4.54, -0.295, 2, ky3, 0.014), ('YL', 4.05, 3.86, 0.650, 2, KOYU, 0.016), ('YL', 3.57, 3.44, -0.036, 1, ky3, 0.013), ('YL', 3.60, 3.45, -0.080, 1, ky3, 0.013), ('YL', 3.76, 3.65, -0.260, 1, ky3, 0.013), ('YL', 3.84, 3.56, -0.286, 1, KOYU, 0.016),
             ('YL', 3.79, 3.62, -0.320, 1, ky3, 0.012), ('YL', 2.75, 2.55, -0.115, 2, ky3, 0.013), ('YL', 2.97, 2.77, 0.332, 2, KIRY, 0.015), ('YL', 2.75, 2.66, 0.430, 2, ky3, 0.014), ('YL', 3.115, 3.06, 0.24, 3, ky3, 0.011),
             # Kaporta ve kanadın üstü iki yanda aynı
             ('Y', 2.27, 1.87, 0.410, 6, ky3, 0.011, 0.020), ('Y', 2.24, 1.87, 0.280, 5, ky3, 0.011, 0.024), ('Y', 1.24, 1.15, 0.325, 2, ky3, 0.012), ('Y', 1.26, 1.07, 0.208, 2, ky3, 0.012), ('Y', 1.20, 1.08, 0.098, 3, KOYU, 0.017, 0.030), ('Y', 1.24, 1.10, -0.004, 2, ky3, 0.012),
             ('Y', 0.55, 0.41, -0.465, 3, ky3, 0.013), ('Y', -0.90, -1.16, 0.278, 1, KOYU, 0.024), ('Y', -0.18, -0.30, 0.552, 2, ky3, 0.013), ('Y', -0.59, -0.72, 0.546, 2, ky3, 0.013), ('Y', -0.99, -1.12, 0.492, 2, ky3, 0.013),
             ('YR', 0.145, 0.06, 0.582, 2, ky3, 0.011), ('YR', -2.33, -2.53, 0.630, 1, KOYU, 0.020), ('YR', -2.36, -2.50, 0.602, 1, ky3, 0.012), ('YL', -4.04, -4.13, 0.572, 2, ky3, 0.011),
             # Sağ yan
             ('YR', 7.03, 7.15, 0.040, 1, KOYU, 0.018), ('YR', 6.745, 6.65, -0.078, 2, ky3, 0.013), ('YR', 6.70, 6.52, -0.115, 1, ky3, 0.013), ('YR', 6.47, 6.30, -0.205, 1, ky3, 0.014), ('YR', 6.47, 6.29, -0.255, 1, ky3, 0.015), ('YR', 6.985, 6.88, -0.235, 1, KOYU, 0.026), ('YR', 6.98, 6.87, -0.280, 1, ky3, 0.013),
             ('YR', 4.855, 4.81, -0.210, 2, KOYU, 0.012, 0.025), ('YR', 5.01, 4.90, -0.150, 5, KIRY, 0.014, 0.025), ('YR', 4.68, 4.53, -0.215, 2, ky3, 0.013), ('YR', 4.06, 3.83, 0.538, 1, KOYU, 0.016), ('YR', 4.02, 3.87, 0.514, 1, ky3, 0.011), ('YR', 3.50, 3.35, 0.685, 2, ky3, 0.013),
             ('YR', 3.55, 3.28, 0.560, 1, KIRY, 0.018), ('YR', 3.20, 3.08, -0.030, 1, ky3, 0.013), ('YR', 3.33, 3.09, -0.145, 1, ky3, 0.013), ('YR', 3.47, 3.22, -0.215, 2, lin(0xC23A30), 0.026, 0.042), ('YR', 2.76, 2.55, -0.100, 2, ky3, 0.013), ('YR', 3.50, 3.35, -0.330, 1, ky3, 0.012),
             ('YR', 3.97, 3.82, -0.080, 1, ky3, 0.013), ('YR', 5.01, 4.93, -0.33, 2, ky3, 0.011),
             # Dikey kuyruk
             ('D', -5.36, -5.59, 2.445, 1, KOYU, 0.018), ('DL', -4.77, -4.87, 1.655, 2, ky3, 0.012), ('DL', -4.68, -4.80, 1.560, 1, KOYU, 0.014), ('DL', -4.58, -4.71, 1.455, 1, KOYU, 0.014), ('DL', -4.45, -4.67, 1.350, 1, ky3, 0.013), ('DL', -4.56, -4.70, 1.110, 1, ky3, 0.013),
             ('DL', -3.70, -3.87, 1.010, 3, ky3, 0.012, 0.027), ('DR', -4.77, -4.56, 1.460, 2, ky3, 0.013), ('DL', -5.46, -5.58, 1.575, 4, ky3, 0.011, 0.026), ('D', -6.44, -6.55, 1.835, 2, ky3, 0.012), ('D', -6.52, -6.61, 1.285, 2, ky3, 0.012), ('D', -6.48, -6.63, 1.056, 1, ky3, 0.014),
             ('DL', -6.25, -6.35, 1.462, 2, ky3, 0.011),
             # Takım kapakları, fren, karın yüzgeci
             ('N', 4.95, 4.78, -0.598, 2, KIRY, 0.014, 0.022), ('N', 4.95, 4.78, -0.668, 2, KIRY, 0.014, 0.022), ('O', 0.55, 0.36, -0.440, 1, KOYU, 0.016), ('O', 0.54, 0.36, -0.480, 1, KOYU, 0.018), ('C', -0.45, -0.62, -0.42, 3, ky3, 0.013), ('F', -3.42, -3.62, 0.30, 2, ky3, 0.013)])
    cerceve('DL', ('d', -4.855, 1.56, 0.014), 0.007, KIRY, 0.85)
    # Burun takımı kapağının veri levhası: çerçeve, iki sütun yazı
    cerceve('N', ('k', 3.89, 4.21, -0.73, -0.635, 0.004), 0.008, KOYU, 0.75)
    for r_ in range(3):
        satir('N', 4.185, 4.065, -0.655 - 0.027 * r_, 0.013, KOYU, 90 + r_, 0.7)
        satir('N', 4.035, 3.915, -0.655 - 0.027 * r_, 0.013, KOYU, 95 + r_, 0.7)
    cerceve('C', ('k', -0.70, -0.40, -0.60, -0.50, 0.004), 0.007, lin(0x3A3F45), 0.6)

    # ---- Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; metalde çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
    boyl = np.clip(BOY, 0, 1)
    metal = 1 - boyl
    koyu_b = np.clip(boyl * (K.sum(-1) < 0.35), 0, 1)
    ky_ = 0.24 + 1.0 * np.clip((0.55 * n_bu + 0.45 * g_((0.9, 1.3, 0.8), 63) - 0.36) / 0.26, 0, 1)  # kir her dikişe eşit dolmaz
    kir_g = np.where(gvd, 0.15 + 0.85 * onb, np.where(dik, 0.8, np.where(kanU, 0.34, np.where(yat, 0.42, 0.6)))).astype(np.float32)
    # Perçin sırasının çukurunda kir: çerçeve aralığınca yumuşak kahve kolonlar (arka gövdede en belirgin)
    boya(np.clip(cek * np.where(ark > 0.5, 0.11, np.where(dik, 0.18, np.where(gvd, 0.21 * onb, np.where(yat, 0.10, 0.06)))) * (0.35 + 1.1 * np.clip((0.6 * n_or + 0.4 * n_bu - 0.32) / 0.3, 0, 1)), 0, 0.4) * (1 - koyu_b), KAH * 1.8)
    boya(np.clip(halo * 1.3, 0, 1) * (0.11 + 0.28 * lek) * (0.45 + 0.55 * ky_) * (1 - koyu_b) * kir_g, KAH * 1.7)
    boya(np.clip(hal2 * 1.6, 0, 1) * (0.15 + 0.21 * lek) * (1 - koyu_b) * kir_g, KAH * 1.5)
    boya(np.clip(cv * 1.4, 0, 1) * np.clip((0.36 * ky_ + 0.06) * (0.72 + 0.55 * n_or), 0, 0.6) * np.where(koyu_b > 0.5, 0.5, 1) * np.where(kanU | yat, 0.75, 1), KAH * np.where(gvd, 0.9, 1.3)[:, None])
    nk_ = np.clip(pr * 1.7, 0, 1)
    boya(nk_ * np.clip(np.where(gvd, 0.64 * (0.25 + 0.75 * onb), np.where(dik, 0.52, np.where(kanU | yat, 0.26, 0.36))) * (0.55 + 0.8 * n_or), 0, 0.9) * np.clip(1 - koyu_b - ISR, 0, 1) * ~MAVI, KAH * 0.95)
    boya(nk_ * np.maximum(0.45 * koyu_b * (1 - ISR) * (0.4 + np.clip((n_or - 0.34) / 0.2, 0, 1)), 0.45 * ISR * np.clip((n_or - 0.60) / 0.06, 0, 1)), lin(0xBDBBB2)[None])
    boya(nk_ * np.where(kan, 0.35, 0.6) * MAVI * np.clip((n_or - 0.30) / 0.2, 0, 1), lin(0xE9E6DE)[None])
    # Levha kenarı metalde sürtünmeden parlar
    K *= (1 + 0.06 * np.clip(ken, 0, 1) * metal * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    # ---- Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık, kapakların altından incelen izler, karında yağ
    sm_ = np.zeros(len(X), np.float32)
    for z0_, gu_ in ((6.87, 0.6), (5.95, 0.4), (5.075, 1.0), (4.33, 0.6), (3.955, 0.7), (3.73, 0.6), (3.56, 0.6), (3.075, 1.0), (2.5, 0.5), (0.945, 1.0), (-0.42, 0.5), (-0.8, 0.5), (-1.4, 0.5), (-2.26, 0.7), (-3.09, 0.8), (-3.93, 0.8), (-5.06, 0.8), (-5.44, 0.8), (-5.73, 0.9), (-6.08, 0.8)):
        sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
    sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
    sm_ = sm_ * (0.15 + 0.85 * onb)
    boya(0.44 * sm_ * gvd * (1 - 0.6 * boyl) * (1 - 0.9 * ISR), lin(0x5A4F41)[None])
    d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
    d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
    dus = onb * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * dis * np.clip(1 - np.abs(NY) * 0.6, 0, 1) * (1 - 0.7 * boyl)
    K = K * (1 - (0.12 * dus)[:, None] * np.array([0.85, 1.0, 1.22], np.float32))
    ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
    sz_ = np.zeros(len(X), np.float32)
    for y0_, z0_, z1_, bo_ in ((0.30, 5.2, 6.85, 0.30), (0.53, 3.2, 5.05, 0.36), (0.60, 3.1, 4.3, 0.4), (0.02, 3.1, 5.05, 0.42), (-0.05, 5.2, 6.85, 0.3), (0.15, 1.42, 2.24, 0.42), (0.44, 1.02, 1.42, 0.5), (0.42, -0.385, -0.09, 0.28), (0.41, -0.80, -0.505, 0.26), (0.36, -1.20, -0.905, 0.24),
                               (0.595, -2.87, -2.40, 0.42), (0.66, 0.0, 3.0, 0.3), (0.72, -3.0, -1.5, 0.34), (0.50, -6.05, -3.95, 0.48), (0.03, -6.0, -3.95, 0.3), (0.06, -2.95, 0.85, 0.34), (-0.12, -3.9, -3.1, 0.3)):
        sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
    boya(0.38 * (0.1 + 0.9 * onb) * sz_ * ak_ * (dis | fren) * (np.abs(NX) > 0.25) * (1 - 0.7 * boyl) * (1 - 0.8 * ARMA) * (1 - 0.7 * ISR), lin(0x5F5341)[None])
    # Kapakların altında ve arkasında birikmiş boz leke: hava ağzının önü, topun kapağı, kaporta kapağı (görsellerdeki yerleri)
    for z0_, y0_, rz_, ry_, gu_ in ((3.02, 0.20, 0.10, 0.30, 0.30), (2.75, -0.30, 0.35, 0.14, 0.34), (3.35, -0.44, 0.5, 0.09, 0.34), (4.5, -0.46, 0.6, 0.07, 0.36), (1.2, -0.12, 0.28, 0.10, 0.36), (1.75, 0.13, 0.5, 0.05, 0.26), (0.72, 0.30, 0.16, 0.16, 0.20), (-2.62, 0.52, 0.28, 0.10, 0.30),
                                    (-2.95, -0.18, 0.25, 0.18, 0.34), (6.6, -0.33, 0.35, 0.06, 0.30), (5.6, -0.15, 0.45, 0.05, 0.22)):
        boya(dis * gu_ * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * np.clip(0.2 + 1.9 * (n_or - 0.32), 0, 1.2) * (1 - 0.6 * boyl) * (1 - 0.8 * ARMA), lin(0x5B5142)[None])
    # Sırtta çerçeve hizalarında enine koyu bantlar, uzun dikişlerin ve çıkıntının dibinde kir
    bant = np.zeros(len(X), np.float32)
    for z_, ge_, gu_ in ((2.92, 0.05, 0.5), (2.5, 0.04, 0.6), (1.9, 0.05, 0.4), (1.0, 0.04, 0.7), (0.9, 0.04, 0.6), (0.5, 0.04, 0.5), (0.05, 0.05, 0.6), (-0.42, 0.04, 0.6), (-0.8, 0.05, 0.5), (-1.4, 0.05, 0.6), (-1.85, 0.05, 0.4), (-2.27, 0.05, 0.7), (-2.7, 0.04, 0.4), (-3.07, 0.05, 0.6), (-3.95, 0.05, 0.6),
                         (-4.42, 0.05, 0.5), (-5.06, 0.05, 0.8), (-5.45, 0.05, 0.7), (-5.75, 0.05, 0.8), (-6.08, 0.05, 0.7)):
        bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
    bant = bant * (0.2 + 0.8 * onb) * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1)) * (1 - 0.8 * boyl)
    K = K * (1 - (0.30 * bant)[:, None] * np.array([0.88, 1.0, 1.16], np.float32))
    uzn = dis * (NY > 0.4) * np.clip((3.05 - Z) / 0.1, 0, 1) * np.clip((Z + 3.05) / 0.1, 0, 1) * np.exp(-((A - 0.352) / 0.028) ** 2)
    boya(np.clip(0.42 * uzn * (0.2 + 1.2 * n_or), 0, 0.5) * (1 - 0.7 * boyl), lin(0x5F523E)[None])
    boya(np.clip(0.36 * dis * (NY > 0.4) * np.exp(-((A - 0.075) / 0.045) ** 2) * np.clip((4.3 - Z) / 0.3, 0, 1) * (0.3 + 1.0 * n_or), 0, 0.5) * (1 - 0.7 * boyl), lin(0x57503F)[None])
    # Karın: silme bulutları, yağ ve hidrolik izleri (takım yuvalarının ardında), hepsi geriye akar
    s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
    altm = gvd * np.clip((f4_ara(Z, [(9, -0.30), (3, -0.30), (1, -0.32), (-3, -0.25), (-6.2, 0.10)]) - Y) / 0.28, 0, 1)
    boya(altm * (0.12 + 0.30 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyl) * (1 - 0.9 * ISR), lin(0x5C564E)[None])
    yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
    for z0_, w0_, b_, gu_ in ((5.32, 0.20, 1.5, 0.40), (3.82, 0.22, 1.3, 0.45), (-0.78, 0.55, 1.6, 0.55), (-3.72, 0.40, 1.6, 0.45), (0.86, 0.5, 0.7, 0.35)):
        ge = z0_ - Z
        boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3A3026)[None])
    # Top oluğunun çevresinde ve ardında barut isi
    ge = 5.86 - Z
    ey_ = -0.285 - 0.05 * np.clip(ge, 0, 3)
    q = np.clip(1.25 - np.abs(Y - ey_ - 0.03) / (0.105 + 0.05 * np.clip(ge, 0, 1.6)), 0, 1) * np.clip((ge + 0.35) / 0.35, 0, 1) * np.clip(1 - ge / 2.0, 0, 1) * dis * (X > 0) * (np.abs(NX) > 0.2)
    boya(np.clip(q * 0.80 * (0.5 + 1.1 * (fbm(Y * 24 + 3, Z * 0.9 + 4, Z * 0 + 1, 3).astype(np.float32) - 0.3)), 0, 0.7), lin(0x3A342C)[None])
    # Kanadın üstü: menteşe çizgilerinin yanında gri kir, uçuş yönünde ince izler; kökte basılan yer
    s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
    iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
    K = K * (1 - (0.045 * iz3 * (kan | yat))[:, None] * np.array([0.85, 1.0, 1.25], np.float32))
    mf_, ms_ = (w_xc - 0.718) * f4_ve(A), (w_xc - 0.15) * f4_ve(A)
    boya(kanU * np.clip((0.36 * np.exp(-(np.abs(mf_ - 0.02) / 0.05) ** 1.3) + 0.20 * np.exp(-(np.abs(ms_ - 0.012) / 0.03) ** 1.3)) * (0.25 + 1.2 * np.clip((0.6 * n_or + 0.4 * n_in - 0.3) / 0.35, 0, 1)), 0, 0.5) * (A < 3.21), lin(0x72695A)[None])
    boya(kanU * 0.26 * np.clip(mf_ / 0.02, 0, 1) * np.clip(1 - mf_ / 0.30, 0, 1) * np.clip((fbm(A * 26 + 7 * YAN, Z * 0.7, Z * 0 + 29, 3).astype(np.float32) - 0.50) / 0.12, 0, 1), lin(0x7F7055)[None])
    boya(kanU * 0.22 * (A < 1.45) * np.clip((g_((3.1, 3.1, 2.2), 33) - 0.46) / 0.2, 0, 1), lin(0x8C8878)[None])
    boya(kanA * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.16, lin(0x6E675B)[None])
    # Dikey kuyruk: yatık kir izleri, dibinde sarı leke; dümende yatay sürüntüler
    kd2 = dik * np.clip((fbm((Z + 0.75 * Y) * 9, Y * 1.1, Z * 0 + 11, 3).astype(np.float32) - 0.44) / 0.2, 0, 1)
    K = K * (1 - (0.09 * kd2)[:, None] * np.array([0.8, 0.97, 1.28], np.float32))
    boya(dik * 0.30 * np.clip((1.12 - Y) / 0.16, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1), lin(0x6E6148)[None])
    boya(dum_ * 0.26 * np.clip((fbm(Z * 1.1 + 2, Y * 22 + 3 * YAN, Z * 0 + 21, 3).astype(np.float32) - 0.5) / 0.14, 0, 1), lin(0x6B614F)[None])
    # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
    cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
    K *= (1 + 0.13 * cx_ * (1 - MAVI))[:, None]
    # Dökülme: boyalı yerin kenarında ve perçinlerde altındaki metal görünür
    hx_ = g_((30, 30, 30), 5)
    bay_ = dik & (np.abs(Y - 1.9925) < 0.142) & (np.abs(Z + 5.967) < 0.225)  # bayrak yeni boyalı: dökülmez
    dok = ~bay_ * boyl * (hx_ > 0.86 + 0.05 * ISR - 0.07 * np.clip(cv * 1.4, 0, 1) - 0.05 * np.clip(ken, 0, 1)) * ~yat * (1 - 0.8 * kanU) * ~(aral | arl)
    boya(dok * 0.8, lin(0xA9A8A4) * (1 + 0.2 * b2)[:, None])
    BOY = BOY * (1 - dok)

    # Boya payı (gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar): dikey kuyruk vernikli, yarı metal
    PAY1 = np.clip(BOY, 0, 1)
    # Gövde matlaşmış gümüş: yarı metal, yarı boya gibi yansıtır; yalnız frenin üstündeki kuşak ve motorun çevresi metal kalır
    gm_ = 0.605 + 0.05 * np.clip(b1, -1, 1) - 0.045 * ark - 0.17 * kusak + 0.10 * ark * np.clip(ince * 2, 0, 1)
    PAY1 = np.maximum(PAY1, np.where(dik, np.where(ort_k, 0.80, np.where(uc_ | ayak, 0.70, 0.60)), np.where(vent, 0.70, np.where(kanA, 0.60, np.where(kapo, 0.64, np.where(gvd, gm_, 0))))))
    PAY1 = np.maximum(PAY1, np.clip(0.55 * sm_ * gvd + 0.5 * bant + 0.4 * altm * yg_ + 0.35 * iz1, 0, 0.55))  # kir metalin parlamasını örter
    PAY1 = np.where(ic_h, 0.62, PAY1)
    KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.35 * iz1 + 0.5 * np.clip(halo * 2.2, 0, 1) * lek, 0, 1)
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
    # ---- Parlaklık: yıpranmış metal: cila levhadan levhaya ve bulut bulut değişir; frenin üstündeki kuşak ve arka gövde en parlak, kirli yer mat
    g1 = 0.62 + 0.16 * (hr_ - 0.5) + 0.20 * b1 + 0.12 * b2 + onb * (0.05 * (hk_ - 0.5) + 0.10 * cz)
    g1 = np.where(ark > 0.5, 0.65 + 0.16 * (hr_ - 0.5) + 0.18 * b1 + 0.12 * b2 + 0.18 * ince, g1)
    g1 = g1 + 0.13 * kusak
    g1 = np.where(dik, 0.46 + 0.16 * b1 + 0.12 * b2, np.where(kanA, 0.60 + 0.18 * b1 + 0.12 * b2 + 0.12 * w_iz, g1))
    g1 = np.where(vent, 0.45, g1)
    g1 = g1 * (1 - 0.40 * KIR1)
    bp_ = np.where(yat, 0.44, np.where(kan, 0.50, np.where(rad_ > 0.5, 0.50, 0.42))) + 0.16 * b1 + 0.12 * (n_or - 0.5) + 0.05 * (n_in - 0.5)
    bp_ = np.where(kara > 0.5, 0.40 + 0.12 * (n_or - 0.5) + 0.1 * b1, bp_)
    bp_ = np.where(kutu, 0.34 + 0.12 * (n_or - 0.5), bp_)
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
