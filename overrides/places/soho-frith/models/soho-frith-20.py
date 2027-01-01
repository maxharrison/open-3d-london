import shapely as s
from common_high1 import DEEP, House

h = House("20", {"stucco": (0xd9dde0, 0, .8), "stucco:trim": (0xeef0f0, 0, .75), "stucco:black": (0x22252a, 0, .5), "sash": (0xe8e7e2, 0, .6),
    "slate": (0x62656a, .1, .7), "wood": (0x8a5a32, 0, .55), "stone": (0x6a2f2e, 0, .7), "glass": (0x93a9b8, .3, .1), "clear": (0xbfd0d4, .1, .05),
    "room": (0xe4d3bc, 0, .9), "brass": (0xd8402c, .3, .4), "brick": (0x96704e, 0, .9)}, 143, 367, 745, 110)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
BLACK, TRIM = "stucco:black", "stucco:trim"
HEAD = Y(553)
h.body("stucco", "slate", HEAD)
top = h.rect(211, 269, 184, 235)
mid = [h.rect(a, b, 298, 372) for a, b in ((188, 227), (277, 317))]
low = [h.seg(a, b, 447, 538, .12) for a, b in ((190, 232), (280, 322))]
h.wall("stucco", HEAD, T - .35, [top, *mid, *low])
h.sash(top, 2, 2, sill=TRIM)
box("stone", X(208), X(272), Y(184), Y(170), -.02, .06)
box("stone", X(211), X(269), Y(218), Y(209), -.17, -.08)
for w in mid:
    h.sash(w, 1, 3, frame="wood", sill=TRIM)
    x0, _, x1, h1 = w.bounds
    box("stone", x0 - .07, x1 + .07, h1, h1 + .15, 0, .06)
    box("stone", x0 - .1, x1 + .1, h1 + .15, h1 + .19, 0, .09)
for w in low:
    h.sash(w, 2, 2, frame="wood", sill=TRIM)
    h.head(TRIM, w)
    x0, h0, x1, _ = w.bounds
    for a in (x0 - .02, x1 - .06):
        box(TRIM, a, a + .08, h0 - .2, h0 - .11, 0, .05)
box(TRIM, 0, W, T - .55, T - .47, 0, .05)
for a in (.05, W - .05):
    box(TRIM, a - .05, a + .05, HEAD, T - .55, 0, .015)
# The board and the small hanging sign.
box(BLACK, X(153), X(357), Y(600), HEAD, -.3, .08)
box(BLACK, X(151), X(359), HEAD, HEAD + .07, -.1, .13)
box(BLACK, X(151), X(359), Y(603), Y(600), -.1, .11)
h.words("sash", "GG BEAUTY SPA", X(166), X(250), Y(594), Y(584), .09)
for word, y in (("Massage", 563), ("Reflexology", 573), ("Beauty", 583)):
    h.words("sash", word, X(290), X(350), Y(y + 3), Y(y - 5), .09, .14)
box(TRIM, X(147), X(156), Y(602), Y(560), .08, .14)
# Ground floor.
for a, b in ((143, 164), (204, 221), (265, 270), (336, 367)):
    box("stucco", X(a), X(b), DEEP, Y(600), -.35, 0)
box("stucco", X(164), X(204), Y(622), Y(600), -.3, 0)
h.door("wood", X(164), X(204), .15, Y(622), -.18, .0)
box("slate", X(178), X(190), Y(640), Y(634), -.18, -.15)
h.door("sash", X(221), X(265), .15, Y(602), -.18, .45, True)
# Window with its stall.
box("stucco", X(270), X(336), DEEP, Y(702), -.25, 0)
box(TRIM, X(268), X(338), Y(705), Y(699), -.2, .09)
for a, b in ((276, 301), (305, 330)):
    sh = s.box(X(a), Y(735), X(b), Y(710))
    f.relief("sash", sh.difference(sh.buffer(-.035, join_style="mitre")), 0, .025)
f.window(s.box(X(270), Y(699), X(336), Y(630)), -.14, 1, 1, .03, .07, "clear", BLACK)
f.window(s.box(X(270), Y(628), X(336), Y(600)), -.14, 2, 1, .03, .06, "clear", BLACK)
box(BLACK, X(281), X(319), Y(634), Y(615), -.22, -.2)
# The room: a couch, towels, bottles and a screen.
h.room(X(208), X(362), .15, Y(603))
h.shelves(X(274), X(345), (1.35, 1.8, 2.25), 7, ("sash", "wood", "stone", "brass"))
box("sash", X(272), X(335), .65, .8, -1.5, -.9)
box("stone", X(272), X(335), .8, .84, -1.45, -.95)
for a in (274, 330):
    for d in (-1.45, -.98):
        box("wood", X(a), X(a) + .06, .15, .65, d, d + .06)
for k in range(3):
    f.lathe("sash", X(284 + 13 * k), -.55, [(.1, .84), (.1, .98), (0, 1.0)], 8)
for k in range(5):
    box("wood", X(214 + 9 * k), X(221 + 9 * k), .15, 1.9, -2.15, -2.1)
box("brick", X(273), X(285), .8, 1.15, -.55, -.4)
for k in range(9):
    f.bump("room", X(277) + .04 * (k % 3), 1.2 + .06 * (k // 3), .07, -.47, .06)
for a in (245, 305):
    f.lathe("sash", X(a), -1.2, [(0, 2.25), (.15, 2.3), (.08, 2.48), (.01, 2.5), (.01, Y(603))], 8)
box("slate", 0, W, DEEP, .05, -.3, -.05)
h.pipe("stucco:trim", .08, Y(545), T - .6)
h.chimneys("brick", "brick:pot" if False else "brick")
h.save()
