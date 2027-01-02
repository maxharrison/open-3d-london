from block import *

def _fine(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.014), d + .015, d + .015, "none")
Block.sign = _fine
B, R, G, O = "brick", "brick:red", "sash:green", "stone:gold"
h = Block("78", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x40342f, 0, .9), R: (0x93503c, 0, .9), G: (0x2f4a34, 0, .6), O: (0xc9ad6b, 0, .5), "stucco:red": (0xa8342c, 0, .6)},
          [(142, 478, 699, 212)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(545)
h.body(B, head)
ups = h.wins([(182, 228), (287, 331), (391, 436)], 282, 366) + h.wins([(182, 231), (283, 332), (385, 437)], 405, 495)
d1 = s.box(X(166), .05, X(203), Y(552))
w1 = s.box(X(207), .6, X(298), Y(548))
d2 = s.box(X(305), .05, X(355), Y(548))
w2 = s.box(X(362), .6, X(458), Y(548))
h.face(B, DEEP, H, ups + [d1, w1, d2, w2])
for i, w in enumerate(ups):
    h.win(w, B, 2, 4, -.1, "stone")
    h.lintel(R, w, .36, .02, .08)
h.parapet(B, H, "stone")
for w in (d1, d2):
    h.door(w, B, G, .35, -.2 if w is d1 else -.45, w is d2, G)
for w in (w1, w2):
    h.shopwin(w, B, 3, G, 2)
for a, b in ((142, 165), (203, 207), (298, 305), (355, 362), (458, 478)):
    f.box(G, X(a), X(b), 0, Y(545), 0, .07)
for a, b in ((207, 298), (362, 458)):
    f.box(G, X(a), X(b), 0, .6, -.05, .08)
f.box(G, 0, W, Y(545), Y(519), 0, .09)
f.cornice(G, 0, W, Y(519), Y(508), .15, ends=False)
h.sign("STATIONER &", X(208), X(298), Y(541), Y(522), .095, O, .17)
h.sign("RIPPON", X(305), X(355), Y(541), Y(522), .095, O, .17)
h.sign("NEWSAGENT", X(362), X(462), Y(541), Y(522), .095, O, .17)
h.sign("88", X(166), X(192), Y(541), Y(524), .095, O, .18)
f.box("stucco:red", X(378), X(402), .05, 1.65, .08, .13)
for c in (253, 410):
    h.goods(X(c - 40), X(c + 40), (.7, 1.2, 1.7), ("stucco:red", O, "sash", "stone"), 5, -1.2, .25)
h.lights(X(210), X(450), 2.2, -.8, 3)
for c in (230, 372):
    f.dormer("iron", X(c), .36, H, H + .95, -1.9, -.9, "slate", "flat", .1, 2, 1)
h.chimneys(B, H)
h.save()
