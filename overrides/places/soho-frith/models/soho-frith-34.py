import shapely as s
from common_high1 import DEEP, House

h = House("34", {"stucco": (0x574c47, 0, .8), "stucco:trim": (0x665a53, 0, .7), "stucco:black": (0x181818, 0, .5), "sash": (0x26272b, 0, .55),
    "slate": (0x55585c, .1, .7), "stone": (0x8a817a, 0, .8), "stone:green": (0x3f5230, 0, .5), "glass": (0x6f8ea8, .4, .08), "clear": (0xbfd0d4, .1, .05),
    "room": (0x8a4a44, 0, .9), "brass": (0xd0a856, .6, .35), "sash:white": (0xe6e2d6, 0, .6)}, 122, 465, 943, 145)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
BLACK, TRIM, WHITE = "stucco:black", "stucco:trim", "sash:white"
HEAD = Y(712)
h.body("stucco", "slate", HEAD)
cols = ((184, 248), (262, 326), (341, 407))
rows = ((222, 313), (398, 489), (573, 690))
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
h.wall("stucco", HEAD, T - .35, wins)
for w in wins:
    h.sash(w, 1, 2, -.17)
    x0, h0, x1, h1 = w.bounds
    box("sash", x0, x1, h0 + (h1 - h0) * .25, h0 + (h1 - h0) * .25 + .05, -.17, -.12)
for a, b in cols:  # Iron guards at the lowest windows.
    f.railing("sash", X(a), X(b), Y(690), Y(645), -.05, .25)
for y0, y1 in ((313, 325), (489, 500), (690, 701)):
    box(TRIM, X(162), X(428), Y(y1), Y(y0), 0, .1)
    box(TRIM, X(164), X(426), Y(y1 + 5), Y(y1), 0, .05)
for y in (208, 378, 553):
    box(TRIM, X(162), X(428), Y(y), Y(y - 7), 0, .09)
for a, b in cols:
    for y0, y1 in ((334, 368), (508, 544)):
        sh = h.rect(a + 2, b - 2, y0, y1)
        f.relief(TRIM, sh.difference(sh.buffer(-.06, join_style="mitre")), 0, .03)
for y, d in ((180, .08), (170, .13), (160, .08)):
    box(TRIM, X(158), X(432), Y(y), Y(y - 9), -.05, d)
f.row(TRIM, X(162), X(428), .55, .18, Y(190), Y(180), 0, .07)
# The two tall piers with scroll tops.
for a in (126, 432):
    box(TRIM, X(a), X(a + 33), HEAD, Y(165), 0, .1)
    for y in (210, 575):
        box(TRIM, X(a - 2), X(a + 35), Y(y), Y(y - 12), 0, .14)
    sh = s.box(X(a + 8), Y(690), X(a + 25), Y(230))
    f.relief(TRIM, sh.difference(sh.buffer(-.035, join_style="mitre")), .1, .125)
    c, top = X(a + 16.5), T - .1
    box(TRIM, c - .22, c + .22, T - .6, top, -.2, .12)
    scroll = s.Point(c, top + .45).buffer(.24, quad_segs=2).union(s.box(c - .2, top, c + .2, top + .45))
    f.relief(TRIM, scroll, -.14, .08)
    ring = s.Point(c, top + .45).buffer(.17, quad_segs=2)
    f.relief(TRIM, ring.difference(ring.buffer(-.04)), .08, .12)
    f.bump("stone", c, top + .45, .08, .08, .06, 5)
box("slate", X(222), X(366), T, T + .6, -2.2, -.9, (0,))
box("stone", X(220), X(368), T + .6, T + .66, -2.25, -.85)
f.bump("stone", X(163), Y(647), .09, 0, .08, 5)
# Ground floor: fascia with three white plates.
box(BLACK, 0, W, Y(764), HEAD, -.3, .05)
box(BLACK, 0, W, HEAD, HEAD + .08, -.1, .13)
for a, b, word, y0, y1 in ((160, 208, "BAR", 744, 758), (242, 338, "CLUB 49", 733, 759), (372, 432, "CLUB", 744, 758)):
    box(WHITE, X(a), X(b), Y(y1), Y(y0), .05, .08)
    box("brass", X(a), X(b), Y(y1) - .03, Y(y1), .05, .09)
    h.words("sash", word, X(a) + .07, X(b) - .07, Y(y1) + .05, Y(y0) - .05, .082, .19)
for a in (178, 418):
    h.lamp(X(a), Y(732), "sash", "brass", .11)
# Green pilasters with diamonds.
for a in (122, 437):
    x0, x1 = X(a), X(a + 28)
    box(BLACK, x0, x1, DEEP, .35, -.3, .11)
    box("stone:green", x0 + .03, x1 - .03, .35, Y(782), -.3, .07)
    box(BLACK, x0, x1, Y(782), Y(764), -.3, .11)
    c = (x0 + x1) / 2
    for y, big in ((852, .22), (810, .07), (895, .07)):
        f.relief(BLACK, s.Polygon([(c, Y(y) - big), (c + big * .55, Y(y)), (c, Y(y) + big), (c - big * .55, Y(y))]), .07, .09)
    f.bump("sash", c, Y(722), .2, .05, .09, 6)
    f.bump("brass", c, Y(727), .07, .1, .05, 6)
# The door with its plate, and the black doors on the right.
h.door(BLACK, X(150), X(208), .08, Y(766), -.15, .35, False, "brass")
box("brass", X(154), X(200), Y(828), Y(810), -.15, -.12)
h.words("sash:white", "49", X(172), X(184), Y(806), Y(798), -.14, .14)
h.door(BLACK, X(386), X(437), .08, Y(766), -.15, .35, False, "brass")
# The open entrance: posts, half open doors and the lit bar behind.
for a in (208, 380):
    box(BLACK, X(a), X(a + 6), DEEP, Y(764), -.35, -.05)
for a, b in ((214, 240), (350, 380)):
    f.window(s.box(X(a), .1, X(b), Y(790)), -.28, 2, 3, .04, .1, "clear", BLACK)
for a in (240,):
    box("brass", X(a), X(a + 3), .9, 1.4, -.25, -.2)
box(BLACK, X(214), X(380), Y(790), Y(764), -.3, -.15)
box("slate", X(208), X(386), DEEP, .08, -.35, .08)
h.room(X(190), X(405), .08, Y(766))
h.shelves(X(250), X(340), (1.35, 1.9), 3, ("brass", "sash:white", "stone:green", "slate"), shelf="sash")
box(BLACK, X(245), X(345), .08, 1.1, -1.9, -1.55)
box("brass", X(243), X(347), 1.1, 1.15, -1.95, -1.5)
for a in (290,):
    h.stool(X(a), .08, -1.25, "brass", "sash")
for a in (295,):
    f.beam("sash", (X(a), Y(766)), (X(a), 2.45), .012, .012, -.9)
    f.lathe("brass", X(a), -.9, [(0, 2.27), (.09, 2.32), (.1, 2.4), (.02, 2.47)], 8)
for a in (372,):  # Barrier posts at the door.
    f.lathe("brass", X(a), .05, [(.1, .08), (.025, .12), (.025, 1.0), (.05, 1.03), (0, 1.07)], 8)
h.chimneys("stucco", "stucco:trim")
h.save()
