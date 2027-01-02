from t37_h3 import *

B, D, Wh = "brick", "sash:dark", "stucco"
h = House("38", BASE | {B: (0x735a43, 0, .9), Wh: (0xe3e0d8, 0, .85), D: (0x17181a, .1, .5), "red": (0xb03a34, 0, .6),
                        "sash:blue": (0x2f5fa8, 0, .6), "gold": (0xd8b040, 0, .6), "green": (0x3f8a4a, 0, .6),
                        "wood": (0x8a6a45, 0, .7)}, (130, 488, 895, 150, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(150), Y(675)
h.shell(B, head, H, floor="wood")
upper(h, B, head, H, (214, 364), ((578, 672), (412, 498), (272, 332)))
w1 = s.box(X(150), .55, X(212), 2.7)
door = s.box(X(222), .05, X(263), 2.7)
w2 = s.box(X(276), .55, X(382), 2.7)
flat = s.box(X(403), .05, X(447), 2.6)
h.face(Wh, DEEP, head, [w1, door, w2, flat])
for w in (w1, w2):
    h.shopwin(w, Wh, 2, "sash")
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, 2.25, 2.3, -.16, -.12)
    f.box("sash", x0 + .08, x1 - .08, .15, .4, 0, .03)
h.door(door, Wh, "iron", .4, -.4, True)
h.door(flat, Wh, "sash", .65, -.22)
f.box(Wh, 0, W, Y(730), Y(692), 0, .1)
f.box(Wh, 0, W, Y(692), Y(682), 0, .2)
h.sign("CASS ART", X(190), X(390), Y(724), Y(699), .115, "iron", .17)
h.goods(.8, 5.0, (.8, 1.35, 1.9), ("red", "sash:blue", "gold", "green", "sash"), 5, -2.35, .22)
h.table((X(276) + X(382)) / 2, -.9)
f.box("iron", X(130), X(137), head, H - 1.1, 0, .1)
h.keep = ("red", "sash:blue", "gold")
h.save()
