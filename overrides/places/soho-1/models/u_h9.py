from block import *

IN = "stucco:in"


def make(key, mats, view, H=None):
    h = Block(key, BASE | {IN: (0xe8dcc2, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffd890, 0, .4)} | mats, [view], H)
    return h


def sashes(h, wall, shapes, cols=2, rows=2, sill="stone", lint=None, **kw):
    for w in shapes:
        h.win(w, wall, cols, rows, sill=sill, **kw)
        if lint:
            h.f.box(lint, w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[3], w.bounds[3] + .22, 0, .03, (4,))


def px(h, x0, x1, h0, h1):
    """Pixels across, metres up."""
    return s.box(max(h.X(x0), .06), h0, min(h.X(x1), h.W - .06), h1)


def arch(h, x0, x1, y0, y1, rise):
    """A window with a curved head, all in picture pixels."""
    a, b, hi, lo = h.X(x0), h.X(x1), h.Y(y0), h.Y(y1)
    t = np.linspace(0, np.pi, 7)
    top = [((a + b) / 2 + (b - a) / 2 * np.cos(q), hi - rise + rise * np.sin(q)) for q in t]
    return s.Polygon([(a, lo), (b, lo), *top])


def shop(h, shapes, x0, x1, names, cols=3, n=7, wall=None, frame="iron"):
    for w in shapes:
        h.shopwin(w, wall, cols, frame)
    h.goods(x0, x1, (1.2, 1.9), names, n)
    h.lights(x0, x1, h.f and 2.6, -.9, 3)


def face(h, name, h0, h1, holes, d=0, s0=0, s1=None):
    """The front wall with only its front, top and ends, to save triangles."""
    f, s1 = h.f, h.W if s1 is None else s1
    f.relief(name, s.box(s0, h0, s1, h1).difference(s.union_all(holes)), d, d, "none")
    f.box(name, s0, s1, h0, h1, d - .45, d, (0, 2, 4))


def sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    if h1 - h0 < .18:
        print("NOT LEGIBLE", word, h1 - h0)
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.015), d + .015, d + .015, "none")


Block.face, Block.sign = face, sign


def rail(f, x0, x1, h0, h1, d, pitch=.22):
    """A railing of flat bars."""
    bars = [(x0, x1, h1 - .05, h1), (x0, x1, h0 + .05, h0 + .09)]
    bars += [(x, x + .035, h0, h1) for x in np.arange(x0, x1, pitch)]
    for a, b, c, e in bars:
        f.relief("iron", s.box(max(a, 0), c, min(b, f.length), e), d, d, "none")


def strip(h, name, x0, x1, h0, h1, d):
    h.f.relief(name, s.box(max(x0, 0), h0, min(x1, h.W), h1), d, d, "none")


def flat(h, w, frame="sash", cols=2, rows=2, sill="stone"):
    """A window laid on the wall, for houses that have too many for deep reveals."""
    x0, y0, x1, y1 = w.bounds
    strip(h, frame, x0 - .06, x1 + .06, y0 - .02, y1 + .06, .012)
    strip(h, "glass", x0, x1, y0 + .04, y1, .022)
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        strip(h, frame, x - .02, x + .02, y0, y1, .032)
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        strip(h, frame, x0, x1, y - .025, y + .025, .032)
    if sill:
        h.f.box(sill, x0 - .08, x1 + .08, y0 - .1, y0, 0, .09, (0, 4))
