from block import *
B, G = "brick", "sash:grey"
h = Block("96", BASE | {B: (0x6a4e3a, 0, .9), G: (0x585e68, 0, .6), "sash:navy": (0x1b2130, 0, .6), "iron:black": (0x16171b, .2, .6),
                        "green": (0x3c6038, 0, .8), "red": (0x9c3a34, 0, .6), "gold": (0xc0a468, .3, .4), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(110, 385, 600, 45)], 12.0)
H = h.H; head = h.Y(440)
h.body(B, head)
f, X, Y, W = h.f, h.X, h.Y, h.W
x2 = [(166, 215), (272, 323)]
rows = [h.wins(x2, 350, 428), h.wins(x2, 216, 292), h.wins(x2, 114, 184)]
doors = [s.box(X(125), .1, X(165), Y(478)), s.box(X(195), .1, X(228), Y(478))]
bar = s.box(X(246), .05, X(378), Y(470))
ws = [w for r in rows for w in r]
h.face(B, head, H, ws)
h.face(B, DEEP, head, doors + [bar])
for w in ws:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 4, -.14, "stone")
    f.surround("sash", w, .09, 0, .04, False)
    h.hood("sash", w)
h.parapet(B, H)
f.beam("iron:black", (X(368), Y(440)), (X(368), H), .09, .09, .07)
f.box("iron:black", X(356), X(378), Y(105), Y(50), 0, .14)
f.box(G, X(111), X(238), 0, Y(450), 0, .05, (4,)) if False else None
h.face(G, 0, Y(448), doors + [s.box(X(237), 0, W, 9)], .04)
for d in doors:
    h.door(d, G, "iron:black", .35, frame=G)
f.box("iron:black", X(238), X(384), Y(464), Y(440), 0, .14)
h.sign("MONTAGU PYKE", X(246), X(376), Y(461), Y(444), .142, "gold", .17)
for k in range(0, 9, 2):
    f.bump("green", X(247 + k * 16), Y(434), .2, .06, .08, 4)
    if k % 4:
        f.bump("red", X(255 + k * 16), Y(427), .07, .1, .05, 3)
x0, _, x1, y1 = bar.bounds
f.reveal("iron:black", bar, -.5, 0)
h.shopwin(s.box(x0, .05, x1, y1), "iron:black", 3, "sash:navy")
h.counter(x0 + .2, x1 - .2, "gold", "sash:navy")
h.goods(x0 + .2, x1 - .2, (1.5, 1.9), ("gold", "green", "sash"), 5)
h.lights(x0, x1, 2.2, -.8, 2)
h.save()
