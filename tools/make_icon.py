#!/usr/bin/env python3
"""Programmsymbol von Papierflieger: gefalteter Pfeil im Flug auf
durchsichtigem Grund, in den 16 GEOS-Farben. Erzeugt
Papierflieger/picon.goh (gross 64x40, normal 48x30, klein 32x20, Werkzeug
15x15), icon/papierflieger-64x40.pcx zum Nachbearbeiten im Icon-Editor und
icon/vorschau.png.   Aufruf: python3 tools/make_icon.py"""
import os
from PIL import Image, ImageDraw

here = os.path.dirname(os.path.abspath(__file__))
GEOS = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),
        (170,170,170),(85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),
        (255,85,255),(255,255,85),(255,255,255)]
T = 16                                      # durchsichtig
BLACK, BLUE, CYAN, DGRAY, LBLUE, LCYAN, WHITE = 0, 1, 3, 8, 9, 11, 15


def plane(W, H, trail=True):
    """Entwurf in 64x40, auf W x H umgerechnet; Nase links unten"""
    im = Image.new('P', (W, H), T)
    d = ImageDraw.Draw(im)
    s = min(W / 64, H / 40)
    ox, oy = (W - 64 * s) / 2, (H - 40 * s) / 2
    Q = lambda pts: [(int(round(ox + x * s)), int(round(oy + y * s))) for x, y in pts]
    P = lambda pts, f: d.polygon(Q(pts), fill=f, outline=BLACK)
    P([(3, 33), (40, 23), (40, 34), (35, 37)], BLUE)            # Rumpf
    P([(3, 33), (33, 2), (45, 6), (40, 23)], WHITE)             # hinterer Fluegel
    P([(3, 33), (40, 23), (60, 21), (58, 31)], LCYAN)           # vorderer Fluegel
    d.line(Q([(3, 33), (40, 23)]), fill=BLACK)
    return im


def small():
    """15x15 fuer Werkzeugleisten"""
    im = Image.new('P', (15, 15), T)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 13), (8, 1), (11, 3), (10, 9)], fill=WHITE, outline=BLACK)
    d.polygon([(0, 13), (10, 9), (14, 9), (13, 12)], fill=LCYAN, outline=BLACK)
    return im


def data(im):
    """je Zeile: Maske (1 Bit), dann Farben (4 Bit)"""
    W, H = im.size
    out = []
    for y in range(H):
        row = [im.getpixel((x, y)) for x in range(W)]
        for x in range(0, W, 8):
            out.append(sum(0x80 >> k for k in range(8) if x + k < W and row[x + k] != T))
        row = [0 if v == T else v for v in row] + [0]
        out += [(row[x] << 4) | row[x + 1] for x in range(0, W, 2)]
    return out


SIZES = [('PLargeIconMoniker', 'large', 'icon', plane(64, 40)),
         ('PSmallIconMoniker', 'standard', 'icon', plane(48, 30)),
         ('PTinyIconMoniker', 'tiny', 'icon', plane(32, 20)),
         ('PMiniIconMoniker', 'tiny', 'tool', small())]
txt = '/* Erzeugt von tools/make_icon.py - Papierflieger im Flug */\n\n'
for name, size, style, im in SIZES:
    dat, (W, H) = data(im), im.size
    txt += ('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n'
            '    color = color4;\n    cachedSize = %d, %d;\n    gstring {\n'
            '\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
            % (name, size, style, W, H, len(dat) + 6, W, H))
    txt += ',\n'.join('\t' + ', '.join('0x%02x' % v for v in dat[i:i + 16]) for i in range(0, len(dat), 16))
    txt += ',\n\tGSEndString()\n    }\n}\n\n'
open(os.path.join(here, '..', 'Papierflieger', 'picon.goh'), 'w').write(txt)


def rgb(im, bg, z):
    o = Image.new('RGB', im.size, bg)
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y)) != T:
                o.putpixel((x, y), GEOS[im.getpixel((x, y))])
    return o.resize((im.width * z, im.height * z), Image.NEAREST)


big = SIZES[0][3]
pcx = Image.new('P', big.size)
pcx.putpalette(sum(map(list, GEOS), []) + [0] * 720)
pcx.putdata([15 if v == T else v for v in big.getdata()])
pcx.save(os.path.join(here, '..', 'icon', 'papierflieger-64x40.pcx'))
prev = Image.new('RGB', (680, 180), (170, 170, 170))
x = 10
for _, _, _, im in SIZES:
    prev.paste(rgb(im, (170, 170, 170), 4), (x, 10)); x += im.width * 4 + 15
prev.save(os.path.join(here, '..', 'icon', 'vorschau.png'))
