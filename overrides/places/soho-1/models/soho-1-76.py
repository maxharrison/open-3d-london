from block import *
B, K, IN = "brick", "stucco:black", "stucco:in"
h = Block("76", BASE | {B: (0x4c5a62, 0, .85), K: (0x202426, 0, .6), IN: (0x8c5c3c, 0, .8), "wood": (0x5a3a26, 0, .7),
                        "gold": (0xe8b860, .2, .4), "lamp": (0xffc030, 0, .4)}, [(206, 378, 700, 170)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(568)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(236, 266), (305, 337)], 253, 306), h.wins([(235, 267), (304, 336)], 352, 415), h.wins([(235, 266), (304, 336)], 444, 512)]
flat = [w for r in rows for w in r]
h.face(B, head, H, flat)
for w in flat:
    h.win(w, B, 3, 4, -.14, "iron", "iron")
    h.lintel("iron", w, .12, .025, .04)
h.parapet(B, H, "iron")
for py in (322, 430):
    for px in (219, 286, 355):
        f.lathe("iron", X(px), .02, [(.14, Y(py) - .03), (.14, Y(py) + .06)], 6)
for px in (272, 290):
    f.beam("lamp", (X(px), Y(466)), (X(px - 5), Y(445)), .12, .08, .09)
w1 = s.box(X(216), .7, X(256), Y(567))
door = s.box(X(266), .05, X(306), Y(576))
w2 = s.box(X(323), .7, X(364), Y(567))
h.face(K, DEEP, head, [w1, door, w2], .02)
h.shopwin(w1, K, 3, K)
h.shopwin(w2, K, 3, K)
h.door(door, K, K, .3, -.3, True, K)
f.box(K, 0, W, head, Y(522), 0, .1)
h.sign("NOBLE ROT", X(236), X(350), Y(556), Y(537), .1, "gold", .17)
f.cornice(K, 0, W, Y(524), Y(515), .14, ends=False)
for px in (237, 285, 334):
    h.lamp(px, 523, "sash")
for px in (210, 374):
    f.box("lamp", X(px) - .09, X(px) + .09, Y(565), Y(549), .08, .14)
for px in (235, 345):
    h.cafe(X(px), -.9)
    for k in range(4):
        f.box("gold", X(px) - .42 + k * .24, X(px) - .3 + k * .24, 1.9, 2.05, -.35, -.25, (0, 3, 5))
h.goods(.5, W - .5, (1.5, 2.0), ("sash", "gold", "wood"), 7)
h.chimneys(B, H)
h.save()
