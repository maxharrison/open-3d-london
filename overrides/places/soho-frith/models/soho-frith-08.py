from common_low1 import *

B = "brick"
h = House("08", BASE | {B: (0xa47e4c, 0, .9), "brick:red": (0x4a2226, 0, .8), "stucco": (0x1f4fa8, 0, .6),
                        "stucco:in": (0xe4dccb, 0, .8), "wood": (0x6b4a30, 0, .7), "leaf": (0x4f7036, 0, .9)}, (238, 434, 757, 265, None))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.j["fronts"][0]["height"]
RED, IN = "brick:red", "stucco:in"
head = Y(575)
h.shell(B, head, H, inner=IN, floor="wood")
wins = []
for row, y0, y1 in (((261, 293), (320, 352), (381, 412)), 309, 350), (((261, 293), (321, 354), (384, 416)), 391, 449), (((261, 292), (320, 355), (383, 419)), 491, 558):
    for a, b in row:
        w = h.rect(a, b, y0, y1)
        wins.append(w)
        h.win(w, B, 2, 2 if y0 < 480 else 2, sill="stone")
        x0, h0, x1, h1 = w.bounds
        f.box(RED, x0 - .06, x1 + .06, h1, h1 + .14, 0, .02)
h.face(B, head, H, wins)
h.parapet(B, H)
# Planter, board and lamps.
f.box("iron", X(255), X(425), head + .02, head + .18, 0, .06)
for k in range(6):
    f.bump("leaf", X(260) + k * (X(420) - X(260)) / 5, head + .24 - .07 * (k % 3), .24 + .03 * (k % 2), .09, .1)
bh = Y(607)
f.box(RED, 0, W, bh, head, -.25, .05)
h.sign("40", .2, .75, bh + .22, head - .16, .052, "stone")
h.sign("DEAN STREET", 1.4, W - 1.2, bh + .16, bh + .38, .052, "stone")
for x in (.5, W / 2, W - .5):
    f.beam("iron", (x, head + .05), (x, head - .08), .04, .04, .24)
    f.box("sash", x - .07, x + .07, head - .2, head - .06, .17, .26)
# The shop: flats door on the left, glazed front and the shop door.
flat = s.box(.18, .08, 1.05, 2.75)
shop = s.box(1.25, .55, 3.35, 2.75)
door = s.box(3.5, .06, 4.45, 2.75)
tail = s.box(4.55, .55, W - .14, 2.75)
h.face(RED, DEEP, bh, [flat, shop, door, tail])
h.door(flat, RED, RED, .45)
h.door(door, RED, RED, .5, glazed=True)
h.win(shop, RED, 3, 1, -.15, None, RED, False, "clear")
h.win(tail, RED, 1, 1, -.15, None, RED, False, "clear")
h.awning("stucco", .02, W - .02, Y(606), Y(629), 1.1)
h.sign("40", .2, .7, Y(629) - .15, Y(629) - .03, 1.102, "sash")
# Inside: a bar with bottles and tables.
h.goods(1.4, 4.8, (1.5, 2.1), ("leaf", "sash", "wood", "brick:red"), 5)
f.box("wood", 2.0, 4.3, .04, 1.05, -2.1, -1.7, (0,))
f.box("stone", 1.95, 4.35, 1.05, 1.1, -2.15, -1.65)
for c, d in ((1.7, -.8), (2.75, -1.0)):
    h.table(c, d)
for x in (1.8, 2.8, 3.9):
    f.bump("sash", x, 2.5, .12, -1.2, .12)
h.chimneys(B, H)
h.save()
