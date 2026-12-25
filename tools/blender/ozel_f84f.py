# F-84F Thunderstreak'in kendi dikiş ve boya adımları. doku.py 'ozel' anahtarıyla çalıştırır (ADIM: uv, bolge, dikis, boya, son, parlaklik);
# değişkenler doku.py ile ortaktır. Yerler model ekseninde (m), çiftler [z, öteki]: yan yüzde y, gövdenin üstünde ve altında x, kanatta ve
# yatay kuyrukta |x|. z burun, +x sol kanat. Panel, perçin sırası, kapak ve yazı yerleri fotoğraflardan ölçüldü.
# 'uv' adımı doku yerleşimini kurar. Boya: 1960'ların açık grisi (FS 16473 Aircraft Grey); hava girişi dudağı, silah levhaları, hava frenleri ve kanat kökünün hücum kenarı çıplak
# metal; burnun üstü ve sırttaki anten levhaları siyah. Birlik, filo ve pilot işareti yoktur.
if ADIM == 'uv':
    # Doku yerleşimi (smart_project'ten sonra, doku.py'nin paketlemesinden önce): adalar doku eksenine tam oturur; gövde yanı ve dikey kuyruk
    # boyuna eksenle, kanat menteşe, yatay kuyruk kiriş çizgisiyle. Yanlar dokuda 45° duruyor, yazı, dikiş ve perçin sıraları
    # basamaklanıyordu. Başka parçanın içinde kalan yüzler küçülür; sağdaki flap, kanatçık ve yatay kuyruk soldakinin dokusunu paylaşır
    # (üstlerinde yazı yok). Görünen yüzün pikseli 7,2 mm'den ~6,2 mm'ye iner
    import importlib.util
    from bpy_extras import mesh_utils
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sp_ = importlib.util.spec_from_file_location('uv_paket', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uv_paket.py'))
    uv_paket = importlib.util.module_from_spec(sp_)
    sp_.loader.exec_module(uv_paket)
    bpy.ops.object.mode_set(mode='OBJECT')
    sf_u = {}
    for o in objs:
        me = o.data
        co, lv = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', lv)
        P = (co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1])[lv].reshape(-1, 3, 3)
        k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        L = np.linalg.norm(k, axis=1)
        sf_u[o.name] = P, k / np.maximum(L, 1e-12)[:, None], L / 2
    agac = BVHTree.FromPolygons([tuple(v) for v in sf_u['solid'][0].reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(sf_u['solid'][0]))])
    isin = [Vector((math.cos(i * 2.399963) * math.sqrt(1 - h * h), h, math.sin(i * 2.399963) * math.sqrt(1 - h * h))) for i in range(48) for h in [1 - (2 * i + 1) / 48]]

    def sf_acik(p, n):
        # Yüzün dört noktasından yarım küreye ışınlar: 1,5 m içinde hiçbir yere kaçamayan yüz görünmez
        n, en = Vector(n), 0
        yon = [d for d in isin if d.dot(n) > 0.15]
        for w in ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8)):
            q = Vector(p[0] * w[0] + p[1] * w[1] + p[2] * w[2]) + n * 0.004
            en = max(en, sum(agac.ray_cast(q, d, 1.5)[0] is None for d in yon) / len(yon))
            if en > 0.12:
                break
        return en

    ciftler = {o.name: o.name[:-1] + 'L' for o in objs if o.name in ('j:flapR', 'j:aileronR', 'j:elevatorR')}
    sf_uv, sf_ada, sf_sabit = {}, [], []
    for o in objs:
        me, (P, nn, A) = o.data, sf_u[o.name]
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2).astype(np.float64)
        sf_uv[o.name] = uv
        if o.name in ciftler:
            continue
        ac = np.array([sf_acik(p, n) for p, n in zip(P, nn)])
        gizli = (ac < 0.04) * 1 + (ac < 0.12)
        uv += (gizli * 3.0)[:, None, None] * np.array([1.0, 0.0])
        me.uv_layers.active.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
        me.update()
        for ada in mesh_utils.mesh_linked_uv_islands(me):
            ada = np.array(ada)
            q, X, a_ = uv[ada].reshape(-1, 2), P[ada].reshape(-1, 3), A[ada] + 1e-12
            m_, n_ = np.average(P[ada].mean(1), axis=0, weights=a_), np.average(nn[ada], axis=0, weights=a_)
            knt = o.name.startswith(('j:flap', 'j:aileron')) or (o.name == 'solid' and abs(m_[0]) > 0.8 and abs(n_[1]) > 0.4)
            yty = o.name.startswith('j:elevator')
            yn = np.array([math.copysign(1, m_[0]), 0, -0.6557 if knt else -0.8378]) if knt or yty else np.array([0, 0, 1.0])
            c_, X = q.mean(0), X - X.mean(0)
            d = yn @ np.linalg.lstsq(X, q - c_, rcond=None)[0]
            sap = (math.degrees(math.atan2(d[1], d[0])) + 45) % 90 - 45
            dik_mi = a_.sum() > 0.004 and gizli[ada[0]] < 2 and (knt or yty or abs(sap) < 12 or abs(n_[0]) > 0.6)
            ca, sa = math.cos(math.radians(-sap * dik_mi)), math.sin(math.radians(-sap * dik_mi))
            # Az görünen yüz az piksel: kapalı kalan, kanat ve yatay kuyruk altı
            olc_ = (1.0, 0.6, 0.2)[gizli[ada[0]]] * (0.88 if (knt or yty) and n_[1] < 0 else 1.0)
            uv[ada] = ((q - c_) @ np.array([[ca, sa], [-sa, ca]])).reshape(-1, 3, 2) * olc_
            sf_ada.append((o.name, ada))
            sf_sabit.append(dik_mi)
        print('YERLEŞİM', o.name, 'yüz', len(P), 'gizli alan', round(float(A[gizli == 2].sum()), 2), 'yarı', round(float(A[gizli == 1].sum()), 2), '/', round(float(A.sum()), 2))
    for (ad_, ada), q in zip(sf_ada, uv_paket.paketle([sf_uv[a_][i_] for a_, i_ in sf_ada], sf_sabit)):
        sf_uv[ad_][ada] = q
    for sag_, sol_ in ciftler.items():
        # Aynadaki eş yüzün köşeleri; bire bir eşi olmayan yüz en yakın yüzden alır
        PL, PR, uvl, uvr = sf_u[sol_][0], sf_u[sag_][0] * [-1, 1, 1], sf_uv[sol_], sf_uv[sag_]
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
        print('ORTAK DOKU', sag_, '=', sol_, 'yüz', len(PR), 'eşi yaklaşık', yok)
    for o in objs:
        o.data.uv_layers.active.data.foreach_set('uv', sf_uv[o.name].reshape(-1).astype(np.float32))
        o.data.update()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')  # seçim boş: doku.py'nin kendi paketlemesi bir şey değiştirmez

if ADIM == 'bolge':
    class SF:
        """Bir yüzün pikselleri, z'ye göre sıralı tek boyutlu dizilerde (4096² dizide yüzlerce işlem yerine). u = z, v = yandan y / üstten x;
        s: izdüşüm düzleminden yüzeye ölçek; w: dik çizgide perçin koordinatı (çevre boyu)."""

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

        def kapak(self, sk, k=1.0, gen=1.0, vida=0.0, ic=0.018, r=0.0036):
            j, sd, al, yb = self.sekil(sk)
            if k:
                self.oluk(j, seam(sd, 0.0027 * gen), k)
            if vida:
                n = np.maximum(np.rint(2 * yb / vida), 1)
                p = 2 * yb / n
                self.nokta(j, np.mod(al + yb, p) - p / 2, sd + ic, r, 1.4)

    def sf_yuzler(x_, y_, z_, nx_, ny_, nz_, gov, kan, yat, dik, kokp, kapak):
        """Yüzler: YL/YR gövde yanı, GL/GR gövdenin bütün çevresi (çerçeveler), T sırt, B karın, WU/WL kanat, SU/SL yatay kuyruk, FL/FR dikey
        kuyruk, KL/KR kanat kökündeki silah levhası, DL/DR takım kapaklarının dış yüzü."""
        hc = np.interp(z_, HZ[:, 0], (HZ[:, 2] + HZ[:, 3]) / 2)
        cev = np.arctan2(y_ - hc, np.abs(x_)) * np.hypot(x_, y_ - hc)
        ax_ = np.abs(x_)
        out = {}
        for ad, m in (('L', x_ > 0), ('R', x_ < 0)):
            out['Y' + ad] = SF(gov & m & (np.abs(nx_) > 0.2), z_, y_, nx_, cev)
            out['G' + ad] = SF(gov & m, z_, y_, None, cev)
            out['F' + ad] = SF(dik & m & (np.abs(nx_) > 0.3), z_, y_, nx_)
            out['K' + ad] = SF(kokp & m, z_, y_, nx_)
            out['D' + ad] = SF(kapak & m & (nx_ * x_ > 0) & (np.abs(nx_) > 0.4), z_, y_, nx_)
        out['T'] = SF(gov & (ny_ > 0.2), z_, x_, ny_)
        out['B'] = SF(gov & (ny_ < -0.2), z_, x_, ny_)
        out['WU'], out['WL'] = SF(kan & (ny_ > 0.02), z_, ax_, ny_), SF(kan & (ny_ < -0.02), z_, ax_, ny_)
        out['SU'], out['SL'] = SF(yat & (ny_ > 0.02), z_, ax_, ny_), SF(yat & (ny_ < -0.02), z_, ax_, ny_)
        return out

    def sf_yuz(ad):
        return {'Y': ('YL', 'YR'), 'G': ('GL', 'GR'), 'F': ('FL', 'FR'), 'K': ('KL', 'KR'), 'D': ('DL', 'DR'), 'W': ('WU', 'WL'), 'S': ('SU', 'SL')}.get(ad, (ad,))

    # ---------------------------------------------------------------- yerler
    SF_CIZ, SF_KAP = [], []

    def c_(yuz, pts, **k):
        SF_CIZ.append((yuz, pts, k))

    def dik_(yuz, zs, a, b, p=0.036, **k):
        # Yalnız perçin: dik sıralar (çerçeveler)
        for z_ in zs:
            c_(yuz, [(z_, a), (z_, b)], k=0, per=p, offs=(0.0,), **{'kir': 0.66, **k})

    def yat_(yuz, vs, a, b, p=0.04, **k):
        # Yalnız perçin: boyuna sıralar (kirişler)
        for v_ in vs:
            c_(yuz, [(a, v_), (b, v_)], k=0, per=p, offs=(0.0,), **{'kir': 0.66, **k})

    def kap(yuz, sk, ton=0.0, **k):
        # Kapak: sk = ('k', z0, z1, v0, v1, köşe) | ('c', noktalar) | ('d', z, v, yarıçap); ton: levhanın açıklık farkı
        SF_KAP.append((yuz, sk, ton, k))

    # Çerçeve dikişleri: dudak, burun, kokpit önü ve arkası, ana birleşim, arka gövde
    c_('G', [(5.3, 0.5), (5.3, -0.5)], per=0.034, offs=(-0.028,))
    c_('G', [(4.77, 0.25), (4.77, -0.62)], per=0.034)
    c_('G', [(4.605, 0.2), (4.605, -0.62)], per=0.034, offs=(0.02,))
    for z_, s_ in ((3.48, 1), (3.31, -1)):
        c_('GR', [(z_, 0.1), (z_, -0.76)], per=0.032, offs=(-0.016, 0.016), kir=0.85)
        c_('GL', [(z_, 0.1), (z_, -0.39)], per=0.032, offs=(-0.016, 0.016), kir=0.85)
        c_('GL', [(z_, -0.39), (z_, -0.76)], per=0.032, offs=(-0.016 * s_,), vida=0.042, voff=(0.024 * s_,))
    c_('YL', [(3.48, -0.39), (3.31, -0.39)], per=0.034, offs=(0.018,), vida=0.04, voff=(-0.022,))
    c_('G', [(3.28, 0.7), (3.28, 0.07)], per=0.036, offs=(-0.02, 0.02))
    c_('GL', [(3.43, 0.62), (3.6, 0.36)], per=0.036)
    c_('GR', [(3.44, 0.62), (3.44, 0.36)], per=0.036)
    c_('G', [(4.18, 0.6), (4.18, 0.37)], per=0.036, offs=(-0.018, 0.018))
    c_('G', [(1.95, 0.68), (1.95, 0.085)], per=0.036, offs=(0.018,))
    c_('G', [(1.78, 0.73), (1.78, 0.085)], per=0.036)
    c_('G', [(1.78, -0.3), (1.78, -0.86)], per=0.034, offs=(-0.02, 0.02))
    c_('G', [(-0.42, 0.64), (-0.43, 0.5), (-0.39, 0.36), (-0.378, 0.25), (-0.395, 0.15), (-0.435, 0.07), (-0.435, -0.03)], per=0.05, offs=(0.022,))
    c_('G', [(-0.476, 0.64), (-0.476, -0.05)], gen=1.3)
    c_('G', [(-0.45, -0.42), (-0.45, -0.82)], per=0.036)
    c_('G', [(-1.08, 0.6), (-1.08, -0.08)], per=0.036, offs=(-0.018, 0.018))
    c_('G', [(-1.08, -0.42), (-1.08, -0.8)], per=0.036)
    c_('G', [(-1.7, 0.3), (-1.7, -0.72)], per=0.034, offs=(0.02,))
    c_('G', [(-2.53, 0.585), (-2.53, -0.72)], gen=1.2, per=0.034, offs=(-0.02, 0.02))
    c_('G', [(-3.45, 0.52), (-3.45, -0.6)], per=0.036, offs=(-0.018, 0.018))
    c_('G', [(-4.27, 0.43), (-4.27, -0.46)], per=0.034, offs=(-0.018, 0.018))
    c_('G', [(-5.49, 0.41), (-5.49, -0.4)], gen=1.2, per=0.034, offs=(0.02,))
    for z_ in (-4.5, -5.1, -5.46):
        dik_('G', (z_ - 0.018, z_ + 0.018), -0.37, -0.48, 0.034)
    # Kuyruk borusunun kaplaması (z -5,49'dan geriye): perçin sütunları, üstte boyalı örtü
    c_('G', [(-5.505, 0.34), (-5.505, -0.3)], k=0, vida=0.045, voff=(0.0,))
    dik_('G', (-5.655, -5.675, -5.8, -5.845, -5.93), 0.36, -0.29, 0.034, kir=0.8)
    c_('G', [(-5.49, 0.27), (-5.62, 0.272), (-5.645, 0.37)], per=0.04, offs=(0.016,))
    # Boyuna dikişler
    c_('Y', [(4.95, 0.37), (4.2, 0.368), (3.46, 0.378)], vida=0.075, voff=(-0.018,))
    c_('Y', [(5.26, 0.225), (4.95, 0.255), (4.2, 0.175), (3.45, 0.095), (3.3, 0.09)], per=0.036)
    c_('Y', [(3.28, 0.085), (1.87, 0.085)], per=0.04)
    c_('Y', [(1.87, 0.085), (0.8, 0.07), (0.1, 0.02), (-0.5, -0.02), (-1.4, -0.12), (-1.7, -0.165)], gen=1.2, vida=0.1, voff=(0.022,))
    c_('Y', [(3.4, 0.69), (1.5, 0.675), (-0.45, 0.655)], gen=1.2, per=0.045, offs=(-0.03, 0.028))
    c_('Y', [(0.78, 0.668), (-0.15, 0.659)], k=0, vida=0.027, voff=(0.012,))
    c_('Y', [(-3.45, 0.475), (-4.2, 0.425)], per=0.045, offs=(-0.024,))
    yat_('Y', (0.425, 0.392), -4.22, -5.5, 0.036)
    c_('Y', [(-2.56, 0.058), (-3.45, 0.055), (-4.27, 0.048), (-5.49, 0.045)], k=0.8, per=0.036)
    c_('G', [(-4.2, -0.395), (-5.46, -0.345)], per=0.04, offs=(0.02,))
    c_('Y', [(1.78, -0.31), (0.8, -0.36), (-0.4, -0.42), (-1.7, -0.45)], vida=0.09, voff=(-0.02,))
    # Perçin sıraları: burun
    dik_('G', (5.19, 5.1, 5.01, 4.93, 4.86), 0.2, -0.56)
    dik_('G', (4.69, 4.5, 4.41, 4.31, 4.18, 4.05, 3.9, 3.81, 3.7, 3.6), 0.17, -0.74)
    dik_('G', (4.84, 4.7, 4.56, 4.42, 4.3, 4.04, 3.92, 3.66), 0.6, 0.39)
    dik_('G', (5.02, 4.88, 4.72, 4.5, 4.34, 4.1, 3.92, 3.78, 3.62), 0.35, 0.16)
    # Kokpit çevresi
    dik_('G', (3.12, 2.98, 2.85, 2.72, 2.6, 2.48, 2.37, 2.25, 2.15, 2.05), 0.66, 0.1)
    dik_('G', (3.2, 2.97, 2.5, 2.34), 0.06, -0.78)
    dik_('G', (2.2, 1.9), -0.32, -0.82)
    yat_('Y', (0.42,), 3.26, 1.97)
    yat_('Y', (-0.3, -0.42, -0.55), 3.28, 2.94)
    yat_('Y', (-0.36, -0.5, -0.63), 2.56, 1.8)
    # Kokpit arkası, yakıt deposu
    dik_('G', (1.57, 1.42, 1.23, 1.03, 0.9), 0.61, 0.1)
    yat_('Y', (0.215, 0.6), 1.76, 0.86)
    dik_('GL', (0.65, 0.515, 0.356, 0.187, 0.018, -0.15, -0.31), 0.62, 0.05, 0.042)
    dik_('GR', np.arange(0.73, -0.37, -0.039), 0.62, 0.21, 0.039, kir=0.5)
    dik_('GR', (0.65, 0.515, 0.187, 0.018, -0.15, -0.31), 0.2, 0.05, 0.042)
    yat_('Y', (0.6, 0.215), 0.74, -0.4)
    dik_('G', (1.62, 1.44, 1.24, 1.06, 0.83, 0.6, 0.4, 0.18, -0.02, -0.2), -0.36, -0.86)
    yat_('Y', (-0.45, -0.58, -0.7), 1.74, -0.4)
    # Motor bölmesi: sık, şaşırtmalı perçin
    for n_, z_ in enumerate(np.arange(-0.525, -1.055, -0.0275)):
        c_('G', [(z_, 0.58 - 0.021 * (n_ % 2)), (z_, 0.33 if z_ > -0.8 else 0.4)], k=0, per=0.042, offs=(0.0,), kir=0.66)
    for n_, z_ in enumerate(np.arange(-0.93, -1.055, -0.0275)):
        c_('G', [(z_, 0.26 - 0.021 * (n_ % 2)), (z_, -0.05)], k=0, per=0.042, offs=(0.0,), kir=0.66)
    dik_('G', (-1.16, -1.25, -1.34, -1.47, -1.54, -1.61), 0.57, -0.1, 0.05)
    yat_('Y', (0.5, 0.36, 0.23, -0.0), -1.44, -1.69, 0.055)
    dik_('G', (-0.65, -0.85, -1.28, -1.48), -0.46, -0.8)
    yat_('Y', (-0.55, -0.67), -0.46, -1.7)
    # Arka gövde
    dik_('G', (-1.65, -1.86, -2.07, -2.28), 0.8, 0.34, 0.042)
    dik_('G', (-1.9, -2.12, -2.35), -0.42, -0.72)
    dik_('G', (-2.7, -2.88, -3.26), 0.56, -0.62)
    dik_('G', (-3.07, -3.62, -3.8, -3.97, -4.12), 0.5, -0.62)
    yat_('Y', (0.4, 0.3, 0.2, -0.08, -0.19, -0.3, -0.42), -2.56, -4.25, 0.045)
    dik_('G', (-4.4, -4.6, -4.75, -4.9, -5.03, -5.18, -5.33), 0.38, -0.37)
    yat_('Y', (0.33, 0.235, -0.06, -0.17, -0.27), -4.3, -5.47, 0.045)
    # Sırt (üstten): kabin arkasında çerçeve ve sola kaçık vidalı levha, siyah levhada ve arkasında kiriş sıraları, omuz dikişi, deliğin yanında
    # ve kuyruğun önünde sık vidalı etek dikişi
    c_('G', [(0.7, 1.3), (0.7, 0.68)], per=0.032, offs=(-0.02, 0.02))
    c_('T', [(0.7, 0.262), (0.5, 0.236), (0.292, 0.205), (0.292, -0.08), (0.7, -0.12)], vida=0.032, voff=(-0.018,))
    for s_ in (1, -1):
        c_('T', [(0.27, 0.13 * s_), (-0.2, 0.1 * s_)], k=0, per=0.045, offs=(0.0,))
        c_('T', [(-0.53, 0.2 * s_), (-0.9, 0.167 * s_), (-1.15, 0.135 * s_), (-1.41, 0.109 * s_)], k=0, per=0.026, offs=(0.0,), kir=1.0)
        c_('T', [(-1.46, 0.302 * s_), (-2.02, 0.29 * s_), (-2.53, 0.265 * s_)], gen=1.2, per=0.034, offs=(-0.021, 0.021))
        for a_, b_ in ((0.165, 0.16), (0.385, 0.35)):
            c_('T', [(-1.46, a_ * s_), (-2.5, b_ * s_)], k=0, per=0.04, offs=(0.0,), kir=0.66)
        for a_, b_ in ((0.16, 0.15), (0.27, 0.235)):
            c_('T', [(-2.56, a_ * s_), (-4.2, b_ * s_)], k=0, per=0.042, offs=(0.0,), kir=0.66)
        c_('T', [(-2.53, 0.083 * s_), (-3.45, 0.084 * s_)], gen=1.2, vida=0.026, voff=(-0.013 * s_,))
    dik_('GR', (0.55, 0.42), 1.12, 0.7, 0.042)
    dik_('GL', (0.55, 0.42), 0.98, 0.7, 0.042)
    dik_('G', (0.12, -0.05), 1.2, 0.7, 0.042)
    c_('T', [(-0.2, 0.42), (-0.2, -0.42)], per=0.04, offs=(-0.02,))
    c_('T', [(-1.44, 0.42), (-1.44, -0.42)], per=0.04, offs=(-0.02,))
    c_('T', [(-2.53, 0.3), (-2.53, -0.3)], per=0.04, offs=(-0.02,))
    c_('T', [(-3.12, 0.25), (-3.12, -0.25)], per=0.04, offs=(-0.02,))
    c_('T', [(-3.9, 0.2), (-3.9, -0.2)], per=0.04, offs=(-0.02,))
    c_('T', [(4.18, 0.4), (4.18, -0.4)], per=0.04)
    # Karın: takım kapakları kapalıyken çevreleri, boyuna dikişler (alttan)
    for s_ in (1, -1):
        c_('B', [(5.12, 0.215 * s_), (3.95, 0.215 * s_)], gen=1.3, per=0.05, offs=(0.02 * s_,))
        c_('B', [(3.3, 0.24 * s_), (1.78, 0.26 * s_)], per=0.04)
        c_('B', [(1.78, 0.28 * s_), (-1.7, 0.27 * s_)], per=0.04)
        c_('B', [(-1.7, 0.22 * s_), (-4.2, 0.16 * s_)], per=0.04)
    for z_ in (5.12, 3.95):
        c_('B', [(z_, 0.215), (z_, -0.215)], gen=1.3)
    c_('B', [(5.12, 0.0), (3.95, 0.0)], gen=1.3)
    # Kapak ve cam çerçevelerinin vidaları: eğik kemerler yanda [z, y], tepede [z, x]
    for yan_, tep_ in (([(2.756, 0.74), (2.768, 0.85), (2.784, 1.0), (2.793, 1.085)], [(2.793, 0.28), (2.798, 0.25), (2.803, 0.2), (2.807, 0.1), (2.808, 0.0)]),
                       ([(2.69, 0.755), (2.703, 0.85), (2.722, 1.0), (2.732, 1.083)], [(2.732, 0.28), (2.738, 0.25), (2.745, 0.2), (2.751, 0.1), (2.752, 0.0)]),
                       ([(1.8, 0.79), (1.765, 0.85), (1.677, 0.994), (1.6, 1.121)], [(1.6, 0.28), (1.575, 0.25), (1.545, 0.2), (1.513, 0.1), (1.506, 0.0)]),
                       ([(1.64, 0.87), (1.578, 0.978), (1.503, 1.109)], [(1.503, 0.28), (1.48, 0.25), (1.451, 0.2), (1.42, 0.1), (1.414, 0.0)])):
        c_('G', yan_, k=0, vida=0.034, voff=(0.0,))
        c_('T', tep_, k=0, vida=0.034, voff=(0.0,))
        c_('T', [(z_, -x_) for z_, x_ in tep_], k=0, vida=0.034, voff=(0.0,))
    c_('Y', [(2.66, 0.811), (1.83, 0.811)], k=0, vida=0.055, voff=(0.0,))
    for z_, a_, b_ in ((2.575, 0.782, 0.74), (2.075, 0.782, 0.74), (2.02, 0.795, 0.735), (2.41, 0.775, 0.74)):
        c_('Y', [(z_, a_), (z_, b_)], k=0, vida=0.03, voff=(0.0,))
    # Arka pencerenin çevresi, altındaki uzun levha ve sık perçinli bağlantı
    c_('G', [(0.838, 0.84), (0.842, 0.92), (0.852, 1.08)], k=0, vida=0.034, voff=(0.0,))
    for s_ in (1, -1):
        c_('T', [(1.4, 0.155 * s_), (1.1, 0.165 * s_), (0.86, 0.155 * s_)], k=0, vida=0.034, voff=(0.0,))
        c_('T', [(1.36, 0.07 * s_), (0.86, 0.07 * s_)], k=0, per=0.04, offs=(0.0,))
    c_('Y', [(1.66, 0.838), (0.86, 0.829)], k=0, vida=0.034, voff=(0.0,))
    c_('Y', [(1.7, 0.803), (0.86, 0.797)], k=0, vida=0.04, voff=(0.0,))
    c_('Y', [(1.53, 0.69), (1.53, 0.775), (0.84, 0.77)], k=0.9)
    for y_ in (0.763, 0.744, 0.725, 0.706):
        c_('Y', [(1.7, y_), (1.55, y_)], k=0, per=0.021, offs=(0.0,), kir=0.8)
    # Ön cam eteğinin burna oturduğu çizgi
    c_('T', [(3.61, 0.2), (3.61, -0.2)], k=0.8, per=0.036, offs=(-0.017,))
    # Vidalı ve menteşeli kapaklar (soldan ve sağdan ayrı)
    kap('YL', ('k', 3.49, 3.66, -0.34, 0.08, 0.008), 0.03, vida=0.045)
    kap('YR', ('k', 3.53, 3.7, -0.25, 0.05, 0.008), 0.03, vida=0.045)
    kap('YL', ('k', 3.0, 3.25, -0.24, -0.145, 0.006), 0.05, vida=0.04)
    kap('YR', ('k', 3.03, 3.27, -0.225, -0.12, 0.006), 0.05, vida=0.04)
    kap('YL', ('k', 3.01, 3.25, 0.1, 0.35, 0.055), 0.06, vida=0.026, ic=0.02)
    kap('YR', ('k', 2.78, 3.26, 0.09, 0.4, 0.006), 0.03, vida=0.04)
    kap('YR', ('k', 2.48, 2.75, 0.135, 0.315, 0.012), 0.04, vida=0.036, ic=0.02)
    kap('YL', ('k', 2.52, 2.72, 0.195, 0.395, 0.03), 0.04, vida=0.034, ic=0.02)
    kap('YL', ('k', 2.22, 2.47, 0.285, 0.4, 0.035), 0.04, vida=0.034, ic=0.02)
    kap('YL', ('k', 1.95, 2.48, 0.09, 0.255, 0.006), 0.03, vida=0.036)
    kap('YL', ('k', 2.73, 2.95, -0.105, 0.07, 0.008), 0.04, vida=0.05)
    kap('YL', ('k', 2.45, 2.59, -0.055, 0.035, 0.008), 0.03, vida=0.05)
    kap('Y', ('k', 2.6, 2.92, -0.64, -0.19, 0.05), -0.03, gen=1.8, k=1.6)
    kap('Y', ('k', 2.865, 2.92, -0.33, -0.28, 0.004), 0.0)
    kap('Y', ('k', 2.865, 2.92, -0.56, -0.51, 0.004), 0.0)
    kap('YL', ('k', 1.93, 2.17, -0.53, -0.3, 0.012), 0.04, vida=0.036, ic=0.02)
    kap('YR', ('k', 1.93, 2.16, -0.525, -0.39, 0.012), 0.04, vida=0.036, ic=0.02)
    kap('Y', ('k', 3.54, 3.78, -0.69, -0.6, 0.012), 0.03, vida=0.045)
    kap('Y', ('k', 5.15, 5.25, -0.47, -0.375, 0.008), 0.02, vida=0.05)
    kap('Y', ('k', 3.74, 3.85, 0.41, 0.48, 0.008), 0.08)
    kap('Y', ('k', 3.77, 3.81, 0.48, 0.6, 0.015), -0.08)
    kap('Y', ('k', 4.212, 4.248, 0.23, 0.32, 0.018), 0.05)
    kap('YL', ('k', 1.795, 1.945, 0.09, 0.41, 0.006), 0.02, vida=0.05)
    kap('YR', ('k', 1.55, 1.75, 0.055, 0.21, 0.01), 0.06, vida=0.036)
    kap('YR', ('k', 3.55, 3.71, 0.145, 0.25, 0.01), 0.06)
    kap('YL', ('k', 0.56, 0.73, 0.29, 0.48, 0.012), 0.05, vida=0.07)
    kap('YR', ('k', 0.37, 0.54, 0.29, 0.48, 0.012), 0.05, vida=0.07)
    kap('YL', ('k', 0.21, 0.41, 0.075, 0.235, 0.008), 0.07, vida=0.05)
    kap('YR', ('k', -0.25, -0.01, 0.02, 0.235, 0.01), 0.07, vida=0.045)
    kap('YR', ('k', 0.03, 0.16, 0.17, 0.235, 0.014), 0.05)
    kap('YL', ('k', -0.36, -0.28, 0.03, 0.145, 0.014), 0.05)
    kap('YR', ('k', -0.64, -0.535, 0.57, 0.62, 0.01), 0.04)
    kap('YL', ('k', 0.9, 1.15, -0.59, -0.36, 0.006), 0.05, vida=0.04)
    kap('YL', ('k', 0.52, 0.735, -0.65, -0.455, 0.006), 0.03, vida=0.034, ic=0.02)
    kap('YR', ('k', -0.02, 0.265, -0.565, -0.365, 0.006), 0.03, vida=0.04)
    kap('YR', ('k', 0.465, 0.68, -0.665, -0.46, 0.006), 0.04, vida=0.034, ic=0.02)
    kap('YL', ('k', -2.22, -2.07, 0.29, 0.36, 0.008), 0.03, vida=0.05)
    kap('YL', ('k', -2.75, -2.47, -0.36, -0.24, 0.008), 0.05, vida=0.06)
    kap('YR', ('k', -2.87, -2.6, -0.36, -0.24, 0.008), 0.05, vida=0.06)
    kap('Y', ('k', -5.4, -4.9, 0.29, 0.44, 0.07), 0.05, vida=0.045, ic=0.022)
    kap('YR', ('k', -3.85, -3.5, 0.23, 0.31, 0.008), 0.05, vida=0.05)
    kap('YR', ('k', -3.91, -3.77, -0.4, -0.33, 0.008), 0.04, vida=0.05)
    # Sarı çerçeveli bakım kapakları
    SF_SARI = [('YL', ('c', [(0.09, 0.24), (-0.215, 0.27), (-0.175, 0.005), (0.085, 0.02)])), ('Y', ('k', -0.72, -0.56, 0.25, 0.37, 0.006)),
               ('Y', ('k', -0.92, -0.54, 0.025, 0.222, 0.006)), ('Y', ('k', -1.41, -1.08, 0.055, 0.22, 0.006))]
    for yz_, sk_ in SF_SARI:
        kap(yz_, sk_, 0.05, vida=0.05, ic=0.026)
    # Kanat kökündeki silah levhası (çıplak metal) ve burundaki silah levhası
    SF_KOK = [(2.45, 0.082), (1.85, 0.08), (1.85, -0.2), (1.69, -0.225), (1.69, -0.29), (2.45, -0.29)]
    kap('K', ('c', SF_KOK), 0.0, vida=0.08, ic=0.026, r=0.0045)
    SF_SILAH = [(5.3, 0.39), (5.28, 0.22), (4.95, 0.255), (4.95, 0.37), (5.08, 0.385)]
    kap('Y', ('c', SF_SILAH), 0.0, vida=0.05)
    # Dikey kuyruk: ön ve arka kiriş dikişi, kaburga ve kiriş perçinleri (kaburgalar öne dik: geriye doğru alçalır), dümen
    c_('F', [(-5.161, 1.38), (-6.268, 2.55)], per=0.04, offs=(-0.02,))
    c_('F', [(-5.96, 1.1), (-6.727, 2.55)], per=0.036, offs=(-0.02, 0.02))
    c_('F', [(-5.0, 1.42), (-6.075, 2.55)], k=0, per=0.036, offs=(0.0,))
    for k_ in np.arange(0.0, 0.87, 0.108):
        # Kaburga: hücum kenarından ön kirişe, ön kirişten arka kirişe
        zf_, yf_ = -5.2 - 1.22 * k_, 1.421 + 1.289 * k_
        c_('F', [(zf_ + 0.27, yf_ + 0.146), (zf_, yf_)], k=0, per=0.036, offs=(0.0,))
        zr_ = zf_ - 0.56 + 0.2 * k_
        c_('F', [(zf_, yf_), (zr_, yf_ + 0.54 * (zr_ - zf_))], k=0, per=0.036, offs=(0.0,))
    for k_ in (0.19, 0.38, 0.57, 0.76):
        ys_, u_ = 1.33 - 0.26 * k_, (1.215 + 0.26 * k_) / (1.37 + 0.21 * k_)
        c_('F', [(-5.24 - 0.7 * k_, ys_), (-5.24 - 0.7 * k_ + (-1.18 + 0.34 * k_) * u_, 2.545)], k=0, per=0.036, offs=(0.0,))
    for y_ in np.arange(0.62, 2.5, 0.125):
        c_('F', [(-5.7 - (y_ - 0.5) * 0.535, y_), (-6.32 - (y_ - 0.5) * 0.515, y_ - 0.3)], k=0, per=0.036, offs=(0.0,))
    c_('F', [(-6.29, 1.715), (-6.64, 1.535)], per=0.03, offs=(0.012,))
    c_('F', [(-6.285, 2.545), (-6.645, 2.385)], per=0.036, offs=(-0.017,))
    c_('F', [(-6.1, 2.552), (-7.28, 2.552)], gen=1.3, per=0.04, offs=(0.016,))
    kap('F', ('c', [(-6.9, 2.52), (-6.985, 2.52), (-7.005, 2.46), (-6.935, 2.425), (-6.885, 2.46)]), 0.04, vida=0.04)
    # Yatay kuyruğun üstündeki ve altındaki büyük levhalar
    kap('F', ('c', [(-5.057, 1.419), (-4.769, 1.112), (-4.74, 1.03), (-5.9, 1.04)]), 0.05, vida=0.045)
    c_('F', [(-4.625, 1.223), (-4.769, 1.112)], per=0.036, offs=(-0.017,))
    c_('F', [(-4.573, 1.184), (-4.67, 1.11), (-4.743, 1.034)], per=0.036, offs=(-0.017,))
    c_('F', [(-5.625, 1.158), (-5.625, 1.05)], per=0.034, offs=(-0.017,))
    kap('FL', ('c', [(-4.37, 0.863), (-4.496, 0.999), (-4.628, 0.896), (-4.53, 0.785), (-4.46, 0.785)]), 0.05, vida=0.036)
    kap('FL', ('c', [(-4.156, 0.613), (-4.362, 0.755), (-4.47, 0.652), (-4.318, 0.497)]), 0.03, vida=0.036)
    c_('F', [(-4.759, 0.952), (-4.59, 0.75), (-4.534, 0.731), (-4.393, 0.581)], vida=0.04, voff=(-0.02,))
    c_('F', [(-4.393, 0.581), (-4.393, 0.529), (-4.322, 0.459)])
    c_('F', [(-4.79, 0.952), (-4.858, 0.872), (-4.919, 0.764), (-4.919, 0.67), (-4.999, 0.543), (-5.037, 0.506), (-5.074, 0.496), (-5.121, 0.506), (-5.173, 0.538),
             (-5.366, 0.712), (-5.455, 0.712), (-5.629, 0.961)], vida=0.04, voff=(-0.021, 0.021))
    c_('F', [(-4.6, 0.727), (-4.915, 0.727)], k=0, vida=0.04, voff=(0.0,))
    c_('F', [(-5.074, 0.496), (-5.074, 0.442)])
    c_('F', [(-4.32, 0.446), (-5.49, 0.44)], vida=0.04, voff=(-0.016,))
    c_('F', [(-5.445, 0.7), (-5.431, 0.44)], vida=0.045, voff=(-0.02,))
    c_('F', [(-5.483, 0.712), (-5.492, 0.656), (-5.483, 0.435)], vida=0.045, voff=(0.02,))
    c_('F', [(-5.488, 0.477), (-5.535, 0.477), (-5.591, 0.43)], gen=1.2)
    c_('F', [(-5.572, 0.468), (-5.87, 0.97)], vida=0.045, voff=(-0.02, 0.02))
    c_('F', [(-5.53, 0.722), (-5.67, 0.722)], k=0, vida=0.045, voff=(0.0,))
    c_('F', [(-4.981, 0.94), (-5.037, 0.727), (-5.452, 0.851)], gen=1.7, k=1.2)
    c_('F', [(-3.9, 0.47), (-3.9, 0.62)], per=0.04, offs=(-0.02,))
    # Sağda kare kapaklar yok: öne kalkan levha dikişi, ona koşut perçin sıraları, iki küçük eğik kapak, yarıklı levhanın önünde dar plaka
    c_('FR', [(-4.278, 0.474), (-3.99, 0.7)], vida=0.045, voff=(0.02,))
    for z_, y_ in ((-4.43, 0.6), (-4.55, 0.735), (-4.635, 0.8), (-4.72, 0.9)):
        c_('FR', [(z_, y_), (z_ + 0.42, y_ + 0.33)], k=0, per=0.036, offs=(0.0,), kir=0.7)
    kap('FR', ('c', [(-4.799, 0.639), (-4.691, 0.607), (-4.717, 0.533), (-4.829, 0.571)]), 0.05, vida=0.036, ic=0.013)
    kap('FR', ('c', [(-4.638, 0.592), (-4.549, 0.563), (-4.57, 0.513), (-4.658, 0.539)]), 0.05)
    c_('FR', [(-4.99, 0.757), (-4.662, 0.747), (-4.611, 0.773)])
    kap('FR', ('c', [(-4.873, 0.946), (-4.831, 0.946), (-4.88, 0.795), (-4.931, 0.799), (-4.915, 0.871), (-4.89, 0.884)]), 0.03, vida=0.04)
    # Kanat (yerler üstten fotoğraftan; altında aynı kirişler ve kaburgalar). Ön kiriş çift çizgi, arka kiriş spoyler şeridinin önünden geçer
    SF_ONK = [(0.88, 1.56), (0.72, 1.76), (0.497, 2.0), (0.262, 2.28), (0.062, 2.506), (-0.174, 2.8), (-0.479, 3.176), (-0.844, 3.518), (-1.044, 3.753), (-1.4, 4.138), (-1.692, 4.5),
              (-2.108, 4.969)]
    SF_ONA = [(0.66, 1.66), (0.368, 2.0), (0.062, 2.376), (-0.209, 2.706), (-0.432, 2.988), (-0.76, 3.41), (-0.862, 3.512)]
    SF_ARK = [(-0.37, 1.02), (-0.7, 1.518), (-0.994, 2.0), (-1.37, 2.5), (-1.66, 2.885)]
    SF_ARD = [(-1.677, 2.89), (-2.077, 3.52), (-2.415, 4.0), (-2.738, 4.508), (-3.046, 4.954)]
    SF_SPO = [(-0.418, 0.9), (-0.7, 1.318), (-0.988, 1.753), (-1.147, 2.0), (-1.43, 2.41), (-1.57, 2.61)]

    def z_yol(yol_, x_):
        return np.interp(x_, [p_[1] for p_ in yol_], [p_[0] for p_ in yol_])

    c_('W', [(2.3, 0.76), (0.765, 0.76)], gen=1.2, per=0.04)
    c_('W', [(1.97, 0.6), (1.97, 0.87), (2.16, 0.87)], gen=1.3)  # hücum kenarı kaplamasının çevresi
    c_('W', [(0.88, 0.76), (0.88, 1.56), (1.23, 1.84)], gen=1.2, per=0.036, offs=(0.018,))
    c_('W', [(0.835, 1.6), (1.16, 1.86)], k=0, per=0.036, offs=(0.0,))
    c_('W', [(0.755, 0.645), (0.785, 0.76)])
    c_('W', [(0.765, 0.76), (0.765, 0.868)])
    c_('WU', [(0.795, 0.9), (0.795, 1.38), (0.68, 1.45), (0.66, 1.66)], per=0.036, offs=(-0.018,))
    c_('W', [(0.77, 0.868), (0.0, 0.852), (-0.35, 0.862), (-0.66, 0.862)], gen=1.2, per=0.04)
    c_('W', [(-0.275, 0.63), (-0.23, 0.845)], per=0.05, offs=(-0.018,))
    c_('W', [(-0.596, 0.62), (-0.6, 0.855)], per=0.05, offs=(0.018,))
    c_('W', SF_ONK, gen=1.2, per=0.036, offs=(-0.02, 0.02))
    c_('W', SF_ONA, per=0.036, offs=(-0.018,))
    c_('WU', [(0.7, 1.46), (-0.36, 1.03)], k=0, per=0.036, offs=(-0.018, 0.018))
    for a_, b_ in (((0.33, 2.235), (0.53, 2.39)), ((0.285, 2.306), (0.57, 2.51)), ((0.3, 2.385), (0.44, 2.495)), ((-0.15, 2.8), (0.07, 2.97)), ((-0.15, 2.87), (0.05, 3.055)),
                   ((-0.526, 3.282), (-0.36, 3.435)), ((-0.726, 3.459), (-0.51, 3.65)), ((-0.82, 3.624), (-0.6, 3.82)), ((-0.79, 3.655), (-0.575, 3.845)), ((-1.646, 4.508), (-1.49, 4.65))):
        c_('W', [a_, b_], k=0.55, per=0.034, offs=(0.0,))
    # Kirişler arasında açıklık boyunca perçin sıraları (ana bacak kaburgasından dış birleşime, oradan uca)
    for t_ in np.arange(1, 11) / 11:
        xs_, xe_ = 1.5 - 0.36 * t_, 3.5 - 0.62 * t_
        c_('W', [(z_yol(SF_ONA, max(x_, 1.66)) * (1 - t_) + z_yol(SF_ARK, x_) * t_ + max(0, 1.66 - x_) * 0.95 * (1 - t_), x_) for x_ in np.linspace(xs_, xe_, 5)], k=0, per=0.04, offs=(0.0,), kir=0.85)
    for t_ in np.arange(1, 9) / 9:
        xs_, xe_ = 3.54 - 0.62 * t_, 4.94 - 0.445 * t_
        c_('W', [(z_yol(SF_ONK, x_) * (1 - t_) + z_yol(SF_ARD, x_) * t_, x_) for x_ in np.linspace(xs_, xe_, 4)], k=0, per=0.04, offs=(0.0,), kir=0.85)
    for t_ in (0.4, 0.6, 0.8):
        x_ = 4.97 - 0.445 * t_
        c_('W', [(z_yol(SF_ONK, x_) * (1 - t_) + z_yol(SF_ARD, x_) * t_, x_), (-2.108 * (1 - t_) - 3.046 * t_, 4.955)], k=0, per=0.04, offs=(0.0,), kir=0.85)
    # Birkaç kaburga: kirişlere dik, silik
    for x_, r_ in ((2.12, 1), (2.52, 1), (2.96, 1), (3.86, 0), (4.22, 0), (4.6, 0)):
        z0_ = z_yol(SF_ONA if r_ else SF_ONK, x_)
        t_ = next(q_ for q_ in np.arange(0.2, 1.4, 0.01) if z0_ - 0.8 * q_ < z_yol(SF_ARK if r_ else SF_ARD, x_ - 0.6 * q_))
        c_('W', [(z0_, x_), (z0_ - 0.8 * t_, x_ - 0.6 * t_)], k=0, per=0.045, offs=(0.0,), kir=0.55)
    # Spoyler şeridi: önünde iki çizgi, arkasında kapak çizgisi, ucunda perçinli küçük levha
    c_('WU', SF_ARK, per=0.036, offs=(0.016,))
    c_('WL', SF_ARK, per=0.036, offs=(-0.018, 0.018))
    c_('WU', SF_SPO, gen=1.2, per=0.03, offs=(-0.014,))
    c_('WU', [(-1.57, 2.61), (-1.62, 2.575), (-1.655, 2.6)], per=0.03, offs=(0.012,))
    c_('WU', [(-0.68, 0.862), (-1.87, 2.74)])
    c_('WU', [(-1.545, 2.655), (-1.66, 2.83)], k=0, per=0.034, offs=(0.0,))
    c_('WU', [(-1.7, 2.6), (-1.84, 2.78)], k=0, per=0.034, offs=(-0.012, 0.012))
    # Dış birleşim, dışta arka kiriş, uçtaki eğik dikiş, uç
    c_('W', [(-0.868, 3.518), (-1.044, 3.376), (-1.4, 3.09), (-1.677, 2.89), (-1.908, 2.738), (-2.0, 2.67)], gen=1.2, per=0.036, offs=(-0.018, 0.018))
    c_('W', SF_ARD, gen=1.2, per=0.036, offs=(-0.018, 0.018))
    c_('W', [(z_ - 0.075, x_) for z_, x_ in SF_ARD], k=0, per=0.036, offs=(0.0,), kir=0.8)
    c_('W', [(-1.9, 2.77), (-2.06, 3.0), (-2.415, 3.5), (-2.76, 4.0), (-3.09, 4.508), (-3.377, 4.94)], per=0.036, offs=(0.018,))
    c_('W', [(-2.12, 4.954), (-2.677, 4.508)], gen=1.1, per=0.036, offs=(0.018,))
    c_('W', [(-1.71, 4.97), (-3.38, 4.977)], per=0.03, offs=(-0.014, 0.014))
    c_('W', [(-2.108, 4.97), (-2.06, 5.1)])
    # Flap ve kanatçık: menteşeye dik kaburgalar, firar kenarına kadar
    for x0_, xa_, xb_ in [(q_, 0.72, 2.635) for q_ in np.arange(0.86, 2.95, 0.088)] + [(q_, 2.67, 4.92) for q_ in np.arange(2.74, 5.2, 0.125)]:
        zh_ = -0.1957 - 0.6557 * x0_
        ta_, tb_ = max(0.0, (x0_ - xb_) / 0.66), min((zh_ + 0.871 + 0.593 * x0_) / 1.391, (x0_ - xa_) / 0.66)
        if tb_ - ta_ > 0.06:
            c_('W', [(zh_ - ta_, x0_ - 0.66 * ta_), (zh_ - tb_, x0_ - 0.66 * tb_)], k=0, per=0.045, offs=(0.0,), kir=0.75)
    kap('WU', ('d', 0.31, 1.085, 0.045), 0.05)
    kap('WU', ('d', 0.31, 1.085, 0.085), 0.03, k=0, vida=0.032, ic=0.0, r=0.0042)
    kap('W', ('k', -0.205, -0.09, 0.75, 0.825, 0.03), 0.04)
    # Kanat altı: ana takım kapakları (kök kapağı, bacak ve teker yuvası), askı yuvaları
    kap('WL', ('c', [(0.12, 0.66), (0.12, 1.37), (-0.86, 1.37), (-0.86, 0.66)]), -0.02, gen=1.3, vida=0.06)
    kap('WL', ('c', [(-0.3, 1.37), (-0.4, 2.5), (-0.42, 3.16), (-0.98, 3.16), (-0.96, 2.5), (-0.86, 1.37)]), -0.03, gen=1.3, vida=0.06)
    # Yatay kuyruk (bütünü hareketli): kiriş dikişleri, kaburgalar, uç
    c_('S', [(-4.7, 0.18), (-6.5, 2.03)], k=0, per=0.036, offs=(-0.0,))
    c_('S', [(-4.96, 0.18), (-6.51, 2.03)], per=0.036, offs=(-0.018, 0.018))
    c_('S', [(-5.46, 0.18), (-7.01, 2.03)], per=0.036, offs=(-0.018, 0.018))
    c_('S', [(-5.53, 0.25), (-5.53, 0.05)], per=0.036, offs=(-0.018,))
    for x_ in (0.43, 0.68, 0.84, 1.12, 1.4, 1.73):
        c_('S', [(-5.309 - x_ * 0.8378, x_), (-5.593 - x_ * 0.8378, x_ - 0.238)], k=0.9, per=0.045, offs=(0.012,))
    c_('S', [(-6.137, 1.585), (-6.421, 1.347)], k=0.9, per=0.045, offs=(0.012,))
    for x_ in np.arange(0.5, 2.02, 0.07):
        c_('S', [(-5.309 - x_ * 0.8378, x_), (-5.593 - x_ * 0.8378, x_ - 0.238)], k=0, per=0.045, offs=(0.0,), kir=0.75)
    for x_ in np.arange(0.35, 2.0, 0.27):
        c_('S', [(-4.81 - x_ * 0.8378, x_), (-5.1 - x_ * 0.8378, x_ - 0.24)], k=0, per=0.04, offs=(0.0,), kir=0.8)
    for t_ in (0.25, 0.5, 0.75):
        c_('S', [(-4.96 - 0.5 * t_, 0.18), (-6.51 - 0.5 * t_, 2.03)], k=0, per=0.04, offs=(0.0,))
    c_('S', [(-6.4, 2.03), (-7.52, 2.03)], per=0.036, offs=(-0.018,))

    # Sırttaki deliğin kenarı (iki yanda; içi zeytin yeşili astar)
    for a_, b_ in ((0.008, 0.057), (-0.057, -0.008)):
        kap('T', ('k', -2.783, -2.502, a_, b_, 0.002), 0.0)
    # Takım kapakları: burun (uzun kapak, çift sıra perçinle bölünür), ana bacak (eğik uzun levha), kök
    zb_ = (5.27, 5.102, 4.935, 4.768, 4.6, 4.432, 4.265, 4.098, 3.93)
    ya_ = (-0.6, -0.623, -0.646, -0.672, -0.709, -0.746, -0.78, -0.803, -0.827)
    yu_ = (-0.444, -0.475, -0.507, -0.538, -0.564, -0.588, -0.612, -0.636, -0.657)
    c_('D', [(z_, y_ + 0.022) for z_, y_ in zip(zb_, ya_)], k=0, per=0.04, offs=(0.0,))
    c_('D', [(z_, y_ - 0.02) for z_, y_ in zip(zb_, yu_)], k=0, per=0.04, offs=(0.0,))
    for z_ in (5.25, 5.0, 4.75, 4.5, 4.25, 3.95):
        i0_, i1_ = np.interp(-z_, [-q for q in zb_], ya_), np.interp(-z_, [-q for q in zb_], yu_)
        dik_('D', (z_,) if z_ in (5.25, 3.95) else (z_ - 0.018, z_ + 0.018), i1_ - 0.02, i0_ + 0.02, 0.034)
    c_('D', [(-0.575, -1.2), (-0.635, -0.767), (-0.665, -0.579), (-0.755, -0.41)], k=0, per=0.045, offs=(0.0,))
    c_('D', [(-0.825, -1.27), (-0.905, -0.961), (-0.928, -0.664), (-0.937, -0.42)], k=0, per=0.045, offs=(0.0,))
    for y_ in (-0.47, -0.62, -0.79, -0.96, -1.13):
        c_('D', [(np.interp(-y_, [0.41, 0.579, 0.767, 1.2], [-0.755, -0.665, -0.635, -0.575]), y_), (np.interp(-y_, [0.42, 0.664, 0.961, 1.27], [-0.937, -0.928, -0.905, -0.825]), y_ - 0.02)],
           k=0, per=0.045, offs=(-0.014, 0.014))

    # Yüzlerin maskeleri: gövde (frenlerle), kanat, yatay ve dikey kuyruk, kanat kökünün önü
    sf_fren = (pid == 5) & (ax > 0.38) & (ax < 0.6) & (z < -1.7) & (z > -2.57)
    sf_kok = fus & (z < -4.15) & (y > 0.425) & (ax < 0.11) & (np.abs(nx) > 0.4)
    sf_m = dict(gov=(fus & ~sf_kok) | sf_fren, kan=wing | ail | flp, yat=tailplane | elev, dik=fin | rud | sf_kok,
                kokp=(fus | wing) & (ax < 0.87) & (z > 1.62) & (z < 2.5) & (y > -0.33) & (y < 0.12), kapak=(pid == 5) & ~sf_fren)

if ADIM == 'dikis':
    # Genel ızgara silinir; dikiş, perçin ve kapaklar gerçek yerlerinde
    H[...] = 0
    cav[...] = 0
    SF_PER = np.zeros((RES, RES), np.float32)
    Y_ = sf_yuzler(x, y, z, nx, ny, nz, **sf_m)
    for yz_, pts_, k_ in SF_CIZ:
        for ad_ in sf_yuz(yz_):
            Y_[ad_].cizgi(pts_, **k_)
    for yz_, sk_, _, k_ in SF_KAP:
        for ad_ in sf_yuz(yz_):
            Y_[ad_].kapak(sk_, **k_)
    Hf_, Cf_, Pf_ = H.reshape(-1), cav.reshape(-1), SF_PER.reshape(-1)
    for a_ in Y_.values():
        Hf_[a_.i] = np.minimum(Hf_[a_.i], a_.h)
        Cf_[a_.i] = np.maximum(Cf_[a_.i], a_.c)
        Pf_[a_.i] = np.maximum(Pf_[a_.i], a_.p)
    # Levha hafif dalgalı (elle perçinlenmiş ince kaplama): parlama düz plastik gibi kaymasın
    H += 0.0007 * (fbm(x * 3.1, y * 3.1, z * 3.1, 2) - 0.5) * cover
    del Y_, Hf_, Cf_, Pf_

if ADIM == 'son':
    P2 = down(SF_PER)
    del SF_PER
    m2_ = {k_: down(v_.astype(np.float32)) > 0.5 for k_, v_ in sf_m.items()}
    Y2 = sf_yuzler(x2, y2, z2, nx2, ny2, nz2, **m2_)
    A2 = np.abs(x2)
    gov2, kan2, yat2, dik2 = m2_['gov'], m2_['kan'], m2_['yat'], m2_['dik']
    sf_yan = np.sign(x2)

    def orta(sd, yum=0.0035):
        # Şeklin kenarı: içeride 1, dışarıda 0, ~1 piksel yumuşak
        return np.clip(0.5 - sd / (2 * yum), 0, 1)

    def bas(a_, j, m, renk, mix=1.0):
        i = a_.i[j]
        w = (m * mix)[:, None]
        K[i] = K[i] * (1 - w) + renk * w

    def doldur(yuz, sk, renk, mix=1.0, yum=0.0035):
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = Y2[ad_].sekil(sk)
            bas(Y2[ad_], j, orta(sd, yum), renk, mix)

    def cerceve(yuz, sk, gen, renk, mix=1.0, ic=0.0):
        # Şeklin kenarı boyunca boyalı çizgi (gen: kalınlık; ic: içeri kayma)
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = Y2[ad_].sekil(sk)
            bas(Y2[ad_], j, orta(np.abs(sd + ic) - gen / 2), renk, mix)

    def serit(yuz, pts, gen, renk, mix=1.0):
        for ad_ in sf_yuz(yuz):
            for p0_, p1_ in zip(pts[:-1], pts[1:]):
                j, d, _, m = Y2[ad_].dogru(p0_, p1_, pay=gen + 0.03)
                bas(Y2[ad_], j, orta(np.abs(d) - gen / 2) * m, renk, mix)

    def yazi_(yuz, png, z0, v0, h, renk, mix=0.94, en=None, egim=0.0):
        # tools/blender/yazi maskesi; yan yüzde bakana göre soldan sağa. en: yazının boyu (yoksa maskenin oranı)
        im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', png + '.png'))
        im_.colorspace_settings.name = 'Non-Color'
        W_, H_ = im_.size
        tx_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
        w = en or h * W_ / H_
        ca, sa = math.cos(math.radians(egim)), math.sin(math.radians(egim))
        for ad_ in sf_yuz(yuz):
            a_ = Y2[ad_]
            sg = -1 if ad_[-1] == 'R' else 1
            R_ = math.hypot(w, h) / 2 + 0.02
            j = a_.sec(z0 - R_, z0 + R_, v0 - R_, v0 + R_)
            du, dv = sg * (z0 - a_.u[j]), a_.v[j] - v0
            U, V = (du * ca + dv * sa) / w + 0.5, (dv * ca - du * sa) / h + 0.5
            m = (U > 0) & (U < 1) & (V > 0) & (V < 1)
            j, U, V = j[m], U[m], V[m]
            # Alan ortalaması: maske çıkış pikselinden çok ince, 3 × 3 örnek
            t_ = 0
            for ou in (-0.33, 0, 0.33):
                for ov in (-0.33, 0, 0.33):
                    X_ = np.clip((U + ou * TXO / w) * W_, 0, W_ - 1).astype(np.int64)
                    Z_ = np.clip((V + ov * TXO / h) * H_, 0, H_ - 1).astype(np.int64)
                    t_ = t_ + tx_[Z_, X_] / 9
            bas(a_, j, np.clip(t_ * 1.15 - 0.08, 0, 1), renk, mix)

    def satir(yuz, z0, z1, v0, h, renk, tohum=0, mix=0.8):
        # Okunmayacak kadar küçük talimat yazısı: harf harf koyuluğu değişen satır
        for ad_ in sf_yuz(yuz):
            a_ = Y2[ad_]
            j = a_.sec(z0, z1, v0 - h, v0 + h)
            hc = np.floor(a_.u[j] / (0.62 * h)).astype(np.int64)
            g = hash3(hc, hc * 0 + tohum, hc * 0 + 5)
            bas(a_, j, orta(np.abs(a_.v[j] - v0) * a_.s[j] - h / 2) * np.where(g < 0.16, 0.0, 0.55 + 0.45 * g), renk, mix)

    def yum_(q):
        q = np.clip(q, 0, 1)
        return q * q * (3 - 2 * q)

    def bula(a_, n):
        for _ in range(n):
            a_ = (a_ + np.roll(a_, 1, 0) + np.roll(a_, -1, 0) + np.roll(a_, 1, 1) + np.roll(a_, -1, 1)) / 5
        return a_

    # ---- Zemin: açık gri boya; geniş solma, sıcak ve soğuk kayma, levha levha ton
    GRI = lin(0xB3B9B2)
    n_ge = fbm(x2 * 0.8 + 2, y2 * 0.8, z2 * 0.8, 3) - 0.5
    n_ta = fbm(x2 * 1.7 + 9, y2 * 1.7, z2 * 1.1, 3) - 0.5
    n_or = fbm(x2 * 5 + 1, y2 * 5, z2 * 5, 3)
    n_in = fbm(x2 * 19 + 4, y2 * 19, z2 * 19, 3)
    z_cr = [-7.3, -5.49, -4.27, -3.45, -2.53, -1.7, -1.08, -0.45, 0.35, 1.03, 1.78, 1.95, 2.6, 3.28, 3.48, 4.18, 4.605, 4.77, 5.3]
    iz_ = np.searchsorted(z_cr, z2)
    y_es = np.interp(z2, [-5.5, -4.2, -3.45, -2.54, -2.53, -2.02, -1.42, -0.45, 1.5, 3.4, 5.3], [0.405, 0.42, 0.475, 0.537, 0.494, 0.546, 0.594, 0.655, 0.675, 0.69, 0.4])
    y_or = np.interp(z2, [-5.5, -2.56, -1.4, -0.5, 0.1, 0.8, 1.87, 3.3, 4.2, 4.95, 5.26], [0.045, 0.058, -0.12, -0.02, 0.02, 0.07, 0.085, 0.09, 0.175, 0.255, 0.225])
    y_al = np.interp(z2, [-5.5, -4.2, -1.7, -0.4, 0.8, 1.78, 3.4, 5.3], [-0.35, -0.39, -0.45, -0.42, -0.36, -0.31, -0.38, -0.45])
    iy_ = (y2 > y_es).astype(np.int64) + (y2 > y_or) + (y2 > y_al)
    h_g = hash3(iz_ + 11, iy_ + 3, sf_yan.astype(np.int64) * (iy_ != 0) * (iy_ != 3) + 5)
    h_g = np.where(z2 < -5.49, 0.05, h_g).astype(np.float32)
    # Kanat ve yatay kuyruk: hücum kenarı, kirişler arası, dümenler; açıklıkta birkaç levha
    d_on = z2 - np.interp(A2, [0.6] + [p_[1] for p_ in SF_ONK], [0.88] + [p_[0] for p_ in SF_ONK])
    d_ar = z2 - np.interp(A2, [0.6] + [p_[1] for p_ in SF_ARK + SF_ARD], [-0.12] + [p_[0] for p_ in SF_ARK + SF_ARD])
    d_me = z2 + 0.1757 + 0.6557 * A2
    ik_ = (d_on > 0).astype(np.int64) + (d_ar > 0) + (d_me > 0)
    s_ku = A2 - 0.79 * (z2 + 0.868)  # kirişlere dik kaburga boyunca sabit: dış birleşim 3,518
    ix_ = np.where(ik_ == 2, (A2 > 1.03 + 0.406 * (z2 + 0.36)).astype(np.int64) + (A2 > 0.86) + (s_ku > 2.62) + (s_ku > 3.518) + (s_ku > 5.92), np.where(
        ik_ == 3, np.searchsorted([0.76, 1.72, 2.42, 2.95, 3.72, 4.58], A2), np.where(ik_ == 1, (A2 > 0.86).astype(np.int64) + (s_ku > 3.518), np.searchsorted([0.7, 2.65], A2))))
    h_k = hash3(ix_ + 21, ik_ + 7, sf_yan.astype(np.int64) + 2 * (ny2 > 0))
    # Yatay kuyruk: hücum kenarı, kirişler arası (dışta bir ek), arkada kaburgalar arası, uç
    z_yk = -4.96 - 0.8378 * (A2 - 0.18)
    s_yk = A2 - 0.838 * z2  # kirişe dik kaburga boyunca sabit
    iy_k = np.where(A2 > 2.03, 1, np.where(z2 > z_yk, 2, np.where(z2 > z_yk - 0.5, 3 + (s_yk > 6.728), 5 + np.searchsorted([4.449 + 1.702 * q_ for q_ in (0.43, 0.68, 0.84, 1.12, 1.4, 1.73)], s_yk))))
    yz_h = sf_yan.astype(np.int64) + 2 * (ny2 > 0)
    h_y = 0.5 + 0.6 * (hash3(iy_k + 51, iy_k * 0 + 3, yz_h) - 0.5)
    d_k1 = z2 - np.interp(y2, [0.9, 1.37, 2.71], [-4.78, -5.2, -6.42])
    d_k2 = z2 - np.interp(y2, [0.45, 1.1, 2.65], [-5.5, -5.96, -6.78])
    # Dikey kuyruk: hücum kenarı mavimsi, kirişler arası açık, dümen koyuca
    d_du = (z2 + 5.86 + 0.5 * (y2 - 0.5)) < 0
    h_d = np.where(d_k1 > 0, 0.22, np.where(d_k2 > 0, 0.72, np.where(d_du, -0.12, 0.55))).astype(np.float32)
    h_ = np.where(kan2, 0.5 + 0.75 * (h_k - 0.5), np.where(yat2, h_y, np.where(dik2, h_d, h_g)))
    # Levhanın sıcak ya da soğuk kayması
    hu_ = np.where(kan2, hash3(ix_ + 61, ik_ + 9, yz_h), np.where(yat2, hash3(iy_k + 71, iy_k * 0 + 5, yz_h), np.where(dik2, np.where((d_k1 > 0) | d_du, 0.14, 0.62), np.where(z2 < -5.49, 0.25, hash3(iz_, iy_ + 9, sf_yan.astype(np.int64))))))
    col3 = GRI * ((1 + 0.12 * n_ge) * (1 + 0.15 * (h_ - 0.5)))[..., None]
    col3 = col3 * (1 + n_ta[..., None] * np.array([0.05, 0.008, -0.055], np.float32)) * (1 + np.where(kan2 | yat2, 0.03, 0.1)[..., None] * (hu_[..., None] - 0.5) * np.array([1, 0, -1], np.float32))
    K = col3.reshape(-1, 3).astype(np.float32)
    del col3
    # Kapaklar kendi tonunda (sonradan boyanmış, değiştirilmiş levha)
    for yz_, sk_, ton_, _ in SF_KAP:
        if ton_:
            for ad_ in sf_yuz(yz_):
                j, sd, _, _ = Y2[ad_].sekil(sk_)
                K[Y2[ad_].i[j]] *= (1 + orta(sd) * ton_ * 1.5)[:, None]
    # Ana birleşim şeridi ve dudağın altı açık ton
    for ad_ in ('GL', 'GR'):
        j, sd, _, _ = Y2[ad_].sekil(('c', [(-0.42, 0.64), (-0.43, 0.5), (-0.39, 0.36), (-0.378, 0.25), (-0.395, 0.15), (-0.435, 0.07), (-0.435, -0.04), (-0.476, -0.04), (-0.476, 0.64)]))
        K[Y2[ad_].i[j]] *= (1 + 0.14 * orta(sd))[:, None]

    # ---- Çıplak metal: gökten mavi, yerden kahverengi yansıma; fırça izi. metal2: metal payı
    metal2 = np.zeros(TEX * TEX, np.float32)
    g_ = ny2 + 0.18 * (n_ta + n_ge)

    def yansi(q, yerler, renkler):
        # Yüzün eğimine göre yansıyan renk (yer kahvesi, ufuk açığı, gök mavisi)
        r_ = np.stack([lin(c__) for c__ in renkler])
        return np.stack([np.interp(q, yerler, r_[:, k_]) for k_ in range(3)], -1)

    mt_ = yansi(g_, [-0.7, -0.1, 0.15, 0.5, 0.85], [0x62574E, 0x9C9189, 0xA8A39F, 0x8A9097, 0x778591])
    mt_ = (mt_ * (1 + 0.26 * (fbm(x2 * 5, y2 * 26, z2 * 5, 3) - 0.5) + 0.14 * (n_or - 0.5))[..., None]).reshape(-1, 3).astype(np.float32)

    def metal_(yuz, sk, koyu=1.0, yum=0.004):
        for ad_ in sf_yuz(yuz):
            j, sd, _, _ = Y2[ad_].sekil(sk)
            i, m = Y2[ad_].i[j], orta(sd, yum)
            K[i] = K[i] * (1 - m[:, None]) + mt_[i] * koyu * m[:, None]
            metal2[i] = np.maximum(metal2[i], m)

    f_ = lambda a_: a_.reshape(-1)
    xf, yf, zf, nyf, nxf, nzf, Af, govf = f_(x2), f_(y2), f_(z2), f_(ny2), f_(nx2), f_(nz2), f_(A2), f_(gov2)
    # Dudak halkası: üst yarısı metal, altı boyalı
    m_ = orta(5.3 - zf) * orta(0.045 - yf, 0.006) * govf
    K = K * (1 - m_[:, None]) + mt_ * m_[:, None]
    metal2 = np.maximum(metal2, m_)
    # Metalle boyanın sınırı: ince koyu dikiş
    m_ = orta(np.abs(yf - 0.043) - 0.0012, 0.003) * orta(5.3 - zf) * govf
    K *= (1 - 0.5 * m_)[:, None]
    metal_('Y', ('c', SF_SILAH), 0.78)
    metal_('K', ('c', SF_KOK), np.array([0.70, 0.66, 0.58], np.float32))
    for ad_ in ('KL', 'KR'):
        j, sd, _, _ = Y2[ad_].sekil(('c', SF_KOK))
        K[Y2[ad_].i[j]] *= (1 + orta(sd) * (np.interp(Y2[ad_].v[j] + 0.05 * (f_(n_or)[Y2[ad_].i[j]] - 0.5), [-0.29, -0.18, -0.06, 0.07], [0.62, 0.84, 1.10, 1.30]) - 1))[:, None]
    # Kanat kökünün hücum kenarı kaplaması
    m_ = orta(1.97 - zf, 0.005) * orta(Af - 0.87, 0.005) * orta(0.60 - Af, 0.006) * (yf < 0.0) * (f_(kan2) | govf) * (zf < 2.45)
    # Üstü gökten koyu mavi, altı yerden aydınlanır (yoksa gölgede simsiyah kalıyor)
    K = K * (1 - m_[:, None]) + mt_ * np.interp(f_(g_), [-0.75, -0.2, 0.25], [1.7, 1.15, 0.72])[:, None].astype(np.float32) * m_[:, None]
    metal2 = np.maximum(metal2, m_)
    # Hava frenleri: kendi kaplaması metal, üstü mavi, altı kahve
    fr_ = f_(down(sf_fren.astype(np.float32))) * orta(np.abs(zf + 2.14) - 0.42)
    frr = yansi(yf + 0.05 * f_(n_ta), [-0.38, -0.2, 0.0, 0.12, 0.22, 0.31], [0x776B5F, 0x8F8375, 0xC2BCB4, 0xB3B2B2, 0x7F8CA0, 0x65758E])
    frr = frr * (1 + 0.22 * (f_(n_in) - 0.5) + 0.16 * (f_(n_or) - 0.5))[:, None]
    K = K * (1 - fr_[:, None]) + frr * fr_[:, None]
    metal2 = np.maximum(metal2, fr_)
    SF_FRV = [(-1.823, 0.27), (-1.928, 0.27), (-2.028, 0.265), (-2.132, 0.265), (-2.232, 0.26), (-2.332, 0.26), (-2.432, 0.255), (-2.528, 0.255), (-1.845, 0.166), (-1.932, 0.166), (-2.041, 0.166),
              (-2.171, 0.166), (-2.406, 0.166), (-2.528, 0.166), (-2.319, 0.118), (-1.85, 0.083), (-2.015, 0.031), (-2.054, 0.066), (-2.419, 0.066), (-2.528, 0.066), (-1.858, 0.009), (-2.11, 0.001),
              (-2.167, 0.018), (-2.215, 0.001), (-2.315, -0.021), (-2.363, 0.009), (-1.967, -0.047), (-2.054, -0.047), (-2.132, -0.047), (-2.237, -0.047), (-2.415, -0.047), (-2.523, -0.047),
              (-1.863, -0.073), (-1.867, -0.152), (-1.971, -0.13), (-2.232, -0.13), (-2.315, -0.091), (-2.315, -0.16), (-2.406, -0.125), (-2.502, -0.152), (-1.863, -0.225), (-1.95, -0.225),
              (-2.041, -0.225), (-2.137, -0.212), (-2.25, -0.204), (-2.432, -0.208), (-2.523, -0.199), (-2.11, -0.26), (-2.21, -0.256), (-2.315, -0.256), (-2.402, -0.252), (-2.467, -0.256),
              (-1.937, -0.291), (-2.163, -0.295), (-2.437, -0.308), (-2.523, -0.308)]
    for z0_, y0_ in SF_FRV:
        for ad_ in ('YL', 'YR'):
            j, sd, _, _ = Y2[ad_].daire(z0_, y0_, 0.0062, 0.03)
            i = Y2[ad_].i[j]
            K[i] *= (1 - 0.26 * np.clip(1 - sd / 0.018, 0, 1) * fr_[i])[:, None]
            bas(Y2[ad_], j, orta(sd, 0.004) * fr_[i], lin(0x54504C), 0.75)
    # Kuyruk borusunun kaplaması: ısı görmüş çıplak metal. Üstte mavi, arka uçta mor, altta kahve; boyuna dalgalı bantlar ve is
    rb_ = np.hypot(xf, yf - 0.03)
    is_ = orta(zf + 5.492, 0.003) * govf * (rb_ < np.where(zf > -5.605, 0.376, 0.353)) * (1 - orta(np.maximum(-5.63 - zf + 0.25 * (yf - 0.27), 0.27 - yf), 0.003))
    sy_ = (yf - 0.03) / np.maximum(rb_, 0.1) + 0.12 * f_(n_ta)
    bo_ = yansi(sy_, [-0.9, -0.5, -0.1, 0.2, 0.5, 0.75, 0.97], [0xA99880, 0x94836F, 0x786A5D, 0x928C86, 0x8590A0, 0x748599, 0x5E728A])
    # Isı bantları: ortada açık bej, arka uçta mor; boyuna dalgalı şeritler
    bo_ *= (1 + 0.16 * np.exp(-((zf + 5.78) / 0.07) ** 2) - 0.10 * np.exp(-((zf + 5.68) / 0.035) ** 2))[:, None]
    mo_ = (np.clip((-5.86 - zf) / 0.14, 0, 1) * np.clip((sy_ + 0.5) / 0.9, 0, 1) * 0.36)[:, None]
    bo_ = bo_ * (1 - mo_) + lin(0x837C8E) * mo_
    b1_ = f_(fbm(z2 * 34, (y2 - 0.03) * 1.3 + 4 * sf_yan, z2 * 0 + 1, 3))
    bo_ = bo_ * (0.92 + 0.55 * (b1_ - 0.45) + 0.18 * (f_(n_or) - 0.5))[:, None]
    # İs: yanda delikler hizasında koyu duman, arka uçta ve üstte yer yer
    bo_ *= (1 - 0.42 * np.exp(-((yf + 0.02) / 0.085) ** 2) * np.clip((zf + 5.98) / 0.2, 0, 1) * (0.55 + 0.7 * f_(n_or)))[:, None]
    bo_ *= (1 - 0.30 * np.clip((-5.97 - zf) / 0.09, 0, 1) * (0.5 + 0.9 * f_(n_or)))[:, None]
    # Ağzın kenarı isten simsiyah
    ag_ = np.clip((-6.052 - zf) / 0.008, 0, 1)[:, None]
    bo_ = bo_ * (1 - 0.85 * ag_) + lin(0x1C1A19) * 0.85 * ag_
    K = K * (1 - is_[:, None]) + bo_ * is_[:, None]
    metal2 = np.maximum(metal2, 0.85 * is_)
    # Karın çıkıntısının arka ucu: sıcaktan pembemsi kahve
    ko_ = np.clip((-5.32 - zf) / 0.1, 0, 1) * govf * (Af < 0.14) * (yf < -0.29) * (1 - is_)
    K *= 1 - (1 - np.array([0.88, 0.80, 0.74], np.float32)) * ko_[:, None]
    del bo_, b1_, sy_, rb_

    # ---- Siyah: burnun üstü, ön camın dibi, sırttaki anten levhaları
    SIYAH = lin(0x312F2C)
    si_ = (SIYAH * (1 + 0.55 * (n_or - 0.5) + 0.5 * n_ge)[..., None]).reshape(-1, 3)
    siyah2 = np.zeros(TEX * TEX, np.float32)

    def siyah_(m, i=None):
        i = slice(None) if i is None else i
        K[i] = K[i] * (1 - m[:, None]) + si_[i] * m[:, None]
        siyah2[i] = np.maximum(siyah2[i], m)

    hw_ = np.interp(zf, [3.4, 3.5, 3.75, 4.05, 4.4, 4.8, 5.1, 5.3, 5.45, 5.52], [0.324, 0.314, 0.294, 0.272, 0.244, 0.206, 0.177, 0.157, 0.143, 0.136])
    siyah_(orta(Af - hw_ - 0.004 * (f_(n_in) - 0.5)) * orta(3.42 - zf) * (nyf > 0.1) * (yf > 0.3) * govf)
    for ad_ in ('GL', 'GR'):
        for sk_ in (('c', [(3.47, 0.72), (3.47, 0.654), (3.0, 0.664), (2.68, 0.688), (3.0, 0.7), (3.41, 0.712)]),
                    ('c', [(-0.2, 1.4), (-0.2, 0.637), (-0.47, 0.626), (-0.47, 1.4)]), ('c', [(-0.503, 1.4), (-0.503, 0.624), (-1.0, 0.606), (-1.44, 0.584), (-1.44, 1.4)])):
            j, sd, _, _ = Y2[ad_].sekil(sk_)
            siyah_(orta(sd), Y2[ad_].i[j])
            if sk_[1][0][0] < 0:
                bas(Y2[ad_], j, orta(np.abs(sd + 0.01) - 0.009, 0.005), lin(0x1D1B19), 0.6)  # kenarında kir
    for z0_, x0_, z1_, x1_, h_c, g_c in ((4.352, 0.026, 4.324, 0.076, 0.0028, 0.9), (4.324, 0.076, 4.372, 0.103, 0.0021, 0.8), (4.884, -0.163, 4.908, -0.136, 0.0024, 0.8), (4.92, -0.132, 4.992, -0.108, 0.0016, 0.6),
                                         (4.844, -0.193, 4.852, -0.177, 0.0017, 0.6), (4.928, -0.091, 4.924, -0.073, 0.0016, 0.55), (4.44, -0.209, 4.456, -0.194, 0.0016, 0.55), (4.992, -0.07, 4.984, -0.058, 0.0016, 0.55),
                                         (5.088, -0.125, 5.092, -0.088, 0.0016, 0.6), (5.092, -0.064, 5.088, -0.04, 0.0014, 0.55), (5.088, -0.18, 5.108, -0.148, 0.0014, 0.6), (5.044, 0.026, 5.072, 0.069, 0.0016, 0.6),
                                         (5.072, 0.069, 5.088, 0.112, 0.0021, 0.7), (5.104, 0.046, 5.128, 0.088, 0.0014, 0.5), (5.128, 0.118, 5.14, 0.13, 0.0021, 0.6), (5.108, 0.149, 5.124, 0.164, 0.0021, 0.6),
                                         (5.272, -0.028, 5.264, -0.005, 0.0016, 0.6), (5.32, 0.011, 5.324, 0.046, 0.0033, 0.95), (5.24, -0.109, 5.252, -0.091, 0.0016, 0.5), (5.24, -0.145, 5.248, -0.135, 0.0017, 0.5),
                                         (5.364, -0.159, 5.36, -0.121, 0.0028, 0.85), (5.36, -0.121, 5.344, -0.096, 0.0017, 0.7), (5.404, -0.042, 5.404, 0.004, 0.0014, 0.55), (5.412, 0.004, 5.424, 0.016, 0.0017, 0.6),
                                         (5.224, 0.113, 5.224, 0.127, 0.0017, 0.55), (5.45, 0.085, 5.468, 0.1, 0.0022, 0.6), (5.43, 0.118, 5.442, 0.132, 0.0022, 0.6), (5.45, -0.028, 5.458, -0.018, 0.0022, 0.55),
                                         (4.676, -0.057, 4.684, -0.05, 0.0031, 0.6), (4.976, 0.124, 4.98, 0.134, 0.0017, 0.55), (5.22, -0.012, 5.24, -0.007, 0.0021, 0.55), (5.064, -0.138, 5.052, -0.13, 0.0017, 0.5),
                                         (5.26, -0.076, 5.276, -0.066, 0.0016, 0.45), (5.108, -0.13, 5.108, -0.118, 0.0016, 0.45), (4.532, -0.212, 4.544, -0.2, 0.0017, 0.5), (4.448, -0.222, 4.46, -0.211, 0.0017, 0.5)):
        j, d_, _, m = Y2['T'].dogru((z0_, x0_), (z1_, x1_), pay=0.02)
        bas(Y2['T'], j, orta(np.abs(d_) - h_c) * m, lin(0xB6AC9A), g_c)
    # Dikey kuyruğun yalıtkan başlığı krem; hücum kenarında siyah koruma şeridi
    ba_ = orta(2.552 - yf, 0.002) * f_(dik2)
    K = K * (1 - ba_[:, None]) + lin(0xCAC5B8) * (1 + 0.12 * (f_(n_or) - 0.5) + 0.10 * f_(n_ge))[:, None] * ba_[:, None]
    zi_ = np.interp(yf, [2.55, 2.64, 2.72, 2.757, 2.783, 2.8], [-6.185, -6.268, -6.352, -6.43, -6.52, -6.62])
    yi_ = np.interp(zf, [-6.87, -6.84, -6.6, -6.45], [2.83, 2.79, 2.786, 2.772])
    siyah_(np.maximum(orta(zi_ - zf), orta(yi_ - yf) * (zf > -6.86)) * ba_)
    doldur('F', ('c', [(-7.1, 2.628), (-7.31, 2.66), (-7.31, 2.6)]), lin(0x9F9788), 0.5, 0.01)
    # Anten levhasındaki hava alma yarığı
    SF_YAR = np.zeros(TEX * TEX, np.float32)
    for ad_ in ('YL', 'YR'):
        j, sd, _, _ = Y2[ad_].cokgen([(-0.52, 0.705), (-0.76, 0.692), (-0.76, 0.65), (-0.67, 0.655)])
        bas(Y2[ad_], j, orta(np.abs(sd - 0.002) - 0.0025, 0.002) * (Y2[ad_].v[j] < 0.69), lin(0x8F8B80), 0.75)
        bas(Y2[ad_], j, orta(sd), lin(0x15110D))
        SF_YAR[Y2[ad_].i[j]] = np.maximum(SF_YAR[Y2[ad_].i[j]], orta(sd))
    SF_YAR = SF_YAR.reshape(TEX, TEX)

    # ---- Kırmızı ve sarı işaretler, uyarılar (birlik işareti yok)
    KIRMIZI, SARI, KREM, YAZI = lin(0xAA2524), lin(0xD1A42A), lin(0xD6D3C4), lin(0x2D2924)
    serit('G', [(0.8, 1.35), (0.8, 0.088)], 0.05, KIRMIZI, 0.96)
    serit('G', [(-1.4, 0.59), (-1.4, -0.12)], 0.05, KIRMIZI, 0.96)
    for yz_, sk_ in SF_SARI:
        cerceve(yz_, sk_, 0.023, SARI, 0.96, -0.009)
    oval = ('k', 4.09, 4.24, -0.545, -0.3, 0.07)
    cerceve('Y', oval, 0.016, KIRMIZI, 0.95)
    kap_ic = ('k', 4.13, 4.2, -0.47, -0.37, 0.008)
    cerceve('Y', kap_ic, 0.006, YAZI, 0.6)
    satir('Y', 4.12, 4.21, -0.34, 0.018, KIRMIZI, 3)
    # Sol yan
    cerceve('YL', ('d', 3.42, 0.455, 0.072), 0.015, KIRMIZI)
    doldur('YL', ('d', 3.42, 0.455, 0.048), KIRMIZI)
    for k_ in range(3):
        satir('YL', 3.29 + 0.03 * (k_ == 2), 3.44, 0.29 - 0.028 * k_, 0.018, KIRMIZI, 7 + k_)
    doldur('YL', ('k', 1.965, 2.195, 0.612, 0.662, 0.004), KIRMIZI)
    doldur('YL', ('c', [(2.18, 0.638), (2.13, 0.652), (2.13, 0.644), (1.99, 0.644), (1.99, 0.632), (2.13, 0.632), (2.13, 0.622)]), SARI)
    satir('YL', 2.96, 3.18, 0.605, 0.018, YAZI, 21)
    satir('Y', 2.17, 2.44, 0.787, 0.017, YAZI, 81)
    cerceve('Y', ('k', 2.255, 2.355, 0.737, 0.772, 0.004), 0.005, YAZI, 0.75)
    satir('Y', 2.27, 2.34, 0.754, 0.015, YAZI, 82, 0.85)
    satir('Y', 2.24, 2.36, 0.723, 0.014, YAZI, 83, 0.85)
    satir('YL', 2.99, 3.15, 0.578, 0.018, YAZI, 22)
    satir('YL', 2.38, 2.5, 0.632, 0.018, YAZI, 23)
    satir('YL', 4.0, 4.16, 0.268, 0.018, YAZI, 24)
    satir('YL', 4.02, 4.16, 0.243, 0.018, YAZI, 25)
    satir('YL', 4.86, 5.1, -0.33, 0.016, YAZI, 26)
    # Uyarı üçgenleri
    for ad_, (cz_, cy0, cy1, yg_) in (('YL', (1.96, 0.435, 0.265, 0.12)), ('YR', (2.65, 0.59, 0.43, 0.125))):
        uc = [(cz_ + yg_, cy0), (cz_ - yg_, cy0), (cz_, cy1)]
        doldur(ad_, ('c', uc), KREM)
        ic_ = 0.014
        doldur(ad_, ('c', [(cz_ + yg_ - ic_ * 1.9, cy0 - ic_), (cz_ - yg_ + ic_ * 1.9, cy0 - ic_), (cz_, cy1 + ic_ * 1.9)]), KIRMIZI)
        for k_ in range(3):
            satir(ad_, cz_ - 0.055 + 0.014 * k_, cz_ + 0.055 - 0.014 * k_, cy0 - 0.035 - 0.026 * k_, 0.016, KREM, 30 + k_)
    doldur('YR', ('d', 4.105, -0.04, 0.034), KIRMIZI)
    j, sd, _, _ = Y2['GL'].sekil(('k', 0.035, 0.28, 0.775, 1.2, 0.01))
    bas(Y2['GL'], j, orta(np.abs(sd) - 0.008) * orta(0.047 - xf[Y2['GL'].i[j]]), KIRMIZI)
    serit('T', [(0.028, 0.054), (0.287, 0.054)], 0.016, KIRMIZI)
    # Kurtarma oku (sol): sarı, siyah kenarlı
    oa, ob = np.array([2.61, 0.32]), np.array([2.215, 0.605])
    od = (ob - oa) / np.linalg.norm(ob - oa)
    on_ = np.array([-od[1], od[0]])
    govde_ok = [oa + on_ * 0.036, ob - od * 0.115 + on_ * 0.036, ob - od * 0.115 + on_ * 0.075, ob, ob - od * 0.115 - on_ * 0.075, ob - od * 0.115 - on_ * 0.036, oa - on_ * 0.036]
    ok_ = ('c', [tuple(p_) for p_ in govde_ok])
    doldur('YL', ok_, SARI)
    cerceve('YL', ok_, 0.007, YAZI, 0.8)
    yazi_('YL', 'f84f_kurtar', *(oa + od * 0.19), 0.042, YAZI, 0.92, None, math.degrees(math.atan2(od[1], -od[0])))
    # Levhalardaki yazılar
    for ad_, z0_ in (('YL', 0.645), ('YR', 0.455)):
        for k_ in range(3):
            satir(ad_, z0_ - 0.045 + 0.01 * (k_ == 1), z0_ + 0.045 - 0.01 * (k_ == 1), 0.44 - 0.024 * k_, 0.017, YAZI, 40 + k_, 0.9)
        for s_ in (1, -1):
            cerceve(ad_, ('k', z0_ + s_ * 0.035 - 0.014, z0_ + s_ * 0.035 + 0.014, 0.32, 0.36, 0.006), 0.006, YAZI, 0.7)
    for z0_, z1_, y0_ in ((-0.69, -0.59, 0.32), (-0.69, -0.61, 0.297), (-1.29, -1.19, 0.148), (-1.28, -1.21, 0.124)):
        satir('Y', z0_, z1_, y0_, 0.016, YAZI, int(-z0_ * 100), 0.85)
    satir('KL', 2.03, 2.25, -0.255, 0.017, YAZI, 50, 0.9)
    satir('KR', 2.03, 2.25, -0.24, 0.017, YAZI, 50, 0.9)
    satir('Y', 1.85, 2.03, -0.565, 0.016, KIRMIZI, 51, 0.85)
    cerceve('YL', ('k', 1.98, 2.21, -0.69, -0.61, 0.006), 0.006, YAZI, 0.5)
    satir('YL', 2.0, 2.19, -0.65, 0.018, KIRMIZI, 52, 0.9)
    satir('YL', -2.67, -2.55, -0.285, 0.016, YAZI, 53, 0.85)
    for k_ in range(4):
        satir('F', -5.75, -5.655, 0.89 - 0.022 * k_, 0.016, YAZI, 60 + k_, 0.85)
    # Servis adı, buzz numarası, kuyruk numarası
    yazi_('YL', 'f84f_usaf', 3.879, -0.042, 0.28, YAZI, 0.92, 2.64)
    yazi_('YR', 'f84f_usaf', 3.772, -0.017, 0.28, YAZI, 0.92, 2.64)
    yazi_('Y', 'f84f_fs642', -4.862, 0.066, 0.31, YAZI, 0.92, 1.225)
    yazi_('Y', 'f84f_jet', -5.13, -0.245, 0.048, lin(0xC02A26), 0.97, 0.63)
    yazi_('F', 'f84f_seri', -5.835, 1.47, 0.22, lin(0xEDE8D8), 0.97, 1.05)
    # Kanat üstü: basılmaz işareti (sol), uçlarda küçük uyarılar; spoyler ızgarası (iki sıra oval delik)
    sol_ = Y2['WU']
    sl_ = xf[sol_.i] > 0
    el_ = [(0.49, 1.455), (0.47, 1.52), (0.44, 1.58), (0.44, 1.655), (0.47, 1.73), (0.49, 1.79), (0.32, 1.79), (0.22, 1.755), (0.07, 1.745), (0.07, 1.475), (0.2, 1.48), (0.34, 1.455)]
    j, sd, _, _ = sol_.sekil(('c', el_))
    bas(sol_, j, orta(np.abs(sd) - 0.009) * sl_[j], KIRMIZI, 0.95)
    j, sd, _, _ = sol_.sekil(('k', 0.44, 0.8, 1.583, 1.655, 0.004))
    bas(sol_, j, orta(sd) * sl_[j], KIRMIZI, 0.95)
    for k_, x0_ in enumerate((5.065, 5.02)):
        satir('WU', -2.7 + 0.03 * k_, -2.47 - 0.03 * k_, x0_, 0.02, (KIRMIZI, YAZI)[k_], 70 + k_)
    # ---- Kir ve yıpranma
    cv, gr2 = f_(cav2), f_(groove2)
    halo = f_(bula(cav2, 14))
    ho = np.clip(halo * 3.2, 0, 1) * yum_((f_(n_or) - 0.3) / 0.35)
    KIR = np.array([0.80, 0.735, 0.655], np.float32)
    K *= 1 - (1 - KIR) * (0.75 * ho)[:, None]
    gh = cav2.reshape(TEX // 4, 4, TEX // 4, 4).mean((1, 3))
    gh = f_(bula(np.repeat(np.repeat(bula(gh, 7), 4, 0), 4, 1), 6))
    gh = np.clip(gh * 5.5, 0, 1) * yum_((f_(fbm(x2 * 3.1 + 6, y2 * 3.1, z2 * 3.1, 3)) - 0.40) / 0.24) * (1 - siyah2) * (1 - 0.7 * metal2)
    K *= 1 - (1 - np.array([0.83, 0.765, 0.68], np.float32)) * (gh * np.where(f_(kan2 | yat2), 0.85, 0.5))[:, None]
    d_sp = zf - np.interp(Af, [p_[1] for p_ in SF_SPO], [p_[0] for p_ in SF_SPO])
    bn_ = np.clip(d_sp / 0.012, 0, 1) * np.clip((0.085 - d_sp) / 0.04, 0, 1) * (Af > 0.95) * (Af < 2.7) * (nyf > 0.3) * f_(kan2)
    K *= 1 - (1 - np.array([0.86, 0.79, 0.71], np.float32)) * (bn_ * (0.5 + 0.8 * f_(n_or)))[:, None]
    dk = np.clip(cv * 1.75, 0, 1) * (0.7 + 0.4 * f_(n_or))
    K = K * (1 - 0.74 * dk[:, None]) + lin(0x3B332A) * 0.34 * dk[:, None]
    ph_ = np.clip(f_(bula(P2, 4)) * 3.2, 0, 1) * yum_((f_(fbm(x2 * 6 + 2, y2 * 6, z2 * 6, 3)) - 0.40) / 0.22) * np.where(f_(kan2 | yat2), 1.0, 0.5) * (1 - siyah2) * (1 - 0.6 * metal2)
    K *= 1 - (1 - np.array([0.80, 0.745, 0.67], np.float32)) * (0.75 * ph_)[:, None]
    pr = np.clip(f_(P2) * 1.2, 0, 1) * (0.66 + 0.55 * f_(n_or))
    K = K * (1 - 0.84 * pr[:, None]) + lin(0x35302A) * 0.34 * pr[:, None]
    # Yağmur izleri: yanlarda yukarıdan aşağı ince, kısa çizgiler; yer yer yoğun, çoğu yerde yok
    yn = np.clip(np.abs(nxf) * 1.5 - 0.35, 0, 1) * (govf | f_(dik2)) * (1 - 0.6 * siyah2) * (1 - 0.85 * metal2)
    s1 = f_(fbm(z2 * 25, y2 * 3.6 + 5 * sf_yan, z2 * 0 + 3, 3))
    s2 = f_(fbm(z2 * 58, y2 * 6.5 + 9 * sf_yan, z2 * 0 + 7, 2))
    yg_ = yum_((f_(fbm(z2 * 1.4 + 7, y2 * 1.9 + 3 * sf_yan, z2 * 0 + 2, 3)) - 0.42) / 0.26)
    iz1 = (np.clip((s1 - 0.5) / 0.22, 0, 1) * 0.6 + np.clip((s2 - 0.55) / 0.2, 0, 1) * 0.4) * (0.18 + 0.82 * yg_)
    K *= 1 - (1 - np.array([0.86, 0.835, 0.80], np.float32)) * (0.78 * iz1 * yn)[:, None]
    K *= (1 + 0.035 * np.clip((0.46 - s1) / 0.2, 0, 1) * yn)[:, None]
    # Soluk lekeler: boyanın yamalı matlaşması (birkaç santimden avuç içi kadar)
    lk_ = f_(fbm(x2 * 7.5 + 3, y2 * 7.5, z2 * 6 + 8, 4))
    K *= (1 + (0.045 * np.clip((lk_ - 0.56) / 0.12, 0, 1) - 0.045 * np.clip((0.42 - lk_) / 0.12, 0, 1)) * np.where(f_(kan2 | yat2 | dik2), 0.7, 1.0))[:, None]
    # Akıntı lekeleri: dikişlerin ve kapakların altından aşağı
    for z0_, z1_, yb_, boy_, k_ in ((3.05, 3.3, 0.08, 0.5, 0.5), (3.0, 3.24, -0.25, 0.4, 0.4), (2.1, 2.45, -0.3, 0.5, 0.6), (1.75, 1.95, -0.3, 0.45, 0.5), (1.2, 1.72, -0.33, 0.35, 0.5),
                                    (0.2, 0.9, -0.37, 0.3, 0.45), (3.44, 3.7, -0.33, 0.35, 0.35), (4.55, 4.85, -0.3, 0.3, 0.3), (-0.6, -0.95, 0.03, 0.12, 0.35), (-2.4, -2.62, -0.36, 0.25, 0.4),
                                    (-1.0, -1.75, -0.44, 0.25, 0.35), (2.62, 2.9, -0.64, 0.16, 0.6), (-4.2, -4.35, 0.0, 0.35, 0.3), (-5.35, -5.52, 0.2, 0.5, 0.35)):
        z0_, z1_ = min(z0_, z1_), max(z0_, z1_)
        a_ = np.clip(1 - (yb_ - yf) / boy_, 0, 1) * (yf < yb_) * np.clip((zf - z0_) / 0.04, 0, 1) * np.clip((z1_ - zf) / 0.04, 0, 1) * (np.abs(nxf) > 0.15) * govf
        ne = np.clip((0.5 * s1 + 0.5 * s2 - 0.40) / 0.16, 0, 1)
        K *= 1 - (1 - np.array([0.62, 0.57, 0.50], np.float32)) * (a_ * ne * k_ * 1.3)[:, None]
    # Karın: toz ve yağ, arkaya doğru çizgili
    kr = yum_((-0.25 - nyf) / 0.6) * govf
    kn = f_(fbm(x2 * 9, y2 * 3, z2 * 1.1 + 5, 3))
    K *= 1 - (1 - np.array([0.845, 0.815, 0.77], np.float32)) * (kr * (0.55 + 0.9 * np.clip((kn - 0.42) / 0.3, 0, 1)))[:, None]
    # Kanat: akış yönünde kir, dikişlerin gerisinde; altı biraz daha kirli
    kw = f_(kan2 | yat2)
    wn = f_(fbm(x2 * 13, y2 * 0, z2 * 1.3 + 2, 3))
    K *= 1 - (1 - np.array([0.85, 0.82, 0.78], np.float32)) * (kw * np.clip((wn - 0.48) / 0.24, 0, 1) * (0.34 + 0.6 * (nyf < 0)))[:, None]
    # Kanat kökünde ayak izi ve sürtünme
    ko = kw * (nyf > 0.3) * np.clip((1.5 - Af) / 0.7, 0, 1) * np.clip((f_(n_or) - 0.42) / 0.25, 0, 1)
    K *= 1 - (1 - np.array([0.86, 0.84, 0.82], np.float32)) * 0.6 * ko[:, None]
    # Dökülmüş boya: kanat kaplamasının üst kenarı, kapak eşiği, arka gövdenin orta dikişi, hücum kenarları
    hi_ = f_(fbm(x2 * 30, y2 * 30, z2 * 30, 3))
    yk_ = np.clip(1 - np.abs(yf - f_(y_or) - 0.004) / 0.016, 0, 1) * (zf < 1.87) * 1.0 + np.clip(1 - np.abs(yf - f_(y_es)) / 0.014, 0, 1) * 0.7 * (zf > -1.4)
    yk_ = yk_ * govf * (np.abs(nxf) > 0.3) * np.clip((f_(fbm(x2 * 0, y2 * 0, z2 * 6 + 3 * sf_yan, 2)) - 0.45) / 0.2, 0, 1)
    le_ = np.clip((nzf - 0.72) / 0.2, 0, 1) * (kw | f_(dik2)) * 0.5
    dok = np.clip((hi_ - (0.80 - 0.27 * np.maximum(yk_, le_))) / 0.05, 0, 1) * (np.maximum(yk_, le_) > 0.08) * (1 - siyah2) * 0.85 * (1 - govf * (np.minimum(np.abs(zf - 0.8), np.abs(zf + 1.4)) < 0.03))
    K = K * (1 - dok[:, None]) + lin(0xB9C0C6) * dok[:, None]
    for z0_, x0_, bz_, bx_ in ((1.02, 0.748, 0.10, 0.016), (1.3, 0.75, 0.09, 0.011), (0.94, 0.765, 0.05, 0.022), (0.888, 1.02, 0.011, 0.055), (0.89, 1.19, 0.013, 0.03), (0.9, 1.4, 0.022, 0.018),
                               (0.888, 1.54, 0.014, 0.02), (1.05, 1.655, 0.035, 0.035), (1.12, 1.72, 0.02, 0.02), (0.72, 1.77, 0.035, 0.034), (0.665, 1.505, 0.013, 0.045), (0.75, 1.42, 0.02, 0.013),
                               (0.4, 1.95, 0.022, 0.03), (0.355, 2.02, 0.022, 0.04), (0.135, 2.29, 0.03, 0.04), (0.09, 2.37, 0.018, 0.03), (0.175, 2.43, 0.03, 0.045), (0.12, 2.5, 0.03, 0.02),
                               (0.44, 0.87, 0.024, 0.014), (0.06, 0.846, 0.06, 0.010), (0.3, 0.853, 0.05, 0.007), (-0.22, 0.843, 0.016, 0.02), (-0.03, 1.09, 0.014, 0.03), (0.02, 1.13, 0.02, 0.012),
                               (0.768, 0.81, 0.010, 0.035), (-0.55, 3.32, 0.02, 0.02), (-0.83, 3.62, 0.02, 0.03)):
        j, _, _, _ = Y2['WU'].daire(z0_, x0_, max(bz_, bx_) * 1.7)
        i = Y2['WU'].i[j]
        q_ = np.hypot((Y2['WU'].u[j] - z0_) / bz_, (Y2['WU'].v[j] - x0_) / bx_)
        # İki kanatta aynı yerde ama başka biçimde
        g_k = f_(fbm(x2 * 34 + 7, y2 * 34, z2 * 34, 3))[i] if len(i) else 0
        bas(Y2['WU'], j, np.clip((0.95 - q_ + 3.2 * (g_k - 0.5)) / 0.3, 0, 1), lin(0x687088), 0.72)
    # Dikey kuyruğun kökünde ve kapak kenarlarında astarı görünen küçük soyulmalar (sarımsı, pembemsi)
    for yz_, z0_, y0_, bz_, by_, rk_ in (('F', -4.80, 0.79, 0.018, 0.10, 0xB9AE8A), ('F', -5.28, 0.60, 0.035, 0.02, 0xBBA988), ('F', -4.41, 0.60, 0.02, 0.035, 0xC6BCBE),
                                         ('F', -4.66, 0.86, 0.03, 0.02, 0xC0B4B2), ('F', -5.25, 1.335, 0.05, 0.012, 0xC4BFB6), ('YL', 3.27, 0.09, 0.012, 0.03, 0xC9C7C0), ('YR', 3.3, 0.1, 0.012, 0.03, 0xC9C7C0),
                                         ('YL', 3.43, 0.1, 0.05, 0.008, 0xC4C2BB), ('Y', 1.2, 0.082, 0.05, 0.008, 0xBFC3C4), ('Y', 0.15, 0.015, 0.06, 0.009, 0xBFC3C4),
                                         ('Y', 2.47, 0.716, 0.05, 0.009, 0xB4BCCB), ('Y', 1.93, 0.717, 0.035, 0.011, 0xB4BCCB), ('Y', 1.775, 0.765, 0.013, 0.026, 0xB4BCCB), ('Y', 1.692, 0.87, 0.011, 0.024, 0xB4BCCB),
                                         ('Y', 2.738, 0.93, 0.008, 0.03, 0xB4BCCB), ('Y', 2.722, 0.765, 0.012, 0.018, 0xC6A9A2)):
        for ad_ in sf_yuz(yz_):
            j, sd, _, _ = Y2[ad_].daire(z0_, y0_, max(bz_, by_) * 1.6)
            i = Y2[ad_].i[j]
            q_ = np.hypot((Y2[ad_].u[j] - z0_) / bz_, (Y2[ad_].v[j] - y0_) / by_)
            bas(Y2[ad_], j, np.clip((1.05 - q_ + 2.6 * (hi_[i] - 0.52)) / 0.25, 0, 1), lin(rk_), 0.75)
    # Hücum kenarında böcek ve toz: hafif koyu, benekli
    K *= (1 - 0.12 * np.clip((nzf - 0.45) / 0.4, 0, 1) * (kw | f_(dik2)) * f_(n_in))[:, None]
    # İnce kir lekeleri her yerde
    K *= (1 - 0.10 * np.clip((f_(n_in) - 0.6) / 0.2, 0, 1) - 0.05 * np.clip((f_(n_or) - 0.55) / 0.2, 0, 1))[:, None]
    col = K.reshape(TEX, TEX, 3)
    SF_KIR = np.clip(ho * 0.6 + iz1 * yn * 0.4 + kr * 0.6 + dk * 0.5, 0, 1).reshape(TEX, TEX)
    SF_SIY, SF_MET, SF_DOK = siyah2.reshape(TEX, TEX), metal2.reshape(TEX, TEX), dok.reshape(TEX, TEX)
    del Y2, K, mt_, si_

if ADIM == 'parlaklik':
    # Yarı parlak boya: yer yer cilası gitmiş; metal parlak, siyah mat, kir mat
    spec = 0.44 + 0.22 * (fbm(x2 * 2.3 + 11, y2 * 2.3, z2 * 2.3, 3) - 0.5) + 0.12 * (h_ - 0.5)
    spec = spec * (1 - 0.45 * SF_KIR)
    spec = spec * (1 - SF_MET) + (0.56 + 0.3 * (n_or - 0.5)) * SF_MET
    spec = spec * (1 - SF_SIY) + (0.12 + 0.12 * (n_or - 0.5)) * SF_SIY
    spec = spec * (1 - 0.35 * np.clip(P2, 0, 1)) + 0.15 * SF_DOK
    spec = spec * (1 - 0.9 * SF_YAR)
