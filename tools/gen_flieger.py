#!/usr/bin/env python3
"""Erzeugt Papierflieger/pdaten.goh aus flieger.py: je Flieger einen
Ressourcen-Block mit Texten, Schrittbildern und Faltvorlage.
Aufruf: python3 tools/gen_flieger.py      (braucht numpy und shapely)

Aufbau der Schrittbilder (word, Laengen in 1/10 mm, y nach unten):
  [Zahl der Schritte] [Anfang Schritt 1] [Anfang Schritt 2] ...
  Schritt: links oben rechts unten, danach Befehle bis 0
    1 farbe n  x y ...          Flaeche mit Rand
    2 stil  n  x y ...          Linienzug (Kante, Falz)
    3 stil  x1 y1 x2 y2 len ux uy   Falt- oder Schnittlinie
    4 stil  ux uy vx vy n x y ...   Pfeil; u = Richtung am Ende, v am Anfang
    5 x1 y1 x2 y2 mm            Mass
Richtungen sind Einheitsvektoren mal 1000.
Faltvorlage: [Zahl] dann je Linie  art schritt x1 y1 x2 y2 len ux uy
auf dem Blatt A4 hoch, Nullpunkt links oben.
"""
import math
import os
import sys
import numpy as np
from shapely.geometry import LineString, box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flieger import ALL
from falten import segs

here = os.path.dirname(os.path.abspath(__file__))
GEOS = {'ä': 0o212, 'ö': 0o232, 'ü': 0o237, 'Ä': 0o200, 'Ö': 0o205, 'Ü': 0o206, 'ß': 0o247}


def cstr(s):
    """C-Zeichenkette im GEOS-Zeichensatz, Umlaute als Oktalzahl"""
    out = ''
    for ch in s:
        if ch in GEOS:
            out += '\\%03o' % GEOS[ch]
        else:
            assert 32 <= ord(ch) < 127, (ch, s)
            out += '\\' + ch if ch in '"\\' else ch
    return out


def u(a, b):
    d = np.array(b, float) - np.array(a, float)
    n = np.linalg.norm(d) or 1
    return int(round(n)), int(round(d[0] / n * 1000)), int(round(d[1] / n * 1000))


def dm(p):
    return int(round(p[0] * 10)), int(round(-p[1] * 10))


def step_words(cmds):
    w, xs, ys = [], [], []

    def add(pts):
        q = [dm(p) for p in pts]
        xs.extend(p[0] for p in q); ys.extend(p[1] for p in q)
        return q
    for k in cmds:
        if k[0] == 'poly':
            q = add(k[2]); w += [1, k[1], len(q)] + [v for p in q for v in p]
        elif k[0] == 'line' and k[1] < 2:
            q = add(k[2]); w += [2, k[1], len(q)] + [v for p in q for v in p]
        elif k[0] == 'line':
            q = add(k[2]); w += [3, k[1], *q[0], *q[-1], *u(q[0], q[-1])]
        elif k[0] == 'arrow':
            q = add(k[2])
            w += [4, k[1], *u(q[-2], q[-1])[1:], *u(q[1], q[0])[1:], len(q)] + [v for p in q for v in p]
        elif k[0] == 'dim':
            q = add(k[1:3])
            if q[0][0] == q[1][0]:
                xs.append(q[0][0] + 260)            # Platz fuer die Zahl
            else:
                ys.append(q[0][1] + 110)
            w += [5, *q[0], *q[1], k[3]]
    assert all(-32000 < v < 32000 for v in w)
    return [min(xs), min(ys), max(xs), max(ys)] + w + [0]


KIND = {'C': 1, 'V': 2, 'M': 3, 'S': 4}


def template(p):
    """Falzlinien auf dem A4-Blatt (hoch), gleiche Stuecke zusammengefasst"""
    W, H = p.W, p.H
    if p.name == 'Tarnkappe':               # Blatt lag schraeg: zurueckdrehen
        ca, sa = 297 / math.hypot(210, 297), 210 / math.hypot(210, 297)

        def f(v):
            x, y = v[0] + p.W / 2, v[1]
            lang, kurz = x * ca + y * sa, -x * sa + y * ca  # kurz: -210 bis 0
            return (210 + kurz, lang)
    elif W > H and W > 200:                 # Querformat: um 90 Grad drehen
        def f(v):
            return (v[1], v[0] + W / 2)
    else:
        def f(v):
            return (v[0] + W / 2, H - v[1])
    items = []
    for s, kind, step, loose in p.P.pattern:
        if loose:
            continue
        a, b = f(s.coords[0]), f(s.coords[-1])
        items.append([LineString([a, b]), KIND[kind], step])
    # zusammenhaengende Stuecke derselben Art und Nummer verbinden
    done = []
    for l, k, st in items:
        merged = True
        while merged:
            merged = False
            for o in done:
                if o[1] == k and o[2] == st and l.distance(o[0]) < 0.6:
                    a, b = max(((x, y) for x in list(l.coords) + list(o[0].coords)
                                for y in list(l.coords) + list(o[0].coords)),
                               key=lambda t: math.dist(*t))
                    n = LineString([a, b])
                    if n.hausdorff_distance(l.union(o[0])) < 0.6 or \
                       (n.buffer(0.6).contains(l) and n.buffer(0.6).contains(o[0])):
                        l = n; done.remove(o); merged = True
                        break
        done.append([l, k, st])
    # Hilfsfalze weglassen, die spaeter ohnehin gefaltet werden
    rest = []
    for d in done:
        if d[1] == 1:
            l = d[0]
            for o in done:
                if o[1] != 1:
                    l = l.difference(o[0].buffer(0.6))
            rest += [[s, 1, d[2]] for s in segs(l) if s.length > 4]
        else:
            rest.append(d)
    # Umriss, wenn der Flieger nicht das ganze Blatt braucht
    if p.name in ('Spatz', 'Hubschrauber', 'Wirbler'):
        pw, ph = (H, W) if W > H and W > 200 else (W, H)
        for a, b in (((0, ph), (pw, ph)), ((pw, 0), (pw, ph))):
            rest.append([LineString([a, b]), 4, 1])
    page = box(-0.5, -0.5, 210.5, 297.5)
    w = [len(rest)]
    for l, k, st in rest:
        assert page.contains(l), (p.name, l.wkt)
        a, b = [(int(round(x * 10)), int(round(y * 10))) for x, y in (l.coords[0], l.coords[-1])]
        w += [k, st, *a, *b, *u(a, b)]
    return w


def words(name, w):
    s = '@chunk sword %s[] = {\n' % name
    for i in range(0, len(w), 12):
        s += '    ' + ', '.join(map(str, w[i:i + 12])) + (',' if i + 12 < len(w) else '') + '\n'
    return s + '};\n'


def main():
    n = len(ALL)
    o = ['/* Erzeugt von tools/gen_flieger.py aus tools/flieger.py - nicht von Hand\n'
         ' * aendern. Aufbau der Zahlenlisten: siehe gen_flieger.py und pbild.goh.\n'
         ' * Texte: Name|Papier|Beschreibung|Wurf|Schritt 1|Schritt 2|... */\n']
    o.append('#define NUM_PLANES   %d\n#define MAX_STEPS    %d\n' % (n, max(len(p.steps) for p in ALL)))
    total = 0
    for i, p in enumerate(ALL):
        throw = p.throw
        b = p.balance()
        if b and b[0] < -7 and 'klammer' not in throw:
            throw += ' Eine Büroklammer an der Nase hilft.'
        st = [step_words(c) for _, c in p.steps]
        ofs, pos = [], 1 + len(st)
        for s in st:
            ofs.append(pos); pos += len(s)
        W = [len(st)] + ofs + [v for s in st for v in s]
        L = template(p)
        total += 2 * (len(W) + len(L))
        assert 2 * len(W) < 9000, (p.name, len(W))
        o.append('@start Plan%d, data;       /* %s */' % (i, cstr(p.name).replace('\\', '#')))
        t = [p.name, p.sheet, p.about, throw] + [x for x, _ in p.steps]
        assert not any('|' in x for x in t) and max(map(len, t)) < 118, max(t, key=len)
        o.append('@chunk char T%d[] =\n' % i + '\n'.join('    "%s"' % cstr(x + ('|' if k < len(t) - 1 else ''))
                                                     for k, x in enumerate(t)) + ';')
        o.append(words('W%d' % i, W) + words('L%d' % i, L) + '@end Plan%d;\n' % i)
        print('%-18s %5d Bytes Bilder, %3d Linien' % (p.name, 2 * len(W), L[0]))
    o.append('/* kleine Bilder und Namen fuer die Uebersicht */\n@start Thumbs, data;')
    for i, p in enumerate(ALL):
        o.append(words('V%d' % i, step_words(p.final)))
    o.append('@chunk char StrNamen[] =\n' + '\n'.join('    "%s"' % cstr(p.name + ('|' if i < n - 1 else ''))
                                                      for i, p in enumerate(ALL)) + ';')
    o.append('@end Thumbs;\n')
    for nm, pre in (('planText', 'T'), ('planPics', 'W'), ('planFold', 'L'), ('planView', 'V')):
        o.append('static const optr %s[NUM_PLANES] = {\n    ' % nm +
                 ', '.join('@%s%d' % (pre, i) + (',\n   ' if i % 8 == 7 and i < n - 1 else '')
                           for i in range(n)).replace(',\n   ,', ',\n   ') + '\n};')
    o.append('static const byte planKind[NUM_PLANES] = { %s };' % ', '.join(str(p.kind) for p in ALL))
    o.append('static const byte planStars[NUM_PLANES] = { %s };' % ', '.join(str(p.stars) for p in ALL))
    o.append('static const byte planSteps[NUM_PLANES] = { %s };' % ', '.join(str(len(p.steps)) for p in ALL))
    txt = '\n'.join(o) + '\n'
    open(os.path.join(here, '..', 'Papierflieger', 'pdaten.goh'), 'w').write(txt)
    print(n, 'Flieger,', total, 'Bytes')


if __name__ == '__main__':
    main()
