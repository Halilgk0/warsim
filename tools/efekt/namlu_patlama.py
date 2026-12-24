# Namlu alevi dokusu, üçüncü sürüm (2026-12-24): üç boyutlu gaz hacminden kare kare alev ve duman → src/render/doku/namlu_alevi.webp.
# Hacim: loblu zarf (ağızda dar, öne açılan huni ve çevresinde küreler; hafif silahta küçük, girdaplı ve yırtık) + kabaran gürültü + soğuyan
# sıcaklık. Kareler üstten ışıkla ışın toplamasıyla çekilir: ateş topu içeriden soğuyup kendi gölgesi olan dumana döner.
# (Mantaflow simülasyonu da denendi: biçimi yönetilemiyor, dalgacık gürültüsü kumlu.)
#
# Doku: 2048×2048, tek kanal (oyunda RedFormat). Hücre 192×120 px, satırda 10 hücre. Her kare ardışık üç hücre: ışık (dumanın
# gölgelenmesi, /1,15, örtüyle çarpılmış), alev (sıcaklık), örtücülük. Kareler (render/effects.ts BLAST ile aynı sıra):
#   0–11   ağır, yandan A      12–23  ağır, yandan B      24–35  ağır, önden
#   36–51  hafif, yandan (4 çeşit × 4)                    52–55  hafif, önden
# Hücrede 1 birim = hücre eni; yandan karede namlu ucu soldan 0,06'da, dikey ortada; önden karede ortada.
# Kullanım (numpy ve OpenImageIO: Blender'ın kendi python'u):
#   "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" tools/efekt/namlu_patlama.py [önizleme.png]
import math, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import OpenImageIO as oiio

CW, CH = 192, 120          # hücre (piksel); 1 birim = hücre eni = alevin en uzun hâli
SS = float(os.environ.get('SS', '1'))                   # ızgara / piksel
X0 = -0.06                 # hücrenin sol kenarı (namlu ucu x = 0)

def lattice(seed, n=32):
    return np.random.default_rng(seed).random((n, n, n), np.float32)
LAT = [lattice(s) for s in (11, 23, 37, 51)]

def vnoise(L, x, y, z):
    n = L.shape[0]
    xi, yi, zi = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32), np.floor(z).astype(np.int32)
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = (f * f * (3 - 2 * f) for f in (fx, fy, fz))
    a = [i % n for i in (xi, xi + 1)]; b = [i % n for i in (yi, yi + 1)]; c = [i % n for i in (zi, zi + 1)]
    F = L.reshape(-1)
    def at(i, j, k): return F[(a[i] * n + b[j]) * n + c[k]]
    v = 0
    for i, wx in ((0, 1 - fx), (1, fx)):
        for j, wy in ((0, 1 - fy), (1, fy)):
            v = v + wx * wy * (at(i, j, 0) * (1 - fz) + at(i, j, 1) * fz)
    return v

def billow(x, y, z, f, o):
    # Kabaran topaklar: |gürültü| ters çevrilir (yuvarlak tepeler, dar yarıklar)
    s = 0; amp = 1; tot = 0
    for k in range(3):
        v = vnoise(LAT[k], x * f + o, y * f + o * 1.7, z * f - o)
        s = s + amp * (1 - np.abs(2 * v - 1)); tot += amp
        amp *= 0.5; f *= 2.03
    return s / tot

def fbm(x, y, z, f, o, oct=3):
    s = 0; amp = 1; tot = 0
    for k in range(oct):
        s = s + amp * vnoise(LAT[(k + 1) % 4], x * f - o, y * f + o, z * f + 2 * o); tot += amp
        amp *= 0.5; f *= 2.1
    return s / tot

def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def smax(a, b, k):
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
    return b * (1 - h) + a * h + k * h * (1 - h)

def grid(v):
    nx, nz = int(CW * SS), int(CH * SS)
    h = CH / CW / 2
    if v == 'yan':
        xs = X0 + (np.arange(nx) + 0.5) / nx
        ys = -h + (np.arange(nz) + 0.5) / nz * 2 * h
        zs = ys
        return np.meshgrid(xs.astype(np.float32), ys.astype(np.float32), zs.astype(np.float32), indexing='ij'), 1 / nx
    # önden: yatay y, derinlik x (namlu kameraya bakar: önce uç)
    xs = (X0 + (np.arange(nx) + 0.5) / nx)[::-1]
    ys = -0.5 + (np.arange(nx) + 0.5) / nx
    zs = -h + (np.arange(nz) + 0.5) / nz * 2 * h
    y, x, z = np.meshgrid(ys.astype(np.float32), xs.astype(np.float32), zs.astype(np.float32), indexing='ij')
    return (x, y, z), 1 / nx

# --- ağır top: zaman -> (uzunluk, yarıçap, sıcaklık, soğuma, örtü, aşınma)
HEAVY = [
    (0.26, 0.088, 1.18, 0.06, 1.0, 0.00),
    (0.44, 0.137, 1.10, 0.16, 1.0, 0.00),
    (0.57, 0.172, 1.02, 0.28, 1.0, 0.00),
    (0.66, 0.196, 0.95, 0.42, 1.0, 0.02),
    (0.72, 0.212, 0.84, 0.62, 1.0, 0.05),
    (0.76, 0.224, 0.62, 0.78, 1.0, 0.08),
    (0.79, 0.233, 0.34, 0.90, 0.95, 0.12),
    (0.815, 0.241, 0.0, 1.0, 0.85, 0.17),
    (0.835, 0.248, 0.0, 1.0, 0.70, 0.24),
    (0.850, 0.254, 0.0, 1.0, 0.55, 0.32),
    (0.862, 0.258, 0.0, 1.0, 0.40, 0.41),
    (0.870, 0.262, 0.0, 1.0, 0.26, 0.50),
]

def heavy(P, seed, i):
    x, y, z = P
    X, rb, hot, cool, op, ero = HEAVY[i]
    r = np.random.default_rng(seed)
    rad = np.sqrt(y * y + z * z)
    u = np.clip(x / X, 0, 1)
    # Zarf: ağızda dar, öne doğru açılan huni, ucunda küre
    prof = np.power(np.maximum(np.sin(np.pi * np.power(u, 1.25)), 0), 0.75)
    R = rb * prof + 0.028 * np.exp(-x / 0.10) * (1 - u ** 3)
    sd = np.where((x > -0.01) & (x < X), R - rad, -0.1)
    n = 9
    for k in range(n):
        a = 2 * math.pi * (k + r.random() * 0.7) / n * 2.4
        cx = X * r.uniform(0.32, 0.88); off = rb * r.uniform(0.45, 0.95) * math.sin(math.pi * min(1, (cx / X) ** 1.25)) ** 0.75
        cr = rb * r.uniform(0.34, 0.58)
        d = cr - np.sqrt((x - cx) ** 2 + (y - math.cos(a) * off) ** 2 + (z - math.sin(a) * off) ** 2)
        sd = smax(sd, d, 0.03)
    q = 1 / (0.35 + 0.65 * X / 0.87)
    o = seed * 7.13 + i * 0.05
    b1 = billow(x * q, y * q, z * q, 7.5, o)
    b2 = fbm(x * q, y * q, z * q, 11.0, o)
    grow = rb / 0.2
    sd = sd + (b1 - 0.62) * 0.115 * grow - ero * 0.30 * grow * b2 * 1.0 - ero * 0.03
    soft = 0.012 + 0.03 * min(1, i / 6) + 0.05 * ero
    den = sstep(0, soft, sd) * (0.55 + 0.45 * b1) * op
    # Sıcaklık: içeride ve ağza yakın sıcak, dışı soğur; yarıklar daha uzun parlar
    depth = np.clip(sd / (0.55 * rb), 0, 1)
    T = hot * (0.42 + 0.58 * np.power(depth, 0.7)) * (1.08 - 0.35 * u) - cool * (0.30 + 0.75 * b2) + 0.25 * cool * (1 - b1)
    T = np.clip(T, 0, 1.3) * sstep(0, soft, sd)
    return den, T

LIGHT = [  # (uzunluk, yarıçap, sıcaklık, soğuma, örtü, aşınma)
    (0.62, 0.108, 1.24, 0.10, 1.0, 0.03),
    (0.86, 0.140, 1.14, 0.30, 0.9, 0.15),
    (0.95, 0.158, 0.82, 0.68, 0.7, 0.38),
    (0.98, 0.168, 0.0, 1.0, 0.42, 0.56),
]

def light(P, seed, i):
    # Küçük gaz topu: ağızda dar, öne uzayan, girdaplı; kenarı yırtık ve yarı saydam (düz diller çizgi film gibi duruyordu)
    x, y, z = P
    X, rb, hot, cool, op, ero = LIGHT[i]
    r = np.random.default_rng(1000 + seed)
    X = X * r.uniform(0.92, 1.08); rb = rb * r.uniform(0.9, 1.12)
    o = seed * 5.31 + i * 0.10
    # Alan bükme: gaz ileri doğru sürüklenip kıvrılır (gürültü akış yönünde uzun)
    wa = 0.10 * np.clip(x / X, 0, 1) ** 0.8
    wy = y + wa * (2 * fbm(x * 0.8, y, z, 7.0, o + 3.1, 2) - 1)
    wz = z + wa * (2 * fbm(x * 0.8, y, z, 7.0, o + 9.7, 2) - 1)
    rad = np.sqrt(wy * wy + wz * wz)
    u = np.clip(x / X, 0, 1)
    prof = np.power(np.maximum(np.sin(np.pi * np.power(u, 0.95)), 0), 0.9)
    R = rb * prof + 0.030 * np.exp(-x / 0.16) * (1 - u ** 3)
    sd = np.where((x > -0.006) & (x < X), R - rad, -0.1)
    # Çevresinde farklı uzaklıkta topaklar ve ileri fırlayan birkaç ince kol: zarf düz bir mekik olmasın
    n = 7
    for k in range(n):
        a = 2 * math.pi * (k + r.random() * 0.8) / n * 1.9
        cx = X * r.uniform(0.28, 0.86); off = rb * r.uniform(0.35, 1.05); cr = rb * r.uniform(0.26, 0.52)
        d = cr - np.sqrt(((x - cx) * 0.6) ** 2 + (wy - math.cos(a) * off) ** 2 + (wz - math.sin(a) * off) ** 2)
        sd = smax(sd, d, 0.02)
    for k in range(4):
        a = 2 * math.pi * (k + r.random()) / 4; sp = r.uniform(0.10, 0.42); L = X * r.uniform(0.75, 1.12)
        q = np.clip(x / L, 0, 1)
        d = 0.030 * np.power(q, 0.6) * np.power(1 - q, 0.7) * 1.6 - np.sqrt((wy - sp * x * math.cos(a)) ** 2 + (wz - sp * x * math.sin(a)) ** 2)
        sd = smax(sd, np.where((x > 0) & (x < L), d, -0.1), 0.016)
    near = np.clip(x / 0.16, 0, 1)      # ağızda düzgün, ileride yırtık
    b1 = billow(x * 0.6, wy, wz, 12.0, o); b2 = fbm(x * 0.55, wy, wz, 21.0, o); b3 = fbm(x * 0.6, wy, wz, 9.0, o + 5.0)
    sd = sd + near * ((b1 - 0.62) * 0.085 + (b2 - 0.52) * 0.085 - ero * (0.10 * b3 + 0.05 * b2)) - ero * 0.010
    # Uca doğru seyrek: gaz saydamlaşır
    soft = (0.020 + 0.05 * ero) * (0.6 + 1.6 * u)
    body = sstep(0, soft, sd)
    den = body * np.clip(0.2 + 1.2 * (b1 - 0.25), 0.08, 1) * op * (1.05 - 0.5 * u)
    depth = np.clip(sd / (0.55 * rb), 0, 1)
    # İçi de düz değil: sıcak yumaklar ve aralarında soğumuş yarıklar
    T = hot * (0.34 + 0.66 * depth) * (1.15 - 0.55 * u) * (0.42 + 0.95 * b1 * (0.55 + 0.9 * b2)) - cool * (0.12 + 0.85 * b2) * (0.45 + 0.7 * u)
    T = T + 0.55 * hot * np.exp(-(np.sqrt(x * x + rad * rad) / 0.13) ** 2) * (1 - ero)
    return den, np.clip(T, 0, 1.3) * body

def box(a, n, ax):
    # Basit kayan ortalama (ateşin dumana vurması için bulanıklık)
    c = np.cumsum(np.pad(a, [(n + 1, n) if i == ax else (0, 0) for i in range(3)]), axis=ax)
    sl = lambda s: tuple(s if i == ax else slice(None) for i in range(3))
    return (c[sl(slice(2 * n + 1, None))] - c[sl(slice(None, -2 * n - 1))]) / (2 * n + 1)

def march(den, T, vox, kd=26.0, ke=20.0, kl=11.0, kg=0.9):
    d = den * vox
    top = np.cumsum(d[:, :, ::-1], axis=2)[:, :, ::-1] - d
    front = np.cumsum(d, axis=1)
    Tr = np.exp(-kd * (front - d))
    a = 1 - np.exp(-kd * d)
    w = Tr * a
    L = 0.24 + 0.84 * np.exp(-kl * top) + 0.10 * np.exp(-kl * front)
    alpha = w.sum(1)
    lum = (w * L).sum(1) / np.maximum(alpha, 1e-4)
    e = np.power(T, 2.6)
    g = e
    for ax in (0, 1, 2): g = box(g, 5, ax)
    heat = (Tr ** 0.45 * e * vox).sum(1) * ke + (w * g).sum(1) * kg
    return alpha, np.clip(lum, 0, 1.15) / 1.15, 1 - np.exp(-heat)

STOPS = [(0.0, (0.0, 0.0, 0.0)), (0.10, (0.30, 0.045, 0.01)), (0.3, (0.95, 0.24, 0.035)), (0.55, (1.35, 0.58, 0.11)), (0.8, (1.8, 1.2, 0.45)), (1.0, (2.4, 2.1, 1.5))]
def comp(alpha, lum, h, bg, light):
    o = np.zeros(h.shape + (3,), np.float32)
    for c in range(3): o[..., c] = np.interp(h, [s[0] for s in STOPS], [s[1][c] for s in STOPS])
    fa = np.clip(h * 2.6, 0, 1)[..., None]
    al = alpha[..., None] * 0.92
    A = 1 - (1 - al) * (1 - fa * 0.92)
    rgb = np.array([0.80, 0.78, 0.75]) * (lum * 1.15 * 0.92)[..., None] * light * (1 - fa * 0.9) + o
    return np.clip(np.array(bg) * (1 - A) + rgb, 0, 1)

def save(im, p, ch):
    im = np.ascontiguousarray(im.astype(np.float32))
    b = oiio.ImageBuf(oiio.ImageSpec(im.shape[1], im.shape[0], ch, oiio.UINT8)); b.set_pixels(oiio.ROI(), im if im.ndim == 3 else im[..., None]); b.write(p)


# (tür, tohum, görünüş, kare sayısı): dokudaki sıra
SETS = [('agir', 3, 'yan'), ('agir', 7, 'yan'), ('agir', 9, 'on'),
        ('hafif', 5, 'yan'), ('hafif', 6, 'yan'), ('hafif', 8, 'yan'), ('hafif', 10, 'yan'), ('hafif', 6, 'on')]
ATLAS, COLS = 2048, 10

def cell(im):
    # ızgara -> hücre (piksel)
    h, w = im.shape
    if (w, h) == (CW, CH): return im
    b = oiio.ImageBuf(oiio.ImageSpec(w, h, 1, oiio.FLOAT)); b.set_pixels(oiio.ROI(), np.ascontiguousarray(im.astype(np.float32))[..., None])
    return oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, CW, 0, CH)).get_pixels(oiio.FLOAT)[..., 0]

def one(job):
    kind, seed, v, i = job
    P, vox = grid(v)
    # Hafif silahın alevi ince: iç dokusu görünsün diye ışıması az
    al, lu, h = march(*heavy(P, seed, i), vox) if kind == 'agir' else march(*light(P, seed, i), vox, ke=9.0, kg=0.55)
    al, lu, h = (cell(a.T[::-1]) for a in (al, lu, h))
    # Hücre kenarında sıfır (komşu hücre sızmasın)
    m = np.minimum.outer(np.minimum(np.arange(CH), np.arange(CH)[::-1]), np.minimum(np.arange(CW), np.arange(CW)[::-1]))
    m = np.clip(m / 4, 0, 1)
    if v == 'yan': m[:, :CW // 2] = np.maximum(m[:, :CW // 2], np.clip(np.minimum(np.arange(CH), np.arange(CH)[::-1]) / 4, 0, 1)[:, None] * np.clip(np.arange(CW // 2) / 2, 0, 1))
    # Işık örtüyle çarpılmış: boş yer üç hücrede de sıfır, küçültmede (mip) komşu hücreye renk sızmaz
    return lu * al * m, h * m, al * m

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.normpath(os.path.join(here, '..', '..'))
    ff = next((f for f in (os.path.join(root, 'tools/rec/node_modules/ffmpeg-static/ffmpeg.exe'), shutil.which('ffmpeg'), os.environ.get('FFMPEG', '')) if f and os.path.exists(f)), None)
    if not ff: raise SystemExit('ffmpeg bulunamadı (tools/rec içinde npm install ya da FFMPEG=yol)')
    jobs = [(k, s, v, i) for k, s, v in SETS for i in range(len(HEAVY) if k == 'agir' else len(LIGHT))]
    with ProcessPoolExecutor(4) as ex: cells = list(ex.map(one, jobs))
    A = np.zeros((ATLAS, ATLAS), np.float32)
    for f, ch in enumerate(cells):
        for p in range(3):
            c = f * 3 + p
            y, x = (c // COLS) * CH, (c % COLS) * CW
            A[y:y + CH, x:x + CW] = ch[p]
    png = os.path.join(here, '_namlu.png'); out = os.path.join(root, 'src/render/doku/namlu_alevi.webp')
    save(A, png, 1)
    subprocess.run([ff, '-y', '-loglevel', 'error', '-i', png, '-vf', 'format=yuv420p', '-c:v', 'libwebp', '-quality', '90', '-compression_level', '6', out], check=True)
    if len(sys.argv) > 1:
        rows = []; k = 0
        for kind, s, v in SETS:
            n = len(HEAVY) if kind == 'agir' else len(LIGHT)
            for bg, li in (((0.80, 0.84, 0.9), 1.0), ((0.05, 0.06, 0.09), 0.10)):
                r = [comp(c[2], c[0], c[1], bg, li) for c in cells[k:k + n]]
                r += [np.zeros((CH, CW, 3), np.float32)] * (12 - n)
                rows.append(np.concatenate(r, 1))
            k += n
        save(np.concatenate(rows, 0), sys.argv[1], 3)
    os.remove(png)
    print('yazıldı', out, os.path.getsize(out), 'bayt,', len(jobs), 'kare')
