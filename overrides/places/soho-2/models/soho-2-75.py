import copy

from block import *


def step(h, d):
    """Draw on a plane that stands d metres in front of the wall."""
    g = copy.copy(h.f)
    g.a, g.b = g.a + g.out * d, g.b + g.out * d
    h.f = g
    return g


def flat(f, name, x0, x1, h0, h1, d=.012):
    f.relief(name, s.box(x0, h0, x1, h1), d, d, "none")


def win(self, w, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """A light window: a pane on a plate of the colour of the frame, with its bars on top."""
    f = self.f
    x0, h0, x1, h1 = w.bounds
    f.reveal(wall, w, d, 0)
    if glass == "clear":
        f.relief(wood, w.difference(w.buffer(-.06, join_style="mitre")), d, d + .03, "none")
        f.relief(glass, w, d, d, "none")
    else:
        flat(f, wood, x0, x1, h0, h1, d)
        flat(f, glass, x0 + .06, x1 - .06, h0 + .06, h1 - .06, d + .012)
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        flat(f, wood, c - .018, c + .018, h0 + .05, h1 - .05, d + .025)
    for k in range(1, rows):
        c = h0 + (h1 - h0) * k / rows
        flat(f, wood, x0 + .05, x1 - .05, c - .018, c + .018, d + .025)
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.02, .09, (0, 3, 4, 5))


Block.win = win


def rail(f, x0, x1, h0, h1, d, pitch=.28):
    """A railing of flat bars."""
    for h in (h0 + .1, h1 - .1):
        f.box("iron", x0, x1, h, h + .05, d - .02, d + .02, (3, 4, 5))
    n = max(2, round((x1 - x0) / pitch))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        flat(f, "iron", c - .014, c + .014, h0, h1, d)


B, C, K = "brick", "stone", "stone:line"
h = Block("75", BASE | {B: (0x84402f, 0, .9), C: (0xd3cfc2, 0, .8), K: (0x8b877b, 0, .9), "black": (0x1d2326, 0, .5), "brick:red": (0xe23a2c, 0, .5),
                        "lamp": (0xff8a50, 0, .4), "in": (0xb5493b, 0, .8)}, [(35, 1145, 1045, 140)], 16.6)
H, head = h.H, 4.7
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(B, head)
f, X, Y, W = h.f, h.X, h.Y, h.W
h.prism("slate", h.slab(1.2, 60).buffer(-.02), H - .3, 18.3)
cols = [(128, 176), (258, 306), (388, 432), (745, 792), (876, 924), (1008, 1058)]
tri = [(516, 542), (565, 614), (637, 661)]
r3 = h.wins(cols, 218, 345) + h.wins(tri, 218, 345)
r2 = h.wins(cols, 440, 560) + h.wins(tri, 440, 560)
r1 = h.wins(cols, 642, 762) + h.wins(tri, 642, 762)
ups = r3 + r2 + r1
base = Y(772)
h.face(B, base, H, ups)
for w in ups:
    h.win(w, C, 1, 2, -.25, None)
for row, y0 in ((r3, 205), (r2, 428), (r1, 630)):
    for w in row[:6]:
        f.relief(C, w.buffer(.2, join_style="mitre").difference(s.box(w.bounds[0], -9, w.bounds[2], w.bounds[3])).intersection(s.box(0, w.bounds[1], W, 99)), .04, .04, "none")
    g = s.box(row[6].bounds[0] - .2, row[6].bounds[1], row[8].bounds[2] + .2, row[6].bounds[3] + .2).difference(s.union_all(row[6:]))
    f.relief(C, g, .05, .05, "none")
    if row is not r1:
        for w in row[:6]:
            f.box(C, w.bounds[0] - .24, w.bounds[2] + .24, w.bounds[1] - .15, w.bounds[1], 0, .12, (0, 3, 4, 5))
        f.box(C, row[6].bounds[0] - .24, row[8].bounds[2] + .24, row[6].bounds[1] - .15, row[6].bounds[1], 0, .14, (4,))
for w in r1[:6]:
    x0, _, x1, y1 = w.bounds
    f.box(C, x0 - .3, x1 + .3, y1 + .2, y1 + .5, 0, .08, (0, 1, 4))
    f.box(C, x0 - .45, x1 + .45, y1 + .5, y1 + .68, 0, .3, (4,))
    for c in (x0 - .24, x1 + .24):
        f.box(C, c - .09, c + .09, y1, y1 + .5, .04, .22, (1, 4))
# The middle window with its columns and curved head.
x0, x1, y1 = r1[6].bounds[0], r1[8].bounds[2], r1[6].bounds[3]
f.cornice(C, x0 - .45, x1 + .45, y1 + .45, y1 + .68, .32)
f.box(C, x0 - .2, x1 + .2, y1 + .2, y1 + .45, 0, .1, (4,))
f.gable(C, X(537), X(643), y1 + .68, .45, 0, .36, True)
for c in (554, 628):
    f.lathe(C, X(c), .14, [(.14, base), (.11, y1), (.18, y1 + .2)], 5, half=True)
# Stone ends, bands and the great cornice.
for a, b in ((0, X(93)), (X(1097), W)):
    f.box(C, a, b, base, Y(205), 0, .07, (4,))
    for k in range(10):
        y = base + .3 + k * .9
        flat(f, K, a, b, y, y + .04, .078)
f.box(C, X(93), X(1097), Y(388), Y(365), 0, .05, (4,))
f.box(C, 0, W, Y(205), Y(188), 0, .1, (4,))
f.box(C, 0, W, Y(188), Y(166), 0, .05, (0, 1, 3, 4, 5))
for k in range(18):
    c = (k + .5) * W / 18
    f.box(C, c - .15, c + .15, Y(188), Y(166), .05, .42, (1, 4))
f.cornice(C, 0, W, Y(166), H + .1, .65, ends=True)
for c in (197, 367, 586, 806, 984):
    f.box("slate", X(c) - .65, X(c) + .65, H - .2, 18.6, -3, -1.0, (0, 4))
    f.relief("glass", s.box(X(c) - .5, H + .3, X(c) + .5, 18.4), -.99, -.99, "none")
f.box("brick", 0, .7, H - .3, 20.2, -3.2, -1.3, (0,))
f.box(C, -.0, .75, 20.2, 20.35, -3.25, -1.25)
# The ground floor of banded stone.
R = (X(203) - X(133)) / 2
arch = lambda c, h0, y=862: f.opening(X(c), R, h0, Y(y), True, 6)
d1, d2, w1, w2 = arch(168, .15), arch(835, .15), arch(361, Y(975)), arch(1029, Y(975))
main = s.box(X(555), .12, X(635), Y(862))
slots = h.wins([(502, 515), (676, 692)], 865, 958)
holes = [d1, d2, w1, w2, main, *slots]
h.face(C, DEEP, base, holes)
for y in (820, 850, 880, 910, 940, 970, 1000):
    f.relief(K, s.box(0, Y(y), W, Y(y) + .045).difference(s.union_all([q.buffer(.25, join_style="mitre").envelope for q in holes[:4]] + [s.box(X(497), 0, X(722), 9)])), .012, .012, "none")
for c in (168, 361, 835, 1029):
    for a in (-52, -26, 0, 26, 52):
        t = np.radians(90 + a)
        e = .55 + .4 * abs(a) / 52
        p0 = (X(c) + (R + .05) * np.cos(t), Y(862) - R + (R + .05) * np.sin(t))
        q0 = (X(c) + (R + e) * np.cos(t) * 1.25, Y(862) - R + (R + e) * np.sin(t))
        line(f, K, p0, q0, .04, .012)
for w, isdoor in ((d1, 1), (d2, 1), (w1, 0), (w2, 0)):
    x0, y0, x1, y1 = w.bounds
    t, c = y1 - R, (x0 + x1) / 2
    f.reveal(C, w, -.25)
    f.relief("glass" if isdoor else "clear", w, -.25, -.25, "none")
    if not isdoor:
        f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.22, -.22, "none")
    f.box("sash", x0, x1, t - .05, t + .05, -.25, -.18)
    ring = s.Point(c, t + .32).buffer(.27, quad_segs=2)
    f.relief("sash", ring, -.225, -.225, "none")
    f.relief("black", s.Point(c, t + .32).buffer(.2, quad_segs=2), -.215, -.215, "none")
    if isdoor:
        f.box("black", x0, x1, y0, t - .05, -.25, -.2)
        for b0, b1 in ((.3, 1.1), (1.25, t - .2)):
            flat(f, "slate", x0 + .12, x1 - .12, b0, b1, -.19)
    else:
        for a in (x0 + .34, x1 - .34):
            f.box("sash", a - .05, a + .05, y0, t, -.25, -.2, (0, 1, 4))
for w in slots:
    f.reveal(C, w, -.2)
    f.relief("clear", w, -.2, -.2, "none")
f.cornice(C, 0, W, base - .12, base + .1, .14, ends=False)
# The porch with its columns and pediment.
e0, e1 = Y(856), Y(812)
for c in (525, 664):
    f.box(C, X(c) - .26, X(c) + .26, DEEP, .6, 0, .27)
    f.lathe(C, X(c), .07, [(.22, .6), (.17, e0 - .2), (.25, e0)], 5, half=True)
    f.box(C, X(c) - .3, X(c) + .3, e0, e1, 0, .3)
for a, b in ((445, 548), (640, 742)):
    f.box(C, X(a), X(b), e1 - .05, e1 + .15, 0, .3, (4,))
    c = 490 if a < 500 else 708
    f.box(C, X(c) - .17, X(c) + .17, .1, e1, 0, .12, (4,))
f.pediment(C, X(483), X(697), e1 + .15, Y(758) - e1 - .15, 0, .5)
f.relief(K, s.Polygon([(X(508), e1 + .2), (X(672), e1 + .2), (X(590), Y(770))]), .42, .42, "none")
x0, y0, x1, y1 = main.bounds
f.reveal(C, main, -.35)
f.box("black", x0, x1, y1 - .42, y1, -.35, -.05)
f.box("black", X(498), X(691), e0 + .12, e0 + .58, .3, .34, (4,))
h.sign("OTHERWANDER", X(503), X(686), e0 + .2, e0 + .5, .342, "brick:red", .17)
f.relief("clear", s.box(x0, y0, x1, y1 - .42), -.35, -.35, "none")
for a in (x0, x0 + .93, x1 - .06):
    f.box("black", a, a + .06, y0, y1 - .42, -.35, -.29, (0, 1, 4))
f.box(C, X(540), X(650), DEEP, .12, -.35, .27)
for a, b in ((35, 130), (206, 505), (690, 790), (925, 1140)):
    rail(f, max(.02, X(a)), min(X(b), W - .02), .1, 1.45, .24, .26)
# Behind the door: red light and plain panels.
f.box("lamp", x0 - .3, x1 + .3, .5, 2.5, -2.3, -2.2, (0,))
h.save()
