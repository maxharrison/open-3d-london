from util_h7 import *

B, R, IN = "brick", "brick:red", "stucco:in"
h = Block("127", BASE | {B: (0x62503f, 0, .9), R: (0x9a5138, 0, .9), IN: (0xc09060, 0, .8), "sash:dark": (0x222426, 0, .6),
                         "stone:grey": (0x5c5c58, 0, .8), "red": (0xa3262a, 0, .7), "wood": (0x6a4428, 0, .7), "green": (0x3c6232, 0, .8),
                         "lamp": (0xffa838, 0, .4)}, [(105, 705, 950, 130), (60, 400, 950, 120)])
h.keep = ("red",)
H = h.H
head = h.use(0).Y(730)
h.body(B, head, inner=IN, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        bays = [(172, 357), (433, 636)]
        rows = [(287, 378), (428, 533), (574, 668)]
        strips = [(150, 374, 228), (415, 655, 228)]
        door = s.box(X(435), .05, X(485), Y(790))
        shop = [s.box(X(110), .7, X(360), Y(750)), s.box(X(492), .7, X(645), Y(775))]
    else:
        bays = [(130, 331)]
        rows = [(265, 352), (408, 515), (564, 654)]
        strips = [(110, 348, 232)]
        door = s.box(X(100), .05, X(150), Y(785))
        shop = [s.box(X(160), .7, X(385), Y(785))]
    ups = [h.rect(a, b, y0, y1) for a, b in bays for y0, y1 in rows]
    h.face(B, DEEP, H, ups + shop + [door])
    for w in ups:
        x0, y0, x1, y1 = w.bounds
        f.reveal(R, w, -.16, 0)
        f.relief("glass", w, -.16, -.16, "none")
        f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.13, -.13, "none")
        third = (x1 - x0) / 3
        for k in (1, 2):
            f.box("sash", x0 + k * third - .07, x0 + k * third + .07, y0, y1, -.16, -.07, (0, 1, 4))
        f.box("sash", x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.16, -.12, (4, 3, 5))
        for k in range(3):
            c = x0 + (k + .5) * third
            f.relief("sash", s.box(c - .015, y0, c + .015, y1), -.145, -.145, "none")
        f.box("sash", x0 - .05, x1 + .05, y0 - .09, y0, 0, .08, (4,))
    # Dark panels between the floors and the orange brick piers.
    for a, b, top in strips:
        for y0, y1 in ((rows[0][1] + 5, rows[1][0] - 10), (rows[1][1] + 5, rows[2][0] - 8)):
            f.box("stone:grey", X(a + 22), X(b - 20), Y(y1), Y(y0), 0, .025, (4,))
        for x in (a, b - 20):
            f.box(R, X(x), X(x + 20), Y(668), Y(top), 0, .04, (4,))
        f.box(R, X(a), X(b), Y(rows[0][0] - 12), Y(top), 0, .045, (4,))
    f.box("stone:grey", 0, W, Y(213), Y(196), 0, .07, (4,))
    f.box(R, 0, W, Y(196), Y(176), 0, .06, (4,))
    f.cornice("stone:grey", 0, W, Y(176), Y(140), .14, ends=False)
    h.parapet(B, H, "stone:grey")
    # The canopy with its planter and lights.
    f.box("stone", 0, W, Y(708), Y(686), 0, .15)
    f.box("sash:dark", 0, W, Y(728), Y(708), 0, .1)
    bulbs(h, .1, W - .1, Y(712), .13, int(W * 1.4))
    plants(h, .1, W - .1, Y(686), .06, n=int(W))
    for w in shop:
        h.shopwin(w, B, 2, "sash:dark")
        x0, _, x1, _ = w.bounds
        f.box("sash:dark", x0, x1, 0, .7, 0, .05, (4,))
    h.door(door, B, "sash:dark", .45, glazed=True, frame="sash:dark")
    if i == 0:
        for a, b in ((372, 430), (652, 702)):
            f.box("stone:grey", X(a), X(b), 0, Y(728), 0, .09, (4,))
        h.awning("red", X(105), X(365), Y(735), Y(805), 1.3, .45)
        h.sign("TAPAS BAR", X(215), X(345), Y(805) - .36, Y(805) - .1, 1.308, "sash", .15)
        f.beam("iron", (X(393), Y(660)), (X(393), Y(225)), .08, .08, .06)
        f.box("sash", X(655), X(706), Y(613), Y(595), 0, .03)
    else:
        h.awning("red", .05, W - .05, Y(722), Y(750), 1.3, .55)
        h.lamp(390, 565)
    h.cafe(W * .4, -.9)
h.use(0)
h.counter(6.2, 9.8, "stone", "wood")
h.goods(6.2, 9.8, (1.6,), ("sash", "lamp", "red", "wood"), 6)
h.chimneys(B, H)
h.save()
