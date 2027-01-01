from mine_h7 import *
h = start("153", {"stucco": (0xe2ded2, 0, .85), "red": (0x8c242a, 0, .6), "blue": (0x17369a, 0, .6)}, (172, 556, 848, 55), 14.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stucco"
head = Y(604)
h.shell(C, head, H, floor="wood")
ups = h.wins([(235, 287), (335, 390), (440, 494)], 166, 248) + h.wins([(238, 293), (339, 396), (444, 500)], 323, 418) + h.wins([(242, 298), (344, 400), (449, 505)], 490, 603 - 4)
h.face(C, head, H, ups)
sash(h, ups, C, 3, 4, "sash", "stone")
for w in ups:
    h.lintel("stone", w, .2, .03, .08)
h.parapet(C, H)
door = s.box(X(226), .02, X(276), Y(720))
win = s.box(X(315), .6, X(430), Y(718))
win2 = s.box(X(440), .6, X(545), Y(718))
h.face("red", DEEP, head, [door, win, win2])
h.door(door, "red", "red", .45, frame="dark")
h.shopwin(win, "red", 2, "dark")
h.shopwin(win2, "red", 2, "dark")
board(h, "red", .02, W - .02, Y(668), Y(606), None, d=.09)
h.sign("27", X(350), X(410), Y(634), Y(608), .09, "sash", .14)
h.sign("OLD COMPTON STREET", X(230), X(530), Y(660), Y(641), .09, "sash", .15)
h.awning("blue", .04, W - .04, Y(672), Y(702), .8, .25)
for x in (300, 458):
    h.lamp(x, 600)
f.box("iron", .04, .12, head, Y(200), 0, .11)
h.counter(X(320), X(370), "stone", "wood", -1.9)
room(h, X(318), X(540), 7, (1.6, 2.1), 3, 3)
h.save()
