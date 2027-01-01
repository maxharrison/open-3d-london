from block import *
B, K = "brick", "iron:black"
h = Block("97", BASE | {B: (0x746044, 0, .9), K: (0x17181a, .2, .6), "gold": (0xc8a050, .3, .4), "green": (0x486a3c, 0, .8),
                        "stucco": (0xdcd8cc, 0, .85), "wood": (0x7a5434, 0, .7), "lamp": (0xffb040, 0, .4)}, [(86, 368, 850, 225)])
H = h.H; head = h.Y(650)
h.body(B, head, floor="slate")
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = [h.wins([(163, 207), (267, 310)], 553, 636), h.wins([(163, 205), (266, 309)], 420, 496), h.wins([(161, 204), (265, 308)], 308, 352)]
shop = [s.box(X(127), .55, X(186), Y(693)), s.box(X(248), .55, X(303), Y(693))]
door = s.box(X(192), .1, X(238), Y(712))
side = s.box(X(320), .1, X(345), Y(712))
ws = [w for r in rows for w in r]
h.face(B, head, H, ws)
h.face(K, DEEP, head, shop + [door, side])
for i, r in enumerate(rows):
    for w in r:
        h.win(w, B, 3, 4 if i < 2 else 2, -.13, "sash")
        f.surround("sash", w, .11, 0, .04, False)
        if i == 0:
            h.hood("sash", w)
        elif i == 1:
            h.lintel("sash", w, .14, .08, .16)
h.band("stucco", 378, .14, .09)
f.box("stucco", 0, W, Y(290), Y(266), 0, .03, (4,))
f.row("stucco", .04, W - .04, .6, .24, Y(266), Y(244), 0, .11)
f.cornice("stucco", 0, W, Y(244), Y(225), .15, ends=False)
h.parapet(B, H, "stucco")
f.box("iron", .1, W - .1, H + .75, H + .8, -.52, -.48)
f.box(K, 0, W, Y(690), Y(656), 0, .13)
h.sign("GUNPOWDER", X(150), X(304), Y(682), Y(666), .132, "gold", .15)
for w in shop:
    h.shopwin(w, K, 3, K)
    x0, y0, x1, y1 = w.bounds
    f.box("gold", x0, x1, y1 - .45, y1 - .4, -.15, -.12)
    h.table((x0 + x1) / 2, -.9)
h.sign("LAMB", X(133), X(177), Y(735), Y(723), -.1, "lamp", .17)
h.sign("CHOPS", X(133), X(183), Y(751), Y(739), -.1, "lamp", .17)
h.door(door, K, "sash", .4, glazed=True, frame="sash", knob="gold")
f.relief("sash", side, -.1, -.1, "none"); f.reveal(K, side, -.1, 0)
for a in (180, 245):
    f.box("lamp", X(a) - .08, X(a) + .08, Y(722), Y(708), .02, .14)
h.pots(X(100), X(135), 0, 1, .08)
h.pots(X(280), X(318), 0, 1, .08)
for a in (118, 299):
    for k, y in enumerate((800, 778)):
        f.bump("green", X(a), Y(y), .24 - .05 * k, .02, .12, 5)
h.counter(X(140), X(290), "stone", K)
h.goods(X(140), X(300), (1.5, 1.9), ("sash", "gold", "green"), 6)
h.lights(X(130), X(300), 2.5, -.8, 3)
h.chimneys(B, H)
h.save()
