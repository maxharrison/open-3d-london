from block import *


class Long(Block):
    def slab(self, d0, d1):
        f = self.sides[0][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(-60, d0), q(90, d0), q(90, d1), q(-60, d1)]))


def flat(name, x0, x1, y0, y1, d):
    h.f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")


def pane(w, wall, cols=1, cuts=(), d=-.15, wood="sash", glass="glass", ring=.06, bar=.05, out=0):
    """A window with flat bars. cuts are the heights of the cross bars, from 0 to 1."""
    f, (x0, h0, x1, h1) = h.f, w.bounds
    if out is not None:
        f.reveal(wall, w, d, out)
    f.relief(glass, w, d, d, "none")
    z = d + .03
    if ring:
        f.relief(wood, w.difference(w.buffer(-ring, join_style="mitre")), z, z, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - bar / 2, h0, c + bar / 2, h1).intersection(w), z, z, "none")
    for q in cuts:
        c = h0 + (h1 - h0) * q
        f.relief(wood, s.box(x0, c - bar / 2, x1, c + bar / 2).intersection(w), z, z, "none")


def arch(x0, x1, h0, h1, rise, n=4):
    t = np.linspace(-1, 1, n + 1)
    return s.Polygon([(x0, h0)] + [((x0 + x1) / 2 + (x1 - x0) / 2 * q, h1 - rise * q * q) for q in t] + [(x1, h0)])


C, D, P = "stucco", "sash:dark", "stone"
h = Long("86", BASE | {C: (0xe9e8e3, 0, .85), D: (0x2b2d30, .1, .5), P: (0xa9adae, 0, .7), "in": (0xe0d8c8, 0, .9), "wood": (0x8a7558, 0, .7)},
         [(0, 1, 1, 0)], 17.2)
f, W, H, BACK = h.f, h.W, h.H, -1.35
# The wall stands 1.35 m behind the line of the street, and the balconies fill the space before it.
core = h.plan.difference(h.strips(1.75))
h.prism(C, core.intersection(h.slab(-1, 9)), DEEP, H, "slate")
h.prism(C, core.intersection(h.slab(9, 60)), DEEP, 11.9, "slate")
h.prism(P, h.plan.intersection(h.strips(1.8)), DEEP, .03)
SLABS = (3.7, 7.1, 10.5, 13.9, 17.2)
SPANS = ((1.0, 3.9), (4.5, 7.0), (7.55, 9.55))
up = [s.box(a, y + .05, b, y + 2.45) for y in SLABS[:4] for a, b in SPANS]
low = [s.box(1.0, .1, 4.0, 2.95), s.box(4.5, .1, 7.0, 2.95), s.box(8.2, .05, 9.25, 2.8)]
h.face(C, 0, H, up + low, BACK)
for w in up:
    pane(w, C, 4 if w.bounds[2] - w.bounds[0] > 2.6 else 3 if w.bounds[2] - w.bounds[0] > 2.2 else 2, (.82,), BACK - .15, D, ring=.08, bar=.09, out=BACK)
pane(low[0], C, 2, (.85,), BACK - .15, D, ring=.1, bar=.1, out=BACK)
pane(low[1], C, 3, (.85,), BACK - .15, D, ring=.1, bar=.1, out=BACK)
h.door(low[2], C, P, 0, BACK - .15, False, D)
for a in (4.62, 6.22):
    flat("sash", a, a + .6, .2, 2.4, BACK - .13)
for i, y in enumerate(SLABS):
    f.box(P, .02, W - .02, y - .22, y, BACK, .12, ())
    for k in range(7):                              # the steel ribs below
        c = .5 + k * (W - 1) / 6
        flat(D, c - .04, c + .04, y - .2, y - .02, .125) if i == 4 else None
    flat(D, .02, W - .02, y - .22, y - .17, .125)
    f.relief("clear", s.box(.05, y + .06, W - .05, y + 1.02), .07, .07, "none")
    f.box("iron", .02, W - .02, y + 1.02, y + 1.08, .03, .11)
    for k in range(8):
        c = .06 + k * (W - .12) / 7
        f.box("iron", c - .025, c + .025, y, y + 1.02, .06, .1, (0, 1, 4))
h.save()
