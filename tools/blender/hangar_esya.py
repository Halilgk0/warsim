# Yılbaşı hangarının eşyası ve süsleri. Tek başına çalışmaz: hangar.py içinden, onun araçlarıyla (box, beam, lathe, at…) okunur.
# Her işlev parçayı kendi yerel ekseninde kurar; yerini çağıran `at(...)` verir. Yerel −y kameraya bakar.

PAINT = 0.34      # boyalı metal
CHROME = 0.9
GLOSSY = 0.96     # cam top
YELLOW = G(hx('#d9a440'), PAINT)


# ------------------------------------------------------------------ köknar
def dal(p, yaw, L, w, droop, lift, c0, c1, K=5):
    """Köknar dalı: ortası sırt, iki yanı dişli ve biraz sarkık."""
    dx, dy = math.cos(yaw), math.sin(yaw)
    side = Vector((-dy, dx, 0))
    sp = [Vector((p[0] + dx * L * s, p[1] + dy * L * s, p[2] + L * (droop * s + lift * s * s))) for s in (k / K for k in range(K + 1))]
    vs = [q.to_tuple() for q in sp]
    col = {k: mix(c0, c1, k / K) for k in range(K + 1)}
    fs = []
    for sg in (-1, 1):
        for k in range(K):
            s0 = k / K
            wk = w * (1 - s0) ** 0.72 * (0.6 if k == 0 else 1.0)
            a, b = sp[k], sp[k + 1]
            n = a.lerp(b, 0.12) + side * (sg * wk * 0.40) - Vector((0, 0, wk * 0.10))
            t = a.lerp(b, 1.30) + side * (sg * wk) - Vector((0, 0, wk * 0.34))
            o = len(vs)
            vs += [n.to_tuple(), t.to_tuple()]
            col[o] = mix(c0, c1, min(1, s0 + 0.10))
            col[o + 1] = mix(c0, c1, min(1, s0 + 0.55))
            fs.append((k, k + 1, o + 1, o) if sg > 0 else (k, o, o + 1, k + 1))
    with soft(): add(vs, fs, col)


def filiz(p, d, L, w, c0, c1):
    """İki üçgenli ince sürgün (girland, çelenk)."""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector((0, 0, 1)))
    if s.length < 0.15: s = d.cross(Vector((0, 1, 0)))
    s.normalize()
    n = s.cross(d)
    m = p + d * (L * 0.42) - n * (w * 0.4)
    c = mix(c0, c1, 0.5)
    with soft(): add([p.to_tuple(), (m - s * w).to_tuple(), (p + d * L).to_tuple(), (m + s * w).to_tuple()], [(0, 1, 2), (0, 2, 3)], {0: c0, 1: c, 2: c1, 3: c})


TOPS = [RED, RED, GOLD, GOLD, WHITE, GREEN, hx('#7fb7c9'), RED_D]


def top_(r, col, x=0, y=0, z=0):
    """Cam süs topu: z askı noktası."""
    n, m = (11, 7) if r > 0.14 else (8, 5) if r > 0.07 else (6, 4)
    ball(r, G(col, GLOSSY), x, y, z - r - 0.03, n, m)
    if r > 0.07: cyl(r * 0.24, r * 0.30, G(GOLD, 0.8), x, y, z - 0.05 - r * 0.1, 6)


def yildiz(r, t, col, uc=5, ic=0.42, x=0, y=0, z=0, rz=0, sepet='isik'):
    """XZ düzleminde kabarık yıldız (ışıklı sepette)."""
    out = []
    for k in range(uc * 2):
        a = math.pi / 2 + math.pi * k / uc
        q = r if k % 2 == 0 else r * ic
        out.append((math.cos(a) * q, 0, math.sin(a) * q))
    vs = out + [(0, -t, 0), (0, t, 0)]
    n = len(out)
    fs = [((k + 1) % n, k, n) for k in range(n)] + [(k, (k + 1) % n, n + 1) for k in range(n)]
    with into(sepet):
        with at(x, y, z, rz): add(vs, fs, [mul(col, 1.0 if k % 2 else 0.72) for k in range(2 * n)])


def fiyonk(s, col, x=0, y=0, z=0, rz=0, rx=0):
    """Kurdele fiyonk: iki halka, düğüm, iki uç."""
    c = G(col, 0.4)
    with at(x, y, z, rz, rx=rx):
        for sg in (-1, 1):
            pts = []
            for k in range(8):
                a = math.pi * (1.0 + 2 * k / 7)
                pts.append((sg * (s * 0.52 + math.cos(a) * s * 0.50), (math.sin(a) * 0.5 + 0.5) * s * 0.62 - 0.02 * s))
            vs, fs = [], []
            for px, pz in pts:
                w = s * (0.10 + 0.16 * min(1, abs(px) / (s * 0.5)))
                vs += [(px, -w, pz), (px, w, pz)]
            for k in range(7): fs.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
            add(vs, fs, [mul(c, 1.0 if k in (2, 3, 4) else 0.72) for k in range(7)])
            # sarkan uç
            e = [(0, 0.02), (0.45, 0.06), (0.8, -0.03), (1.15, 0.015)]
            vs = []
            for u, h in e: vs += [(sg * u * s * 0.8, -s * 0.30 * u - s * 0.11, h * s), (sg * u * s * 0.8 + sg * 0.05 * s, -s * 0.30 * u + s * 0.11, h * s)]
            add(vs, [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5)], mul(c, 0.86))
        box(s * 0.26, s * 0.30, s * 0.22, mul(c, 1.05), 0, 0, 0)


def hediye(w, d, h, col, kur, x=0, y=0, z=0, rz=0, desen=0, fiy=True):
    """Hediye kutusu: kapak, kurdele, fiyonk. desen 0 düz, 1 dikey çizgili, 2 benekli kuşak."""
    c, k = G(col, 0.22), G(kur, 0.45)
    with at(x, y, z, rz):
        hb = h * 0.80
        if desen == 1:
            n = 7
            c2 = G(mix(col[:3], WHITE, 0.72), 0.22)
            for sx, sy, L, rr in ((0, -d / 2, w, 0), (w / 2, 0, d, math.pi / 2), (0, d / 2, w, math.pi), (-w / 2, 0, d, -math.pi / 2)):
                with at(sx, sy, 0, rr):
                    vs, fs, cs = [], [], []
                    for i in range(n + 1): vs += [(-L / 2 + L * i / n, 0, 0), (-L / 2 + L * i / n, 0, hb)]
                    for i in range(n):
                        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
                        cs.append(c2 if i % 2 else c)
                    add(vs, fs, cs)
        else: box(w, d, hb, c, skip='bt')
        if desen == 2: box(w * 1.004, d * 1.004, h * 0.16, G(mix(col[:3], GOLD, 0.65), 0.5), 0, 0, h * 0.22, skip='bt')
        box(w * 1.06, d * 1.06, h * 0.21, mul(c, 1.08), 0, 0, h * 0.79)
        b = min(w, d) * 0.15
        box(b, d * 1.075, h * 1.004, k, 0, 0, 0, skip='b')
        box(w * 1.075, b, h * 1.004, k, 0, 0, 0, skip='b')
        if fiy: fiyonk(min(w, d) * 0.42, kur, 0, 0, h * 1.0, rnd.uniform(-0.5, 0.5))


def hediyeler(n, r, smin=0.35, smax=1.0, x=0, y=0, a0=0, a1=TAU, kat=0.35):
    """Halka boyunca dizili hediye yığını; bazısının üstünde ikinci kutu."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + rnd.uniform(-0.2, 0.2)) / max(1, n - (1 if a1 - a0 < TAU - 0.1 else 0))
        s = rnd.uniform(smin, smax)
        w, d, h = s * rnd.uniform(0.8, 1.25), s * rnd.uniform(0.75, 1.1), s * rnd.uniform(0.5, 1.15)
        q = r * rnd.uniform(0.92, 1.12)
        c = rnd.choice(PAPERS)
        k = rnd.choice([GOLD, CREAM, RED, WHITE] if c not in (RED, RED_D, PAPERS[7]) else [GOLD, CREAM, WHITE])
        px, py, rz = x + math.cos(a) * q, y + math.sin(a) * q, rnd.uniform(-0.6, 0.6)
        ust = rnd.random() < kat
        hediye(w, d, h, c, k, px, py, 0, rz, rnd.choice([0, 0, 1, 2]), not ust)
        if ust:
            s2 = min(w, d) * rnd.uniform(0.55, 0.78)
            c2 = rnd.choice([q_ for q_ in PAPERS if q_ != c])
            hediye(s2, s2 * 0.9, s2 * rnd.uniform(0.6, 1.0), c2, rnd.choice([GOLD, WHITE, CREAM]), px, py, h * 1.01, rz + rnd.uniform(-0.5, 0.5), rnd.choice([0, 1, 2]))


def agac(h, r0, kat=15, suslu=60, amp=150, topr=0.15, taban=True, tepe=True, kar=0.0):
    """Yılbaşı ağacı: katmanlı dallar, süs topları, ampul dizisi, altın boncuk, tepede yıldız."""
    base = 0.085 * h
    c_in, c_mid, c_tip = PINE_D, PINE, mix(PINE_L, WHITE, kar)
    cyl(0.026 * h, base + 0.4, WOOD_D, 0, 0, 0, 8, caps=False)
    lathe([(r0 * 0.20, base), (r0 * 0.56, base + 0.06 * h), (0.02, h * 0.94)], 10, mul(PINE_D, 0.8))
    R = lambda u: r0 * (1 - u) ** 0.88 + 0.035 * h * (1 - u * 0.5)
    Z = lambda u: base + 0.03 * h + (h * 0.945 - base) * u ** 0.94
    tips = []
    for i in range(kat):
        u = i / (kat - 1) * 0.985
        dr, li = -0.40 + 0.72 * u, 0.26 - 0.18 * u
        for sub in range(2):
            uu = min(0.99, u + (0.45 / kat if sub else 0))
            n = max(5, round((7.5 + 9.5 * (1 - uu)) * (1 if h > 5 else 0.85)))
            off = rnd.uniform(0, TAU)
            for k in range(n):
                a = off + TAU * (k + rnd.uniform(-0.2, 0.2)) / n
                L = R(uu) * (0.78 if sub else 1.0) * rnd.uniform(0.90, 1.07)
                z = Z(uu) + rnd.uniform(-0.01, 0.01) * h - dr * 0.0
                q = 0.10 * L
                dal((math.cos(a) * q, math.sin(a) * q, z + 0.16 * L), a, L * 0.92, L * (0.21 if u < 0.8 else 0.28), dr + rnd.uniform(-0.05, 0.05), li,
                    jit(c_in, 0.15), jit(c_tip if sub == 0 else mix(c_mid, c_tip, 0.55), 0.10))
                if sub == 0: tips.append((a, L, z + 0.16 * L + L * 0.92 * (dr + li), uu))
    # toplar: dal uçlarına asılı
    rnd.shuffle(tips)
    for a, L, z, u in tips[:suslu]:
        q = L * rnd.uniform(0.80, 1.0)
        top_(topr * rnd.uniform(0.72, 1.18) * (1.0 if u < 0.75 else 0.72), rnd.choice(TOPS), math.cos(a) * q, math.sin(a) * q, z - 0.01)
    # altın boncuk: dallar arasında sarkan iplik
    N = int(kat * 13)
    pts = []
    for k in range(N + 1):
        u = 0.03 + 0.90 * k / N
        a = u * kat * 0.36 * TAU + 1.0
        q = R(u) * (0.93 - 0.05 * math.cos(k * TAU / 8))
        pts.append((math.cos(a) * q, math.sin(a) * q, Z(u) - 0.01 * h + 0.012 * h * math.cos(k * TAU / 8)))
    tube(pts, 0.0032 * h + 0.004, G(GOLD, 0.85), 4)
    # ampuller
    for k in range(amp):
        u = 0.02 + 0.93 * (k + rnd.uniform(-0.2, 0.2)) / amp
        a = u * kat * 0.62 * TAU + 2.2
        q = R(u) * rnd.uniform(0.86, 1.02)
        bulb((math.cos(a) * q, math.sin(a) * q, Z(u) + rnd.uniform(-0.012, 0.012) * h), MULTI[(k * 2) % 5] if k % 2 else WARM, 0.036 + 0.002 * h)
    for k in range(5): glow((math.cos(k * TAU / 5) * (R(0.15 + k * 0.16) + 0.35), math.sin(k * TAU / 5) * (R(0.15 + k * 0.16) + 0.35), Z(0.15 + k * 0.16)), 2.0 * h)
    if tepe:
        yildiz(0.062 * h + 0.06, 0.022 * h, hx('#ffd98a'), z=h + 0.035 * h)
        bulb((0, -0.05, h + 0.035 * h), LGLD, 0.09 + 0.012 * h)
    if taban:
        # yarım fıçı saksı
        rr = 0.085 * h + 0.12
        lathe([(rr * 0.86, 0), (rr, base * 0.95), (rr * 0.9, base * 0.95), (rr * 0.88, base * 0.75), (0, base * 0.75)], 14, [WOOD, WOOD_L, WOOD_D, WOOD_D])
        for q in (0.22, 0.72): lathe([(rr * (0.875 + 0.14 * q), base * q), (rr * (0.885 + 0.14 * q), base * q + 0.07)], 14, G(IRON, 0.4))


def girland(pts, r=0.17, sik=0.085, amp=0.32, topl=0.75, col=None):
    """Köknar girlandı: yol boyunca sürgünler, arada top ve ampul."""
    P = [Vector(p) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    tot = sum(seg)

    def pos(s):
        for i, L in enumerate(seg):
            if s <= L or i == len(seg) - 1: return P[i].lerp(P[i + 1], min(1, s / L)), (P[i + 1] - P[i]).normalized()
            s -= L
    tube([pos(tot * k / max(2, int(tot / 0.5)))[0].to_tuple() for k in range(max(2, int(tot / 0.5)) + 1)], r * 0.30, PINE_D, 4)
    n = int(tot / sik)
    for k in range(n):
        p, d = pos(tot * (k + 0.5) / n)
        s = d.cross(Vector((0, 0, 1)))
        if s.length < 0.1: s = Vector((1, 0, 0))
        s.normalize()
        t = s.cross(d)
        for _ in range(2):
            a = rnd.uniform(0, TAU)
            o = s * math.cos(a) + t * math.sin(a)
            filiz(p, o + d * rnd.uniform(-0.7, 0.9), r * rnd.uniform(1.0, 1.5), r * 0.34, jit(PINE_D, 0.2), jit(PINE_L, 0.12))
    m = int(tot / topl)
    for k in range(m):
        p, d = pos(tot * (k + 0.5) / m)
        top_(r * rnd.uniform(0.30, 0.46), rnd.choice(TOPS), p.x, p.y - r * 0.35, p.z - r * 0.3)
    b = int(tot / amp)
    for k in range(b):
        p, d = pos(tot * (k + 0.5) / b)
        bulb((p.x + rnd.uniform(-1, 1) * r * 0.5, p.y - r * 0.85, p.z + rnd.uniform(-0.6, 0.6) * r), WARM if k % 3 else MULTI[(k // 3) % 5], 0.04)
    g = max(1, int(tot / 3.0))
    for k in range(g):
        p, d = pos(tot * (k + 0.5) / g)
        glow((p.x, p.y - 0.4, p.z), 7)


def celenk(r, x=0, y=0, z=0, rz=0):
    """Kapı çelengi (XZ düzleminde), kırmızı fiyonklu."""
    with at(x, y, z, rz):
        n = int(34 + r * 60)
        for k in range(n):
            a = TAU * k / n
            for q, L in ((r * 0.80, 0.34), (r * 1.02, 0.40), (r * 0.92, 0.32)):
                e = Vector((math.cos(a), -0.35, math.sin(a)))
                tg = Vector((-math.sin(a), 0, math.cos(a)))
                filiz((math.cos(a) * q, 0, math.sin(a) * q), e * rnd.uniform(-0.2 if q < r * 0.9 else 0.3, 0.9) + tg * rnd.uniform(0.4, 1.0), r * L, r * 0.085, jit(PINE_D, 0.2), jit(PINE_L, 0.12))
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            top_(r * 0.11, TOPS[k % len(TOPS)], math.cos(a) * r * 0.95, -r * 0.16, math.sin(a) * r * 0.95 + r * 0.12)
        for k in range(14):
            a = TAU * k / 14
            bulb((math.cos(a) * r * 0.92, -r * 0.22, math.sin(a) * r * 0.92), WARM, 0.03 + 0.012 * r)
        fiyonk(r * 0.52, RED, 0, -r * 0.16, -r * 0.98, 0, rx=DEG(62))
        glow((0, -0.5, 0), 8)


def baston(h, r=0.075, x=0, y=0, z=0, rz=0):
    """Şeker bastonu: burgu çizgili."""
    q = h * 0.17
    n = int((h - q) / (r * 0.85))
    pts = [(0, 0, (h - q) * k / n) for k in range(n + 1)] + [(q - q * math.cos(math.pi * k / 8), 0, h - q + q * math.sin(math.pi * k / 8)) for k in range(1, 9)] + [(2 * q, 0, h - q - 0.12 * h)]
    N = len(pts) - 1
    cs = [G(RED if (i + k) % 8 < 4 else WHITE, 0.6) for i in range(N) for k in range(8)]
    with at(x, y, z, rz): tube(pts, r, cs, 8)


# ------------------------------------------------------------------ atölye eşyası
def varil(col, x=0, y=0, z=0, yat=0, kusak=None, kapak=True):
    """200 litrelik varil; yat=1 yan yatık (ekseni y)."""
    c = G(col, PAINT)
    d = mul(c, 0.82)
    r = 0.29
    p = [(0, 0.03), (r * 0.93, 0.03), (r, 0), (r, 0.27), (r * 1.045, 0.295), (r, 0.32), (r, 0.56), (r * 1.045, 0.585), (r, 0.61), (r, 0.88), (r * 0.94, 0.87), (0, 0.855)]
    k = G(kusak, PAINT) if kusak else c
    with at(x, y, z, rnd.uniform(0, TAU) if not yat else 0, rx=DEG(90) if yat else 0):
        lathe(p, 14, [d, d, c, c, c, k, c, c, c, d, d])
        if kapak: cyl(0.04, 0.03, G(STEELP, 0.6), 0.16, 0, 0.855, 6)


def lastik(r=0.46, w=0.26, x=0, y=0, z=0, jant=None, rx=0, rz=0, ry=0):
    """Uçak lastiği (ekseni z; z alt yüz)."""
    b = r * 0.52
    c = [RUBBER] * 9
    p = [(b, w * 0.16), (r * 0.72, 0.02 * w), (r * 0.92, w * 0.10), (r, w * 0.28), (r * 0.985, w * 0.44), (r * 0.985, w * 0.56), (r, w * 0.72), (r * 0.92, w * 0.90), (r * 0.72, w * 0.98), (b, w * 0.84)]
    with at(x, y, z, rz, rx=rx, ry=ry):
        lathe(p, 16 if jant else 14, G(RUBBER, 0.10))
        if jant:
            j = G(jant, 0.5)
            lathe([(0, w * 0.30), (b * 0.35, w * 0.24), (b * 0.42, w * 0.34), (b * 0.86, w * 0.36), (b, w * 0.16)], 14, j)
            lathe([(b, w * 0.84), (b * 0.86, w * 0.66), (b * 0.35, w * 0.70), (0, w * 0.78)], 14, j)


def sandik(w, d, h, x=0, y=0, z=0, rz=0, col=None, capraz=True, damga=None):
    """Tahta sandık: çıtalı kenarlar, çapraz kuşak."""
    c = jit(col or WOOD, 0.08)
    b = max(0.06, min(w, d, h) * 0.11)
    t = 0.022
    with at(x, y, z, rz):
        box(w - 2 * t, d - 2 * t, h - t, mul(c, 0.80), 0, 0, 0.02, skip='b')
        for sx, sy, L, rr in ((0, -d / 2, w, 0), (w / 2, 0, d, math.pi / 2), (0, d / 2, w, math.pi), (-w / 2, 0, d, -math.pi / 2)):
            with at(sx, sy, 0, rr):
                box(L, t, b, c, 0, t / 2, 0.02)
                box(L, t, b, c, 0, t / 2, h - b)
                for s in (-1, 1): box(b, t, h - 2 * b, mul(c, 1.06), s * (L / 2 - b / 2), t / 2, b)
                if capraz: beam((-L / 2 + b, t * 0.6, b), (L / 2 - b, t * 0.6, h - b), t, b * 0.8, mul(c, 0.94), (0, 1, 0))
                if damga and rr == 0: box(L * 0.34, 0.006, h * 0.20, G(damga, 0.1), L * 0.16 if capraz else 0, -0.002, h * 0.42)
        for k in range(4): box(w - 0.02, (d - 0.02) / 4 - 0.012, t, jit(c, 0.07), 0, -d / 2 + d * (k + 0.5) / 4, h - t * 0.5)


def koli(w, d, h, x=0, y=0, z=0, rz=0):
    c = jit(hx('#c29a6b'), 0.07)
    with at(x, y, z, rz):
        box(w, d, h, c, skip='b')
        box(w * 1.004, 0.06, h * 1.004, mul(c, 1.25), skip='b')


def tezgah(L=4.6):
    """Çalışma tezgâhı: yerel −y önü. Arkada aletli pano, üstünde mengene, masa lambası, parçalar."""
    D = 0.85
    for k in range(5): box(L, D / 5 - 0.008, 0.07, jit(WOOD, 0.08), 0, -D / 2 + D * (k + 0.5) / 5, 0.86)
    box(L, 0.04, 0.10, G(IRON, 0.3), 0, -D / 2 + 0.05, 0.76)
    for x in (-L / 2 + 0.12, 0.35, L / 2 - 0.12):
        for y in (-D / 2 + 0.08, D / 2 - 0.08): box(0.08, 0.08, 0.86, G(STEEL, PAINT), x, y, 0, skip='b')
    box(L - 0.2, D - 0.16, 0.03, WOOD_D, 0, 0, 0.22)
    # çekmeceli dolap
    with at(L / 2 - 0.72, 0, 0):
        box(0.95, D - 0.10, 0.72, G(RED, PAINT), 0, 0, 0.05)
        for k in range(4):
            box(0.87, 0.02, 0.145, G(mul(RED, 1.12), PAINT), 0, -D / 2 + 0.045, 0.09 + k * 0.165)
            box(0.40, 0.03, 0.025, G(STEELP, CHROME), 0, -D / 2 + 0.025, 0.17 + k * 0.165)
    for k in range(4): koli(rnd.uniform(0.3, 0.5), 0.5, rnd.uniform(0.2, 0.42), -L / 2 + 0.55 + k * 0.62, 0.02, 0.25, rnd.uniform(-0.1, 0.1))
    # pano
    with at(0, D / 2 + 0.06, 1.12):
        box(L * 0.96, 0.05, 1.25, hx('#9fb0a4'), 0, 0, 0)
        for s in (0, 1.21): box(L * 0.98, 0.08, 0.05, WOOD_D, 0, -0.01, s)
        for s in (-1, 1): box(0.05, 0.08, 1.25, WOOD_D, s * L * 0.485, -0.01, 0)
        x = -L * 0.43
        kind = 0
        while x < L * 0.43:
            s = 0.28 + 0.06 * (kind % 3)
            with at(x, -0.045, 0.74 if kind % 2 else 0.80):
                m = G(STEELP, 0.8)
                q = kind % 6
                if q == 0:      # anahtar
                    box(0.035, 0.014, s, m, 0, 0, -s)
                    for e in (0, -s): lathe([(0.028, -0.008), (0.05, -0.008), (0.05, 0.008), (0.028, 0.008)], 8, m, 0, 0, e, rx=DEG(90))
                elif q == 1:    # çekiç
                    box(0.035, 0.03, s, G(WOOD_L, 0.2), 0, 0, -s)
                    box(0.16, 0.05, 0.055, G(IRON, 0.5), 0, 0, -0.02)
                elif q == 2:    # tornavida
                    cyl(0.022, s * 0.42, G(RED, 0.5), 0, 0, -s * 0.42, 6)
                    cyl(0.008, s * 0.55, m, 0, 0, -s * 0.97, 5)
                elif q == 3:    # testere
                    with at(rx=DEG(90)): slab([(-0.03, -s * 1.2), (0.0, -s * 1.2), (0.05, -0.05), (-0.05, -0.05)], 0.008, m)
                    box(0.11, 0.025, 0.11, G(WOOD, 0.2), 0, 0, -0.06)
                elif q == 4:    # pense
                    for e in (-1, 1): beam((e * 0.045, 0, -s * 0.9), (-e * 0.01, 0, -0.05), 0.02, 0.02, G(BLUE, 0.4))
                    box(0.05, 0.02, 0.09, m, 0, 0, -0.09)
                else:           # huni/rulo bant
                    lathe([(0.05, -0.02), (0.09, -0.02), (0.09, 0.02), (0.05, 0.02)], 12, G(YEL, 0.3), 0, 0, -0.09, rx=DEG(90))
            x += 0.20 + 0.05 * (kind % 2)
            kind += 1
        for k in range(9):
            cx = -L * 0.42 + k * L * 0.105
            box(0.15, 0.16, 0.13, G(rnd.choice([BLUE, YEL, RED, GREEN]), 0.3), cx, -0.10, 0.09)
    # mengene
    with at(-L / 2 + 0.55, -D / 2 + 0.22, 0.93):
        m = G(BLUE_D, 0.45)
        cyl(0.10, 0.07, m, n=10)
        box(0.12, 0.30, 0.13, m, 0, 0, 0.07)
        box(0.17, 0.05, 0.10, G(STEELP, 0.8), 0, -0.06, 0.17)
        box(0.17, 0.05, 0.10, G(STEELP, 0.8), 0, -0.15, 0.17)
        box(0.12, 0.10, 0.15, m, 0, -0.22, 0.09)
        beam((-0.16, -0.30, 0.14), (0.16, -0.30, 0.14), 0.02, 0.02, G(STEELP, 0.9))
    # masa lambası
    with at(0.35, D / 2 - 0.18, 0.93):
        cyl(0.10, 0.03, G(GREEN, 0.5), n=12)
        beam((0, 0, 0.02), (0.10, 0, 0.42), 0.022, 0.022, G(STEELP, 0.8))
        beam((0.10, 0, 0.42), (-0.12, -0.10, 0.66), 0.022, 0.022, G(STEELP, 0.8))
        lathe([(0.13, -0.10), (0.05, 0.04), (0.0, 0.06)], 12, G(GREEN, 0.5), -0.16, -0.12, 0.64)
        with into('ofis'): ball(0.055, hx('#ffe2a8'), -0.16, -0.12, 0.56, 8, 5)
        q = STACK[-1] @ Vector((-0.16, -0.12, 0.46))
        PRAC.append((tuple(q), 46, 0.06))
    # üstündekiler
    cyl(0.05, 0.11, G(CREAM, 0.5), 0.82, -0.15, 0.93, 10)
    for k in range(3): cyl(0.055, 0.17 + 0.03 * k, G([YEL, RED, BLUE][k], 0.4), 1.15 + k * 0.17, 0.16, 0.93, 10)
    with at(-0.55, 0.02, 0.93, 0.2):
        cyl(0.13, 0.10, G(GREY, 0.55), n=12)
        for k in range(5): cyl(0.15 if k % 2 == 0 else 0.12, 0.035, G(STEELP, 0.7), 0, 0, 0.10 + k * 0.035, 12)
    box(0.34, 0.24, 0.02, CREAM, 0.15, -0.16, 0.93, 0.2)


def takimdolap(col=RED, x=0, y=0, z=0, rz=0):
    """Tekerlekli takım dolabı."""
    c = G(col, PAINT + 0.08)
    with at(x, y, z, rz):
        for sx in (-0.38, 0.38):
            for sy in (-0.2, 0.2): cyl(0.065, 0.05, RUBBER, sx - 0.025, sy, 0.065, 8, ry=DEG(90))
        box(0.98, 0.52, 0.92, c, 0, 0, 0.13)
        for k in range(6):
            hh = 0.10 if k > 1 else 0.17
            zz = 0.17 + (k * 0.19 if k < 2 else 0.38 + (k - 2) * 0.125)
            box(0.90, 0.02, hh, mul(c, 1.14), 0, -0.262, zz)
            box(0.62, 0.035, 0.018, G(STEELP, CHROME), 0, -0.275, zz + hh - 0.035)
        box(1.02, 0.56, 0.03, G(IRON, 0.3), 0, 0, 1.05)
        box(0.94, 0.40, 0.26, mul(c, 0.95), 0, 0.04, 1.08)
        box(0.98, 0.44, 0.05, mul(c, 1.1), 0, 0.04, 1.34)
        tube([(0.49, -0.2, 0.85), (0.60, -0.2, 0.88), (0.60, 0.2, 0.88), (0.49, 0.2, 0.85)], 0.014, G(STEELP, CHROME), 5)


def dolap(n, x=0, y=0, z=0, rz=0, col=None):
    """Soyunma dolabı sırası: önü −y."""
    with at(x, y, z, rz):
        for k in range(n):
            c = G(jit(col or hx('#6f8f9c'), 0.06), PAINT)
            cx = (k - (n - 1) / 2) * 0.42
            box(0.41, 0.5, 1.85, mul(c, 0.8), cx, 0, 0.08)
            box(0.375, 0.02, 1.76, c, cx, -0.255, 0.125)
            for q in range(4): box(0.20, 0.012, 0.016, mul(c, 0.5), cx, -0.268, 1.62 + q * 0.045)
            box(0.025, 0.03, 0.12, G(STEELP, 0.8), cx + 0.13, -0.275, 0.95)


def raf(bays=3, bw=2.7, d=1.05, kat=(0.15, 1.75, 3.3), h=4.6, x=0, y=0, rz=0, dolu=True):
    """Palet rafı: mavi dikme, turuncu kiriş; yükü karışık (sandık, koli, varil, hediye)."""
    L = bays * bw
    up, bm = G(BLUE_D, PAINT), G(ORANGE, PAINT)
    with at(x, y, 0, rz):
        for k in range(bays + 1):
            cx = -L / 2 + k * bw
            for sy in (-d / 2, d / 2): box(0.10, 0.09, h, up, cx, sy, 0, skip='b')
            for q in range(5):
                z0 = 0.35 + q * (h - 0.7) / 5
                beam((cx, -d / 2 if q % 2 else d / 2, z0), (cx, d / 2 if q % 2 else -d / 2, z0 + (h - 0.7) / 5), 0.035, 0.05, mul(up, 1.1), (1, 0, 0))
        for zi, z in enumerate(kat):
            for k in range(bays):
                cx = -L / 2 + (k + 0.5) * bw
                for sy in (-d / 2, d / 2): box(bw - 0.10, 0.06, 0.13, bm, cx, sy, z - 0.13)
                for q in range(6): box(0.17, d + 0.04, 0.03, jit(WOOD_L, 0.08), cx - bw / 2 + bw * (q + 0.5) / 6, 0, z)
                if not dolu: continue
                zz = z + 0.03
                t = rnd.randrange(6)
                if t == 0:
                    sandik(1.05, 0.86, 0.80, cx - 0.62, 0, zz, 0)
                    sandik(0.95, 0.80, 0.66, cx + 0.58, 0, zz, 0.05, WOOD_L, damga=RED_D)
                elif t == 1:
                    for a in range(3):
                        for b in range(2 if a < 2 else 1): koli(0.62, 0.60, 0.42, cx - 0.72 + a * 0.70, 0.0, zz + b * 0.425, rnd.uniform(-0.06, 0.06))
                elif t == 2:
                    for a in range(3): varil(rnd.choice([BLUE, GREEN, YEL]), cx - 0.72 + a * 0.70, 0, zz)
                elif t == 3:
                    for a in range(3): lastik(0.46, 0.26, cx + 0.70, 0, zz + a * 0.265, GREY)
                    sandik(1.15, 0.86, 0.62, cx - 0.48, 0, zz, 0, damga=BLUE_D)
                else:
                    for a in range(3):
                        s = rnd.uniform(0.50, 0.68)
                        c = rnd.choice(PAPERS)
                        hediye(s, s, s * rnd.uniform(0.8, 1.2), c, rnd.choice([GOLD, WHITE] if c != GOLD else [RED, WHITE]), cx - 0.76 + a * 0.76, -0.05, zz, rnd.uniform(-0.2, 0.2), rnd.randrange(3))


def yildiz_motor(s=1.0):
    """Yıldız motor, ekseni yerel −y'ye bakar; orta noktası başlangıçta."""
    with at(rx=DEG(90), sc=s):
        g, d = G(GREY, 0.5), G(hx('#59605f'), 0.35)
        lathe([(0, 0.46), (0.085, 0.45), (0.12, 0.34), (0.20, 0.30), (0.27, 0.22), (0.29, 0.06), (0.29, -0.16), (0.24, -0.24), (0.36, -0.27), (0.36, -0.34), (0.16, -0.42), (0, -0.42)], 18, [g, g, g, g, g, d, d, d, g, g, g])
        cyl(0.05, 0.22, G(STEELP, CHROME), 0, 0, 0.44, 10)
        for k in range(9):
            with at(rz=TAU * k / 9 + math.pi / 2):
                p = []
                for q in range(7):
                    f = 0.134 + 0.0045 * q
                    p += [(0.108, 0.264 + q * 0.046), (f, 0.267 + q * 0.046), (f, 0.288 + q * 0.046), (0.108, 0.291 + q * 0.046)]
                with at(ry=DEG(90)):
                    lathe([(0.11, 0.22)] + p + [(0.150, 0.590), (0.140, 0.68), (0.06, 0.71), (0, 0.71)], 10, [d] * (len(p)) + [g] * 4)
                for e in (-1, 1):
                    beam((0.27, e * 0.045, 0.16), (0.63, e * 0.075, 0.10), 0.016, 0.016, G(STEELP, 0.8))
                    box(0.10, 0.08, 0.09, G(IRON, 0.5), 0.685, e * 0.09, 0.02)
                tube([(0.60, 0.10, -0.06), (0.52, 0.13, -0.20), (0.36, 0.06, -0.30)], 0.030, G(COPPER, 0.6), 6)
        lathe([(0.34, -0.30), (0.385, -0.335), (0.34, -0.37)], 18, G(COPPER, 0.6))


def motor_sehpa(s=1.0, x=0, y=0, rz=0):
    """Tekerlekli sehpada yıldız motor."""
    c = YELLOW
    with at(x, y, 0, rz):
        with at(0, -0.1, 1.15 * s): yildiz_motor(s)
        for e in (-1, 1):
            beam((e * 0.62, 0.30, 0.12), (e * 0.40, 0.30, 1.15 * s), 0.07, 0.07, c)
            beam((e * 0.62, 0.95, 0.12), (e * 0.40, 0.34, 1.10 * s), 0.05, 0.05, c)
            beam((e * 0.62, -0.55, 0.12), (e * 0.62, 1.0, 0.12), 0.08, 0.08, c, caps=True)
            for yy in (-0.5, 0.95): cyl(0.09, 0.06, RUBBER, e * 0.62 - 0.03, yy, 0.09, 10, ry=DEG(90))
        beam((-0.62, 0.95, 0.12), (0.62, 0.95, 0.12), 0.07, 0.07, c)
        beam((-0.46, 0.30, 1.15 * s), (0.46, 0.30, 1.15 * s), 0.09, 0.09, c)
        box(0.9, 0.5, 0.05, G(IRON, 0.2), 0, -0.2, 0.0)


def jet_motor(x=0, y=0, rz=0):
    """Arabada turbojet: ekseni yerel x; burun −x."""
    a, d = G(STEELP, 0.72), G(hx('#7f8989'), 0.55)
    hot, hot2 = G(hx('#a9744f'), 0.65), G(hx('#6f5a63'), 0.55)
    with at(x, y, 0, rz):
        with at(0, 0, 1.12, ry=DEG(90)):
            lathe([(0.30, -1.62), (0.385, -1.66), (0.42, -1.58), (0.42, -1.18), (0.46, -1.17), (0.46, -1.12), (0.42, -1.11), (0.40, -0.55), (0.44, -0.54), (0.44, -0.49), (0.40, -0.48), (0.33, -0.20),
                   (0.33, 0.55), (0.45, 0.57), (0.45, 0.63), (0.40, 0.64), (0.38, 1.05), (0.41, 1.06), (0.41, 1.10), (0.36, 1.11), (0.30, 1.66), (0.27, 1.64), (0.30, 1.1)],
                  20, [a, a, G(DOOR, 0.4), d, d, d, G(DOOR, 0.4), d, d, d, d, hot2, d, d, d, hot2, d, d, d, hot, hot2, IRON])
            lathe([(0, -1.86), (0.08, -1.80), (0.15, -1.62), (0.17, -1.40)], 14, G(RED, 0.6))
            for k in range(18):
                with at(rz=TAU * k / 18): beam((0.15, 0, -1.46), (0.40, 0.03, -1.40), 0.012, 0.085, G(STEELP, 0.8), (0, 0.5, 1))
            for k in range(8):
                with at(rz=TAU * (k + 0.5) / 8):
                    lathe([(0.0, -0.44), (0.07, -0.42), (0.125, -0.28), (0.13, 0.30), (0.10, 0.50), (0.07, 0.56)], 10, [a, a, G(hx('#a8b0ae'), 0.65), hot2, hot2], 0.36, 0, 0)
                    tube([(0.45, 0.08, -0.40), (0.50, 0.08, -0.1), (0.47, 0.10, 0.2)], 0.013, G(COPPER, 0.7), 5)
            lathe([(0.19, 1.06), (0.16, 1.45), (0.0, 1.86)], 14, hot2)
            box(0.34, 0.26, 0.5, G(IRON, 0.35), 0.48, 0, -0.95)
            cyl(0.09, 0.45, G(GOLD, 0.5), 0.50, 0.20, -0.95, 10)
        c = YELLOW
        for e in (-1, 1):
            beam((-1.5, e * 0.42, 0.34), (1.45, e * 0.42, 0.34), 0.08, 0.10, c, caps=True)
            for xx in (-0.8, 0.62):
                beam((xx, e * 0.42, 0.38), (xx, e * 0.30, 0.82), 0.07, 0.07, c)
            for xx in (-1.25, 1.2): lastik(0.20, 0.13, xx, e * 0.53 + (0.065 if e < 0 else -0.065) + e * 0.02, 0.20, YEL, rx=DEG(90))
        for xx in (-1.45, -0.8, 0.62, 1.4): beam((xx, -0.42, 0.34), (xx, 0.42, 0.34), 0.08, 0.08, c)
        for xx in (-0.8, 0.62):
            tube([(xx, 0.44 * math.cos(q), 1.12 - 0.46 * math.sin(q)) for q in [math.pi * k / 10 for k in range(11)]], 0.035, G(IRON, 0.3), 5)
        tube([(-1.5, 0, 0.34), (-1.85, 0, 0.34), (-2.3, 0, 0.85)], 0.03, c, 5)
        beam((-2.3, -0.22, 0.85), (-2.3, 0.22, 0.85), 0.04, 0.04, G(IRON, 0.3))


def pala(R, c, uc=YEL, kok=0.09):
    """Pervane palası: +z boyunca, burulmuş."""
    S = [(0.06, 0.05, 0.05, 62), (0.16, 0.075, 0.045, 55), (0.32, 0.115, 0.030, 44), (0.55, 0.125, 0.020, 33), (0.78, 0.105, 0.013, 26), (0.90, 0.085, 0.010, 23), (0.97, 0.055, 0.007, 22), (1.0, 0.02, 0.005, 21)]
    vs, fs, cs = [], [], []
    for s, ch, th, tw in S:
        a = DEG(tw)
        for u, v in ((-1, 0), (-0.2, 1), (1, 0), (-0.2, -1)):
            px, py = u * ch * R, v * th * R
            vs.append((px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a), s * R))
    for i in range(len(S) - 1):
        for k in range(4):
            q = (k + 1) % 4
            fs.append((i * 4 + k, i * 4 + q, i * 4 + 4 + q, i * 4 + 4 + k))
            cs.append(G(uc, PAINT) if i >= 5 else c)
    add(vs, fs, cs)


def pervane(R=1.55, x=0, y=0, rz=0, n=3):
    """Ahşap ayakta duran pervane."""
    with at(x, y, 0, rz):
        zc = R * 0.62 + 0.30
        for e in (-1, 1):
            beam((e * 0.62, -0.10, 0), (0, 0.12, zc), 0.10, 0.08, WOOD)
            beam((e * 0.62, 0.65, 0), (0, 0.16, zc), 0.10, 0.08, mul(WOOD, 0.9))
        beam((-0.5, -0.06, 0.36), (0.5, -0.06, 0.36), 0.08, 0.06, WOOD_L)
        with at(0, -0.22, zc, ry=DEG(60)):
            for k in range(n):
                with at(ry=TAU * k / n): pala(R, G(hx('#39423f'), 0.45))
            lathe([(0, 0.34), (0.10, 0.28), (0.17, 0.14), (0.19, 0), (0.19, -0.12), (0, -0.12)], 14, G(RED, 0.7), rx=DEG(90))


def platform(h=2.3, x=0, y=0, rz=0, sus=True):
    """Bakım merdiveni: tekerlekli, korkuluklu; yerel −y yönünden çıkılır."""
    c = YELLOW
    W2 = 0.62
    n = 8
    with at(x, y, 0, rz):
        run = h * 0.80
        for e in (-1, 1):
            beam((e * W2, -run, 0.10), (e * W2, 0, h), 0.07, 0.15, c)
            beam((e * W2, 0, 0.10), (e * W2, 0, h), 0.08, 0.08, c)
            beam((e * W2, 1.2, 0.10), (e * W2, 1.2, h), 0.08, 0.08, c)
            beam((e * W2, 0, 0.35), (e * W2, 1.2, h - 0.2), 0.05, 0.05, c)
            beam((e * W2, -run, 0.12), (e * W2, 1.2, 0.12), 0.08, 0.08, c)
            beam((e * W2, -run * 0.98, 1.0), (e * W2, 0, h + 1.0), 0.045, 0.045, c)
            for q in (0.0, 0.5): beam((e * W2, -run * (1 - q), 0.1 + h * q), (e * W2, -run * (1 - q), 1.0 + h * q), 0.04, 0.04, c)
            beam((e * W2, 0, h + 1.0), (e * W2, 1.2, h + 1.0), 0.045, 0.045, c)
            beam((e * W2, 0, h + 0.5), (e * W2, 1.2, h + 0.5), 0.035, 0.035, c)
            for yy in (0, 1.2): beam((e * W2, yy, h), (e * W2, yy, h + 1.0), 0.045, 0.045, c)
            for yy in (-run + 0.2, 1.1): cyl(0.14, 0.08, RUBBER, e * (W2 + 0.07) - 0.04, yy, 0.14, 12, ry=DEG(90))
        beam((-W2, 1.2, h + 1.0), (W2, 1.2, h + 1.0), 0.045, 0.045, c)
        beam((-W2, 1.2, h + 0.5), (W2, 1.2, h + 0.5), 0.035, 0.035, c)
        box(2 * W2 + 0.1, 1.3, 0.06, G(GREY_D, 0.3), 0, 0.6, h - 0.03)
        hazard(-W2 - 0.04, W2 + 0.04, -0.05, h - 0.10, h + 0.03, 0.02, 0.18)
        for k in range(n):
            u = (k + 0.5) / n
            box(2 * W2 - 0.08, 0.24, 0.035, G(GREY, 0.35), 0, -run * (1 - u), 0.1 + (h - 0.1) * u)
        if sus:
            for e in (-1, 1): girland([(e * W2, -run * 0.98, 1.02), (e * W2, -run * 0.5, 1.0 + h * 0.5 - 0.05), (e * W2, 0, h + 1.0), (e * W2, 1.2, h + 1.0)], 0.12, 0.07, 0.22, 0.45)
            fiyonk(0.26, RED, -W2, -run, 1.05, 0.3)


def cekici(x=0, y=0, rz=0):
    """Uçak çekicisi; önü yerel −y. Izgarasında çelenk, tepesinde geyik boynuzu."""
    c, d = YELLOW, G(IRON, 0.35)
    with at(x, y, 0, rz):
        box(1.35, 2.7, 0.34, d, 0, 0, 0.34)
        box(1.20, 1.25, 0.62, c, 0, -0.72, 0.62)
        box(1.06, 1.15, 0.10, mul(c, 1.08), 0, -0.72, 1.24)
        box(1.0, 0.05, 0.46, d, 0, -1.36, 0.68)
        for k in range(6): box(0.92, 0.03, 0.03, G(STEELP, 0.8), 0, -1.395, 0.72 + k * 0.07)
        hazard(-0.70, 0.70, -1.40, 0.34, 0.58, 0.03, 0.22)
        box(1.45, 0.22, 0.26, d, 0, -1.42, 0.33)
        box(1.30, 0.22, 0.26, d, 0, 1.40, 0.36)
        for e in (-1, 1):
            lathe([(0, 0.05), (0.09, 0.04), (0.11, 0)], 12, G(hx('#fff2cf'), 0.9), e * 0.48, -1.375, 1.05, rx=DEG(90))
            lathe([(0.115, -0.02), (0.125, 0.035), (0.105, 0.045)], 12, G(STEELP, CHROME), e * 0.48, -1.375, 1.05, rx=DEG(90))
            for yy, r in ((-0.85, 0.40), (0.85, 0.48)):
                lastik(r, 0.30, 0.80 if e > 0 else -1.10, yy, r, YEL, ry=DEG(90))
            # çamurluk
            for yy, r in ((-0.85, 0.40), (0.85, 0.48)):
                pts = [(e * 0.82, yy + math.cos(a) * (r + 0.08), r + math.sin(a) * (r + 0.08)) for a in [math.pi * (0.12 + 0.76 * k / 7) for k in range(8)]]
                vs, fs = [], []
                for p in pts: vs += [(p[0] - 0.20, p[1], p[2]), (p[0] + 0.20, p[1], p[2])]
                for k in range(7): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
                add(vs, fs, mul(c, 1.04))
        box(0.62, 0.55, 0.14, G(hx('#3b3230'), 0.25), 0, 0.46, 0.92)
        box(0.62, 0.12, 0.52, G(hx('#3b3230'), 0.25), 0, 0.76, 0.98, rx=DEG(-8))
        box(1.2, 1.2, 0.22, mul(c, 0.9), 0, 0.75, 0.66)
        beam((0, -0.06, 1.1), (0, 0.16, 1.45), 0.04, 0.04, d)
        tube([(0.20 * math.cos(a), 0.18 + 0.10 * math.sin(a), 1.47 + 0.16 * math.sin(a)) for a in [TAU * k / 14 for k in range(14)]], 0.018, d, 5, True)
        for e in (-1, 1):
            beam((e * 0.58, 1.15, 0.85), (e * 0.58, 1.15, 2.05), 0.05, 0.05, d)
        beam((-0.6, 1.15, 2.05), (0.6, 1.15, 2.05), 0.06, 0.05, d)
        # geyik boynuzu ve kırmızı burun
        for e in (-1, 1):
            b = [(e * 0.30, 1.15, 2.05), (e * 0.45, 1.13, 2.35), (e * 0.72, 1.12, 2.58), (e * 0.80, 1.10, 2.86)]
            tube(b, [0.045, 0.04, 0.032, 0.018], WOOD, 6)
            for i, (dx, dz) in ((1, (0.28, 0.04)), (2, (0.24, 0.10)), (1, (-0.10, 0.28))): tube([b[i], (b[i][0] + e * dx, b[i][1], b[i][2] + dz)], [0.032, 0.014], WOOD, 5)
        ball(0.17, G(RED, GLOSSY), 0, -1.50, 0.98, 12, 8)
        celenk(0.34, 0, -1.47, 1.34)


def tupler(x=0, y=0, rz=0):
    """İki tüplü kaynak arabası."""
    with at(x, y, 0, rz):
        for e, c in ((-1, GREEN), (1, hx('#a8342f'))):
            lathe([(0, 0.14), (0.125, 0.14), (0.125, 1.30), (0.09, 1.42), (0.04, 1.47), (0.04, 1.56), (0, 1.56)], 12, G(c, 0.5), e * 0.16, 0, 0)
            cyl(0.03, 0.10, G(BRASS, 0.8), e * 0.16, -0.06, 1.5, 6, rx=DEG(90))
            lathe([(0, 0), (0.05, 0), (0.05, 0.03), (0, 0.03)], 10, G(WHITE, 0.6), e * 0.16, -0.14, 1.50, rx=DEG(90))
        box(0.66, 0.34, 0.05, G(IRON, 0.3), 0, 0, 0.10)
        for e in (-1, 1):
            beam((e * 0.30, 0.16, 0.1), (e * 0.24, 0.20, 1.25), 0.035, 0.035, G(IRON, 0.3))
            lastik(0.15, 0.08, e * 0.40 - 0.04, 0.18, 0.15, GREY, ry=DEG(90))
        beam((-0.24, 0.20, 1.25), (0.24, 0.20, 1.25), 0.035, 0.035, G(IRON, 0.3))
        tube([(-0.16, -0.16, 1.5), (-0.34, -0.22, 0.9), (-0.22, -0.2, 0.4), (0.1, -0.22, 0.55), (0.34, -0.22, 1.0), (0.16, -0.16, 1.5)], 0.016, G(RED, 0.3), 5)


def yangin(x, y, z=0.9, rz=0):
    """Duvarda yangın tüpü ve levhası."""
    with at(x, y, z, rz):
        lathe([(0, 0), (0.085, 0), (0.085, 0.42), (0.05, 0.50), (0.03, 0.56), (0, 0.56)], 10, G(RED, 0.6))
        box(0.10, 0.04, 0.05, G(IRON, 0.4), 0, 0, 0.55)
        tube([(0.03, 0, 0.56), (0.13, 0, 0.46), (0.12, 0, 0.15)], 0.013, G(IRON, 0.2), 5)
        box(0.34, 0.02, 0.34, G(RED, 0.3), 0, 0.08, 0.80)
        box(0.18, 0.025, 0.18, WHITE, 0, 0.078, 0.88)


def kardanadam(x=0, y=0, rz=0):
    """Kardan adam: beyaz boyalı lastiklerden gövde, varil kapağı şapka, atkı."""
    w = [hx('#e9eef1'), hx('#dfe6ea'), hx('#eef2f4')]
    with at(x, y, 0, rz):
        z = 0
        for i, (r, h) in enumerate(((0.62, 0.30), (0.66, 0.30), (0.60, 0.28), (0.50, 0.26), (0.46, 0.25), (0.38, 0.22))):
            b = r * 0.5
            lathe([(0, 0.01), (b, 0.01), (r * 0.80, 0.0), (r * 0.96, h * 0.16), (r, h * 0.5), (r * 0.96, h * 0.84), (r * 0.80, h), (b, h * 0.99), (0, h * 0.99)], 20, G(w[i % 3], 0.18), 0, 0, z)
            z += h * 0.985
        # baş
        ball(0.34, G(WHITE, 0.2), 0, 0, z + 0.26, 18, 12, 0.96)
        zb = z + 0.26
        lathe([(0.0, 0.46), (0.055, 0.02), (0.05, 0)], 10, G(hx('#e07b35'), 0.3), 0.0, -0.30, zb - 0.01, rx=DEG(96))
        for e in (-1, 1): ball(0.042, G(IRON, 0.9), e * 0.12, -0.305, zb + 0.10, 8, 6)
        for k in range(5):
            a = DEG(-34 + 17 * k)
            ball(0.022, G(IRON, 0.8), math.sin(a) * 0.19, -0.30 + abs(math.sin(a)) * 0.03, zb - 0.13 - math.cos(a) * 0.035 + 0.02, 6, 4)
        for k in range(3): ball(0.045, G(IRON, 0.6), 0, -0.58 + k * 0.045, 0.62 + k * 0.33, 8, 5)
        # atkı
        lathe([(0.30, z - 0.06), (0.41, z - 0.03), (0.42, z + 0.05), (0.30, z + 0.09)], 18, [G(RED, 0.1), G(mul(RED, 1.12), 0.1), G(RED, 0.1)])
        for q, rr in ((0.13, 0.10), (0.24, -0.16)):
            with at(q, -0.40, z - 0.02, rr):
                box(0.15, 0.045, 0.62, G(RED, 0.1), 0, 0, -0.60, rx=DEG(6))
                for k in range(3): box(0.152, 0.047, 0.05, G(CREAM, 0.1), 0, 0.0, -0.56 + k * 0.13, rx=DEG(6))
        # silindir şapka
        with at(0.02, 0.02, zb + 0.27, rx=DEG(-6), ry=DEG(5)):
            lathe([(0, 0), (0.36, 0.0), (0.37, 0.03), (0.235, 0.04), (0.225, 0.36), (0.0, 0.37)], 18, G(hx('#2b3233'), 0.35))
            lathe([(0.238, 0.045), (0.236, 0.12)], 18, G(RED, 0.4))
            for e in (-1, 1): filiz((0.08, -0.24, 0.09), (e, -0.2, 0.5), 0.18, 0.05, PINE, PINE_L)
            ball(0.032, G(RED, GLOSSY), 0.08, -0.255, 0.09, 7, 5)
        # kollar: süpürge ve anahtar
        for e in (-1, 1):
            tube([(e * 0.42, -0.05, 1.22), (e * 0.80, -0.14, 1.42), (e * 1.02, -0.16, 1.66)], [0.032, 0.026, 0.02], WOOD_D, 6)
            for q in (-0.12, 0.10): tube([(e * 1.0, -0.16, 1.64), (e * (1.10 + q), -0.18, 1.82)], [0.018, 0.010], WOOD_D, 5)


def geyik(s=1.0, x=0, y=0, rz=0, burun=RED):
    """Kütükten geyik: yılbaşı süsü."""
    b, e2 = hx('#9a754b'), hx('#d7bd90')
    with at(x, y, 0, rz, s):
        with at(0, 0.42, 0.98, rx=DEG(90)):
            lathe([(0, 0), (0.21, 0.0), (0.225, 0.02), (0.225, 0.86), (0.21, 0.88), (0, 0.88)], 12, [e2, e2, b, e2, e2])
        for ex in (-0.12, 0.12):
            for yy in (-0.34, 0.30): tube([(ex, yy, 0.92), (ex * 1.45, yy + (0.03 if yy > 0 else -0.03), 0)], [0.042, 0.035], b, 7)
        tube([(0, -0.36, 1.06), (0, -0.50, 1.42)], [0.11, 0.095], b, 9)
        with at(0, -0.36, 1.52, rx=DEG(82)):
            lathe([(0, 0), (0.12, 0.0), (0.125, 0.02), (0.105, 0.36), (0.095, 0.38), (0, 0.38)], 10, [e2, e2, b, e2, e2])
        ball(0.055, G(burun, GLOSSY), 0, -0.76, 1.565, 9, 7)
        bulb((0, -0.82, 1.565), LRED, 0.075)
        for q in (-1, 1):
            ball(0.018, G(IRON, 0.9), q * 0.075, -0.62, 1.655, 6, 4)
            filiz((q * 0.09, -0.42, 1.62), (q, 0.2, 0.25), 0.18, 0.06, b, e2)
            a = [(q * 0.05, -0.42, 1.62), (q * 0.16, -0.40, 1.86), (q * 0.34, -0.40, 2.02), (q * 0.40, -0.42, 2.24)]
            tube(a, [0.026, 0.023, 0.018, 0.010], WOOD_D, 5)
            for i, (dx, dz) in ((1, (0.18, 0.02)), (2, (0.18, 0.06)), (2, (0.02, 0.20)), (1, (-0.04, 0.20))): tube([a[i], (a[i][0] + q * dx, a[i][1] - 0.03, a[i][2] + dz)], [0.018, 0.008], WOOD_D, 4)
        ball(0.06, WHITE, 0, 0.46, 1.06, 7, 5)
        lathe([(0.115, 0), (0.16, 0.02), (0.16, 0.11), (0.105, 0.14)], 12, G(RED, 0.1), 0, -0.43, 1.16, rx=DEG(20))
        box(0.10, 0.03, 0.34, G(RED, 0.1), 0.07, -0.585, 0.86, rx=DEG(-4))


def cift_kanat():
    """Tavana asılı küçük çift kanatlı: kırmızı krem; burnu yerel −y."""
    f, w, st = G(RED, 0.3), G(CREAM, 0.15), G(WOOD, 0.3)

    def kanat(L, ch, z, y0):
        n = 8
        for k in range(n):
            x0, x1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n
            c = f if k in (0, n - 1) else w
            t = 0.075
            vs = []
            for xx in (x0, x1): vs += [(xx, y0 - ch / 2, z + 0.02), (xx, y0 - ch * 0.22, z + t), (xx, y0 + ch / 2, z + 0.01), (xx, y0 - ch * 0.22, z - 0.01)]
            add(vs, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)], c)
    kanat(8.4, 1.25, 0.95, -0.55)
    kanat(7.4, 1.15, -0.42, -0.25)
    with at(rx=DEG(90)):
        lathe([(0, 1.62), (0.10, 1.60), (0.30, 1.42), (0.42, 1.18), (0.44, 0.75), (0.43, 0.1), (0.38, -0.9), (0.26, -2.2), (0.12, -3.2), (0.04, -3.45)], 12, [G(STEELP, 0.8), f, f, f, w, w, f, f, f])
    for e in (-1, 1):
        for xx in (1.2, 3.1):
            for yy in (-0.95, -0.05): beam((e * xx, yy, -0.36), (e * (xx + 0.12), yy - 0.28, 0.98), 0.045, 0.09, st)
        for yy in (-0.95, -0.1): beam((e * 0.28, yy, 0.3), (e * 0.55, yy - 0.15, 0.97), 0.04, 0.07, st)
        tube([(e * 1.2, -0.95, -0.36), (e * 3.2, -1.2, 0.98)], 0.008, IRON, 3)
        tube([(e * 3.1, -0.95, -0.36), (e * 1.3, -1.2, 0.98)], 0.008, IRON, 3)
        beam((e * 0.25, -0.95, -0.3), (e * 0.72, -1.15, -0.98), 0.05, 0.07, st)
        lastik(0.34, 0.10, e * 0.78 - 0.05, -1.15, -1.0, RED, ry=DEG(90))
        vs = [(e * 0.05, 2.65, 0.10), (e * 1.25, 2.95, 0.10), (e * 1.15, 3.50, 0.10), (e * 0.05, 3.55, 0.10)]
        add([(x, y, z + dz) for dz in (0, 0.05) for x, y, z in vs], [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], w)
    add([(dx, y, z) for dx in (-0.03, 0.03) for y, z in ((2.7, 0.1), (3.0, 0.85), (3.45, 0.95), (3.75, 0.1))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], f)
    with at(0, -1.66, 0):
        for k in range(2):
            with at(ry=math.pi * k + 0.5): pala(1.15, G(WOOD_D, 0.5), BRASS)
    for x, y in ((-1.2, -0.55), (1.2, -0.55), (0, 2.4)): tube([(x, y, 1.0 if y < 0 else 0.3), (x * 1.1, y, 5.0)], 0.012, IRON, 3)
    # kanat boyunca ampul
    for k in range(27): bulb((-4.2 + 8.4 * k / 26, -1.19, 0.97), WARM, 0.04)
    for k in range(23): bulb((-3.7 + 7.4 * k / 22, -0.84, -0.40), WARM if k % 2 else LRED, 0.04)
    glow((0, -1.9, 0.2), 10)


def tabela(yazi, h=2.1, x=0, y=0, z=0):
    """Ampullü rakamlar (ayrı nesne: yalnız yılbaşı döneminde görünür)."""
    SEG = {
        '2': [(0.05, 0.78), (0.12, 0.92), (0.30, 1.0), (0.50, 0.93), (0.58, 0.76), (0.52, 0.58), (0.05, 0.0), (0.62, 0.0)],
        '0': [(0.32, 1.0), (0.12, 0.90), (0.04, 0.5), (0.12, 0.10), (0.32, 0.0), (0.52, 0.10), (0.60, 0.5), (0.52, 0.90), (0.32, 1.0)],
        '7': [(0.04, 1.0), (0.62, 1.0), (0.24, 0.0)],
        '8': [(0.32, 0.53), (0.12, 0.64), (0.08, 0.80), (0.18, 0.95), (0.32, 1.0), (0.46, 0.95), (0.56, 0.80), (0.52, 0.64), (0.32, 0.53), (0.08, 0.40), (0.04, 0.22), (0.14, 0.06), (0.32, 0.0), (0.50, 0.06), (0.60, 0.22), (0.56, 0.40), (0.32, 0.53)],
    }
    global KUME
    W1 = h * 0.86
    tot = W1 * len(yazi)
    t = h * 0.17
    KUME = 27      # ampulleri de tabelayla birlikte gizlenir
    for i, ch in enumerate(yazi):
        pts = [((-tot / 2 + i * W1 + W1 * 0.12 + px * h), pz * h) for px, pz in SEG[ch]]
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, bz - az)
            ux, uz = (bx - ax) / L, (bz - az) / L
            e = t * 0.36
            a, b = (x + ax - ux * e, y, z + az - uz * e), (x + bx + ux * e, y, z + bz + uz * e)
            beam(a, b, t, 0.22, G(RED, 0.4), (0, 1, 0), True)
            with into('isik27'): beam((a[0], y - 0.115, a[2]), (b[0], y - 0.115, b[2]), t * 0.66, 0.012, hx('#ffe1a6'), (0, 1, 0), True)
            n = max(1, round(L / 0.235))
            for k in range(n): bulb((x + ax + (bx - ax) * (k + 0.5) / n, y - 0.17, z + az + (bz - az) * (k + 0.5) / n), WARM, 0.062)
    KUME = -1
    glow((x - tot * 0.25, y - 1.2, z + h / 2), 34)
    glow((x + tot * 0.25, y - 1.2, z + h / 2), 34)


def bayraklar(a, b, sag, n):
    """Üçgen bayrak dizisi."""
    p = swag(a, b, sag, n)
    tube([q.to_tuple() for q in p], 0.012, CREAM, 3)
    for k in range(n):
        c = [RED, CREAM, GREEN, GOLD][k % 4]
        u, v = p[k], p[k + 1]
        m = (u + v) / 2
        e = (v - u) * 0.42
        add([(m - e).to_tuple(), (m + e).to_tuple(), (m.x, m.y - 0.03, m.z - 0.46)], [(0, 1, 2)], G(jit(c, 0.05), 0.1))


def ampul_ipi(a, b, sag, adim=0.62, r=0.05, mult=False):
    """Çıplak ampul dizisi."""
    L = (Vector(b) - Vector(a)).length
    n = max(4, int(L / adim))
    p = swag(a, b, sag, n)
    tube([q.to_tuple() for q in swag(a, b, sag, max(6, n // 2))], 0.014, IRON, 3)
    for k in range(1, n):
        q = p[k]
        cyl(0.022, 0.06, IRON, q.x, q.y, q.z - 0.06, 5, caps=False)
        bulb((q.x, q.y, q.z - 0.10), MULTI[k % 5] if mult else WARM, r)
    for f in (0.25, 0.5, 0.75): glow(swag(a, b, sag, 4)[int(f * 4)] - Vector((0, 0, 0.25)), 4 + L * 0.35)


# ------------------------------------------------------------------ ofis
def ofis():
    """İki katlı ofis bloğu: solda, arkada. Üstte ışıklı pencereler, önünde balkon; merdiven öne iner."""
    x0, x1, y0, y1 = -27.55, -20.6, 27.6, 39.6
    zf, zt = 3.3, 6.55
    wl, wu = hx('#d8d3c0'), hx('#6d9583')
    with dens(1.4):
        # alt kat: ön yüz (+x) üç göz
        box(0.16, y1 - y0, 1.15, wu, x1, (y0 + y1) / 2, 0, skip='b')
        box(0.16, y1 - y0, 0.55, wl, x1, (y0 + y1) / 2, 2.75, skip='')
        for y in (y0 + 0.1, 30.2, 32.4, 35.0, 37.2, y1 - 0.1): box(0.20, 0.34, zf, wl, x1, y, 0, skip='b')
        box(0.16, 2.0, 1.75, wl, x1, 38.2, 1.1)
        # kapı (alt) ve vitrin pencereler
        box(0.12, 1.15, 2.25, G(RED, PAINT), x1 + 0.02, 31.3, 0.02)
        box(0.05, 0.75, 0.75, G(hx('#ffe9bd'), 0.8), x1 + 0.07, 31.3, 1.30)
        for a, b in ((y0 + 0.27, 30.03), (32.57, 34.83), (35.17, 37.03)): window((x1 + 0.03, b, 0), (x1 + 0.03, a, 0), 1.15, 2.75, 4, 2, (1, 0, 0), 'ofis')
        # kısa yüz (−y, kameraya bakan)
        box(x1 - x0, 0.16, 1.15, wu, (x0 + x1) / 2, y0, 0, skip='b')
        box(x1 - x0, 0.16, zf - 2.75, wl, (x0 + x1) / 2, y0, 2.75)
        for x in (x0 + 0.1, -25.3, -22.9, x1 - 0.1): box(0.34, 0.20, zf, wl, x, y0, 0, skip='b')
        for a, b in ((x0 + 0.27, -25.47), (-25.13, -23.07), (-22.73, x1 - 0.27)): window((a, y0 - 0.03, 0), (b, y0 - 0.03, 0), 1.15, 2.75, 4, 2, (0, -1, 0), 'ofis')
        # döşeme, balkon
        box(x1 - x0 + 1.9, y1 - y0 + 0.25, 0.24, G(STEEL, PAINT), (x0 + x1 + 1.9) / 2, (y0 + y1) / 2 - 0.12, zf)
        hazard_y(x1 + 1.91, y0 - 0.25, y1, zf + 0.02, zf + 0.22)
        hazard(x0, x1 + 1.9, y0 - 0.255, zf + 0.02, zf + 0.22, 0.01, 0.35)
        for y in (y0 + 0.3, 31.6, 35.6, y1 - 0.4): beam((x1 + 0.05, y, zf - 1.0), (x1 + 1.75, y, zf), 0.10, 0.12, G(STEEL_D, 0.3), (0, 1, 0))
        # üst kat
        z = zf + 0.24
        box(0.16, y1 - y0, 0.95, wu, x1, (y0 + y1) / 2, z, skip='b')
        box(0.16, y1 - y0, zt - z - 2.35, wl, x1, (y0 + y1) / 2, z + 2.35)
        for y in (y0 + 0.1, 30.0, 32.4, 34.8, 36.2, y1 - 0.1): box(0.20, 0.26, zt - z, wl, x1, y, z, skip='b')
        for a, b in ((y0 + 0.23, 29.87), (30.13, 32.27), (32.53, 34.67), (36.33, 39.37)): window((x1 + 0.03, b, 0), (x1 + 0.03, a, 0), z + 0.95, z + 2.35, 4, 2, (1, 0, 0), 'ofis')
        box(0.12, 1.14, 2.35, G(DOOR, PAINT), x1 + 0.02, 35.5, z)
        box(0.05, 0.7, 0.8, G(hx('#ffe9bd'), 0.8), x1 + 0.07, 35.5, z + 1.25)
        box(x1 - x0, 0.16, 0.95, wu, (x0 + x1) / 2, y0, z, skip='b')
        box(x1 - x0, 0.16, zt - z - 2.35, wl, (x0 + x1) / 2, y0, z + 2.35)
        for x in (x0 + 0.1, -25.3, -22.9, x1 - 0.1): box(0.26, 0.20, zt - z, wl, x, y0, z, skip='b')
        for a, b in ((x0 + 0.23, -25.43), (-25.17, -23.03), (-22.77, x1 - 0.23)): window((a, y0 - 0.03, 0), (b, y0 - 0.03, 0), z + 0.95, z + 2.35, 4, 2, (0, -1, 0), 'ofis')
        box(x1 - x0 + 0.7, y1 - y0 + 0.4, 0.20, G(STEEL_D, 0.2), (x0 + x1) / 2 + 0.2, (y0 + y1) / 2 - 0.2, zt)
    with dens(1.6):
        # korkuluk
        c = YELLOW
        zr = zf + 0.24
        xr = x1 + 1.85
        ys = [y0 - 0.2 + (y1 - y0 + 0.2) * k / 8 for k in range(9)]
        for y in ys: beam((xr, y, zr), (xr, y, zr + 1.05), 0.05, 0.05, c)
        for h in (0.55, 1.05): beam((xr, ys[0], zr + h), (xr, ys[-1], zr + h), 0.05, 0.05, c, (1, 0, 0))
        xs = [x0 + (x1 + 0.55 - x0) * k / 5 for k in range(6)]
        for x in xs: beam((x, y0 - 0.22, zr), (x, y0 - 0.22, zr + 1.05), 0.05, 0.05, c)
        for h in (0.55, 1.05): beam((xs[0], y0 - 0.22, zr + h), (xs[-1], y0 - 0.22, zr + h), 0.05, 0.05, c, (0, 1, 0))
        # merdiven: balkonun ön ucundan −y'ye iner
        n, run = 15, 5.2
        xa, xb = x1 + 0.60, x1 + 1.85
        ya = y0 - 0.22
        for xx in (xa, xb):
            beam((xx, ya, zr - 0.10), (xx, ya - run, 0.05), 0.07, 0.26, G(STEEL_D, 0.3), (1, 0, 0))
            for h in (0.55, 1.05): beam((xx, ya, zr + h), (xx, ya - run, h), 0.05, 0.05, c, (1, 0, 0))
            for k in range(5):
                u = k / 4
                beam((xx, ya - run * u, zr * (1 - u)), (xx, ya - run * u, zr * (1 - u) + 1.05), 0.05, 0.05, c)
        for k in range(n):
            u = (k + 0.5) / n
            box(xb - xa, 0.32, 0.05, G(GREY, 0.3), (xa + xb) / 2, ya - run * u, zr * (1 - u) - 0.05)
            box(xb - xa, 0.02, 0.05, G(YEL, 0.3), (xa + xb) / 2, ya - run * u - 0.165, zr * (1 - u) - 0.05)
        # tabela
        box(4.7, 0.06, 0.62, G(DOOR_D, 0.35), -24.1, y0 - 0.13, 2.66)
        yazi('WarSimBox', 0.62, G(CREAM, 0.3), -24.1, y0 - 0.175, 2.76)
        # çatıdakiler
        sandik(1.5, 1.1, 0.9, -22.2, 29.0, zt + 0.2, 0.1)
        sandik(1.1, 1.0, 0.8, -24.2, 29.2, zt + 0.2, -0.2, WOOD_L, damga=RED_D)
        for k in range(3): varil([BLUE, YEL, GREEN][k], -25.6 - 0.62 * (k % 2), 29.0 + 0.6 * k, zt + 0.2)
    with into('ince'):
        hediye(0.9, 0.8, 0.8, RED, GOLD, -22.2, 29.0, zt + 1.12, 0.3, 1)
        girland([(xr, ys[0] + (ys[-1] - ys[0]) * k / 24, zr + 1.04 - 0.26 * abs(math.sin(math.pi * k / 4))) for k in range(25)], 0.19, 0.075, 0.26, 0.55)
        girland([(xs[0] + (xs[-1] - xs[0]) * k / 15, y0 - 0.24, zr + 1.04 - 0.24 * abs(math.sin(math.pi * k / 3))) for k in range(16)], 0.19, 0.075, 0.26, 0.55)
        for xx in (xa, xb): girland([(xx, ya - run * k / 14, zr * (1 - k / 14) + 1.06 - 0.10 * abs(math.sin(math.pi * k / 2.8))) for k in range(15)], 0.15, 0.08, 0.26, 0.6)
        fiyonk(0.42, RED, xb, ya - run - 0.1, 1.05, 0)
        celenk(0.40, x1 + 0.17, 31.3, 1.68, math.pi / 2)
        celenk(0.36, x1 + 0.17, 35.5, z + 1.65, math.pi / 2)
        for x in (-25.3, -22.9): celenk(0.46, x, y0 - 0.16, z + 2.0)
        # saçak ampulleri
        for k in range(30): bulb((x0 + 0.1 + (x1 + 0.4 - x0) * k / 29, y0 - 0.45, zt + 0.02), WARM, 0.05)
        for k in range(48): bulb((x1 + 0.62, y0 - 0.4 + (y1 - y0) * k / 47, zt + 0.02), WARM, 0.05)
        with at(-26.2, 31.5, zt + 0.2): agac(2.4, 0.9, 8, 18, 46, 0.075)
    PRAC.extend([((x1 + 0.9, 29.0, 2.0), 90, 0.5), ((x1 + 0.9, 33.7, 2.0), 90, 0.5), ((x1 + 0.9, 31.2, z + 1.7), 70, 0.5), ((x1 + 0.9, 37.8, z + 1.7), 70, 0.5),
                 ((-26.4, y0 - 0.9, 2.0), 80, 0.5), ((-21.8, y0 - 0.9, 2.0), 80, 0.5), ((-26.4, y0 - 0.9, z + 1.7), 60, 0.5), ((-24.1, y0 - 0.9, z + 1.7), 60, 0.5), ((-21.8, y0 - 0.9, z + 1.7), 60, 0.5)])


def cam_ici(p0, p1, z0, z1, nrm, seed):
    """Işıklı pencerenin içi: yukarıda lamba sıcaklığı, altta eşya gölgeleri, kimisinde yarı inik stor."""
    q = random.Random(seed)
    a, b, nv = Vector(p0), Vector(p1), Vector(nrm)
    L = (b - a).length
    d = (b - a).normalized()
    H = z1 - z0
    P = lambda t, z, o: tuple(a + d * t + nv * o + Vector((0, 0, z)))
    kol = [hx('#d99a4e'), hx('#ffcf86'), hx('#fff0c8')]
    n = 4
    vs = [P(L * i / n, z0 + H * j / 2, 0.0) for j in range(3) for i in range(n + 1)]
    lc = q.uniform(0.25, 0.75) * n
    col = {j * (n + 1) + i: mul(kol[j], 1.0 - 0.13 * abs(i - lc)) for j in range(3) for i in range(n + 1)}
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(2) for i in range(n)]
    f0 = fs[0]
    if (Vector(vs[f0[1]]) - Vector(vs[f0[0]])).cross(Vector(vs[f0[3]]) - Vector(vs[f0[0]])).dot(nv) < 0: fs = [tuple(reversed(f)) for f in fs]
    with into('ofis'):
        add(vs, fs, col)

        def blok(t0, t1, h0, h1, c, o=0.006):
            v = [P(t0, z0 + h0, o), P(t1, z0 + h0, o), P(t1, z0 + h1, o), P(t0, z0 + h1, o)]
            f = (0, 1, 2, 3)
            if (Vector(v[1]) - Vector(v[0])).cross(Vector(v[3]) - Vector(v[0])).dot(nv) < 0: f = (3, 2, 1, 0)
            add(v, [f], c)
        dark = hx('#6b4122')
        t = 0.05
        while t < L - 0.25:                      # klasörler, kutular
            w = q.uniform(0.07, 0.16)
            if q.random() < 0.72: blok(t, t + w * 0.86, 0, q.uniform(0.16, 0.42) * H * 0.7, mix(dark, hx('#b7743a'), q.uniform(0, 0.6)))
            t += w
        if q.random() < 0.55:                    # saksı
            s = q.uniform(0.3, L - 0.5)
            blok(s, s + 0.16, 0, 0.18, hx('#8a4a2a'), 0.008)
            for k in range(6):
                x = s + 0.08 + q.uniform(-0.16, 0.16)
                blok(x - 0.025, x + 0.03, 0.16, 0.30 + q.uniform(0, 0.28), hx('#47583a'), 0.009)
        if q.random() < 0.6:                     # stor
            k = int(q.uniform(3, 8))
            for i in range(k): blok(0.02, L - 0.02, H - 0.07 * i - 0.055, H - 0.07 * i - 0.005, hx('#c98f4e') if i % 2 else hx('#dba869'), 0.010)


def hazard_y(x, y0, y1, z0, z1, step=0.35):
    """Eğik ikaz şeridi, +x'e bakar."""
    n = max(1, round((y1 - y0) / step))
    k = (z1 - z0) * 0.9
    vs, fs, cs = [], [], []
    for i in range(-1, n + 1):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        q = [(min(y1, max(y0, p)), z) for p, z in ((a, z0), (b, z0), (b + k, z1), (a + k, z1))]
        o = len(vs)
        vs += [(x, p, z) for p, z in q]
        fs.append((o, o + 1, o + 2, o + 3))
        cs.append(YEL if i % 2 else BLK)
    add(vs, fs, cs)


def vinc(x, y):
    """Ayaklı zincirli vinç, altında motor."""
    c = YELLOW
    with at(x, y, 0):
        for e in (-1, 1):
            for yy in (-1, 1): beam((e * 1.9, yy * 0.85, 0.12), (e * 1.9, yy * 0.06, 3.55), 0.10, 0.10, c)
            beam((e * 1.9, -0.95, 0.14), (e * 1.9, 0.95, 0.14), 0.12, 0.10, c, caps=True)
            beam((e * 1.9, -0.45, 1.75), (e * 1.9, 0.45, 1.75), 0.07, 0.07, c)
            for yy in (-0.85, 0.85): cyl(0.11, 0.08, RUBBER, e * 1.9 - 0.04, yy, 0.11, 10, ry=DEG(90))
        beam((-2.15, 0, 3.64), (2.15, 0, 3.64), 0.14, 0.24, c, caps=True)
        box(0.30, 0.30, 0.34, G(RED, 0.5), 0, 0, 3.12)
        tube([(0, 0, 3.12), (0, 0, 2.15)], 0.022, G(STEELP, 0.8), 5)
        tube([(0.12, 0, 3.12), (0.15, 0.05, 1.4), (0.18, 0.02, 3.0)], 0.012, G(STEELP, 0.8), 4)
        with at(0, 0.1, 1.48): yildiz_motor(0.92)


def soba(x, y, rz=0):
    """Varilden soba: içi kor; borusu duvara."""
    with at(x, y, 0, rz):
        for e in (-1, 1):
            for yy in (0.14, 0.72): beam((e * 0.22, yy, 0), (e * 0.16, yy, 0.30), 0.05, 0.05, IRON)
        lathe([(0, 0), (0.30, 0), (0.30, 0.9), (0, 0.9)], 14, G(hx('#2f3132'), 0.3), 0, 0.88, 0.55, rx=DEG(90))
        with into('ofis'): lathe([(0, 0), (0.19, 0)], 12, hx('#ff8a3a'), 0, -0.035, 0.55, rx=DEG(90))
        lathe([(0.19, 0.03), (0.24, 0.05), (0.27, 0.02)], 12, G(IRON, 0.5), 0, 0, 0.55, rx=DEG(90))
        tube([(0, 0.7, 0.80), (0, 0.7, 3.4), (0, 1.3, 3.8)], 0.075, G(IRON, 0.3), 8)
        cyl(0.11, 0.16, G(hx('#49616e'), 0.6), 0.02, 0.4, 0.85, 10)
        q = STACK[-1] @ Vector((0, -0.5, 0.5))
        PRAC.append((tuple(q), 70, 0.15))


def poster(x, y, z, rz, w, h, bg, fg, tur=0):
    """Çerçeveli resim: düz renk zemin, uçak silueti."""
    with at(x, y, z, rz):
        box(w + 0.10, 0.03, h + 0.10, G(WOOD_D, 0.2), 0, 0, 0)
        box(w, 0.035, h, G(bg, 0.25), 0, -0.003, 0.05)
        with at(0, -0.024, 0.05 + h * 0.56, rx=DEG(90), sc=min(w, h) * 0.40):
            if tur == 0: p = [(0, 0.95), (0.09, 0.62), (0.10, 0.30), (0.95, 0.02), (0.95, -0.16), (0.10, -0.10), (0.07, -0.62), (0.34, -0.80), (0.34, -0.92), (0, -0.84), (-0.34, -0.92), (-0.34, -0.80), (-0.07, -0.62), (-0.10, -0.10), (-0.95, -0.16), (-0.95, 0.02), (-0.10, 0.30), (-0.09, 0.62)]
            else: p = [(0, 0.98), (0.07, 0.62), (0.10, 0.34), (0.80, -0.42), (0.80, -0.60), (0.12, -0.34), (0.09, -0.66), (0.36, -0.92), (0.36, -1.0), (0, -0.90), (-0.36, -1.0), (-0.36, -0.92), (-0.09, -0.66), (-0.12, -0.34), (-0.80, -0.60), (-0.80, -0.42), (-0.10, 0.34), (-0.07, 0.62)]
            slab(list(reversed(p)), 0.004, fg)
        box(w * 0.7, 0.04, h * 0.05, fg, 0, -0.004, 0.05 + h * 0.10)


def saat(x, y, z, rz):
    with at(x, y, z, rz):
        lathe([(0, 0.05), (0.34, 0.05), (0.40, 0.09), (0.42, 0.0)], 24, [G(WHITE, 0.5), G(DOOR_D, 0.5), G(DOOR_D, 0.5)], rx=DEG(90))
        for k in range(12):
            a = TAU * k / 12
            beam((math.sin(a) * 0.27, -0.06, math.cos(a) * 0.27), (math.sin(a) * 0.32, -0.06, math.cos(a) * 0.32), 0.02, 0.01, BLK, (0, 1, 0))
        beam((0, -0.065, 0), (-0.10, -0.065, 0.15), 0.03, 0.01, BLK, (0, 1, 0))
        beam((0, -0.07, 0), (-0.012, -0.07, 0.28), 0.02, 0.01, BLK, (0, 1, 0))


# ------------------------------------------------------------------ yerleşim
def esya():
    """Duvar dipleri: büyük yüzeyler ışık haritasına ('govde'), ince parçalar köşe ışığına ('ince')."""
    buck('govde')
    ofis()
    with dens(1.5):
        # sol: atölye
        with at(-26.75, 17.4, 0, math.pi / 2): tezgah(4.8)
        with at(-26.75, 11.4, 0, math.pi / 2): tezgah(4.8)
        dolap(6, -27.1, 21.9, 0, math.pi / 2)
        # sol ön: varil ve lastik
        for k in range(4): varil([BLUE, YEL, GREEN, RED][k % 4], -26.9, 7.6 - k * 0.64, 0, 0, CREAM if k % 2 else None)
        for k in range(3): varil([GREEN, BLUE, YEL][k], -26.25, 7.3 - k * 0.64, 0)
        for k in range(3): varil([YEL, GREEN, BLUE][k], -26.9, 7.3 - k * 0.64, 0.885)
        for c_, yy in ((4, 4.2), (3, 3.1), (5, 2.0)):
            for k in range(c_): lastik(0.50, 0.27, -26.8 + rnd.uniform(-0.04, 0.04), yy, k * 0.272, GREY)
        # sağ: raflar
        raf(4, 2.75, 1.1, (0.15, 1.75, 3.3), 4.7, 26.6, 30.2, -math.pi / 2)
        raf(3, 2.75, 1.1, (0.15, 1.75, 3.3), 4.7, 26.6, -13.0, -math.pi / 2)
        raf(3, 2.75, 1.1, (0.15, 1.75, 3.3), 4.7, -26.6, -13.0, math.pi / 2)
        # sandık adaları
        sandik(1.7, 1.2, 1.1, 20.9, 36.6, 0, 0.1, damga=RED_D)
        sandik(1.4, 1.1, 0.95, 19.2, 37.1, 0, -0.15, WOOD_L)
        sandik(1.2, 1.0, 0.85, 20.7, 36.6, 1.1, -0.2, WOOD_L, damga=BLUE_D)
    buck('ince')
    # sağ: motor atölyesi
    vinc(24.0, 18.4)
    motor_sehpa(1.0, 24.6, 13.6, -0.5)
    jet_motor(23.6, 9.2, 0.16)
    takimdolap(RED, 27.0, 21.6, 0, -math.pi / 2)
    takimdolap(BLUE, 27.0, 15.9, 0, -math.pi / 2)
    tupler(26.8, 11.6, -1.2)
    soba(26.2, 6.2, -1.1)
    with at(22.6, 2.0, 0, -0.62): cekici()
    # sol: masaya yakın şeyler
    takimdolap(RED, -24.2, 14.6, 0, math.pi / 2 - 0.3)
    motor_sehpa(0.85, -23.6, 9.2, 0.7)
    with at(-23.4, 4.0, 0, 0.9): platform(2.1)
    pervane(1.5, -25.6, 0.2, 0.9)
    # duvar ayrıntıları
    for y in (24.6, 0.6, -5.0): yangin(-27.60, y, 0.95, math.pi / 2)
    for y in (22.9, 12.0, -6.4): yangin(27.60, y, 0.95, -math.pi / 2)
    for k, (bg, fg, t) in enumerate(((hx('#c9d7df'), BLUE_D, 0), (CREAM, RED_D, 1), (hx('#b7cdbb'), PINE_D, 0), (hx('#e3c98f'), hx('#5c4326'), 1), (hx('#d7b3a6'), hx('#6c3229'), 0))):
        poster(-27.66, 23.6 - k * 0.001 - k * 3.15, 2.75, math.pi / 2, 0.95, 1.2, bg, fg, t) if k < 3 else poster(27.66, 10.4 - (k - 3) * 3.0, 2.75, -math.pi / 2, 0.95, 1.2, bg, fg, t)
    for s in (-1, 1):
        tube([(s * 27.5, Y1 - 1, 3.0), (s * 27.5, Y0 + 1, 3.0)], 0.05, G(GREY, 0.4), 6)
        tube([(s * 27.5, Y1 - 1, 3.22), (s * 27.5, Y0 + 1, 3.22)], 0.035, G(COPPER, 0.6), 6)


def susler():
    """Yılbaşı süsleri: ağaçlar, girlandlar, ışık çadırı, asılı toplar ve yıldızlar."""
    buck('ince')
    # arka ağaçlar
    for s in (-1, 1):
        with at(s * 13.6, 33.4, 0):
            agac(9.6, 3.35, 17, 92, 250, 0.20)
            hediyeler(13, 3.1, 0.55, 1.25, a0=-math.pi * 1.05, a1=math.pi * 0.05)
            hediyeler(7, 2.0, 0.5, 0.9, a0=-math.pi, a1=0)
    kardanadam(8.6, 34.6, -0.18)
    geyik(1.35, -8.6, 34.2, 0.55)
    geyik(1.05, -6.9, 35.4, 0.25, IRON)
    baston(2.5, 0.10, 6.6, 36.4, 0, 0.2)
    baston(2.5, 0.10, -5.2, 36.6, 0, math.pi - 0.2)
    # küçük ağaçlar yanlarda
    with at(21.6, 24.4, 0):
        agac(5.4, 1.9, 12, 42, 120, 0.13)
        hediyeler(7, 1.7, 0.4, 0.85)
    with at(-22.0, -2.6, 0):
        agac(5.0, 1.75, 11, 36, 100, 0.12)
        hediyeler(6, 1.6, 0.4, 0.8)
    # kapının iki yanında ve üstünde girland
    girland([(p.x, Y1 - 0.95, p.z) for k in range(6) for p in swag((-18.6 + k * 6.2, 0, 8.95), (-18.6 + (k + 1) * 6.2, 0, 8.95), 0.75, 7)[:7]] + [(18.6, Y1 - 0.95, 8.95)], 0.30, 0.10, 0.30, 0.62)
    for k in range(7): fiyonk(0.62, RED, -18.6 + k * 6.2, Y1 - 1.25, 8.75, 0, rx=DEG(70))
    for s in (-1, 1): celenk(1.15, s * 9.0, Y1 - 0.95, 4.6)
    for s in (-1, 1): girland([(s * 18.9, Y1 - 0.9, 8.7 - 0.6 * k) for k in range(15)], 0.26, 0.10, 0.30, 0.6)
    # duvar girlandları
    cols = [Y1 - 0.4 - i * BAY for i in range(int((Y1 - Y0) / BAY) + 1)]
    for s in (-1, 1):
        for a, b in zip(cols, cols[1:]):
            if s < 0 and a > 27: continue
            if a < -22: continue
            girland([(s * 27.45, p.y, p.z) for p in swag((0, a, 4.25), (0, b, 4.25), 0.42, 8)], 0.20, 0.10, 0.34, 0.8)
            fiyonk(0.34, RED, s * 27.3, a, 4.12, -s * math.pi / 2, rx=DEG(70))
    # ışık çadırı: hub'dan duvarlara
    hub = (0, 23.1, arch(0, 1.25) - 0.35)
    yildiz(1.25, 0.34, hx('#ffd98a'), 8, 0.46, hub[0], hub[1] - 0.2, hub[2] - 0.9)
    for k in range(8): bulb((math.cos(TAU * k / 8 + math.pi / 2) * 1.2, hub[1] - 0.45, hub[2] - 0.9 + math.sin(TAU * k / 8 + math.pi / 2) * 1.2), LGLD, 0.085)
    bulb((0, hub[1] - 0.6, hub[2] - 0.9), LGLD, 0.16)
    uc = [(-27.2, 39.0, 7.0), (27.2, 39.0, 7.0), (-13, 39.2, 9.4), (13, 39.2, 9.4), (-27.2, 28.6, 7.1), (27.2, 28.6, 7.1), (-27.2, 17.6, 7.0), (27.2, 17.6, 7.0), (-27.2, 6.6, 7.0), (27.2, 6.6, 7.0),
          (-18, 1.1, arch(18, 1.3)), (18, 1.1, arch(18, 1.3)), (-6.5, -4.4, arch(6.5, 1.3)), (6.5, -4.4, arch(6.5, 1.3))]
    for k, p in enumerate(uc): ampul_ipi(hub, p, 1.15 + 0.15 * (k % 3), 0.66, 0.052)
    for y in (-9.9, -20.9):
        for a, b in ((-26, -9), (-9, 9), (9, 26)): ampul_ipi((a, y, arch(a, 1.3)), (b, y, arch(b, 1.3)), 1.3, 0.8, 0.05, True)
    # asılı toplar ve yıldızlar
    for x, y, z, r, c in ((-9.5, 28.6, 10.6, 0.62, RED), (9.5, 28.6, 10.6, 0.62, GOLD), (-15.5, 17.6, 9.2, 0.55, GOLD), (15.5, 17.6, 9.2, 0.55, RED), (-11.2, 12.1, 10.9, 0.46, hx('#7fb7c9')),
                          (11.4, 12.1, 10.7, 0.46, GREEN), (-5.4, 17.6, 12.0, 0.42, GREEN), (5.2, 17.6, 12.1, 0.42, RED), (-20.5, 12.1, 7.6, 0.40, RED), (20.5, 12.1, 7.7, 0.40, GOLD), (-14, 1.1, 9.7, 0.5, GOLD), (14, 1.1, 9.7, 0.5, RED)):
        tube([(x, y, arch(x, 1.25)), (x, y, z)], 0.012, GOLD, 3)
        ball(r, G(c, GLOSSY), x, y, z - r, 20, 14)
        lathe([(r * 0.2, -0.02), (r * 0.22, r * 0.20), (0, r * 0.22)], 10, G(GOLD, 0.85), x, y, z - 0.04)
        lathe([(r * 0.985 + 0.004, -r * 0.16), (r + 0.008, 0), (r * 0.985 + 0.004, r * 0.16)], 20, G(CREAM if c != GOLD else RED, 0.6), x, y, z - r)
    for x, y, z, r in ((-4.6, 28.6, 11.2, 0.55), (4.6, 28.6, 11.2, 0.55), (-17.5, 23.1, 8.8, 0.5), (17.5, 23.1, 8.8, 0.5), (-8.2, 6.6, 11.0, 0.5), (8.2, 6.6, 11.0, 0.5)):
        tube([(x, y, arch(x, 1.25)), (x, y, z + r)], 0.012, GOLD, 3)
        yildiz(r, r * 0.26, hx('#ffd98a'), 5, 0.42, x, y, z)
        bulb((x, y - r * 0.3, z), LGLD, 0.11)
        glow((x, y - 0.6, z), 5)
    # bayraklar
    for s in (-1, 1):
        for a, b in zip(cols[1:], cols[2:]):
            if a < -12: continue
            bayraklar((s * 25.2, a, arch(25.2, 1.3) - 0.1), (s * 25.2, b, arch(25.2, 1.3) - 0.1), 0.35, 11)
    with at(-15.2, 13.6, 10.4, 0.5, rx=DEG(-5), ry=DEG(9)): cift_kanat()
    with into('yil27'): tabela('2027', 2.15, 0, 28.3, 8.15)
    with into('yil27'):
        for x in (-3.2, 3.2): tube([(x, 28.5, 10.3), (x, 28.6, arch(x, 1.25))], 0.02, IRON, 4)


# Uçağın boyuna göre yürüyen yakın kümeler: (açı°, uçağın yarıçapından uzaklık). Yer pişirme için R=11 m'de.
KUMELER = [(141, 3.3), (39, 3.1), (9, 2.7), (171, 2.9), (112, 3.1), (66, 3.2)]
R_NOM = 11.0


def kume(i):
    if i == 0:
        agac(6.4, 2.25, 14, 60, 165, 0.145)
        hediyeler(9, 2.0, 0.45, 1.0, a0=-math.pi * 1.1, a1=math.pi * 0.1)
        hediyeler(5, 1.3, 0.35, 0.7, a0=-math.pi, a1=0)
    elif i == 1:
        jet_motor(0.2, 0.3, 0.42)
        takimdolap(RED, 2.2, 1.6, 0, -0.35)
        hediye(0.62, 0.56, 0.5, CREAM, RED, 2.2, 1.62, 1.39, 0.2, 2)
        hediye(0.75, 0.65, 0.6, GREEN, GOLD, -1.7, -0.9, 0, 0.4, 1)
        hediye(0.55, 0.5, 0.42, RED, CREAM, -2.5, -0.5, 0, -0.3, 0)
        fiyonk(0.5, RED, 0.2, 0.3, 1.60, 0.42)
    elif i == 2:
        kardanadam(0.3, 0.8, -0.35)
        hediyeler(6, 1.25, 0.4, 0.8, 0.2, 0.4, -math.pi * 0.95, math.pi * 0.12)
        baston(2.1, 0.085, -1.1, 1.6, 0, 2.7)
        baston(2.1, 0.085, 1.7, 1.5, 0, 0.3)
    elif i == 3:
        platform(2.0, -0.4, 0.6, 0.55)
        takimdolap(BLUE, 1.4, 1.2, 0, 0.3)
        sandik(0.95, 0.8, 0.7, 1.35, -0.55, 0, 0.35, damga=RED_D)
        hediye(0.6, 0.55, 0.5, RED, GOLD, 1.35, -0.55, 0.71, 0.1, 1)
        baston(1.9, 0.08, -1.6, -0.9, 0, 2.9)
    elif i == 4:
        pervane(1.5, 0.2, 0.5, -0.25)
        sandik(1.25, 1.0, 0.95, -1.75, 0.5, 0, 0.2, damga=BLUE_D)
        sandik(0.95, 0.85, 0.75, -1.7, 0.55, 0.95, -0.25, WOOD_L)
        hediye(0.7, 0.62, 0.66, hx('#5b87a8'), WHITE, 1.65, 0.1, 0, -0.3, 1)
        hediye(0.5, 0.48, 0.42, GOLD, RED, 1.7, 0.1, 0.67, 0.2, 0)
        for k in range(3): lastik(0.48, 0.26, 2.55, 0.95, k * 0.265, GREY)
        celenk(0.5, 2.55, 0.42, 0.55)
    else:
        geyik(1.15, -0.7, -0.1, 0.42)
        geyik(0.9, 0.75, 0.7, 0.1, IRON)
        with at(2.0, 1.2, 0): agac(3.3, 1.2, 9, 24, 64, 0.085)
        hediyeler(4, 0.9, 0.35, 0.65, 1.9, 0.9, -math.pi, 0.1)


def yakin():
    global KUME
    for i, (a, m) in enumerate(KUMELER):
        buck(f'yakin{i}')
        KUME = i
        r = R_NOM + m
        with at(math.cos(DEG(a)) * r, math.sin(DEG(a)) * r, 0): kume(i)
    KUME = -1
