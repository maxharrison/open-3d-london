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


B, C, K, S, WD = "brick", "stucco", "stone:black", "stone", "wood"


def bay(x0, x1, y0, y1, cols=3, cant=.38):
    """A white bay window that stands forward in its opening."""
    f = h.f
    w = s.box(x0, y0, x1, y1)
    f.reveal(C, w, -.42, 0)
    p = [(x0, -.4), (x0 + cant, -.06), (x1 - cant, -.06), (x1, -.4)]
    tr = y0 + (y1 - y0) * .6

    def sheet(name, a, b, h0, h1, off=0):
        q = [f.at(a[0], h0, a[1] + off), f.at(b[0], h0, b[1] + off), f.at(b[0], h1, b[1] + off), f.at(a[0], h1, a[1] + off)]
        t = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        f.m.add(name, t[:, ::-1] if f.flip else t)
    for a, b in zip(p, p[1:]):
        sheet("glass", a, b, y0, y1)
        for u, v in ((y0, y0 + .12), (tr - .05, tr + .05), (y1 - .3, y1)):
            sheet("sash", a, b, u, v, .02)
    for a, b in ((p[1], p[2]),):
        for k in range(cols + 1):
            c = a[0] + (b[0] - a[0]) * k / cols
            flat("sash", c - .06, c + .06, y0, y1, -.03)
        for k in range(cols):
            l, r = a[0] + (b[0] - a[0]) * k / cols, a[0] + (b[0] - a[0]) * (k + 1) / cols
            flat("sash", l, r, y1 - .55, y1 - .5, -.035)
    return w


def sidewin(x0, x1, y0, y1, cols=2):
    w = s.box(x0, y0, x1, y1)
    pane(w, C, cols, (.6, .8), -.25, ring=.08, bar=.07)
    return w


def column(c):
    f, r, d = h.f, .23, -.02
    f.box(K, c - .33, c + .33, 0, .95, -.1, .24, (0, 4))
    f.lathe(K, c, d, [(.27, .95), (r, 1.15), (r * .9, 3.95), (.27, 4.1)], 8)
    f.box(K, c - .3, c + .3, 4.1, 4.25, -.1, .25, (4,))


def striped(a, b):
    """Red brick with white stones."""
    f = h.f
    f.box(B, a, b, L1, H, 0, .1, (0, 1, 4))
    for y0, y1, n in ((L1 + .75, L2 - .35, 3), (L2 + .9, L3 - .1, 3), (L3 + .65, H - .5, 2)):
        for k in range(n):
            y = y0 + (k + .3) * (y1 - y0) / n
            f.box(C, a - .01, b + .01, y, y + (y1 - y0) / n * .45, 0, .115, (0, 1, 4))
    for y in (L2 - .2, L3):
        f.box(C, a - .06, b + .06, y, y + .95 if y < L3 else y + .6, 0, .2, (4,))


def balusters(x0, x1, y, high=.75, d=.06):
    f = h.f
    f.box(C, x0, x1, y, y + .12, 0, d + .06, (0, 4))
    f.box(C, x0, x1, y + high - .12, y + high, 0, d + .08, (4,))
    flat(S, x0, x1, y + .12, y + high - .12, .02)
    n = round((x1 - x0) / .24)
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        flat(C, c - .055, c + .055, y + .12, y + high - .12, d)


def entablature():
    """The moulded stone beam over the shops."""
    f, W = h.f, h.W
    h.face(C, 4.25 + UP, L1, [])
    f.cornice(C, 0, W, 4.6 + UP, L1, .26, ends=False)
    f.cornice(C, 0, W, L3 - .35, L3, .3, ends=False)
    f.cornice(C, 0, W, H - .4, H, .3, ends=False)


h = Long("77", BASE | {B: (0x7a4038, 0, .9), C: (0xe6e0d2, 0, .85), K: (0x26282a, .1, .3), S: (0xa39c8f, 0, .9), WD: (0x6b3f22, 0, .6), "red": (0xa8452e, 0, .6), "slate": (0x42464b, .1, .7), "lamp": (0xffcf70, 0, .4), "sash:gold": (0xa8813c, .1, .5)},
         [(0, 1, 1, 0)], 13.87)
UP, H = .07, 13.87                  # the pavement is 7 cm lower than at number 4, and the floors run through
L1, L2, L3 = 5.47, 8.17, 11.27
f, W = h.f, h.W
h.body(B, 4.25, inner="in", floor=WD, cap=0)
h.prism("slate", h.slab(2, 8), H - .35, 16.9)
holes = []
for y0, y1 in ((L1 + .2, L2 - .25), (L2 + .2, L3 - .4), (L3 + .25, H - .5)):
    holes += [bay(1.1, 3.15, y0, y1), bay(4.3, 6.55, y0, y1)]
h.face(B, L1, H, holes)
for a, b in ((.3, 1.0), (3.3, 4.15), (6.7, 7.55)):
    striped(a, b)
entablature()
for a, b in ((1.05, 3.2), (4.25, 6.6)):
    balusters(a, b, L2 - .1)
balusters(.1, 7.85, L1)
for c in (.45, 2.3, 5.1, 7.5):
    f.box(C, c - .25, c + .25, L1, L1 + .85, 0, .2, (0, 4))
# Ground floor: the restaurant, and the door of number 3.
w1, sd, door = s.box(.7, .35, 3.55, 3.2), s.box(3.7, .05, 4.7, 3.2), s.box(5.6, .05, 7.05, 4.1)
h.face(K, DEEP, 4.32, [w1, sd, door])
for c in (.33, 5.1, 7.5):
    column(c)
pane(w1, K, 2, (), -.15, "sash:gold", "clear", .1, .14)
h.door(sd, K, K, .5, -.2, True, K)
f.box("slate", .65, 4.78, 3.25, 4.2, 0, .1, (4,))
h.sign("SHORYU", .9, 2.9, 3.5, 3.95, .11, "sash", .13)
for k in range(8):
    f.box("lamp", .9 + k * .33, 1.1 + k * .33, 2.55, 2.95, -.6, -.42, (4,))
for c in (1.4, 2.9):
    h.cafe(c, -1.1)
h.counter(1.0, 4.4, WD, K)
h.goods(1.0, 4.4, (1.7, 2.2), (WD, "sash", "sash:gold"), 7)
f.reveal(K, door, -.3, 0)
flat(K, 5.6, 7.05, .05, 4.1, -.3)
p = s.box(5.68, 3.25, 6.97, 4.0)
f.relief("slate", p, -.28, -.28, "none")
for a in (5.7, 6.35):
    for y0, y1 in ((.2, 1.0), (1.15, 1.6), (1.75, 3.0)):
        p = s.box(a, y0, a + .6, y1)
        f.relief("slate", p.difference(p.buffer(-.05, join_style="mitre")), -.28, -.28, "none")
# The reeded panel under the stone beam over the door.
for k in range(5):
    flat(S, 5.6, 7.05, 4.4 + k * .045, 4.42 + k * .045, .02)
h.save()
