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


K, D, L = "brick", "iron", "brick:light"
h = Big("29", BASE | {K: (0x2b343d, .15, .35), D: (0x1a1d21, .2, .5), L: (0x44525f, .15, .35), "sash": (0x3c434a, .3, .5), "grey": (0x55585c, 0, .8),
                      "white": (0xe6e6e2, 0, .7), "in": (0x8a6240, 0, .8), "wood": (0x5a3c28, 0, .7), "lamp": (0xffa850, 0, .4)},
        {"a": ("29a", "29a", 0, 23.37), "b": ("29b", "29b", 0, 18.26)})
Z = h.zone
H, LOW, E = 15.5, 11.3, 13.3        # the lower wing of Beak Street begins at E
h.mass([(Z("b", E, 60, -1, 7), 11, K, "slate"), (s.intersection(Z("a", -60, 60, 1.6, 60), Z("b", -60, 60, 1.6, 12)), 18.1, "slate", "slate"),
        (Z("b", -60, 60, 12, 60).intersection(Z("a", -60, 60, 1.6, 60)), 20, "slate", "slate"), (None, 15.2, K, "slate")],
       [("a", 10.2, 23.1, 2.75, "in", "wood"), ("b", 2.8, 12.6, 2.75, "in", "wood")])
FL = ((3.9, 6.9), (7.65, 10.7), (11.45, 14.4))


def bays(spans, floors):
    f, holes = h.f, []
    for a, b in spans:
        for lo, hi in floors:
            w = s.box(a, lo, b, hi)
            holes.append(w)
            h.cheeks(K, w, -.38)
            flat(f, a, b, lo, hi, -.38, 2, 1, "sash")
            f.box(D, a - .05, b + .05, lo - .07, lo, 0, .1)
            f.relief(L, s.box(a, lo - .62, b, lo - .1), .01, .01, "none")
    return holes


def piers(cs, top):
    """Two flat ribs side by side, which end above the ground floor."""
    for c in cs:
        for q in (-.2, .2):
            h.f.box(L, c + q - .15, c + q + .15, 2.9, top, 0, .1, (1, 4))


def cloth(a, b, word=True):
    f = h.f
    shade(f, "grey", a, b, 3.2, 2.8, .9, 0)
    f.box("grey", a, b, 2.45, 2.8, .87, .9, (0, 1, 3, 5))
    c = (a + b) / 2
    h.sign("STICKS N SUSHI", c - 1.3, c + 1.3, 2.52, 2.74, .9, "white", .17)


# Bridle Lane. The pictures show the five bays next to Beak Street.
f = h.use("a")
W = h.W
sp = [(W - .75 - 2.5 - 3.35 * i, W - .75 - 3.35 * i) for i in range(5)]
up = bays(sp, FL)
low = [s.box(a, .55 if i else .1, b, 2.7) for i, (a, b) in enumerate(sp)]
h.face(K, DEEP, H, up + low)
piers([a - .42 for a, _ in sp], 14.9)
f.box(L, W - .6, W - .15, 2.9, 14.9, 0, .1, (1, 4))
for i, w in enumerate(low):
    a, lo, b, _ = w.bounds
    if i < 4:
        shop(h, w, K, 3 if i == 0 else 2)
    else:
        h.pane(w, K, 2, 1, -.3, sill=None)
    if i:
        f.box("grey", a, b, 2.25, 2.7, -.15, -.05, (0, 1, 3, 4, 5))
        f.box(D, a - .05, b + .05, lo - .1, lo, 0, .08)
        f.row("wood", a, b, .9, .6, .7, .78, -1.4, -.8)
cloth(sp[0][0] - .1, sp[0][1] + .1)
h.lights(11, 20.5, 2.2, -1.2, 6)
f.box("lamp", sp[1][0] - .5, sp[1][0] - .34, 1.75, 1.95, .0, .12)

# Beak Street
f = h.use("b")
W = h.W
sp = [(.7, 3.0), (3.85, 6.15), (7.0, 9.3), (10.15, 12.45)]
wing = [(13.5, 14.05), (14.85, 17.1)]
up, up2 = bays(sp, FL), bays(wing, FL[:2])
low = [s.box(1.2, .4, 5.9, 2.65), s.box(7.1, .4, 12.2, 2.65)]
door, wide = s.box(13.5, .05, 14.3, 2.8), s.box(14.95, .6, 16.7, 2.75)
h.face(K, DEEP, H, up + low, 0, 0, E)
h.face(K, DEEP, LOW, up2 + [door, wide], 0, E, W)
piers([3.42, 6.57, 9.72], 14.9)
f.box(L, .1, .5, 2.9, 14.9, 0, .1, (1, 4))
f.box(L, 12.65, 13.1, 2.9, 14.9, 0, .1, (1, 4))
piers([14.47], 10.9)
f.box(L, 17.5, W, 2.9, 10.9, 0, .1, (1, 4))
for w in low:
    shop(h, w, K, 3, 2)
    a, _, b, _ = w.bounds
    f.row("wood", a, b, 1.2, .8, .7, .78, -1.6, -.9)
    h.lights(a, b, 2.1, -1.1, 4)
h.leaves(door, K, D, 1, -.3)
h.pane(wide, K, 2, 1, -.3, sill=None)
cloth(.9, 6.0)
cloth(6.9, 12.5)
f.box(D, 0, E, 0, .35, 0, .08)
f.box(D, E, W, LOW - .05, LOW + .12, -.45, .1)
h.goods(3.6, 11.8, (1.5, 1.95), ("lamp", "white", "glass"), 9)
h.ring("grey", .45, H - .1, H + .12, s.union_all([Z("a", 0, 23.37, -1, .3), Z("b", -2, E, -1, .3)]), None, .2, "mitre")
h.save()
