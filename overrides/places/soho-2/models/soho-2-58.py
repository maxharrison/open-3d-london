from block import *
B, D, IN = "brick", "stucco:dark", "stucco:in"
H = 12.2
h = Block("58", BASE | {B: (0x66402f, 0, .9), "brick:dark": (0x4a2c22, 0, .9), D: (0x17181a, 0, .6), IN: (0x8a5a34, 0, .8), "gold": (0xc8a050, .3, .4),
                        "red": (0x8a4838, 0, .8), "wood": (0x5a3820, 0, .7), "lamp": (0xffc060, 0, .4)}, [(120, 378, 722, 240)], H)
head = 3.0
h.body(B, head, inner=IN, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
top = h.wins([(164, 196), (240, 271), (313, 345)], 292, 337)
mid = h.wins([(164, 196), (240, 272), (312, 345)], 388, 446)
low = h.wins([(161, 201), (234, 276), (307, 348)], 487, 558)
floor = Y(562)
h.face(B, floor, H, top + mid + low)
for w in top + mid + low:
    h.win(w, B, 2, 1, -.13, "stone")
    if w in low:
        f.surround("sash", w, .1, 0, .03, False)
    x0, y0, x1, y1 = w.bounds
    f.box("brick:dark", x0 - .1, x1 + .1, y1 + .1, y1 + .32, 0, .012, (4,))
for w in top + mid:
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y0 + (y1 - y0) * .5, y0 + (y1 - y0) * .55, .05, .08, (4,))
    for k in range(1, 4):
        a = x0 + k * (x1 - x0) / 4
        f.box("sash", a - .012, a + .012, y0, y0 + (y1 - y0) * .5, .055, .07, (0, 1, 4))
shop = [s.box(X(144), .7, X(206), 2.3), s.box(X(303), .7, X(372), 2.3)]
door = s.box(X(222), .05, X(290), 2.4)
h.face(D, DEEP, floor, shop + [door], .02)
for w in shop:
    h.shopwin(w, D, 3, D)
h.door(door, D, D, .35, -.5, True, D)
# Tiled hood, board and awning.
f.sweep("red", [(0, floor + .22), (.15, floor - .02), (.15, floor - .1), (0, floor - .1)], 0, W)
for a in np.arange(.15, W - .1, .3):
    f.beam("brick:dark", (a, floor + .22), (a, floor + .02), .03, .03, .09) if False else None
    f.box("brick:dark", a, a + .04, floor - .1, floor - .02, .14, .15, (4,))
f.box(D, 0, W, 2.82, floor - .12, 0, .1)
h.sign("THE TOUCAN", X(186), X(322), 2.98, 3.36, .1, "gold", .16)
h.awning(D, .05, W - .05, 2.8, 2.5, .8, .24)
None and h.sign("THE TOUCAN", X(225), X(300), 2.29, 2.47, .8, "sash", .16)
for a in (153, 358):
    h.lamp(a, 590)
for a in (140, 300):
    x0 = X(a)
    f.box(D, x0, x0 + 1.4, .1, .95, .06, .12)
    None and h.sign("THE TOUCAN", x0 + .1, x0 + 1.3, .5, .7, .12, "sash", .16)
h.counter(1.0, 5.2, "wood", "wood", -1.8)
h.goods(.8, 5.5, (1.4, 1.85), ("gold", "sash", "wood"), 5)
h.lights(1.0, 5.3, 2.4, -.9, 3)
h.parapet(B, H, "brick:dark")
f.cornice(B, 0, W, H - .2, H - .02, .08, ends=False)
h.save()
