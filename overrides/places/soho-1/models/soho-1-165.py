from lib8_h8 import *

h = start("165", {"brick": (0x7d382b, 0, .9), "white": (0xe6e3da, 0, .8), "grey": (0x56646e, 0, .6), "dark": (0x2b2e33, 0, .6), "red": (0x862a36, 0, .7)}, (168, 540, 800, -5), 13.5)
cols = [(247, 305), (397, 458)]
top, mid = h.wins(cols, 70, 152), h.wins(cols, 242, 325)
low = h.wins([(250, 305), (403, 458)], 430, 515)
head = h.Y(568)
base(h, "brick", head, top + mid + low)
h.glaze(top, "brick", 1, 2)
h.glaze(mid + low, "brick", 3, 4)
for w in top + mid:
    h.lintel("brick:gauge" if False else "wood", w, .28, .02, .06)
for w in low:
    h.f.surround("white", w, .2, 0, .05, False)
    h.hood("white", w)
for a, b in ((232, 335), (388, 500)):
    h.f.box("stone", h.X(a), h.X(b), h.Y(560), h.Y(545), 0, .15)
    h.f.railing("red", h.X(a), h.X(b), h.Y(545), h.Y(512), .12)
ground(h, "grey", head, [(262, 358, .75, 2.75, 3), (370, 466, .75, 2.75, 3)], [(200, 247, 2.75, "grey", True), (480, 520, 2.75, "grey", False)])
board(h, "dark", h.Y(616), h.Y(570))
h.sign("IL CUCCIOLO", h.X(280), h.X(460), h.Y(608), h.Y(608) + .42, .09, "sash", .14)
h.awning("red", h.X(172), h.X(538), h.Y(616), h.Y(634), .7, .26)
h.sign("RISTORANTE ITALIANO", h.X(176), h.X(345), h.Y(634) - .23, h.Y(634) - .04, .71, "sash", .16)
h.f.box("sash", h.X(176), h.X(190), h.Y(750), h.Y(670), 0, .08, (4,))
finish(h)
