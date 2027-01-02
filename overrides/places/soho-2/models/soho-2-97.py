from block import *

B, BD, W_, IN = "brick", "brick:dark", "wood", "stucco:in"
h = Block("97", BASE | {B: (0x6c5c4c, 0, .9), BD: (0x4c3e34, 0, .9), W_: (0x6c3220, 0, .6), IN: (0xb0a894, 0, .8),
                        "sash:dark": (0x44221a, 0, .6)}, [(100, 385, 830, 205)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(205)
head = Y(682)
h.shell(B, head, H, inner=IN, floor=W_)
wins, ns = [], []
for y0, y1, off in ((292, 370, 4), (430, 497, 0), (568, 638, -2)):
    for a, b, n in ((123, 170, 1), (186, 281, 2), (298, 351, 1)):
        wins.append(h.rect(a + off, b + off, y0, y1))
        ns.append(n)
h.face(B, head, H, wins)
for w, n in zip(wins, ns):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3 if n == 1 else 6, 3, -.12)
    if n == 2:
        f.box("sash", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y0, y1, -.12, -.07, (0, 1, 4))
    h.lintel(BD, w, .22, .015, .06)
# Brick teeth under the coping.
for k in range(14):
    c = (k + .5) * W / 14
    f.box(BD, c - .09, c + .09, H - .25, H - .02, 0, .06, (4,))
h.parapet(B, H)
shop = s.box(X(120), .35, X(240), Y(700))
d1 = s.box(X(258), .05, X(294), Y(730))
d2 = s.box(X(308), .05, X(354), Y(730))
h.face(W_, DEEP, head, [shop, d1, d2], .02)
h.win(shop, W_, 2, 1, -.14, None, W_, False, "clear")
f.box(W_, shop.bounds[0], shop.bounds[2], Y(728) - .04, Y(728) + .04, -.14, -.1)
h.door(d1, W_, W_, 0, -.16, False, "sash:dark")
h.door(d2, W_, "sash:dark", 0, -.5, False, W_)
for k in range(5):
    z = Y(727) + k * .11
    f.box("sash:dark", X(242), X(384), z, z + .04, .02, .05, (0, 4))
f.box("iron", 0, W, head - .02, head + .1, 0, .08)
f.box(B, 0, X(116), 0, head - .02, .02, .06, (0, 4))
f.box("iron", X(296), X(304), Y(782), Y(755), .02, .06)
f.box("iron", X(358), X(378), Y(745), Y(700), .02, .1)
f.box("stone", .6, 2.2, .04, 1.4, -1.9, -1.4, (0,))
h.goods(.8, 2.4, (1.9,), ("sash", "iron"), 3)
h.chimneys(B, H)
h.save()
