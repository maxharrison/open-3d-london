from util_h1 import *

B, G, N = "brick", "stucco", "stucco:navy"
h = Block("03", BASE | {B: (0x554a44, 0, .9), G: (0x877766, 0, .9), N: (0x1d2430, 0, .6), "in": (0x8a6a4c, 0, .8), "wood": (0x6e4a30, 0, .7),
                        "stone:lintel": (0x8d8272, 0, .8), "lamp": (0xffc060, 0, .4)}, [(130, 430, 928, 165)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(752)
h.body(B, head, floor="wood")
L = "stone:lintel"
low = h.rect(165, 382, 662, 750)
w2 = [h.rect(171, 234, 517, 578), h.rect(265, 370, 517, 578)]
w3 = [h.rect(173, 236, 368, 432), h.rect(271, 376, 366, 430)]
top = h.rect(229, 327, 218, 273)
h.face(B, head, Y(295), w2 + w3 + [low])
h.face(G, Y(295), H, [top])
for i, w in enumerate(w2 + w3):
    h.win(w, B, 2 + i % 2, 2, -.12, L)
    h.lintel(L, w, .18, .02, .03)
h.win(low, B, 3, 2, -.12, None)
h.lintel("iron", low, .22, .08, .05)
h.win(top, G, 3, 2, -.12, L)
gable = s.Polygon([(0, H), (W, H), (X(385), Y(163)), (X(290), Y(60)), (X(190), Y(163))])
f.relief(G, gable, -.35, 0, "all")
for p, q in (((185, 176), (290, 60)), ((290, 60), (388, 160))):
    line(f, "iron", (X(p[0]), Y(p[1])), (X(q[0]), Y(q[1])), .1, .04)
f.box("stone", X(372), X(384), Y(712), Y(690), 0, .09)
# Ground floor in navy.
door = s.box(X(155), .05, X(200), Y(830))
win = s.box(X(218), Y(905), X(323), Y(810))
right = s.box(X(346), .05, X(400), Y(812))
h.face(N, DEEP, head, [door, win, right])
f.box(N, 0, W, Y(806), Y(755), 0, .09)
h.door(door, N, N, 0, -.18, True, N)
h.door(right, N, N, 0, -.15, False, N)
h.shopwin(win, N, 1, "iron")
f.box("sash", X(222), X(322), Y(893), Y(886), -.14, -.1)
h.counter(X(220), X(330), "stone", "wood", -1.5)
h.goods(X(200), X(350), (1.5, 1.95), ("sash", "wood", "stone:lintel"), 6)
h.lights(X(220), X(320), head - .3, -.9, 3)
f.box("stone:lintel", X(405), X(430), Y(808), Y(765), .09, .14)
f.box("iron", X(392), X(404), Y(712), Y(688), 0, .1)
for a, b in ((165, 382),):
    for k in range(18):
        f.box("stone:lintel", X(a) + k * (X(b) - X(a)) / 18, X(a) + (k + .6) * (X(b) - X(a)) / 18, Y(762), Y(752), 0, .03, (4,))
h.save()
