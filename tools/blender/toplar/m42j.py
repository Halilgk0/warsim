# M42A1, JGSDF (m42j): 1960'tan 22 araç (7. Tümen), Mart 1994'e dek. Geometri m42.py'nin aynısı, boya _jgsdf.py (kaynaklar orada).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m42 import *
import m42 as B
import _jgsdf as J

BOYA = J.OD


def paint(P):
    J.repaint(P, B.BOYA)
    B._star_mask = J.no_star   # ABD yıldızları yok
    B.paint(P)
