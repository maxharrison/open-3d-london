from block import *
import letters

B, G = "brick", "stucco:green"
h = Block("31", BASE | {B: (0x5c4536, 0, .9), G: (0x2c3c37, 0, .6), "stucco": (0x5e6a67, 0, .8), "stone": (0x9c9a91, 0, .8),
                        "wood": (0x7a5434, 0, .7), "in": (0xb59a78, 0, .8), "lamp": (0xffd890, 0, .4), "sash:grey": (0xb9bfb9, 0, .6)},
          [(146, 428, 682, 86)], 11.5)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(497)
h.body(B, head, inner="in", floor="wood")
wins = [w for a, b in (((192, 238), (298, 347)),) for w in h.wins((a, b), 399, 492)]
wins += h.wins([(192, 239), (300, 348)], 254, 340) + h.wins([(193, 239), (302, 350)], 133, 209)
h.face(B, head, H, wins)
h.glaze(wins, B, 1, 2)
for w in wins:
    f.surround("sash", w, .06, -.02, .015, False)
    x0, _, x1, y1 = w.bounds
    h.f.box("brick", x0 - .1, x1 + .1, y1 + .07, y1 + .27, 0, .02)
    f.box("sash", (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, w.bounds[1], w.bounds[3], -.14, -.11)
f.box("stone", 0, W, H, H + .08, -.35, .05)
f.box("stone", X(415), X(425), Y(500), Y(115), .02, .1)
f.box("stone", X(413), X(430), Y(125), Y(112), .02, .13)
f.box("iron", X(241), X(254), Y(338), Y(314), 0, .1)
# The green shop and the plain grey door beside it.
sw = s.box(X(164), Y(630), X(274), Y(563))
top = s.box(X(164), Y(558), X(274), Y(538))
dr = s.box(X(288), .04, X(325), Y(560))
dl = s.box(X(288), Y(555), X(325), Y(536))
fd = s.box(X(353), .04, X(401), Y(566))
h.face(G, DEEP, head, [sw, top, dr, dl], s0=0, s1=X(343))
h.face("stucco", DEEP, head, [fd], s0=X(343), s1=W)
h.shopwin(sw, G, 2, G)
h.shopwin(top, G, 3, G)
h.door(dr, G, G, frame=G)
h.win(dl, G, 1, 1, -.18, None, G, False)
h.door(fd, "stucco", "sash:grey", glazed=True, frame="sash:grey")
f.box(G, 0, X(343), Y(531), Y(506), 0, .08)
f.relief("sash:grey", letters.text("TROUBADOUR", X(158), X(334), Y(519) - .13, Y(519) + .13, .13), .1, .1, "none")
f.cornice(G, 0, X(343), Y(506), Y(496), .14, ends=False)
for a, b in ((149, 162), (276, 286), (327, 341)):
    f.box(G, X(a), X(b), 0, Y(531), 0, .07)
    f.box(G, X(a), X(b), Y(531), Y(506), .08, .12) if a != 276 else None
for a, b in ((.1, .16), (.28, .5)):
    p = s.box(X(170), a, X(268), b)
    f.relief(G, p.difference(p.buffer(-.03, join_style="mitre")), 0, .03)
f.box(G, X(162), X(276), Y(634), Y(630), 0, .1)
for c in (X(185), X(225), X(260)):
    f.box("wood", c - .15, c + .15, Y(630), Y(630) + .3, -.6, -.35)
h.cafe(1.2, -1.2)
h.goods(.4, 2.6, (1.3, 1.8), ("sash:grey", "wood", "stone"), 7)
h.counter(1.8, 3.0, "stone", "wood")
h.lights(.4, 3.0, head - .4, -1.2, 3)
h.chimneys(B, H)
h.save()
