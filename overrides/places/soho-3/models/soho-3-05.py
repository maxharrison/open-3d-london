from common import *

B, R, E = "brick", "brick:red", "stucco:in"
h = House("05", BASE | {B: (0x79624a, 0, .9), R: (0x86432e, 0, .85), E: (0xd8a868, 0, .8), "wood": (0x6a4028, 0, .7),
                        "stone:letter": (0xd8b890, .2, .5), "lamp": (0xffc870, 0, .4)}, (210, 680, 970, -150, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(-150), Y(722)
h.shell(B, head, H, inner=E, floor="wood")
rows = [(482, 603), (250, 360), (35, 140), (-95, -5)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((287, 374), (515, 604))]
h.face(B, Y(640), H, wins)
for w in wins:
    h.win(w, B, 2, 1, -.14, "iron")
    f.box("iron", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[3], w.bounds[3] + .18, 0, .02)
door, shop = h.rect(262, 330, 752, 968), h.rect(348, 590, 747, 935)
h.face(R, DEEP, Y(640), [door, shop], .03)
h.door(door, R, "iron", .5, -.4, True, "iron")
h.win(shop, R, 4, 3, -.16, None, "iron", False, "clear")
f.cornice(R, 0, W, Y(667), Y(643), .14, ends=False)
f.row(R, 0, W, .22, .11, Y(675), Y(667), .03, .08)
f.box(R, 0, W, Y(712), Y(675), -.2, .07)
h.sign("BOCCA DI LUPO", X(300), X(552), Y(700), Y(678), .07, "stone:letter", .17)
f.cornice(R, X(240), X(600), Y(735), Y(712), .13)
for a, b in ((210, 258), (330, 346), (595, 665)):
    f.box(R, X(a), X(b), 0, Y(740), .03, .08, (0, 4))
f.box("stone", X(346), X(592), Y(945), Y(935), -.05, .09)
for c in (2.0, 3.6):
    h.table(c, -1.0)
h.goods(1.8, W - .4, (1.5, 2.1), ("wood", R, "sash"), 7)
for c in (1.6, 3.0, 4.4):
    f.box("lamp", c - .15, c + .15, 2.65, 2.72, -1.2, -.9)
h.parapet(B, H)
h.chimneys(B, H)
h.save()
