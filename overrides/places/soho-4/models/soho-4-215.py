from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def word(text, x0, x1, h0, h1, d, name, thick):
    """Letters with cleaner edges than sign()."""
    h.f.relief(name, letters.text(text, x0, x1, h0, h1, thick).simplify(.018), d + .015, d + .015, "none")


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
        if k:
            f.box(C, x0 - .1, x1 + .1, y0 - .22, y0 - .08, 0, .2, (4,))
        if k < 2:
            f.box(C, x0 - .25, x1 + .25, y1 + .42, y1 + .68, 0, .34, (4,))
        if k == 0:
            f.relief(C, h.segment(c - 1.0, c + 1.0, y1 + .68, .42, .2, 4), .1, .36)
            f.box(C, c - .17, c + .17, y1 + .02, y1 + .9, .1, .42, (4,))
        if k == 1:
            f.garland(C, x0 + .35, x1 - .35, 15.66, .1, .04, .24, 4)
    f.box(C, x0, x1, 18.1, 18.7, 0, .16, (4,))
    return out


def crown(urns, W):
    f = h.f
    f.cornice(C, 0, W, 18.65, 19.6, .75, ends=True)
    f.row(C, 0, W, 1.0, .36, 18.85, 19.15, .1, .62)
    h.balusters(C, 0, W, 19.6, 20.35, .2, .6)
    for c in urns:
        f.box(C, c - .28, c + .28, 19.6, 20.5, 0, .42, (0, 4))
        f.lathe(C, c, .2, [(.3, 20.5), (.02, 21.4)], 4)


def balcony(W):
    f = h.f
    f.cornice(C, 0, W, 8.75, 9.6, .6, ends=True)
    f.row(C, 0, W, 1.0, .36, 8.98, 9.16, .05, .45)
    f.railing(K, 0, W, 9.6, 10.6, .5, .5)


def first(w, cols, arch=True):
    """A wide window of the first floor, with a round arch of bars."""
    h.pane(w, C, cols, 2, -.2, sash=K, sill=C, split=.74, bar=.07)
    if arch:
        x0, y0, x1, y1 = w.bounds
        c, r = (x0 + x1) / 2, min(.95, (x1 - x0) * .26)
        t = np.linspace(0, np.pi, 6)
        o, i = ([(c + q * np.cos(a), y1 - 1.05 + q * np.sin(a)) for a in t] for q in (r, r - .07))
        h.f.relief(K, s.Polygon(o + i[::-1]), -.14, -.14, "none")


B = "sash:navy"
h = Big("215", BASE | {C: (0xc3b6a6, 0, .8), B: (0x1f2a52, 0, .7), "wood": (0x7a5a3c, 0, .7), "lamp": (0xffe2b0, 0, .5)},
        {"a": ("215a", "215a", 1.8, 9.8), "u": ("215a", "215a", 1.9, 9.5)})
z = lambda a, b: h.zone("a", -9, 20, a, b)
h.mass([(z(9, 12), 25.8, C, "slate"), (z(12, 30), 23.2, C, "slate"), (z(2, 9), 23.1, "slate", "slate"), (None, 19.6, C, "slate")],
       [("a", .5, 7.1, 4.25, "in", "wood")])
f = h.use("u")
X, W = h.X, h.W
holes = bay([(X(a), X(b)) for a, b in ((3.1, 3.55), (3.95, 5.05), (5.4, 5.85))]) + single(X(7.5), X(8.55))
h.face(C, 9.0, 19.6, holes)
crown([X(c) for c in (3.0, 5.9, 9.0)], W)
balcony(W)
f = h.use("a")
X = h.X
up = [h.R(2.35, 6.65, 5.8, 8.2), h.R(7.4, 9.2, 5.8, 8.2)]
first(up[0], 4)
first(up[1], 2, False)
wins, door = [h.R(2.4, 4.1, .4, 4.1), h.R(7.5, 9.25, .4, 4.1)], h.R(4.3, 7.3, .05, 4.1)
h.face(C, DEEP, 9.0, up + wins + [door])
for w in wins:
    h.shopwin(w, K, 1, K)
gdoor(door, C, K, 3)
for a, b in ((0, X(2.25)), (X(9.35), W)):
    f.box(C, a, b, 0, 4.2, 0, .12, (0, 1, 4))
    f.box(C, a, b, 4.0, 4.3, 0, .24, (4,))
for a, b in ((0, X(2.25)), (X(6.75), X(7.3)), (X(9.35), W)):
    f.box(C, a, b, 5.6, 8.3, 0, .12, (0, 1, 4))
    f.box(C, a, b, 8.3, 8.6, 0, .24, (4,))
f.box(C, 0, W, 5.3, 5.6, 0, .24, (4,))
f.box(C, 0, W, 4.3, 4.42, 0, .2, (4,))
awn(B, X(2.35), X(9.3), 4.15, 2.85, 1.5)
word("BREITLING", X(4.0), X(7.6), 4.65, 5.05, .02, K, .08)
h.goods(.9, 6.7, (1.1, 1.9), ("lamp", "sash", B), 8)
h.counter(1.0, 2.6)
h.lights(1, 6.6, 3.7, -1.2, 4)
h.save()
