"""Faltsimulator fuer Papierflieger.

Das Blatt ist ein Stapel von Teilflaechen (Facet), unten beginnend. Jede
Teilflaeche kennt ihre Lage auf dem ungefalteten Blatt (poly) und die
Bewegung vom Blatt in die gefaltete Lage (A). Eine Faltung spiegelt alles
auf einer Seite der Faltlinie und legt es oben (Talfalte) oder unten
(Bergfalte) auf den Stapel.

Nach jeder Faltung wird geprueft:
  - kein Riss: benachbarte Teile treffen sich noch an ihrer Kante
  - keine Durchdringung: zwischen zwei verbundenen Lagen liegt nichts,
    das ueber die gemeinsame Kante hinausragt

Masse in mm; x = 0 ist die Mittellinie, y zeigt zur Nase.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union

EPS = 1e-6
BIG = 2000.0


def reflect(p, q):
    """Spiegelung an der Geraden durch p und q als 2x3-Matrix"""
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    R = 2 * np.outer(d, d) - np.eye(2)
    return np.column_stack([R, p - R @ p])


def mul(A, B):
    return np.column_stack([A[:, :2] @ B[:, :2], A[:, :2] @ B[:, 2] + A[:, 2]])


def inv(A):
    R = np.linalg.inv(A[:, :2])
    return np.column_stack([R, -R @ A[:, 2]])


def app(A, pts):
    return [tuple(A[:, :2] @ np.array(p, float) + A[:, 2]) for p in pts]


ID = np.array([[1., 0, 0], [0, 1, 0]])


def half_plane(p, q, side):
    """grosses Viereck auf der Seite der Geraden pq, auf der side liegt"""
    p, q, s = (np.array(v, float) for v in (p, q, side))
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([-d[1], d[0]])
    if n @ (s - p) < 0:
        n = -n
    a, b = p - d * BIG, p + d * BIG
    return Polygon([a, b, b + n * BIG, a + n * BIG])


def polys(g):
    """alle echten Flaechen eines Shapely-Ergebnisses"""
    if g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g] if g.area > 0.3 else []
    return [q for h in getattr(g, 'geoms', []) for q in polys(h)]


def segs(g):
    if g.is_empty:
        return []
    if g.geom_type == 'LineString':
        return [g] if g.length > 0.5 else []
    return [q for h in getattr(g, 'geoms', []) for q in segs(h)]


class Facet:
    def __init__(self, poly, A=ID, up=True, half=0, loose=0):
        self.poly, self.A, self.up, self.half, self.loose = poly, A, up, half, loose

    def flat(self):
        return Polygon(app(self.A, list(self.poly.exterior.coords)[:-1]))

    def part(self, flatpoly):
        """Teil, dessen gefaltete Lage flatpoly ist"""
        pts = app(inv(self.A), list(flatpoly.exterior.coords)[:-1])
        return Facet(Polygon(pts), self.A, self.up, self.half, self.loose)

    def same(self, o):
        return self.up == o.up and self.loose == o.loose and np.abs(self.A - o.A).max() < 1e-3


class FoldError(Exception):
    pass


class Paper:
    def __init__(self, outline):
        self.sheet = Polygon(outline)
        self.f = [Facet(self.sheet)]
        self.creases = []       # Hilfsfalze (Blattlage)
        self.cuts = []          # Schnitte (Blattlage)
        self.pattern = []       # (Strecke auf dem Blatt, 'V'/'M'/'C'/'S', Schritt, loose)
        self.step = 0

    # ---------- Grundoperationen ----------
    def fold(self, p, q, side, valley=True, sel=None, tag=0):
        """alles auf der Seite side um die Gerade pq falten"""
        H = half_plane(p, q, side)
        n = np.array(q, float) - np.array(p, float)
        n = np.array([-n[1], n[0]])
        if n @ (np.array(side, float) - np.array(p, float)) > 0:
            n = -n
        K = half_plane(p, q, np.array(p, float) + n)
        R = reflect(p, q)
        stay, move = [], []
        for f in self.f:
            if sel and not sel(f):
                stay.append(f)
                continue
            fl = f.flat()
            a, b = polys(fl.intersection(H)), polys(fl.intersection(K))
            for g in b:
                stay.append(f.part(g))
            for g in a:
                m = f.part(g)
                m.A, m.up = mul(R, f.A), not f.up
                m.half = m.half * 10 + tag if tag else m.half
                move.append(m)
            if a and b:
                for s in segs(fl.intersection(self._long(p, q))):
                    self._note(f, s, 'V' if valley == f.up else 'M')
        if not move:
            raise FoldError('Faltung bewegt nichts')
        self.f = stay + move[::-1] if valley else move[::-1] + stay
        self.check()

    @staticmethod
    def _long(p, q):
        p, q = np.array(p, float), np.array(q, float)
        d = (q - p) / np.linalg.norm(q - p)
        return LineString([p - d * BIG, p + d * BIG])

    def _note(self, f, s, kind):
        t = LineString(app(inv(f.A), s.coords))
        self.pattern.append((t, kind, self.step, f.loose))

    def crease(self, p, q, sel=None):
        """falten und wieder oeffnen: nur die Falzlinie bleibt"""
        for f in self.f:
            if sel and not sel(f):
                continue
            for s in segs(f.flat().intersection(self._long(p, q))):
                self.creases.append(LineString(app(inv(f.A), s.coords)))
                self._note(f, s, 'C')

    def cut(self, p, q, sel=None):
        """Schnitt entlang der Strecke pq (nur fuer flache Blaetter)"""
        line = LineString([p, q])
        for f in self.f:
            if sel and not sel(f):
                continue
            for s in segs(f.flat().intersection(line)):
                self.cuts.append(LineString(app(inv(f.A), s.coords)))
                self._note(f, s, 'S')

    def turn(self):
        """Blatt wenden (links und rechts vertauscht)"""
        M = np.array([[-1., 0, 0], [0, 1, 0]])
        for f in self.f:
            f.A, f.up = mul(M, f.A), not f.up
        self.f.reverse()

    def rotate(self, deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        M = np.array([[c, -s, 0], [s, c, 0]])
        for f in self.f:
            f.A = mul(M, f.A)

    def collapse(self, parts):
        """mehrere Falze zugleich schliessen: fertige Lagen von unten nach
        oben als (Blattflaeche, Spiegelgeraden der Reihe nach)"""
        out = []
        for pts, mirrors in parts:
            A, up = ID, True
            for p, q in mirrors:
                A, up = mul(reflect(p, q), A), not up
            out.append(Facet(Polygon(pts), A, up))
        self.f = out
        self.check()

    # ---------- Pruefung ----------
    def check(self):
        tot = sum(f.poly.area for f in self.f if not f.loose)
        if abs(tot - self.sheet.area) > 5:
            raise FoldError('Flaeche fehlt: %.1f statt %.1f' % (tot, self.sheet.area))
        cuts = unary_union(self.cuts).buffer(0.05) if self.cuts else None
        flat = [f.flat() for f in self.f]
        for i, a in enumerate(self.f):
            for j in range(i + 1, len(self.f)):
                b = self.f[j]
                if a.loose != b.loose:
                    continue
                g = a.poly.buffer(0.01).intersection(b.poly.buffer(0.01))
                if g.is_empty or g.length < 2:
                    continue
                for s in segs(LineString(a.poly.exterior.coords).
                              intersection(b.poly.buffer(0.02))):
                    if s.length < 1 or (cuts and s.within(cuts)):
                        continue
                    if cuts:
                        s2 = segs(s.difference(cuts))
                        if not s2:
                            continue
                        s = max(s2, key=lambda t: t.length)
                    pa, pb = np.array(app(a.A, s.coords)), np.array(app(b.A, s.coords))
                    if np.abs(pa - pb).max() > 0.2:
                        raise FoldError('Riss (%.1f mm)' % np.abs(pa - pb).max())
                    seam = LineString(pa)
                    for k in range(i + 1, j):
                        hit = flat[k].buffer(-0.3).intersection(seam)
                        if not hit.is_empty and hit.length > 1:
                            raise FoldError('Durchdringung an der Kante, %.1f mm' % hit.length)

    # ---------- Zeichnen ----------
    def outline(self, sel=None):
        return unary_union([f.flat().buffer(0.01) for f in self.f if not sel or sel(f)])

    def visible(self, facets=None):
        """sichtbare Flaechen von oben: [(Vieleck, up, loose)] und Linien"""
        fs = self.f if facets is None else facets
        cover, vis = Polygon(), []
        for f in reversed(fs):
            fl = f.flat()
            v = fl.difference(cover.buffer(0.02)) if not cover.is_empty else fl
            cover = cover.union(fl)
            vis.append((f, v))
        vis.reverse()
        groups = []
        for f, v in vis:
            for g in groups:
                if g[0].same(f):
                    g[1].append(v)
                    break
            else:
                groups.append((f, [v]))
        out, lines, cuts = [], [], []
        for f, vs in groups:
            u = unary_union([v.buffer(0.03, join_style=2) for v in vs]).buffer(-0.03, join_style=2)
            for g in polys(u):
                out.append((g.simplify(0.1), f.up, f.loose))
        for src, dst in ((self.creases, lines), (self.cuts, cuts)):
            for f, v in vis:
                if v.is_empty:
                    continue
                for c in src:
                    c2 = c.intersection(f.poly.buffer(0.02))
                    for s in segs(c2):
                        t = LineString(app(f.A, s.coords)).intersection(v.buffer(0.02))
                        dst += segs(t)
        return out, dedup(lines), dedup(cuts)


def dedup(ls):
    out = []
    for l in ls:
        if not any(l.within(o.buffer(0.1)) for o in out):
            out = [o for o in out if not o.within(l.buffer(0.1))] + [l]
    return out
