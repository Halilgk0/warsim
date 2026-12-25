# FV433 Abbot / FV430 ailesinin yürüyüş takımı ve ortak küçük parçalar (2026-12-25, falcon modelcisi). Kullanan: toplar/falcon.py.
#   - Palet: 13,5 inç sınıfı tek pimli çelik bakla (merdiven biçimi: kılavuz dişinin iki yanında zincir dişlisi pencereleri),
#     ortasında lastik pabuç, pim uçları yanlardan taşan yuvarlak başlar. Düzey 0 sürekli kuşak, düzey 1 pabuç, diş, pim başı.
#   - Beş çift yürüyüş tekeri (dolgu lastik, çanak disk, sekiz delik), aynı tekerden avara, 16 dişli çift çember zincir dişlisi
#     (önde), iki dönüş makarası, burulma çubuğu kolları, ilk ve son tekerde amortisör, tamponlar.
#   - Palet ve yürüyüş takımı boyası (track_paint: baklanın yerel koordinatında bölgeler).
# Ölçüler: falcon plan.md (kullanıcının görsellerinden çözülen kameralarla, gerçek yan fotoğraflarla denetlendi).
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; yer y = 0 (pabuç yüzü). Her şey sol yan için kurulur, sağ yan aynalanır.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import numpy as np
from mathutils import Vector, Matrix
import toplar_kit as K
import _m113 as H
import _sovpalet as SP
from toplar_kit import *  # noqa: F401,F403
from _m113 import (box, boxr, cyl, cylp, prism, plate, frame_of, lerp, poly, strip, Drop, DropIf, plate2s, open_box, lathe_sec,
                   rounded, cull_hidden, weld)  # noqa: F401
from _sovpalet import nut, nut_ring, nut_line, rv, rv_line, lathe_s, loft, quad, surf  # noqa: F401

# ---------------------------------------------------------------- ölçüler
XC = 1.095                                   # palet ortası
WZ = (2.693, 1.913, 1.225, 0.537, -0.151)    # yürüyüş tekerleri (önden arkaya)
WY, WR, WRIM = 0.350, 0.305, 0.266           # merkez yüksekliği, lastik ve jant yarıçapı
IZ, IY = -0.862, 0.580                       # avara
SZ, SY, TEETH = 3.405, 0.603, 16             # zincir dişlisi
RZ, RY, RR = (2.290, 0.180), 0.815, 0.118    # dönüş makaraları
TW = 0.290                                   # bakla eni (pim başları ±0,172)
EIN, EOUT, EPAD = 0.017, 0.014, 0.028        # pim çizgisinden içe, çelik dışa, pabuç yüzüne
SPEC = SP.TrackSpec(pitch=0.1175, width=TW, ein=EIN, eout=EOUT, grouser=0.0, horn=(0.052, 0.034, 0.05), paths=(0.030, 0.140))
HX = 0.80                                    # alt gövde yanı (yürüyüş takımı bağlantıları)

TRACK_C = SP.TRACK_C       # 0x3B3129: palet çeliği (boya kancası tanır)
PAD_C = 0x232120           # lastik pabuç
WIN_C = SP.WIN_C
LINKS = []                 # (xc, p0, p1): boya kancası baklaları bulur


def sides(g):
    """Sol yan (+x) ve onun aynası: for s in sides(g): ... (bağlam içinde)."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            yield s


def loop_nodes():
    w = WR + EIN
    return ([((IZ, IY), w, 0.0)] + [((z, WY), w, 0.0) for z in sorted(WZ)] + [((SZ, SY), ('S', TEETH), 0.012)]
            + [((RZ[0], RY), RR + EIN, 0.040), ((RZ[1], RY), RR + EIN, 0.008)])


def pins():
    return SP.track_pins(loop_nodes(), SPEC)


# ---------------------------------------------------------------- UV adalarını azaltma
KES = []                   # son turdaki adalar (ölçüm)


def kes(g, dens=100.0, marg=7.4, passes=4):
    """(_type94.kes'in kopyası.) Tek dokuda U biçimli yaylar, halkalar ve uzun kıvrık şeritler sınır dikdörtgenlerinin çoğunu boş bırakır. Bu işlev koşucunun
    UV gruplamasını (parça ve ağırlık başına izdüşüm yönleri) yaklaşık kurar, boşluğu çok olan adaları enine keser: kesilen
    yerde köşeler ikilenir, biçim ve üçgen sayısı değişmez. Kırığı görünecek yerden (eğri geniş yüzey) kesmez."""
    V = np.array(g.V, np.float64)
    nf = len(g.F)
    lt = np.array([len(f) for f in g.F], np.int64)
    lv = np.array([v for f in g.F for v in f], np.int64)
    lf = np.repeat(np.arange(nf), lt)
    st = np.concatenate([[0], np.cumsum(lt)])
    nx = np.arange(len(lv)) + 1
    nx[st[1:] - 1] = st[:-1]
    c = np.cross(V[lv], V[lv[nx]])
    N = np.zeros((nf, 3))
    for k in range(3):
        N[:, k] = np.bincount(lf, c[:, k], nf)
    AR = np.linalg.norm(N, axis=1) / 2
    N /= np.maximum(2 * AR, 1e-15)[:, None]
    C = np.stack([np.bincount(lf, V[lv, k], nf) for k in range(3)], 1) / lt[:, None]
    lvl, cls, part = np.array(g.flvl), np.array(g.fcls), np.array(g.fpart)
    W = np.ones(nf)
    W[lvl == 1] = 0.8
    W[lvl >= 2] = 0.45
    W[cls == GLASS] = 0.4
    W[(N[:, 1] < -0.6) & (cls != DIAL)] = 0.3
    W[cls == DIAL] = 5.0
    # izdüşüm yönleri: smart_project'in yaptığı gibi (en büyük yüzden başla, 29° içindekilerin ortalaması, 58° dışında yenisi)
    grp = np.zeros(nf, np.int64)
    PN = []
    ch, cl = math.cos(math.radians(29)), math.cos(math.radians(58))
    for key in sorted({(int(a), float(b)) for a, b in zip(part, W)}):
        idx = np.nonzero((part == key[0]) & (W == key[1]))[0]
        idx = idx[np.argsort(-AR[idx], kind='stable')]
        n = N[idx]
        tag = np.zeros(len(idx), bool)
        pn, dirs, best = n[0], [], np.full(len(idx), -1.0)
        extra = np.zeros(len(idx), bool)
        while True:
            m = (~tag & (n @ pn > ch)) | extra
            tag |= m
            av = n[m].sum(0)
            if np.linalg.norm(av) > 1e-9:
                dirs.append(av / np.linalg.norm(av))
                best = np.maximum(best, n @ dirs[-1])
            if tag.all():
                break
            j = np.nonzero(~tag)[0]
            j = j[np.argmin(best[j])]
            if best[j] >= cl or len(dirs) > 60:
                break
            pn = n[j]
            extra = np.zeros(len(idx), bool)
            extra[j] = True
        grp[idx] = len(PN) + np.argmax(n @ np.array(dirs).T, 1)
        PN += dirs
    PN = np.array(PN)
    ang = np.radians(np.arange(0, 90, 5.0))
    CS, SN = np.cos(ang), np.sin(ang)
    REF = np.radians(np.concatenate([np.arange(-2.5, 2.6, 0.5), np.arange(-0.4, 0.5, 0.1)]))
    lvn = lv.copy()
    src = np.arange(len(V))
    ncut = 0
    for turn in range(passes):
        # bağlı bileşenler: aynı yönde, ortak köşeli yüzler
        _, kk = np.unique(lvn * len(PN) + grp[lf], return_inverse=True)
        lab = np.arange(nf)
        while True:
            m = np.full(kk.max() + 1, nf)
            np.minimum.at(m, kk, lab[lf])
            l2 = np.full(nf, nf)
            np.minimum.at(l2, lf, m[kk])
            l2 = np.minimum(l2, lab)
            l2 = np.minimum(l2, l2[l2])
            if (l2 == lab).all():
                break
            lab = l2
        o = np.argsort(lab, kind='stable')
        us, u0 = np.unique(lab[o], return_index=True)
        u1 = np.append(u0[1:], nf)
        vo = np.argsort(lvn, kind='stable')
        vs = np.searchsorted(lvn[vo], np.arange(lvn.max() + 2))
        cuts = []
        KES.clear()
        cost = real = 0.0
        for a, b in zip(u0, u1):
            fs = o[a:b]
            k = dens * W[fs[0]]
            pn = PN[grp[fs[0]]]
            t = np.cross(pn, (0, 1, 0) if abs(pn[1]) < 0.8 else (1, 0, 0))
            t /= np.linalg.norm(t)
            q = np.cross(pn, t)
            B = np.stack([t, q], 1) * k
            ar = AR[fs].sum() * k * k
            real += ar

            def rect2(fs):
                ls = np.concatenate([np.arange(st[f], st[f + 1]) for f in fs])
                P = V[src[lvn[ls]]] @ B
                X = P[:, :1] * CS + P[:, 1:] * SN
                Y_ = -P[:, :1] * SN + P[:, 1:] * CS
                dx, dy = np.ptp(X, 0), np.ptp(Y_, 0)
                cst = (dx + marg) * (dy + marg)
                j = int(np.argmin(cst))
                an = ang[j] + REF
                cr, sr = np.cos(an), np.sin(an)
                X = P[:, :1] * cr + P[:, 1:] * sr
                Y_ = -P[:, :1] * sr + P[:, 1:] * cr
                dx, dy = np.ptp(X, 0), np.ptp(Y_, 0)
                cst = (dx + marg) * (dy + marg)
                j = int(np.argmin(cst))
                return cst[j], an[j], dx[j], dy[j], ls

            def parts_of(fs, L):
                """Etiketlenmiş yüzlerin bağlı parçaları (ortak köşe)."""
                own = {}
                par = list(range(len(fs)))

                def root(i):
                    while par[i] != i:
                        par[i] = par[par[i]]
                        i = par[i]
                    return i
                for i, f in enumerate(fs):
                    for v in lvn[st[f]:st[f + 1]].tolist():
                        q_ = (v, int(L[i]))
                        if q_ in own:
                            par[root(i)] = root(own[q_])
                        else:
                            own[q_] = i
                R_ = np.array([root(i) for i in range(len(fs))])
                return [fs[R_ == r] for r in np.unique(R_)]

            todo = [(fs, 0)]
            while todo:
                fs, depth = todo.pop()
                c0, a0, dx, dy, ls = rect2(fs)
                ar = AR[fs].sum() * k * k
                if c0 - ar < 260 or len(fs) < 2 or depth > 7 or max(dx, dy) < 24:
                    KES.append((fs, c0, ar))
                    cost += c0
                    continue
                cand = []

                def dene(lb, comps):
                    L = lb(C[fs])
                    ps = parts_of(fs, L) if comps else [fs[L == q_] for q_ in np.unique(L)]
                    if len(ps) < 2:
                        return
                    cc = sum(rect2(x)[0] for x in ps)
                    if cc < 0.90 * c0 and c0 - cc > 110:
                        cand.append((cc, len(cand), lb, ps))

                small = len(fs) <= 70
                for (ax, ln) in (((math.cos(a0), math.sin(a0)), dx), ((-math.sin(a0), math.cos(a0)), dy)):
                    d3 = (B[:, 0] * ax[0] + B[:, 1] * ax[1]) / k
                    up = np.unique(np.round(C[fs] @ d3, 5))
                    if len(up) < 2:
                        continue
                    mid = (up[1:] + up[:-1]) / 2
                    mid = mid[up[1:] - up[:-1] > 1e-4]
                    if len(mid) > 11:
                        w_ = np.linspace(up[0], up[-1], 13)[1:-1]
                        mid = np.unique(mid[np.abs(mid[:, None] - w_).argmin(0)])
                    for i, t0 in enumerate(mid):
                        dene(lambda P, d=d3, t0=t0: (P @ d > t0).astype(int), small)
                        if small and c0 - ar > 900:
                            for t1 in mid[i + 1:]:
                                dene(lambda P, d=d3, t0=t0, t1=t1: (P @ d > t0).astype(int) + (P @ d > t1).astype(int), True)
                # halka: ortası boşsa dilimlere
                if len(fs) >= 14:
                    ls_ = np.concatenate([np.arange(st[f], st[f + 1]) for f in fs])
                    Q = V[src[lvn[ls_]]]
                    m0 = (Q.min(0) + Q.max(0)) / 2
                    r_ = np.linalg.norm((C[fs] - m0) @ B / k, axis=1)
                    if r_.min() > 0.3 * r_.max():
                        for n_ in (4, 6, 8, 10, 12):
                            dene(lambda P, n_=n_, m0=m0: np.floor((np.arctan2((P - m0) @ B[:, 1], (P - m0) @ B[:, 0]) / (2 * math.pi) + 1.0001) * n_).astype(int) % n_, False)
                cand.sort(key=lambda t_: t_[:2])
                done = False
                for (cc, _, lb, ps) in cand[:12]:
                    L = lb(C[fs])
                    vl = {}
                    for i, f in enumerate(fs):
                        for v in lvn[st[f]:st[f + 1]].tolist():
                            vl.setdefault(v, set()).add(int(L[i]))
                    cv = np.array([v for v, q_ in vl.items() if len(q_) > 1], np.int64)
                    bad = False
                    if len(cv):
                        # kesikte buluşan yüz çiftlerinin kırıklığı ve kesiğin boyu
                        cvs = set(cv.tolist())
                        adj = np.unique(np.concatenate([lf[vo[vs[v]:vs[v + 1]]] for v in cv]))
                        LA = lb(C[adj])
                        ed = {}
                        for i, f in enumerate(adj):
                            q_ = lvn[st[f]:st[f + 1]].tolist()
                            for j in range(len(q_)):
                                e = (q_[j], q_[(j + 1) % len(q_)])
                                if e[0] in cvs and e[1] in cvs:
                                    ed.setdefault((min(e), max(e)), []).append(i)
                        ce = [(e, ff) for e, ff in ed.items() if len(ff) == 2 and LA[ff[0]] != LA[ff[1]]]
                        wd = sum(float(np.linalg.norm(V[src[e[0]]] - V[src[e[1]]])) for e, _f in ce) / max(1, len(ps) if len(np.unique(L)) > 2 else 1)
                        am = 25.0 if wd < 0.045 else 9.0 if wd < 0.10 else 4.0 if wd < 0.17 else 2.2
                        if cls[fs[0]] == RUBBER:
                            am = min(am, 3.0)       # lastiğin parlak yanında kesik görünüyor
                        for e, ff in ce:
                            an = math.degrees(math.acos(max(-1.0, min(1.0, float(N[adj[ff[0]]] @ N[adj[ff[1]]])))))
                            if am < an < 38.5:
                                bad = True
                                break
                    if bad:
                        continue
                    if len(cv):
                        cuts.append((cv, lb))
                    todo += [(x, depth + 1) for x in ps]
                    done = True
                    break
                if not done:
                    KES.append((fs, c0, ar))
                    cost += c0
        # kesikleri uygula: köşenin ilk etiketi eskisinde kalır, öbür etiketler ikiz köşe alır
        for (cv, lb) in cuts:
            for v in cv:
                ls = vo[vs[v]:vs[v + 1]]
                L = lb(C[lf[ls]])
                for w_ in np.unique(lvn[ls]):
                    m = lvn[ls] == w_
                    for q_ in np.unique(L[m])[1:]:
                        lvn[ls[m & (L == q_)]] = len(src)
                        src = np.append(src, src[w_])
        ncut += len(cuts)
        print(f'KES tur {turn} ada {len(us)} maliyet {cost / 1e3:.0f}k gercek {real / 1e3:.0f}k kesik {len(cuts)} kose +{len(src) - len(V)}', flush=True)
        if len(cuts) < 12:
            break
    g.V = [g.V[i] for i in src.tolist()]
    ll = lvn.tolist()
    g.F = [tuple(ll[st[i]:st[i + 1]]) for i in range(nf)]


# ---------------------------------------------------------------- palet
def _sec(w, ei, eo, rail, rt=0.008):
    """Bakla kesiti: dış yüz, iç yüz (teker yolu) ve iki yanda yükselen ray."""
    c, r0 = 0.007, w - rt
    return [(-w + c, eo), (w - c, eo), (w, eo * 0.4), (w, -rail), (r0, -rail), (r0, -ei), (-r0, -ei), (-r0, -rail), (-w, -rail), (-w, eo * 0.4)]


def track(g, P, pitch):
    """Palet (sol yan; g aynalanmış olabilir): P pim noktaları (z, y), saat yönünün tersi."""
    n = len(P)
    S0, S1 = _sec(TW / 2 - 0.004, 0.013, 0.008, 0.014), _sec(TW / 2 + 0.002, EIN, EOUT, 0.031)
    rings, frames = [], []
    for i in range(n):
        p0, p1 = P[i], P[(i + 1) % n]
        u = (p1 - p0).normalized()
        ua = (p1 - P[i - 1]).normalized()
        nn, na = Vector((u.y, -u.x)), Vector((ua.y, -ua.x))
        rings.append([(XC + a, p0.y + b * na.y, p0.x + b * na.x) for a, b in S0])
        for t in (0.17, 0.83):
            q = p0.lerp(p1, t)
            rings.append([(XC + a, q.y + b * nn.y, q.x + b * nn.x) for a, b in S1])
        frames.append((H.shoe_frame(XC, p0, ua), H.shoe_frame(XC, p0.lerp(p1, 0.5), u), p0, p1))
    m, step = len(rings), 15                 # beşer baklalık parçalar (UV'de içi boş halka ada olmasın)
    ns = len(S0)
    for i0 in range(0, m, step):
        bm = bmesh.new()
        R = [[bm.verts.new(p) for p in rings[(i0 + j) % m]] for j in range(min(step, m - i0) + 1)]
        for A, B in zip(R, R[1:]):
            for k in range(ns):
                k2 = (k + 1) % ns
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, TRACK_C, PAINT)
    hh, hw, hl = SPEC.horn
    for (Mp, Mc, p0, p1) in frames:
        z, y = (p0 + p1) / 2
        if y > 0.80 and -0.55 < z < 2.95:    # üst kol: çamurluğun içinde, görünmez
            continue
        with g.at(Mc), g.lvl(1):
            H._pad(_Col(g, PAD_C), 0.105, pitch * 0.42, -EOUT + 0.0001, -EPAD, 0.010)
            down = (g.Ms[-1].to_3x3() @ Vector((0, -1, 0))).normalized()
            prism(Drop(g, tuple(down)), [(-hl / 2, EIN), (hl / 2, EIN), (hl * 0.3, EIN + hh), (-hl * 0.3, EIN + hh)], -hw / 2, hw / 2, 'zy',
                  TRACK_C, PAINT)
        with g.at(Mp):
            for sg, lv in ((1, 1), (-1, 2)):  # pim başları: kısa, ucu pahlı silindir
                with g.at(Sc(sg, 1, 1)):
                    lathe(g, (0, -0.001, 0), 'x', [(0.019, TW / 2 - 0.006), (0.019, 0.161), (0.013, 0.168), (0.0, 0.169)], TRACK_C, PAINT, n=8, lvl=lv)
            with g.lvl(2):                    # menteşe kulakları (rayın yanında)
                for a in (0.122, -0.122):
                    boxr(Drop(g, tuple((g.Ms[-1].to_3x3() @ Vector((0, -1, 0))).normalized())), a - 0.016, a + 0.016, 0.010, 0.026, -0.014, 0.014, TRACK_C, PAINT)


class _Col:
    """put()'ta rengi değiştirir (H._pad kendi rengini yazar)."""

    def __init__(self, g, col):
        self._g, self._col = g, col

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, col=None, *a, **k):
        self._g.put(bm, self._col, *a, **k)


# ---------------------------------------------------------------- tekerler
def _tyre(g, z, y, x0, x1, R, Rr, n=36, lvl=None):
    t = [(Rr, x0), (R - 0.017, x0), (R - 0.005, x0 + 0.006), (R, x0 + 0.019), (R, x1 - 0.019), (R - 0.005, x1 - 0.006), (R - 0.017, x1), (Rr, x1)]
    lathe_s(g, (0, y, z), 'x', t, RUBBER_C, RUBBER, n=n, sectors=6, lvl=lvl)


def hexpts(r, a0=0.0, n=6):
    """Düzgün çokgenin (z, y) köşeleri."""
    return [(r * math.cos(a0 + 2 * math.pi * k / n), r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def wheel_pair(g, z, y, a0=0.0):
    """Çift yürüyüş tekeri (sol yan): dış teker 1,120–1,230, iç teker 0,955–1,065; pres çanak disk, koninin üstünde sekiz yuvarlak
    delik, sekiz bijon, altı köşe göbek flanşı (altı cıvata) ve silindir kapak. Avara da aynı tekerdir."""
    _tyre(g, z, y, 1.120, 1.230, WR, WRIM)
    _tyre(g, z, y, 0.955, 1.065, WR, WRIM, n=30, lvl=1)
    disc = [(WRIM, 1.228), (0.263, 1.235), (0.253, 1.234), (0.247, 1.215), (0.224, 1.193), (0.166, 1.172), (0.113, 1.168), (0.110, 1.180),
            (0.070, 1.183)]
    lathe_sec(g, (0, y, z), 'x', disc, 32)
    # iki tekerin arası (kılavuz dişinin yolu) ve iç disk (gövdeye bakar)
    lathe_sec(g, (0, y, z), 'x', [(WRIM, 1.065), (0.200, 1.069), (0.196, 1.093), (0.200, 1.116), (WRIM, 1.120)], 24, lvl=1)
    lathe_sec(g, (0, y, z), 'x', [(0.0, 0.985), (0.09, 0.985), (0.11, 1.018), (0.19, 1.018), (0.235, 0.985), (WRIM, 0.960)], 24, lvl=1)
    left = tuple(g.wdir((-1, 0, 0)))
    with g.at(Tr(0, y, z)):
        prism(Drop(g, left), hexpts(0.084, a0), 1.181, 1.203, 'zy', bev=0.003)
        lathe(g, (0, 0, 0), 'x', [(0.050, 1.203), (0.0485, 1.236), (0.044, 1.247), (0.036, 1.253), (0.0, 1.255)], n=16)
        th = math.atan2(0.021, 0.058)         # koninin eğimi
        with g.lvl(1):
            for k in range(8):
                a = a0 + 2 * math.pi * (k + 0.5) / 8
                ra = Vector((0, math.sin(a), math.cos(a)))
                nn = Vector((math.cos(th), 0, 0)) - ra * math.sin(th)
                c = ra * 0.197 + Vector((1.172 + (0.197 - 0.166) * 0.021 / 0.058, 0, 0)) + nn * 0.0009
                with g.at(basis(tuple(c), tuple(nn), tuple(ra))):
                    quad(g, [(0.0225 * math.cos(t), 0.0225 * math.sin(t), 0.0) for t in [2 * math.pi * j / 12 for j in range(12)]], (0, 0, 1),
                         WIN_C, BLACK)
        with g.lvl(2):
            for k in range(8):
                a = a0 + 2 * math.pi * k / 8
                nut(g, (1.1698, 0.137 * math.sin(a), 0.137 * math.cos(a)), (1, 0, 0), 0.024, h=0.013)
            for k in range(6):
                a = a0 + 2 * math.pi * k / 6
                nut(g, (1.203, 0.068 * math.sin(a), 0.068 * math.cos(a)), (1, 0, 0), 0.015, h=0.009)
            for sg, q in ((1, 0.013), (-1, 0.013)):
                nut(g, (1.1699, sg * 0.141 * math.sin(a0 + 0.39), sg * 0.141 * math.cos(a0 + 0.39)), (1, 0, 0), q, h=0.005)
            nut(g, (1.1815, -0.098 * math.cos(a0), 0.098 * math.sin(a0)), (1, 0, 0), 0.020, h=0.014)


def arm(g, z, shock=0):
    """Burulma çubuğu kolu: gövdedeki yatak tekerin 0,30 m önünde ve üstünde; shock: +1 öndeki, −1 arkadaki amortisör."""
    pz, py = z + 0.300, WY + 0.150
    with g.lvl(1):
        loft(g, [[(x, yy + dy, zz + dz) for (x, dy, dz) in ((0.862, -h * 0.9, -h * 0.35), (0.918, -h * 0.9, -h * 0.35), (0.918, h * 0.9, h * 0.35), (0.862, h * 0.9, h * 0.35))]
                 for (zz, yy, h) in ((z, WY, 0.050), (lerp(z, pz, 0.5), lerp(WY, py, 0.5) - 0.008, 0.044), (pz, py, 0.056))])
        cyl(g, (0.925, WY, z), 0.058, 0.13, 'x', n=14)
        cyl(g, (0.846, py, pz), 0.080, 0.15, 'x', n=18, bev=0.008)       # yatak kovanı
        cyl(g, (0.781, py, pz), 0.105, 0.024, 'x', n=18)
        if shock:
            A, B = Vector((0.886, WY + 0.045, z + 0.10)), Vector((0.886, 0.86, z + 0.10 + shock * 0.17))
            cylp(g, A, A.lerp(B, 0.60), 0.032, n=12)
            cylp(g, A.lerp(B, 0.55), B, 0.020, STEEL_C, STEEL, n=10)
            cylp(g, A.lerp(B, 0.80), B, 0.027, n=12)
            for q in (A, B):
                cyl(g, tuple(q), 0.026, 0.056, 'x', n=10)
            box(g, (0.840, 0.86, B.z), (0.07, 0.09, 0.08))
    with g.lvl(2):
        nut_ring(g, (0.9215, py, pz), (1, 0, 0), 0.050, 6, 0.018)


def bumpstop(g, z, y=0.70):
    with g.lvl(1):
        prism(g, [(z - 0.07, y + 0.05), (z + 0.07, y + 0.05), (z + 0.05, y - 0.03), (z - 0.05, y - 0.03)], HX - 0.03, 0.90, 'zy')
        cyl(g, (0.862, y - 0.052, z), 0.034, 0.045, 'y', RUBBER_C, RUBBER, n=10)


def roller(g, z):
    """Dönüş makarası: çift küçük lastikli teker, gövdeye ayak."""
    for x0, x1, lv in ((1.118, 1.165, None), (1.025, 1.072, 1)):
        _tyre(g, z, RY, x0, x1, RR, 0.096, n=24, lvl=lv)
    lathe_sec(g, (0, RY, z), 'x', [(0.096, 1.160), (0.088, 1.163), (0.080, 1.150), (0.045, 1.148), (0.042, 1.172), (0.030, 1.182), (0.0, 1.184)], 20)
    with g.lvl(1):
        cyl(g, (1.095, RY, z), 0.050, 0.05, 'x', n=12, caps=False)
        cylp(g, (0.79, RY, z), (1.03, RY, z), 0.042, n=12)
        cyl(g, (0.80, RY, z), 0.085, 0.024, 'x', n=16)
    with g.lvl(2):
        nut_ring(g, (1.1492, RY, z), (1, 0, 0), 0.062, 6, 0.013)


def sprocket(g, phase, Rp):
    """Zincir dişlisi (önde): iki 16 dişli çember; dişli çemberle iç çember arasındaki yarıkta on iki takoz; altı kaburgalı çanak,
    kaburgaların arasında pencereler, çentikli göbek flanşı; içte son dişli kutusu."""
    dA = 2 * math.pi / TEETH
    r0, r1 = Rp - 0.014, Rp + 0.026
    prof = ((r0, -0.055), (r0, 0.055), (r0 + 0.009, 0.090), (Rp + 0.007, 0.122), (r1 - 0.004, 0.153), (r1, 0.168), (r1, dA - 0.168),
            (r1 - 0.004, dA - 0.153), (Rp + 0.007, dA - 0.122), (r0 + 0.009, dA - 0.090))
    pts = [(SZ + r * math.cos(phase + k * dA + a), SY + r * math.sin(phase + k * dA + a)) for k in range(TEETH) for (r, a) in prof]
    per, ri, ro = len(prof), 0.256, 0.237
    halves = []
    for k0, k1 in ((0, 8), (8, 16)):
        a0, a1 = phase + k0 * dA - 0.055, phase + k1 * dA - 0.055
        inner = [(SZ + ri * math.cos(lerp(a0, a1, j / 14)), SY + ri * math.sin(lerp(a0, a1, j / 14))) for j in range(15)]
        halves.append(pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]] + inner[::-1])
    xo = XC + 0.075
    for x0, lv in ((xo, None), (XC - 0.075, 1)):
        for hp in halves:
            plate(SP.Split(g, 50), hp, [], x0 - 0.012, x0 + 0.012, 'zy', lvl=lv)
    with g.at(Tr(0, SY, SZ)):
        # iç çember, çanak ve göbek (dışa bakar)
        lathe_sec(g, (0, 0, 0), 'x', [(ro, xo - 0.020), (ro, xo + 0.008), (0.232, xo + 0.013), (0.222, xo + 0.013), (0.216, xo + 0.006), (0.206, xo - 0.018),
                                      (0.172, xo - 0.034), (0.090, xo - 0.052)], 36)
        lathe_sec(g, (0, 0, 0), 'x', [(0.090, xo - 0.052), (0.086, xo - 0.012), (0.080, xo - 0.006), (0.052, xo - 0.004), (0.049, xo + 0.018), (0.041, xo + 0.026),
                                      (0.0, xo + 0.027)], 24)
        lathe_sec(g, (0, 0, 0), 'x', [(ri + 0.001, xo - 0.013), (ro - 0.001, xo - 0.013)], 36, col=WIN_C, cls=BLACK, lvl=1)
        lathe_sec(g, (0, 0, 0), 'x', [(ri, XC - 0.063), (ri - 0.014, XC), (ri, XC + 0.063)], 24, lvl=1)
        lathe_sec(g, (0, 0, 0), 'x', [(0.10, XC - 0.080), (0.170, XC - 0.074), (ri, XC - 0.076)], 24, lvl=1)
        with g.lvl(1):
            for k in range(12):                # takozlar (yarıkta)
                a = 2 * math.pi * (k + 0.5) / 12
                with g.at(Rx(-a)):
                    dbx = [(x, yy, zz) for x in (xo - 0.012, xo + 0.007) for (yy, zz) in ((-0.017, ro - 0.002), (0.017, ro - 0.002), (0.019, ri + 0.002), (-0.019, ri + 0.002))]
                    hexa(Drop(g, tuple(g.wdir((-1, 0, 0)))), dbx)
            for k in range(6):                 # kaburgalar: göbekten iç çembere, dışa doğru alçalan sac; aralarında pencere
                a = 2 * math.pi * k / 6 + 0.35
                with g.at(Rx(-a)):
                    loft(g, [[(xo - 0.050, -0.008, 0.078), (xo - 0.050, 0.008, 0.078), (xo - 0.004, 0.006, 0.078), (xo - 0.004, -0.006, 0.078)],
                             [(xo - 0.036, -0.008, 0.165), (xo - 0.036, 0.008, 0.165), (xo - 0.002, 0.005, 0.165), (xo - 0.002, -0.005, 0.165)],
                             [(xo - 0.022, -0.008, 0.212), (xo - 0.022, 0.008, 0.212), (xo + 0.004, 0.005, 0.212), (xo + 0.004, -0.005, 0.212)]])
                fx = lambda r: xo - 0.034 - (0.172 - r) * 0.018 / 0.082 + 0.0012
                ar = [(r, a + math.pi / 6 + s_) for r, sg in ((0.166, 1), (0.112, -1)) for s_ in [sg * v for v in (-0.36, -0.18, 0.0, 0.18, 0.36)]]
                quad(g, [(fx(r), r * math.sin(t), r * math.cos(t)) for r, t in ar], (1, 0, 0), WIN_C, BLACK)
        with g.lvl(2):
            for k in range(8):                 # göbek flanşının çentikleri
                a = 2 * math.pi * k / 8
                with g.at(Rx(-a)):
                    quad(g, [(xo - 0.0045, -0.007, 0.060), (xo - 0.0045, 0.007, 0.060), (xo - 0.0045, 0.008, 0.079), (xo - 0.0045, -0.008, 0.079)], (1, 0, 0),
                         WIN_C, BLACK)
            nut_ring(g, (xo + 0.013, 0, 0), (1, 0, 0), 0.227, 12, 0.011)
    # son dişli kutusu (gövde yanından göbeğe)
    lathe_sec(g, (0, SY, SZ), 'x', [(0.160, HX - 0.02), (0.176, 0.90), (0.170, 0.975), (0.130, 1.005), (0.0, 1.005)], 24, lvl=1)
    with g.lvl(2):
        nut_ring(g, (0.9765, SY, SZ), (1, 0, 0), 0.158, 10, 0.018)


def running_gear(g):
    """İki yanın yürüyüş takımı ve paleti."""
    P, pitch, nd = pins()
    ph = SP.sprocket_phase(P, (SZ, SY), nd[6][1])
    LINKS.clear()
    for s in sides(g):
        for i, z in enumerate(WZ):
            wheel_pair(g, z, WY, a0=0.21 * (i + 1) + (0.4 if s < 0 else 0))
            arm(g, z, shock={0: 1, 4: -1}.get(i, 0))
            bumpstop(g, z + 0.02)
        wheel_pair(g, IZ, IY, a0=0.3)
        with g.lvl(1):                        # avara krankı, gergi silindirinin yatağı
            loft(g, [[(x, IY + dy, IZ + 0.0) for x, dy in ((0.88, -0.06), (0.94, -0.06), (0.94, 0.06), (0.88, 0.06))],
                     [(x, IY + 0.05 + dy, IZ + 0.24) for x, dy in ((0.82, -0.075), (0.90, -0.075), (0.90, 0.075), (0.82, 0.075))]])
            cyl(g, (0.90, IY + 0.01, IZ), 0.056, 0.20, 'x', n=14)
            cyl(g, (0.83, IY + 0.05, IZ + 0.24), 0.095, 0.10, 'x', n=18, bev=0.008)
            cyl(g, (0.875, 0.800, -1.150), 0.060, 0.15, 'x', n=16, bev=0.008)
            cylp(g, (0.875, 0.800, -1.150), (0.875, 0.70, -0.70), 0.036, n=12)
        for z in RZ:
            roller(g, z)
        sprocket(g, ph, nd[6][1])
        track(g, P, pitch)
        for i in range(len(P)):
            LINKS.append((s * XC, tuple(P[i]), tuple(P[(i + 1) % len(P)])))
    return len(P), pitch


# ---------------------------------------------------------------- küçük parçalar
def staple(g, c, u, n, L, h, r=0.006, col=None, cls=PAINT, feet=True, lvl=None):
    """Tel tutamak (c yüzeyde ortası, u boyunca L, n yönünde h): U biçimli çubuk ve iki ayak levhası."""
    c, u, n = Vector(c), Vector(u).normalized(), Vector(n).normalized()
    a, b = c - u * L / 2, c + u * L / 2
    tube(g, rounded([a, a + n * h, b + n * h, b], min(h, L) * 0.35), r, col, cls, n=6, lvl=lvl, caps=False)
    if feet:
        M = basis((0, 0, 0), n, u)
        with g.lvl(2):
            for p in (a, b):
                box(Drop(g, tuple(-(g.wdir(n)))), tuple(p + n * 0.003), (0.034, 0.022, 0.006), col, cls, M=M)


def lug(g, c, face, along, R, hole, t, L, col=None, lvl=None, n=12):
    """Delikli kaldırma kulağı: c deliğin merkezi, face levhanın normali, along gövdeye doğru (kökün yönü); R uç yarıçapı."""
    M = basis(c, face, tuple(-Vector(along)))
    half = [(R * math.cos(a), R * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
    out = half + [(-R * 1.15, -L), (R * 1.15, -L)]
    plate2s(g, out, [circle(0, 0, hole, n)], t, M, col, lvl=lvl)


def shackle(g, a, b, e, r, lvl=None, col=None, cls=STEEL):
    """Yay kilit (mapa): a–b pimin iki ucu, e yayın en uzak noktası (tel ortası); uçlarda göz ve pim başı."""
    a, b, e = Vector(a), Vector(b), Vector(e)
    col = BRIGHT_C if col is None else col
    c = (a + b) / 2
    ax = (b - a).normalized()
    al = e - c
    al = (al - ax * al.dot(ax)).normalized()
    R = (b - a).length / 2 - r * 0.6
    L = (e - c).dot(al)
    Rb = R * 1.10
    pts = [c - ax * R, c - ax * Rb + al * (L - Rb) * 0.55]
    pts += [c + al * (L - Rb) - ax * (Rb * math.cos(t)) + al * (Rb * math.sin(t)) for t in [math.pi * k / 7 for k in range(0, 8)]]
    pts += [c + ax * Rb + al * (L - Rb) * 0.55, c + ax * R]
    tube(g, pts, r, col, cls, n=8, lvl=lvl)
    cylp(g, c - ax * (R + r * 1.5), c + ax * (R + r * 1.5), r * 0.80, col, cls, n=8, lvl=lvl)
    for sg in (-1, 1):                        # gözler
        cylp(g, c + ax * sg * (R - r * 1.05), c + ax * sg * (R + r * 1.05), r * 1.75, col, cls, n=12, bev=0.002, lvl=1)
    cylp(g, c + ax * (R + r * 1.05), c + ax * (R + r * 2.3), r * 1.35, col, cls, n=6, lvl=1)


# ================================================================ boya
def track_paint(P, C, near, mud=0x4A3F31, dried=0x72665A, dust=0x8E836C, rust=0x6B3A1E, rust2=0x8E5530, steel=0x3F3934, polish=0x9C9890,
                kr=1.0, kd=1.0, edge=0.0):
    """Palet ve pabuçlar (koşucunun genel eskitmesinin yerine; _sovpalet.track_paint yöntemi, Abbot baklasının bölgeleriyle):
    dış yüz, iç yüz (iki yanda zincir dişlisi penceresi, tekerlerin parlattığı yol), menteşe aralığı, kılavuz dişi, yan yüz ve pim
    başları, lastik pabuç. Parlamış yüzler STEEL, kalanı EARTH. kr pasın, kd tozun çarpanı; edge: dış yüzün kenarlarındaki ovulma.
    C'yi döndürür."""
    import numpy as np
    K_ = P.K
    isT, isP = P.cover & near(TRACK_C), P.cover & near(PAD_C)
    trk = isT | isP
    if not trk.any() or not LINKS:
        return C
    ii = np.nonzero(trk)
    N = len(ii[0])
    px, py, pz = P.x[ii], P.y[ii], P.z[ii]
    nx_, ny_, nz_ = P.nx[ii], P.ny[ii], P.nz[ii]
    pad = isP[ii]
    # 0 bağsız (yedek bakla), 1 dış yüz, 4 iç yüz, 5 teker yolu, 6 diş yanı, 7 yan ve pim başı, 8 diş ucu, 9 pabuç
    zone = np.zeros(N, np.int8)
    dark = np.zeros(N, np.float32)
    dep = np.zeros(N, np.float32)
    rim = np.zeros(N, np.float32)
    for xc in (XC, -XC):
        L_s = [l for l in LINKS if l[0] == xc]
        si = np.nonzero(np.abs(px - xc) < 0.185)[0]
        if not len(si):
            continue
        P0 = np.array([l[1] for l in L_s], np.float32)
        P1 = np.array([l[2] for l in L_s], np.float32)
        Cm, U = (P0 + P1) / 2, P1 - P0
        Ls = np.linalg.norm(U, axis=1)
        U = U / Ls[:, None]
        Nn = np.stack([U[:, 1], -U[:, 0]], 1)
        for c0 in range(0, len(si), 60000):
            cs = si[c0:c0 + 60000]
            dz = pz[cs][:, None] - Cm[None, :, 0]
            dy = py[cs][:, None] - Cm[None, :, 1]
            al = dz * U[None, :, 0] + dy * U[None, :, 1]
            ac = dz * Nn[None, :, 0] + dy * Nn[None, :, 1]
            score = np.maximum(np.abs(al) - Ls[None, :] / 2, 0) + np.abs(ac) * 0.5
            j = np.argmin(score, axis=1)
            r_ = np.arange(len(cs))
            ok = score[r_, j] < 0.05
            a, b, L = al[r_, j], ac[r_, j], Ls[j]
            xr = np.abs(px[cs] - xc)
            nzy = nz_[cs] * Nn[j, 0] + ny_[cs] * Nn[j, 1]
            sidef = (np.abs(nx_[cs]) > 0.62) | (xr > TW / 2 - 0.002)
            horn = (b < -EIN - 0.002) & (xr < 0.026)
            inner = (nzy < -0.4) & ~horn & ~sidef
            path = inner & (xr > 0.028) & (xr < 0.118)
            z_ = np.where(inner, 4, 1)
            z_ = np.where(path, 5, z_)
            z_ = np.where(sidef & ~horn, 7, z_)
            z_ = np.where(horn, np.where(np.abs(nx_[cs]) > 0.6, 6, 8), z_)
            z_ = np.where(pad[cs], 9, z_)
            zone[cs] = np.where(ok, z_, 0)
            # iç yüzde pencereler (kılavuz dişinin iki yanında dişli delikleri), dış yüzde pabucun yanındaki kafes gözleri
            win = ok & inner & (np.abs(a) < L * 0.5 - 0.032) & (xr > 0.055) & (xr < 0.092)
            wout = ok & (inner | (z_ == 1)) & ~pad[cs] & (np.abs(a) < L * 0.5 - 0.020) & (xr > 0.119) & (xr < 0.1385)
            joint = ok & (np.abs(np.abs(a) - L / 2) < 0.0050) & ~horn & ~pad[cs] & (xr < TW / 2 - 0.004)
            dark[cs] = np.maximum.reduce([win * 0.94, wout * 0.8, joint * 0.8])
            rim[cs] = ok & (z_ == 1) & (((np.abs(a) > L / 2 - 0.017) & (np.abs(a) < L / 2 - 0.0045)) | (xr > TW / 2 - 0.014)) | (ok & (z_ == 7))
            dep[cs] = win * 0.007 + wout * 0.004 + joint * 0.0025
    f, L_ = P.fbm, P.lin_hex
    hi, n2 = P.hi[ii], P.n2[ii]

    def mx(a_, b_, t):
        t = np.broadcast_to(np.clip(t, 0, 1), (N,)).astype(np.float32)[:, None]
        return a_ * (1 - t) + b_ * t

    rn = f(px * 13 + 2.1, py * 13 + 0.7, pz * 13 + 5.3, 3)
    rn2 = f(px * 31 + 7.7, py * 31 + 3.1, pz * 31 + 1.9, 2)
    mn = f(px * 5.3 + 1.1, py * 5.3 + 4.4, pz * 5.3 + 2.2, 3)
    mn2 = f(px * 17 + 3.3, py * 17 + 9.1, pz * 17 + 0.4, 2)
    ZR = np.array([0.7, 0.7, 0, 0, 0.8, 0.25, 0.2, 0.85, 0.7, 0.0], np.float32)     # pas
    ZP = np.array([0.0, 0.25, 0, 0, 0.0, 0.62, 0.55, 0.12, 0.2, 0.0], np.float32)   # parlama
    ZM = np.array([0.15, 0.35, 0, 0, 0.45, 0.12, 0.15, 0.42, 0.30, 0.30], np.float32)  # çamur
    zr, zp, zm = ZR[zone], ZP[zone], ZM[zone]
    col = L_(steel) * (0.82 + 0.36 * hi)[:, None]
    rustC = mx(L_(rust) * (0.8 + 0.4 * hi)[:, None], L_(rust2) * (0.85 + 0.3 * hi)[:, None], (rn2 - 0.55) / 0.25)
    col = mx(col, rustC, 0.8 * kr * np.clip((rn - 0.3) / 0.4, 0, 1) * zr)
    col = np.where(pad[:, None], L_(0x2A2826) * (0.8 + 0.4 * rn2)[:, None], col)
    polA = np.maximum(zp * (0.7 + 0.3 * rn2), edge * rim * np.clip((rn2 - 0.34) / 0.22, 0, 1))
    col = mx(col, L_(polish) * (0.85 + 0.25 * hi)[:, None], polA)
    col = mx(col, L_(WIN_C) * (0.8 + 0.4 * hi)[:, None], dark)
    mudA = zm * np.clip(0.55 + 0.9 * (mn - 0.5), 0.15, 1.2) + 0.30 * np.clip((0.25 - py) / 0.2, 0, 1) * (zone != 9)
    mudA = np.where((dark > 0.9) & (mn2 > 0.52), np.maximum(mudA, 0.8), mudA)
    mudA = np.clip(mudA, 0, 0.9)
    dry = np.clip(0.35 + 0.8 * (mn2 - 0.5) + 0.5 * np.clip((py - 0.15) / 0.6, 0, 1), 0, 1)
    col = mx(col, mx(L_(mud), L_(dried), dry) * (0.85 + 0.3 * hi)[:, None], mudA)
    upf = np.clip((ny_ - 0.3) / 0.5, 0, 1)
    col = mx(col, L_(dust) * (0.85 + 0.3 * n2)[:, None], kd * np.clip(0.07 + 0.30 * upf * (0.4 + 0.6 * mn), 0, 0.5) * (1 - 0.6 * polA))
    C = C.copy()
    C[ii] = col
    Hh = P.H.copy()
    Hh[ii] = Hh[ii] - dep + 0.0012 * mudA * (mn2 > 0.6)
    P.H = Hh
    G = P.GL.copy()
    G[ii] = G[ii] + np.where(polA > 0.3, -0.02 + 0.15 * rn2, 0.08 * (1 - mudA) + 0.02)
    P.GL = G
    P.cls[ii] = np.where(polA > 0.3, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    return C


def wheels_list():
    """[(xc, z, y, R, tür)] boya kancaları için (iki yan; dış tekerin ortası)."""
    out = []
    for s in (1, -1):
        out += [(s * 1.10, z, WY, WR, 'w') for z in WZ] + [(s * 1.10, IZ, IY, WR, 'w'), (s * 1.12, SZ, SY, 0.327, 's')]
        out += [(s * 1.10, z, RY, RR, 'w') for z in RZ]
    return out
