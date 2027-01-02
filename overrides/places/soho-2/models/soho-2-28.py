from util_h1 import *

B, R, G = "brick", "brick:red", "sash:grey"
h = Block("28", BASE | {B: (0x70503e, 0, .9), R: (0x8e543e, 0, .9), G: (0x85888a, 0, .6), "in": (0xe2ddd0, 0, .9), "sash:blue": (0xa9c6dc, 0, .7),
                        "sash:dark": (0x3a2428, 0, .6), "iron:shut": (0x27282b, .3, .6)}, [(100, 430, 755, 45)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(588)
h.body(B, head)
xs = [(182, 236), (306, 361)]
ups = h.wins(xs, 107, 170) + h.wins(xs, 251, 330) + h.wins(xs, 418, 503)
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 3, 4, -.18, "iron")
    flatarch(h, w, R, 7, .24)
for a, b in xs:
    for y0, y1, grow in ((172, 238, 0), (338, 405, 14)):
        f.relief(R, s.Polygon([(X(a - 4), Y(y0)), (X(b + 4), Y(y0)), (X(b + 4 + grow), Y(y1)), (X(a - 4 - grow), Y(y1))]), .008, .008, "none")
h.parapet(B, H)
f.railing("iron", 0, W, H + .07, H + .55, -.1, .45)
f.box("iron", X(103), X(110), head, H, 0, .1)
f.box(G, 0, W, Y(592), Y(547), 0, .08)
h.sign("BOROVICK", X(215), X(345), Y(582), Y(560), .1, "iron", .2)
for a in (128, 385):
    h.sign("16", X(a), X(a + 25), Y(582), Y(560), .1, "iron", .18)
door = s.box(X(140), .05, X(176), Y(600))
win = s.box(X(193), Y(718), X(300), Y(592))
shut = s.box(X(308), .05, X(412), Y(592))
h.face(G, DEEP, head, [door, win, shut], .02)
h.door(door, G, "sash:dark", .7, -.25, False, "sash")
h.shopwin(win, G, 2, G)
f.box(G, X(193), X(300), Y(628), Y(622), -.16, -.12)
f.box("iron", X(225), X(268), Y(752), Y(728), .02, .04)
shutter(h, shut)
# A dress on a stand in the window.
x = X(252)
f.lathe("sash", x, -.6, [(.42, .65), (.14, 1.45), (.2, 1.75), (.06, 1.85)], 7)
f.relief("sash:blue", s.Polygon([(X(196), Y(660)), (x, Y(668)), (x - .1, Y(715)), (X(200), Y(712))]), -.45, -.45, "none")
f.box("sash", X(193), X(300), .6, .65, -1.0, -.2)
h.save()
