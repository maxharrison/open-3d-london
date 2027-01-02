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


Y, C, D, S, N = "brick", "stucco", "sash:dark", "stone", "brick:brown"
h = Long("88", BASE | {Y: (0xb58a3e, 0, .9), N: (0x8d7350, 0, .9), C: (0xe8e5dc, 0, .85), D: (0x2c2c2d, 0, .6), S: (0xaaa69b, 0, .8),
                       "in": (0xae9a7c, 0, .9), "wood": (0x7a5a3c, 0, .7), "green": (0x3f6a38, 0, .9)}, [(0, 1, 1, 0)], 4.5)
head, H, M, E = 4.45, 15.6, 18.9, 28.6
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": 4.4}]
h.body(C, head, cap=0)
f, W = h.f, h.W
core = h.plan.difference(h.strips(.42))
q = lambda t, d: f.a + f.along * t + f.out * d
for a, b, high, wall in ((-9, M, H, Y), (M, E, 16.0, Y), (E, W + 9, H, N)):
    for d0, d1, top in ((9, -10, high - .3), (-10, -12, 11.0)):
        h.prism(wall, core.intersection(s.Polygon([q(a, d0), q(b, d0), q(b, d1), q(a, d1)])), 4.1, top, "slate")
h.prism("slate", h.slab(3, 8).difference(h.plan.exterior.buffer(.6)), H - .35, 17.4)
ROWS = ((5.2, 7.2), (8.5, 10.5), (11.7, 13.65))
# The long house: five bays of two windows.
holes, bays = [], [1.89 + 3.78 * k for k in range(5)]
for c in bays:
    for y0, y1 in ROWS:
        box = s.box(c - 1.35, y0 - .55, c + 1.35, y1 + .2)
        two = [s.box(c - 1.2, y0, c - .13, y1), s.box(c + .13, y0, c + 1.2, y1)]
        holes.append(box)
        f.reveal(C, box, -.15, .05)
        f.relief(C, box, -.15, -.15, "none")
        flat(S, c - 1.2, c + 1.2, y0 - .42, y0 - .36, -.14)
        for w in two:
            pane(w, C, 2, (.76,), -.14, ring=0, out=None, bar=.07)
h.face(Y, 4.5, H, holes, 0, 0, M)
for y in (4.55, 7.55, 10.8):
    f.box(C, 0, M, y - .15, y + .2, 0, .1, (4,))
for a, b in ((0, .2), (M - .2, M)):
    f.box(C, a, b, 4.5, H, 0, .08, (0, 1, 4))
f.box(C, 0, M, 13.95, 14.9, 0, .08, (1, 4))
f.cornice(C, 0, M, 14.9, H, .4)
for k in range(36):
    flat(S, .2 + k * .52, .42 + k * .52, 14.68, 14.86, .09)
low = [s.box(c - 1.2, 1.35, c + 1.2, 4.0) for i, c in enumerate(bays) if i != 2]
c = bays[2]
door = arch(c - .75, c + .75, .05, 3.5, .65, 6)
h.face(C, DEEP, 4.5, low + [door], 0, 0, M)
for w in low:
    pane(w, C, 2, (.8,), -.18, "sash", "glass", .07, .3)
for k in range(1, 7, 2):                               # the joints of the plaster
    for i, a in enumerate(bays[:-1]):
        flat(S, a + 1.35, bays[i + 1] - 1.35, k * .58, k * .58 + .03, .01)
f.reveal(C, door, -.35, .06)
f.relief(C, arch(c - 1.0, c + 1.0, .05, 3.8, .7, 6).difference(door), .06, .06, "none")
f.relief(D, door, -.35, -.35, "none")
f.relief("glass", arch(c - .65, c + .65, 2.55, 3.4, .55, 4), -.33, -.33, "none")
for a in (c - .62, c + .07):
    for y0, y1 in ((.25, 1.1), (1.25, 2.35)):
        p = s.box(a, y0, a + .55, y1)
        f.relief(S, p.difference(p.buffer(-.03, join_style="mitre")), -.33, -.33, "none")
f.box(C, c - 1.45, c + 1.45, 4.35, 5.0, 0, .2, (4,))
for a, b in ((.2, c - 1.2), (c + 1.2, M)):
    f.railing("iron", a, b, 0, 1.0, .2, .55)
# The house of 1923, with its curved head and a stone shop front of two floors.
w0 = lambda *v: s.box(M + v[0], v[2], M + v[1], v[3])
holes = []
for y0, y1 in ROWS[1:]:
    y0, y1 = y0 + .15, y1 + .1
    for a, b, n in ((1.2, 2.75, 2), (4.0, 6.1, 4), (7.35, 8.85, 2)):
        w = w0(a, b, y0, y1)
        holes.append(w)
        pane(w, C, n, (.76,), -.15, ring=0, out=.05)
        f.relief(C, w.buffer(.2, join_style="mitre").difference(w), .05, .05, "none")
h.face(Y, 8.2, 16.0, holes, 0, M, E)
f.box(C, M, E, 10.85, 11.1, 0, .1, (4,))
f.box(C, M, E, 14.2, 15.2, 0, .08, (1, 4))
f.cornice(C, M, E, 15.2, 16.0, .4)
mid = M + 5.05
head2 = arch(mid - 1.7, mid + 1.7, 14.2, 17.1, 1.0, 8)
f.relief(C, head2, -.4, .3)
f.relief(S, head2.difference(head2.buffer(-.14)).intersection(s.box(0, 15.9, W, 20)), .31, .31, "none")
h.sign("1923", mid - .9, mid + .9, 14.95, 15.5, .31, S, .16)
mez = [w0(1.0, 2.75, *ROWS[0]), w0(3.6, 6.3, *ROWS[0]), w0(7.0, 8.75, *ROWS[0])]
win, dr = w0(1.0, 6.2, .7, 3.9), w0(7.3, 8.5, .05, 3.9)
h.face(C, DEEP, 8.2, mez + [win, dr], 0, M, E)
for w, n in zip(mez, (2, 3, 2)):
    pane(w, C, n, (.75,), -.18, ring=.06)
pane(win, C, 5, (.72,), -.18, "sash", "clear", .07, .08)
for k in range(5):
    a = M + 1.0 + k * 1.04
    o = s.box(a, 3.1, a + 1.04, 3.9)
    f.relief(C, o.difference(s.Point(a + .52, 3.35).buffer(.44, quad_segs=2)), -.14, -.14, "none")
pane(dr, C, 1, (.78,), -.35, D, "slate", .1)
for a, b in ((.15, .85), (2.9, 3.45), (6.4, 6.9), (8.85, 9.55)):
    f.box(C, M + a, M + b, 0, 7.6, 0, .09, (0, 1, 4))
f.cornice(C, M, E, 4.15, 4.7, .24)
f.cornice(C, M, E, 7.55, 8.25, .35)
# The dark house at the right end.
w0 = lambda *v: s.box(E + v[0], v[2], E + v[1], v[3])
holes = []
for y0, y1 in ROWS:
    for a, b, n in ((.85, 2.4, 2), (3.4, 6.6, 3), (7.6, 9.05, 2)):
        w = w0(a, b, y0, y1)
        holes.append(w)
        pane(w, D, n, (.72,), -.18, D, ring=0, bar=.1, out=.05)
        f.relief(D, w0(a - .15, b + .15, y0 - .8, y1 + .2).difference(w), 0, .05, "none")
h.face(N, 4.5, H, holes, 0, E, W)
for y in (7.5, 10.75):
    f.box(D, E, W, y - .1, y + .12, 0, .12, (4,))
f.box(D, E, W, 13.9, 14.9, 0, .1, (1, 4))
f.cornice(D, E, W, 14.9, H, .4)
win, d1, d2 = w0(3.4, 6.6, .8, 3.5), w0(1.1, 2.3, .05, 3.5), w0(7.6, 8.8, .05, 3.5)
h.face(D, DEEP, 4.5, [win, d1, d2], 0, E, W)
pane(win, D, 1, (), -.18, D, "clear", .1)
for d in (d1, d2):
    pane(d, D, 1, (.8,), -.3, D, "slate", .1)
f.cornice(D, E, W, 4.1, 4.6, .24)
for a, b in ((.1, .8), (2.5, 3.2), (6.8, 7.4), (9.1, 9.8)):
    f.box(D, E + a, E + b, 0, 4.1, 0, .1, (0, 1, 4))
h.goods(E + 3.5, E + 6.5, (1.2, 1.9), ("sash", "green", "wood"), 5)
h.save()
