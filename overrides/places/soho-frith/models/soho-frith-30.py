import shapely as s
from common_high1 import DEEP, House

h = House("30", {"stucco": (0xe0dac8, 0, .8), "stucco:trim": (0xcfc8b4, 0, .75), "stucco:black": (0x1c1d22, 0, .55), "sash": (0xeeece4, 0, .6),
    "slate": (0x5f6266, .1, .7), "iron": (0x141517, .3, .5), "stone": (0x77746e, 0, .8), "glass": (0x93a9b8, .3, .1), "clear": (0xbfd0d4, .1, .05),
    "room": (0xd6c3a4, 0, .9), "brass": (0xc9a85a, .6, .35), "brick": (0x7c5a44, 0, .9)}, 130, 373, 938, 115)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
BLACK, TRIM = "stucco:black", "stucco:trim"
HEAD = Y(728)
h.body("stucco", "slate", HEAD)
first = [h.seg(178, 218, 646, 722, .14), h.seg(267, 337, 645, 721, .18)]
second = [h.seg(177, 217, 491, 574, .14), h.seg(265, 340, 487, 569, .18)]
third = [h.seg(176, 216, 343, 402, .16), h.seg(264, 337, 335, 397, .2)]
top = [h.seg(174, 213, 206, 269, .38, 6), h.seg(262, 338, 207, 263, .2)]
h.wall("stucco", HEAD, T - .35, [*first, *second, *third, *top])
for group, sill in ((first, None), (second, TRIM), (third, TRIM), (top, TRIM)):
    for i, w in enumerate(group):
        h.sash(w, 2 if i == 0 else 3, 1, -.14, sill=sill, split=False)
        x0, h0, x1, h1 = w.bounds
        box("sash", x0, x1, h1 - .38, h1 - .33, -.14, -.09)
        h.head(TRIM, w, .13)
# Courses, dentils, panels and aprons.
for y, deep in ((614, .06), (606, .09), (455, .07), (170, .1), (150, .06)):
    box(TRIM, 0, W, Y(y), Y(y) + .08, 0, deep)
for a, b in ((172, 226), (261, 345)):
    f.row(TRIM, X(a), X(b), .3, .14, Y(627), Y(618), 0, .08)
    box(TRIM, X(a), X(b), Y(618), Y(614), 0, .1)
    box(TRIM, X(a), X(b), Y(466), Y(459), 0, .06)
    f.row(TRIM, X(a), X(b), .25, .12, Y(470), Y(466), 0, .04)
    ap = s.box(X(a + 4), Y(300), X(b - 4), Y(278))
    f.relief(TRIM, ap.difference(ap.buffer(-.06, join_style="mitre")), 0, .045)
    for k in (a + 8, b - 20):
        box(TRIM, X(k), X(k + 12), Y(308), Y(300), 0, .05)
for a in (132, 364):
    box(TRIM, X(a), X(a + 9), HEAD, Y(170), 0, .03)
box(TRIM, 0, W, Y(122), Y(115), -.1, .1)
h.pipe("stucco:trim", X(153), HEAD + .2, Y(185))
box("brass" if False else "brick", X(336), X(346), Y(640), Y(622), 0, .06)
# Boards.
box(BLACK, 0, W, Y(752), HEAD, -.3, .06)
box(BLACK, 0, W, HEAD, HEAD + .08, -.1, .12)
box(BLACK, X(258), W, Y(785), Y(732), .06, .09)
# The Black Book: a domed hood over the door.
cx, r, base = X(200), (X(258) - X(142)) / 2, Y(815)
hood = f.opening(cx, r, base, Y(752), True, 8)
for a, b, d in ((0, .05, .13), (.05, .09, .15)):
    f.relief(BLACK, hood.difference(hood.buffer(-b - .03)) if a else hood, 0 if not a else .13, d)
f.relief("brass", hood.difference(hood.buffer(-.015)).intersection(s.box(-1, base + .25, 9, 9)), .15, .155, "none")
box(BLACK, cx - r, cx + r, Y(828), base, 0, .15)
h.words("brass", "THE BLACK BOOK", cx - r + .1, cx + r - .1, Y(809), Y(795), .153, .15)
for a, b in ((130, 166), (232, 262), (362, 373)):
    box(BLACK, X(a), X(b), DEEP, Y(752), -.35, .02)
h.door(BLACK, X(166), X(232), .12, Y(828), -.32, .0, False, "brass")
box(BLACK, X(166), X(232), Y(828), Y(752), -.35, -.1)
for a in (148, 240):
    box("brass", X(a), X(a + 8), Y(855), Y(835), .02, .05)
    f.lathe("brass", X(a + 4), .08, [(0, Y(850)), (.05, Y(845)), (.03, Y(836)), (0, Y(834))], 8)
# The window to the right, with a striped awning.
box(BLACK, X(262), X(362), DEEP, .55, -.25, 0)
for a in (268, 318):
    sh = s.box(X(a), .15, X(a + 40), .48)
    f.relief(BLACK, sh.difference(sh.buffer(-.05, join_style="mitre")), 0, .03)
box("iron", X(262), X(362), .55, .6, -.2, .06)
f.window(s.box(X(262), .6, X(362), Y(785)), -.15, 3, 1, .04, .07, "clear", BLACK)
f.sweep(BLACK, [(.06, Y(840)), (.45, Y(838)), (.45, Y(833)), (.06, Y(790))], X(284), W - .04)
box(BLACK, X(284), W - .04, Y(850), Y(840), .43, .45)
f.beam("brass", (X(287), Y(838)), (X(299), Y(792)), .025, .02, .3)
h.room(X(264), X(360), .15, Y(755))
h.shelves(X(272), X(355), (1.35, 1.9), 4, ("brass", "sash", "iron", "brick"), shelf="iron")
box("brick", X(275), X(355), .15, 1.1, -1.9, -1.6)
box("brass", X(273), X(357), 1.1, 1.15, -1.95, -1.55)
for a in (300,):
    h.table(X(a), .15, -.7, "brick")
    h.stool(X(a + 18), .15, -.8, "brick", "iron")
    f.lathe("sash", X(a), -.7, [(.03, .9), (.04, 1.0), (0, 1.02)], 6)
    f.beam("iron", (X(a), Y(755)), (X(a), 2.4), .012, .012, -1.0)
    f.lathe("brass", X(a), -1.0, [(0, 2.2), (.13, 2.28), (.08, 2.4), (.02, 2.43)], 8)
h.lamp(X(362), Y(738), "brass", "sash")
h.chimneys("brick", "brick")
h.save()
