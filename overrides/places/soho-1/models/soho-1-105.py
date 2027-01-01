from block import *
P, D = "stucco", "stucco:dark"
h = Block("105", BASE | {P: (0xd9a9b6, 0, .88), "stucco:white": (0xdedcd6, 0, .85), D: (0x9c6670, 0, .8), "red": (0x8c2c38, 0, .6),
                         "sash:cloth": (0xbfb6a2, 0, .9), "brick": (0x70473a, 0, .9), "wood": (0x8a6a4a, 0, .7)}, [(133, 362, 750, 232)])
h.keep = ("sash:cloth",)
H = h.H; head = h.Y(555)
h.body(P, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = [h.wins([(194, 226), (280, 312)], 486, 550), h.wins([(190, 222), (276, 308)], 369, 434), h.wins([(187, 218), (274, 305)], 282, 322)]
shop = [s.box(X(156), Y(669), X(229), Y(604)), s.box(X(282), Y(667), X(359), Y(604))]
door = s.box(X(236), .1, X(274), Y(608))
ws = [w for r in rows for w in r]
h.face(P, head, H, ws)
h.face("stucco:white", DEEP, head, shop + [door])
for i, r in enumerate(rows):
    for w in r:
        h.win(w, P, 2, 2 if i == 2 else 4 // 2, -.13, None)
        x0, y0, x1, y1 = w.bounds
        f.box(D, x0 - .07, x1 + .07, y0 - .11, y0, -.05, .08, (0, 4))
h.band(D, 456, .06, .02)
h.band(D, 340, .06, .02)
h.parapet(P, H, D)
f.railing("iron", .05, W - .05, H + .07, H + 1.1, -.4, .6)
f.box("stucco:white", 0, W, Y(601), head, 0, .12)
f.box("iron", 0, W, head, head + .08, 0, .14)
h.sign("OUNI", X(228), X(280), Y(589), Y(571), .122, "red", .17)
for w in shop:
    h.shopwin(w, "stucco:white", 1, "stucco:white")
    x0, y0, x1, y1 = w.bounds
    f.box("stucco:white", x0, x1, y1 + .1, y1 + .14, 0, .04, (4,))
    f.relief("glass", s.box(x0, y1 + .14, x1, Y(603) + .15), .008, .008, "none")
    f.relief("sash:cloth", s.Polygon([(x0, y1), (x1, y1), (x1, y0 + .1), ((x0 + x1) / 2, y0 + .35), (x0, y0 + .05)]), -.3, -.3, "none")
    for a, b in ((x0 + .1, (x0 + x1) / 2 - .05), ((x0 + x1) / 2 + .05, x1 - .1)):
        p = s.box(a, .15, b, y0 - .2)
        f.relief("stucco:white", p.difference(p.buffer(-.05, join_style="mitre")), 0, .03)
h.door(door, "stucco:white", "stucco:white", .35, glazed=True, frame="sash")
h.cafe(X(190), -1.0)
h.chimneys("brick", H)
h.save()
