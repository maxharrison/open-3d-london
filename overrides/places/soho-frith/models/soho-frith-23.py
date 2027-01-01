import shapely as s
from common_high1 import DEEP, House

h = House("23", {"stucco": (0xe8e6e0, 0, .8), "stucco:trim": (0xd5d2ca, 0, .75), "stucco:black": (0x212226, 0, .5), "sash": (0xefede6, 0, .6),
    "slate": (0x5f6266, .1, .7), "iron": (0x17191b, .3, .5), "stone": (0x8f8c86, 0, .8), "glass": (0x93a9b8, .3, .1), "clear": (0xbfd0d4, .1, .05),
    "room": (0xc9a9a4, 0, .9), "brass": (0xb7312b, .3, .4), "brick": (0x9a7c54, 0, .9)}, 140, 403, 798, 150)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
BLACK, TRIM = "stucco:black", "stucco:trim"
HEAD = Y(597)
h.body("stucco", "slate", HEAD)
cols = ((171, 211), (259, 298), (338, 377))
tops = [h.seg(a, b, 222, 291, .09) for a, b in cols]
mids = [h.seg(a, b, 338, 419, .09) for a, b in cols]
lows = [h.seg(a + 3, b + 3, 492, 582, .11) for a, b in cols]
h.wall("stucco", HEAD, T - .35, [*tops, *mids, *lows])
for group, n, r in ((tops, 2, 2), (mids, 3, 2), (lows, 3, 4)):
    for w in group:
        h.sash(w, n, r, sill=TRIM)
        h.head(TRIM, w, .14, .045)
box(TRIM, 0, W, T - .55, T - .46, 0, .05)
h.pipe("iron", .07, Y(580), Y(205))
f.beam("iron", (.07, Y(580)), (.35, Y(600)), .1, .1, .06)
# The board.
box(BLACK, X(163), X(383), Y(636), HEAD, -.3, .07)
box(BLACK, X(161), X(385), HEAD, HEAD + .07, -.1, .12)
h.words("sash", "KARAOKE BOX", X(210), X(322), Y(624), Y(610), .078, .17)
h.words("brass", "SOHO", X(325), X(352), Y(617), Y(607), .078, .14)
# Ground floor: piers and the black wall.
for a, b in ((140, 176), (222, 253), (310, 343), (388, 403)):
    box(BLACK, X(a), X(b), DEEP, Y(636), -.35, .02)
    box(BLACK, X(a), X(b), .15, .4, .02, .05)
box(BLACK, X(253), X(310), DEEP, Y(718), -.3, .02)
box(BLACK, X(253), X(310), Y(645), Y(636), -.3, .02)
box(BLACK, X(176), X(222), Y(647), Y(636), -.3, .02)
box(BLACK, X(343), X(388), Y(660), Y(636), -.3, .02)
h.door(BLACK, X(176), X(222), .2, Y(647), -.25, .4, True, "sash")
h.door(BLACK, X(343), X(388), .3, Y(660), -.2, .35, False, "sash")
h.words("sash", "18", X(360), X(372), Y(680), Y(672), -.19, .14)
f.window(s.box(X(253), Y(718), X(310), Y(645)), -.15, 3, 2, .035, .07, "clear", BLACK)
box(TRIM, X(251), X(312), Y(722), Y(718), -.2, .06)
for a in (260, 275, 292):  # White cards in the window.
    box("sash", X(a), X(a + 11), Y(712), Y(698), -.17, -.165)
# The white hood over the door to the flats.
f.sweep("sash", [(0, Y(660)), (.15, Y(658)), (.15, Y(654)), (0, Y(643))], X(335), X(400))
for a in (337, 397):
    f.beam("iron", (X(a), Y(678)), (X(a), Y(660)), .025, .025, .04)
# The bar inside: counter, bottles, stools, hanging lamps.
h.room(X(160), X(340), .2, Y(640))
h.shelves(X(245), X(320), (1.3, 1.9), 3, ("brass", "sash", "iron", "stone"), shelf="iron")
box(BLACK, X(240), X(322), .2, 1.15, -1.8, -1.45)
box("brass", X(238), X(324), 1.15, 1.2, -1.85, -1.4)
for a in (283,):
    h.stool(X(a), .2, -1.1, "iron", "brass")
for a in (265,):
    f.beam("iron", (X(a), Y(640)), (X(a), 2.5), .012, .012, -.8)
    f.lathe("brass", X(a), -.8, [(0, 2.3), (.12, 2.37), (.1, 2.47), (.02, 2.52)], 8)
# The area: a step, railings, and the red board of the basement.
box("stone", X(140), X(222), DEEP, .2, -.35, .1)
box("stone", X(340), X(400), DEEP, .3, -.25, .1)
box("stone", X(222), X(340), DEEP, .12, -.3, .12)
f.railing("iron", X(220), X(338), .12, 1.05, .1, .17)
f.railing("iron", X(385), W, .12, 1.15, .1, .17)
box("brass", X(227), X(328), Y(777), Y(742), .11, .13)
h.words("sash", "FRITH STREET", X(233), X(322), Y(758), Y(748), .132, .14)
h.words("sash", "TATTOO", X(248), X(308), Y(773), Y(762), .132, .17)
h.lamp(X(166), Y(662), glow="sash", d=.12)
h.chimneys("brick", "brick")
h.save()
