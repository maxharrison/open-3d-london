from block import *

def _fine(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.014), d + .015, d + .015, "none")
Block.sign = _fine
B, R, K, O = "brick", "brick:dark", "iron:front", "stone:gold"
h = Block("79", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x6b4535, 0, .9), R: (0x4d3027, 0, .9), K: (0x151517, .1, .5), O: (0xe8b92c, 0, .5)}, [(180, 399, 699, 150)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(552)
h.body(B, head)
ups = [w for r in ((214, 276), (338, 401), (452, 523)) for w in h.wins([(218, 262), (313, 358)], *r)]
win = s.box(X(198), Y(617), X(297), Y(560))
d1 = s.box(X(301), .05, X(336), Y(560))
d2 = s.box(X(345), .05, X(383), Y(560))
h.face(B, DEEP, H, ups + [win, d1, d2])
for w in ups:
    h.win(w, B, 3, 4, -.1, "stone")
    h.lintel(R, w, .24, .01, .06)
h.parapet(B, H, "stone")
f.box(K, 0, W, 0, Y(617), 0, .05)
f.box(K, 0, X(198), Y(617), Y(552), 0, .05)
f.box(K, X(383), W, Y(617), Y(552), 0, .05)
f.box(K, 0, W, Y(555), Y(527), 0, .1)
h.sign("CHECKPOINT", X(190), X(296), Y(549), Y(531), .105, "sash", .2)
h.sign("DONER & FRIES", X(300), X(392), Y(548), Y(532), .105, O, .18)
h.shopwin(win, B, 3, O)
h.door(d1, B, K, .3, -.25, True, K)
h.door(d2, B, K, .3, -.25, False, K)
for a in (215, 240, 265):
    f.box(O, X(a), X(a + 18), 1.9, 2.3, -.3, -.27)
h.counter(X(205), X(295), O, K)
h.lights(X(200), X(330), 2.2, -.8, 3)
f.box("iron", .06, .14, Y(530), H, 0, .08)
h.chimneys(B, H)
h.save()
