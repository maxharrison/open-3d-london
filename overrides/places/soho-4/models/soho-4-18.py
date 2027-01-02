from twin_h1 import *

B, G, O = "brick", "stucco:dark", "stucco:orange"
h = Block("18", BASE | {B: (0x68443a, 0, .9), "stucco": (0xdedcd4, 0, .85), G: (0x3a403c, 0, .7), O: (0xeaa818, 0, .6),
                        "stucco:in": (0xe07830, 0, .8), "green": (0x2f5230, 0, .8), "wood": (0x7a4a2a, 0, .7), "lamp": (0xff5030, 0, .4)},
          [(92, 364, 680, 28)], 11.9)
h.keep = (O, "lamp")
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(520)
h.split = Y(485)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
parts = house(h, B, G, h.split, (118, 339, 231, 322, 378, 446), (192, 272), (125, 332, 74, 170), 352)
draw(h, B, *parts)
f.box("stone", 0, W, H - .04, H + .07, -.4, .06)
door = h.rect(100, 146, 524, 668)
win = h.rect(155, 270, 542, 636)
door2 = h.rect(276, 336, 558, 668)
light = h.rect(276, 336, 540, 553)
h.face(G, 0, h.split, [door, h.rect(150, 362, 515, 668)], .02)
h.face(O, 0, Y(515), [win, door2, light], .04, X(150), X(362))
h.door(door, G, "iron", .45, -.5, False, "iron")
h.shopwin(win, O, 1, O)
h.door(door2, O, "iron", 0, -.2, True, "iron")
h.shopwin(light, O, 3, "iron")
box(h, O, 146, 364, 515, 540, .04, .12)
h.sign("MOSCOT", X(213), X(296), Y(537), Y(519), .125, "iron", .2)
green(h, 95, 362, Y(492), .07, .55)
f.cornice(G, 0, W, Y(512), Y(498), .12, ends=False)
for cx in (198, 240):
    ring = s.box(X(cx - 15), Y(580), X(cx + 15), Y(556)).buffer(.03)
    f.relief("lamp", ring.difference(ring.buffer(-.04)), -.22, -.2, "none")
box(h, "lamp", 213, 225, 561, 564, -.22, -.2)
h.counter(1.2, 3.0, "wood", O, -1.5)
h.goods(1.2, 4.4, (1.3, 1.8, 2.3), ("sash", "wood", "lamp"), 6)
h.lights(1.4, 4.3, 2.7, -.9, 3)
h.chimneys(B, H)
h.save()
