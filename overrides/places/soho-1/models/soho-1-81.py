from mine_h4 import *

B, IN, K = "brick", "stucco:in", "sash:black"
h = Block("81", BASE | {B: (0x65382f, 0, .9), "brick:red": (0x74392d, 0, .9), IN: (0xe8d4b0, 0, .8), K: (0x191a1b, 0, .5),
                        "wood": (0x7a5434, 0, .7), "gold": (0xc8a860, .3, .4), "lamp": (0xffd080, 0, .4), "green": (0x2f6b45, 0, .7)},
          [(128, 458, 890, 195)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(697)
h.body(B, head, inner=IN, floor="wood")
xs = [(173, 214), (261, 306), (353, 397)]
top, mid = rects(h, xs, 287, 355), rects(h, xs, 422, 510)
low = [seg(h, 172, 214, 572, 680), h.rect(262, 305, 570, 680), seg(h, 354, 398, 568, 678)]
h.face(B, head, H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 3, 4, -.12, "brick:red")
    x0, _, x1, y1 = w.bounds
    f.box("brick:red", x0 - .06, x1 + .06, y1, y1 + .2, 0, .02, (4,))
f.cornice("brick:red", 0, W, Y(383), Y(358), .14, ends=False)
h.band("brick:red", 397, .08, .05)
h.band("brick:red", 250, .08, .05)
f.gable("brick:red", X(243), X(320), Y(542), .35, 0, .14)
f.box("brick:red", X(243), X(320), Y(550), Y(542), 0, .14, (4,))
for a in (247, 309):
    f.box("brick:red", X(a), X(a + 7), Y(570), Y(550), 0, .08, (4,))
h.parapet(B, H)
win = s.box(X(163), .35, X(322), Y(748))
door = s.box(X(353), .05, X(413), Y(752))
h.face(B, DEEP, head, [win, door])
h.face(K, 0, Y(710), [win], .02, X(140), X(335))
h.shopwin(win, K, 4, K)
f.box(K, win.bounds[0], win.bounds[2], Y(775), Y(770), -.16, -.12)
f.box(K, X(140), X(335), Y(745), Y(712), 0, .08, (4,))
h.sign("TINTICO", X(195), X(290), Y(739), Y(721), .085)
h.sign("57", X(312), X(328), Y(731), Y(719), .085) if False else None
h.door(door, B, K, .45, -.5, True, "sash")
for a, b in ((342, 353), (413, 428)):
    f.box("sash", X(a), X(b), 0, Y(750), 0, .06, (4,))
f.box("sash", X(342), X(428), Y(752), Y(742), 0, .07, (4,))
arch = s.Polygon([(X(345), Y(742)), (X(426), Y(742)), (X(426), Y(720)), (X(410), Y(700)), (X(385), Y(693)), (X(360), Y(700)), (X(345), Y(720))])
f.relief(K, arch, 0, .12)
h.sign("TRISHA'S", X(350), X(421), Y(728), Y(712), .125, "gold")
shop(h, (X(165), X(325)), ("wood", "gold", "sash", "green"))
h.counter(1.0, 2.6, "wood", K)
h.cafe(1.2, -.8)
h.cafe(2.6, -1.1)
f.box("iron", X(148), X(155), Y(680), Y(664), 0, .12)
f.box("sash", X(150), X(166), Y(680), Y(664), 0, .1)
f.beam("iron", (X(131), 0), (X(131), H - .2), .08, .08, .06)
h.save()
