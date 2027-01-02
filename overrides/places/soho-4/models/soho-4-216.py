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


C, D, G = "stone", "iron", "stone:line"
h = Big("216", BASE | {C: (0xcfcabd, 0, .8), G: (0x9c978c, 0, .9), "sash": (0x3a4046, .2, .5), "in": (0x9b7a52, 0, .8), "wood": (0x7a5232, 0, .7), "slit": (0x4d5660, .2, .4),
                       "grey": (0x4a4b4c, .2, .6), "lamp": (0xffc070, 0, .4)}, {"a": ("216a", "216a", 325, 1485)})
Z = h.zone
TOP, LO = 18.3, 14.1
f, X = h.use("a"), h.X
W, L, R = h.W, X(447), X(1339)
h.mass([(Z("a", L, R, 5, 15), 26.8, "slate", "slate"), (Z("a", L, R, 3, 5), 21.3, "slate", "slate"), (Z("a", L, R, -1, 3), 18, C, "slate"), (Z("a", -60, L, -1, 2.5), 13.9, C, "slate"),
        (Z("a", R, 60, -1, 2.5), 13.9, C, "slate"), (Z("a", -60, 60, 2.5, 21), 20.5, "slate", "slate"), (None, 4, C, "slate")],
       [("a", .6, 10.6, 3.0, "in", "wood"), ("a", 11.5, 18.2, 3.0, "in", "wood")])
cols = [(505, 530, 581, 601), (656, 683, 740, 762), (819, 844, 905, 926), (987, 1011, 1070, 1098), (1160, 1186, 1245, 1274), (1339, 1365, 1425, 1454)]
FL = ((4.1, 5.95), (7.15, 9.35), (10.7, 13.0), (14.3, 16.9))
wins, slits = [], []
for k, (lo, hi) in enumerate(FL):
    if k < 3:
        wins.append(h.R(362, 450, lo, hi))
    for a, b, c, e in cols[:5] if k == 3 else cols:
        wins.append(h.R(b, c, lo, hi))
        slits += [h.R(a, a + 11, lo, hi), h.R(e - 11, e, lo, hi)]
low = [h.R(a, b, 0, 3.0) for a, b in ((365, 456), (517, 767), (825, 1091), (1161, 1441))]
for a, b, t in ((0, L, LO), (L, R, TOP), (R, W, LO)):
    r = s.box(a, DEEP, b, t)
    f.relief(C, r.difference(s.union_all(wins + low)), 0, 0, "none")
    f.relief(C, r, -.45, 0, "all", False)
for w in wins:
    wide = w.bounds[2] - w.bounds[0] > 1.8
    if wide:
        h.pane(w, C, 3, 1, -.38, sill=None)
    else:
        h.pane(w, C, 1, 2, -.38, sill=None, split=.3)
for w in slits:         # deep narrow slits, drawn as a dark and a lit half
    a, lo, b, hi = w.bounds
    f.relief("slit", w, .004, .004, "none")
    f.relief(G, s.box(a, lo, a + .09, hi), .008, .008, "none")
for y in (6.55, 9.95, 13.65):
    f.relief(G, s.box(0, y, W, y + .03), .004, .004, "none")
for x in (791, 957, 1127, 632):
    f.relief(G, s.box(X(x) - .012, 3.9, X(x) + .012, TOP), .006, .006, "none")
f.box(C, 0, W, 3.6, 3.85, 0, .15)
f.box(C, L - .05, R + .05, TOP, TOP + .12, -.5, .08)
for a, b in ((0, L), (R, W)):
    f.box(C, a, b, LO, LO + .1, -.5, .08)
for a, b in ((0, 365), (456, 517), (767, 825), (1091, 1161), (1441, 1485)):
    f.box(D, max(X(a), 0), min(X(b), W), 0, .45, 0, .04)
for w, n in zip(low[:3], (2, 5, 5)):
    shop(h, w, C, n)
    a, _, b, _ = w.bounds
    f.box(D, a, b, 2.65, 3.0, -.16, -.08)
    f.box(D, a, b, 0, .15, -.16, -.08)
f.box(D, X(620), X(662), 0, 3.0, -.16, -.06)
f.box(D, X(935), X(985), 0, 3.0, -.16, -.06)
for c in (1.6, 5.6, 7.2, 9.2, 13, 16.5):
    h.cafe(c, -1.3)
h.lights(4.8, 10, 2.3, -1.2, 4)
h.lights(12, 18, 2.3, -1.2, 3)
q = low[3]
h.cheeks(C, q, -.38)
f.relief(D, q, -.38, -.38, "none")
f.relief("grey", h.R(1265, 1436, 0, 2.5), -.36, -.36, "none")
for k in range(9):
    f.relief(D, h.R(1265, 1436, .2 + k * .26, .24 + k * .26), -.35, -.35, "none")
h.save()
