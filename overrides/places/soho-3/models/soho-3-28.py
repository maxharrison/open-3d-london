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


B, C, G, D, W0 = "brick", "stone", "stucco:green", "sash:dark", "wood"
h = Long("28", BASE | {B: (0x86735f, 0, .9), C: (0xc3b6a4, 0, .8), G: (0x4f9e55, 0, .35), "stucco:lime": (0xb4c43c, 0, .4), D: (0x232427, .2, .5),
                       W0: (0x5d3530, 0, .6), "green": (0x3c5a33, 0, .9), "in": (0xaaa295, 0, .9)},
         [(0, 1, 1, 0)] * 2, 15.5)
H, head = h.H, 3.75
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(B, head)
LOW, TOP, CUT = 3.9, 14.6, (7.45, 10.95)


def frame(x0, x1, wood, bars):
    """Three floors in one stone frame: wood is the span of the bronze panel."""
    f, r = h.f, s.box(x0, LOW, x1, TOP)
    f.reveal(C, r, -.25, .06)
    f.relief(C, r.buffer(.13, join_style="mitre").difference(r), 0, .06)
    f.relief("glass", r, -.25, -.25, "none")
    for y in CUT:
        f.box(C, x0, x1, y - .14, y + .14, -.25, .09, (3, 4, 5))
    for y0, y1 in zip((LOW, *(c + .14 for c in CUT)), (*(c - .14 for c in CUT), TOP)):
        flat(W0, *wood, y0, y1, -.2)
        flat(D, (wood[0] + wood[1]) / 2 - .02, (wood[0] + wood[1]) / 2 + .02, y0, y1, -.19)
        for b in bars:
            flat(W0, b - .05, b + .05, y0, y1, -.2)
        flat(W0, x0, x1, y1 - .09, y1, -.19)
    return r.buffer(.05, join_style="mitre")


def tiles(x0, x1, seed):
    f, r = h.f, s.box(x0, LOW, x1, TOP)
    f.reveal(B, r, -.2, 0)
    f.relief(G, r, -.2, -.2, "none")
    rng = np.random.default_rng(seed)
    n = 4
    for k in range(15):
        c, y = x0 + rng.integers(n) * (x1 - x0) / n, LOW + .1 + (k + rng.random() * .6) * (TOP - LOW - .5) / 15
        flat("stucco:lime" if k % 3 else "green", c + .02, c + (x1 - x0) / n - .02, y, y + .2, -.19)
    return r


def hedge(xs):
    for k, x in enumerate(xs):
        h.f.lathe("green", x, -1.0, [(.7, H - .35), (1.05, H + .35), (.3, H + .75 + .15 * (k % 3))], 4)


def shop(w, bars=(), g=0, glass="clear"):
    pane(w, B, 1, (), -.2, D, glass, .07)
    for b in bars:
        flat(D, b - .05, b + .05, w.bounds[1], w.bounds[3], -.16)
    flat(D, w.bounds[0], w.bounds[2], g, g + .12, -.15)


f = h.f
holes = [frame(.55, 4.4, (.6, 1.7), (1.72, 3.4)), frame(6.6, 10.35, (6.65, 7.75), (7.77, 9.4)), frame(12.6, 16.35, (12.65, 13.55), (13.57, 15.5)),
         frame(18.6, 20.25, (18.65, 19.3), (19.32,)), frame(21.9, 23.65, (21.95, 22.6), (22.62,)), frame(25.8, 27.5, (26.0, 26.05), (27.45,))]
holes += [tiles(a, b, k) for k, (a, b) in enumerate(((4.55, 5.8), (10.5, 11.8), (16.5, 17.8), (20.4, 21.75), (24.45, 25.65)))]
h.face(B, LOW, H, holes)
low = [s.box(.6, 0, 5.8, 3.6), s.box(6.6, 0, 10.3, 3.6), s.box(12.55, .05, 17.75, 3.6), s.box(18.55, .05, 23.7, 3.6), s.box(24.5, .05, 27.5, 3.6)]
h.face(B, DEEP, LOW, low)
shop(low[0], (2.3, 4.0), glass="glass")
shop(low[1], (7.9, 9.3), glass="glass")
flat(D, 10.45, 11.8, 0, 3.6, .01)
shop(low[2], (13.5, 16.4))
shop(low[3], (20.25, 21.35))
shop(low[4], (26.0,))
flat("sash", 13.38, 13.42, .9, 1.9, -.13)
flat("sash", 21.18, 21.22, .9, 1.9, -.13)
flat(D, 20.3, 21.3, 2.55, 2.65, -.16)
for a, b in ((.4, 5.9), (6.5, 11.9), (12.5, 17.8), (18.5, 23.8), (24.45, 27.6)):
    f.box(C, a, b, 3.62, LOW - .05, 0, .07, (4,))
f.box("sash", 18.75, 19.75, 2.85, 3.3, -.19, -.1, (4,))
h.sign("GOSH", 18.8, 19.7, 2.9, 3.25, -.09, D)
f.box(D, 24.05, 24.12, 4.0, 4.7, 0, .27)
h.goods(18.7, 26.5, (.7, 1.25, 1.8, 2.35), (W0, G, "sash", "stucco:lime"), 12)
h.goods(14, 17.4, (.5,), (D, "sash", W0), 6)
f.box(C, 0, h.W, H - .08, H + .05, -.45, .06)
hedge([1, 2.6, 4.2, 5.8, 7.6, 9.4, 11.2, 13.6, 16.2, 18.2, 20, 21.8, 23.6, 25.4])
# Peter Street.
h.use(1)
f, g = h.f, .13
strip = s.box(8.15, g, 9.1, H - .6)
holes = [frame(.15, 1.85, (1.35, 1.8), (1.33,)), frame(11.7, 15.75, (14.45, 15.7), (14.43, 12.75)), tiles(9.95, 11.5, 9), strip]
rib = [s.box(3.4, a, 7.25, b) for a, b in ((5.1, 6.45), (8.6, 10.05), (12.0, 13.5))]
h.face(B, LOW, H, holes + rib)
low = [s.box(.15, g, 1.85, 3.6), s.box(3.6, g + .1, 7.25, 3.4), s.box(9.9, g, 15.7, 3.6), strip]
h.face(B, DEEP, LOW, low)
for w in rib:
    x0, y0, x1, y1 = w.bounds
    pane(w, D, 1, (), -.1, D, out=.2)
    f.relief(D, w.buffer(.1, join_style="mitre").difference(w), 0, .2)
    flat(G, x0 + 1.0, x0 + 1.95, y0, y1, -.09)
    flat(D, x0 + 1.95, x0 + 2.05, y0, y1, -.08)
pane(strip, B, 1, (.22, .33, .45, .56, .68, .8, .9), -.3, D)
flat(W0, 8.2, 9.05, g, 3.3, -.25)
flat("sash", 8.95, 8.98, 1.1, 1.5, -.24)
shop(low[0], (), g)
shop(low[1], (4.9, 6.2), g)
shop(low[2], (12.6, 14.25), g)
flat(C, 14.35, 15.55, g + .2, 3.3, -.17)
pane(s.box(14.5, 1.3, 15.4, 3.0), C, 1, (), -.16, D, "glass", .05, out=-.16)
f.box(C, 9.9, 15.8, 3.62, LOW - .05, 0, .07, (4,))
f.box("sash", 4.1, 5.3, 2.85, 3.25, -.19, -.1, (4,))
h.sign("GOSH", 4.15, 5.25, 2.9, 3.2, -.09, D)
h.goods(3.6, 7.2, (.7, 1.25, 1.8, 2.35), (W0, G, "sash", "stucco:lime"), 7)
f.box(C, 0, h.W, H - .08, H + .05, -.45, .06)
hedge([2, 4, 6, 9.8, 11.8, 13.8])
h.save()
