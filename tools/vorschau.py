"""Zeichnet alle Anleitungen als PNG, zum Pruefen ohne GEOS."""
import sys, math
import cairocffi as cairo
FILL = [(1, 1, 1), (.56, .77, .96), (.86, .88, .91), (.40, .62, .86), (1, .86, .45)]


def draw(c, cmds, x, y, w, h, cap):
    pts = [p for k in cmds for p in (k[2] if k[0] != 'dim' else k[1:3])]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    s = min(w / (x1 - x0), h / (y1 - y0), cap)
    X = lambda p: (x + w / 2 + (p[0] - (x0 + x1) / 2) * s, y + h / 2 - (p[1] - (y0 + y1) / 2) * s)

    def path(ps):
        c.move_to(*X(ps[0])); [c.line_to(*X(p)) for p in ps[1:]]
    for k in cmds:
        c.set_dash([]); c.set_line_width(1); c.set_source_rgb(0, 0, 0)
        if k[0] == 'poly':
            path(k[2]); c.close_path(); c.set_source_rgb(*FILL[k[1]]); c.fill_preserve()
            c.set_source_rgb(0, 0, 0); c.stroke()
        elif k[0] == 'line':
            st = k[1]
            if st == 1: c.set_source_rgb(.6, .6, .6)
            if st == 2: c.set_dash([6, 4]); c.set_source_rgb(.8, 0, 0); c.set_line_width(1.6)
            if st == 3: c.set_dash([8, 3, 2, 3]); c.set_source_rgb(0, .2, .8); c.set_line_width(1.6)
            if st == 4: c.set_dash([3, 3]); c.set_source_rgb(0, .5, 0); c.set_line_width(2)
            path(k[2]); c.stroke()
        elif k[0] == 'arrow':
            c.set_line_width(2); c.set_source_rgb(.1, .1, .1)
            if k[1] == 1: c.set_dash([4, 3])
            path(k[2]); c.stroke(); c.set_dash([])
            for a, b in [(k[2][-2], k[2][-1])] + ([(k[2][1], k[2][0])] if k[1] == 2 else []):
                a, b = X(a), X(b); t = math.atan2(b[1] - a[1], b[0] - a[0])
                c.move_to(*b)
                for d in (2.7, -2.7): c.line_to(b[0] + 9 * math.cos(t + d), b[1] + 9 * math.sin(t + d))
                c.close_path(); c.fill()
        elif k[0] == 'dim':
            path(k[1:3]); c.stroke(); a, b = X(k[1]), X(k[2])
            c.move_to((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2 - 2); c.show_text('%d mm' % k[3])


def sheet(plans, fn):
    n = max(len(p.steps) for p in plans)
    W, H = n * 190, len(plans) * 220
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf)
    c.set_source_rgb(.97, .97, .95); c.paint()
    for r, p in enumerate(plans):
        for i, (t, cmds) in enumerate(p.steps):
            draw(c, cmds, i * 190 + 12, r * 220 + 22, 166, 180, 1.0)
            c.set_source_rgb(0, 0, 0); c.move_to(i * 190 + 6, r * 220 + 14)
            c.show_text('%s %d' % (p.name if i == 0 else '', i + 1))
    sf.write_to_png(fn)


if __name__ == '__main__':
    from flieger import ALL
    for p in ALL:
        b = p.balance()
        print('%-18s %d Schritte' % (p.name, len(p.steps)),
              '' if b is None else 'Stabilitaet %+5.1f %%  Streckung %.1f' % b[:2])
    out = sys.argv[1]
    for i in range(0, len(ALL), 4):
        sheet(ALL[i:i + 4], '%s/a%d.png' % (out, i // 4))
