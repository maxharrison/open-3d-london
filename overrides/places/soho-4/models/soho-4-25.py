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


K, C, B = "brick", "stone", "blue"
h = Big("25", BASE | {K: (0x54463f, 0, .9), C: (0xb4aa9a, 0, .8), B: (0x1c2748, 0, .8), "stone:dark": (0x8d8375, 0, .8), "sash": (0xd6d0c2, 0, .6),
                      "gold": (0xe0a850, .1, .5), "in": (0x8a6a4a, 0, .8), "wood": (0x4a3226, 0, .7)},
        {"a": ("25a", "25a", 0, 29.17), "b": ("25b", "25b", 150, 838), "c": ([529347.51, 180921.8], [529346.82, 180918.68], 0, 3.2)})
Z = h.zone
TA, TB = 15.5, 11.7
h.mass([(Z("a", 3, 60, 2.5, 12), 20.6, "slate", "slate"), (Z("a", 3, 60, 12, 16), 17.5, "slate", "slate"), (Z("b", -3, 11.5, -1, 3), 11.4, K, "slate"),
        (Z("a", -6, 60, -1, 3), 15.2, K, "slate"), (Z("a", -60, 60, 3, 12), 15.2, K, "slate"), (None, 9.9, K, "slate")],
       [("a", .3, 19.6, 2.95, "in", "wood"), ("a", 20.2, 25.2, 2.95, "in", "wood"), ("b", 3.9, 13.1, 2.95, "in", "wood")])
F = ((5.35, 7.05), (8.95, 10.75), (12.35, 14.1))


def front(bays, piers, floors, top, holes):
    """The brick floors: bays are the clear widths between the piers."""
    f = h.f
    wins = [(s.box(a + .32, lo, b - .32, hi), k) for a, b in bays for k, (lo, hi) in enumerate(F[:floors])]
    lo, hi = F[0][0], F[floors - 1][1]
    h.face(K, 5.2, top, [s.box(a + .32, lo, b - .32, hi) for a, b in bays])
    for a, b in bays:       # one opening for all floors, with the brick between them drawn over it
        a, b = a + .32, b - .32
        n = 3 if b - a > 1.5 else 2
        h.cheeks(C, s.box(a, lo, b, hi), -.3)
        f.relief("sash", s.box(a, lo, b, hi), -.3, -.3, "none")
        f.relief("glass", s.box(a + .07, lo + .07, b - .07, hi - .07), -.28, -.28, "none")
        for k in range(1, n):
            c = a + (b - a) * k / n
            f.relief("sash", s.box(c - .025, lo, c + .025, hi), -.26, -.26, "none")
        for k in range(floors):
            y = F[k][0] + 1.1
            f.relief("sash", s.box(a, y, b, y + .05), -.26, -.26, "none")
            if k:
                f.box(K, a, b, F[k - 1][1], F[k][0], -.3, 0, (1, 3, 4, 5))
    for w, k in wins:
        ring = w.buffer(.32, join_style="mitre").difference(w)
        f.relief(C, ring.intersection(s.box(-9, 5.2, 99, 99)), .03, .03, "none")
        if k:
            x0, y0, x1, _ = w.bounds
            f.relief("stone:dark", s.box(x0 - .05, y0 - .1, x1 + .05, y0), .05, .05, "none")
    for a, b in piers:
        f.box(K, a, b, 5.5, top - .75, 0, .1, (0, 1, 4))
        f.box(C, a - .05, b + .05, top - .75, top - .3, 0, .16, (1, 3, 4, 5))
        f.box(C, a, b, 0, 3.6, 0, .1, (0, 1, 4))
        f.box(C, a - .05, b + .05, 3.6, 3.8, 0, .14, (1, 3, 4, 5))
        f.box(C, a - .05, b + .05, 0, .6, .0, .14, (0, 3, 4, 5))
    h.face(C, DEEP, 5.2, holes)
    f.box("stone:dark", 0, h.W, 4.45, 4.5, 0, .05)


# Upper James Street
f = h.use("a")
W = h.W
P = (W - 2.6) / 8
edge = [0, 2.6] + [2.6 + P * (i + 1) for i in range(8)]
piers = [(max(q - .4, 0), min(q + .4, W)) for q in edge]
bays = [(a[1] + .03, b[0] - .03) for a, b in zip(piers, piers[1:])]
lows = [.95, .95, .95, .95, .1, .95, .05, .9, 0]
tops = [2.9] * 6 + [3.3, 3.3, 3.5]
holes = [s.box(a + .12 + (.45 if i == 6 else 0), lo, b - .12 - (.45 if i == 6 else 0), hi) for i, ((a, b), lo, hi) in enumerate(zip(bays, lows, tops))]
front(bays, piers, 3, TA, holes)
for i, q in enumerate(holes):
    a, _, b, _ = q.bounds
    if i == 4:
        h.leaves(q, C, "iron", 2, -.35, "glass", .5, .8, "gold")
    elif i == 8:
        h.cheeks(C, q, -.38)
        f.relief("stone:dark", q, -.38, -.38, "none")
        f.relief("slate", s.box(a, 2.5, b, 3.5), -.36, -.36, "none")
    else:
        shop(h, q, C, 2 if i in (0, 6) else 3)
    if i < 6:
        shade(f, B, a - .05, b + .05, 3.3, 2.5, .8, 0)
        f.box(B, a - .05, b + .05, 2.2, 2.5, .77, .8, (0, 1, 3, 5))
        f.relief("gold", s.box(a, 2.25, b, 2.28), .81, .81, "none")
for i in range(7):
    c = sum(piers[i]) / 2
    f.box("gold", c - .07, c + .07, 2.3, 2.85, .1, .15, (0, 1, 3, 4, 5))
c = sum(bays[4]) / 2
f.box(C, c - 1.3, c + 1.3, 3.7, 4.3, 0, .1)
h.sign("BOB BOB RICARD", c - 1.2, c + 1.2, 3.87, 4.12, .1, "iron", .2)
c = sum(bays[0]) / 2
f.box(C, c - .8, c + .8, 3.75, 4.25, 0, .1)
h.sign("BOB BOB", c - .72, c + .72, 3.88, 4.12, .1, "iron", .2)
h.sign("ONE UPPER JAMES STREET", bays[6][0], bays[7][1], 3.95, 4.27, .0, "iron", .15)
for x in (0, 2):
    f.row("gold", 4.2 + x * P, 5.8 + x * P, .8, .4, 1.3, 1.6, -2.0, -1.8)

# The corner, of which no picture shows more than the cornices
f = h.use("c")
h.face(K, 5.2, TA, [])
h.face(C, DEEP, 5.2, [])

# Beak Street
f, X = h.use("b"), h.X
W = h.W
piers = [(0, X(197)), (X(317), X(360)), (X(487), X(530)), (X(657), X(701)), (X(794), W)]
bays = [(a[1] + .03, b[0] - .03) for a, b in zip(piers, piers[1:])]
holes = [s.box(a + .12, .95 if i else .15, b - .12, 2.9) for i, (a, b) in enumerate(bays)]
front(bays, piers, 2, TB, holes)
for i, q in enumerate(holes):
    a, _, b, _ = q.bounds
    if i:
        shop(h, q, C, 3 if i < 3 else 2)
    else:
        h.cheeks(C, q, -.38)
        f.relief(C, q, -.38, -.38, "none")
        flat(f, a + 1.4, b, .95, 2.9, -.35, 1, 1, "iron")
        flat(f, a + .55, a + 1.35, .3, 2.5, -.35, 2, 2, "iron")
        f.box(C, a, a + 1.4, 0, .28, -.35, .1)
    shade(f, B, a - .05, b + .05, 3.3, 2.5, .8, 0)
    f.box(B, a - .05, b + .05, 2.2, 2.5, .77, .8, (0, 1, 3, 5))
    f.relief("gold", s.box(a, 2.25, b, 2.28), .81, .81, "none")
for p in piers[1:]:
    c = sum(p) / 2
    f.box("gold", c - .07, c + .07, 2.3, 2.95, .1, .15, (0, 1, 3, 4, 5))
c = sum(bays[3]) / 2
f.box(C, c - 1, c + 1, 3.75, 4.35, 0, .1)
h.sign("BOB BOB", c - .75, c + .75, 3.9, 4.17, .1, "iron", .2)
for x in (4.9, 8.4):
    f.row("gold", x - .8, x + .8, .8, .4, 1.3, 1.6, -2.0, -1.8)
b = Z("b", 0, 99, -2, .3)
ac = Z("a", -6, 29.17, -2, .3)
both = s.union_all([ac, b, Z("c", -2, 6, -2, .3)])
h.ring(C, .55, 4.85, 5.2, both, None, .2, "mitre")
h.ring(C, .9, TA - .45, TA + .1, s.union_all([ac, Z("c", 0, 6, -2, .3)]), "stone:dark", .2, "mitre")
h.ring(C, .9, TB - .45, TB + .1, b, "stone:dark", .2, "mitre")
h.save()
