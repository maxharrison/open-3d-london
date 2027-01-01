from mine_h7 import *
h = start("144", {"brick": (0x71584a, 0, .9), "navy": (0x16213f, 0, .6), "grey": (0xa9a8a2, 0, .8), "gold": (0xc8a860, .3, .4)}, (160, 340, 738, 323), 13.2)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = Y(632)
h.shell(B, head, H, floor="wood")
ups = []
for y0, y1, xs in ((353, 415, ((196, 237), (260, 303))), (446, 509, ((193, 235), (257, 299))), (539, 614, ((190, 232), (252, 295)))):
    ups += h.wins(xs, y0, y1)
h.face(B, head, H, ups)
for w in ups:
    sash(h, [w], B, 2, 4, sill="stone")
    f.surround("stone", w, .09, 0, .04, False)
h.parapet(B, H)
win = s.box(X(197), .55, X(280), Y(650))
door = s.box(X(285), .02, X(312), Y(650))
flats = s.box(X(170), .02, X(193), Y(650))
h.face("dark", DEEP, head, [win, door, flats])
h.shopwin(win, "dark", 3, "dark", 2)
h.door(door, "dark", "dark", .45, glazed=True, frame="iron")
h.door(flats, "dark", "dark", .45, glazed=True, frame="iron")
f.box("grey", X(197), X(280), .02, .55, -.05, .08, (0, 4))
f.box("grey", X(314), W, .02, head, 0, .07, (0, 4))
board(h, "navy", X(167), X(311), Y(649), Y(633), None, d=.08)
h.sign("ROBATA", X(180), X(270), Y(647), Y(635), .08, "sash", .14)
f.box("navy", 0, X(163), Y(652), Y(626), 0, .14)
h.counter(X(200), X(275), "wood", "dark", -1.9)
room(h, X(197), X(280), 5, (1.6, 2.1), 2)
h.save()
