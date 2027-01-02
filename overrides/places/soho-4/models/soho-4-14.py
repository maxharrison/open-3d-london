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


K, C, G, W0 = "brick", "stone", "stone:dark", "sash"
h = Big("14", BASE | {K: (0x7c4434, 0, .9), C: (0xb2a897, 0, .85), G: (0x7f776b, 0, .9), "wood": (0x40302c, 0, .7), "in": (0xe0c8a0, 0, .9),
                      "gold": (0xdcc48c, 0, .7)}, {"a": ("14a", "14a", 0, 19.37)})
Z = h.zone
TOP, LOW = 12.6, 9.9
h.mass([(Z("a", 1.95, 60, 4, 60), 19, "slate", "slate"), (Z("a", 1.95, 60, 2, 4), 16.3, "slate", "slate"), (Z("a", 1.95, 60, -1, 2), 12.3, K, "slate"), (None, 9.7, K, "slate")],
       [("a", .5, 9.3, 3.0, "in", "wood"), ("a", 10.6, 13.1, 2.7, "in", "slate")])
f = h.use("a")
W = h.W
piers = [(0, .65), (4.68, 5.33), (9.36, 10.01), (14.04, 14.69), (18.72, W)]
one = [(.72, 1.85, 4.55, 5.75), (3.5, 4.65, 4.55, 5.75), (6.4, 7.7, 4.15, 5.95), (10.05, 11.35, 4.6, 5.85), (12.7, 14.0, 4.6, 5.85), (15.75, 17.65, 4.3, 5.95)]
two = [(a, b, lo + 3.0, hi + 3.0) for a, b, lo, hi in one]
three = [(3.5, 4.65, 10.3, 11.8), (5.36, 6.5, 10.5, 11.75), (8.2, 9.33, 10.5, 11.75), (11.35, 12.75, 10.4, 11.75), (15.75, 17.65, 10.3, 11.8)]
holes = [s.box(a, lo, b, hi) for a, b, lo, hi in one + two + three]
h.face(K, 3.9, LOW, holes, 0, 0, 1.95)
h.face(K, 3.9, TOP, holes, 0, 1.95, W)
for w in holes:
    a, lo, b, hi = w.bounds
    n = 4 if b - a > 1.6 else 2
    h.pane(w, K, n, 2, -.14, .06, .05, sill=None, split=.72)
    f.box(C, a, b, lo - .08, lo, 0, .05)
top = lambda a: TOP if a > 1.9 else LOW
for a, b in piers:          # blocks of stone with dark joints
    for lo, hi in ((3.9, 6.3), (6.6, 9.3), (9.6, top(a))):
        f.box(C, a, b, lo, hi, 0, .1, (0, 1, 4))
        for k in range(1, int((hi - lo) / .45) + 1):
            f.relief(G, s.box(a, lo + k * .45, b, lo + k * .45 + .05), .105, .105, "none")
for rows, lo, hi in ((one, 3.9, 6.3), (two, 6.6, 9.3), (three, 9.6, 99)):
    for a, b, *_ in rows:
        for x in (a - .2, b):
            if not any(p <= x + .1 <= q for p, q in piers):
                f.box(C, x, x + .2, lo, min(hi, top(x)), 0, .07)
                for k in range(5):
                    f.relief(G, s.box(x, lo + .25 + k * .48, x + .2, lo + .3 + k * .48), .075, .075, "none")
f.box(C, 2.0, 2.3, 9.6, TOP, 0, .07)
for y in (6.3, 9.3):
    f.box(G, 0, W, y, y + .3, 0, .15)
f.box(G, 1.95, W, 12.3, TOP + .1, -.45, .15)
f.box(G, 0, 1.95, LOW, LOW + .1, -.45, .12)
# the stone floor
wins = [s.box(a, 0, b, 2.95) for a, b in ((.75, 2.15), (2.65, 4.3), (5.15, 6.9), (7.4, 9.25))]
gate, door = s.box(14.85, 0, 18.6, 2.85), s.box(11.1, .1, 12.65, 2.45)
h.face(C, DEEP, 3.9, wins + [gate, door])
for y in (.55, .95, 1.35, 1.75, 2.15, 2.55, 2.95):
    for a, b in ((0, .7), (2.2, 2.6), (4.35, 5.1), (6.95, 7.35), (9.3, 11.05), (12.7, 14.8), (18.65, W)):
        f.relief(G, s.box(a, y, b, y + .04), .005, .005, "none")
f.box(G, 0, W, 3.3, 3.5, 0, .15)
f.box(C, 0, W, 3.5, 3.95, 0, .1)
for a, b in ((.75, 2.15), (2.65, 4.3), (5.15, 6.9), (7.4, 9.25), (10.1, 14.2), (14.85, 18.6)):
    f.relief(G, h.segment(a - .05, b + .05, 3.0 if b < 10 else 2.95, .2, .07, 4), .01, .01, "none")
for i, w in enumerate(wins):
    shop(h, w, C, 1)
    a, _, b, _ = w.bounds
    f.box("iron", a, b, 0, 1.0, -.16, -.08)
    for k in range(4):
        f.relief(G, s.box(a + .05, .2 + k * .18, b - .05, .24 + k * .18), -.07, -.07, "none")
    if i == 3:
        f.box("sash", a, b - .2, 1.05, 2.9, -.5, -.45, (0, 1, 3, 4, 5))
    for c in ((a + b) / 2,) if i < 2 else (a + .5, b - .6) if i == 2 else ():     # dresses
        f.lathe("gold", c, -.6, [(.2, 1.05), (.1, 2.1), (.16, 2.4), (.04, 2.6)], 5)
f.row("in", .9, 4.2, .3, .18, 1.2, 1.9, -2.0, -1.8)
f.row("wood", 5.2, 9.2, .5, .3, 1.2, 1.9, -2.3, -2.1)
shop(h, door, C, 2)
f.box("iron", 10.55, 10.8, 1.8, 2.1, 0, .04)
f.box("iron", 13.3, 13.55, 1.8, 2.1, 0, .04)
h.cheeks(C, gate, -.35)
f.relief("wood", gate, -.35, -.35, "none")
for k in range(9):
    f.relief("iron", s.box(14.85, .25 + k * .27, 18.6, .28 + k * .27), -.34, -.34, "none")
f.relief("iron", s.box(14.85, 2.45, 18.6, 2.55), -.33, -.33, "none")
f.relief(C, s.box(16.0, 1.75, 17.1, 1.95), -.33, -.33, "none")
h.save()
