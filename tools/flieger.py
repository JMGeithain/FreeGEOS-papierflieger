"""Alle Papierflieger: Masse, Falze und Texte. Neue Flieger hier anhaengen.

Lage: x = 0 ist die Mitte, y nach oben zur Nase, Blatt von y = 0 bis H.
Half() klappt laengs zusammen; danach gibt Wing(a, b) die Fluegelfalz als
(Hoehe ueber dem Rumpfruecken, y) an.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from plan import *
from falten import reflect, app, Facet, ID

T = lambda g: math.tan(math.radians(g))

# Arten (Reihenfolge wie StrArten im Programm)
WEIT, GLEIT, KUNST, SPASS = 0, 1, 2, 3
ALL = []


def plan(*a, **k):
    p = Plan(*a, **k)
    ALL.append(p)
    return p


MITTE = 'Blatt längs in der Mitte falten und wieder öffnen.'
ECKEN = 'Die beiden oberen Ecken zur Mittellinie falten.'


def mitte(p, text=MITTE):
    return p.step(text, Crease((0, 0), (0, p.H)))


def ecken(p, top=None, text=ECKEN):
    top = p.H if top is None else top
    return p.step(text, both(Fold((0, top), (10, top - 10), (10, top))))


def spitz(p, deg, top, text):
    """Kante, die schraeg von der Nase kommt, an die Mittellinie falten;
    deg = Winkel der neuen Falz zur Mitte"""
    return p.step(text, both(Fold((0, top), (10 * T(deg), top - 10), (300, 0.0))))


def quer(p, y, text, valley=True, **k):
    """alles oberhalb y nach unten falten"""
    return p.step(text, Fold((0, y), (10, y), (0, y + 10), valley, **k))


# ---------------------------------------------------------------- 1
p = plan('Klassischer Pfeil', WEIT, 1, A4,
         'Der Flieger, den fast jeder kennt. Schlank, schnell und in zwei Minuten gefaltet.',
         'Am Rumpf vorn anfassen und kräftig, leicht nach oben werfen.')
mitte(p); ecken(p)
spitz(p, 22.5, 297, 'Die schrägen Kanten noch einmal zur Mittellinie falten.')
p.step('Längs zusammenklappen, die gefalteten Kanten liegen innen.', Half())
p.step('Flügel falten: obere Kante auf den Rumpfrücken legen. Rückseite genauso.',
       Wing((0, 297), (10 * T(11.25), 287)))
p.finish('Flügel waagerecht stellen. Fertig!')

# ---------------------------------------------------------------- 2
p = plan('Einfacher Gleiter', GLEIT, 1, A4,
         'Der einfachste Flieger mit großen Flügeln. Gut für den ersten Versuch.',
         'Sanft und waagerecht werfen. Eine Büroklammer an der Nase macht ihn ruhiger.')
mitte(p); ecken(p)
p.step('Längs zusammenklappen, die Ecken liegen innen.', Half())
p.step('Flügel 25 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((25, 0), (25, 297), 25))
p.finish('Flügel waagerecht stellen. Büroklammer vorn an den Rumpf stecken.')

# ---------------------------------------------------------------- 3
def schloss(p):
    mitte(p); ecken(p)
    quer(p, 192, 'Die Spitze an der Unterkante des Dreiecks nach unten falten.')
    q = np.array([18.0952, 192.0])
    p.step('Die oberen Ecken zur Mitte falten. Sie treffen sich 20 mm über der Spitze.',
           both(Fold(tuple(q), (52.5, 149.5), (105, 192))))
    p.step('Die kleine Spitze nach oben falten. Sie hält die Ecken fest.',
           Fold((0, 103.4), (10, 103.4), (0, 90), True, lambda f: f.s[1] > 192))


p = plan('Nasenschloss', GLEIT, 2, A4,
         'Ein kleines Dreieck verriegelt die Nase. Dieser Gleiter hält gut zusammen und segelt weit.',
         'Mit mittlerer Kraft waagerecht werfen.')
schloss(p)
p.step('Längs nach hinten zusammenklappen, das kleine Dreieck bleibt außen.', Half(False))
p.step('Flügel 25 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((25, 0), (25, 297), 25))
p.finish('Flügel mit leichter V-Stellung ausrichten. Fertig!')

# ---------------------------------------------------------------- 4
p = plan('Bulldogge', WEIT, 2, A4,
         'Kurz, breit und kräftig. Die umgelegte Nase bringt Gewicht nach vorn.',
         'Mit Schwung geradeaus werfen, auch draußen.')
mitte(p); ecken(p)
p.step('Das Blatt wenden.', Turn())
spitz(p, 22.5, 297, 'Die schrägen Kanten zur Mittellinie falten.')
quer(p, 227, 'Die Spitze 70 mm weit nach unten falten.')
p.step('Längs nach hinten zusammenklappen, die Spitze bleibt außen.', Half(False))
p.step('Flügel 22 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((22, 0), (22, 297), 22))
p.finish('Flügel waagerecht stellen. Fertig!')

# ---------------------------------------------------------------- 5
p = plan('Nadel', WEIT, 2, A4,
         'Dreimal zur Mitte gefaltet: Der schmalste und schnellste Flieger der Sammlung.',
         'Sehr kräftig werfen. Nicht auf Menschen zielen, die Spitze ist hart!')
mitte(p); ecken(p)
spitz(p, 22.5, 297, 'Die schrägen Kanten zur Mittellinie falten.')
spitz(p, 11.25, 297, 'Die langen Kanten ein drittes Mal zur Mittellinie falten.')
p.step('Längs zusammenklappen, alle Kanten liegen innen.', Half())
p.step('Flügel falten: vorn an der Nase beginnen, hinten 18 mm Rumpf stehen lassen. Rückseite genauso.',
       Wing((18, 0), (3, 297), 18))
p.finish('Flügel waagerecht stellen. Fertig!')

# ---------------------------------------------------------------- 6
p = plan('Mops', KUNST, 1, A4,
         'Die stumpfe Nase macht ihn unempfindlich. Er übersteht auch harte Landungen.',
         'Locker werfen. Für Loopings steil nach oben.')
mitte(p); ecken(p)
quer(p, 192, 'Die Spitze an der Unterkante des Dreiecks nach unten falten.')
quer(p, 170, 'Die neue Oberkante 22 mm umfalten.')
quer(p, 148, 'Noch einmal 22 mm umfalten und fest glattstreichen.')
p.step('Längs nach hinten zusammenklappen, die Spitze bleibt außen.', Half(False))
p.step('Flügel 28 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((28, 0), (28, 297), 28))
p.step('An beiden Flügeln 18 mm Rand nach oben falten.', Tips((87, 0), (87, 297)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 7
p = plan('Falke', GLEIT, 3, A4,
         'Wie das Nasenschloss, aber mit schräger Flügelfalz und hochgestellten Flügelspitzen.',
         'Mit mittlerer Kraft werfen. Er hält gut die Richtung.')
schloss(p)
p.step('Längs nach hinten zusammenklappen, das kleine Dreieck bleibt außen.', Half(False))
p.step('Flügel schräg falten: an der Nase 12 mm, am Heck 32 mm Rumpf stehen lassen. Rückseite genauso.',
       Wing((32, 0), (12, 192), 32))
p.step('An beiden Flügeln 20 mm Rand nach oben falten.', Tips((85, 0), (85, 192)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 8
p = plan('Rochen', GLEIT, 2, A4Q,
         'Ein Nurflügler: Die Vorderkante wird aufgerollt und bringt das Gewicht nach vorn.',
         'Nur sanft anschieben, nicht werfen.')
mitte(p, 'Blatt quer legen, in der Mitte falten und wieder öffnen.')
quer(p, 188, 'Den oberen Rand 22 mm breit nach unten falten.')
quer(p, 166, 'Den Streifen noch einmal umfalten.')
quer(p, 144, 'Den Streifen ein drittes Mal umfalten und fest glattstreichen.')
p.step('Den Streifen noch zweimal umfalten, insgesamt fünfmal.',
       Fold((0, 122), (10, 122), (0, 132)),
       Fold((0, 100), (10, 100), (0, 110), show=False))
p.step('In der Mitte nach hinten zusammenklappen, der Streifen bleibt außen.', Half(False))
p.step('Flügel 18 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((18, 0), (18, 210), 18))
p.step('An beiden Flügeln 20 mm Rand nach oben falten.', Tips((128.5, 0), (128.5, 210)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 9
p = plan('Albatros', GLEIT, 2, A4Q,
         'Große Spannweite aus quer liegendem Papier. Ein ruhiger Segler für lange Räume.',
         'Sanft und leicht nach unten loslassen.')
mitte(p, 'Blatt quer legen, in der Mitte falten und wieder öffnen.'); ecken(p)
quer(p, 120, 'Die Spitze nach unten falten, bis sie 30 mm über der Unterkante liegt.')
quer(p, 98, 'Die neue Oberkante noch einmal 22 mm umfalten.')
p.step('In der Mitte nach hinten zusammenklappen.', Half(False))
p.step('Flügel 20 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((20, 0), (20, 210), 20))
p.step('An beiden Flügeln 20 mm Rand nach oben falten.', Tips((128.5, 0), (128.5, 210)))
p.finish('Flügel mit leichter V-Stellung ausrichten. Fertig!')

# ---------------------------------------------------------------- 10
p = plan('Delta', WEIT, 1, A4Q,
         'Der klassische Pfeil aus quer liegendem Papier: kürzer, breiter und wendiger.',
         'Zügig und gerade werfen.')
mitte(p, 'Blatt quer legen, in der Mitte falten und wieder öffnen.'); ecken(p)
spitz(p, 22.5, 210, 'Die schrägen Kanten noch einmal zur Mittellinie falten.')
quer(p, 170, 'Die Spitze 40 mm nach unten falten.')
p.step('In der Mitte zusammenklappen, die gefalteten Kanten liegen innen.', Half())
p.step('Flügel falten: an der Nase 5 mm, am Heck 25 mm Rumpf stehen lassen. Rückseite genauso.',
       Wing((25, 0), (5, 170), 25))
p.finish('Flügel waagerecht stellen. Fertig!')


# ---------------------------------------------------------------- 11, 12
def kreuz(p, H, w, extra=()):
    """Kreuzfalz und Zusammenschieben zum Dreieck ("Wasserbombe");
    oberes Quadrat 2w x 2w, Mittelpunkt (0, m)"""
    m = H - w
    p.step('Obere Ecken nacheinander schräg zur Gegenseite falten und wieder öffnen: Es entsteht ein Kreuz.',
           Crease((-w, H), (w, H - 2 * w), (w, H)), Crease((w, H), (-w, H - 2 * w), (-w, H)))
    p.step('Durch die Kreuzmitte waagerecht nach hinten falten und wieder öffnen.',
           Mark(*[('line', 3, [(-w - 5, m), (w + 5, m)])]),
           Do(lambda P: P.crease((-w, m), (w, m))))
    d1, d2 = ((0, m), (w, H)), ((0, m), (w, H - 2 * w))     # rechte Diagonalen
    e1, e2 = ((0, m), (-w, H)), ((0, m), (-w, H - 2 * w))
    base = [(0, m), (-w, H - 2 * w)] + ([(-w, 0), (w, 0)] if not getattr(p, 'tail', 0) else []) + [(w, H - 2 * w)]
    parts = [(base, []),
             ([(0, m), (w, H - 2 * w), (w, m)], [d2]),
             ([(0, m), (-w, H - 2 * w), (-w, m)], [e2]),
             ([(0, m), (w, m), (w, H)], [((0, m), (w, m)), d2]),
             ([(0, m), (-w, m), (-w, H)], [((0, m), (-w, m)), e2]),
             ([(0, m), (w, H), (-w, H)], [((-w, m), (w, m))])]

    def do(P):
        P.collapse(parts)
        for a, b, k in ((( 0, m), (w, H), 'V'), ((0, m), (-w, H), 'V'), ((0, m), (w, H - 2 * w), 'V'),
                        ((0, m), (-w, H - 2 * w), 'V'), ((-w, m), (w, m), 'M')):
            P.pattern.append((LineString([a, b]), k, P.step, 0))
        P.creases = [c for c in P.creases if abs(c.coords[0][0] - c.coords[1][0]) < 1]
    p.step('Die Seitenmitten nach innen drücken und das obere Dreieck darüber flach legen.',
           Mark(('arrow', 0, curve((-w * .95, m), (-w * .3, m - w * .3), .1)),
                ('arrow', 0, curve((w * .95, m), (w * .3, m - w * .3), .1)),
                ('arrow', 0, curve((0, H - 4), (0, m - w * .7), .2))), Do(do))
    top = lambda f: f.s[1] > m + 1 and True
    p.step('Die beiden oberen Dreieckspitzen (nur die obere Lage) zur Nase falten.',
           both(Fold((0, m - w), (w / 2, m - w / 2), (w, m - w), True,
                     lambda f, m=m: f.s[1] > m + 1)))


p = plan('Düsenjäger', KUNST, 3, A4,
         'Der Kreuzfalz ergibt eine schwere Nase und breite Deltaflügel.',
         'Kräftig und leicht nach oben werfen. Er fliegt schnelle Kurven.')
kreuz(p, 297, 105)
p.step('Die Nasenspitze 25 mm nach hinten falten.',
       Fold((0, 167), (10, 167), (0, 180), False))
p.step('Längs zusammenklappen.', Half())
p.step('Flügel 24 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((24, 0), (24, 297), 24))
p.step('An beiden Flügeln 18 mm Rand nach oben falten.', Tips((87, 0), (87, 297)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 12
p = plan('Schwalbe', GLEIT, 4, A4,
         'Die traditionelle Schwalbe mit eingestecktem Schwanz. Schere nötig.',
         'Zwischen Daumen und Zeigefinger am Rumpf halten und sanft werfen.')
p.step('Unten einen 87 mm breiten Streifen abschneiden. Übrig bleibt ein Quadrat.',
       Cut((-105, 87), (105, 87)),
       Mark(('dim', (115, 0), (115, 87), 87)))
P = p.P
stand = P.pattern
P.__init__([(-105, 87), (105, 87), (105, 297), (-105, 297)])
P.pattern = stand
p.tail = True
kreuz(p, 297, 105)


def schwanz(P):
    # Streifen 87 x 210, laengs auf 43,5 mm gefaltet, vorn angespitzt. Er
    # liegt direkt auf dem hintersten Blatt: Weiter vorn waere der Weg
    # durch die Falz in der Mitte versperrt.
    k, y1 = 21.7, 189.0
    P.f.insert(1, Facet(Polygon([(-k, y1 - 210), (k, y1 - 210), (k, y1 - k), (0, y1), (-k, y1 - k)]),
                        ID, True, 0, 1))


p.step('Den Streifen längs falten, ein Ende anspitzen und direkt auf dem untersten Blatt bis in die Nase schieben.',
       Mark(('poly', 4, [(-21.7, -125), (21.7, -125), (21.7, 52), (0, 74), (-21.7, 52)]),
            ('arrow', 0, [(0, -60), (0, 0), (0, 60), (0, 120)])),
       Do(schwanz))
p.step('Die Nasenspitze 35 mm nach hinten falten. Sie hält den Schwanz fest.',
       Fold((0, 157), (10, 157), (0, 180), False))
p.step('Längs zusammenklappen.', Half())
p.step('Flügel 15 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((15, -40), (15, 297), 15))
p.finish('Flügel waagerecht stellen, Schwanzende leicht nach oben biegen. Fertig!')

# ---------------------------------------------------------------- 13
s363 = math.hypot(210, 297)
hx, hh = 297 ** 2 / s363 - s363 / 2, 210 * 297 / s363
p = plan('Tarnkappe', GLEIT, 3, ('A4 schräg', s363, 2 * hh),
         'Ein Nurflügler mit zwei Heckspitzen. Er sieht aus wie ein Tarnkappenflugzeug.',
         'In der Mitte halten und nur sanft nach vorn schieben.',
         outline=[(-s363 / 2, 0), (hx * -1, -hh), (s363 / 2, 0), (hx, hh)])
p.step('Blatt schräg legen und von Ecke zu Ecke falten. Es entstehen zwei Spitzen.',
       Fold((0, 0), (10, 0), (0, 50)))
quer(p, -18, 'Die lange Kante 18 mm breit umfalten.')
quer(p, -36, 'Noch einmal 18 mm umfalten und fest glattstreichen.')
quer(p, -54, 'Ein drittes Mal 18 mm umfalten.')
p.step('In der Mitte nach hinten zusammenklappen. Die Heckspitzen liegen aufeinander.', Half(False))
p.step('Flügel 18 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((18, -200), (18, 0), 18))
p.finish('Flügel waagerecht stellen, Hinterkante eine Spur nach oben biegen.')

# ---------------------------------------------------------------- 14
p = plan('Looping', KUNST, 2, A4,
         'Kunstflieger mit Höhenrudern. Mit der Schere geschnitten, mit dem Finger gesteuert.',
         'Beide Ruder hoch und kräftig werfen: Looping. Nur ein Ruder hoch: Rolle.')
mitte(p)
quer(p, 237, 'Den oberen Rand 60 mm breit nach unten falten.')
ecken(p, 237)
quer(p, 185, 'Die Spitze 52 mm weit nach unten falten.')
p.step('Längs nach hinten zusammenklappen, die Spitze bleibt außen.', Half(False))
p.step('Flügel 25 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((25, 0), (25, 297), 25))


def ruder(P):
    for s in (-1, 1):
        for x in (45, 85):
            P.pattern.append((LineString([(s * x, 0), (s * x, 14)]), 'S', P.step, 0))
        P.pattern.append((LineString([(s * 45, 14), (s * 85, 14)]), 'V', P.step, 0))


p.step('Hinten in beide Flügel zwei Schnitte machen, 14 mm tief und 40 mm auseinander.',
       Mark(('line', 4, [(0, 5), (-14, 5)]), ('line', 4, [(0, -35), (-14, -35)]),
            ('line', 2, [(-14, 5), (-14, -35)])), Do(ruder))
p.marks3 = [LineString(c) for s in (-1, 1) for c in
            ([(s * 45, 0), (s * 45, 14)], [(s * 85, 0), (s * 85, 14)], [(s * 45, 14), (s * 85, 14)])]
p.finish('Flügel waagerecht stellen und die Ruder leicht nach oben biegen.')

# ---------------------------------------------------------------- 15
p = plan('Möwe', GLEIT, 3, A4Q,
         'Geknickte Flügel wie bei einer Möwe geben ihr ein ruhiges Flugbild.',
         'Sanft und waagerecht werfen.')
mitte(p, 'Blatt quer legen, in der Mitte falten und wieder öffnen.')
quer(p, 180, 'Den oberen Rand 30 mm breit nach unten falten.')
quer(p, 150, 'Den Streifen noch einmal umfalten.')
p.step('Die oberen Ecken schräg nach unten falten.',
       both(Fold((55, 150), (148.5, 90), (148.5, 150))))
quer(p, 120, 'Die Oberkante noch einmal 30 mm umfalten.')
p.step('In der Mitte nach hinten zusammenklappen.', Half(False))
p.step('Flügel 18 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((18, 0), (18, 210), 18))
p.step('Die äußere Flügelhälfte nach oben falten und wieder öffnen. Rückseite genauso.',
       Tips((83, 0), (83, 210), 22, False))
p.finish('Innen leicht nach oben, außen leicht nach unten: der Möwenknick.')

# ---------------------------------------------------------------- 16
p = plan('Brummer', KUNST, 2, A4,
         'Eine dick gerollte Nase und viel Flügelfläche. Fliegt auch bei etwas Wind.',
         'Kräftig werfen, draußen am besten gegen den Wind.')
mitte(p)
quer(p, 268, 'Den oberen Rand 29 mm breit nach unten falten.')
quer(p, 239, 'Den Streifen noch einmal umfalten.')
quer(p, 210, 'Den Streifen ein drittes Mal umfalten.')
ecken(p, 210, 'Die oberen Ecken zur Mittellinie falten. Der dicke Rand braucht etwas Kraft.')
p.step('Längs zusammenklappen, die Ecken liegen innen.', Half())
p.step('Flügel 26 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((26, 0), (26, 297), 26))
p.finish('Flügel waagerecht stellen. Fertig!')

# ---------------------------------------------------------------- 17
p = plan('Rakete', WEIT, 2, A4,
         'Lang und schmal, mit mehreren Lagen in den Flügeln. Sie fliegt fast wie ein Speer.',
         'Kräftig und leicht nach oben werfen.')
mitte(p)
quer(p, 257, 'Den oberen Rand 40 mm breit nach unten falten.')
quer(p, 217, 'Den Streifen noch einmal umfalten.')
ecken(p, 217)
p.step('Die langen Seiten zur Mittellinie falten.',
       both(Fold((52.5, 0), (52.5, 10), (100, 0))))
p.step('Längs zusammenklappen, die Kanten liegen innen.', Half())
p.step('Flügel 16 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((16, 0), (16, 297), 16))
p.finish('Flügel waagerecht stellen. Fertig!')

# ---------------------------------------------------------------- 18
p = plan('Hammerhai', WEIT, 3, A4,
         'Breite, stumpfe Nase und dahinter ein Deltaflügel mit hochgestellten Rändern.',
         'Zügig und gerade werfen.')
mitte(p); ecken(p)
quer(p, 192, 'Die Spitze an der Unterkante des Dreiecks nach unten falten.')
p.step('Die oberen Ecken bis zur Mittellinie falten. Sie treffen die Spitze.',
       both(Fold((0, 192), (10, 182), (10, 192))))
quer(p, 172, 'Die neue Spitze 20 mm nach unten falten.')
p.step('Längs nach hinten zusammenklappen.', Half(False))
p.step('Flügel 24 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((24, 0), (24, 192), 24))
p.step('An beiden Flügeln 18 mm Rand nach oben falten.', Tips((87, 0), (87, 192)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 19
p = plan('Segler', GLEIT, 2, A4Q,
         'Rechteckige Flügel mit abgeschrägten Ecken. Langsam und gutmütig.',
         'Sanft anschieben. Im Treppenhaus fliegt er besonders lange.')
mitte(p, 'Blatt quer legen, in der Mitte falten und wieder öffnen.')
quer(p, 140, 'Das obere Drittel (70 mm) nach unten falten.')
quer(p, 115, 'Die neue Oberkante 25 mm umfalten.')
quer(p, 98, 'Noch einmal 17 mm umfalten und fest glattstreichen.')
p.step('Die oberen Ecken schräg nach unten falten.',
       both(Fold((90, 98), (148.5, 52), (148.5, 98))))
p.step('In der Mitte nach hinten zusammenklappen.', Half(False))
p.step('Flügel 18 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((18, 0), (18, 210), 18))
p.finish('Flügel mit leichter V-Stellung ausrichten. Fertig!')

# ---------------------------------------------------------------- 20
p = plan('Spatz', KUNST, 1, A5,
         'Ein kleiner Flieger aus einem halben A4-Blatt. Gut für Kinderhände.',
         'Locker aus dem Handgelenk werfen.')
mitte(p); ecken(p)
quer(p, 146, 'Die Spitze 64 mm weit nach unten falten.')
quer(p, 130, 'Die neue Oberkante 16 mm umfalten.')
quer(p, 114, 'Noch einmal 16 mm umfalten und fest glattstreichen.')
p.step('Längs nach hinten zusammenklappen, die Spitze bleibt außen.', Half(False))
p.step('Flügel 18 mm über dem Rumpfrücken nach unten falten. Rückseite genauso.',
       Wing((18, 0), (18, 210), 18))
p.step('An beiden Flügeln 12 mm Rand nach oben falten.', Tips((62, 0), (62, 210)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')

# ---------------------------------------------------------------- 21
p = plan('Ringflieger', SPASS, 2, A4Q,
         'Ein Flieger ohne Flügel: Das Blatt wird zum Ring und segelt erstaunlich weit.',
         'Die dicke Kante nach vorn. Hinten anfassen und mit etwas Drehung schieben.')
quer(p, 140, 'Blatt quer legen. Das obere Drittel (70 mm) nach unten falten.')
quer(p, 105, 'Die neue Oberkante 35 mm umfalten.')
quer(p, 85, 'Noch einmal 20 mm umfalten und fest glattstreichen.')
p.step('Den Streifen über eine Tischkante ziehen, damit er sich rundet.',
       Mark(('arrow', 0, [(-110, -12), (0, -18), (110, -12)])))


def ring():
    """Ring schraeg von vorn: Rueckwand innen, Mantel aussen, dicke Kante"""
    n, rx, ry, L = 24, 52, 62, 82
    e = [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    v = (L * .86, L * .30)
    cmds = []
    # Beruehrpunkte des Mantels: Tangente parallel zu v
    t0 = math.atan2(ry * -v[0], rx * v[1]) if v[1] else -math.pi / 2
    t = [t0 + math.pi * i / 14 for i in range(15)]
    front = [(rx * math.cos(w), ry * math.sin(w)) for w in t]
    # Mantel aussen (rechte Seite)
    side = front + [(x + v[0], y + v[1]) for x, y in reversed(front)]
    cmds.append(('poly', 1, side))
    band = front + [(x + v[0] * .28, y + v[1] * .28) for x, y in reversed(front)]
    cmds.append(('poly', 3, band))
    # Oeffnung mit Blick auf die Innenseite
    cmds.append(('poly', 0, e[:-1]))
    inner = [(x * .93, y * .93) for x, y in e[:-1]]
    cmds.append(('poly', 2, inner))
    return cmds


p.view = ring()
p.step('Zum Ring biegen, die dicke Kante außen. Ein Ende 20 mm ins andere stecken und festkleben.',
       Mark(('arrow', 0, curve((-140, 60), (-40, 95), .25)), ('arrow', 0, curve((140, 60), (40, 95), .25))))
p.finish('Den Ring schön rund drücken. Fertig!')

# ---------------------------------------------------------------- 22
p = plan('Hubschrauber', SPASS, 2, ('Streifen 99 x 210', 99, 210),
         'Kein Flieger, sondern ein Propeller. Aus einem A4-Blatt entstehen drei Stück.',
         'Von möglichst hoch oben einfach fallen lassen.')
p.step('Ein A4-Blatt quer legen und in drei Streifen zu 99 mm schneiden. Ein Streifen genügt.',
       Mark(('dim', (-49.5, -14), (49.5, -14), 99)))
p.step('Oben in der Mitte 95 mm tief einschneiden. Seitlich zwei Schnitte von je 33 mm.',
       Cut((0, 210), (0, 115)), both(Cut((-49.5, 100), (-16.5, 100))))
unten = lambda f: f.s[1] < 100


def schaft(P):
    # die Schnitte trennen Fluegel- und Schaftteil
    P.f = [Facet(Polygon([(-49.5, 0), (-16.5, 0), (-16.5, 100), (-49.5, 100)])),
           Facet(Polygon([(16.5, 0), (49.5, 0), (49.5, 100), (16.5, 100)])),
           Facet(Polygon([(-16.5, 0), (16.5, 0), (16.5, 100), (16.5, 115), (0, 115), (-16.5, 115), (-16.5, 100)])),
           Facet(Polygon([(-49.5, 100), (-16.5, 100), (-16.5, 115), (0, 115), (0, 210), (-49.5, 210)])),
           Facet(Polygon([(49.5, 100), (16.5, 100), (16.5, 115), (0, 115), (0, 210), (49.5, 210)]))]


schaft(p.P)
p.step('Unten die Seiten nach innen falten. Es entsteht ein schmaler Schaft.',
       Fold((-16.5, 0), (-16.5, 10), (-40, 0), True, unten),
       Fold((16.5, 0), (16.5, 10), (40, 0), True, unten))
p.step('Das Schaftende 25 mm nach oben falten und eine Büroklammer darüberstecken.',
       Fold((0, 25), (10, 25), (0, 0), True, unten))
p.step('Einen Flügel nach vorn, den anderen nach hinten falten.',
       Fold((0, 115), (10, 115), (0, 200), True, lambda f: f.s[1] > 110 and f.s[0] > 1),
       Fold((0, 115), (10, 115), (0, 200), False, lambda f: f.s[1] > 110 and f.s[0] < -1))


def rotor():
    """Schaft senkrecht, Fluegel nach vorn und hinten abgeklappt"""
    def pr(x, y, z):            # x rechts, y hoch, z zum Betrachter
        return (x * .94 - z * .5, y + x * .16 - z * .62)
    c = math.cos(math.radians(12)); s = math.sin(math.radians(12))
    blade = lambda sg, a, b: [pr(a, 0, 0), pr(b, 0, 0), pr(b, 95 * s, sg * 95 * c), pr(a, 95 * s, sg * 95 * c)]
    return [('poly', 1, blade(-1, -49.5, 0)),
            ('poly', 0, [pr(-49.5, -15, 0), pr(49.5, -15, 0), pr(49.5, 0, 0), pr(-49.5, 0, 0)]),
            ('poly', 2, [pr(-16.5, -90, 0), pr(16.5, -90, 0), pr(16.5, -15, 0), pr(-16.5, -15, 0)]),
            ('poly', 3, [pr(-16.5, -90, 0), pr(16.5, -90, 0), pr(16.5, -65, 0), pr(-16.5, -65, 0)]),
            ('poly', 0, blade(1, 0, 49.5))]


p.view = rotor()
p.finish('Flügel fast waagerecht stellen und fallen lassen.')

# ---------------------------------------------------------------- 23
p = plan('Wirbler', SPASS, 1, ('Streifen 50 x 148', 148, 50),
         'Ein Papierstreifen, der sich beim Fallen von selbst um die Längsachse dreht.',
         'Waagerecht hoch halten, mit einem kleinen Schubs nach hinten loslassen.')
p.step('Aus dünnem Papier einen Streifen von 50 x 148 mm schneiden.',
       Mark(('dim', (-74, -10), (74, -10), 148), ('dim', (84, 0), (84, 50), 50)))
p.step('Die obere Längskante 10 mm breit nach vorn falten und senkrecht aufstellen.',
       Fold((0, 40), (10, 40), (0, 50)))
p.step('Die untere Längskante 10 mm breit nach hinten falten und senkrecht aufstellen.',
       Fold((0, 10), (10, 10), (0, 0), False))
p.step('An beiden Enden 12 mm nach vorn falten und senkrecht aufstellen.',
       both(Fold((62, 0), (62, 10), (74, 0))))


def wirbel():
    def pr(x, y, z):
        return (x * .92 + y * .45, y * .55 - x * .16 + z)
    a, b, h = 62, 15, 14
    return [('poly', 3, [pr(-a, b, 0), pr(a, b, 0), pr(a, b, h), pr(-a, b, h)]),
            ('poly', 2, [pr(-a, -b, 0), pr(-a, b, 0), pr(-a, b, h), pr(-a, -b, h)]),
            ('poly', 0, [pr(-a, -b, 0), pr(a, -b, 0), pr(a, b, 0), pr(-a, b, 0)]),
            ('poly', 1, [pr(-a, -b, -h), pr(a, -b, -h), pr(a, -b, 0), pr(-a, -b, 0)]),
            ('poly', 3, [pr(a, -b, 0), pr(a, b, 0), pr(a, b, h), pr(a, -b, h)])]


p.view = wirbel()
p.finish('Alle Ränder senkrecht: Von der Seite sieht der Streifen aus wie ein Z.')

# ---------------------------------------------------------------- 24
p = plan('Hecht', WEIT, 3, A4,
         'Vorn spitz, hinten breit: Die Ecken der ersten Faltung verstärken die Unterseite.',
         'Kräftig und waagerecht werfen.')
mitte(p); ecken(p)
p.step('Das Blatt wenden.', Turn())
spitz(p, 22.5, 297, 'Die schrägen Kanten zur Mittellinie falten.')
quer(p, 255, 'Die Spitze 42 mm nach hinten falten.', False)
p.step('Längs zusammenklappen, die langen Kanten liegen innen.', Half())
p.step('Flügel schräg falten: vorn 14 mm, am Heck 30 mm Rumpf stehen lassen. Rückseite genauso.',
       Wing((30, 0), (14, 255), 30))
p.step('An beiden Flügeln 15 mm Rand nach oben falten.', Tips((90, 0), (90, 255)))
p.finish('Flügel waagerecht, Ränder senkrecht stellen. Fertig!')
