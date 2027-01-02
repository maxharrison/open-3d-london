from block import *

ST, IN, D, J = "stone", "stucco:in", "sash:dark", "stone:joint"
h = Block("68", BASE | {ST: (0xdcd5c8, 0, .8), IN: (0xdfe2dc, 0, .9), D: (0x332b28, .1, .5), J: (0xb5ab9b, 0, .9), "stone:base": (0xa39b92, 0, .9),
                        "lamp": (0xfff0c8, 0, .4), "wood": (0x8a6a48, 0, .7)}, [(0, 1, 0, -1)] * 2, 18.2)
# There is no picture of the back in Bridle Lane: it stays plain.
h.sides = h.sides[:1]
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
F = h.f
at = lambda q, d: F.a + F.along * q - F.out * (d - .12)
h.slab = lambda d0, d1, a=-60: h.plan.intersection(s.Polygon([at(a, d0), at(60, d0), at(60, d1), at(a, d1)]))
f, W, H = h.f, h.W, 18.2
A, B, LOW = 1.85, 11.35, 13.0
M = 5.9
h.parts(5.0, [(0, A, LOW, ST, "slate"), (A, W, H, ST, "slate")], inner=IN)
h.prism(ST, h.slab(2.5, 24, A), LOW - .4, 22.9, "slate")
h.prism(ST, h.slab(24, 60, A), LOW - .4, 20.3, "slate")
EN = lambda t, d: tuple(f.a + f.along * t + f.out * d)


def seg(x0, x1, y0, y1, rise, n=6):
    t = np.linspace(0, 1, n + 1)
    return s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * q, y1 - rise * (2 * q - 1) ** 2) for q in t)])


# The low entrance bay at the left.
slim = [R(.75, 1.5, 5.75, 8.0), R(.75, 1.5, 8.8, 11.1)]
door = R(.4, 1.7, .05, 3.3)
h.face(ST, DEEP, LOW, slim + [door], 0, 0, A)
for w in slim:
    h.win(w, ST, 1, 1, -.2, None, D)
h.door(door, ST, D, 0, -.35, True, D, "lamp")
f.box(ST, 0, A, 4.1, 5.3, 0, .15)
f.box(D, 0, A, LOW, LOW + .08, -.5, .08)
# Two stone bays with a wide window on each floor, and the glass between them.
ups, low = [], []
for a, b in ((2.65, 5.2), (12.1, 14.65)):
    ups += [R(a, b, 6.5, 8.1), R(a, b, 9.45, 11.1), seg(a, b, 12.35, 14.15, .5), R(a + .5, b - .5, 16.35, 17.1)]
    low.append(R(a, b, .1, 4.8))
mid = R(M + .1, B - .1, .1, 4.8)
h.face(ST, DEEP, H, ups + low + [mid], 0, A, W)
for w in ups:
    h.win(w, ST, 1, 1, -.22, None, D)
    x0, y0, x1, y1 = w.bounds
    if y1 < 15:
        for x in (x0 + .5, x1 - .4):
            f.box(D, x - .08, x + .08, y0, y1 - (.3 if y0 > 12 else 0), -.22, -.1, (0, 1, 4))
for a, b in ((A, 2.55), (5.3, M), (B, 12.0), (14.75, W)):
    for y in (1.0, 1.8, 2.6, 3.4, 4.2, 6.2, 7.0, 7.8, 8.6, 9.4, 10.2, 11.0, 11.8):
        f.relief(J, R(a, b, y, y + .03), .01, .01, "none")
    f.relief("stone:base", R(a, b, 0, .8), .01, .01, "none")
    c = (a + b) / 2
    ring = s.Point(c, 13.6).buffer(.2, quad_segs=2)
    f.relief(J, ring, 0, .05)
    f.box(ST, c - .2, c + .2, 4.3, 5.1, 0, .12, (4,))
for a, b in ((A, M), (B, W)):
    f.cornice(ST, a, b, 15.2, 15.9, .5)
    f.cornice(ST, a, b, 17.6, H, .4)
    f.row(ST, a + 1.0, b - 1.0, .4, .2, 14.6, 15.0, 0, .12)
f.box(ST, A, W, 5.15, 5.45, 0, .15)
# The angled glass bay.
pts = [(M + .15, 0), (M + .95, .6), (B - .95, .6), (B - .15, 0)]
poly = s.Polygon([(pts[0][0], -.1), *pts, (pts[-1][0], -.1)])


def slab(name, y0, y1, grow):
    q = [EN(*c) for c in list(poly.buffer(grow, join_style="mitre").exterior.coords)[:-1]]
    h.m.prism(name, q, y0, y1)
    v = [np.array([e, y0, -n]) for e, n in q]
    t = [[v[0], v[i], v[i + 1]] for i in range(1, len(v) - 1)]
    h.m.add(name, [k if np.cross(k[1] - k[0], k[2] - k[0])[1] < 0 else k[::-1] for k in t])


slab(ST, 5.9, 17.7, 0)
slab(ST, 17.6, 17.95, .15)
slab(ST, 14.45, 14.75, .1)
for a, b in ((6.0, 8.25), (8.75, 11.2), (11.7, 14.3), (15.0, 17.4)):
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        g = Front(h.m, EN(*p), EN(*q), inside=EN((M + B) / 2, -4))
        L, n = g.length, 3 if k == 1 else 1
        g.relief("glass", R(0, L, a, b), .02, .02, "none")
        edge = R(0, L, a, b)
        g.relief(D, edge.difference(edge.buffer(-.06, join_style="mitre")), .04, .04, "none")
        for i in range(1, n):
            g.relief(D, R(L * i / n - .03, L * i / n + .03, a, b), .04, .04, "none")
# The tall ground floor windows with a pale band at door height.
for w, n in ((low[0], 2), (mid, 4), (low[1], 2)):
    h.shopwin(w, ST, n, D)
    x0, y0, x1, y1 = w.bounds
    f.relief("sash", R(x0 + .06, x1 - .06, 2.45, 2.85), -.11, -.11, "none")
    for y in (2.4, 2.85):
        f.box(D, x0, x1, y, y + .08, -.16, -.06, (4,))
c = (M + B) / 2
for q in (-1.05, 0, 1.05):
    f.box(D, c + q - .06, c + q + .06, .05, 2.4, -.16, -.04, (0, 1))
f.box("stone:base", 3.0, 5.0, .04, .9, -1.9, -1.5, (0,))
h.counter(7.2, 10.0)
h.cafe(12.8, -1.2)
h.cafe(14.0, -1.7)
h.lights(2.5, 14.8, 4.2, -1.2, 6)
h.save()
