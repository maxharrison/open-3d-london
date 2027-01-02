from block import *

B, BR, P, IN = "brick", "brick:red", "stucco", "stucco:in"
h = Block("87", BASE | {B: (0x57463e, 0, .9), BR: (0x77483a, 0, .9), P: (0xe0b4bc, 0, .8), IN: (0xe8d8b8, 0, .8),
                        "wood": (0x8a6440, 0, .7), "lamp": (0xffe0a0, 0, .4), "sash:dark": (0x5a2c3c, 0, .6)},
          [(133, 438, 750, 72)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(72)
head = Y(545)
h.shell(B, head, H, inner=IN, floor="wood")


def seg(a, b, y0, y1):
    """A window with a low curved head."""
    x0, x1, lo, hi = X(a), X(b), Y(y1), Y(y0)
    n = 5
    top = [(x1 - (x1 - x0) * k / n, hi - .14 * (1 - (1 - 2 * k / n) ** 2 * -1 + 0) * 0 - .14 * (2 * k / n - 1) ** 2) for k in range(n + 1)]
    return s.Polygon([(x0, lo), (x1, lo), *top])


cols = ((181, 233), (274, 327), (369, 423))
wins = [seg(a, b, y0, y1) for y0, y1 in ((115, 195), (258, 358), (414, 522)) for a, b in cols]
h.face(B, head, H, wins)
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 4 if i > 2 else 3, -.1, None)
    f.relief(BR, w.buffer(.16, join_style="mitre").difference(w).intersection(s.box(0, y1 - .3 if i < 6 else y0, W, H)), .008, .008, "none")
    f.box("stone", x0 - .06, x1 + .06, y0 - .09, y0, -.05, .07, (0, 4))
h.parapet(B, H)
shop = s.box(X(188), Y(680), X(316), Y(592))
shopdoor = None
flat = s.box(X(350), .05, X(405), Y(605))
h.face(P, DEEP, head, [shop, flat], .03)
h.shopwin = None
h.win(shop, P, 3, 1, -.14, None, P, False, "clear")
f.box(P, shop.bounds[0], shop.bounds[2], Y(612) - .02, Y(612) + .02, -.14, -.1)
f.box("sash:dark", X(228), X(233), shop.bounds[1], shop.bounds[3], -.14, -.09)
h.door(flat, P, "sash:dark", .45, -.22, False, P)
for a, b in ((177, 188), (316, 328), (340, 350), (405, 428)):
    f.box(P, X(a), X(b), 0, Y(592), .02, .1, (0, 4))
f.box(P, X(188), X(316), Y(700), Y(684), .03, .07)
f.cornice(P, X(340), X(430), Y(603), Y(588), .12, ends=False)
f.box(P, X(176), X(330), Y(592), Y(562), 0, .1)
f.cornice(P, X(176), X(330), Y(562), Y(550), .15, ends=False)
h.sign("NO.79", X(200), X(306), Y(589), Y(566), .105, "sash:dark", .2)
for a in (195, 235, 275, 312):
    f.box("iron", X(a) - .015, X(a) + .015, Y(552), Y(546), .1, .15)
    f.box("lamp", X(a) - .07, X(a) + .07, Y(560), Y(554), .11, .15)
f.box("wood", X(200), X(310), .05, 1.0, -1.5, -1.1, (0,))
f.box("stone", X(198), X(312), 1.0, 1.07, -1.55, -1.05)
for a in range(3):
    f.box("sash:dark" if a % 2 else "sash", X(212) + a * .55, X(212) + a * .55 + .3, 1.07, 1.3, -1.45, -1.2, (0,))
h.goods(.9, 3.8, (1.6, 2.0), ("sash", P, "wood"), 6)
h.chimneys(B, H)
h.save()
