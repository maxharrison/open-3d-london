from block import *


def _win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """A cheaper window: flat frame and bars, and a sill of two faces."""
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, d, 0)
    if glass == "clear":
        f.relief(glass, shape, d, d, "none")
        f.relief(wood, shape.difference(shape.buffer(-.07, join_style="mitre")), d + .03, d + .03, "none")
    else:
        f.relief(wood, shape, d, d, "none")
        f.relief(glass, shape.buffer(-.07, join_style="mitre"), d + .012, d + .012, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - .018, h0 + .07, c + .018, h1 - .07), d + .025, d + .025, "none")
    for k in range(1, rows):
        c = h0 + (h1 - h0) * k / rows
        f.relief(wood, s.box(x0 + .07, c - .03, x1 - .07, c + .03), d + .028, d + .028, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


House.win = _win


def R(h, a, b, y0, y1):
    return h.rect(a, b, y0, y1)


def seg(h, a, b, y0, y1, rise=.15):
    """A window with a curved head, from pixels."""
    x0, x1, lo, hi = h.X(a), h.X(b), h.Y(y1), h.Y(y0)
    t = np.linspace(0, 1, 5)
    return s.Polygon([(x0, lo), (x1, lo), *[(x1 - (x1 - x0) * q, hi - rise * (2 * q - 1) ** 2) for q in t]])


def flat_arch(h, mat, w, high=.3, splay=.12):
    x0, _, x1, y1 = w.bounds
    h.f.relief(mat, s.Polygon([(x0 - .02, y1), (x1 + .02, y1), (x1 + splay, y1 + high), (x0 - splay, y1 + high)]), .02, .02, "none")


def curve_arch(h, mat, w, high=.24, d=.025):
    x0, _, x1, y1 = w.bounds
    ring = w.buffer(high, join_style="mitre", mitre_limit=1.6).difference(w).intersection(s.box(x0 - .14, y1 - .2, x1 + .14, y1 + 1))
    h.f.relief(mat, ring, d, d, "none")


def plants(h, x0, x1, y, n=3, trough=True, size=.24):
    f, y = h.f, y + .12
    if trough:
        f.box("iron", x0, x1, y, y + .14, 0, .15, (0, 3, 4, 5))
    step = (x1 - x0) / n
    for k in range(n):
        a, b = x0 + k * step, x0 + (k + 1) * step
        top = y + .14 + size * (1.5 + .4 * (k % 2))
        low = [f.at(a - .03, y + .1, .14), f.at(b + .03, y + .1, .14), f.at(b, y + .1, .01), f.at(a, y + .1, .01)]
        high = [f.at(a + step * .2, top, .1), f.at(b - step * .3, top - .08, .1), f.at(b - step * .3, top - .08, .02), f.at(a + step * .2, top, .02)]
        f.m.hexa("green", low + high, (0, 4))


def quoin(h, mat, w, py=None):
    """The shadow line under a window head: a meeting rail of the sash."""
    x0, y0, x1, y1 = w.bounds
    h.f.box("sash", x0 + .04, x1 - .04, (y0 + y1) / 2 - .035, (y0 + y1) / 2 + .035, -.14, -.09, (4,))


def upper(h, B, sh, windows, cols=2, rows=2, sill="stone", wood="sash"):
    h.face(B, sh, h.H, windows)
    for w in windows:
        h.win(w, B, cols, rows, -.14, sill, wood)


def shopfront(h, P, sh, glass, doors, board, fascia, frame="iron"):
    """glass: (shape, panes). doors: (shape, leaf, light, glazed). fascia: (low, high) in metres."""
    f, W = h.f, h.W
    h.face(P, DEEP, sh, [g for g, _ in glass] + [d[0] for d in doors])
    for g, n in glass:
        h.win(g, P, n, 1, -.14, None, frame, False, "clear")
        x0, y0, x1, y1 = g.bounds
        f.box(P, x0 - .05, x1 + .05, y0 - .09, y0, -.02, .08, (4,))
        if .3 < y0 < 1.5:
            f.box(frame, x0 + .08, x1 - .08, .14, y0 - .18, 0, .02, (4,))
        f.box(frame, x0, x1, y1 - .42, y1 - .37, -.14, -.1, (4,))
    for shape, leaf, light, glazed in doors:
        h.door(shape, P, leaf, light, -.22, glazed, frame)
    f.box(board, 0, W, fascia[0], fascia[1], 0, .1)
    f.box(P, 0, W, fascia[1], fascia[1] + .13, 0, .15, (4,))
    f.box("stone", 0, W, -.05, .1, 0, .06, (4,))


def pier(h, mat, x0, x1, top, cap=None):
    f = h.f
    x0, x1 = max(x0, 0), min(x1, h.W)
    f.box(mat, x0, x1, 0, top, 0, .07, (0, 4))
    f.box(cap or mat, x0, x1, 0, .35, .07, .1, (4,))


def clothes(h, x0, x1, names, n=7, d=-1.0):
    """A rail of hanging clothes."""
    f = h.f
    f.box("iron", x0, x1, 1.72, 1.75, d - .02, d + .02, (4,))
    for i in range(n):
        c = x0 + (i + .5) * (x1 - x0) / n
        f.box(names[i % len(names)], c - .08, c + .08, .7 + .12 * (i % 3), 1.68, d - .06, d + .06, (0, 3, 5))


def inside(h, x0, x1, names, shelves=(1.0, 1.6), n=6):
    h.goods(x0, x1, shelves, names, n)
    h.table((x0 + x1) / 2, -1.2)
    h.lights(x0, x1, 2.45, -.8, 3, "sash")


def _sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.17):
    high = {"K-WAY": .52, "DIESEL": .48, "NEW ERA": .38, "OAKLEY": .4, "RIXO": .52, "BENEFIT": .42, "CAMPER": .3}.get(word, .5)
    mid, high = (h0 + h1) / 2, min(h1 - h0, high * (1 + thick))
    h0, h1 = mid - high / 2, mid + high / 2
    shape = letters.text(word, x0, x1, h0, h1, thick)
    print(f"{word}: letters {shape.bounds[3] - shape.bounds[1]:.2f} m")
    h.f.relief(name, shape.simplify(.012), d + .015, d + .015, "none")


Block.sign = _sign
