from mine_h1 import *

B, P, G, K = "brick", "stucco", "stucco:grey", "stucco:dark"
def leaves(h, x0, x1, y, d, high):
    box(h, "green", x0, x1, 695, 732, d - .05, d + .07, (0, 4))


h = Block("15", BASE | {B: (0x6e3c30, 0, .9), P: (0xdbd6ca, 0, .85), G: (0x80807c, 0, .8), K: (0x34373a, 0, .6),
                        "stucco:in": (0xd8c8a8, 0, .8), "green": (0x2f5230, 0, .8), "lamp": (0xffb458, 0, .4), "wood": (0x6a442c, 0, .7)}, [(153, 785, 950, 75)], 16.3)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(762)
h.body(B, head, inner="stucco:in", cap=0)
left = [(h.rect(200, 343, a, b), 3) for a, b in ((308, 384), (455, 548), (610, 698))]
right = [(h.rect(596, 727, a, b), 3) for a, b in ((286, 362), (437, 535), (602, 690))]
mid = [(h.rect(428, 501, a, b), 2) for a, b in ((352, 418), (505, 572), (653, 700))]
roof = [(h.rect(a, b, y0, y1), c) for a, b, y0, y1, c in ((203, 345, 150, 212, 3), (600, 730, 126, 178, 4), (430, 502, 192, 244, 2))]
ups = left + right + mid
h.face(B, Y(725), Y(235), [w for w, _ in ups + roof[2:]])
split = [(160, 398), (550, 790)]
h.face(P, Y(235), H, [w for w, _ in roof[:2]], s1=X(405))
h.face(P, Y(235), H, [w for w, _ in roof[:2]], s0=X(530))
h.face(B, Y(235), Y(135), [roof[2][0]], s0=X(405), s1=X(530))
h.face(P, Y(135), H, [], s0=X(405), s1=X(530))
box(h, B, 428, 505, 132, 190, 0, .05, (4,))
for w, c in ups + roof:
    wall = P if (w, c) in roof[:2] else B
    h.win(w, wall, c, 1 if w.bounds[3] - w.bounds[1] < 1.2 else 2, -.16, None)
    f.box("stone" if wall == P else B, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .14, w.bounds[1], 0, .07, (4,))
for a in (237, 297):
    for y0, y1 in ((308, 384), (455, 548), (610, 698)):
        box(h, B, a, a + 12, y0, y1, -.16, -.05, (0, 1, 4))
for a, b in split:
    f.cornice(P, X(a), min(X(b), W), Y(268), Y(228), .15)
    for k in range(2):
        box(h, P, a + 40 + 100 * k, a + 60 + 100 * k, 268, 285, 0, .1, (4,))
    f.cornice(P, X(a), min(X(b), W), Y(428), Y(392), .12)
for a, b in ((188, 345), (592, 730)):
    box(h, B, a, b, 555, 592, 0, .05, (4,))
for a, b in ((345, 385), (552, 592), (733, 780)):
    box(h, P, a, b, 425, 445, 0, .09, (4,))
    box(h, B, a, b, 445, 725, 0, .08, (4,))
f.box("stone", 0, W, H - .05, H + .07, -.4, .06)
w1 = h.rect(187, 350, 765, 885)
w2 = h.rect(574, 742, 762, 890)
door = h.rect(413, 497, 800, 945)
h.face(G, 0, Y(725), [w1, w2, door], .02)
box(h, K, 380, 525, 730, 945, .02, .05, (4,)) if False else None
h.face(K, 0, Y(730), [door], .06, X(380), X(525))
f.reveal(K, door, -.4, .06)
f.relief("lamp", door, -.4, -.4, "none")
for a in range(432, 497, 28):
    box(h, "iron", a, a + 3, 802, 945, -.1, -.08, (0, 1, 4))
for py in (850,):
    box(h, "iron", 413, 497, py, py + 3, -.08, -.07, (0, 2, 4))
h.shopwin(w1, G, 2, "iron")
h.shopwin(w2, G, 3, "iron")
h.sign("SILVER HOUSE", X(395), X(505), Y(773), Y(759), .085, "sash", .15)
box(h, K, 190, 345, 736, 758, .02, .06)
h.sign("FARM RIO", X(220), X(310), Y(756), Y(739), .07, "lamp", .18)
box(h, K, 572, 762, 734, 754, .02, .06)
for a, b in ((187, 350), (574, 742)):
    box(h, K, a, b, 885, 945, .02, .05, (4,))
leaves(h, 158, 345, Y(730), .07, .5)
leaves(h, 378, 550, Y(730), .07, .5)
leaves(h, 590, 745, Y(730), .07, .5)
h.lamp(381, 662)
h.save()
