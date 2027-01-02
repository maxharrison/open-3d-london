from block import *

B, R, G, IN = "brick", "brick:red", "sash:green", "stucco:in"
h = Block("36", BASE | {B: (0x6e5a4a, 0, .9), R: (0x8b4c3a, 0, .9), G: (0x2e3a2d, 0, .6), IN: (0xd8ccb4, 0, .8),
                        "wood": (0x6e4a30, 0, .7), "lamp": (0xffd080, 0, .4), "sash:cream": (0xcfc8ae, 0, .7)}, [(121, 456, 750, 103)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(550)
h.body(B, head, inner=IN, floor="wood")
cols = [(175, 229), (269, 323), (362, 415)]
top, mid, low = h.wins(cols, 154, 224), h.wins(cols, 286, 381), h.wins(cols, 449, 550)
flat = s.box(X(146), .05, X(190), Y(600))
door = s.box(X(196), .05, X(236), Y(600))
win = s.box(X(247), Y(716), X(418), Y(604))
h.face(B, head, H, top + mid + low)
h.glaze(top, B, 3, 4)
h.glaze(mid, B, 3, 4)
h.glaze(low, B, 3, 4, sill=None)
for row, y in ((mid, 286), (low, 449)):
    for w in row:
        x0, _, x1, y1 = w.bounds
        f.relief(R, s.Polygon([(x0 - .06, y1), (x1 + .06, y1), (x1 + .18, y1 + .34), (x0 - .18, y1 + .34)]), .008, .008, "none")
for w in top:
    h.lintel("stone", w, .07, .02, .02)
h.parapet(B, H, "slate")
f.beam("sash", (X(131), head), (X(131), Y(140)), .09, .09, .06)
f.box("sash", X(126), X(137), Y(150), Y(134), 0, .13)
# Shop front
h.face(G, DEEP, head, [flat, door, win], .02)
f.box(G, 0, W, Y(598), Y(558), .02, .08, (4,))
f.cornice(G, 0, W, Y(558), head + .1, .13, ends=False)
h.sign("JOHN WILKES", X(190), X(390), Y(589), Y(567), .095, "sash:cream", .1)
for a, b in ((121, 145), (420, 456)):
    f.box(G, X(a), X(b), 0, Y(598), .02, .09, (0, 4))
h.door(flat, G, G, .5, -.2, False, G)
h.sign("79", X(155), X(180), Y(640), Y(625), -.18, "sash:cream")
h.door(door, G, G, .55, -.35, True, G)
h.win(win, G, 4, 1, -.16, None, G, False, "clear")
x0, y0, x1, y1 = win.bounds
for k in range(4):
    a, b = x0 + k * (x1 - x0) / 4, x0 + (k + 1) * (x1 - x0) / 4
    m, r = (a + b) / 2, (b - a) / 2
    arc_ = [(m + r * np.cos(t), y1 - r + r * np.sin(t)) for t in np.linspace(0, np.pi, 7)]
    f.relief(G, s.box(a, y1 - r, b, y1).difference(s.Polygon(arc_)), -.13, -.13, "none")
f.box(G, x0 - .08, x1 + .08, y0 - .14, y0, -.05, .1, (4,))
f.box(G, x0, x1, .1, y0 - .22, .02, .06, (0, 4))
# Inside: dress stands and shelves
for c in (x0 + .5, x0 + 1.9):
    f.box("iron", c - .025, c + .025, .04, .9, -.62, -.58, (0, 1))
    f.lathe("sash:cream", c, -.6, [(.18, .8), (.12, 1.2), (.19, 1.45), (.05, 1.62)], 6)
h.goods(1.0, W - .4, (1.1, 1.9), ("sash:cream", "wood", G), 7)
h.lights(.8, W - .5, head - .3, -1.0, 3)
h.chimneys(B, H)
h.save()
