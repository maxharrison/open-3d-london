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


B, D, G = "brick", "brick:dark", "sash:green"
h = Block("35", BASE | {B: (0x6f5949, 0, .9), D: (0x56453f, 0, .9), G: (0x17332b, 0, .5), "pink": (0xc96f78, 0, .8),
                        "lamp": (0xffc870, 0, .4), "wood": (0x6e4a30, 0, .7)}, [(103, 1655, 880, 207), (0, 100, 100, 0), (0, 100, 100, 0)], 13.8)
H = h.H

def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters whose corners are kept in step with their height."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign

head = h.Y(718)
h.body(B, head, floor="wood")
for i in (1, 2):
    h.use(i).face(B, DEEP, H, [])
    h.parapet(B, H, "slate")
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
houses = [(103, 383, B, [(128, 168), (216, 258), (306, 347)]), (383, 585, D, [(425, 466), (513, 555)]),
          (585, 888, B, [(622, 665), (713, 757), (805, 850)]), (888, 1100, D, [(920, 966), (1013, 1060)]),
          (1100, 1655, B, [(1135, 1183), (1232, 1280), (1327, 1377), (1440, 1490), (1540, 1588)])]
for a, b, wall, xs in houses:
    ws = [w for y in ((265, 343), (412, 505), (575, 665)) for w in h.wins(xs, *y)]
    h.face(wall, head, H, ws, 0, X(a), X(b))
    for w in ws:
        pane(f, w, wall, 1, 2, sill="slate")
h.parapet(B, H, "slate")
# The slate roof with eight dormers.
q = lambda t, d, y: f.at(t, y, d)
a, b = X(245), X(1530)
f.m.hexa("slate", [q(a, -.5, H - .32), q(b, -.5, H - .32), q(b, -6.3, H - .32), q(a, -6.3, H - .32),
                   q(a + .3, -1.7, 15.2), q(b - .3, -1.7, 15.2), q(b - .3, -5.2, 15.2), q(a + .3, -5.2, 15.2)], (0,))
for c in (470, 555, 700, 788, 938, 1025, 1177, 1268):
    c = X(c)
    f.box("sash", c - .5, c + .5, H - .3, H + .95, -2, -.75, (0, 2, 4))
    f.box("slate", c - .58, c + .58, H + .95, H + 1.05, -2, -.65, (4,))
    pane(f, s.box(c - .5, H - .3, c + .5, H + .95), None, 1, 1, -.75, sill=None, frame=.12)
h.chimneys(B, H)
# The dark green front of the restaurant.
low = Y(848)
shop = [s.box(X(a), low, X(b), Y(752)) for a, b in ((385, 575), (642, 833), (892, 1145), (1155, 1343), (1412, 1500))]
side = [s.box(X(170), .08, X(238), Y(752)), s.box(X(1532), .08, X(1585), Y(752))]
door = s.box(X(246), .05, X(326), Y(752))
h.face(G, DEEP, head, shop + side + [door])
f.cornice(G, 0, W, head - .1, head + .12, .14, ends=False)
for w in shop:
    h.shopwin(w, G, 2, G)
for w in side:
    h.shopwin(w, G, 1, G)
x0, y0, x1, y1 = door.bounds
m_ = (x0 + x1) / 2
h.door(s.box(x0, y0, m_, y1), G, G, .4, glazed=True, frame=G)
h.door(s.box(m_, y0, x1, y1), G, G, .4, glazed=True, frame=G)
for a, b in ((106, 160), (590, 632), (840, 884), (1352, 1404), (1594, 1652)):
    f.box(G, X(a), X(b), .0, Y(752), 0, .07, (0, 1, 4))
for a, b in ((292, 580), (587, 835), (882, 1152), (1154, 1475)):
    h.awning("pink", X(a), X(b), Y(746), Y(778), 1.3, .16)
for c in (468, 726, 995, 1269):
    h.sign("BILL'S", X(c) - .6, X(c) + .6, Y(742), Y(726), .05, "sash", .2)
for c in (5.9, 11.0, 13.2, 16, 18.6, 21.2):
    f.box("wood", c - .4, c + .4, .72, .77, -1.2, -.6, (0, 4))
    f.box("iron", c - .04, c + .04, .04, .72, -.9, -.86, (0, 1, 3, 4, 5))
h.goods(5, 24, (1.5, 2.0), ("lamp", "sash", "pink", "wood"), 5)
h.lights(4, 25, 2.3, -1.0, 7)
h.save()
