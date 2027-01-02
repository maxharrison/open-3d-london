from block import *

# Small trim shows only its front and top, to keep within the triangles.
_trim = Front.box
def trim(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    if d0 >= -.2 and d1 - d0 <= .12 and s1 - s0 < 3 and h1 - h0 < .5:
        skip = (0, 3, 4, 5) if s1 - s0 > .12 else (0, 1, 3, 4, 5)
    _trim(f, name, s0, s1, h0, h1, d0, d1, skip)
Front.box = trim
# An opening shows its top and sides, not its sill.
def reveal(f, name, shape, d0, d1=0):
    x0, y0, x1, y1 = shape.bounds
    for p, q in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0))):
        a, b, c, e = f.at(*p, d0), f.at(*q, d0), f.at(*q, d1), f.at(*p, d1)
        n = np.cross(b - a, c - a)
        inward = f.at((x0 + x1) / 2, (y0 + y1) / 2, (d0 + d1) / 2) - (a + c) / 2
        t = [[a, b, c], [a, c, e]]
        f.m.add(name, t if np.dot(n, inward) > 0 else [u[::-1] for u in t])
Front.reveal = reveal

W_, B, IN = "stucco", "brick", "stucco:in"
D, T = "iron", "stone:trim"
h = Block("125", BASE | {W_: (0xdbd9d2, 0, .85), "stucco:base": (0xc9c8c0, 0, .85), B: (0x7d664a, 0, .9), IN: (0xd8c9a4, 0, .8),
                         "wood": (0x6e4e34, 0, .7), T: (0xa9a69c, 0, .8), "lamp": (0xffd080, 0, .4)},
          [(148, 665, 749, 100), (163, 515, 900, 180)])
G = "stucco:base"
H, head = h.H, 3.4
h.body(B, head, inner=IN, floor="wood")

def pane(w, wall, frame, rail=True, d=-.16):
    x0, y0, x1, y1 = w.bounds
    f = h.f
    f.reveal(wall, w, d, 0)
    f.relief("glass", w, d, d, "none")
    f.relief(frame, w.difference(w.buffer(-.06, join_style="mitre")), d + .01, d + .01, "none")
    f.box(frame, (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1, d, d + .02, (0, 1, 3, 4, 5))
    if rail:
        f.box(frame, x0, x1, (y0 + y1) / 2 - .025, (y0 + y1) / 2 + .025, d, d + .025, (3, 4, 5))
# Sheraton Street, white render.
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
top = min(H, 12.6)
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((182, 232), (312, 381), (448, 527)) for a, b in ((219, 261), (313, 356), (486, 522), (583, 616))]
big = s.box(X(233), Y(695), X(356), Y(589))
door = s.box(X(499), .05, X(596), Y(586))
h.face(W_, Y(538), top, wins)
h.face(G, DEEP, Y(538), [big, door], .02)
for k, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    pane(w, W_, "sash")
    x0, y0, x1, y1 = w.bounds
    f.box(T, x0 - .07, x1 + .07, y0 - .09, y0, 0, .08, (4,))
    if k < 8:
        f.box(T, x0 - .08, x1 + .08, y1, y1 + .32, 0, .03, (4,))
f.box(W_, 0, W, Y(541), Y(533), 0, .08, (4,))
f.box("stone", 0, W, top, top + .08, -.5, .06)
for py in (633,):
    for a, b in ((148, 213), (378, 476), (620, 665)):
        f.box(T, X(a), X(b), Y(py), Y(py) + .025, .02, .03, (1, 3, 4, 5))
for a, b, c, d in ((213, 233, 568, 705), (356, 377, 568, 705), (213, 377, 568, 588)):
    f.box(W_, X(a), X(b), Y(d), Y(c), .02, .06, (4,))
h.shopwin(big, G, 4, D, 2)
h.door(door.intersection(s.box(0, 0, X(548), 9)), G, D, .45, -.2, True, D)
h.door(door.difference(s.box(0, -1, X(548), 9)), G, D, .45, -.2, True, D)
h.lights(X(230), X(600), 2.9, -1.0, 2)

# Great Chapel Street, brown brick.
h.H = H = h.j["fronts"][1]["height"]
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = ((213, 265), (308, 360), (404, 456))
low = ((224, 272), (318, 368), (415, 465))
wins = [h.rect(a, b, y0, y1) for y0, y1, c in ((325, 392, cols), (472, 532, cols), (615, 696, low)) for a, b in c]
doors = [s.box(X(a + 6), .15, X(b + 6), Y(765)) for a, b in low]
h.face(B, DEEP, H, wins + doors)
for w in wins:
    pane(w, B, "sash", False)
    x0, y0, x1, y1 = w.bounds
    f.box("stone", x0 - .07, x1 + .07, y0 - .1, y0, 0, .08, (4,))
for w in doors:
    h.win(w, B, 2, 1, -.18, None, T, False, "clear")
for py, ht, out in ((528, .18, .12), (710, .1, .06), (262, .16, .1), (235, .14, .15), (205, .14, .12)):
    h.band("stone", py, ht, out)
for py in (790, 812):
    for a, b in ((163, 228), (285, 322), (381, 420), (478, 515)):
        f.box(T, X(a), X(b), Y(py), Y(py) + .04, 0, .02, (1, 3, 4, 5))
h.parapet(B, H, "stone")
for px in (170, 505):
    f.box(D, X(px), X(px) + .1, 0, Y(270), 0, .1, (0, 4))
f.railing(D, .05, W - .05, .05, 1.35, .11, .3)
h.goods(1.0, W - 1.0, (1.5,), ("sash", "wood", T), 4)
h.lights(1.0, W - 1.0, 2.8, -1.2, 2)
h.save()
