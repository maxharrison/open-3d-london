from mine_h7 import *
h = start("152", {"stucco": (0xdfded8, 0, .85), "green": (0x2d4c3c, 0, .6), "grey": (0x85898a, 0, .8)}, (195, 582, 750, -45), 12.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stucco"
head = Y(520)
h.shell(C, head, H, floor="wood")

def arched(a, b, y0, y1):
    return s.Polygon([(X(a), Y(y1)), (X(b), Y(y1)), (X(b), Y(y0 + 10)), (X((a + b) / 2), Y(y0)), (X(a), Y(y0 + 10))])

ups = [arched(218, 280, 35, 132), arched(450, 510, 12, 105)] + [arched(a, b, y0, y1) for y0, y1, xs in
       ((200, 315, ((224, 285), (334, 397), (451, 515))), (388, 515, ((228, 292), (339, 403), (456, 521)))) for a, b in xs]
h.face(C, head, H, ups)
for w in ups:
    sash(h, [w], C, 3, 4, "green", "stone")
    f.relief("grey", w.buffer(.09, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, w.bounds[3] - .3, W, 99)), 0, .04)
# The blocked window in the middle of the top floor.
f.box("stone", X(330), X(392), Y(122), Y(114), 0, .08)
f.box("grey", X(330), X(392), Y(22), Y(10), 0, .04)
h.parapet(C, H)
door = s.box(X(220), .02, X(272), Y(610))
win = s.box(X(288), .7, X(420), Y(605))
win2 = s.box(X(436), .7, X(568), Y(605))
h.face("dark", DEEP, head, [door, win, win2])
h.door(door, "dark", "dark", .45, glazed=True, frame="iron")
h.shopwin(win, "dark", 3, "iron")
h.shopwin(win2, "dark", 3, "iron")
board(h, "dark", .02, W - .02, Y(580), Y(525), "WINGMANS", "sash", .1, .5)
h.awning("dark", X(283), W - .06, Y(582), Y(592), .45, .16)
h.lamp(278, 598)
h.counter(X(292), X(350), "stone", "wood", -1.9)
room(h, X(295), X(560), 7, (1.7,), 4, 3)
h.chimneys(C, H)
h.save()
