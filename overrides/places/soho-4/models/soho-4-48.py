from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def word(text, x0, x1, h0, h1, d, name, thick):
    """Letters with cleaner edges than sign()."""
    h.f.relief(name, letters.text(text, x0, x1, h0, h1, thick).simplify(.032), d + .015, d + .015, "none")


def awn(name, a, b, top, low, out, stripes=None, n=12):
    """A thin awning with a short front edge."""
    f = h.f
    for m, lift, parts in ((name, 0, [(a, b)]), (stripes, .008, [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(1, n, 2)] if stripes else [])):
        for x0, x1 in parts:
            p = [f.at(x0, top + lift, .02), f.at(x0, low + lift, out), f.at(x1, low + lift, out), f.at(x1, top + lift, .02)]
            t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
            t = t if np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0])[1] > 0 else t[:, ::-1]
            f.m.add(m, t if m == stripes else np.concatenate([t, t[:, ::-1]]))
    f.box(name, a, b, low - .2, low, out - .02, out, (0, 1, 3, 5))


def gdoor(w, wall, leaf, n, d=-.25):
    """Glass doors to look through, under a light."""
    f = h.f
    x0, y0, x1, y1 = w.bounds
    h.cheeks(wall, w, d)
    f.relief("clear", w, d, d, "none")
    for a, b in ((y0, y0 + .22), (2.35, 2.45), (y1 - .08, y1)):
        f.relief(leaf, s.box(x0, a, x1, b), d + .02, d + .02, "none")
    for k in range(n + 1):
        c = min(max(x0 + k * (x1 - x0) / n, x0 + .05), x1 - .05)
        f.relief(leaf, s.box(c - .05, y0, c + .05, y1), d + .03, d + .03, "none")


C, K, D, Y_ = "stucco", "iron", "sash:black", "sash:gold"
h = Big("48", BASE | {C: (0xd0cac1, 0, .8), D: (0x18242b, 0, .6), Y_: (0xd0a556, 0, .5), "wood": (0x6e4c30, 0, .7), "in": (0xb59a78, 0, .9), "green": (0x4c6a3c, 0, .9)},
        {"a": ("48a", "48a", 3.4, 20.0), "b": ("48b", "48b", 1.7, 12.5), "c": ((529367.84, 180719.46), (529368.64, 180715.69), 0, 1)})
h.mass([(None, 15.5, C, "slate")], [("a", .8, 13.6, 3.3, "in", "wood"), ("b", .8, 11.8, 3.3, "in", "wood")])
FL = ((4.75, 6.95), (8.0, 9.75), (11.05, 12.35))


def head(c, half, y0, y1, rise=.26):
    """An opening with a flat curve as its head."""
    t = np.linspace(1, -1, 4)
    return s.Polygon([(c - half, y0), (c + half, y0), *[(c + half * q, y1 - rise * q * q) for q in t]])


def upper(cs, blind=(), narrow=()):
    f, holes = h.f, []
    for k, (y0, y1) in enumerate(FL):
        for i, c in enumerate(cs):
            w = head(c, .58, y0, y1)
            holes.append(w)
            if (k, i) in blind:
                h.cheeks(C, w, -.26)
                f.relief(C, w, -.26, -.26, "none")
            else:
                if (k, i) in narrow:
                    f.relief(C, w, -.3, -.3, "none")
                    h.cheeks(C, w, -.3)
                    p = s.box(c - .3, y0, c + .3, y1 - .3)
                    f.relief("sash", p, -.27, -.27, "none")
                    for a in (-.25, .03):
                        for b0, b1 in ((y0 + .06, (y0 + y1) / 2 - .2), ((y0 + y1) / 2 - .14, y1 - .36)):
                            f.relief("glass", s.box(c + a, b0, c + a + .22, b1), -.25, -.25, "none")
                else:
                    h.pane(w, C, 2, 2, -.28, sill=None)
            o = s.box(c - .74, y0, c + .74, y1 + .18)
            f.relief(C, o.difference(w), .06, .06, "none")
            f.box(C, c - .8, c + .8, y0 - .13, y0, 0, .14, (4,))
            f.relief("slate", s.Polygon([(c - .09, y1 + .22), (c + .09, y1 + .22), (c, y1 + .42)]), .08, .08, "none")
            if k == 0:
                f.box("green", c - .5, c + .5, y0, y0 + .2, -.2, .1, (0, 3, 4, 5))
    h.face(C, 4.15, 15.6, holes)


def trim(W):
    f = h.f
    for y in (7.5, 10.6):
        f.box(C, 0, W, y, y + .12, 0, .14, (4,))
        f.box(C, 0, W, y + .12, y + .26, 0, .24, (4,))
    f.box(C, 0, W, 4.2, 4.42, 0, .2, (4,))
    f.box(C, 0, W, 13.0, 13.16, 0, .14, (4,))
    n = max(2, round(W / 1.9))
    for k in range(n + 1):
        c = .15 + k * (W - .3) / n
        f.box(C, c - .1, c + .1, 13.16, 14.2, 0, .32, (0, 1, 4))
    f.cornice(C, 0, W, 14.1, 15.7, .45, ends=True)


f = h.use("a")
X, W = h.X, h.W
upper([X(c) for c in (5.6, 8.55, 11.5, 14.5, 17.55)], ((1, 0), (1, 1)), ((2, 1),))
trim(W)
wins = [s.box(a, .75, b, 3.0) for a, b in ((1.0, 3.3), (4.0, 6.4), (8.9, 11.2))]
doors = [s.box(6.9, .05, 8.4, 3.0), s.box(11.9, .05, 13.1, 3.0)]
h.face(D, DEEP, 4.2, wins + doors)
for w in wins:
    h.shopwin(w, D, 3, D)
gdoor(doors[0], D, D, 2)
gdoor(doors[1], D, D, 1)
f.box(D, 0, W, 3.5, 4.2, 0, .14, (4,))
word("THE GLASSBLOWER", X(7.0), X(12.8), 3.68, 4.04, .15, Y_, .07)
awn(D, .3, 11.5, 3.5, 2.95, .9)
for c in (10.0,):
    h.cafe(c, -1.0)
h.counter(3.5, 6.5)
h.goods(3.5, 6.5, (1.6, 2.1), (Y_, "sash", "green"), 8)
h.lights(1, 13, 2.9, -1.2, 2, Y_)
# The hanging sign of the pub, blank.
f.box(D, .25, .33, 6.1, 7.4, .2, 1.2)
f.box(K, .26, .32, 7.5, 7.56, 0, 1.4)

f = h.use("b")
X, W = h.X, h.W
upper([X(c) for c in (3.35, 5.75, 8.15, 10.65)], ((0, 0),))
trim(W)
arches = [h.arch(a, b, .95, 3.4, 6) for a, b in ((5.05, 6.35), (7.45, 8.75), (9.95, 11.25))]
door = h.arch(2.7, 4.0, .05, 3.4, 6)
h.face(D, DEEP, 4.2, arches + [door])
for w in arches:
    h.cheeks(D, w, -.2)
    f.relief("clear", w, -.2, -.2, "none")
    x0, y0, x1, y1 = w.bounds
    for b in (s.box((x0 + x1) / 2 - .03, y0, (x0 + x1) / 2 + .03, y1), s.box(x0, 2.5, x1, 2.57)):
        f.relief(D, b.intersection(w), -.17, -.17, "none")
    f.box(D, x0 - .1, x1 + .1, y0 - .12, y0, 0, .14, (4,))
h.leaves(door, D, D, 2, glass="glass", low=.8, top=.4)
f.box(D, 0, W, .3, .45, 0, .1, (4,))
f.box(D, 0, W, 3.52, 4.2, 0, .12, (4,))
word("THE GLASSBLOWER", X(4.7), X(9.15), 3.66, 4.02, .13, Y_, .07)
for c in (2.15, 4.45, 9.65, 12.1):
    f.box(Y_, X(c) - .11, X(c) + .11, 2.65, 3.0, 0, .14, (4,))
h.lights(1, 11, 2.9, -1.2, 2, Y_)
# The short side between them is on no photo: plain wall with the same bands.
f = h.use("c")
W = h.W
h.face(C, 4.15, 15.6, [])
h.face(D, DEEP, 4.2, [])
trim(W)
h.save()
