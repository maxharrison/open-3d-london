from block import *

B, R, G, A, IN = "brick", "brick:red", "sash:green", "sash:awning", "stucco:in"
h = Block("49", BASE | {B: (0x5e4339, 0, .9), R: (0x8d4636, 0, .9), G: (0x74896a, 0, .6), A: (0x12924a, 0, .7), IN: (0xe0d2b4, 0, .8),
                        "green": (0x3e6a35, 0, .8), "wood": (0x8a6238, 0, .7), "lamp": (0xffd080, 0, .4)}, [(146, 415, 720, 253)], H=10.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(545)
h.body(B, head, inner=IN, floor="wood")
cols = [(161, 208), (244, 294), (335, 388)]
top, low = h.wins(cols, 321, 400), h.wins(cols, 451, 531)
h.face(B, head, H, top + low)
for row in (top, low):
    h.glaze(row, B, 3, 4)
    for w in row:
        x0, _, x1, y1 = w.bounds
        f.relief(R, s.Polygon([(x0 - .05, y1), (x1 + .05, y1), (x1 + .16, y1 + .33), (x0 - .16, y1 + .33)]), .008, .008, "none")
h.parapet(B, H, "slate")
# Set back roof storey with railing and louvres
h.prism("slate", h.slab(2.0, 7.5), H - .35, h.j["fronts"][0]["height"])
f.railing("iron", X(200), X(380), H + .1, H + 1.5, -.7, .35)
for k in range(9):
    f.box("iron", X(205) + k * .42, X(205) + k * .42 + .25, H + .1, H + .85, -.9, -.8)
f.beam("iron", (.1, head), (.1, H - .5), .09, .09, .07)
# Shop
door = s.box(X(165), .05, X(189), Y(612))
w1 = s.box(X(199), Y(688), X(260), Y(622))
dbl = s.box(X(265), .05, X(325), Y(622))
w2 = s.box(X(331), Y(688), X(398), Y(622))
h.face(G, DEEP, head, [door, w1, dbl, w2], .02)
f.box(G, 0, W, Y(583), Y(553), .02, .08, (4,))
f.cornice(G, 0, W, Y(553), head, .14, ends=False)
for k in range(17):
    f.bump("green", (k + .5) * W / 17, head + .08 + .04 * (k % 3), .2, .03, .12, 4)
h.awning(A, X(187), W - .03, Y(586), Y(611), .75, .22)
h.door(door, G, A, .3, -.3, False, G)
for w in (w1, w2):
    h.win(w, G, 2, 1, -.14, None, G, False, "clear")
    x0, y0, x1, _ = w.bounds
    f.box(G, x0, x1, .12, y0 - .08, .02, .06, (0, 4))
x0, _, x1, y1 = dbl.bounds
m = (x0 + x1) / 2
for a, b in ((x0, m), (m, x1)):
    h.door(s.box(a, .05, b, y1), G, G, 0, -.16, True, G)
for a in (146, 402):
    f.box(G, X(a), min(X(a + 13), W), 0, Y(553), .02, .11, (0, 4))
h.counter(1.2, 3.0, "wood", G)
h.goods(1.0, W - .6, (1.3, 1.9), ("wood", "sash", "green"), 10)
h.cafe(W - 1.5, -.9)
h.lights(1.0, W - .8, 2.4, -1.0, 4)
h.chimneys(B, H)
h.save()
