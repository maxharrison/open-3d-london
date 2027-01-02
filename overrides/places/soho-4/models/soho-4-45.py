from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def awn(name, a, b, top, low, out, stripes=None, n=7):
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


def dormer(name, a, b, h0, h1, d0, d1, rise, n=2):
    f = h.f
    f.box(name, a, b, h0, h1, d0, d1, (0, 4))
    f.relief("sash", s.box(a + .18, h0 + .3, b - .18, h1 - .15), d1 + .02, d1 + .02, "none")
    p = (b - a - .5) / n
    for k in range(n):
        f.relief("glass", s.box(a + .27 + k * p, h0 + .38, a + .23 + (k + 1) * p, h1 - .23), d1 + .04, d1 + .04, "none")
    if rise:
        f.gable(name, a - .1, b + .1, h1, rise, d0, d1 + .1)
    else:
        f.box(name, a - .12, b + .12, h1, h1 + .15, d0, d1 + .15, (3, 4, 5))


C, K, G = "stone", "iron", "sash:green"
h = Big("45", BASE | {C: (0xc2b8a8, 0, .8), "stone:dark": (0x8d8579, 0, .9), G: (0x3f5f52, 0, .7), "sash:pale": (0x7d9a8b, 0, .7), "wood": (0x6e4c30, 0, .7),
                      "in": (0x94785a, 0, .9), "lamp": (0xffc878, 0, .5)},
        {"a": ("45a", "45a", 2.0, 24.5), "b": ("45b", "45b", 0, 16.76)})
FL = ((4.8, 7.1), (8.5, 10.1), (11.2, 12.8))
SL = h.use("a") and h.X(8.5)
low = h.zone("a", -9, SL, -1, 9)
high = h.plan.difference(low)
h.mass([(high, 18.0, C, "slate"), (None, 14.2, C, "slate")], [("a", .6, 23.4, 3.5, "in", "wood"), ("b", .6, 16.0, 3.5, "in", "wood")])


def column(c, short=False):
    """A pier of blocks, and a turned column with bands on a pedestal."""
    f, W = h.f, h.W
    l, r = max(c - .52, 0), min(c + .52, W)
    quoin(l, r, 4.15, 6.5, 3, .14)
    f.box(C, l, r, 6.5, 14.0 if short else 17, .05, .08, (0, 1, 3, 4, 5))
    f.box(C, c - .34, c + .34, 6.6, 8.5, 0, .5, (4,))
    ys = np.linspace(8.5, 13.0, 4)
    rings = [(.24, 8.5)]
    for a, b in zip(ys, ys[1:]):
        rings += [(.42, a + .6 * (b - a)), (.24, b)]
    f.lathe(C, c, .1, rings, 3, half=True)
    f.box(C, c - .4, c + .4, 13.0, 13.35, 0, .55, (4,))


def bay(c0, c1, wide):
    """Three windows on three floors between two columns, under one arch. Two fins part them."""
    f, L = h.f, c1 - c0
    q = lambda t: c0 + t * L
    a0, b0, a1, b1 = (.12, .25, .325, .645) if wide else (.18, .31, .425, .64)
    a2, b2 = (.73, .86) if wide else (.75, .87)
    fins = ((b0 + a1) / 2, (b1 + a2) / 2)
    n = 4 if wide else 2
    bars = [a1 + k * (b1 - a1) / n for k in range(1, n)]
    out = []
    for y0, y1 in FL:
        w = s.box(q(a0), y0, q(b2), y1)
        out.append(w)
        h.pane(w, C, 1, 2, -.18, sill=None, split=.7)
        for b in bars:
            f.relief("sash", s.box(q(b) - .03, y0, q(b) + .03, y1), -.13, -.13, "none")
        f.relief("stone:dark", s.box(q(a0), y0 - .12, q(b2), y0), .05, .05, "none")
    for a, b in ((b0, a1), (b1, a2)):
        f.box(C, q(a), q(b), 4.2, 14.1, -.18, .14, (0, 1, 4))
    t = np.linspace(0, np.pi, 6)
    arch = s.Polygon([(q(.5) + .4 * L * np.cos(a), 14.1 + 1.75 * np.sin(a)) for a in t])
    out.append(arch)
    h.cheeks(C, arch, -.3)
    f.relief("sash", arch, -.3, -.3, "none")
    f.relief("glass", arch.buffer(-.09, join_style="mitre"), -.27, -.27, "none")
    for b in bars:
        f.relief("sash", s.box(q(b) - .03, 14.1, q(b) + .03, 16).intersection(arch), -.25, -.25, "none")
    f.relief(C, h.segment(q(fins[0]), q(fins[1]), 15.75, .25, .16, 3), .03, .14, "none")
    for a in fins:
        f.box(C, q(a) - .16, q(a) + .16, 14.1, 15.75, -.25, .14, (0, 1, 4))
    return out


def crown(s0, s1, cs, dorms):
    f = h.f
    f.cornice(C, s0, s1, 16.9, 18.1, .8, ends=True)
    f.row(C, s0, s1, 2.0, .6, 17.15, 17.55, .1, .6)
    for c in cs:
        f.box(C, max(c - .75, s0), min(c + .75, s1), 17.6, 18.15, 0, 1.0, (1, 4))
    h.mansard("slate", s0 + .3, s1 - .3, 18.0, 19.9, .5, 1.3, 4.0)
    for c in dorms:
        dormer("sash", c - .75, c + .75, 18.0, 19.6, -2.0, -.3, 0, 1)


f = h.use("a")
X, W = h.X, h.W
cs = [X(9.05), X(13.3), X(19.2), W - .55]
holes = []
for i in range(3):
    holes += bay(cs[i], cs[i + 1], i == 1)
h.face(C, 4.0, 17, holes, 0, SL, W)
for c in cs:
    column(c)
crown(SL, W, cs, [X(c) for c in (11.1, 13.7, 16.2, 18.8, 21.4)])
# The lower house at the left, with the middle of its bay a little in front.
holes = []
for y0, y1 in FL:
    w = h.R(3.95, 8.15, y0, y1)
    holes.append(w)
    h.pane(w, C, 1, 2, -.18, sill=C, split=.7)
    for c in (5.55, 6.15):
        f.relief("sash", s.box(X(c) - .03, y0, X(c) + .03, y1), -.13, -.13, "none")
    f.relief("stone:dark", s.box(X(5.85) - .27, y0 - .62, X(5.85) + .27, y0 - .32), .02, .02, "none")
h.face(C, 4.0, 14.2, holes, 0, 0, SL)
for c in (4.7, 6.95):
    f.box(C, X(c) - .27, X(c) + .27, 4.2, 13.7, -.18, .1, (0, 1, 4))
column(X(2.75), True)
f.cornice(C, 0, SL, 13.7, 14.3, .45)
h.mansard("slate", 0, SL, 14.2, 15.9, .1, .9, 4.0)
for c in (6.4, 7.8):
    a = f.at(X(c) - .4, 14.6, -.25), f.at(X(c) + .4, 14.6, -.25), f.at(X(c) + .4, 15.3, -.58), f.at(X(c) - .4, 15.3, -.58)
    t = np.array([[a[0], a[1], a[2]], [a[0], a[2], a[3]]])
    h.m.add("glass", t if np.dot(np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]), f.normal) > 0 else t[:, ::-1])


def ground(openings, piers):
    """The dark openings of the bar between pale piers."""
    f, W = h.f, h.W
    shapes = []
    for a, b, kind in openings:
        w = s.box(a, .05 if kind == "door" else .55, b, 3.45)
        shapes.append(w)
        if kind == "door":
            gdoor(w, C, K, 3)
        else:
            h.shopwin(w, K, max(2, round((b - a) / 2)), K)
    h.face(C, DEEP, 4.0, shapes)
    for a, b in piers:
        f.relief("stone:dark", s.box(a, 2.5, b, 2.56), .03, .03, "none")
        f.relief("lamp", s.box((a + b) / 2 - .1, 2.05, (a + b) / 2 + .1, 2.45), .12, .12, "none")
    f.box(C, 0, W, 3.9, 4.15, 0, .24, (4,))


ground([(X(3.2), X(8.5), "win"), (X(9.8), X(12.8), "door"), (X(13.95), X(18.6), "win"), (X(19.75), X(23.0), "win")],
       [(X(2.1), X(3.0)), (X(8.6), X(9.6)), (X(12.9), X(13.8)), (X(18.7), X(19.6)), (X(23.2), W)])
awn(G, X(3.0), X(8.5), 3.75, 2.65, 1.5, stripes="sash:pale", n=9)
f.box("wood", X(9.4), X(12.9), 2.95, 3.2, 0, .26, (4,))
for a, b in ((13.9, 18.6), (19.7, 23.1)):
    f.box(G, X(a), X(b), 3.5, 3.78, 0, .26, (4,))
h.counter(5.5, 7.8)
h.goods(5, 7.8, (1.8,), ("lamp", "sash", G), 4)
h.lights(1, 22.5, 2.9, -1.2, 2)

f = h.use("b")
W = h.W
cs = [.55, 5.1, 11.4, W - .55]
holes = []
for i in range(3):
    holes += bay(cs[i], cs[i + 1], i == 1)
h.face(C, 4.0, 17, holes)
for c in cs:
    column(c)
crown(0, W, cs, (2.6, 5.5, 8.4, 11.3, 14.2))
ground([(1.25, 4.4, "win"), (5.8, 10.7, "win"), (12.1, 15.5, "door")], [(0, 1.1), (4.6, 5.6), (10.9, 11.9), (15.65, W)])
for a, b, n in ((1.1, 4.55, 6), (5.6, 10.9, 9), (11.95, 15.6, 6)):
    awn(G, a, b, 3.75, 2.65, 1.5, stripes="sash:pale", n=n)
h.lights(3, 15, 2.9, -1.2, 1)
h.save()
