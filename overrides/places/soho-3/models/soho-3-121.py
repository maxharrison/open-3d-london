from block import *

B, K, IN = "brick", "sash:black", "stucco:in"
h = Block("121", BASE | {B: (0x685a50, 0, .9), "brick:arch": (0x8a7862, 0, .9), IN: (0xe8d8b8, 0, .8), K: (0x17181a, 0, .5),
                         "gold": (0xc9a24e, .3, .4), "wood": (0x7a5434, 0, .7), "red": (0xd8601c, 0, .6)},
          [(122, 348, 750, 80)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(530)
h.body(B, head, inner=IN, floor="wood")
ups = [w for a, b in ((148, 220), (272, 362), (416, 514)) for w in h.wins([(153, 201), (249, 297)], a, b)]
shop = h.rect(168, 274, 575, 685)
lit = h.rect(283, 319, 573, 612)
door = s.box(X(285), .04, X(319), Y(620))
h.face(B, head, H, ups)
h.glaze(ups, B, 2, 3, d=-.14)
for w in ups:
    h.lintel("brick:arch", w, .2, .02, .04)
h.parapet(B, H)
h.face(K, DEEP, head, [shop, lit, door])
h.shopwin(shop, K, 4, K)
# folding grille
for k in range(1, 12):
    x = shop.bounds[0] + (shop.bounds[2] - shop.bounds[0]) * k / 12
    f.box("sash", x - .012, x + .012, shop.bounds[1], shop.bounds[3], -.06, -.04, (0, 1, 4))
for py in (600, 628, 656):
    f.box("sash", shop.bounds[0], shop.bounds[2], Y(py) - .012, Y(py) + .012, -.06, -.035, (4,))
f.reveal(K, lit, -.1, 0)
f.relief("gold", lit, -.1, -.1, "none")
h.door(door, K, K, .3, -.22, True, K, "gold")
f.box("stone", 0, W, head - .04, head + .1, 0, .12, (4,))
f.box(K, 0, W, Y(575) + .03, head - .05, 0, .06, (4,))
h.sign("KITCHEN PROVISIONS", X(143), X(296), Y(564), Y(550), .065, "gold", .17)
f.box("iron", X(338) - .06, X(338), Y(575), Y(568), 0, .14)
f.box("red", X(338) - .04, X(338), Y(605), Y(548), .02, .14)
h.goods(.8, W - .6, (1.2, 1.7), ("wood", "gold", "sash"), 6)
h.counter(1.2, W - 1.2, "stone", "wood", -1.5)
h.chimneys(B, H)
h.save()
