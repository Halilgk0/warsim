# Doku adalarını karenin içine bit eşlem üzerinde yerleştiren paketleyici: Blender'ınki içbükey parçaların (kanat, gövde yanı) arasını boş
# bırakıyor (doluluk ~0,65; burada ~0,75). F-100'ün dosyasındaki paketleyiciden; farkı: yönü korunan adalar (yazısı ve dikişleri doku
# eksenine oturan yüzler) yalnız 90°'lik adımlarla döner.
import math
import numpy as np


def paketle(adalar, sabit=None, G=1024, pay=1.0, tur=4):
    """adalar: [(yüz, 3, 2)] hepsi aynı ölçekte; sabit: ada başına, yönü korunsun mu; dönen: aynı sırada 0..1 uv. Büyükten küçüğe, dört yönde
    denenip en alttaki boş yere konur; ölçek kare dolana dek ayarlanır. pay: adanın çevresinde boş kalan hücre (G'ye göre)."""
    hz = []
    for i, q in enumerate(adalar):
        if not (sabit is not None and sabit[i]):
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

    s = G * math.sqrt(0.92 / kutu.prod(1).sum())
    en = None
    for t in range(tur):
        cik, tepe = dene(s)
        print('PAKET tur', t, 'ölçek', round(s, 2), 'yükseklik', round(tepe / G, 3), flush=True)
        if cik is not None and tepe <= G and (en is None or s > en[0]):
            en = (s, cik)
        if en is not None and s == en[0] and tepe > 0.985 * G:
            break
        f = math.sqrt(G / tepe) if cik is not None else 0.88
        s *= f * (0.997 if f < 1 else 0.999)
        if en is not None and s < en[0]:
            s = (en[0] * 2 + s) / 3 if s > en[0] * 0.99 else en[0] * 1.01
    if en is None:
        raise RuntimeError('paketleme sığmadı')
    return en[1]
