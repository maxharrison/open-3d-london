from util_h1 import *

B, C, K = "brick", "stone", "sash:dark"
h = Block("27", BASE | {B: (0x66594c, 0, .9), "brick:dark": (0x4c4238, 0, .9), C: (0xc6c2b6, 0, .8), K: (0x1d1e21, 0, .5), "in": (0x8a6444, 0, .8),
                        "wood": (0x6e4428, 0, .7), "stone:leaf": (0x41632f, 0, .9), "lamp": (0xffc060, 0, .4)}, [(128, 443, 855, 135)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(718)
h.body(B, head, floor="wood")
arches = [arched(h, 184, 232, 256, 285, 325), arched(h, 298, 403, 236, 268, 315)]
ups = [h.rect(180, 230, 388, 474), h.rect(296, 404, 376, 467), h.rect(181, 229, 540, 606), h.rect(296, 403, 533, 608)]
h.face(B, head, H, arches + ups)
for a, cols in zip(arches, (1, 3)):
    h.win(a, B, cols, 2, -.18, C)
    big = s.affinity.scale(a, 1.0, 1.0).buffer(.22, quad_segs=3)
    f.relief(C, big.difference(a).intersection(s.box(0, a.bounds[3] - (a.bounds[2] - a.bounds[0]) / 2 - .1, W, 99)), 0, .07)
for i, w in enumerate(ups):
    h.win(w, B, 1 if i % 2 == 0 else 3, 2, -.18, C)
    h.lintel(C if i < 2 else "brick:dark", w, .14, .02, .04)
for a, b in ((130, 176), (240, 284), (418, 443)):
    f.box(B, X(a), X(b), Y(625), Y(270), 0, .07, (4,))
    f.box(C, X(a), min(X(b + 3), W), Y(278), Y(262), 0, .11)
f.relief("brick:dark", s.box(X(238), Y(250), X(290), Y(212)), .006, .006, "none")
f.box("brick:dark", 0, W, Y(215), Y(188), 0, .05)
f.cornice(C, 0, W, Y(188), Y(165), .15, ends=False)
f.box("iron", 0, W, Y(165), Y(145), 0, .1)
f.box("iron", X(430), X(438), Y(610), Y(145), .02, .13)
for a, b in ((165, 231), (288, 411)):
    f.box(C, X(a), X(b), Y(632), Y(622), 0, .1)
for a, b in ((130, 176), (180, 228), (236, 290), (300, 352), (360, 410)):
    f.box("iron", X(a), X(b), Y(622), Y(610), 0, .14)
    f.bump("stone:leaf", (X(a) + X(b)) / 2, Y(605), .28, .06, .09, 4)
f.box(K, 0, W, Y(698), Y(645), 0, .08)
h.sign("FLAT WHITE", X(165), X(290), Y(680), Y(662), .1, "sash", .14)
win = s.box(X(140), .1, X(340), head - .05)
door = s.box(X(356), .05, X(415), Y(700))
h.face(K, DEEP, head, [win, door], .02)
h.door(door, K, K, .6, -.25, False, K)
h.shopwin(win, K, 4, K)
f.box(K, X(140), X(205), .1, .5, -.16, -.1)
h.awning(K, X(128), X(345), Y(695), Y(713), .55, .2)
h.counter(1.2, 3.2, "wood", K, -1.7)
h.goods(1.1, 3.8, (1.5, 1.95), ("sash", "wood", "stone"), 6)
h.cafe(.9, -.8)
h.lights(.5, 3.6, 2.2, -.8, 3)
h.save()
