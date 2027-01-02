from big_r3 import *

C, D = "stone", "iron"
h = Big("116", BASE | EXTRA | {C: (0xa9a69d, 0, .9), D: (0x25282b, .3, .5), "stucco": (0xdcdad4, 0, .85), "lamp": (0xffcf80, 0, .4),
                             "pipe": (0xd9b9b0, 0, .6)})
h.cut(0, 1.3, 1.33), h.cut(1, 1.3, 1.33)
H, K = 9.75, .0230
Y = lambda p: (550 - p) * K
p0, g2, s2, g1, s1 = Y(190), (Y(260), Y(190)), (Y(310), Y(260)), (Y(381), Y(311)), (Y(437), Y(381))
base = s1[0]


def wing(f, a, b, n):
    """Concrete bands and two long rows of glass that stand out from the wall behind."""
    h.f = f
    f.box(D, a + .06, b - .06, base + .1, H - .2, -1.0, -.12, (0, 1))
    for y0, y1 in ((p0, H), s2, s1):
        f.box(C, a, b, y0, y1, -1.0, .1)
    for y0, y1 in (g2, g1):
        e = (b - a - .2) / n
        w = 0
        for k in range(n):
            # Every third pane is a narrow one.
            h.quad("glass", a + .1 + k * e + .04, a + .1 + (k + 1) * e - .04, y0 + .05, y1 - .06, -.1)
    for k in range(1, 3):
        x = a + (b - a) * k / 3
        for y0, y1 in ((p0, H), s2, s1):
            h.quad(D, x - .012, x + .012, y0, y1, .11)
    for q in (.25, .5):
        f.box("pipe", a + .2, b - .2, H + q, H + q + .07, -.2, -.14)
    for k in range(5):
        x = a + .25 + k * (b - a - .5) / 4
        f.box("pipe", x - .03, x + .03, H, H + .55, -.2, -.14, (0, 1, 4))


G = -1.0
# Hopkins Street
f = h.use(0, 262, 1212)
X, W = h.X, h.W
h.face(C, DEEP, H - .1, [box_(X(a), 0, X(b), y) for a, b, y in ((575, 652, 2.5), (710, 797, 2.5), (800, 883, 2.5), (985, 1180, 2.5))], -.95, .95, back=.4)
for a, b, n in ((262, 655, 8), (695, 915, 5), (955, 1212, 6)):
    wing(f, max(X(a), 0), min(X(b), W), n)
h.shop(X(575), X(652), 0, 2.5, C, D, 2, -1.15, None, .1, out=-.95, goods=3)
for a, b in ((710, 797), (800, 883), (985, 1180)):
    f.reveal(C, box_(X(a), 0, X(b), 2.5), -1.25, -.95)
h.panes((X(710), 0, X(797), 2.5), D, 2, [.45], -1.2, .08)
h.quad(D, X(800), X(883), 0, 2.5, -1.25)
h.panes((X(840), 0, X(880), 2.3), D, 1, [.5], -1.2, .1)
h.quad(D, X(985), X(1180), 0, 2.5, -1.25)
for a, b in ((655, 708), (885, 945)):
    h.quad("stucco", X(a), X(b), 0, 2.45, -.93)
f.box(C, X(1050), X(1068), 0, base, -.5, -.15, (0, 1))
# Ingestre Place
f = h.use(1, 275, 1170)
X, W = h.X, h.W
cols = (413, 560, 660, 752, 856, 1015)
bays = [(430, 553), (572, 655), (768, 850), (868, 1008)]
door = box_(X(675), 0, X(745), 2.5)
h.face(C, DEEP, H - .1, [box_(X(a), 0, X(b), 2.5) for a, b in bays] + [door], -.95, 0, W - .95, back=.4)
for a, b in bays:
    h.shop(X(a), X(b), 0, 2.5, C, D, 2, -1.15, None, .3, None, out=-.95, goods=3, deep=2.0)
    h.quad("lamp", X(a) + .3, X(b) - .3, 2.1, 2.2, -3.1)
f.reveal(C, door, -1.15, -.95)
h.panes(door, D, 3, [.8], -1.15, .08)
for p in cols:
    f.box("stucco", X(p) - .2, X(p) + .2, 0, base, -.6, -.2, (0, 1))
wing(f, 0, X(663), 8)
wing(f, X(757), W, 8)
f.box(C, X(690), X(700), Y(228), Y(200), -.95, -.8)
h.body(C, [(h.plan, H - .1)])
# The tower of flats behind.
a = h.fronts[0]
t0, t1, d0, d1, low, n, step = 5.0, 21.0, 5.0, 18.0, H - .1, 13, 2.9
top = low + .55 + n * step
h.walls(C, h.band_of(d0, d1, None, t0, t1), low, top, "slate")
h.walls(C, h.band_of(8, 13, None, 10, 16), top, top + 1.8, "slate")
q = lambda t, d: a.a + a.along * t - a.out * (d - IN)
mid = tuple(q(13, 11))
east = Front(h.m, q(t0, d0), q(t1, d0), inside=mid)
south = Front(h.m, q(t0, d1), q(t0, d0), inside=mid)
for f, L, out, inn in ((east, t1 - t0, (.19, .78), ((.32, .46), (.49, .63))), (south, d1 - d0, (.24, .75), ((.26, .31), (.69, .74)))):
    h.f = f
    for k in range(n):
        y = low + .55 + k * step
        for x0, x1 in ((0, L * out[0]), (L * out[1], L)):
            f.box(C, x0, x1, y - .45, y + 1.05, 0, .35)
            h.quad("glass", x0 + .1, x1 - .1, y + 1.05, y + 2.15, .03)
        for x0, x1 in inn:
            h.quad(D, x0 * L, x1 * L, y + 1.0, y + 2.3, .015)
            h.quad("glass", x0 * L + .08, x1 * L - .08, y + 1.05, y + 2.1, .03)
    for x0, x1 in ((0, L * out[0]), (L * out[1], L)):
        h.quad(D, x0, x1, low + .5, top - .4, .015)
        f.box(C, x0, x1, top - .5, top, 0, .35)
        for k in range(1, 4):
            x = x0 + (x1 - x0) * k / 4
            h.quad("sash", x - .05, x + .05, low + .5, top, .045)
L = d1 - d0
h.f = south
south.box(D, L * .44, L * .56, low, top, 0, .1, (0, 4))
for k in range(n):
    y = low + .55 + k * step
    for e in (0, 1.45):
        h.quad("glass", L * .44 + .07, L * .5 - .03, y + e, y + e + 1.35, .12)
        h.quad("glass", L * .5 + .03, L * .56 - .07, y + e, y + e + 1.35, .12)
h.save()
