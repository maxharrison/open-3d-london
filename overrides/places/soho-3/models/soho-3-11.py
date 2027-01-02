from common import *

B, O, U, E = "brick", "brick:red", "sash:blue", "stucco:in"
h = House("11", BASE | {B: (0x77644a, 0, .9), O: (0x8c4a36, 0, .9), U: (0x1c52a8, 0, .6), E: (0xe4bc78, 0, .8),
                        "sash:grey": (0x8a908c, 0, .6), "stucco:awn": (0xe8d89c, 0, .8), "red": (0x7a2430, 0, .6),
                        "wood": (0x7a5434, 0, .7)}, (150, 490, 950, 92, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(92), Y(748)
h.shell(B, head, H, inner=E, floor="wood")
cols = [(228, 290), (355, 414)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((638, 738), (478, 570)) for a, b in cols]
def seg(a, b, y0, y1):
    return s.Polygon([(X(a), Y(y1)), (X(b), Y(y1)), (X(b), Y(y0 + 10)), (X((a + b) / 2 + 14), Y(y0)), (X((a + b) / 2 - 14), Y(y0)), (X(a), Y(y0 + 10))])
arched = [seg(a, b, y0, y1) for y0, y1 in ((312, 412), (148, 247)) for a, b in cols]
h.face(B, head, H, wins + arched)
for w in wins:
    h.win(w, B, 3, 4, -.12, "stone")
    x0, y0, x1, y1 = w.bounds
    f.surround("sash", w, .06, 0, .02, False)
    f.box(O, x0 - .1, x1 + .1, y1 + .06, y1 + .32, 0, .025, (4,))
for w in arched:
    h.win(w, B, 3, 2, -.14, "stone")
    f.relief("sash", w.buffer(.09, join_style="mitre").difference(w).intersection(s.box(0, w.bounds[1], W, 99)), 0, .03)
door, shop, way = h.rect(180, 228, 806, 945), h.rect(242, 384, 806, 902), h.rect(390, 456, 815, 945)
h.face("sash:grey", DEEP, head, [door, shop, way])
h.door(door, "sash:grey", "sash:grey", .2)
h.win(shop, "sash:grey", 5, 2, -.14, None, U, False, "clear")
h.door(way, "sash:grey", "wood", .25, -.3, True, "sash:grey")
for a, b in ((150, 178), (462, 490)):
    f.box(U, X(a), X(b), 0, Y(725), 0, .11)
    f.bump(U, X((a + b) / 2), Y(725), .24, 0, .12, 6)
h.awning("stucco:awn", X(160), X(492), Y(748), Y(782), .75, .3)
h.sign("GELUPO", X(300), X(378), Y(797), Y(785), .752, "red", .17)
h.goods(1.2, W - 1.0, (1.5, 2.1), ("wood", "sash", "red"), 5)
f.box("sash", 1.2, 3.8, .04, 1.05, -1.7, -1.2, (0,))
f.box("stone", 1.15, 3.85, 1.05, 1.11, -1.75, -1.15)
f.box("iron", X(160), X(160) + .08, Y(740), H, 0, .09)
f.box("sash:grey", 0, W, H + .07, H + .75, -.5, -.45)
h.parapet(B, H)
for a, b in (("iron", "sash:grey"),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
for a, b in (("wood", O),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
