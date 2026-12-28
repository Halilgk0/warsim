# Sergi hangarının donanımı ve eşyası: köprü vinç, ön duvardaki galeri, duvar diplerindeki atölye, uçağın çevresindeki takımlar.
# vitrin.py içinden okunur; tek tek parçalar hangar_esya.py'den (yılbaşı süsleri çıkarılmış hâliyle).

raf_tam = raf


def hediye(w, d, h, col, kur, x=0, y=0, z=0, rz=0, desen=0, fiy=True): koli(w, d, h * 0.8, x, y, z, rz)     # raflarda paket yerine koli


# Duvar dibindeki motorlar uzakta durur: kanatçıkları seyrek
_kod = open(os.path.join(KOK, 'hangar_esya.py'), encoding='utf-8').read()
_ykod = _kod[_kod.index('def yildiz_motor('):_kod.index('def motor_sehpa(')]
yildiz_tam = yildiz_motor
exec(compile(_ykod.replace('range(7)', 'range(3)').replace('q * 0.046', 'q * 0.108').replace('0.288 +', '0.318 +').replace('0.291 +', '0.324 +').replace('0.71)], 10,', '0.71)], 8,').replace('yildiz_motor', 'yildiz_uzak'), 'yildiz_uzak', 'exec'), globals())


class uzak_motor:
    def __enter__(s):
        global yildiz_motor
        yildiz_motor = yildiz_uzak

    def __exit__(s, *a):
        global yildiz_motor
        yildiz_motor = yildiz_tam


# Raflardaki sandık: iç tahtaları yok
sandik_tam = sandik


def sandik_kaba(w, d, h, x=0, y=0, z=0, rz=0, col=None, capraz=True, damga=None):
    c = jit(col or WOOD, 0.08)
    b = 0.08
    with at(x, y, z, rz):
        box(w - 0.04, d - 0.04, h - 0.02, mul(c, 0.85), 0, 0, 0, skip='b')
        for zz in (0, h - b): box(w, d, b, c, 0, 0, zz, skip='b')
        for s in (-1, 1): box(b, d + 0.01, h, mul(c, 1.05), s * (w / 2 - b / 2), 0, 0, skip='bt')


def raf(*a, **k):
    global sandik
    sandik = sandik_kaba
    raf_tam(*a, **k)
    sandik = sandik_tam


# Çekici: geyik boynuzu ve çelenk olmadan
_kod = _kod[_kod.index('def cekici('):_kod.index('def tupler(')]
exec(compile(_kod[:_kod.index('        # geyik boynuzu')], 'cekici', 'exec'), globals())


def kiris(a, b, en, boy, col, kal=0.03):
    """I kesitli çelik kiriş (a → b, üst başlık +z)."""
    a, b = Vector(a), Vector(b)
    u = Vector((0, 0, 1))
    for dz in (-1, 1): beam(a + u * (dz * boy / 2), b + u * (dz * boy / 2), en, kal * 1.5, col, caps=True)
    beam(a, b, kal, boy, mul(col, 0.94), caps=True)


def korkuluk(pts, h=1.08, col=CRANE, adim=1.6, etek=True):
    """Boru korkuluk: dikmeler, iki yatay boru, ayak tahtası."""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, round((b - a).length / adim))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            cyl(0.024, h, col, p.x, p.y, p.z, 6, caps=False)
        for q in (0.55, 1.0): tube([a + Vector((0, 0, h * q)), b + Vector((0, 0, h * q))], 0.024, col, 6)
        if etek: beam(a + Vector((0, 0, 0.07)), b + Vector((0, 0, 0.07)), 0.012, 0.14, col)


def vinc_kopru():
    """5 tonluk köprü vinç: kemerlere asılı iki ray, çift kutu kiriş, araba, kanca."""
    XR, Z, Y = 16.6, 12.55, 17.2
    buck('ince')
    with malz(M_CELIK):
        for s in (-1, 1):
            for a, b in zip(RIBS, RIBS[1:]): kiris((s * XR, a, Z), (s * XR, b, Z), 0.26, 0.50, FRAME)
            for y in RIBS:
                zt = tepe(XR) - DEP * 1.02
                for dx in (-0.10, 0.10): tube([(s * XR + dx, y, Z + 0.25), (s * XR + dx * 0.6, y, zt)], 0.022, GALV, 6)
                beam((s * XR - 0.22, y, Z + 0.32), (s * XR + 0.22, y, Z + 0.32), 0.20, 0.07, FRAME, caps=True)
        zg = Z - 0.62
        for dy in (-0.62, 0.62):
            m = 8
            for k in range(m):
                a, b = -XR - 0.7 + (2 * XR + 1.4) * k / m, -XR - 0.7 + (2 * XR + 1.4) * (k + 1) / m
                beam((a, Y + dy, zg), (b, Y + dy, zg), 0.34, 0.72, CRANE, caps=k in (0, m - 1))
            beam((-XR - 0.7, Y + dy, zg + 0.385), (XR + 0.7, Y + dy, zg + 0.385), 0.07, 0.05, GALV)
        for s in (-1, 1):
            box(0.42, 2.5, 0.34, mul(CRANE, 0.92), s * XR, Y, zg + 0.40)
            for dy in (-0.95, 0.95): cyl(0.15, 0.08, GALV, s * XR + 0.12, Y + dy, Z - 0.16, 12, ry=DEG(90))
            hazard(s * (XR - 1.6) - 0.8, s * (XR - 1.6) + 0.8, Y - 0.62 - 0.172, zg - 0.36, zg + 0.36, 0.006, 0.42)
        for x in (-8.0, 8.0): yazi('5000 kg', 0.62, G(hx('#2f3434'), 0.3), x, Y - 0.62 - 0.176, zg - 0.22)
        # araba
        X = -5.2
        with at(X, Y, zg + 0.42):
            box(1.5, 1.7, 0.16, FRAME, 0, 0, 0)
            cyl(0.26, 1.0, G(RED, 0.4), -0.5, -0.1, 0.42, 16, ry=DEG(90))
            box(0.5, 0.42, 0.42, G(SAGE_D, 0.36), 0.55, 0.40, 0.16)
            for k in range(6): box(0.02, 0.46, 0.46, mul(SAGE_D, 1.2), 0.36 + k * 0.075, 0.40, 0.14)
        for dx in (-0.24, -0.08, 0.08, 0.24): tube([(X + dx, Y, zg + 0.6), (X + dx * 0.7, Y, 9.05)], 0.011, GALV, 4)
        with at(X, Y, 8.6):
            box(0.42, 0.24, 0.50, CRANE)
            hazard(-0.21, 0.21, -0.12, 0.06, 0.26, 0.006, 0.12)
            with malz(M_METAL): tube([(0, 0, 0.0), (0, 0, -0.16), (0.10, 0, -0.26), (0.10, 0, -0.42), (0.0, 0, -0.50), (-0.12, 0, -0.42), (-0.12, 0, -0.32)], [0.045, 0.045, 0.05, 0.05, 0.055, 0.045, 0.02], GALV, 7)
        # kumanda kablosu: kirişin ucunda, uçağın önünden geçmesin
        tube([(-XR + 1.2, Y - 0.62, zg - 0.36), (-XR + 1.22, Y - 0.62, 1.5)], 0.014, G(IRON, 0.3), 5)
        box(0.10, 0.09, 0.34, CRANE, -XR + 1.22, Y - 0.62, 1.2)


def galeri():
    """Ön duvar: çelik galeri, merdiven, altında depo; üstünde oyunun kanat amblemi ve uçak planları."""
    Y0, D, Z = -L, 3.6, 4.45
    XG = 25.6
    buck('govde')
    with dens(1.0):
        with malz(M_CELIK): box(2 * XG, D, 0.10, G(hx('#8a9390'), 0.36), 0, Y0 + D / 2 + 0.03, Z)
    buck('ince')
    with malz(M_CELIK):
        for x in [-XG + 2 * XG * k / 8 for k in range(9)]:
            kiris((x, Y0 + 0.1, Z - 0.16), (x, Y0 + D, Z - 0.16), 0.16, 0.26, FRAME, 0.02)
            box(0.20, 0.20, Z - 0.3, FRAME, x, Y0 + D - 0.15, 0, skip='b')
            box(0.42, 0.42, 0.04, FRAME, x, Y0 + D - 0.15, 0)
            for e in (-1, 1): beam((x, Y0 + D - 0.15, Z - 1.1), (x + e * 0.95, Y0 + D - 0.15, Z - 0.32), 0.08, 0.08, FRAME, (0, 1, 0)) if abs(x + e * 0.95) < XG else None
        kiris((-XG, Y0 + D - 0.05, Z - 0.14), (XG, Y0 + D - 0.05, Z - 0.14), 0.18, 0.36, FRAME, 0.02)
        korkuluk([(-XG, Y0 + 0.1, Z + 0.1), (-XG, Y0 + D, Z + 0.1), (XG - 1.4, Y0 + D, Z + 0.1)], adim=1.9)
        korkuluk([(XG, Y0 + 0.1, Z + 0.1), (XG, Y0 + D, Z + 0.1)])
        # merdiven: sağ uçtan öne
        run, n = 5.6, 17
        for e in (0, 1):
            x = XG - 1.25 + e * 1.1
            beam((x, Y0 + D, Z), (x, Y0 + D + run, 0.05), 0.05, 0.28, FRAME, (1, 0, 0))
            for h in (0.55, 1.05): tube([(x, Y0 + D, Z + 0.1 + h), (x, Y0 + D + run, h + 0.05)], 0.024, CRANE, 6)
            for k in range(5): cyl(0.024, 1.05, CRANE, x, Y0 + D + run * k / 4, (Z + 0.1) * (1 - k / 4), 6, caps=False)
        for k in range(n): box(1.05, 0.27, 0.04, G(GREY, 0.4), XG - 0.7, Y0 + D + run * (k + 0.5) / n, Z * (1 - (k + 0.5) / n))
    # duvarda amblem ve planlar
    with at(0, Y0, 7.55, math.pi):
        with malz(M_CELIK):
            lathe([(0, 0.07), (1.75, 0.07), (1.75, 0.0)], 56, [SAGE, SAGE_D], rx=DEG(90))
            lathe([(1.80, 0.02), (1.80, 0.10), (1.93, 0.10), (1.93, 0.02)], 56, BRS, rx=DEG(90))
            k = 1.75 / 15
            # logonun kanadı: M6 17 l20-6 -3 4 3 4z (32'lik kutu, merkez 16,16)
            p = [((px - 16) * k, -(py - 16) * k) for px, py in [(6, 17), (26, 11), (23, 15), (26, 19)]]
            with at(0, -0.075, 0, rx=DEG(90)): slab([(a, b) for a, b in reversed(p)], 0.03, WH)
    for sx in (-1, 1):
        for i, x in enumerate((6.2, 11.4, 16.6)):
            poster(sx * x, Y0 + 0.03, 5.85, math.pi, 3.2, 2.5, [hx('#46677c'), hx('#c9d3cd'), hx('#7d9a72')][(i + (sx > 0)) % 3], [hx('#e8eef0'), hx('#46677c'), hx('#f0ead8')][(i + (sx > 0)) % 3], (i + (sx > 0)) % 2)
    # altta depo: raflar, dolaplar, tezgâh
    raf(3, 2.7, 1.0, (0.12, 1.35, 2.6), 3.7, -19.4, Y0 + 1.0, math.pi)
    raf(3, 2.7, 1.0, (0.12, 1.35, 2.6), 3.7, 9.6, Y0 + 1.0, math.pi)
    dolap(12, -9.6, Y0 + 0.75, 0, math.pi, hx('#6f8f86'))
    with at(0.6, Y0 + 0.95, 0, math.pi): tezgah(4.6)
    for k in range(4): varil([SAGE_D, SAGE_D, hx('#c9a35a'), SAGE_D][k], -13.6 + (k % 2) * 0.66 - (k // 2) * 0.1, Y0 + 0.9 + (k // 2) * 0.64, 0)


def ortu(w, d, h, x=0, y=0, rz=0, col=None):
    """Branda örtülü yük: kenarları yere inen, kıvrımlı kumaş."""
    n, m = 22, 18
    vs, fs = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = (i / n - 0.5) * (w + 0.9), (j / m - 0.5) * (d + 0.9)
            dx, dy = max(0.0, abs(u) - w / 2), max(0.0, abs(v) - d / 2)
            e = min(1.0, math.hypot(dx, dy) / 0.42)
            k = math.sin(u * 7.3 + v * 1.7) * 0.5 + math.sin(v * 8.1 - u * 2.1) * 0.5
            z = h * (1 - e ** 1.6) - 0.05 * math.sin(math.pi * (i / n)) * (1 - e) * (1 + 0.6 * k) + 0.02 * k
            s = 1 - 0.30 * e + 0.05 * e * k
            vs.append((max(-w / 2 - 0.03, min(w / 2 + 0.03, u)) * (1 + 0.02 * k * e) + (0.10 * e + 0.05 * k * e) * (1 if u > 0 else -1) * (dx > 0),
                       max(-d / 2 - 0.03, min(d / 2 + 0.03, v)) * (1 + 0.02 * k * e) + (0.10 * e + 0.05 * k * e) * (1 if v > 0 else -1) * (dy > 0), max(0.015, z)))
    for j in range(m):
        for i in range(n): fs.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    with at(x, y, 0, rz):
        with soft():
            with malz(M_SIVA): add(vs, fs, col or G(hx('#8a8f6c'), 0.10), [(p[0], p[1]) for p in vs])
        # iki kuşak
        with malz(M_SIVA):
            for q in (-w * 0.22, w * 0.24): tube([(q, -d / 2 - 0.10, 0.1), (q, -d / 2 - 0.05, h * 0.92), (q, -d / 4, h + 0.02), (q, d / 4, h + 0.02), (q, d / 2 + 0.05, h * 0.92), (q, d / 2 + 0.10, 0.1)], 0.02, G(hx('#c8b48a'), 0.1), 4)


def hortum(x, y, z, rz):
    """Duvarda kırmızı yangın hortumu makarası."""
    with at(x, y, z, rz):
        lathe([(0, 0.24), (0.40, 0.24), (0.42, 0.21), (0.20, 0.20), (0.20, 0.04), (0.42, 0.03), (0.40, 0.0)], 20, G(RED, 0.45), rx=DEG(90))
        for k in range(3): tube([((0.23 + 0.05 * k) * math.cos(TAU * q / 16), -0.12, (0.23 + 0.05 * k) * math.sin(TAU * q / 16)) for q in range(16)], 0.028, G(hx('#c9b189'), 0.1), 5, True)
        box(0.9, 0.03, 0.9, G(WHITE, 0.3), 0, 0.02, -0.45)


def atolye():
    """Duvar dipleri: her gözde başka bir iş (yerel −y salona bakar)."""
    yan = lambda s, b, d=2.35, dy=0.0, rz=0.0: at(s * (W - d), RIBS[b] + BAY / 2 + dy, 0, -s * math.pi / 2 + rz)
    buck('ince')
    # sol duvar (açılışta görünen taraf)
    with yan(-1, 9, 1.9): dolap(11, 0, 0, 0, 0, hx('#6f8f86'))
    with yan(-1, 8, 2.1): tezgah(5.0)
    with yan(-1, 8, 4.3, 1.9, 0.2): takimdolap(RED)
    with uzak_motor():
        with yan(-1, 7, 5.0): vinc(0, 0)
        with yan(-1, 2, 3.4): motor_sehpa(1.0, -0.8, 0, 0.3)
        with yan(1, 6, 3.4): motor_sehpa(1.0, 0.9, 0, -0.4)
        with yan(1, 6, 3.4): motor_sehpa(1.0, -1.4, 0.1, 0.2)
    with yan(-1, 7, 2.2, 1.6): takimdolap(BLUE)
    with yan(-1, 7, 2.2, -1.8): tupler()
    with yan(-1, 6, 2.1): tezgah(5.0)
    with yan(-1, 5, 3.0):
        jet_motor(0.1, 0, 0.06)
        takimdolap(RED, -2.4, 1.0, 0, 0.1)
    with yan(-1, 4, 2.3):
        for a in range(4):
            for c in range(2): varil([SAGE_D, SAGE_D, BLUE_D, hx('#c9a35a')][(a + c) % 4], -1.6 + a * 0.66, c * 0.64, 0)
        for a in range(3): varil([SAGE_D, BLUE_D, SAGE_D][a], -1.27 + a * 0.66, 0.32, 0.885)
        for k in range(4): lastik(0.62, 0.34, 1.9, 0.2, k * 0.342, GREY)
    with yan(-1, 3, 3.0): ortu(3.4, 1.9, 1.5)
    with yan(-1, 2, 2.6): pervane(1.55, 1.7, 0, 0.3)
    with yan(-1, 1, 3.2, 0, 0.0): platform(2.3, 0, 0, math.pi / 2, sus=False)
    # sağ duvar
    with yan(1, 9, 4.6, -0.4, 0.5): cekici()
    with yan(1, 8, 2.3):
        sandik(1.7, 1.2, 1.1, -1.4, 0, 0, 0.05)
        sandik(1.4, 1.1, 0.95, 0.4, 0.1, 0, -0.06, WOOD_L)
        sandik(1.2, 1.0, 0.85, -0.6, 0.05, 1.1, 0.1, WOOD_L)
        sandik(1.0, 0.9, 0.7, 1.8, 0.1, 0, 0.1)
    with yan(1, 7, 2.1): tezgah(5.0)
    with yan(1, 5, 2.1): tezgah(5.0)
    with yan(1, 5, 4.4, -2.0, -0.2): takimdolap(BLUE)
    with yan(1, 4, 3.0): ortu(2.6, 1.7, 1.25, col=G(hx('#7a8790'), 0.10))
    with yan(1, 3, 2.3):
        for k in range(3):
            for q in range(5 - k): lastik(0.58, 0.32, -1.4 + k * 1.28, 0.1, q * 0.322, GREY)
    with yan(1, 2, 3.0): jet_motor(0, 0, -0.05)
    with yan(1, 1, 1.9): dolap(11, 0, 0, 0, 0, hx('#8a7a5c'))
    # kapının iki yanı: raflar
    raf(3, 2.7, 1.05, (0.12, 1.6, 3.0), 4.2, -27.9, L - 1.15, 0)
    raf(3, 2.7, 1.05, (0.12, 1.6, 3.0), 4.2, 27.9, L - 1.15, 0)
    with malz(M_CELIK):
        saat(-26.2, L - 0.05, 7.55, 0)
        for s in (-1, 1): hortum(s * 23.7, L - 0.30, 1.75, 0)
        with at(30.6, L - 0.16, 0):
            box(0.9, 0.24, 1.5, G(hx('#8f9b98'), 0.36), 0, 0, 5.3)
            for k in range(3): box(0.16, 0.27, 0.10, [G(RED, 0.4), G(GREEN, 0.4), G(YEL, 0.4)][k], -0.26 + k * 0.26, 0, 6.35)
    for y in (RIBS[8] + 0.5, RIBS[4] + 0.5): yangin(-(W - DEP - 0.35), y - 0.5, 1.15, math.pi / 2)
    for y in (RIBS[7], RIBS[2]): yangin(W - DEP - 0.35, y, 1.15, -math.pi / 2)
    # yerdeki kapaklar: basınçlı hava ve elektrik kutuları, boyuna ızgaralı oluk
    with malz(M_METAL):
        for x in (-20.25, 20.25):
            for k in range(20): box(0.36, 3.2, 0.012, G(hx('#6e7675'), 0.6), x, -32 + 3.2 * (k + 0.5), 0, skip='b')
        for x in (-13.5, 13.5):
            for y in (-13.5, 0.0, 13.5):
                box(0.62, 0.62, 0.014, G(hx('#7e8684'), 0.6), x + 0.62, y + 0.62, 0, skip='b')
                box(0.50, 0.50, 0.006, G(hx('#99a19f'), 0.6), x + 0.62, y + 0.62, 0.014, skip='b')
    BUCKS.pop('ofis', None)


# Uçağın çevresindeki eşya: açı (Blender, derece; 90 arka), dairenin kenarından uzaklık (m)
KUMELER = [(141, 5.4), (52, 4.0), (173, 3.4), (9, 3.6), (97, 6.0)]
R_NOM = 8.7


def kume(i):
    if i == 0:
        platform(2.0, 0.0, 0.3, 0.55, sus=False)
        takimdolap(RED, 2.3, 0.9, 0, -0.3)
    elif i == 1:
        jet_motor(0.0, 0.2, -0.35)
        sandik(1.0, 0.85, 0.72, 2.9, 0.9, 0, 0.25)
    elif i == 2:
        motor_sehpa(1.0, 0.0, 0.0, 1.1)
        takimdolap(BLUE, 0.3, 2.3, 0, 1.45)
    elif i == 3:
        pervane(1.5, 0.0, 0.0, -1.25)
        for k in range(3): lastik(0.48, 0.26, 0.4, 2.0, k * 0.265, GREY)
    else:
        varil(SAGE_D, -1.5, 0, 0)
        varil(SAGE_D, -0.85, 0.12, 0)
        varil(hx('#c9a35a'), -1.2, 0.62, 0)
        sandik(1.3, 1.0, 0.95, 0.9, 0.2, 0, 0.12)
        sandik(0.95, 0.8, 0.68, 0.85, 0.22, 0.95, -0.2, WOOD_L)


def yakin_kur():
    for i, (a, m) in enumerate(KUMELER):
        buck(f'yakin{i}')
        r = R_NOM + m
        with at(math.cos(DEG(a)) * r, math.sin(DEG(a)) * r, 0): kume(i)
