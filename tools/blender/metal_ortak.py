# Çıplak metal jetlerin ortak doku adımları (2026-12-30; MiG-19'un onaylanan reçetesinden, ozel_mig19.py). Uçağın kendi dosyası (ozel_mig17.py…)
# tablolarını (MO) kurar, bu dosyayı çalıştırır (ortak()), sonra dikişlerini ve boyasını yazar. Adımlar doku.py'nin ADIM sırasıyla.
#   MO['kes']: gövde kesitleri [z, yarı en, üst, alt]; MO['cy']: kesitin ortası [z, y]; MO['kol']: çerçeve aralığı (m)
#   MO['parca']: gövdeye kaynaklı öbeklerin numarası [(no, kutu ölçütü)]: 11 kanat, 12 dikey kuyruk, 13 kuyruk eteği ya da sırt borusu, 14 çit,
#     15 yatay kuyruk, 16 karın yüzgeci, 17 top kaportası, 18 boru ve direk, 20 kokpit çerçeveleri, 23 kanat kökü, 24 ve 25 küçük parçalar; kabuk 10
#   MO['kabuk'] (isteğe bağlı): gövde kabuğunun kutu ölçütü; MO['frenkanat']: hava freni kanadın üstünde, kanatla aynı boyada
#   MO['kabuk_ek'] (isteğe bağlı): ayrı duran öteki gövde kabuklarının kutu ölçütleri (ayrı burun, hava ağzı kaportası); MO['disyuz'](yüz merkezi, normal, kabuk no):
#     çok kabuklu gövdenin dış yüzü (0 ana kabuk, 1… kabuk_ek sırası)
#   MO['bolme']: öbeğin bir bölümünü başka parçaya ayırır [(no, yüz merkezi, normal ve numaradan maske)]
#   MO['govz'], MO['bol']: dış kabuğun arka sınırı, öne ve arkaya bölündüğü z'ler; MO['cift']: aynadaki eşinin dokusunu paylaşan eklemler
#   MO['ic'](X, Y, Z, NX, NY): kabuğun içi (hava ağzı, lüle)
#   MO['tup'] (isteğe bağlı): kanattaki motor kaportaları, bir yandakiler [dict(kes=[z, yarı en, üst, alt], cx=[z, |x|], bol=(z…))]; öbek numarası 22.
#     Yüzleri MD (dış yan), MC (gövdeye bakan yan), MY (ikisi), MT (sırt, |x|), MB (karın, |x|), MG (bütün çevre)
#   MO['ekyuz'](m, X, Y, Z, NX, NY, NZ, P, Yuz) (isteğe bağlı): uçağın kendi ek yüzleri {ad: Yuz}
#   KATMAN['parlak'] (tarif boyarken): parlaklık çarpanı, ör. radarın mat burun konisi
#   MO['boya_parlak'] (isteğe bağlı): boyanın parlaklığı (yoksa 0,38; bkz. boya_ortak.py)
#   MO['cilali'] (isteğe bağlı): uçağın boyası oyunda 'gloss' ise True; _aos'un mavisi o zaman çıplak metali işaretler

def mo_kes(q, i):
    # Kesit tablosunun i. sütunu
    return np.interp(q, [r[0] for r in MO['kes'][::-1]], [r[i] for r in MO['kes'][::-1]])


def mo_ara(q, pts):
    # Kırık çizgi: q'ya göre ikinci değer (sıra fark etmez)
    pts = sorted(pts)
    return np.interp(q, [p[0] for p in pts], [p[1] for p in pts])


def mo_cy(q):
    # Gövde kesitinin ortası (y)
    return mo_ara(q, MO['cy'])


def mo_tup(a, q):
    # Motor kaportası: noktaya en yakın kaportanın ekseni (|x|), kesitinin ortası (y), yarı eni ve yarı yüksekliği
    en, out = None, None
    for t_ in MO['tup']:
        cx_ = mo_ara(q, t_['cx'])
        w_, u_, l_ = (mo_ara(q, [(r[0], r[i]) for r in t_['kes']]) for i in (1, 2, 3))
        d_, y_ = np.abs(a - cx_), (cx_, (u_ + l_) / 2, w_, (u_ - l_) / 2)
        out = y_ if out is None else tuple(np.where(d_ < en, n_, e_) for n_, e_ in zip(y_, out))
        en = d_ if en is None else np.minimum(en, d_)
    return out

if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, paketlemeden önce): gövde kabuğu altı parçaya bölünüp silindir gibi açılır,
    # görünmeyen yüzler küçülür, gövde ve dikey kuyruk en ince pikseli alır. Sağdaki yatay kuyruk ve takım kapakları soldakinin
    # dokusunu paylaşır (üstlerinde yazı yok)
    from bpy_extras import mesh_utils
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bpy.ops.object.mode_set(mode='OBJECT')

    def mo_yuz(me):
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

    def mo_parcalar(tri, nv):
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

    MOY = {o.name: mo_yuz(o.data) for o in objs}
    hepsi = np.concatenate([MOY[o.name][0] for o in objs if not o.name.startswith(('j:kapak', 'j:takim'))]).reshape(-1, 3)
    agac = BVHTree.FromPolygons([tuple(v) for v in hepsi], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(hepsi) // 3)])
    # Açıklık: yüzün dört noktasından yarım küreye ışınlar; 1,5 m içinde hiçbir yere kaçamayan yüz başka parçanın içindedir
    gd = [Vector((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))) for i in range(40) for h, a in [(1 - 2 * (i + 0.5) / 40, i * 2.399963)]]

    def mo_acik(P, nn):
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
        P, c, nn, A, tri = MOY[o.name]
        axc = np.abs(c[:, 0])
        acik = mo_acik(P, nn)
        sinif = np.zeros(len(A), np.int64)  # aynı smart_project adasını bölen sınıf
        if o.name == 'solid':
            pk_ = mo_parcalar(tri, len(me.vertices))
            idler = np.unique(pk_)
            alan = np.array([A[pk_ == i].sum() for i in idler])
            if MO.get('kabuk'):  # en büyük öbek kabuk değilse (kanadı tek parça, kısa gövdeli uçak): kutu ölçütüne uyanların en büyüğü
                alan = alan * np.array([bool(MO['kabuk'](*(f9_(P[pk_ == i][..., a9_] if a9_ else np.abs(P[pk_ == i][..., 0])) for a9_ in range(3) for f9_ in (np.min, np.max)))) for i in idler])
            kab = pk_ == idler[np.argmax(alan)]
            ekn_ = np.zeros(len(A), np.int64)
            for n9_, olc_ in enumerate(MO.get('kabuk_ek', ()), 1):
                for i in idler:
                    f_ = pk_ == i
                    if olc_(*(f9_(P[f_][..., a9_] if a9_ else np.abs(P[f_][..., 0])) for a9_ in range(3) for f9_ in (np.min, np.max))):
                        kab, ekn_ = kab | f_, np.where(f_, n9_, ekn_)
            prc = np.full(len(A), 25, np.int64)
            for i in idler:
                f_ = pk_ == i
                q_ = P[f_]
                x0_, x1_ = np.abs(q_[..., 0]).min(), np.abs(q_[..., 0]).max()
                y0_, y1_, z0_, z1_ = q_[..., 1].min(), q_[..., 1].max(), q_[..., 2].min(), q_[..., 2].max()
                t_ = 10 if kab[f_][0] else next((no_ for no_, olc_ in MO['parca'] if olc_(x0_, x1_, y0_, y1_, z0_, z1_)), 25)
                prc[f_] = t_
            for no_, olc_ in MO.get('bolme', ()):  # kaynaklı öbeğin bir bölümü başka parça sayılır (ör. kuyrukla tek parça sırt borusu)
                prc[olc_(c, nn, prc)] = no_
            for t_ in np.unique(prc):
                f_ = prc == t_
                print('PARCA', t_, 'öbek', len(np.unique(pk_[f_])), 'yüz', int(f_.sum()), 'alan', round(float(A[f_].sum()), 2), 'z', round(float(P[f_][..., 2].min()), 2), round(float(P[f_][..., 2].max()), 2))
            # Kabuğun dış yüzü: burun, orta, arka (MO['bol'] kesitlerinden) ve sol, sağ yarı; dudağın içi, lülelerin içi ve aradaki kamalar kendi adalarında
            d_ = (nn[:, 0] * c[:, 0] + nn[:, 1] * c[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1]), 1e-6)
            r_ = np.hypot(c[:, 0], c[:, 1]) / np.maximum(np.hypot(mo_kes(c[:, 2], 1) * c[:, 0], np.where(c[:, 1] > 0, mo_kes(c[:, 2], 2), -mo_kes(c[:, 2], 3)) * c[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1]), 1e-6), 1e-6)
            gv = kab & (MO['disyuz'](c, nn, ekn_) if MO.get('disyuz') else (d_ > 0.12) & (c[:, 2] > MO['govz']) & (r_ > 0.8))
            sol_ = c[:, 0] > 0
            bol = np.where(c[:, 2] > MO['bol'][0], 0, np.where(c[:, 2] < MO['bol'][1], 2, 1))
            harita = np.where(gv, 1 + 1 * ~sol_ + 10 * bol + 400 * ekn_, 0)
            tuv = np.zeros(len(A), bool)
            if MO.get('tup'):
                # Motor kaportalarının dış yüzü de gövde gibi: dış ve iç yarı, boyuna bölünmüş adalar
                cx_, cy_, tw_, th_ = mo_tup(axc, c[:, 2])
                xl_, yl_ = axc - cx_, c[:, 1] - cy_
                hy_ = np.maximum(np.hypot(xl_, yl_), 1e-6)
                tuv = (prc == 22) & ((nn[:, 0] * np.sign(c[:, 0]) * xl_ + nn[:, 1] * yl_) / hy_ > 0.12) & (np.hypot(xl_ / tw_, yl_ / th_) > 0.8)
                harita = np.where(tuv, 300 + 10 * np.searchsorted(sorted(MO['tup'][0]['bol']), c[:, 2]) + 2 * (xl_ > 0) + sol_, harita)
                gv = gv | tuv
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
            for k_, v_ in MO.get('ag', {}).items():
                ag[prc == k_] = v_
            ag = np.where(gv, np.where(tuv, MO.get('ag', {}).get('tup', 0.98), np.where(bol == 0, 1.12, 1.05)), np.where(kab, 0.62, ag))
            ag = np.where((prc == 11) & (nn[:, 1] <= 0), 0.76, ag)
        elif o.name.startswith('j:elevator'):
            prc = np.full(len(A), 3)
            ag = np.where(nn[:, 1] > 0, 0.95, 0.70)
            sinif = (nn[:, 1] > 0) * 1
        elif o.name.startswith(('j:flap', 'j:aileron') + (('j:airbrake',) if MO.get('frenkanat') else ())):  # frenkanat: fren kanadın üstünde, kanat gibi boyanır
            prc = np.full(len(A), 6 if 'flap' in o.name else 2)
            ag = np.where(nn[:, 1] > 0, 1.0, 0.76)
            sinif = (nn[:, 1] > 0) * 1
        else:
            prc = np.full(len(A), 4 if o.name.startswith('j:rudder') else 35 if 'airbrake' in o.name else 30 if 'takim' in o.name else 34 if o.name.endswith('N') else 32 if '2' in o.name else 33)
            ag = np.full(len(A), 1.08 if o.name.startswith('j:rudder') else 0.85)
            if 'airbrake' in o.name:
                sinif = (nn[:, 0] * np.sign(c[:, 0].mean()) > 0.2) * 1
                ag = np.where(sinif > 0, 1.05, 0.5)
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

    def mo_paketle(adalar, G=1024, pay=1.0, tur=4):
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
    MO_CIFT = MO['cift']
    MOU, MOA = {}, []
    for o in objs:
        uv = np.empty(len(o.data.loops) * 2, np.float32)
        o.data.uv_layers.active.data.foreach_get('uv', uv)
        MOU[o.name] = uv.reshape(-1, 3, 2)
        if o.name not in MO_CIFT:
            MOA += [(o.name, np.array(a_)) for a_ in mesh_utils.mesh_linked_uv_islands(o.data)]
    print('ADA', len(MOA))
    for (ad_, ada), q in zip(MOA, mo_paketle([MOU[a_][i_].astype(np.float64) for a_, i_ in MOA])):
        MOU[ad_][ada] = q
    for sag_, l_ in MO_CIFT.items():
        # Aynadaki eşinin köşeleri; bire bir eşi olmayan yüz en yakın yüzün köşelerini alır
        PL, PR, uvl, uvr = MOY[l_][0], MOY[sag_][0] * [-1, 1, 1], MOU[l_], MOU[sag_]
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
        o.data.uv_layers.active.data.foreach_set('uv', MOU[o.name].reshape(-1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
# doku.py saklı haritalarını bu satırın üstündeki yerleşime göre tanır: bölge, dikiş ve boya değişince konumlar yeniden pişmez
if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar uçağın dosyasında gerçek yerlerinde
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
            # Perçin ya da vida başı: a boyuna, d enine uzaklık (MO['percin']: büyük uçakta piksel perçinden iri, izi o oranda soluk)
            q = np.sqrt(a * a + d * d) / r
            k_p = MO.get('percin', 1.0)
            self.h[j] = np.minimum(self.h[j], -0.00016 * RG * k * k_p * np.clip(1 - q, 0, 1))
            self.p[j] = np.maximum(self.p[j], kir * k_p * np.clip((1.55 if k > 1.4 else 1.35) - q, 0, 1))

        def cizgi(self, pts, k=1.0, gen=1.0, per=0, offs=(-0.017, 0.017), vida=0, voff=(0.0,), vr=0.0062, kir=1.0, cek=None):
            # k: dikişin derinliği, per: sık perçin aralığı, vida: iri vida aralığı (vr yarıçap), cek: iki yandaki sığ çukur
            cek = (1.0 if per or vida else 0.0) if cek is None else cek
            for a, b in zip(pts[:-1], pts[1:]):
                if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-6:
                    continue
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
    mo_le = lambda a: np.interp(a, WR[:, 0], WR[:, 2])  # kanadın hücum kenarı (z) ve veteri
    mo_ve = lambda a: np.interp(a, WR[:, 0], WR[:, 3])
    mo_kz = lambda a, t: float(mo_le(a) - t * mo_ve(a))  # veter oranından z
    mo_tz = lambda a, t: float(np.interp(a, TR[:, 0], TR[:, 2]) - t * np.interp(a, TR[:, 0], TR[:, 3]))
    def bolgeler(X, Y, Z, NX, NY, NZ_, P_):
        """Uçağın yüzeyleri, 'uv' adımının yüzlere yazdığı parça numarasından."""
        m = {ad: np.isin(P_, no) for ad, no in (('kan', (11, 2, 6)), ('dik', (12, 4)), ('sirt', (13,)), ('cit', (14,)), ('yat', (3, 15)), ('vent', (16,)), ('topk', (17, 19)), ('boru', (18, 21)), ('cam', (20,)),
                                                ('kok', (23,)), ('ufak', (24, 25)), ('gov', (10,)), ('kapa', (30,)), ('kapo', (32,)), ('kapy', (33,)), ('kapn', (34,)), ('fren', (35,)))}
        m['kapak'] = m['kapa'] | m['kapo'] | m['kapy'] | m['kapn']
        m['mot'] = (P_ == 22) if MO.get('tup') else np.zeros(np.shape(P_), bool)
        m['ic'] = m['gov'] & MO['ic'](X, Y, Z, NX, NY)
        return m

    def yuzler(X, Y, Z, NX, NY, NZ_, P_, m):
        """YL/YR gövdenin yanları, GL/GR bütün çevresi (çerçeveler), T sırt, B karın, HL/HR kuyruk eteğinin ya da sırt borusunun yanları, HT üstü, EL/ER çitler,
        DL/DR dikey kuyruk, V karın yüzgeci, C kokpit çerçeveleri, R kanat kökü, WL/WR kanadın üstü, WA altı, SL/SR yatay kuyruğun üstü, SA altı, A hava freni; O, P, Q, N takım kapakları."""
        A = np.abs(X)
        cev = np.arctan2(Y - mo_cy(Z), A) * np.maximum((mo_kes(Z, 1) + (mo_kes(Z, 2) - mo_kes(Z, 3)) / 2) / 2, 0.1)
        dis = m['gov'] & ~m['ic']
        out = {}
        for ad, t in (('L', X > 0), ('R', X < 0)):
            out['Y' + ad] = Yuz(dis & t & (np.abs(NX) > 0.22), Z, Y, NX, cev)
            out['G' + ad] = Yuz(dis & t, Z, Y, None, cev)
            out['H' + ad] = Yuz(m['sirt'] & t & (np.abs(NX) > 0.25), Z, Y, NX)
            out['C' + ad] = Yuz(m['cam'] & t & (np.abs(NX) > 0.2), Z, Y, NX)
            out['E' + ad] = Yuz(m['cit'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['D' + ad] = Yuz(m['dik'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['A' + ad] = Yuz(m['fren'] & t & (np.abs(NX) > 0.4), Z, Y, NX)
            out['R' + ad] = Yuz(m['kok'] & t, Z, Y, None)
            out['W' + ad] = Yuz(m['kan'] & t & (NY > 0.03), Z, A, NY)
            out['S' + ad] = Yuz(m['yat'] & t & (NY > 0.03), Z, A, NY)
        out['T'], out['B'] = Yuz(dis & (NY > 0.2), Z, X, NY), Yuz(dis & (NY < -0.25), Z, X, NY)
        out['HT'], out['C'] = Yuz(m['sirt'] & (NY > 0.25), Z, X, NY), Yuz(m['cam'], Z, X, None)
        out['WA'], out['SA'] = Yuz(m['kan'] & (NY < -0.03), Z, A, NY), Yuz(m['yat'] & (NY < -0.03), Z, A, NY)
        out['V'] = Yuz(m['vent'] & (np.abs(NX) > 0.4), Z, Y, NX)
        out['O'], out['P'] = Yuz(m['kapa'] & (np.abs(NX) > 0.4), Z, Y, NX), Yuz(m['kapo'], Z, Y, None)
        out['Q'], out['N'] = Yuz(m['kapy'] & (np.abs(NX) > 0.4), Z, Y, NX), Yuz(m['kapn'] & (np.abs(NX) > 0.4), Z, Y, NX)
        if MO.get('tup'):
            cx_, cy_, tw_, th_ = mo_tup(A, Z)
            xl_ = A - cx_
            cem = np.arctan2(Y - cy_, np.abs(xl_)) * np.maximum((tw_ + th_) / 2, 0.1)
            for ad, t in (('L', X > 0), ('R', X < 0)):
                out['MD' + ad], out['MC' + ad] = (Yuz(m['mot'] & t & k_ & (np.abs(NX) > 0.22), Z, Y, NX, cem) for k_ in (xl_ > 0, xl_ < 0))
                out['MG' + ad] = Yuz(m['mot'] & t, Z, Y, None, cem)
                out['MT' + ad], out['MB' + ad] = Yuz(m['mot'] & t & (NY > 0.2), Z, A, NY), Yuz(m['mot'] & t & (NY < -0.25), Z, A, NY)
        if MO.get('ekyuz'):
            out.update(MO['ekyuz'](m, X, Y, Z, NX, NY, NZ_, P_, Yuz))
        return out

    def yuz_(ad):
        return {**{k_: (k_ + 'L', k_ + 'R') for k_ in ('Y', 'G', 'D', 'H', 'E', 'A', 'W', 'S', 'R', 'MD', 'MC', 'MG', 'MT', 'MB')}, 'MY': ('MDL', 'MDR', 'MCL', 'MCR'),
                'CC': ('CL', 'CR'), 'WW': ('WL', 'WR', 'WA'), 'SS': ('SL', 'SR', 'SA')}.get(ad, (ad,))

    # doku.py'nin genel maskeleri kendi bölgelerimizden
    mo_m = bolgeler(x, y, z, nx, ny, nz, PARCA)
    tailplane = np.zeros_like(solid)
    fin = mo_m['dik'] & solid
    wing[...] = mo_m['kan'] & solid
    fus = solid & ~fin & ~wing
    del mo_m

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

    MO_NOK, MO_VID, MO_KVD = [], [], []  # boyada da koyu duran vidalar: tek tek, çizgi boyunca, kapak çevresinde

    def nok_(yuz, pts, r=0.0065, guc=0.6, kir=1.0):
        for z_, v_ in pts:
            c_(yuz, [(z_ + 0.016, v_), (z_ - 0.016, v_)], k=0, vida=0.032, vr=r, kir=kir, cek=0.0)
            MO_NOK.append((yuz, z_, v_, r, guc))

    def vid_(yuz, pts, adim=0.057, r=0.0065, guc=0.5, k=0, cek=0.25, voff=(0.0,), **kw):
        # Çizgi boyunca iri vidalar
        c_(yuz, pts, k=k, vida=adim, vr=r, cek=cek, voff=voff, **kw)
        for o_ in voff:
            MO_VID.append((yuz, pts, adim, r, guc, o_))

    def kvd_(yuz, sk, ton=0.0, vida=0.05, ic=0.018, vr=0.0062, guc=0.5, **k):
        # Çevresi vidalı kapak
        kap(yuz, sk, ton, vida=vida, ic=ic, vr=vr, **k)
        MO_KVD.append((yuz, sk, vida, ic, vr, guc))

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

    def isle():
        """Uçağın dosyasında yazılan dikişleri, perçinleri ve kapakları yükseklik ve dikiş haritalarına işler."""
        global H, PER, CEK, KEN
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
        # Yuvarlak başlı perçin (KUBBE: başın yüksekliği, m; yoksa perçinler gömme): baş gövdeden çıkar
        kub_ = globals().get('KUBBE', 0)
        k4 = np.zeros(len(ci4), np.float32) if kub_ else None
        for yz_, pts_, k_ in CIZ if kub_ else ():
            vd_, vr_ = k_.get('vida', 0), k_.get('vr', 0.0062)
            if not vd_ or vr_ < 0.003 or vr_ > 0.0068:
                continue
            for ad_ in yuz_(yz_):
                a_ = Y4[ad_]
                for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                    if math.hypot(p0_[0] - p1_[0], p0_[1] - p1_[1]) < 1e-6:
                        continue
                    j, d, al, m = a_.dogru(p0_, p1_, pay=0.03)
                    for o_ in k_.get('voff', (0.0,)):
                        q_ = np.hypot(np.mod(al, vd_) - vd_ / 2, np.where(m, d - o_, 9)) / vr_
                        k4[a_.i[j]] = np.maximum(k4[a_.i[j]], np.sqrt(np.clip(1 - q_ * q_, 0, 1)))
        h4, g4, c4, p4, b4, e4 = (np.zeros(len(ci4), np.float32) for _ in range(6))
        for a_ in Y4.values():
            h4[a_.i], g4[a_.i] = np.minimum(h4[a_.i], a_.h), np.minimum(g4[a_.i], a_.g)
            c4[a_.i], p4[a_.i] = np.maximum(c4[a_.i], a_.c), np.maximum(p4[a_.i], a_.p)
            b4[a_.i], e4[a_.i] = np.maximum(b4[a_.i], a_.b), np.maximum(e4[a_.i], a_.e)
        del Y4
        # İnce kaplama çerçeveler arasında hafif dalgalı: parlama düz plastik gibi kaymasın; motorun çevresindeki ince çelik daha çok
        ds_ = m4['gov'] & (d4[2] < -2.857)
        h4 += g4 + b4 + ((0.0010 + 0.0011 * ds_) * (fbm(d4[0] * 2.6, d4[1] * 2.6, d4[2] * 2.6, 2) - 0.5)).astype(np.float32) * ~(m4['kan'] | m4['yat'])
        if kub_:
            h4 += (kub_ + 0.00026 * RG) * k4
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
    gov, ic_h, sirt, dik, vent, kan, yat, cit, kapak, cam, topk, boru, kok, ufak, fren = (M[a_] for a_ in ('gov', 'ic', 'sirt', 'dik', 'vent', 'kan', 'yat', 'cit', 'kapak', 'cam', 'topk', 'boru', 'kok', 'ufak', 'fren'))
    kapn, kapo, kapa, kapy = M['kapn'], M['kapo'], M['kapa'], M['kapy']
    mot = M['mot']
    TUX = A - mo_tup(A, Z)[0] if MO.get('tup') else 0 * A  # motor ekseninden dışa uzaklık
    ust = NY > 0
    dis = gov & ~ic_h
    gvd = dis | sirt | kapak | vent | topk | boru | cam | kok | ufak | fren | mot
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
        def is_(b_, e_):
            r_ = renk[b_:e_] if np.ndim(renk) == 2 and len(renk) == len(K) else renk
            K[b_:e_] = K[b_:e_] * (1 - m[b_:e_, None]) + r_ * m[b_:e_, None]
        satirlar(is_, len(K))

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

    # ================================================================ Çıplak metalin ortak adımları. Uçağın dosyası sırayla çağırır:
    # taban_metal, parça tonları, kanat_metal, yatay_metal, kuyruk_metal, (kendi boyası), vidalar, dikis_kiri, bulasik, sizinti…, cikti
    KOYU = lin(0x2A2927)
    KATMAN = {'celik': np.zeros(len(X), np.float32), 'kirli': np.zeros(len(X), np.float32), 'mat': np.zeros(len(X), np.float32), 'parlak': np.ones(len(X), np.float32)}
    VDK = lin(0x302D28)[None]
    ARALIK = np.zeros(len(X), bool)
    ARMA = np.zeros(len(X), bool)
    SURTUK = np.zeros(len(X), np.float32)

    def ton(c_9, a_9=0.15, b_9=0.12, k_9=0.12):
        # Bulut bulut tonlu düz metal rengi
        return lin(c_9) * (1 + a_9 * b1 + b_9 * b2 + k_9 * kol3)[:, None]

    def parca_ton(m, c_9, *k_):
        global K
        K = np.where(m[:, None], ton(c_9, *k_), K)

    def taban_metal(renkler, onb_, onk_, cer_, cizgi_, dikey=0.17):
        """Gövdenin çıplak metali: levha başına alaşım tonu (sınırlar gerçek dikişlerde: cer_ çerçeve z'leri, cizgi_ boyuna dikişler [z, y]), çerçeve
        aralığınca belli belirsiz kolon farkı. onb_ [z, güç]: gövdeyi saran dikey haddeleme izlerinin gücü, onk_: akıntının ona oranı."""
        global K, onb, onk, hr_, hk_, iz1, yn_, kol3
        kol3 = fbm(Z * 6.0 + 2, Y * 0.8, YAN * 3 + 4, 3).astype(np.float32) - 0.5
        iz_ = np.searchsorted(sorted(cer_), Z)
        karin = NY < -0.72
        iy_ = sum((Y > mo_ara(Z, c_9)).astype(np.int64) for c_9 in cizgi_) + (len(cizgi_) + 1) * karin
        yn_ = np.where(karin, 0, YAN).astype(np.int64)
        h_, hr_ = hash3(iz_ + 17, iy_ + 3, yn_ + 5).astype(np.float32), hash3(iz_ + 217, iy_ + 13, yn_ + 25).astype(np.float32)
        hk_ = hash3(np.floor(Z / MO.get('kol', 0.13)).astype(np.int64) + 90, iy_ + 7, yn_ + 3).astype(np.float32)
        onb = mo_ara(Z, onb_).astype(np.float32)
        onk = onb * mo_ara(Z, onk_).astype(np.float32)
        K = renk_(Z, renkler)
        K = K * (1 + 0.12 * (h_ - 0.5) + 0.12 * b1 + 0.09 * b2 + onk * (0.06 * (hk_ - 0.5) + 0.06 * cz + 0.24 * kol))[:, None]
        K = K * (1 + (0.035 * (hr_ - 0.45) + 0.04 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
        # Dikey izler sütun sütun koyulaşır: yağmur ve elle silme
        iz1 = np.clip((fbm(Z * 11.5 + 9 * YAN, Y * 0.7 + 2, Z * 0 + 14, 3).astype(np.float32) - 0.47) / 0.17, 0, 1) * np.clip(1.3 - np.abs(NY) * 1.2, 0, 1)
        iz1 = iz1 * np.clip((g_((0.9, 1.4, 0.8), 71) - 0.36) / 0.24, 0, 1) * (dis | mot)
        boya(dikey * onk * iz1, lin(0x85796A)[None])

    def tup_metal(renkler, onb_, cer_, cizgi_):
        """Motor kaportalarının çıplak metali (taban_metal'den sonra): levha başına ton (cer_ çerçeve z'leri, cizgi_ boyuna dikişler [z, y]), dışta ve içte ayrı;
        onb_ [z, güç]: kirin ve akıntının gücü."""
        global K, onb, onk, hr_
        iz_ = np.searchsorted(sorted(cer_), Z)
        iy_ = sum((Y > mo_ara(Z, c_9)).astype(np.int64) for c_9 in cizgi_)
        yn2 = (2 * YAN + (TUX > 0)).astype(np.int64)
        h_, h2 = hash3(iz_ + 517, iy_ + 23, yn2 + 45).astype(np.float32), hash3(iz_ + 617, iy_ + 33, yn2 + 55).astype(np.float32)
        ob_ = mo_ara(Z, onb_).astype(np.float32)
        onb, onk, hr_ = np.where(mot, ob_, onb), np.where(mot, 0.6 * ob_, onk), np.where(mot, h2, hr_)
        k_9 = renk_(Z, renkler) * (1 + 0.13 * (h_ - 0.5) + 0.12 * b1 + 0.09 * b2 + onk * (0.06 * cz + 0.24 * kol))[:, None]
        k_9 = k_9 * (1 + (0.035 * (h2 - 0.45) + 0.04 * b2)[:, None] * np.array([1, 0.15, -1.2], np.float32))
        K = np.where(mot[:, None], k_9, K)
        boya(0.15 * onk * iz1 * mot, lin(0x85796A)[None])

    def is_lekesi(yer, rz_, ry_, z0_, y0_, renk, guc, tohum=0.0, m=None):
        # Yayvan is ya da ısı lekesi: kenarı dağınık, içi çizgi çizgi
        lk_ = (dis if m is None else m) * np.exp(-((Z - z0_) / rz_) ** 2 - ((Y - y0_) / ry_) ** 2) * guc * 1.4 * np.clip(0.55 + 2.2 * (g_((4, 3, 5), z0_ * 7 + tohum) - 0.38), 0, 1.3)
        if yer is not None:
            lk_ = lk_ * (YAN == yer)
        lk_ = (lk_ * np.clip(0.6 + 1.1 * (fbm(Z * 24 + 3, Y * 1.2, YAN * 2 + 3, 2).astype(np.float32) - 0.35), 0.2, 1.2)).astype(np.float32)
        boya(np.clip(lk_, 0, 0.8), lin(renk) * (1 + 0.3 * (n_in - 0.5))[:, None])
        KATMAN['mat'] = np.maximum(KATMAN['mat'], np.clip(lk_, 0, 1))

    def kanat_metal(le_, te_, kir_ler, serit_, uc_x, bol_x, ust_=0xBCBEBF, alt_=0xB4B2AE):
        """Kanat: üstten hafif mavimsi, altta ılık gri; hücum kenarı şeridi (serit_ m) bir ton açık. kir_ler: kirişler [x, z] (önden arkaya)."""
        global K, w_iz, kab_, lez, arz
        lez, arz = le_(A), te_(A)
        w_s = kan & (Z > lez - serit_)
        w_i = np.where(w_s, 1, np.where(PI2 == 2, 2, np.where(PI2 == 6, 3, 4 + sum((Z < mo_ara(A, k_)).astype(np.int64) for k_ in kir_ler)))).astype(np.int64)
        w_h = hash3(w_i + 70, np.searchsorted(bol_x, A) * (w_i > 3) + 3, yn_ * 0 + 2 * ust).astype(np.float32)
        w_iz = fbm(A * 12 + 3 * YAN, Y * 3, Z * 0.6 + 0.5 * A, 3).astype(np.float32) - 0.5
        kab_ = fbm(A * 2.6 + 0.4 * Z, Z * 5.0 + 5 * A, Z * 0 + 3, 3).astype(np.float32) - 0.5  # hücum kenarına koşut yumuşak kuşaklar
        kt_ = np.where(ust[:, None], lin(ust_), lin(alt_)) * np.where(w_s, 1.05, 1)[:, None]
        kt_ = kt_ * (1 + 0.08 * (w_h - 0.5) + 0.09 * b1 + 0.08 * b2 + 0.09 * w_iz + 0.07 * kab_)[:, None] * (1 + 0.04 * b2[:, None] * np.array([1, 0, -1], np.float32))
        K = np.where(kan[:, None], kt_, K)

    def yatay_metal(le_, kiris, serit_, bol_x, ust_=0xB7BABD, alt_=0xAFAEAB):
        global K, ltz
        ltz = le_(A)
        y_s = yat & (Z > ltz - serit_)
        y_h = hash3(np.where(y_s, 9, (Z < mo_ara(A, kiris)).astype(np.int64)) + 30, np.searchsorted(bol_x, A) * ~y_s, yn_ * 0 + ust).astype(np.float32)
        ky2 = np.where(ust[:, None], lin(ust_), lin(alt_)) * np.where(y_s, 1.04, 1)[:, None]
        ky2 = ky2 * (1 + 0.07 * (y_h - 0.5) + 0.085 * b1 + 0.08 * b2 + 0.08 * w_iz + 0.06 * kab_)[:, None]
        K = np.where(yat[:, None], ky2, K)

    def kuyruk_metal(zs_, zh_, zt_, oran, b_ler, b_egim, ucu_y, on_z=None):
        """Dikey kuyruk: perçin düzeninin gözleri belli belirsiz farklı; hücum kenarı şeridi açık, dümen bir ton koyu. zs_, zh_, zt_: şeridin arkası,
        menteşe, firar kenarı (y'den z). b_ler, b_egim: öne yatık ailenin z'leri (y 0,9'da) ve eğimi; ucu_y: başlığın dikişi."""
        global K, dum_, ucu, ser_, dk1, zhY, ztY
        dum_ = PI2 == 4
        zsY, zhY, ztY = (f_(Y).astype(np.float32) for f_ in (zs_, zh_, zt_))
        fr_ = np.where(dum_, 1 + (Z - zhY) / np.minimum(ztY - zhY, -0.05), (Z - zsY) / np.minimum(zhY - zsY, -0.05))
        fa_ = np.searchsorted([0.0] + list(oran) + [1.0, 1.45, 1.75], fr_)
        fb_ = np.searchsorted(sorted(b_ler), Z - (Y - 0.9) / b_egim)
        kpz = Z > (9 if on_z is None else on_z)  # öndeki kök levhası
        f_h = hash3(np.where(kpz, 40, fa_) + 3, np.where(kpz, 1, fb_) + 5, yn_ * 0 + 9).astype(np.float32)
        ucu = dik & ~dum_ & ucu_y(Y, Z)
        ser_ = dik & ~dum_ & (Z > zsY) & ~kpz & ~ucu
        qb_ = Z - Y / b_egim
        dk1 = fbm(qb_ * 9 + 4 * YAN, Y * 0.8, Z * 0 + 6, 3).astype(np.float32) - 0.5  # öne yatık izler
        dk2 = fbm(qb_ * 24 + 2 * YAN, Y * 1.3, Z * 0 + 7, 3).astype(np.float32) - 0.5
        fm = np.where(ser_[:, None], lin(0xC6C2B9), np.where(dum_[:, None], lin(0xB9B4A9), np.where(ucu[:, None], lin(0xC3BFB6), lin(0xBFBAAF))))
        fm = fm * (1 + 0.075 * (f_h - 0.5) * ~ser_ + 0.13 * b1 + 0.10 * b2 + (0.20 * dk1 + 0.10 * dk2) * np.where(ser_ | ucu, 0.4, 1))[:, None] * (1 + (0.05 * b2 + 0.04 * dk1)[:, None] * np.array([1, 0.1, -1.1], np.float32))
        K = np.where(dik[:, None], fm, K)
        # Perçin sıralarının çukurunda tutulan boz kir ve bulut bulut lekeler; menteşe boyunca koyuluk
        kd_ = np.clip((0.55 * g_((2.4, 2.0, 2.4), 117) + 0.45 * n_or - 0.44) / 0.16, 0, 1)
        boya(dik * kd_ * np.where(ser_ | ucu, 0.04, 0.11), lin(0x7A7161)[None])
        boya(dik * 0.30 * np.exp(-(np.abs(Z - zhY + 0.004) / 0.028) ** 1.4) * np.clip(0.25 + 1.5 * (n_or - 0.3), 0, 1), lin(0x5C5445)[None])

    def koyult(oran, haric):
        # Bütün çıplak metal bir ton koyu: fotoğrafla yan yana ölçüldü (haric: boyalı ve isli yerler)
        global K
        K = np.where(haric[:, None], K, K * oran)

    def kapak_tonu():
        # Kapakların kendi tonu: aynı sac değil, kimi açık kimi koyu
        for yz_, sk_, ton_, _ in KAP:
            for ad_ in yuz_(yz_) if ton_ else ():
                j, sd, _, _ = F[ad_].sekil(sk_)
                K[F[ad_].i[j]] *= (1 + 2.2 * ton_ * orta(sd))[:, None]

    def kalip(yuz, sk, renk, mix=0.95, asn=0.5):
        # Boyalı küçük etiket: şekil + solma + altındaki metalin aşınması
        for ad_ in yuz_(yuz):
            a_ = F[ad_]
            j, sd, _, _ = a_.sekil(sk)
            i = a_.i[j]
            t_ = orta(sd) * mix * (1 - asn * asinm[i])
            bas_i(i, t_, renk * (1 + 0.14 * (n_or[i] - 0.5) + 0.08 * (n_in[i] - 0.5))[:, None])
            BOY[i] = np.maximum(BOY[i], t_)

    def vidalar(guc=1.0):
        # Boyada da koyu duran vidalar: tek tek, çizgi boyunca, kapakların çevresinde (kimi silinmiş, kimi kirli)
        def vida_bas(a_, j, q, r, g_9):
            i = a_.i[j]
            bas_i(i, orta(q - r, 0.0034) * guc * g_9 * np.clip(0.55 + 1.3 * (n_or[i] - 0.3), 0.25, 1.15) * (1 - 0.6 * ARMA[i]), VDK)
        for yz_, z_, v_, r_, g_9 in MO_NOK:
            for ad_ in yuz_(yz_):
                j, sd, _, _ = F[ad_].sekil(('d', z_, v_, r_))
                vida_bas(F[ad_], j, sd + r_, r_, g_9)
        for yz_, pts_, ad9_, r_, g_9, o_ in MO_VID:
            for ad_ in yuz_(yz_):
                for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                    j, d, al, m = F[ad_].dogru(p0_, p1_, pay=0.03)
                    q = np.hypot(np.mod(al, ad9_) - ad9_ / 2, np.where(m, d - o_, 9))
                    vida_bas(F[ad_], j, q, r_, g_9)
        for yz_, sk_, vd_, ic_, r_, g_9 in MO_KVD:
            for ad_ in yuz_(yz_):
                j, sd, al, yb = F[ad_].sekil(sk_)
                p = 2 * yb / np.maximum(np.rint(2 * yb / vd_), 1)
                vida_bas(F[ad_], j, np.hypot(np.mod(al + yb, p) - p / 2, sd + ic_), r_, g_9)

    def perc_basi(guc=0.6, haric=None):
        # Yuvarlak perçin başı: koyu halkanın ortasında ışığı tutan açık nokta
        for yz_, pts_, k_ in CIZ:
            vd_, vr_ = k_.get('vida', 0), k_.get('vr', 0.0062)
            if not vd_ or vr_ < 0.003 or vr_ > 0.0068:
                continue
            for ad_ in yuz_(yz_):
                a_ = F[ad_]
                for p0_, p1_ in zip(pts_[:-1], pts_[1:]):
                    if math.hypot(p0_[0] - p1_[0], p0_[1] - p1_[1]) < 1e-6:
                        continue
                    j, d, al, m = a_.dogru(p0_, p1_, pay=0.03)
                    for o_ in k_.get('voff', (0.0,)):
                        q_ = np.hypot(np.mod(al, vd_) - vd_ / 2, np.where(m, d - o_, 9))
                        s_ = q_ < vr_
                        i = a_.i[j[s_]]
                        w = orta(q_[s_] - 0.55 * vr_, 0.0013) * guc * np.clip(0.5 + 1.0 * n_or[i], 0.4, 1.1) * (1 - 0.7 * ARMA[i])
                        if haric is not None:
                            w = w * np.where(haric[i], 0.35, 1)
                        bas_i(i, np.clip(w, 0, 0.92), np.clip(K[i] * 0.35 + lin(0xD2CEC5)[None] * 0.65, 0, 1))

    def dikis_kiri():
        # Dikiş ve perçin: ortası koyu ama ince, çevresi kirli; metalde çizgi asıl ışıktan okunur (kullanıcı: kalın koyu çizgi "png yapıştırılmış" gibi)
        global boyl, koyu_b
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
        K[...] = K * (1 + 0.06 * np.clip(ken, 0, 1) * (1 - boyl) * np.clip((n_bu - 0.35) / 0.2, 0, 1))[:, None]

    def bulasik(cer_, cizgi_, m=None):
        """Kir ve akıntı: çerçevelerin ardında yukarıdan aşağı bulaşık (cer_ [z, güç]), dikişlerin altından incelen izler (cizgi_ [y, z0, z1, boy])."""
        global K, sm_, dus
        eski, yer_ = (0, dis | sirt | vent) if m is None else (sm_, m)  # m: başka bölge (motor kaportaları), öncekinin üstüne eklenir
        sm_ = np.zeros(len(X), np.float32)
        for z0_, gu_ in cer_:
            sm_ = np.maximum(sm_, gu_ * np.exp(-(np.abs(Z - z0_ + 0.014) / 0.055) ** 1.5))
        sm_ = sm_ * np.clip((g_((2.6, 1.7, 3.1), 9, 4) - 0.40) / 0.22, 0, 1) * np.clip(0.35 + 0.9 * fbm(Z * 26, Y * 2.2, YAN * 3 + 1, 3).astype(np.float32), 0, 1)
        sm_ = sm_ * (0.12 + 0.70 * onb)
        boya(0.36 * sm_ * yer_ * (1 - 0.6 * boyl), lin(0x5C5245)[None])
        if m is not None:
            sm_ = np.maximum(eski * ~m, sm_ * m)
        d1 = fbm(Z * 13.0 + 2 * YAN, Y * 0.9 + 5, Z * 0 + 4, 3).astype(np.float32)
        d2 = fbm(Z * 31.0 + 7 * YAN, Y * 1.6 + 1, Z * 0 + 8, 2).astype(np.float32)
        du_ = onk * np.clip((0.62 * d1 + 0.38 * d2 - 0.45) / 0.2, 0, 1) * (dis | sirt if m is None else m) * np.clip(1 - np.abs(NY) * 0.6, 0, 1) * (1 - 0.7 * boyl)
        K = K * (1 - (0.11 * du_)[:, None] * np.array([0.90, 1.0, 1.14], np.float32))
        dus = du_ if m is None else np.maximum(dus, du_)
        ak_ = np.clip((fbm(Z * 21, Y * 1.1, YAN * 5 + 3, 3).astype(np.float32) - 0.5) / 0.16, 0, 1)
        sz_ = np.zeros(len(X), np.float32)
        for y0_, z0_, z1_, bo_ in cizgi_:
            sz_ = np.maximum(sz_, np.clip((y0_ - Y) / 0.012, 0, 1) * np.clip(1 - (y0_ - Y) / bo_, 0, 1) * np.clip((Z - z0_) / 0.05, 0, 1) * np.clip((z1_ - Z) / 0.05, 0, 1))
        boya(0.32 * (0.1 + 0.9 * onb) * sz_ * ak_ * (dis if m is None else m) * (np.abs(NX) > 0.25) * (1 - 0.7 * boyl), lin(0x5F5545)[None])

    def sizinti(yer):
        # Kapaklardan aşağı sızan ince yağ izleri (yandan): yüz, başı, boyu, eni, gücü
        for ad_, z0_, y0_, bo_, w_, gu_ in yer:
            for a9_ in yuz_(ad_):
                a_ = F[a9_]
                j = a_.sec(z0_ - 0.12, z0_ + 0.12, y0_ - bo_, y0_ + 0.01)
                i = a_.i[j]
                g9_ = (y0_ - a_.v[j]) / bo_
                egr = 0.012 * np.sin(9 * g9_ + z0_ * 5)
                bas_i(i, np.clip(gu_ * np.exp(-(np.abs(a_.u[j] - z0_ - egr + 0.02 * g9_) / (w_ * (1 - 0.4 * g9_))) ** 1.5) * np.clip(1 - g9_, 0, 1) ** 0.8 * np.clip(0.45 + 1.4 * (n_in[i] - 0.3), 0, 1.1), 0, 0.7), lin(0x40382D)[None])

    def sirt_kiri(yer, bant_):
        """Sırtta kapakların ardında kahverengi sızıntı (z, x, boy, en, güç), çerçeve hizalarında enine koyu bantlar (z, en, güç)."""
        global K, bant
        for z0_, x0_, bo_, w_, gu_ in yer:
            ge = z0_ - Z
            boya(np.clip(gu_ * dis * (NY > 0.2) * np.clip(ge / 0.03, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.exp(-(np.abs(X - x0_) / w_) ** 2) * np.clip(0.35 + 1.5 * (fbm(X * 34, Z * 1.6, Z * 0 + 5, 3).astype(np.float32) - 0.32), 0, 1.2), 0, 0.6), lin(0x4F4334)[None])
        bant = np.zeros(len(X), np.float32)
        for z_, ge_, gu_ in bant_:
            bant = np.maximum(bant, gu_ * np.exp(-((Z - z_ + 0.012) / ge_) ** 2))
        bant = bant * (0.15 + 0.65 * onb) * dis * np.clip((NY - 0.15) / 0.4, 0, 1) * (0.45 + 0.9 * np.clip((0.6 * n_or + 0.4 * n_in - 0.35) / 0.3, 0, 1))
        K = K * (1 - (0.28 * bant)[:, None] * np.array([0.90, 1.0, 1.12], np.float32))

    def karin_kiri(yer, y0=-0.36):
        # Karın: silme bulutları, yağ ve hidrolik izleri, hepsi geriye akar (z, yarı en, boy, güç)
        global altm, yg_
        s1 = fbm(X * 13, Y * 13, Z * 0.7, 3).astype(np.float32)
        altm = (dis | vent) * np.clip((y0 - Y) / 0.26, 0, 1)
        boya(altm * (0.10 + 0.28 * np.clip((fbm(X * 1.4, Y * 1.4, Z * 0.5 + 6, 4).astype(np.float32) - 0.38) / 0.3, 0, 1)) * (1 - 0.6 * boyl), lin(0x5E5850)[None])
        yg_ = np.clip((s1 - 0.44) / 0.2, 0, 1)
        for z0_, w0_, b_, gu_ in yer:
            ge = z0_ - Z
            boya(np.clip(gu_ * yg_ * dis * (NY < -0.35) * np.clip(ge / 0.05, 0, 1) * np.clip(1 - ge / b_, 0, 1) * np.exp(-(A / w0_) ** 2), 0, 0.6), lin(0x3E352B)[None])

    def kanat_kiri(cizgi_, leke_, kuru=None):
        """Kanadın ve yatay kuyruğun üstü: uçuş yönünde ince izler, kirişlerin ve menteşenin ardında sızıntı (maske, uzaklık, boy, güç), kapak lekeleri
        (x, z, en, boy, güç)."""
        global K, iz3
        s3 = fbm(A * 19 + 3 * YAN, Z * 0.8 + 4 + 0.5 * A, Z * 0 + 3, 3).astype(np.float32)
        iz3 = np.clip((s3 - 0.45) / 0.2, 0, 1) * (0.5 + 0.8 * np.clip((n_bu - 0.42) / 0.2, 0, 1))
        K = K * (1 - (0.07 * iz3 * (kan | yat))[:, None] * np.array([0.9, 1.0, 1.15], np.float32))
        dml = np.clip((fbm(A * 27 + 5 * YAN, Z * 0.6 + 2, Z * 0 + 23, 3).astype(np.float32) - 0.48) / 0.14, 0, 1)
        for m_, q_, bo_, gu_ in cizgi_:
            boya(np.clip(m_ * gu_ * np.clip(q_ / 0.012, 0, 1) * np.clip(1 - q_ / bo_, 0, 1) * dml, 0, 0.6), lin(0x5B5244)[None])
            boya(np.clip(m_ * gu_ * 0.9 * np.exp(-(np.abs(q_ - 0.004) / 0.022) ** 1.3) * (0.25 + 1.2 * np.clip((0.6 * n_or + 0.4 * n_in - 0.3) / 0.35, 0, 1)), 0, 0.5), lin(0x665C4D)[None])
        for x0_, z0_, w_, bo_, gu_ in leke_:
            ge = z0_ - Z
            boya(np.clip(kanU * gu_ * np.clip(ge / 0.04, 0, 1) * np.clip(1 - ge / bo_, 0, 1) * np.exp(-((A - x0_) / w_) ** 2) * np.clip(0.3 + 1.3 * dml, 0, 1.2), 0, 0.6), lin(0x564C3D)[None])
        boya((kanA | yat & ~ust) * np.clip((s3 - 0.45) / 0.2, 0, 1) * 0.16, lin(0x6E675B)[None])

    def kuyruk_kiri(dip_y):
        # Dikey kuyruk: öne yatık ince kir izleri, dibinde boz leke
        global K
        kd2 = dik * np.clip((dk1 + 0.06) / 0.2, 0, 1)
        K = K * (1 - (0.09 * kd2 * np.where(ser_, 0.3, 1))[:, None] * np.array([0.85, 0.98, 1.20], np.float32))
        boya(dik * 0.26 * np.clip((dip_y - Y) / 0.22, 0, 1) * np.clip((n_or - 0.35) / 0.25, 0, 1), lin(0x6A6050)[None])

    def ciziklik():
        # Kapakların çevresinde ince çizikler: el, tornavida, merdiven
        cx_ = np.clip((np.maximum(fbm(X * 60, Y * 60, Z * 5, 2), fbm(X * 7 + 4, Y * 7, Z * 70, 2)).astype(np.float32) - 0.72) / 0.05, 0, 1) * np.clip(halo * 3, 0, 1) * (1 - koyu_b)
        K[...] = K * (1 + 0.12 * cx_)[:, None]

    def cikti(kapak_golge, dudak=None, sicak=None, parla=0.0):
        """Son hesap: boya payı, parlaklık, renk. Gölgelendirici mavi kanalda 0,45'in altını metal, 0,75'in üstünü boya sayar: yıpranmış satine alüminyum yarı
        metal yansıtır (kullanıcı: "ayna gibi" olmasın). kapak_golge: ortam gölgesi tutulmayacak yerler; dudak: silinmiş parlak yer; sicak: egzozun çevresi."""
        global MO_PARLAK, MO_BOYA, MO_KP, MO_ARA2, col, cov0
        yok_ = np.zeros(len(X), np.float32)
        dudak, sicak = (yok_ if a_ is None else a_ for a_ in (dudak, sicak))
        celik, mat_ = KATMAN['celik'], KATMAN['mat']
        PAY1 = np.clip(BOY, 0, 1)
        gm_ = 0.578 + 0.05 * np.clip(b1, -1, 1) + 0.05 * sicak
        PAY1 = np.maximum(PAY1, np.where(dik, np.where(ser_ | ucu, 0.58, 0.605), np.where(kan | yat, 0.60, np.where(cit, 0.60, gm_))) + 0.03 * b2)
        PAY1 = np.maximum(PAY1, np.where(celik > 0.5, 0.56 + 0.05 * b2, 0))
        PAY1 = np.maximum(PAY1, np.clip(0.55 * sm_ * gvd + 0.5 * bant + 0.4 * altm * yg_ + 0.35 * iz1, 0, 0.55))
        PAY1 = np.where(ic_h | ARALIK, 0.70, PAY1)
        KIR1 = np.clip(0.55 * altm + 0.5 * dus + 0.55 * sm_ + 0.6 * bant + 0.35 * iz1 + 0.5 * np.clip(halo * 2.2, 0, 1) * lek + 0.35 * sicak + 0.4 * iz3 * (kan | yat) + 0.6 * mat_, 0, 1)

        def tasir(a_, bos):
            # Adaların kenarı komşu boş piksellere taşar (açık metal bantların UV dikişinde koyu çizgi çıkmasın)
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
        # Parlaklık: yumuşak satine metal. Levhadan levhaya ve bulut bulut değişir; isli arka ve kirli yer mat
        g1 = 0.60 + parla + 0.12 * (hr_ - 0.5) + 0.17 * b1 + 0.11 * b2 + onk * (0.05 * (hk_ - 0.5) + 0.09 * cz)
        g1 = g1 - 0.16 * sicak + 0.06 * dudak
        g1 = np.where(celik > 0.5, 0.50 + 0.14 * b1 + 0.12 * b2 + 0.10 * kol3, g1)
        g1 = np.where(dik, 0.52 + 0.15 * b1 + 0.11 * b2 + 0.06 * dk1, g1)
        g1 = np.where(kan | yat, 0.52 + 0.16 * b1 + 0.11 * b2 + 0.10 * w_iz, g1)
        g1 = np.where(cit | kapak | vent, 0.50 + 0.14 * b1 + 0.10 * b2, g1)
        g1 = g1 * (1 - 0.40 * KIR1)
        b0_ = np.clip(BOY, 0, 1)
        g1 = g1 * (1 - b0_) + (MO.get('boya_parlak', 0.38) + 0.12 * b1 + 0.10 * (n_or - 0.5)) * (1 - 0.3 * KIR1) * b0_
        g1 = np.where(ic_h & (Z < 0) | ARALIK, 0.12, g1)
        g1 = g1 * (1 - 0.30 * np.clip(halo * 1.6, 0, 1) * lek) * (1 - 0.30 * np.clip(cv * 1.4, 0, 1))
        g1 = np.maximum(g1, SURTUK) * KATMAN['parlak']  # KATMAN['parlak']: tarifin kendi parlaklık çarpanı (ör. mat burun konisi)
        MO_PARLAK, MO_BOYA = tasir(np.clip(g1, 0.03, 0.92).astype(np.float32), 0.5), tasir(PAY1.astype(np.float32), 0.0)
        print('PARLAKLIK ortanca gövde', round(float(np.median(g1[dis])), 3) if dis.any() else '-', 'hepsi', round(float(np.median(g1)), 3), 'boya payı', round(float(np.median(PAY1)), 3))
        for ad_, m_ in (('gövde ön', dis & (Z > 2)), ('gövde orta', dis & (Z < 2) & (Z > -2)), ('gövde arka', dis & (Z < -2)), ('kanat üst', kanU), ('kanat alt', kanA), ('kuyruk', dik & ~dum_), ('dümen', dum_), ('yatay', yat & ust), ('çit', cit), ('etek', sirt)):
            if m_.any():  # 4K karosunda o bölge hiç olmayabilir
                q_ = np.clip(np.median(K[m_], 0), 0, 1)
                print('RENK', ad_, [int(round(255 * (1.055 * c_9 ** (1 / 2.4) - 0.055 if c_9 > 0.0031308 else 12.92 * c_9))) for c_9 in q_.tolist()], int(m_.sum()))

        # Gölge adımının maskeleri burada hazırlanır: o adımda doku.py'nin kendi X/Y/Z haritaları aynı adlardadır
        def har_(a_):
            t_ = np.zeros((TEX * TEX,), np.float32)
            t_[ci2] = a_
            return t_.reshape(TEX, TEX)
        MO_KP, MO_ARA2 = har_(np.maximum(kapak_golge, kapak * 1.0)), har_(ARALIK)


def ara_(q, a_, b_, yum_=0.12):
    # a_ ile b_ arasında 1, kenarları yumuşak
    return np.clip((q - a_) / yum_, 0, 1) * np.clip((b_ - q) / yum_, 0, 1)


if ADIM == 'parlaklik':
    spec, PAINT2 = MO_PARLAK, MO_BOYA
    if MO.get('cilali'):
        # Oyunda cilalı boya sayılan uçak (liveries.ts finish 'gloss'): orada mavi kanal boyayı değil çıplak metali işaretler (skin.ts SKIN_GLOSS)
        m_ = cov0
        for _ in range(4):
            m_ = m_ | np.roll(m_, 1, 0) | np.roll(m_, -1, 0) | np.roll(m_, 1, 1) | np.roll(m_, -1, 1)
        PAINT2 = np.where(m_, 1 - MO_BOYA, 0).astype(np.float32)

if ADIM == 'golge':
    a_ = (aov - 0.35) / 0.65
    # Takım kapakları açık pişer: yuvaların çevresinde ve kapaklarda gölge tutulmaz
    a_ = np.maximum(a_, 0.94 * MO_KP)
    a_ = np.maximum(a_, 0.36 * MO_ARA2)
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
