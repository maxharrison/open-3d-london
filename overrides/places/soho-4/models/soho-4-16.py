from twin_h1 import *

B, G = "brick", "stucco:dark"
h = Block("16", BASE | {B: (0x58403a, 0, .9), "stucco": (0xdedcd4, 0, .85), G: (0x343b37, 0, .7), "stucco:in": (0xd8d0c0, 0, .8),
                        "green": (0x2f5230, 0, .8), "wood": (0x6a442c, 0, .7), "red": (0xa03428, 0, .7), "lamp": (0xffd890, 0, .4)},
          [(119, 371, 680, 72)], 11.6)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(522)
h.split = Y(488)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
parts = house(h, B, G, h.split, (150, 318, 256, 348, 397, 458), (201, 260), (175, 282, 130, 213), 378)
draw(h, B, *parts)
f.box("stone", 0, W, H - .04, H + .07, -.4, .06)
dots(h, [(138, 265), (345, 240), (138, 385), (345, 385)], r=4)
door = h.rect(141, 178, 527, 665)
win = h.rect(193, 322, 540, 655)
h.face(G, 0, h.split, [door, win], .02)
h.door(door, G, "iron", .3, -.55, True, "iron")
h.shopwin(win, G, 3, "iron")
box(h, "sash", 197, 210, 572, 590, -.15, -.13)
f.cornice(G, 0, W, Y(522), Y(505), .13, ends=False)
green(h, 130, 338, Y(492), .07, .55)
for a, c in ((235, "sash"), (260, "red"), (285, "sash")):
    box(h, c, a, a + 18, 575, 650, -.8, -.7)
    box(h, "wood", a + 3, a + 15, 558, 574, -.79, -.72)
h.goods(1.4, 4.2, (1.4,), ("sash", "wood", "red"), 5)
h.lights(1.2, 4.2, 2.6, -.9, 3)
h.chimneys(B, H)
h.save()
