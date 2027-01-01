from block import *
B, C = "brick", "stucco"
h = Block("93", BASE | {B: (0x70473a, 0, .9), C: (0xdedbd0, 0, .85), "wood": (0x5a3f2a, 0, .7), "red": (0x8f4e30, 0, .8),
                        "gold": (0x8a6a30, .3, .4), "lamp": (0xffc060, 0, .4)}, [(167, 480, 950, 285)])
H = h.H; head = h.Y(720)
h.body(B, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
x3 = [(204, 268), (285, 348), (366, 428)]
rows = [h.wins(x3, 636, 720), h.wins(x3, 492, 570), h.wins([(203, 266), (285, 346), (369, 428)], 362, 422)]
bays = [s.box(X(192), Y(y1), X(442), Y(y0)) for y0, y1 in ((618, 720), (475, 574), (353, 424))]
shop = s.box(X(254), 0, X(440), Y(772)); door = s.box(X(199), 0, X(240), Y(818))
h.face(B, head, H, bays)
h.face(C, DEEP, head, [shop, door])
for bay, row in zip(bays, rows):
    h.face(C, bay.bounds[1], bay.bounds[3], row, -.02)
    for w in row:
        h.win(w, C, 2, 2, -.16, None)
for a, b in ((184, 462), (187, 462)):
    pass
for y, t in ((606, .24), (463, .26), (573, .1), (430, .14)):
    f.box(C, X(186), X(464), Y(y) - t / 2, Y(y) + t / 2, 0, .12 if t > .2 else .08, (4,))
for y in (612, 470):
    f.row(C, X(188), X(462), .5, .18, Y(y) - .22, Y(y) - .1, 0, .07)
f.cornice(C, 0, W, Y(332), Y(300), .15, ends=False)
f.box(C, 0, W, Y(353), Y(332), 0, .03, (4,))
f.row(C, .05, W - .05, .48, .2, Y(353), Y(333), .03, .1)
h.parapet(B, H, C)
f.cornice(C, 0, W, Y(730), Y(716), .12, ends=False)
for a, b in ((169, 194), (450, 474)):
    f.box(C, X(a), X(b), 0, Y(772), 0, .06, (4,))
h.sign("PLATAPLAN", X(262), X(430), Y(757), Y(740), .012, "gold", .17)
h.door(door, C, "wood", .5, glazed=True, frame="iron")
f.box("iron", X(199), X(240), Y(818), Y(782), 0, .02)
h.sign("15", X(210), X(229), Y(808), Y(792), .025, "sash", .17)
h.shopwin(shop, C, 4, "wood")
x0, y0, x1, y1 = shop.bounds
f.box("wood", x0, x1, 0, .8, -.16, -.1)
h.awning("red", X(249), X(478) - .02, Y(772), Y(815), 1.1, .25)
h.counter(X(290), X(420), "stone", "wood")
h.lights(X(260), X(435), 2.5, -.8, 3)
h.chimneys(B, H)
h.save()
