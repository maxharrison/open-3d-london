from mine_h1 import *

B, C, P = "brick", "stucco", "stucco:pale"
h = Block("13", BASE | {B: (0x74544a, 0, .9), C: (0xbcaca0, 0, .85), P: (0xe4e3df, 0, .8), "stucco:in": (0xd8d0c0, 0, .8),
                        "green": (0x2f5230, 0, .8), "wood": (0x6a442c, 0, .7), "lamp": (0xffc870, 0, .4)}, [(138, 597, 930, 196)], 16.0)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(745)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
xs = ((318, 358), (395, 453), (493, 536))
left = [h.rect(171, 244, a, b) for a, b in ((298, 381), (453, 546), (601, 676))]
mid = [w for a, b in ((285, 372), (443, 532), (596, 676)) for w in h.wins(xs, a, b)]
split = X(262)
h.face(C, Y(705), H, left, s1=split)
h.face(B, Y(705), H, mid, s0=split)
for w in left + mid:
    h.win(w, B if w in mid else C, 3 if w in left else 2, 2, -.16, "stone")
# Pilasters and the panels between floors.
for a, b in ((258, 298), (553, 593)):
    box(h, C, a, b, 345, 705, 0, .1, (4,))
    box(h, C, a - 5, b + 5, 360, 378, .1, .15, (4,))
    box(h, C, a + 6, b - 6, 320, 345, 0, .12, (4,))
for a, b, y0, y1 in ((173, 240, 556, 592), (316, 358, 550, 592), (493, 535, 550, 592), (148, 245, 418, 438), (305, 548, 405, 428)):
    box(h, C, a, b, y0, y1, 0, .04, (4,))
for a, b in ((371, 389), (455, 473)):
    box(h, C, a, b, 565, 676, 0, .06, (4,))
box(h, C, 366, 477, 548, 567, 0, .14, (4,))
f.cornice(C, 0, W, Y(392), Y(376), .12, ends=False)
f.cornice(C, 0, split, Y(262), Y(232), .14, ends=False)
f.cornice(C, split, W, Y(240), Y(200), .14, ends=False)
box(h, C, 262, 597, 240, 275, 0, .04, (4,))
f.box("stone", 0, split, Y(228), Y(228) + .1, -.4, .06)
f.box("stone", split, W, H - .03, H + .07, -.4, .08)
door = seg(h, 176, 242, 768, 912, 30, 6)
win = h.rect(302, 550, 765, 908)
h.face(P, 0, Y(705), [door, win], .02)
h.door(door, P, "wood", .55, -.25, True, "wood")
box(h, "wood", 207, 211, 800, 910, -.25, -.19)
h.shopwin(win, P, 3, "sash")
box(h, "sash", 378, 470, 790, 796, -.16, -.12)
f.relief(P, seg(h, 170, 248, 758, 800, 30, 6).difference(door).difference(s.box(0, 0, W, Y(798))), .02, .07)
box(h, P, 252, 597, 705, 720, 0, .14)
green(h, 140, 250, Y(712), .06, .45)
green(h, 300, 545, Y(712), .07, .45)
h.lamp(285, 630)
for a in (150, 248):
    box(h, "iron", a, a + 14, 848, 880, .02, .04)
h.cafe(X(360), -.9)
h.cafe(X(500), -1.1)
h.lights(3.0, 8.0, 2.7, -1.0, 4)
h.chimneys(B, H)
h.save()
