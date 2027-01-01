import shapely as s
from common_high1 import DEEP, House

h = House("09", {"stucco": (0xe4e2dc, 0, .8), "stucco:trim": (0xcfccc4, 0, .75), "stucco:teal": (0x1f353a, 0, .5), "sash": (0xeceae2, 0, .6),
    "slate": (0x5f6266, .1, .7), "iron": (0x17191b, .3, .5), "glass": (0x8fa6b4, .3, .1), "clear": (0xbfd0d4, .1, .05),
    "room": (0xdccfb4, 0, .9), "wood": (0x6b4a2e, 0, .6), "brass": (0xd9a24a, .5, .4), "brick": (0x8c7258, 0, .9)}, 276, 531, 742, 178)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
TEAL, TRIM = "stucco:teal", "stucco:trim"
HEAD = Y(551)
h.body("stucco", "slate", HEAD)
rows = ((228, 270, 3), (326, 392, 4), (451, 524, 4))
wins = [(h.rect(a, b, y0, y1), n) for y0, y1, n in rows for a, b in ((345, 388), (443, 488))]
h.wall("stucco", HEAD, T - .35, [w for w, _ in wins])
for w, n in wins:
    h.sash(w, 3, n, sill=TRIM)
    x0, h0, x1, h1 = w.bounds
    box(TRIM, x0 - .2, x1 + .2, h1 + .22, h1 + .31, 0, .1)
    box(TRIM, x0 - .14, x1 + .14, h1 + .31, h1 + .35, 0, .14)
    box(TRIM, x0 - .06, x1 + .06, h1 + .02, h1 + .15, 0, .03)
    for a in (x0 - .2, x1 + .06):
        box(TRIM, a, a + .14, h1 + .08, h1 + .22, 0, .08)
    for a in (x0 - .36, x1 + .17):
        box(TRIM, a, a + .19, h1 - .2, h1 - .03, 0, .07)
    for k in (x0 - .02, x1 - .04):
        box(TRIM, k, k + .06, h0 - .24, h0 - .11, 0, .05)
# The iron bracket with its round sign.
f.beam("iron", (X(383), Y(448)), (X(412), Y(440)), .03, .03, .12)
for a, b in (((385, 450), (398, 490)), ((398, 490), (412, 470)), ((412, 470), (404, 445)), ((390, 462), (408, 478))):
    f.beam("iron", (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), .035, .03, .12)
box("iron", X(404), X(407), Y(450), Y(438), 0, .14)
# Ledge, board and beam.
box(TRIM, 0, W, HEAD, HEAD + .16, -.05, .11)
box(TEAL, 0, W, Y(586), HEAD, -.3, .08)
f.sweep(TEAL, [(.08, HEAD - .07), (.12, HEAD - .05), (.15, HEAD), (0, HEAD)], 0, W)
h.words("sash", "DUCKSOUP", X(368), X(434), Y(574), Y(563), .09)
for a in (284, 506):
    h.words("sash", "41", X(a), X(a + 16), Y(574), Y(563), .09)
for a in (343, 440):
    h.lamp(X(a), HEAD + .17)
box("slate", X(392), X(428), HEAD + .16, HEAD + .33, -.02, .1)
box("wood", 0, W, Y(596), Y(586), -.3, .07)
# Ground floor: piers, glazed doors, an open door and the door to the flats.
for a, b in ((276, 298), (397, 401), (432, 448), (505, 531)):
    box(TEAL, X(a), X(b), DEEP, Y(596), -.35, .02)
win = (X(298), X(397))
box(TEAL, win[0], win[1], DEEP, Y(700), -.22, -.02)
for a, b in ((303, 345), (349, 393)):
    sh = s.box(X(a), Y(726), X(b), Y(704))
    f.relief(TEAL, sh.difference(sh.buffer(-.04, join_style="mitre")), -.02, .015)
for a, b in ((298, 332), (332, 364), (364, 397)):
    f.window(s.box(X(a), Y(700), X(b), Y(622)), -.12, 2, 2, .03, .06, "clear", TEAL)
    f.window(s.box(X(a), Y(620), X(b), Y(596)), -.12, 2, 1, .03, .05, "glass", TEAL)
    for k in range(2):  # Half curtains.
        f.bump("sash", X(a + 10 + 14 * k), Y(630), .09, -.2, .03, 6)
    box("sash", X(a), X(b), Y(632), Y(624), -.21, -.19)
h.door(TEAL, X(450), X(505), .18, Y(605), -.2, .35)
# The open door with its white curtain.
f.relief(TEAL, s.box(X(401), 0, X(432), Y(596)).difference(s.box(X(403.5), 0, X(429.5), Y(618))), -.2, -.05)
for k in range(4):
    box("sash", X(403.5 + 3.2 * k), X(406.5 + 3.2 * k), .15, Y(620), -.42 - .04 * (k % 2), -.36)
box("stone" if False else "slate", X(401), X(432), DEEP, .12, -.4, .04)
# The room.
h.room(X(280), X(447), .12, Y(598))
h.shelves(X(290), X(390), (1.25, 1.7, 2.15), 4, ("iron", "brass", "teal" if False else TEAL, "sash"))
box("wood", X(300), X(392), .12, 1.0, -1.95, -1.6)
box("slate", X(298), X(394), 1.0, 1.06, -2.0, -1.55)
for a in (325, 372):
    h.table(X(a), .12, -.75)
    f.lathe("brass", X(a), -.75, [(.03, .87), (.05, .97), (0, 1.0)], 6)
    h.stool(X(a + 15), .12, -1.15)
    f.beam("iron", (X(a), Y(605)), (X(a), 2.35), .012, .012, -1.0)
    f.lathe("brass", X(a), -1.0, [(0, 2.12), (.12, 2.17), (.08, 2.33), (.02, 2.37)], 8)
f.lathe("brass", X(385), .08, [(0, Y(636)), (.09, Y(632)), (.1, Y(628)), (.06, Y(622)), (0, Y(620))], 8)
h.lamp(X(455), Y(610))
h.pipe("stucco:trim", .1, Y(545), T - .5)
h.chimneys("brick", "brick")
h.save()
