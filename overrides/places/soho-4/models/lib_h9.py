from block import *

D, IN = "sash:dark", "stucco:in"


def mats(extra):
    return BASE | {D: (0x24262a, .1, .5), IN: (0xe4d8be, 0, .85), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)} | extra


def board(h, word, a, b, y0, y1, back, ink="sash", tall=.3, d=.08):
    f = h.f
    f.box(back, h.X(a), h.X(b), h.Y(y1), h.Y(y0), -.1, d)
    if word:
        c = (h.Y(y0) + h.Y(y1)) / 2
        h.sign(word, h.X(a) + .08, h.X(b) - .08, c - tall / 2, c + tall / 2, d, ink)


def inside(h, names=("wood", "sash", D), a=.5, b=None, d=-.9, n=2):
    b = b or h.W - .5
    h.goods(a, b, (1.0, 1.6), names, max(3, int((b - a) / .7)))
    h.lights(a, b, 2.3, d, 3)
    for k in range(n):
        h.cafe(a + (k + .5) * (b - a) / n, d - .2)


def bay(h, x0, x1, n, edge, mid):
    """A curved bay as flat facets. Returns the facets and a function that closes it above or below."""
    f = h.f
    t = np.linspace(0, 1, n + 1)
    pts = [(x0 + (x1 - x0) * q, edge + (mid - edge) * np.sin(np.pi * q) ** .7) for q in t]
    xy = [(p[0], -p[2]) for p in (f.at(x, 0, d) for x, d in pts)]
    walls = [Front(h.m, a, b, inside=h.mid) for a, b in zip(xy, xy[1:])]

    def cap(name, y, up):
        o = f.at((x0 + x1) / 2, y, -.42)
        for (a, da), (b, db) in zip(pts, pts[1:]):
            tri = np.array([o, f.at(a, y, da), f.at(b, y, db)])
            if (np.cross(tri[1] - tri[0], tri[2] - tri[0])[1] > 0) != up:
                tri = tri[::-1]
            h.m.add(name, [tri])
    return walls, cap


def pane(w, shape, cols=1, rows=1, frame=D, top=None, glass="glass", d=0):
    """A flat window without a reveal."""
    x0, h0, x1, h1 = shape.bounds
    w.relief(glass, shape, d, d, "none")
    w.relief(frame, shape.difference(shape.buffer(-.05, join_style="mitre")), d, d + .03, "none")
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        w.relief(frame, s.box(x - .015, h0, x + .015, h1), d + .025, d + .025, "none")
    for k in range(1, rows):
        y = h0 + (h1 - h0) * k / rows
        w.relief(frame, s.box(x0, y - .015, x1, y + .015), d + .02, d + .02, "none")
    if top:
        w.relief(frame, s.box(x0, h1 - top - .025, x1, h1 - top + .025), d + .03, d + .03, "none")


def slab(self, d0, d1):
    """As in common.py, but wide enough for a long front."""
    f = self.f
    far = lambda q, d: f.a + f.along * q - f.out * (d - IN_)
    return self.plan.intersection(s.Polygon([far(-60, d0), far(80, d0), far(80, d1), far(-60, d1)]))


IN_ = .12
House.slab = slab
