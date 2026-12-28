# Sergi hangarının yüzey dokuları: hepsi burada hesaplanır (hazır doku yok), kenarları birbirini tutar.
#   blender --background --factory-startup --python vitrin_yuzey.py -- <çıktı> [--boy 1024] [--iz 2048]      (sonra node vitrin_doku.mjs <çıktı>)
#
# yuzey.raw   KAT adet S×S kat alt alta (RGB): r = rengin çarpanı (0,5 = 1), g ve b = kabartmanın eğimi (u ve v yönünde, 0,5 = düz)
# iz.raw      bütün zeminin izleri, tek parça: r = lekelerin çarpanı (0,5 = 1), g = teker izi, b = cila
# Katların sırası ve boyları vitrin.py'deki M_* sabitleri ve showroomShaders.ts `TILE` ile aynı olmalı.
import math, os, sys, time
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(argv[0])
os.makedirs(OUT, exist_ok=True)


def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d


S, IZ = opt('--boy', 1024), opt('--iz', 2048)
T0 = time.time()
TAU = 2 * math.pi


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gurultu(seed, beta, ax=1.0, ay=1.0, lo=0.0, hi=1e9, n=None):
    """Kenarları tutan gürültü: ortalaması 0, sapması 1. beta: yumuşaklık; ax, ay: o yönde uzama; lo, hi: tekrar sayısının sınırı."""
    n = n or S
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((n, n)))
    fy = np.fft.fftfreq(n)[:, None] * n * ay
    fx = np.fft.rfftfreq(n)[None, :] * n * ax
    d = np.hypot(fx, fy)
    d[0, 0] = 1
    k = d ** (-beta / 2)
    k[(d < lo) | (d > hi)] = 0
    k[0, 0] = 0
    a = np.fft.irfft2(f * k, s=(n, n))
    return (a - a.mean()) / (a.std() + 1e-9)


def oku(a, y, x):
    """Kesirli yerden okuma (kenarda döner)."""
    n = a.shape[0]
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - y0, x - x0
    y0 %= n
    x0 %= n
    y1, x1 = (y0 + 1) % n, (x0 + 1) % n
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy


def bulanik(a, s):
    n, m = a.shape
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None, :]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), s=a.shape)


Y, X = np.mgrid[0:S, 0:S].astype(np.float64)
U, V = (X + 0.5) / S, (Y + 0.5) / S          # u sağa, v yukarı (satır 0: v = 0)
KATLAR = []


def kat(ad, lum, h, boy_u, boy_v, k=1.0):
    """lum: çarpan (1 = olduğu gibi), h: kabartma (metre), boy: katın gerçekteki boyu (m)."""
    gu = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * boy_u / S) * k
    gv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * boy_v / S) * k
    lum = lum / lum.mean()
    a = np.stack([lum * 0.5, 0.5 - gu * 0.5, 0.5 - gv * 0.5], -1)
    KATLAR.append((ad, a))
    print('%5.1f sn %-8s renk %.2f–%.2f eğim %.3f' % (time.time() - T0, ad, np.percentile(lum, 0.5), np.percentile(lum, 99.5), np.hypot(gu, gv).std()), flush=True)


def hucre(seed, n):
    """Hücre başına sabit rastgele sayı (n×m)."""
    return np.random.default_rng(seed).random(n)


# ------------------------------------------------------------------ 0 sıva (3 × 3 m): mala izleri, ince çukurlar
def siva():
    ince, orta, iri = gurultu(1, 1.0, lo=60), gurultu(2, 2.0, 1.0, 2.6, lo=6), gurultu(3, 3.0, hi=8)
    cukur = smooth(2.1, 3.0, gurultu(4, 0.8, lo=40, hi=220))
    kat('siva', 1 + 0.022 * ince + 0.035 * orta + 0.045 * iri - 0.20 * cukur, 0.00045 * ince + 0.0016 * orta - 0.0016 * cukur, 3.0, 3.0)


# ------------------------------------------------------------------ 1 boyalı tuğla (2,25 × 2,25 m): 10 tuğla, 30 sıra
def tugla():
    nu, nv = 10, 30
    dal = gurultu(11, 2.2, lo=8)
    sira = np.floor(V * nv).astype(int)
    uu = U * nu + 0.5 * (sira % 2)
    sut = np.floor(uu).astype(int) % nu
    r = hucre(12, (nv, nu, 5))[sira, sut]
    # tuğlanın kenarına uzaklık (m), hafif dalgalı
    du = (0.5 - np.abs(uu % 1 - 0.5)) * 0.225 - 0.0050
    dv = (0.5 - np.abs((V * nv) % 1 - 0.5)) * 0.075 - 0.0050
    d = np.minimum(du, dv) + 0.0011 * dal + 0.0008 * gurultu(13, 1.2, lo=40)
    yuz = smooth(-0.0015, 0.0045, d)
    ince, iri = gurultu(14, 1.1, lo=50), gurultu(15, 3.0, hi=7)
    kir = smooth(1.5, 2.6, gurultu(16, 1.6, lo=14, hi=160)) * yuz
    egim = ((uu % 1) - 0.5) * (r[..., 1] - 0.5) * 0.004 + (((V * nv) % 1) - 0.5) * (r[..., 2] - 0.5) * 0.003
    h = yuz * (0.0052 + 0.0022 * (r[..., 0] - 0.5) + egim) + 0.0005 * ince + 0.0006 * dal - 0.0015 * kir
    lum = (0.80 + 0.20 * yuz) * (1 + 0.13 * (r[..., 3] - 0.5) * yuz + 0.03 * ince + 0.04 * iri) - 0.16 * kir
    kat('tugla', lum, h, 2.25, 2.25)


def damar(seed, uzun, siklik):
    """Ahşabın damarı: u boyunca uzun lifler."""
    a = gurultu(seed, 1.3, uzun, 1.0, lo=siklik)
    b = gurultu(seed + 1, 0.9, uzun * 2.2, 1.0, lo=siklik * 3)
    return 0.65 * a + 0.55 * b


# ------------------------------------------------------------------ 2 tutkal kemer (u 3 m, v 1 m): 45 mm'lik katmanlar, kenetli ekler
def kemer():
    nv = 22
    s = np.floor(V * nv).astype(int)
    r = hucre(21, (nv, 6))[s]
    d1, d2 = damar(22, 22, 30), damar(25, 30, 60)
    kay = oku(d1, Y + r[..., 0] * 700, X + r[..., 1] * 900) * 0.6 + oku(d2, Y + r[..., 2] * 700, X + r[..., 3] * 900) * 0.5
    iri = oku(gurultu(28, 2.6, 9, 1.0, hi=60), Y * 0.7 + r[..., 4] * 500, X + r[..., 1] * 500)
    d = (0.5 - np.abs((V * nv) % 1 - 0.5)) / nv
    ek = 1 - smooth(0.0002, 0.0013, d)
    # kenetli ek: katmanı enine kesen ince testere dişi
    yer = r[..., 5]
    dis = np.abs(((V * nv) % 1 * 5) % 1 - 0.5) * 0.030
    du = np.abs((U - yer + 0.5) % 1 - 0.5) * 3.0 - dis
    kenet = (1 - smooth(0.0015, 0.0045, np.abs(du))) * (d > 0.002)
    lum = (1 + 0.24 * (r[..., 4] - 0.5)) * (1 + 0.105 * kay + 0.07 * iri) * (1 - 0.40 * ek) * (1 - 0.30 * kenet)
    kat('kemer', lum, 0.00022 * kay - 0.0010 * ek - 0.0004 * kenet, 3.0, 1.0, 0.6)


# ------------------------------------------------------------------ 3 boyalı tahta kaplama (u 4 m, v 1,12 m): 8 lambalı tahta, çivi, boya kalkığı
def tahta():
    nv, gen = 8, 0.14
    s = np.floor(V * nv).astype(int)
    r = hucre(31, (nv, 6))[s]
    dm = damar(32, 26, 24)
    kay = oku(dm, Y + r[..., 0] * 700, X + r[..., 1] * 900)
    dv = (0.5 - np.abs((V * nv) % 1 - 0.5)) * gen
    oluk = 1 - smooth(0.0015, 0.0075, dv)
    du = np.abs((U - r[..., 2] + 0.5) % 1 - 0.5) * 4.0
    ek = 1 - smooth(0.0010, 0.0050, du)
    civi = np.zeros_like(U)
    for k in range(4):
        for q in (0.22, 0.78):
            m = np.hypot(((U - (k + 0.5) / 4 + 0.5) % 1 - 0.5) * 4.0, ((V * nv) % 1 - q) * gen)
            civi = np.maximum(civi, 1 - smooth(0.0035, 0.0080, m))
    kalk = smooth(1.55, 1.95, 0.55 * gurultu(35, 1.8, 5, 1.0, lo=10, hi=400) + 0.65 * gurultu(36, 2.6, hi=12) + 0.9 * oluk + 0.4 * ek)
    ince, iri = gurultu(37, 1.2, lo=60), gurultu(38, 2.8, 3, 1.0, hi=20)
    lum = (1 + 0.10 * (r[..., 3] - 0.5)) * (1 + 0.030 * kay + 0.012 * ince + 0.035 * iri) * (1 - 0.42 * oluk) * (1 - 0.38 * ek) * (1 - 0.45 * civi) * (1 - 0.34 * kalk)
    h = -0.0055 * oluk - 0.0028 * ek - 0.0012 * civi + 0.00035 * kay - 0.0006 * kalk + 0.0022 * ((V * nv) % 1 - 0.5) * (r[..., 4] - 0.5)
    kat('tahta', lum, h, 4.0, 1.12, 0.8)


def cizik(seed, n, boy, aci=None):
    """Rastgele ince çizikler (kenarda döner)."""
    r = np.random.default_rng(seed)
    a = np.zeros((S, S))
    for _ in range(n):
        x, y = r.random(2) * S
        t = r.random() * TAU if aci is None else aci + r.normal() * 0.35
        L = int(S * boy * r.uniform(0.3, 1.6))
        k = np.arange(0, L, 0.5)
        e = r.normal() * 0.0010
        px = (x + np.cos(t + e * k) * k).astype(int) % S
        py = (y + np.sin(t + e * k) * k).astype(int) % S
        a[py, px] = np.maximum(a[py, px], r.uniform(0.3, 1.0) * np.sin(np.clip(k / L, 0, 1) * math.pi) ** 0.4)
    return a


# ------------------------------------------------------------------ 4 boyalı çelik (2 × 2 m): fırça izi, kalkık boya, çizik, akıntı
def celik():
    ince, orta, iri = gurultu(41, 1.0, lo=70), gurultu(42, 1.6, 1.0, 5.0, lo=16), gurultu(43, 3.0, hi=8)
    kalk = smooth(2.15, 2.45, 0.75 * gurultu(44, 1.7, lo=8, hi=260) + 0.7 * gurultu(45, 3.0, hi=6))
    kenar = np.clip(bulanik(kalk, 1.3) * 1.6 - kalk, 0, 1)
    ciz = bulanik(cizik(46, 90, 0.07), 0.6) * 1.8
    aki = np.clip(gurultu(47, 2.2, 1.0, 0.06, lo=10), 0, 3)
    lum = 1 + 0.018 * ince + 0.030 * orta + 0.045 * iri - 0.55 * kalk + 0.10 * kenar + 0.16 * ciz - 0.035 * aki
    kat('celik', lum, 0.00010 * ince + 0.00030 * orta - 0.0008 * kalk - 0.0002 * ciz, 2.0, 2.0)


# ------------------------------------------------------------------ 5 çıplak metal (1,2 × 1,2 m): u boyunca taşlama izi, matlaşma
def metal():
    iz, ince, iri = gurultu(51, 0.7, 40, 1.0, lo=30), gurultu(52, 1.0, lo=50), gurultu(53, 2.6, hi=14)
    leke = smooth(1.2, 2.3, gurultu(54, 2.0, lo=5, hi=120))
    ciz = bulanik(cizik(55, 60, 0.10), 0.6) * 1.8
    kat('metal', 1 + 0.07 * iz + 0.03 * ince + 0.09 * iri - 0.30 * leke + 0.18 * ciz, 0.00005 * iz + 0.00006 * ince - 0.00016 * leke, 1.2, 1.2)


# ------------------------------------------------------------------ 6 beton (3,6 × 3,6 m): ince agrega, kabarcık, helikopter perdahı, kılcal çatlak
def beton():
    ince, orta, iri = gurultu(61, 0.6, lo=90), gurultu(62, 1.7, lo=10, hi=200), gurultu(63, 2.8, hi=10)
    agr = np.clip(gurultu(64, 0.2, lo=160, hi=420) - 1.0, 0, 3)
    kab = smooth(2.75, 3.4, gurultu(65, 0.5, lo=70, hi=300))
    # helikopter perdahı: büyük yayların üst üste izi
    r = np.random.default_rng(66)
    yay = np.zeros((S, S))
    for _ in range(60):
        cx, cy, R = r.random() * S, r.random() * S, S * r.uniform(0.10, 0.17)
        dx, dy = (X - cx + S / 2) % S - S / 2, (Y - cy + S / 2) % S - S / 2
        d = np.hypot(dx, dy)
        a = np.arctan2(dy, dx)
        yay += np.sin(d * r.uniform(0.28, 0.42)) * np.exp(-((d - R) / (S * 0.035)) ** 2) * smooth(0.1, 0.9, np.cos((a - r.random() * TAU) / 2))
    yay /= yay.std()
    # kılcal çatlaklar: yolu titreyen ince çizgiler
    cat = np.zeros((S, S))
    for _ in range(2):
        x, y = r.random(2) * S
        t = r.random() * TAU
        for _ in range(int(S * r.uniform(0.35, 0.9))):
            t += r.normal() * 0.13
            x += math.cos(t)
            y += math.sin(t)
            cat[int(y) % S, int(x) % S] = 1
            if r.random() < 0.0016: t += r.choice([-1, 1]) * 0.9
    cat = np.clip(bulanik(cat, 0.55) * 1.7, 0, 1)
    lum = 1 + 0.045 * ince + 0.050 * orta + 0.055 * iri + 0.050 * agr + 0.020 * yay - 0.34 * kab - 0.40 * cat
    kat('beton', lum, 0.00016 * ince + 0.00030 * orta + 0.00008 * yay - 0.0010 * kab - 0.0010 * cat, 3.6, 3.6)


# ------------------------------------------------------------------ 7 biçilmiş tahta (1,5 × 0,75 m): kıvrımlı damar, budak
def kereste():
    r = np.random.default_rng(71)
    egri = gurultu(72, 3.2, 3.5, 1.0, hi=30) * 0.055
    bud = np.zeros((S, S))
    for _ in range(5):
        cx, cy, R = r.random(), r.random(), r.uniform(0.010, 0.020)
        dx, dy = ((U - cx + 0.5) % 1 - 0.5) * 2.0, (V - cy + 0.5) % 1 - 0.5
        d = np.hypot(dx * 0.62, dy)
        egri = egri + np.sign(dy) * 0.045 * np.exp(-(d / (R * 3.4)) ** 2)
        bud = np.maximum(bud, 1 - smooth(R * 0.7, R * 1.25, d))
    hal = np.sin((V + egri) * TAU * 13 + gurultu(73, 2.4, 9, 1.0, lo=2, hi=60) * 1.3)
    lif = damar(74, 26, 40)
    lum = 1 + 0.105 * hal + 0.075 * lif + 0.055 * gurultu(76, 2.8, 3, 1.0, hi=16) - 0.42 * bud
    kat('kereste', lum, 0.00028 * hal + 0.00020 * lif - 0.0004 * bud, 1.5, 0.75, 0.6)


for f in (siva, tugla, kemer, tahta, celik, metal, beton, kereste): f()
serit = np.concatenate([a for _, a in KATLAR], 0)
(np.clip(serit, 0, 1) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(OUT, 'yuzey.raw'))


# ------------------------------------------------------------------ zeminin izleri: 66 × 67,5 m, tek parça (satır 0: salonun önü)
def izler():
    W, L, n = 33.0, 33.75, IZ
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    wx, wy = (x + 0.5) / n * 2 * W - W, (y + 0.5) / n * 2 * L - L
    r = np.random.default_rng(81)
    k = n / (2 * W)
    mot, iri, ince = gurultu(82, 2.4, lo=5, n=n), gurultu(83, 3.0, hi=9, n=n), gurultu(84, 1.2, lo=60, n=n)
    # dökme gözlerinin tonu ve parlaklığı
    gx, gy = np.floor(wx / 6.75).astype(int) + 6, np.floor(wy / 6.75).astype(int) + 6
    ton, cila = r.random((13, 13))[gy, gx] - 0.5, r.random((13, 13))[gy, gx] - 0.5

    def leke(cx, cy, R, g):
        d = np.hypot(wx - cx, wy - cy) / R
        return g * (1 - smooth(0.72, 1.04, d + 0.13 * mot + 0.05 * ince)) * (0.75 + 0.35 * smooth(0.55, 0.95, d))

    yag = np.zeros((n, n))
    for _ in range(26):          # motorların altı: ortada yoğun
        a, d = r.random() * TAU, abs(r.normal()) * 7
        yag = np.maximum(yag, leke(math.cos(a) * d, math.sin(a) * d, r.uniform(0.08, 0.42), r.uniform(0.25, 0.75)))
    for _ in range(70):          # damlalar
        a, d = r.random() * TAU, abs(r.normal()) * 9
        yag = np.maximum(yag, leke(math.cos(a) * d, math.sin(a) * d, r.uniform(0.03, 0.09), r.uniform(0.3, 0.8)))
    for _ in range(40):          # duvar dipleri
        s = r.choice([-1, 1])
        yag = np.maximum(yag, leke(s * r.uniform(26, 32), r.uniform(-32, 32), r.uniform(0.10, 0.6), r.uniform(0.2, 0.6)))
    # teker izleri: kapıdan ortaya giren uçaklar ve çekicinin dönüşleri
    iz = np.zeros((n, n))

    def yol(pts, g, w):
        """pts: (x, y) noktaları (metre); w: izin eni (m)."""
        p = np.array(pts)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        t = np.arange(0, d[-1], 0.5 / k)
        px, py = np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])
        tx, ty = np.gradient(px), np.gradient(py)
        b = np.hypot(tx, ty) + 1e-9
        guc = g * (0.55 + 0.45 * np.sin(t * r.uniform(0.15, 0.4) + r.random() * 6)) * np.clip(np.minimum(t, d[-1] - t) / 2.5, 0, 1)
        for e in np.arange(-w / 2, w / 2, 0.45 / k):
            ix = ((px - ty / b * e + W) * k).astype(int)
            iy = ((py + tx / b * e + L) * n / (2 * L)).astype(int)
            ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
            kk = 1 - 0.45 * (abs(abs(e) - w * 0.25) < w * 0.06)
            iz[iy[ok], ix[ok]] = np.maximum(iz[iy[ok], ix[ok]], guc[ok] * kk)

    for ray, w in ((1.35, 0.20), (1.1, 0.16), (2.3, 0.24), (3.1, 0.30), (1.6, 0.18)):
        o, e = r.normal() * 0.5, r.normal() * 0.6
        for s in (-1, 1): yol([(o + s * ray + e * math.sin(q * 3) * 0.4, 32 - q * r.uniform(33, 40)) for q in np.linspace(0, 1, 30)], r.uniform(0.35, 0.75), w)
        yol([(o + e * math.sin(q * 3) * 0.4, 32 - q * 26) for q in np.linspace(0, 1, 30)], r.uniform(0.2, 0.4), 0.13)
    for _ in range(9):           # çekici
        a0, R = r.random() * TAU, r.uniform(5, 13)
        cx, cy = r.uniform(-14, 14), r.uniform(-14, 18)
        q = np.linspace(a0, a0 + r.choice([-1, 1]) * r.uniform(0.6, 1.7), 60)
        for s in (-0.55, 0.55): yol(np.stack([cx + np.cos(q) * (R + s), cy + np.sin(q) * (R + s)], 1), r.uniform(0.25, 0.7), 0.17)
    iz = np.clip(bulanik(iz, 0.8) * (0.72 + 0.20 * ince + 0.22 * mot), 0, 1)
    # uzun çatlaklar: gözün bir kenarından öbürüne
    cat = np.zeros((n, n))
    for _ in range(26):
        cx, cy = (r.integers(-4, 5) + r.random()) * 6.75, (r.integers(-5, 5)) * 6.75
        t, px, py = math.pi / 2 + r.normal() * 0.3, cx, cy
        for _ in range(int(6.75 * k * 1.15)):
            t += r.normal() * 0.10 + (math.pi / 2 - t) * 0.01
            px += math.cos(t) / k
            py += math.sin(t) / k
            ix, iy = int((px + W) * k), int((py + L) * n / (2 * L))
            if 0 <= ix < n and 0 <= iy < n: cat[iy, ix] = 1
            if py > cy + 6.75: break
    cat = np.clip(bulanik(cat, 0.5) * 1.3, 0, 1)
    dip = smooth(26, 33, np.maximum(np.abs(wx), np.abs(wy) * 0.985))
    lum = 1 + 0.10 * ton + 0.040 * mot + 0.055 * iri - 0.42 * yag - 0.34 * cat - 0.10 * dip * (1 + 0.5 * mot)
    parlak = 0.5 + 0.22 * cila + 0.10 * iri + 0.08 * mot - 0.32 * dip + 0.25 * yag - 0.18 * iz
    a = np.stack([lum * 0.5, iz, parlak], -1)
    (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(OUT, 'iz.raw'))
    print('%5.1f sn izler' % (time.time() - T0), flush=True)


izler()
open(os.path.join(OUT, 'yuzey.json'), 'w').write('{"boy":%d,"kat":%d,"iz":%d}' % (S, len(KATLAR), IZ))
