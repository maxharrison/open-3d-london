from block import *

seg = lambda x0, x1, y0, sp, rise, n=6: s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * k / n, sp + rise * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1))])
ring = lambda w, t, low: w.buffer(t, join_style="mitre", mitre_limit=2).difference(w).intersection(s.box(-99, low, 99, 99))


def pane(f, w, wall, cols=1, rows=2, d=-.14, wood="sash", glass="glass", sill="stone", bar=.05, frame=.07):
    """A window of few triangles: a light plate with the panes laid on it."""
    x0, y0, x1, y1 = w.bounds
    if wall:
        f.reveal(wall, w, d, 0)
    f.relief(wood, w, d, d, "none")
    inner = w.buffer(-frame, join_style="mitre")
    a, b, c, e = inner.bounds
    for i in range(cols):
        for j in range(rows):
            p = s.box(a + (c - a) * i / cols + bar / 2 * (i > 0), b + (e - b) * j / rows + bar / 2 * (j > 0),
                      a + (c - a) * (i + 1) / cols - bar / 2 * (i < cols - 1), b + (e - b) * (j + 1) / rows - bar / 2 * (j < rows - 1))
            f.relief(glass, p.intersection(inner), d + .02, d + .02, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, y0 - .11, y0, -.02, .08, (0, 3, 4, 5))


C, D, RD, K = "stone", "stone:dark", "red", "iron"
h = Block("147", BASE | {C: (0xb9b4a2, 0, .8), D: (0x8b877a, 0, .8), RD: (0x8c1f22, 0, .5), K: (0x20262b, .2, .4), "gold": (0xe0b860, .3, .4),
                         "lamp": (0xffc060, 0, .4), "wood": (0x6e4428, 0, .7)}, [(95, 303, 800, 345), (140, 638, 801, 345)], 10.5)
H, head = h.H, 3.75
o = h.j["origin"]
g = Front(h.m, *inset((529603.31 - o[0], 180984.55 - o[1]), (529601.66 - o[0], 180984.82 - o[1]), h.mid, IN), inside=h.mid)
h.sides.append((g, (0, g.length, 1, 0)))
h.body(C, head, floor="wood")


def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters whose corners are kept in step with their height."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign


def gable(c, half):
    """The shaped gable with its window and the round head."""
    f = h.f
    win = s.box(c - .78, 10.6, c + .78, 12.0)
    pts = [(-1, 10.4), (1, 10.4), (.97, 10.7), (.72, 11.5), (.5, 12.5), (.42, 12.7), (.42, 13.2), (-.42, 13.2), (-.42, 12.7), (-.5, 12.5), (-.72, 11.5), (-.97, 10.7)]
    wall = s.Polygon([(c + x * half, y) for x, y in pts])
    f.relief(C, wall.difference(win), 0, 0, "none")
    f.relief(C, wall, -.5, 0, "all", False)
    pane(f, win, C, 3, 2, -.16, C, sill=D, bar=.14, frame=.05)
    f.box(D, c - .5 * half, c + .5 * half, 13.15, 13.35, -.5, .13)
    f.relief(C, seg(c - .46 * half, c + .46 * half, 13.35, 13.4, .85, 8), -.5, .04)
    f.relief(D, ring(seg(c - .3 * half, c + .3 * half, 13.35, 13.4, .5, 6), .12, 13.35), .04, .1)
    f.box(C, c - .12, c + .12, 14.2, 14.75, -.35, -.1)
    for k in (-1, 1):
        f.box(D, c + k * .96 * half - .16, c + k * .96 * half + .16, 10.5, 10.95, -.4, .08, (0, 4))


def upper(lights):
    f, W = h.f, h.W
    ws = [(s.box(a, y0, b, y1), n) for a, b, n in lights for y0, y1 in ((4.3, 5.85), (7.2, 8.95))]
    h.face(C, head, H, [w for w, _ in ws])
    for w, n in ws:
        pane(f, w, C, n, 2, -.16, C, sill=D, bar=.13, frame=.04)
    f.cornice(D, 0, W, 3.7, 3.98, .2, ends=False)
    f.box(D, 0, W, 6.45, 6.57, 0, .07, (4,))
    f.cornice(C, 0, W, 9.1, 9.75, .26, ends=False)
    f.box(D, 0, W, 9.75, 9.82, 0, .27, (4,))
    h.parapet(C, H, D)


# Wardour Street.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
upper([(X(180), X(228), 2), (X(270), X(344), 3), (X(498), X(570), 3), (X(604), X(626), 1)])
# The shallow bay in the middle stands out from the wall.
a, b = X(372), X(470)
for y0, y1 in ((4.3, 5.85), (7.2, 8.95)):
    f.box(C, a, b, max(y0 - .75, 4.0), y0, 0, .2, (4,))
    f.box(C, a, b, y1, y1 + .2, 0, .2, (4,))
    f.box(C, a, b, y0, y1, 0, .12, (0, 1, 4))
    for k in range(4):
        x = a + .12 + k * (b - a - .24) / 4
        for lo, hi in ((y0 + .05, y0 + (y1 - y0) * .62), (y0 + (y1 - y0) * .68, y1 - .05)):
            f.relief("glass", s.box(x + .05, lo, x + (b - a - .24) / 4 - .05, hi), .135, .135, "none")
gable(X(420), 2.15)
shop = [s.box(X(p), 1.0, X(q), 2.95) for p, q in ((375, 418), (432, 474), (543, 588))]
door = s.box(X(486), .05, X(528), 2.95)
porch = f.opening((X(318) + X(361)) / 2, (X(361) - X(318)) / 2, .05, 3.2, True, 6)
dark = s.box(X(250), .05, X(300), 2.9)
h.face(C, DEEP, head, shop + [door, porch, dark])
for w in shop:
    h.shopwin(w, C, 1, RD)
h.door(door, C, RD, .0, glazed=True, frame=RD)
pane(f, porch, C, 1, 1, -.5, RD, K, None)
pane(f, dark, C, 1, 1, -.5, K, K, None)
for p, q in ((368, 486), (528, 600)):
    f.box(K, X(p), X(q), 0, .95, 0, .06, (0, 4))
for p in (425, 480, 535, 596):
    f.box(C, X(p) - .1, X(p) + .1, .95, 3.0, 0, .08, (0, 1, 4))
f.box(RD, X(364), X(600), 3.02, 3.68, 0, .12, (4,))
h.sign("YEYE", X(392), X(440), 3.18, 3.52, .125, "gold", .2)
h.sign("NOODLE", X(447), X(499), 3.2, 3.44, .125, "gold", .17)
h.sign("DUMPLING", X(514), X(580), 3.2, 3.44, .125, "gold", .17)
h.sign("&", X(502), X(511), 3.2, 3.44, .125, "gold", .17)
h.goods(4.8, 9, (1.6, 2.1), ("red", "gold", "sash", "wood"), 6)
h.lights(4.8, 9, 2.6, -.8, 4)
for c in (5.3, 6.6):
    f.box("wood", c - .4, c + .4, .72, .77, -1.2, -.6, (0, 4))
# Peter Street.
h.use(2)
f, L = h.f, h.W
h.face(C, DEEP, H, [])
for y0, y1, d in ((3.7, 3.98, .2), (6.45, 6.57, .07), (9.35, 9.82, .26)):
    f.box(D, -.05, L + .05, y0, y1, -.1, d, (4,))
# The chimney stack stands on the corner.
f.box(C, -.1, L + .1, H - .3, 13.5, -1.5, 0, (0,))
f.box(D, -.2, L + .2, 13.5, 13.8, -1.6, .1)
f.box(D, -.15, L + .15, 12.3, 12.42, -1.55, .05)
h.use(0)
f, X, W = h.f, h.X, h.W
upper([(1.35, 3.1, 3), (6.3, 8.4, 3)])
gable(5.0, 2.3)
shop = [s.box(x, 1.0, x + w, 2.95) for x, w in ((1.2, .95), (4.4, 1.1), (8.1, 1.2))]
doors = [s.box(x, .05, x + .95, 2.95) for x in (2.8, 6.4)]
h.face(C, DEEP, head, shop + doors)
for w in shop:
    h.shopwin(w, C, 1, RD)
for w in doors:
    h.door(w, C, RD, .6, frame=RD)
for p, q in ((.9, 2.7), (3.85, 6.3), (7.45, 10.3)):
    f.box(K, p, q, 0, .95, 0, .06, (0, 4))
for p in (1.0, 2.5, 4.05, 5.95, 7.7, 9.6):
    f.box(C, p - .15, p + .15, .95, 3.0, 0, .08, (0, 1, 4))
f.box(RD, 1.2, 8.0, 3.02, 3.6, 0, .12, (4,))
h.lights(1.5, 8.5, 2.6, -.8, 4)
# The slate roof.
rect = h.plan.buffer(-.7, join_style="mitre").simplify(1.6)
assert len(rect.exterior.coords) == 5
top = s.affinity.scale(rect, .3, .3)
e = lambda g_, y: [(x, y, -z) for x, z in list(g_.exterior.coords)[:4]]
h.m.hexa("slate", e(rect, H - .35) + e(top, 14.1), (0,))
h.save()
