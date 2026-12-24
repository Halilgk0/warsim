# M16 MGMC, JGSDF (m16j): ABD'nin verdiği 168 araç, 1952–1974. Geometri m16.py'nin aynısı, boya _jgsdf.py (kaynaklar orada).
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m16 import *
import m16 as B
import _jgsdf as J

BOYA = J.OD


def paint(P):
    J.repaint(P, B.BOYA)
    v = dict(vars(B))
    v.update(BOYA=J.OD, STAR_HOOD=(99.0, B.STAR_HOOD[1]), STAR_SIDE=(99.0, B.STAR_SIDE[1], B.STAR_SIDE[2]))   # yıldızlar yok
    B.H.weather(P, types.SimpleNamespace(**v))
