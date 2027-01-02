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


B, C, D, K = "brick", "stone", "wood", "iron"
h = Block("168", BASE | {B: (0x7d3e32, 0, .9), C: (0xbcaf93, 0, .8), K: (0x1d1e22, .2, .5), "red": (0xa8281c, 0, .5), "gold": (0xf0b030, 0, .4),
                         "pink": (0xd23a86, 0, .4), "blue": (0x2a48c8, 0, .4), D: (0x3a2820, 0, .6)}, [(283, 685, 845, 275)], 15.0)
H = h.H
f, X, Y, W = h.f, h.X, h.Y, h.W

def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters whose corners are kept in step with their height."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign

head = Y(682)
h.body(B, head, inner="in", floor=K)
ws = [w for y in ((365, 432), (480, 550)) for w in h.wins([(320, 360), (410, 450), (501, 543), (596, 637)], *y)]
ar = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(675), Y(600), True, 10) for a, b in ((316, 457), (491, 643))]
MID = Y(594)
h.face(B, MID, H, ws)
h.face(C, head, MID, ar)
for w in ws:
    pane(f, w, B, 1, 2, sill=C)
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.box(C, x0 - .12, x1 + .12, y1, y1 + .3, 0, .06, (4,))
    f.box(C, c - .18, c + .18, y1, y1 + .48, 0, .11, (4,))
for w in ar:
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.reveal(C, w, -.2, 0)
    f.relief("sash", w, -.2, -.2, "none")
    inn = w.buffer(-.08, join_style="mitre")
    for a, b in ((x0, c - .68), (c - .56, c + .56), (c + .68, x1)):
        for lo, hi in ((y0 + .1, y0 + 1.1), (y0 + 1.18, y1)):
            f.relief("glass", s.box(a, lo, b, hi).intersection(inn), -.18, -.18, "none")
    f.relief(C, ring(w, .42, y0), 0, .09)
    f.box(C, c - .22, c + .22, y1 - .02, Y(560), 0, .2, (4,))
    f.box(C, c - .5, c + .5, Y(560), Y(548), 0, .24, (4,))
for a, b in ((283, 310), (371, 400), (462, 492), (557, 588), (650, 685)):
    a, b = max(0, X(a)), min(W, X(b))
    f.box(C, a, b, MID, Y(326), 0, .1, (0, 1, 4))
    f.box(C, a + .2, b - .2, Y(400), Y(345), .1, .15, (4,))
for w in (ws[1], ws[2]):
    x0, y0, x1, _ = w.bounds
    f.box(C, x0 + .1, x1 - .1, y0 - .5, y0 - .14, 0, .08, (4,))
f.box(C, 0, W, Y(326), Y(312), 0, .12, (4,))
f.cornice(C, 0, W, Y(312), Y(284), .45)
h.parapet(C, H)
f.box(C, 0, W, Y(284), H, 0, .06, (4,))
f.relief(C, seg(X(418), X(546), H, H + .55, .7, 8), -.5, .1)
f.box(C, X(414), X(550), H + .45, H + .58, -.5, .16)
# The sign of the arcade: yellow lines round a red board.
t0, t1 = Y(737), Y(687)
f.box(K, 0, W, t0, t1, 0, .1, (4,))
f.box("gold", .05, W - .05, t0 + .04, t1 - .04, .1, .13, (4,))
f.box("red", .13, W - .13, t0 + .12, t1 - .12, .13, .15, (4,))
h.sign("LAS", X(315), X(428), t0 + .28, t1 - .28, .155, "gold", .2)
h.sign("VEGAS", X(452), X(660), t0 + .28, t1 - .28, .155, "gold", .2)
left = s.box(X(292), .05, X(376), Y(745))
mid = s.box(X(392), .05, X(464), Y(765))
win = s.box(X(486), .35, X(674), Y(765))
h.face(K, DEEP, head, [left, mid, win])
# The wooden doors on the left.
f.reveal(K, left, -.35, 0)
f.relief(D, left, -.35, -.35, "none")
x0, y0, x1, y1 = left.bounds
for k in range(4):
    a = x0 + k * (x1 - x0) / 4 + .05
    f.box(K, a, a + .03, .05, y1 - .45, -.35, -.32, (0, 1, 4))
f.box("gold", x0 + .5, x1 - .5, y1 - .35, y1 - .15, -.35, -.32, (4,))
# The open entrance with its coloured frame.
x0, y0, x1, y1 = mid.bounds
f.reveal("pink", mid, -.45, 0)
f.relief("blue", mid.buffer(.09, join_style="mitre").difference(mid).intersection(s.box(0, .05, W, 9)), 0, .08)
f.box("pink", x0 - .05, x1 + .05, y1 + .1, Y(740), 0, .1, (4,))
h.sign("GAME ARCADE", x0, x1, y1 + .17, y1 + .36, .105, "sash", .2)
h.shopwin(win, K, 3, K)
f.box("blue", x1 + .7, W - .35, y1 + .05, Y(742), 0, .05, (4,))
for k, c in enumerate(np.linspace(1.2, W - 1.2, 8)):
    f.box(K, c - .35, c + .35, .04, 1.75, -2.35, -1.75, (0, 4))
    f.box(("pink", "blue", "gold")[k % 3], c - .28, c + .28, .95, 1.6, -1.75, -1.73, (0, 1, 3, 4, 5))
h.lights(1, W - 1, 2.3, -1.0, 5, "gold")
h.chimneys(B, H)
h.save()
