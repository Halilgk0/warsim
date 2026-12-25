# M19A1, JGSDF (m19a1j): ABD'nin verdiği 35 araç, 1953–1979. Geometri m19a1.py'nin aynısı, boya _jgsdf.py (kaynaklar orada).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m19a1 import *
import m19a1 as B
import _jgsdf as J

BOYA = J.OD


def paint(P):
    J.repaint(P, B.BOYA)
    B._star_mask = J.no_star   # ABD yıldızları yok
    B.paint(P)
