from lib_h9 import *

B, R, P, K = "brick", "brick:red", "stucco", "stucco:black"
h = Block("223", mats({B: (0x745541, 0, .9), R: (0x9c5440, 0, .9), P: (0xd9d8d2, 0, .8), K: (0x161718, 0, .6), "sash:pink": (0xc08878, 0, .6)}), [(120, 680, 895, 207)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(745)
h.body(B, head, inner=IN, floor="stone")
top = h.wins([(195, 242), (323, 376), (433, 488), (547, 604)], 271, 354)
mid = h.wins([(195, 242), (322, 375), (431, 488), (546, 604)], 431, 514)
low = h.wins([(197, 241), (321, 374), (430, 486), (545, 602)], 573, 668)
h.face(B, Y(680), H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 3, 2 if w in top else 3, -.1, "stone")
    x0, y0, x1, y1 = w.bounds
    f.relief(R, s.Polygon([(x0 - .03, y1), (x1 + .03, y1), (x1 + .13, y1 + .33), (x0 - .13, y1 + .33)]), 0, .025)
left = h.rect(170, 250, 752, 780)
ldoor = h.rect(196, 248, 785, 895)
lwin = h.rect(170, 192, 785, 850)
cdoor = h.rect(318, 380, 750, 884)
right = h.rect(428, 637, 750, 881)
h.face(P, DEEP, Y(680), [left, ldoor, lwin, cdoor, right])
f.cornice("stone", 0, W, Y(690), Y(668), .13, ends=False)
for a in (122, 270, 398, 662):
    f.box(P, X(a), X(a + 16), 0, Y(690), 0, .06)
    f.box("stone", X(a) - .03, X(a + 16) + .03, Y(720), Y(690), .06, .12)
    f.box(P, X(a + 5), X(a + 11), Y(790), Y(722), .06, .09)
h.win(left, P, 2, 1, -.18, None, "sash", False, "glass")
h.win(lwin, P, 1, 1, -.15, None, "sash", False, "clear")
h.door(ldoor, P, "sash", 0, -.2, True)
x0, y0, x1, y1 = cdoor.bounds
f.reveal(P, cdoor, -.22)
cm = (x0 + x1) / 2
for a, b in ((x0, cm), (cm, x1)):
    h.door(s.box(a, y0, b, y1), P, "sash", .55, -.22, True)
h.win(right, P, 8, 4, -.15, None, "sash", False, "clear")
board(h, None, 293, 392, 715, 739, "sash", d=.08)
board(h, None, 422, 647, 708, 743, K, d=.1)
h.sign("RENE", X(448), X(510), Y(737), Y(713), .1, "sash:pink")
h.sign("CLINIC", X(520), X(620), Y(734), Y(718), .1, "sash")
f.box("iron", X(653), X(682), Y(710), Y(705), 0, .14)
f.box(K, X(656), X(680), Y(748), Y(710), .06, .14)
h.counter(X(440), X(520), "stone", "wood")
h.goods(X(430), X(640), (1.5, 1.9), ("sash", "sash:pink", "wood"), 8)
h.goods(.5, X(260), (1.4,), ("sash", "wood"), 4)
h.lights(1.0, W - 1.0, 2.4, -1.0, 4)
h.cafe(X(600), -1.0)
h.chimneys(B, H)
h.save()
