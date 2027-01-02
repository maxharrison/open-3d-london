from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def word(text, x0, x1, h0, h1, d, name, thick):
    """Letters with cleaner edges than sign()."""
    h.f.relief(name, letters.text(text, x0, x1, h0, h1, thick).simplify(.025), d + .015, d + .015, "none")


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


C, K, R = "stone", "iron", "sash:red"
FL = ((9.7, 11.4), (12.9, 14.5), (16.2, 17.8))     # the three upper floors


def single(x0, x1):
    """One plain window on each upper floor, with a frame and a hood."""
    f, out = h.f, []
    for k, (y0, y1) in enumerate(FL):
        w = s.box(x0, y0, x1, y1)
        out.append(w)
        h.pane(w, C, 2, 2, -.2, sash=K, sill=None)
        f.relief(C, s.box(x0 - .24, y0, x1 + .24, y1 + .25).difference(w), .07, .07, "none")
        if k < 2:
            f.box(C, x0 - .42, x1 + .42, y1 + .42, y1 + .68, 0, .28, (1, 4))
    return out


def bay(ws):
    """Three lights in one opening, with a curved hood and a carved panel."""
    f, out = h.f, []
    a, b = ws[0][0], ws[2][1]
    x0, x1 = a - .38, b + .38
    c = (x0 + x1) / 2
    for k, (y0, y1) in enumerate(FL):
        w = s.box(a, y0, b, y1)
        out.append(w)
        h.pane(w, C, 1, 2, -.2, sash=K, sill=None)
        f.relief(K, s.box(c - .03, y0, c + .03, y1), -.16, -.16, "none")
        for p, q in ((ws[0][1], ws[1][0]), (ws[1][1], ws[2][0])):
            f.box(C, p, q, y0, y1, -.2, .04, (0, 1, 4))
        f.relief(C, s.box(x0, y0 - .1, x1, y1 + .3).difference(w), .1, .1, "none")
        if k < 2:
            f.box(C, x0 - .25, x1 + .25, y1 + .42, y1 + .68, 0, .34, (4,))
        if k == 0:
            f.relief(C, h.segment(c - 1.0, c + 1.0, y1 + .68, .42, .2, 3), .1, .36)
            f.box(C, c - .17, c + .17, y1 + .02, y1 + .9, .1, .42, (4,))
        if k == 1:
            f.garland(C, x0 + .8, x1 - .8, 15.66, .1, .04, .32, 2)
    f.box(C, x0, x1, 18.1, 18.7, 0, .16, (4,))
    return out


def crown(urns, W):
    f = h.f
    f.cornice(C, 0, W, 18.65, 19.6, .75, ends=True)
    f.row(C, 0, W, 1.3, .45, 18.85, 19.15, .1, .62)
    h.balusters(C, 0, W, 19.6, 20.35, .2, .9)
    for c in urns:
        f.box(C, c - .28, c + .28, 19.6, 20.5, 0, .42, (0, 4))
        f.lathe(C, c, .2, [(.3, 20.5), (.02, 21.4)], 4)


def balcony(W):
    f = h.f
    f.cornice(C, 0, W, 8.75, 9.6, .6, ends=True)
    f.railing(K, 0, W, 9.6, 10.6, .5, .8)


def first(w, cols, arch=True):
    """A wide window of the first floor, with a round arch of bars."""
    h.pane(w, C, cols, 2, -.2, sash=K, sill=C, split=.74, bar=.07)
    if arch:
        x0, y0, x1, y1 = w.bounds
        c, r = (x0 + x1) / 2, min(.95, (x1 - x0) * .26)
        t = np.linspace(0, np.pi, 6)
        o, i = ([(c + q * np.cos(a), y1 - 1.05 + q * np.sin(a)) for a in t] for q in (r, r - .07))
        h.f.relief(K, s.Polygon(o + i[::-1]), -.14, -.14, "none")


h = Big("160", BASE | {C: (0xc3b6a6, 0, .8), R: (0xa9393c, 0, .7), "wood": (0x9c7a55, 0, .7), "sash:blue": (0x3f6fa0, 0, .6), "lamp": (0xffe2b0, 0, .5)},
        {"a": ("160a", "160a", 1.6, 30.4), "u": ("160a", "160a", 2.9, 28.8)})
z = lambda a, b: h.zone("a", -30, 60, a, b)
h.mass([(z(10, 31), 25.7, C, "slate"), (z(3, 10), 23.0, "slate", "slate"), (z(31, 34), 22.0, C, "slate"),
        (z(34, 60), 18.0, C, "slate"), (None, 19.6, C, "slate")], [("a", .5, 28.4, 4.25, "in", "wood")])
# The three upper floors. They stand back in the photo, so they have their own scale.
f = h.use("u")
X, W = h.X, h.W
holes = []
for a, b in ((3.75, 4.75), (10.2, 11.2), (12.3, 13.3), (18.8, 19.8), (20.85, 21.8), (26.9, 27.8)):
    holes += single(X(a), X(b))
for q in (((5.85, 6.3), (6.65, 7.7), (8.1, 8.55)), ((14.85, 15.3), (15.65, 16.7), (17.0, 17.45)), ((23.45, 23.85), (24.2, 25.15), (25.5, 25.9))):
    holes += bay([(X(a), X(b)) for a, b in q])
h.face(C, 9.0, 19.6, holes)
crown([X(c) for c in (3.3, 5.8, 8.7, 11.75, 14.7, 17.5, 20.3, 23.3, 26.0, 28.1)], W)
balcony(W)
# The first floor: wide windows between piers.
f = h.use("a")
X = h.X
up = [h.R(a, b, 5.8, 8.2) for a, b in ((2.5, 4.2), (4.9, 8.6), (9.5, 13.6), (14.5, 18.0), (18.9, 22.8), (23.7, 27.0), (27.7, 29.2))]
for w, n in zip(up, (1, 3, 3, 3, 3, 3, 1)):
    first(w, n, n == 3)
# The shop: windows, and doors between them.
wins = [h.R(a, b, .5, 4.1) for a, b in ((4.0, 8.6), (9.5, 11.8), (20.4, 22.8), (23.7, 27.0))]
doors = [h.R(a, b, .05, 4.1) for a, b in ((2.4, 3.9), (12.0, 13.6), (14.5, 18.0), (18.9, 20.2), (27.2, 29.2))]
h.face(C, DEEP, 9.0, up + wins + doors)
for w, n in zip(wins, (3, 2, 2, 2)):
    h.shopwin(w, R, n, R)
for w, n in zip(doors, (1, 2, 4, 1, 2)):
    gdoor(w, C, K, n)
for c in (1.95, 9.05, 14.05, 18.5, 23.3, 29.85):
    a, b = max(X(c) - .36, 0), min(X(c) + .36, W)
    f.box(C, a, b, 0, 4.2, 0, .12, (0, 1, 4))
    f.box(C, a, b, 4.0, 4.3, 0, .24, (1, 4))
    f.box(C, a, b, 5.6, 8.3, 0, .12, (0, 1, 4))
f.box(C, 0, W, 5.3, 5.6, 0, .24, (4,))
f.box(C, 0, W, 4.3, 4.42, 0, .2, (4,))
for a, b in ((2.4, 8.6), (9.5, 13.6), (14.5, 18.0), (18.9, 22.8), (23.7, 29.2)):
    awn(R, X(a), X(b), 4.15, 2.95, 1.5)
word("HAMLEYS", X(14.9), X(17.6), 4.55, 5.1, .02, K, .09)
h.goods(1.5, 11.5, (1.6,), (R, "sash:blue", "lamp", "sash"), 6, size=.4)
h.goods(18.5, 27.5, (1.6,), ("sash:blue", R, "sash", "lamp"), 5, size=.4)
h.lights(1, 28, 3.7, -1.2, 3)
h.save()
