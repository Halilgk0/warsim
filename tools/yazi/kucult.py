# Oyunun kendi sunduğu yazı tipleri (src/ui/fonts): yalnız Türkçe ve İngilizce harfler, woff2.
# Harekât emri tanıtımında kullanılır (ui/ads.ts order): daktilo yazısı ve el yazısı. Arayüzün yazısı (Nunito) Google Fonts'tan gelir.
#
#   pip install fonttools brotli
#   python -I tools/yazi/kucult.py <SpecialElite-Regular.ttf> <Kalam-Regular.ttf> src/ui/fonts
#
# Kaynak: fonts.google.com. Special Elite (Astigmatic, Apache 2.0) ve Kalam (Indian Type Foundry, OFL 1.1; ayrılmış ad yok).
# Lisans metinleri public/lisans/ altında oyunla birlikte sunulur; yazı tipinin künyesi dosyanın içinde kalır (name_IDs).
import os
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

LETTERS = ''.join(chr(c) for c in range(0x20, 0x7F)) + 'ÇĞİÖŞÜÂÎçğıöşüâî’–'


def make(src: str, out: str) -> None:
    o = subset.Options()
    o.name_IDs = ['*']
    o.name_languages = ['*']
    o.layout_features = ['kern', 'liga']
    o.hinting = False
    o.notdef_outline = True
    font = TTFont(src)
    s = subset.Subsetter(o)
    s.populate(unicodes=[ord(c) for c in LETTERS])
    s.subset(font)
    font.flavor = 'woff2'
    font.save(out)
    print(out, round(os.path.getsize(out) / 1024, 1), 'KB')


if __name__ == '__main__':
    elite, kalam, folder = sys.argv[1:4]
    make(elite, os.path.join(folder, 'special-elite.woff2'))
    make(kalam, os.path.join(folder, 'kalam.woff2'))
