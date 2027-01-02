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


K, C, G, D = "brick", "stone", "tile", "iron"
h = Big("224", BASE | {K: (0x9a8a6e, 0, .9), C: (0xb9b0a0, 0, .8), G: (0x3c6152, .1, .4), "tile:dark": (0x26443a, .1, .5), "sash": (0x2c3034, .2, .5), "brick:shade": (0x7c6d55, 0, .9),
                       "in": (0xc8c4b4, 0, .9), "wood": (0x6a5236, 0, .7), "green": (0x3c5a34, 0, .9)}, {"a": ("224a", "224a", 148, 1415)})
Z = h.zone
TOP = 16.9
h.mass([(Z("a", -60, 60, 1.5, 11), 18.8, "slate", "slate"), (Z("a", -60, 60, -1, 1.5), 16.6, K, "slate"), (Z("a", -60, 60, 11, 16), 17.3, K, "slate"), (None, 11, K, "slate")],
       [("a", 1.1, 8.3, 3.3, "in", "slate"), ("a", 14.4, 18.4, 3.3, "in", "slate"), ("a", 20.2, 23.5, 3.3, "in", "slate")])
f, X = h.use("a"), h.X
W = h.W
B = ((200, 583), (650, 1102), (1182, 1355))
LOW, MID, HIGH = (4.45, 11.2), (7.35, 8.0), (12.6, 15.3)
bays = [h.R(a, b, *v) for a, b in B for v in (LOW, HIGH)]
ground = [h.R(200, 583, .05, 3.3), h.R(650, 845, .05, 3.3), h.R(845, 1102, .05, 3.3), h.R(1182, 1360, .05, 3.3)]
h.face(K, DEEP, TOP, bays + ground)
BACK = -.38
for w in bays:
    h.cheeks("brick:shade", w, BACK)
    f.relief("brick:shade", w, BACK, BACK, "none")


def win(a, b, lo, hi, n=2):
    flat(f, X(a), X(b), lo, hi, BACK + .12, n, 1, edge=.08, bar=.07)


def loggia(a, b, lo, hi, n):
    """A balcony: the window lies further back, with a shadow above it and iron bars in front."""
    f.relief(D, h.R(a, b, lo, hi), BACK + .01, BACK + .01, "none")
    flat(f, X(a) + .05, X(b) - .05, lo, hi - .5, BACK + .02, n, 1)
    f.railing(D, X(a), X(b), lo, lo + 1.05, -.05, .2)


def tiles(a, b, lo, hi):
    f.box(G, X(a), X(b), lo, hi, BACK, -.06, (0, 1, 4))
    for k in range(int((hi - lo) / .42)):
        f.relief("tile:dark", h.R(a, b, lo + .2 + k * .42, lo + .27 + k * .42), -.055, -.055, "none")


one, two = (4.5, 7.35), (8.05, 11.2)
for a, b in ((200, 262), (300, 362), (650, 725)):
    loggia(a, b, *one, 1)
for a, b in ((403, 470), (510, 583), (767, 840), (885, 968), (1013, 1102)):
    win(a, b, *one)
for a, b in ((200, 262), (650, 725), (1013, 1102)):
    loggia(a, b, *two, 2)
for a, b in ((300, 362), (403, 470), (510, 583), (767, 840), (885, 968)):
    win(a, b, *two)
for v in (one, two, HIGH):
    loggia(1182, 1355, *v, 4)
for a, b, n in ((200, 268, 2), (310, 368, 2), (650, 727, 2), (767, 840, 2), (885, 1102, 5)):
    win(a, b, *HIGH, n)
loggia(408, 583, *HIGH, 4)
for a, b in B:
    f.box(C, X(a), X(b), 7.35, 8.02, BACK, -.12, (3, 4, 5))
for a, b in ((262, 300), (362, 403), (470, 510), (725, 767), (840, 885), (968, 1013)):
    tiles(a, b, *LOW)
for a, b in ((268, 310), (368, 408), (727, 767), (840, 885)):
    tiles(a, b, *HIGH)
for lo, hi in ((3.35, 3.5), (4.2, 4.45), (12.2, 12.5)):
    f.box(C, 0, W, lo, hi, 0, .12)
f.box(C, 0, W, TOP, TOP + .15, -.5, .12)
for a, b in ((180, 200), (583, 592), (640, 650), (1102, 1112), (1170, 1182), (1357, 1367)):
    f.box("brick:shade", X(a), X(b), 4.5, 15.3, 0, .03)
# the ground floor
for a, b in ((148, 200), (583, 650), (1102, 1182), (1360, 1415)):
    f.box(C, X(a), X(b), 0, .4, 0, .06)
shop(h, ground[0], K, 4)
f.box(G, X(358), X(403), .05, 3.3, -.36, -.02, (0, 1, 4))
for a, b in ((262, 355), (470, 580)):
    q = s.box(X(a), .2, X(b), 2.75)
    f.relief(D, q.difference(q.buffer(-.1, join_style="mitre")), -.1, -.1, "none")
h.cheeks("brick:shade", ground[1], BACK)
f.relief(D, ground[1], BACK, BACK, "none")
flat(f, X(700), X(840), .05, 2.7, BACK + .02, 3, 1, "sash")
f.box(D, X(625), X(845), 3.3, 3.5, 0, .14)
shop(h, ground[2], K, 3)
f.box(G, X(845), X(884), .05, 3.3, -.36, -.02, (0, 1, 4))
for a in (358, 845):
    for k in range(7):
        f.relief("tile:dark", h.R(a, a + 41, .3 + k * .42, .37 + k * .42), -.015, -.015, "none")
shop(h, ground[3], K, 3)
for w in (ground[0], ground[2], ground[3]):
    a, _, b, _ = w.bounds
    f.box(D, a, b, 2.9, 3.3, -.16, -.1)
for a, b in ((1.4, 7.9), (14.8, 18), (20.6, 23)):
    f.box("wood", a, b, .04, .9, -2.0, -1.5, (0, 4))
    f.row(C, a, b, .7, .3, 1.5, 2.1, -2.5, -2.4)
h.sign("6", X(605), X(622), 1.75, 2.15, .0, D, .2)
f.box("wood", X(602), X(624), .95, 1.35, 0, .04)
h.save()
