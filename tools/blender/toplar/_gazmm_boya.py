# GAZ-MM + 72-K (gazmm): boya kancası (koşucunun eskitmesinden önce çalışır). _btr152.paint_common'dan uyarlandı: lastik dişi
# ve dişte toprak, jantta çamur halkası, tekere bakan yüzlerde sıçrama, alt gövdede toz, alta bakan yüzlerde çamur keki, şasi
# tozu, egzoz isi ve susturucu yanığı, yakıt kapağı lekesi, pas akıntısı; ayrıca kasanın boyalı tahtası (uzunlamasına
# tahtalar, ayak altında aşınmış boya, çizme çamuru), topun ayak levhasında çamur, ön camda silecek yayı dışında toz.
import math
import numpy as np
import _btr152 as H
import _gazmm_y as Y
import _gazmm_kaput as KP
import _gazmm_kasa as KS

BOYA = 0x4E5B33           # 4BO koruyucu yeşil (gazmm.py da bunu kullanır; kasa tahtası bu renkle tanınır)
BARE_WOOD = 0x7A6F5D      # boyası aşınmış, güneşte grileşmiş çam
EX_DIR = (0.83, 0.0, -0.56)


def _hash1(i):
    h = (i.astype(np.int64) * 73856093) ^ 19349663
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def paint(P, wear=1.0):
    x, y, z = P.x, P.y, P.z
    nx, ny, nz = P.nx, P.ny, P.nz
    cov = P.cover
    C, Hh = P.C, P.H
    K = P.K
    lin, mix, fbm = P.lin_hex, P.mix, P.fbm
    hi, n2 = P.hi, P.n2
    cls, pat = P.cls, P.pat
    base = cov & (P.pid == P.PID['base'])
    rubber = cov & (cls == K.RUBBER)
    painted = cov & ((cls == K.PAINT) | (cls == K.BLACK))
    woodm = cov & (cls == K.WOOD)
    glass = cov & (cls == K.GLASS)
    MUD, DUST = lin(H.MUD_C), lin(H.DUST_C)
    EARTH = lin(0x6E6250)
    one = np.ones((1, 1, 3), np.float32)

    def where(m, a, b):
        return np.where(m[..., None], a, b)

    def near(col, tol=0.02):
        return np.all(np.abs(C - lin(col)) < tol, axis=-1)
    # --- maskeler boyadan önce (renk değişince tanınmaz)
    chs = painted & base & near(Y.CH)
    bedc = woodm & base & near(BOYA)
    bedw = bedc & (np.abs(ny) >= 0.6) & (y > 0.90) & (y < 0.97)          # taban ve yatık yan kapaklar (yatay yüzler)
    flt = bedw & (ny > 0.6) & (np.abs(x) < KS.XB)                         # tabanın üstü
    brd = bedw & (ny > 0.6) & (np.abs(x) > KS.PLANK_X0 - 0.005)          # yatık yan kapakların üstü

    # --- elle aşınan yerler (P_WORN): incelmiş boya, yer yer çıplak çelik
    wm = cov & (np.abs(pat - H.P_WORN) < 0.5)
    if wm.any():
        w = np.clip((fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.22, 0, 1)
        C = where(wm, mix(C * 1.12, lin(0x7E8084) * (0.8 + 0.4 * hi)[..., None], 0.6 * w), C)
        P.GL = P.GL + 0.3 * wm * w

    # --- lastik dişi (balıksırtı kertikler; omuz tırnakları geometride, kertikler tırnakların arasında)
    grv_all = np.zeros(x.shape, bool)
    for (c, Rt, axis, s, hwt) in Y.TYRES:
        cx, cy, cz = c
        if axis == 'x':
            uu, d1, d2, nax = x - cx, y - cy, z - cz, np.abs(nx)
        else:
            uu, d1, d2, nax = y - cy, x - cx, z - cz, np.abs(ny)
        rad = np.sqrt(d1 * d1 + d2 * d2)
        tr = rubber & (nax < 0.6) & (rad > Rt * 0.9) & (rad < Rt + 0.02) & (np.abs(uu) < hwt + 0.01)
        if not tr.any():
            continue
        ph = np.arctan2(d1, d2) * 22 / (2 * math.pi) + np.abs(uu) * 3.0
        grv = tr & ((ph - np.floor(ph)) < 0.45) & (np.abs(uu) > 0.015)
        Hh = Hh - 0.009 * grv
        C = where(grv, C * 0.55, C)
        grv_all |= grv

    # --- tekerler: dişte toprak, sırtta ve yanakta toz, seyrek kek; jantta çamur halkası
    R, RIM = Y.R_T, Y.RIM
    hw = Y.TW / 2
    Rc = R - 0.010
    near_wheel = np.zeros(x.shape, bool)
    for (c, s, axis) in H.WHEELS:
        cx, cy, cz = c
        if axis == 'x':
            ax_ = (x - cx) * s
            rad = np.sqrt((y - cy) ** 2 + (z - cz) ** 2)
        else:
            ax_ = cy - y
            rad = np.sqrt((x - cx) ** 2 + (z - cz) ** 2)
        zone = (rad < R + 0.012) & (ax_ > -0.13) & (ax_ < 0.17)
        near_wheel |= zone
        spare = axis != 'x'
        k_mud = 0.35 if spare else 1.0
        m = rubber & zone
        if m.any():
            crown = np.clip((rad - (Rc - 0.05)) / 0.05, 0, 1)
            sideR = np.clip((rad - RIM) / (Rc - RIM), 0, 1)
            groove = np.clip((0.90 - P.AOS) / 0.30, 0, 1) * np.clip((rad - (Rc - 0.08)) / 0.03, 0, 1)
            groove = np.maximum(groove, 0.85 * grv_all)
            nn = fbm(x * 9 + cx * 3, y * 9 + 1.7, z * 9 + cz * 3, 3)
            packed = np.clip(groove * (0.45 + 0.6 * nn), 0, 0.8) * k_mud
            C = where(m, mix(C, EARTH * (0.8 + 0.35 * hi)[..., None], packed), C)
            film = (0.03 + 0.17 * sideR ** 2 + 0.22 * crown) * (0.55 + 0.75 * fbm(x * 4, y * 4 + 3, z * 4 + 1, 2))
            C = where(m, mix(C, DUST * (0.8 + 0.3 * n2)[..., None], np.clip(film, 0, 0.40)), C)
            ck = np.clip((fbm(x * 14 + 1, y * 14 + 2, z * 14 + 3, 3) - (0.64 if not spare else 0.76)) / 0.06, 0, 1) * m * (rad > RIM + 0.05)
            C = mix(C, MUD * (0.75 + 0.4 * hi)[..., None], 0.75 * ck)
            Hh = Hh + 0.0016 * ck
        md = painted & zone & (rad < RIM + 0.012)
        if md.any():
            ring = np.clip((rad - 0.07) / (RIM - 0.07), 0, 1)
            amt = (0.18 + 0.5 * ring) * (0.45 + 0.8 * fbm(x * 6 + 2, y * 6, z * 6 + 5, 2)) * k_mud
            C = where(md, mix(C, mix(DUST, MUD, 0.45) * (0.85 + 0.3 * n2)[..., None], np.clip(amt, 0, 0.8)), C)
            spl = np.clip((fbm(x * 24 + 4, y * 24, z * 24 + 2, 2) - 0.64) / 0.06, 0, 1) * md * (ring > 0.25)
            C = mix(C, MUD * (0.8 + 0.3 * hi)[..., None], 0.7 * k_mud * spl)

    # --- teker sıçraması: tekere BAKAN yüzlerde (kasa tabanının ve yatık kapakların altı, çamurluk içi, şasi), tekerin
    #     arkasında ve üstünde; uzaklık lastik sırtının en yakın noktasından (yan dahil)
    spray = np.zeros(x.shape, np.float32)
    for (c, s, axis) in H.WHEELS:
        if axis != 'x':
            continue
        cx, cy, cz = c
        dy_, dz_ = y - cy, z - cz
        r_ = np.sqrt(dy_ * dy_ + dz_ * dz_) + 1e-4
        qx = np.clip(x, cx - hw, cx + hw)
        vx, vy, vz = qx - x, cy + dy_ / r_ * R - y, cz + dz_ / r_ * R - z
        vl = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-4
        face = np.clip((nx * vx + ny * vy + nz * vz) / vl + 0.35, 0, 1)
        behind = np.clip(-dz_ / r_, 0, 1)
        f = np.clip(1 - vl / 0.8, 0, 1) ** 1.6 * (0.5 + 0.5 * behind) * np.clip((cy + R + 0.30 - y) / 0.50, 0, 1) * face
        spray = np.maximum(spray, f.astype(np.float32))
    low = base & (painted | woodm) & ~near_wheel
    C = where(low, mix(C, mix(DUST, MUD, 0.30) * (0.85 + 0.3 * n2)[..., None], np.clip(0.42 * spray ** 1.2, 0, 0.42)), C)
    clump = np.clip((fbm(x * 16 + 3, y * 16 + 1, z * 16 + 8, 3) - (0.75 - 0.20 * spray)) / 0.07, 0, 1) * np.clip((spray - 0.2) / 0.3, 0, 1)
    dots = np.clip((fbm(x * 38 + 5, y * 38 + 2, z * 38 + 1, 2) - (0.74 - 0.16 * spray)) / 0.06, 0, 1) * np.clip((spray - 0.08) / 0.25, 0, 1)
    sp = np.clip(np.maximum(0.75 * clump, 0.6 * dots), 0, 0.8) * low
    C = mix(C, MUD * (0.8 + 0.4 * hi)[..., None], sp)
    Hh = Hh + 0.0008 * sp
    # alt gövde: yerden yukarı incelen toz örtüsü ve yağmurun indirdiği toz izleri (dik yüzlerde)
    vertp = low & (np.abs(ny) < 0.5)
    drip = fbm(x * 11 + 2, y * 1.3 + 5, z * 11 + 7, 3)
    band = np.clip((1.05 - y) / 0.55, 0, 1) ** 1.3 * (0.35 + 0.65 * drip) + \
        np.clip((drip - 0.60) / 0.2, 0, 1) * np.clip((1.45 - y) / 0.7, 0, 1) * 0.35
    C = where(vertp, mix(C, mix(DUST, MUD, 0.25) * (0.88 + 0.24 * n2)[..., None], np.clip(band * 0.52, 0, 0.56)), C)
    # alta bakan yüzler (çamurluk içi, basamak ve kasa altı): çamur örtüsü ve kuru kek
    under = low & (ny < -0.3) & (y < 1.3)
    cakeU = np.clip((fbm(x * 9 + 2, y * 9 + 5, z * 9, 3) - 0.42) / 0.10, 0, 1) * under
    C = where(under, mix(C, MUD * (0.8 + 0.4 * hi)[..., None], 0.40), C)
    C = mix(C, EARTH * (0.8 + 0.4 * hi)[..., None], 0.6 * cakeU)
    Hh = Hh + 0.0015 * cakeU
    # şasi ve alt takım (siyah boya): toz ve kuru çamur
    ch2 = chs & (y < 1.1)
    if ch2.any():
        a = np.clip(0.30 + 0.45 * (fbm(x * 5, y * 5 + 2, z * 5 + 1, 3) - 0.3), 0.15, 0.7)
        C = where(ch2, mix(C, mix(DUST, MUD, 0.5) * (0.8 + 0.4 * hi)[..., None], a), C)

    # --- egzoz: uç borusundan sola-geriye yükselen duman yelpazesi; susturucu ve borularda ısı yanığı; ağızda is
    ex = Y.EX_TIP
    d = np.array(EX_DIR, np.float64)
    d = d / np.linalg.norm(d)
    vx, vy, vz = x - ex[0], y - ex[1], z - ex[2]
    t = vx * d[0] + vy * d[1] + vz * d[2]
    tp = np.clip(t, 0, None)
    lx, ly, lz = vx - tp * d[0], vy - tp * d[1] - 0.35 * tp, vz - tp * d[2]
    lat = np.sqrt(lx * lx + ly * ly + lz * lz)
    so = np.exp(-(lat / (0.06 + 0.35 * tp)) ** 2) * np.exp(-tp / 1.0) * (t > -0.03) * (0.7 + 0.5 * fbm(x * 7, y * 7, z * 7 + 9, 3))
    som = cov & base & ~glass
    C = mix(C, lin(0x16130F) * one, (np.clip(so * 1.1, 0, 0.85) * som)[..., None])
    P.GL = P.GL - 0.1 * so * som
    heat = chs & (((np.abs(x - 0.33) < 0.11) & (np.abs(y - 0.55) < 0.11) & (z > 0.56) & (z < 1.42)) |
                  ((x > 0.27) & (x < 0.66) & (y > 0.40) & (y < 0.62) & (z > 0.28) & (z < 0.72)) |
                  ((np.abs(x - 0.27) < 0.09) & (y > 0.50) & (y < 0.92) & (z > 1.30) & (z < 2.66)))
    if heat.any():
        hn = fbm(x * 11 + 4, y * 11 + 2, z * 11 + 6, 3)
        C = where(heat, mix(C, lin(0x4A3324) * (0.75 + 0.45 * hi)[..., None], np.clip(0.25 + 0.7 * (hn - 0.35), 0.15, 0.85)), C)
        ash = heat & (fbm(x * 23, y * 23 + 7, z * 23 + 1, 2) > 0.66)
        C = where(ash, mix(C, lin(0x77706A), 0.45), C)
        P.GL = P.GL - 0.08 * heat
    tipd = np.sqrt((x - ex[0]) ** 2 + (y - ex[1]) ** 2 + (z - ex[2]) ** 2)
    C = mix(C, lin(0x0E0C0A) * one, (np.clip(1 - tipd / 0.07, 0, 1) * cov)[..., None] * 0.9)

    # --- yakıt kapağı (torpido üstünde, ön camın önünde): taşan benzinin koyu, parlak lekesi ve yanlara akan izleri
    fz = 2.02
    fy = KP.cowl_par(fz)[1]
    top = base & painted & (ny > 0.3) & (np.abs(y - fy) < 0.09) & (np.abs(z - fz) < 0.25) & (np.abs(x) < 0.45)
    if top.any():
        dd = np.sqrt(x * x + (z - fz) ** 2)
        a = np.clip(1 - dd / (0.055 + 0.05 * fbm(x * 9 + 1, y * 3, z * 9 + 2, 2)), 0, 1) ** 0.6
        wig = 0.015 * np.sin(x * 37 + 1.3) + 0.02 * (fbm(x * 4, y * 2, z * 4 + 3, 2) - 0.5)
        run = np.clip(1 - np.abs(z - fz - wig) / (0.012 + 0.025 * np.abs(x)), 0, 1) * np.clip(1 - np.abs(x) / 0.40, 0, 1) * \
            (np.abs(x) > 0.03) * np.clip((fbm(x * 6 + 5, y, z * 2, 2) - 0.35) / 0.2, 0, 1)
        st = np.maximum(a, 0.7 * run) * top
        C = mix(C, lin(0x241D14) * one, np.clip(0.5 * st, 0, 0.55)[..., None])
        P.GL = P.GL + 0.35 * st
        C = where(top & (dd > 0.040) & (dd < 0.058), mix(C, lin(0x2A2218), 0.3), C)

    # --- pas akıntısı: menteşe, kayış, kanca ve cıvata altında dik yüzlerde (boyalı tahtada da)
    vert = cov & (painted | woodm) & (np.abs(ny) < 0.35)
    RUST = lin(0x6B3B1F)
    acc = np.zeros(x.shape, np.float32)
    for (p, w, L) in H.RUST_SRC:
        px, py, pz = p
        L = max(L, 0.02)
        dyv = py - y
        m = vert & (dyv > 0) & (dyv < L) & (np.abs(x - px) < 0.25) & (np.abs(z - pz) < 0.25)
        if not m.any():
            continue
        r_ = np.clip(dyv / L, 0, 1)
        dh = np.sqrt((x - px) ** 2 + (z - pz) ** 2)
        wig = np.maximum(w * (1 + 0.6 * r_) + 0.004 * np.sin(dyv * 60 + px * 13), 1e-3)
        a = np.clip(1 - dh / wig, 0, 1) * (1 - r_) ** 1.3
        acc = np.maximum(acc, np.where(m, a, 0).astype(np.float32))
    if acc.any():
        a = np.clip(0.7 * acc * (0.6 + 0.6 * fbm(x * 40, y * 12, z * 40, 2)), 0, 0.7)
        C = mix(C, RUST * (0.75 + 0.4 * hi)[..., None], a)

    # --- kasa tabanı: topun çevresinde ve arka kapağın önünde ayak altında aşınmış boya (çıplak, grileşmiş tahta), tahta
    #     kenarlarında atık; çizme çamuru. Yatık yan kapakların üstünde daha az.
    if flt.any() or brd.any():
        r = np.sqrt(x * x + z * z)
        zone = np.exp(-((r - 0.95) / 0.42) ** 2) + 0.55 * np.clip((-z - 0.9) / 0.6, 0, 1) * np.exp(-(x / 0.55) ** 2)
        zone = np.where(brd, 0.45 + 0.0 * zone, zone)
        pf = 2 * KS.XB / 16
        fu = (x + KS.XB) / pf
        gd = np.abs(fu - np.round(fu)) * pf
        wn = fbm(x * 3.0 + 1.0, y * 2.0, z * 3.0 + 4.0, 3)
        en = fbm(x * 40, y * 40, z * 40, 2)
        lvl = zone * (0.55 + 0.8 * wn) + 0.25 * (en - 0.5) + np.where(flt, 0.18 * np.clip(1 - gd / 0.012, 0, 1) * (hi > 0.5), 0.0)
        bare = np.clip((lvl - 0.55) / 0.10, 0, 1) * (flt | brd)
        halo = np.clip((lvl - 0.42) / 0.10, 0, 1) * (1 - bare) * (flt | brd)
        C = C * (1 + 0.08 * halo)[..., None]
        C = mix(C, lin(BARE_WOOD) * (0.85 + 0.3 * hi)[..., None], 0.9 * bare)
        dirt = np.clip((fbm(x * 12 + 3, y * 12, z * 12 + 1, 3) - (0.72 - 0.25 * zone)) / 0.08, 0, 1) * zone * (flt | brd)
        C = mix(C, mix(DUST, MUD, 0.6) * (0.8 + 0.4 * hi)[..., None], np.clip(0.6 * dirt, 0, 0.6))
        Hh = Hh + 0.0008 * dirt

    # --- topun ayak levhası ve tabla üstü (kabartmalı sac): çizme tozu ve çamur
    yawp = cov & (P.pid == P.PID['yaw'])
    tt = yawp & (np.abs(pat - K.P_TREAD) < 0.5) & (ny > 0.6)
    if tt.any():
        dn = fbm(x * 8 + 2, y * 8, z * 8 + 5, 3)
        C = where(tt, mix(C, mix(DUST, MUD, 0.55) * (0.8 + 0.4 * hi)[..., None], np.clip(0.20 + 0.55 * (dn - 0.35), 0.05, 0.6)), C)
        cl = tt & (fbm(x * 20 + 1, y * 20, z * 20 + 3, 2) > 0.68)
        C = where(cl, mix(C, MUD * (0.8 + 0.4 * hi)[..., None], 0.6), C)
        Hh = Hh + 0.0006 * cl

    # --- camlar: ince toz (aşağıda daha çok); ön camda silecek yayının içi temiz, kenarında itilmiş kir çizgisi
    gb = glass & base
    if gb.any():
        gn = fbm(x * 6 + 1, y * 6 + 2, z * 6 + 3, 3)
        amt = (0.12 + 0.20 * np.clip((1.10 - y) / 0.5, 0, 1)) * (0.7 + 0.6 * gn)
        ws = gb & (np.abs(z - 1.8675) < 0.012) & (np.abs(x) < 0.59) & (y > 1.35) & (y < 1.81)
        rr = np.sqrt((x - 0.40) ** 2 + (y - 1.83) ** 2)
        ang = np.arctan2(x - 0.40, 1.83 - y)
        kr = np.clip((rr - 0.10) / 0.02, 0, 1) * np.clip((0.295 - rr) / 0.02, 0, 1)
        ka = np.clip((1.05 - np.abs(ang)) / 0.08, 0, 1)
        rim = np.exp(-((rr - 0.30) / 0.01) ** 2) * ka + np.exp(-((np.abs(ang) - 1.08) / 0.035) ** 2) * kr
        amt_ws = (0.26 + 0.24 * np.clip((1.52 - y) / 0.16, 0, 1)) * (0.75 + 0.5 * gn) * (1 - 0.85 * kr * ka) + 0.18 * rim
        amt = np.clip(np.where(ws, amt_ws, amt), 0, 0.6)
        C = where(gb, mix(C, DUST * (0.85 + 0.3 * n2)[..., None], amt), C)
        P.GL = P.GL - 0.5 * amt * gb

    # --- top ayrı fabrikada boyandı: aynı 4BO'nun biraz sarımsı başka partisi
    gun = painted & (P.pid != P.PID['base'])
    C = where(gun, C * np.array([1.025, 1.015, 0.965], np.float32), C)

    # --- kasanın yatay tahtaları uzunlamasına (z boyunca): koşucunun ahşap kuralı yatay yüzde damarı x boyunca ve 12 cm'de bir
    #     z'yi kesen aralık çizer. Koşucunun sonucu tam istenen olsun diye renk önceden çözülür (koşucu: C·F·m_r, sonra lum·1,1
    #     ile a oranında karışım; istenen: (1−a)·F·m_d·C + 1,1·a·lum(C)); her tahtanın kendi tonu, tabanda tahta aralıkları.
    if bedw.any():
        m1 = fbm(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3)
        F = (0.86 + 0.28 * m1) * (0.95 + 0.1 * n2)
        g_r = fbm(x * 0.9 + 2.0, z * 34, (x + z) * 0.2, 3)
        gap_r = (np.mod(z, 0.12) < 0.006).astype(np.float32)
        m_r = (0.7 + 0.5 * g_r) * (1 - 0.5 * gap_r)
        g_d = fbm(z * 0.9 + 2.0, x * 34, (x + z) * 0.2, 3)
        ax = np.abs(x)
        onb = ax > KS.PLANK_X0 - 0.005
        pf = 2 * KS.XB / 16
        fu = (x + KS.XB) / pf
        ipl = np.where(onb, np.floor((ax - KS.PLANK_X0) / KS.PLANK_P) + 40 + 10 * (x > 0), np.floor(fu))
        tone = 0.90 + 0.20 * _hash1(ipl)
        gap_d = ((np.abs(fu - np.round(fu)) * pf < 0.0028) & ~onb).astype(np.float32)
        m_d = (0.7 + 0.5 * g_d) * tone * (1 - 0.55 * gap_d)
        a = 0.35 * np.clip((P.n1 - 0.4) / 0.3, 0, 1)
        lw = np.array([0.2126, 0.7152, 0.0722], np.float32)
        D = ((1 - a) * F * m_d)[..., None] * C + (1.1 * a * (C @ lw))[..., None]
        al = np.maximum((1 - a) * F * m_r, 1e-3)
        Cp = (D - (1.1 * a * (D @ lw) / (al + 1.1 * a))[..., None]) / al[..., None]
        C = where(bedw, np.maximum(Cp, 0.0), C)
        Hh = Hh + (0.003 * gap_r - 0.003 * gap_d) * bedw

    # --- koşucunun yağmur izlerini üçte bire indir (paint_common'daki gibi)
    stk = fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    side_ = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
    msk = cov & ((cls == K.PAINT) | (cls == K.BLACK) | (cls == K.CONCRETE) | (cls == K.STEEL))
    r_ = 0.26 * wear * side_ * msk * np.clip((stk - 0.47) / 0.22, 0, 1)
    C = C * ((1 - 0.30 * r_) / np.maximum(1 - r_, 0.05))[..., None]
    nb = int((~np.isfinite(C)).any(axis=-1).sum() + (~np.isfinite(Hh)).sum())
    print('GAZMM BOYA: NaN piksel', nb, flush=True)
    if nb:
        C, Hh = np.nan_to_num(C, nan=0.05), np.nan_to_num(Hh, nan=0.0)
    P.C, P.H = C.astype(np.float32), Hh.astype(np.float32)
