from block import *

C, G = "stucco", "stucco:green"
h = Block("47", BASE | {C: (0xa9adb0, 0, .85), G: (0x8fa89a, 0, .8), "in": (0xb89c78, 0, .8), "wood": (0x8a6a44, 0, .7),
                        "sash:dark": (0x4b4a4c, 0, .7), "lamp": (0xffd27a, 0, .4)}, [(170, 387, 550, 100)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(465)
h.body(C, head, floor="wood")
ups = [h.rect(214, 252, 176, 250), h.rect(299, 337, 173, 246), h.rect(247, 296, 293, 349)]
h.face(C, head, H, ups)
for w in ups:
    h.win(w, C, 1, 2, -.18, "sash:dark")
h.band(C, 253, .14, .09)
h.parapet(C, H, "sash:dark")
doors = s.box(X(243), .04, X(297), Y(472))
w1 = s.box(X(184), .5, X(238), Y(472))
w2 = s.box(X(303), .04, X(354), Y(472))
h.face(G, DEEP, head, [w1, doors, w2])
h.shopwin(w1, G, 2, "wood", 2)
h.door(w2, G, "wood", .45, -.22, True, "wood")
f.reveal(G, doors, -.5, 0)
for a in (X(243), X(297) - .08):
    f.box("wood", a, a + .08, .04, Y(472), -.25, -.17)
h.awning("sash:dark", X(155), X(376), Y(397), Y(455), .75, .2)
h.sign("KHAO BIRD", X(172), X(358), Y(454) + .18, Y(454) + .62, .77, "sash")
for k in range(10):
    f.box("lamp", X(160 + k * 22), X(160 + k * 22) + .09, Y(469), Y(469) + .09, .68, .77, (1, 4))
f.box("iron", W - .2, W - .14, Y(355), Y(300), 0, .12)
for c in (1.4, 3.8):
    h.table(c, -1.4)
h.lights(.5, W - .5, 2.4, -.8, 4)
h.save()
