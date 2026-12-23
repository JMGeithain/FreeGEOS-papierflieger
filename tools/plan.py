"""Baukasten fuer Faltanleitungen: Schritte = Text + Handlungen.

Aus jedem Schritt entsteht eine Zeichnung des Zustands VOR der Handlung mit
Faltlinien und Pfeilen. Das letzte Bild ist der fertige Flieger, schraeg von
vorn gesehen, aus denselben Falzen raeumlich aufgestellt.

Zeichenbefehle (Punkte in mm, y nach oben):
  ('poly', fill, pts)  0 weiss 1 farbig 2 weiss schattig 3 farbig schattig 4 Streifen
  ('line', stil, pts)  0 Kante 1 Falz 2 Talfalte 3 Bergfalte 4 Schnitt
  ('arrow', stil, pts) 0 nach vorn 1 nach hinten 2 falten und oeffnen 3 wenden
  ('dim', p, q, mm)    Mass
"""
import math
import copy
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from falten import (Paper, Facet, FoldError, reflect, app, half_plane, polys, segs, inv, ID)


# ---------- Handlungen ----------
class Fold:
    def __init__(self, p, q, side, valley=True, sel=None, arrow=True, show=True):
        self.p, self.q, self.side = p, q, side
        self.valley, self.sel, self.arrow, self.show = valley, sel, arrow, show

    def mirror(self):
        m = copy.copy(self)
        m.p, m.q, m.side = [(-v[0], v[1]) for v in (self.p, self.q, self.side)]
        if self.sel:
            m.sel = lambda f, s=self.sel: s(Mir(f))
        return m

    def decor(self, P):
        return foldmarks(P, self.p, self.q, self.side, self.valley, self.sel, self.arrow) if self.show else []

    def run(self, P):
        P.fold(self.p, self.q, self.side, self.valley, self.sel)


class Mir:
    """gespiegelter Blick auf eine Teilflaeche, fuer sel-Funktionen"""
    def __init__(self, f):
        self.f = f

    @property
    def c(self):
        return cen(self.f, -1)

    @property
    def s(self):
        x, y = scen(self.f)
        return -x, y


def cen(f, k=1):
    c = f.flat().centroid
    return k * c.x, c.y


def scen(f):
    c = f.poly.centroid
    return c.x, c.y


Facet.c = property(cen)
Facet.s = property(scen)


def both(a):
    return [a, a.mirror()]


class Crease:
    def __init__(self, p, q, arrow=None):
        self.p, self.q, self.arrow = p, q, arrow

    def mirror(self):
        return Crease((-self.p[0], self.p[1]), (-self.q[0], self.q[1]), self.arrow)

    def decor(self, P):
        side = np.array(self.p, float) + np.array([self.p[1] - self.q[1], self.q[0] - self.p[0]])
        return foldmarks(P, self.p, self.q, self.arrow or tuple(side), True, None, self.arrow or True, 2)

    def run(self, P):
        P.crease(self.p, self.q)


class Cut:
    def __init__(self, p, q):
        self.p, self.q = p, q

    def mirror(self):
        return Cut((-self.p[0], self.p[1]), (-self.q[0], self.q[1]))

    def decor(self, P):
        return [('line', 4, [self.p, self.q])]

    def run(self, P):
        P.cut(self.p, self.q)


class Turn:
    def decor(self, P):
        x0, y0, x1, y1 = P.outline().bounds
        w = min(60, (x1 - x0) * 0.35)
        c = (x0 + x1) / 2
        return [('arrow', 3, [(c - w * math.cos(t), y0 - 6 - 16 * math.sin(t))
                              for t in np.linspace(0.25, math.pi - 0.25, 9)])]

    def run(self, P):
        P.turn()


class Mark:
    """nur Zeichnung"""
    def __init__(self, *cmds):
        self.cmds = list(cmds)

    def decor(self, P):
        return self.cmds

    def run(self, P):
        pass


class Do:
    """nur Wirkung, optional mit Zeichnung"""
    def __init__(self, fn, *cmds):
        self.fn, self.cmds = fn, list(cmds)

    def decor(self, P):
        return self.cmds

    def run(self, P):
        self.fn(P)


class Half:
    """laengs falten, danach liegt der Rumpfruecken unten, Nase links"""
    def __init__(self, valley=True):
        self.valley = valley

    def decor(self, P):
        return foldmarks(P, (0, 0), (0, 10), (-10, 0), self.valley, None, True)

    def run(self, P):
        P.pre = copy.deepcopy(P.f)
        P.valley = self.valley
        for f in P.f:
            f.half = 1
        P.fold((0, 0), (0, 10), (-10, 0), self.valley, None, 1)
        P.top = P.f[-1].half
        P.rotate(90)


def rot(pt):                                    # (Hoehe, Laenge) -> Lage nach Half
    return (-pt[1], pt[0])


class Wing:
    """Fluegel an der Linie a-b (Hoehe ueber dem Rumpfruecken, y) umlegen"""
    def __init__(self, a, b, dim=None):
        self.a, self.b, self.dim = a, b, dim

    def line(self):
        return rot(self.a), rot(self.b)

    def decor(self, P):
        p, q = self.line()
        r = foldmarks(P, p, q, (p[0], 9999), True, lambda f: f.half == P.top, True)
        if self.dim:                            # Mass am Heck
            x1 = P.outline().bounds[2]
            r.append(('dim', (x1 + 10, 0), (x1 + 10, self.dim), self.dim))
        return r

    def run(self, P):
        P.L1 = (self.a, self.b)
        p, q = self.line()
        top = P.top
        P.fold(p, q, (p[0], 9999), True, lambda f: f.half == top, 2)
        P.fold(p, q, (p[0], 9999), False, lambda f: f.half != top and f.half % 10 != 2, 2)


class Tips:
    """Fluegelspitzen an der Linie a-b (Lage vor dem Umlegen der Fluegel)"""
    def __init__(self, a, b, deg=80, up=True):
        self.a, self.b, self.deg, self.up = a, b, deg, up

    def lines(self, P):
        R = reflect(rot(P.L1[0]), rot(P.L1[1]))
        return app(R, [rot(self.a), rot(self.b)])

    def side(self, P):
        R = reflect(rot(P.L1[0]), rot(P.L1[1]))
        return app(R, [(rot(self.a)[0], 9999)])[0]

    def decor(self, P):
        p, q = self.lines(P)
        return foldmarks(P, p, q, self.side(P), True,
                         lambda f: f.half == P.top * 10 + 2, True, None if self.up else 2)

    def run(self, P):
        P.L2 = (self.a, self.b)
        P.tipdeg = self.deg if self.up else -self.deg
        p, q = self.lines(P)
        s, t = self.side(P), P.top * 10 + 2
        if not self.up:                         # nur eine Falz, Fluegel bleibt offen
            P.crease(p, q, lambda f: f.half % 10 == 2)
            return
        P.fold(p, q, s, self.up, lambda f: f.half == t, 3)
        P.fold(p, q, s, not self.up, lambda f: f.half % 10 == 2 and f.half != t, 3)


# ---------- Faltlinie und Pfeil ----------
def curve(a, b, bulge=0.22, up=True):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.array([-d[1], d[0]])
    if (n[1] < 0) == up and abs(n[1]) > 1e-6:
        n = -n
    c = (a + b) / 2 + n * bulge * 2
    return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b) for t in np.linspace(0, 1, 9)]


def foldmarks(P, p, q, side, valley, sel, arrow, style=None):
    out = P.outline(sel)
    r = []
    for s in segs(out.intersection(P._long(p, q))):
        a, b = np.array(s.coords[0]), np.array(s.coords[-1])
        d = (b - a) / np.linalg.norm(b - a) * 5
        r.append(('line', 2 if valley else 3, [tuple(a - d), tuple(b + d)]))
    if arrow:
        mv = out.intersection(half_plane(p, q, side))
        L = P._long(p, q)
        if arrow is True:
            pts = [pt for g in polys(mv) for pt in list(g.exterior.coords)[:-1]]
            far = max(L.distance(Point(v)) for v in pts)
            best = np.mean([v for v in pts if L.distance(Point(v)) > far - 0.5], axis=0)
        else:
            best = np.array(arrow, float)
        to = np.array(app(reflect(p, q), [tuple(best)])[0])
        L0 = np.linalg.norm(to - best)
        x0, y0, x1, y1 = P.outline().bounds
        Lmin = 0.17 * max(x1 - x0, y1 - y0)
        if L0 < Lmin:                           # kurze Pfeile lesbar verlaengern
            m, d = (best + to) / 2, (to - best) / max(L0, 1e-6)
            best, to = m - d * Lmin / 2, m + d * Lmin / 2
        a, b = best + (to - best) * 0.06, best + (to - best) * 0.94
        st = style if style is not None else (0 if valley else 1)
        r.append(('arrow', st, curve(a, b)))
    return r


# ---------- Bauplan ----------
A4 = ('A4 hoch', 210, 297)
A4Q = ('A4 quer', 297, 210)
A5 = ('A5 hoch', 148, 210)


class Plan:
    def __init__(self, name, kind, stars, sheet, about, throw, outline=None):
        self.name, self.kind, self.stars, self.about, self.throw = name, kind, stars, about, throw
        self.sheet, self.W, self.H = sheet
        w = self.W / 2
        self.P = Paper(outline or [(-w, 0), (w, 0), (w, self.H), (-w, self.H)])
        self.steps = []                 # (Text, Befehle)
        self.view = None                # eigenes Schlussbild
        self.marks3 = []                # Linien auf dem Blatt fuers Schlussbild

    def step(self, text, *acts):
        P = self.P
        P.step = len(self.steps) + 1
        flat = []
        for a in acts:
            flat += a if isinstance(a, list) else [a]
        cmds = picture(P)
        for a in flat:
            cmds += a.decor(P)
        try:
            for a in flat:
                a.run(P)
        except FoldError as e:
            raise FoldError('%s, Schritt %d: %s' % (self.name, P.step, e))
        self.steps.append((text, cmds))
        return self

    def finish(self, text):
        self.final = self.view if self.view else view3d(self.P, self.marks3)
        self.steps.append((text, self.final))
        return self

    def balance(self):
        """Schwerpunkt und Neutralpunkt (25 % der mittleren Fluegeltiefe),
        Abstand in % der Tiefe; positiv = stabil, Schwerpunkt vorn"""
        P = self.P
        if not getattr(P, 'pre', None):
            return None
        m = sum(f.poly.area for f in P.pre)
        cg = sum(f.poly.area * f.flat().centroid.y for f in P.pre) / m
        u = unary_union([Polygon(outer(g, P)).buffer(0) for f in P.pre for g in halves(f)])
        x0, y0, x1, y1 = u.bounds
        S = Sc = Sx = 0
        for x in np.arange(x0 + 0.5, x1, 1.0):
            seg = u.intersection(LineString([(x, -999), (x, 999)]))
            if seg.is_empty:
                continue
            a, b = seg.bounds[1], seg.bounds[3]
            c = b - a
            S += c; Sc += c * c; Sx += c * (b - c / 4)
        mac = Sc / S
        return (cg - Sx / S) / mac * 100, (x1 - x0) ** 2 / S, cg


def halves(f):
    for side in (-1, 1):
        for g in polys(f.flat().intersection(half_plane((0, 0), (0, 1), (side, 0)))):
            yield g


def outer(g, P):
    """Draufsicht: Fluegel waagerecht ausgeklappt (naeherungsweise)"""
    pts = []
    for x, y in list(g.exterior.coords)[:-1]:
        X, Y, Z = to3d(P, abs(x), y, dihedral=0)
        pts.append((math.copysign(X, x) if X > 1e-9 else 0, Y))
    return pts


def picture(P):
    vis, lines, cuts = P.visible()
    cmds = []
    for g, up, loose in vis:
        cmds.append(('poly', 4 if loose else (0 if up else 1), list(g.exterior.coords)[:-1]))
        for h in g.interiors:
            cmds.append(('line', 0, list(h.coords)))
    cmds += [('line', 1, list(s.coords)) for s in lines]
    cmds += [('line', 0, list(s.coords)) for s in cuts]
    return cmds


# ---------- raeumliche Ansicht ----------
def rodr(pt, a, b, ang):
    """Punkt um die Achse a->b drehen"""
    pt, a, b = (np.array(v, float) for v in (pt, a, b))
    k = (b - a) / np.linalg.norm(b - a)
    v = pt - a
    c, s = math.cos(ang), math.sin(ang)
    return a + v * c + np.cross(k, v) * s + k * (k @ v) * (1 - c)


def beyond(L, h, t):
    """liegt (h, t) aussen (oberhalb) der Linie L?"""
    (h1, t1), (h2, t2) = L
    if abs(t2 - t1) < 1e-9:
        return False
    return h - (h1 + (h2 - h1) * (t - t1) / (t2 - t1)) > 1e-6


def to3d(P, h, t, dihedral=8.0):
    """(Hoehe, Laenge) im gefalteten Zustand -> X aussen, Y vorn, Z oben,
    rechte Haelfte. Rumpf senkrecht, Fluegel waagerecht plus V-Stellung."""
    p = np.array([0.0, t, h])
    L1 = getattr(P, 'L1', None)
    L2 = getattr(P, 'L2', None)
    if L1 and beyond(L1, h, t):
        a, b = L1 if L1[0][1] < L1[1][1] else (L1[1], L1[0])    # Achse nach vorn
        if L2 and beyond(L2, h, t):
            c, d = L2 if L2[0][1] < L2[1][1] else (L2[1], L2[0])
            p = rodr(p, (0, c[1], c[0]), (0, d[1], d[0]), -math.radians(P.tipdeg))
        p = rodr(p, (0, a[1], a[0]), (0, b[1], b[0]), math.radians(90 - dihedral))
    return p


AZ, EL = math.radians(38), math.radians(32)


def project(v):
    """Schraegbild: Nase nach links vorn"""
    X, Y, Z = v
    sx = -Y * math.cos(AZ) + X * math.sin(AZ)
    depth = Y * math.sin(AZ) + X * math.cos(AZ)     # zum Betrachter hin
    return (sx, Z * math.cos(EL) - depth * math.sin(EL))


def view3d(P, marks=()):
    """Teile in Zeichenreihenfolge: hinterer Fluegel mit Spitze, Rumpf,
    vorderer Fluegel mit Spitze. Je Teil zaehlen nur sichtbare Lagen."""
    L1, L2 = P.L1, getattr(P, 'L2', None)

    def region(L, s):
        a, b = ((s * L[0][0], L[0][1]), (s * L[1][0], L[1][1]))
        return half_plane(a, b, (s * 5000, 0))

    cmds = []
    topfirst = P.valley                 # Talfalte: Vorderseite des Stapels oben
    for part in ('keel-', 'tip-', 'wing-', 'keel+', 'wing+', 'tip+'):
        s = 1 if part[-1] == '+' else -1
        kind = part[:-1]
        if kind == 'tip' and not L2:
            continue
        reg = half_plane((0, 0), (0, 1), (s, 0))
        if kind == 'keel':
            reg = reg.difference(region(L1, s))
        else:
            reg = reg.intersection(region(L1, s))
            if L2:
                r2 = region(L2, s)
                reg = reg.intersection(r2) if kind == 'tip' else reg.difference(r2)
        # von welcher Seite schaut man auf das Teil?
        inner = kind == 'wing' or (kind == 'tip' and s < 0) or (kind == 'keel' and s < 0)
        if kind == 'tip' and P.tipdeg < 60:
            inner = True
        fromtop = inner == topfirst
        stack = P.pre if fromtop else P.pre[::-1]
        fs = []
        for f in stack:
            for g in polys(f.flat().intersection(reg)):
                fs.append(f.part(g))
        Q = Paper([(0, 0), (1, 0), (1, 1)])
        Q.f, Q.creases, Q.cuts = fs, [], list(marks)
        vis, _, cuts = Q.visible()
        shade = 0 if kind == 'wing' else 2
        for g, up, loose in vis:
            seen_up = up if fromtop else not up
            pts = [project(np.array([s, 1, 1]) * to3d(P, max(abs(x), 0), y) + spread(P, kind, s, x))
                   for x, y in eps_in(g, reg)]
            cmds.append(('poly', 4 if loose else (0 if seen_up else 1) + shade, pts))
        if kind == 'wing':
            for c in cuts:
                cmds.append(('line', 0, [project(np.array([s, 1, 1]) * to3d(P, abs(x), y))
                                         for x, y in c.coords]))
    return cmds


def spread(P, kind, s, x):
    return 0


def eps_in(g, reg):
    """Punkte minimal ins Teil ziehen, damit to3d sie dem richtigen Teil
    zuordnet"""
    c = g.representative_point()
    return [(x + (c.x - x) * 1e-4, y + (c.y - y) * 1e-4) for x, y in list(g.exterior.coords)[:-1]]
