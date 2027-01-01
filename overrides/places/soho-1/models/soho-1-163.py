from lib8_h8 import *

h = start("163", {"brick": (0x8c4d34, 0, .9), "brick:arch": (0x642c20, 0, .9), "white": (0xe6e2d8, 0, .8), "dark": (0x17181a, 0, .6), "green": (0x2f4a2c, 0, .9)}, (152, 523, 850, -40), 14.7)
W = h.W
cols = [(210, 263), (305, 359), (402, 458)]
rows = [h.wins(cols, 12, 82), h.wins(cols, 165, 242), h.wins(cols, 318, 408), h.wins(cols, 492, 592)]
wins = [w for r in rows for w in r]
head = h.Y(594)
base(h, "brick", head, wins)
h.glaze(wins, "brick", 1, 2)
for a, b in cols:
    c, r = (h.X(a) + h.X(b)) / 2, (h.X(b) - h.X(a)) / 2 + .18
    for y in (300, 475):
        y0 = h.Y(y)
        ring = s.Point(c, y0).buffer(r, quad_segs=2).difference(s.Point(c, y0).buffer(r - .17, quad_segs=2)).intersection(s.box(0, y0, W, 99))
        h.f.relief("brick:arch", ring, 0, .07)
        h.f.box("white", c - .07, c + .07, y0 + r - .1, y0 + r + .25, 0, .09, (4,))
        h.f.relief("white", s.box(c - .1, y0 + r * .3, c + .1, y0 + r * .55), .02, .02, "none")
for y in (312, 488):
    yy = h.Y(y)
    h.f.relief("white", s.box(0, yy - .07, W, yy + .07).difference(s.union_all(wins)), .02, .02, "none")
h.band("white", 152, .14, .07)
h.f.cornice("brick", 0, W, h.Y(125), h.Y(92), .22, ends=False)
ground(h, "dark", head, [(248, 440, .85, 2.7, 3)], [(172, 238, 2.75, "dark", False), (455, 512, 2.6, "iron", True)], inside=False)
h.cafe(h.X(345), -1.1)
board(h, "dark", h.Y(652), head)
h.sign("BURGER&BEYOND", h.X(260), h.X(405), h.Y(638), h.Y(638) + .34, .09, "sash", .17)
h.sign("10", h.X(490), h.X(505), h.Y(635), h.Y(635) + .22, .09)
h.awning("dark", h.X(166), h.X(488), h.Y(658), h.Y(682), .7, .3)
finish(h)
