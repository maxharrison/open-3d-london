from big_r4 import *


def flat(f, x0, x1, h0, h1, d, cols=1, rows=1, frame="sash", glass="glass", edge=.07, bar=.05):
    """A window on a plane at depth d, without a hole."""
    f.relief(frame, s.box(x0, h0, x1, h1), d, d, "none")
    w, t = (x1 - x0 - 2 * edge + bar) / cols, (h1 - h0 - 2 * edge + bar) / rows
    for i in range(cols):
        for k in range(rows):
            a, b = x0 + edge + i * w, h0 + edge + k * t
            f.relief(glass, s.box(a, b, a + w - bar, b + t - bar), d + .02, d + .02, "none")


def shade(f, name, x0, x1, top, low, out, drop=.2):
    """An awning of few triangles."""
    f.m.hexa(name, [f.at(x0, top - .05, 0), f.at(x1, top - .05, 0), f.at(x1, low - .05, out), f.at(x0, low - .05, out),
                    f.at(x0, top, 0), f.at(x1, top, 0), f.at(x1, low, out), f.at(x0, low, out)], (2,))
    if drop:
        f.box(name, x0, x1, low - drop, low, out - .03, out, (0, 1, 3, 5))


def shop(h, shape, wall, cols, rows=1, frame="iron", d=-.16):
    h.win(shape, wall, cols, rows, d, None, frame, False, "clear")


K, C, D, B = "brick", "stone", "stucco:dark", "slate:blue"
Big.keep = ("in",)
h = Big("10", BASE | {K: (0x74443a, 0, .9), C: (0xc4b6a0, 0, .8), D: (0x23282c, .1, .5), B: (0x5a6f8c, .1, .6), "brick:dark": (0x2c2c31, 0, .7),
                      "in": (0x9a6a40, 0, .8), "wood": (0x5a3a26, 0, .7), "lamp": (0xffa040, 0, .4), "sash": (0x343a40, .1, .5)}, {"a": ("10a", "10a", 0, 14.64)})
Z = h.zone
h.mass([(Z("a", 12.6, 60, 1.8, 60), 16, K, "slate"), (Z("a", -60, 60, 4, 60), 18.4, K, "slate"), (Z("a", -60, 60, 1.8, 4), 15.6, "slate", "slate"), (None, 10.2, K, "slate")],
       [("a", 2.9, 13.9, 3.25, "in", "slate")])
f = h.use("a")
W = h.W
P = [(0, .65), (4.45, 5.1), (8.9, 9.6), (13.95, W)]
A = [(1.05, 2.3), (2.85, 4.1), (10.1, 11.4), (12.2, 13.5)]
arch = [h.arch(a, b, 7.55, 9.05) for a, b in A]
one = [s.box(a, 4.5, b, 6.1) for a, b in A]
tri = [s.box(5.4, 4.5, 8.6, 6.1), s.box(5.4, 7.55, 8.6, 8.95)]
h.face(K, 4.4, 10.4, arch + one + tri)
for w in arch + one:
    h.pane(w, K, 2, 2, -.3, .09, .07, sill=None, split=.62)
for w in tri:
    h.pane(w, K, 4, 2, -.3, .09, .09, sill=None, split=.68)
for a, b in A:
    c, r = (a + b) / 2, (b - a) / 2
    t = lambda q, e: (c + (r + e) * np.cos(np.radians(q)), 9.05 - r + (r + e) * np.sin(np.radians(q)))
    f.relief("brick:dark", s.Polygon([t(q, .02) for q in range(0, 181, 30)] + [t(q, .1) for q in range(180, -1, -30)]), .02, .02, "none")
    for q in (5, 50, 90, 130, 175):
        e = .48 if q == 90 else .38
        f.relief(C, s.Polygon([t(q - 9, .03), t(q + 9, .03), t(q + 9, e), t(q - 9, e)]), .035, .035, "none")
for a, b in ((.75, 4.4), (5.15, 8.85), (9.65, 13.9)):
    f.box(C, a, b, 6.15, 6.45, 0, .06)
for a, b in P:
    f.box(K, a, b, 4.4, 9.8, 0, .1, (0, 1, 4))
    f.box(K, a, b, 0, 3.25, 0, .1, (0, 1, 4))
    f.box("brick:dark", a - .02, b + .02, 0, 1.0, 0, .12, (0, 4))
for y in (6.6, 7.3):
    f.cornice(K, 0, W, y, y + .18, .15, ends=False)
for a, b in ((1.1, 2.3), (2.9, 4.1), (5.5, 6.9), (7.1, 8.5), (10.2, 11.3), (12.3, 13.4)):
    f.relief("brick:dark", s.box(a, 6.95, b, 7.12), .01, .01, "none")
f.cornice(K, 0, W, 9.6, 10.5, .4)
f.box(C, 0, W, 10.45, 10.55, -.45, .42)
h.mansard(B, 0, W, 10.5, 11.1, .2, .8, 2)
for c in (1.6, 3.5, 5.9, 8.1, 10.8, 12.9):
    f.box(B, c - .5, c + .5, 10.5, 11.9, -1.8, -.1, (0, 4))
    flat(f, c - .36, c + .36, 10.75, 11.7, -.08, 2, 1, "sash")
    f.gable(B, c - .62, c + .62, 11.9, .35, -1.8, .02)
# the dark glazed front
door = s.box(1.0, .1, 2.6, 3.2)
glass = [s.box(a, .1, b, 3.2) for a, b in ((2.95, 4.35), (5.2, 8.8), (9.7, 11.6), (11.9, 13.85))]
h.face(D, DEEP, 4.4, glass + [door])
f.cornice(D, 0, W, 4.1, 4.45, .15, ends=False)
f.box(D, 0, W, 3.25, 3.4, 0, .1)
h.cheeks(D, door, -.38)
f.relief(D, door, -.38, -.38, "none")
flat(f, 1.0, 2.6, 2.5, 3.2, -.36, 2, 1, "iron")
for a in (1.1, 1.85):
    f.relief("sash", s.box(a, .9, a + .65, 2.35), -.36, -.36, "none")
    f.relief("sash", s.box(a, .25, a + .65, .75), -.36, -.36, "none")
for w, n in zip(glass, (1, 3, 2, 2)):
    shop(h, w, D, n)
    a, _, b, _ = w.bounds
    f.box(D, a, b, .1, 1.05, -.16, -.08)
    f.box(D, a, b, 2.6, 2.68, -.16, -.1)
    f.row(C, a + .1, b - .1, .28, .1, 1.1, 1.35, -.5, -.4)
    h.lights(a, b, 2.1, -1.0, max(1, n - 1))
h.counter(5, 9, "stone", D, -2.2)
h.goods(5, 9, (1.6, 2.0), ("lamp", C, "glass"), 8)
for a, b in P:
    f.box("iron", (a + b) / 2 - .05, (a + b) / 2 + .05, 2.4, 2.6, .1, .15)
h.save()
