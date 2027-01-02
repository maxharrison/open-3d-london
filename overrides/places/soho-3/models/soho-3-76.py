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


h = Long("76", BASE | {B: (0x7a4038, 0, .9), C: (0xe6e0d2, 0, .85), K: (0x26282a, .1, .3), S: (0xa39c8f, 0, .9), WD: (0x6b3f22, 0, .6), "red": (0xa8452e, 0, .6), "lamp": (0xffcf70, 0, .4), "sash:gold": (0xa8813c, .1, .5)},
         [(0, 1, 1, 0)], 13.8)
UP, H = 0, 13.8
L1, L2, L3 = 5.4, 8.1, 11.2
f, W = h.f, h.W
h.body(B, 4.2, cap=0)
h.prism("slate", h.slab(1.5, 9), H - .35, 14.2)
h.chimneys(B, H)
holes = []
for y0, y1 in ((L1 + .2, L2 - .25), (L2 + .2, L3 - .4), (L3 + .25, H - .5)):
    holes += [sidewin(1.42, 2.05, y0, y1), bay(2.95, 5.55, y0, y1, 4), sidewin(6.5, 8.0, y0, y1, 3)]
h.face(B, L1, H, holes)
for a, b in ((.15, 1.3), (2.15, 2.85), (5.65, 6.4), (8.1, 9.7)):
    striped(a, b)
entablature()
for a, b in ((1.36, 2.1), (2.9, 5.6), (6.45, 8.05)):
    balusters(a, b, L2 - .1)
balusters(.3, 9.9, L1)
for c in (.45, 2.5, 6.0, 9.5):
    f.box(C, c - .25, c + .25, L1, L1 + .85, 0, .2, (0, 4))
# Ground floor: a closed black shop front, and the great door of number 4.
door = s.box(6.55, .05, 9.1, 4.15)
h.face(K, DEEP, 4.25, [door])
for c in (.4, 6.0, 9.65):
    column(c)
for k in range(5):
    a = .9 + k * .94
    p = s.box(a, 3.35, a + .84, 4.0)
    f.relief("slate", p.difference(p.buffer(-.05, join_style="mitre")), .03, .03, "none")
for a, b in ((1.5, 3.1), (3.2, 5.5)):
    p = s.box(a, .5, b, 3.2)
    f.relief("slate", p.difference(p.buffer(-.05, join_style="mitre")), .03, .03, "none")
f.box("red", .95, 1.18, .6, 3.1, 0, .04, (4,))
f.box("red", 1.22, 1.45, .6, 3.1, 0, .04, (4,))
f.reveal(K, door, -.3, 0)
flat(C, 6.55, 9.1, 3.3, 4.15, -.3)
flat(K, 7.8, 7.86, 3.3, 4.15, -.28)
f.box(K, 6.55, 9.1, 3.2, 3.3, -.3, -.2, (4,))
flat(K, 6.55, 9.1, .05, 3.2, -.3)
for a in (6.7, 7.85):
    flat(WD, a, a + 1.1, .05, 3.15, -.28)
    for i in (0, 1):
        for k in range(5):
            p = s.box(a + .1 + i * .48, .2 + k * .58, a + .52 + i * .48, .68 + k * .58)
            f.relief(K, p.difference(p.buffer(-.05, join_style="mitre")), -.26, -.26, "none")
f.box("lamp", 7.75, 7.9, 3.3, 3.45, -.2, -.05, (4,))
h.save()
