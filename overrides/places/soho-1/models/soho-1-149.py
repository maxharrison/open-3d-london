from mine_h7 import *
h = start("149", {"brick": (0x96774a, 0, .9)}, (142, 500, 848, 35), 14.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = Y(638)
h.j["roofs"][1]["height"] = 11.1     # the survey sees a light well here
h.j["roofs"][0]["to"] = 2.6
h.shell(B, head, H, floor="wood")
ups = h.wins([(185, 247), (289, 353), (396, 462)], 140, 231) + h.wins([(190, 252), (295, 359), (402, 468)], 303, 397) + h.wins([(197, 258), (301, 364), (408, 470)], 470, 621)
h.face(B, head, H, ups)
sash(h, ups[:6], B, 1, 2)
sash(h, ups[6:], B, 1, 2, sill=None)
for w in ups:
    h.lintel("dark", w, .16, .02, .02)
for w in ups[6:]:
    x0, y0, x1, _ = w.bounds
    f.railing("iron", x0 - .15, x1 + .15, y0, y0 + 1.0, .12, .2)
    f.box("iron", x0 - .17, x1 + .17, y0 - .08, y0, 0, .14)
h.parapet(B, H)
win = s.box(X(184), .3, X(318), Y(660))
door = s.box(X(323), .02, X(384), Y(660))
flats = s.box(X(440), .02, X(492), Y(668))
h.face("dark", DEEP, head, [win, door, flats])
h.shopwin(win, "dark", 3, "iron")
h.door(door, "dark", "dark", 0, glazed=True, frame="iron")
h.door(flats, "dark", "dark", .65, frame="iron")
for k in range(1, 4):
    x0, y0, x1, y1 = flats.bounds
    f.beam("sash", ((x0 + x1) / 2, y1 - .65), ((x0 + x1) / 2 + (k - 2) * .3, y1 - .12), .03, .03, -.17)
board(h, "dark", .02, W - .02, Y(658), Y(634), None, d=.09)
f.box("iron", X(385), X(399), Y(640), Y(585), .02, .14)
# Clothes on rails and on stands.
for k, x in enumerate((200, 228, 256, 290)):
    f.box(("sash", "stone", "wood", "sash")[k], X(x) - .16, X(x) + .16, .9, 1.65, -1.0 - .15 * (k % 2), -.85 - .15 * (k % 2), (0,))
    f.box("iron", X(x) - .02, X(x) + .02, .04, .9, -.95, -.91, (0, 1))
room(h, X(188), X(380), 7, (1.2, 1.7, 2.2), 0, 3)
h.save()
