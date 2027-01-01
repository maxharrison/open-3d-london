from mine_h7 import *
h = start("151", {"stucco": (0xdfded8, 0, .85), "green": (0x2f6650, 0, .6), "grey": (0x77807a, 0, .8)}, (145, 487, 800, -6), 13.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stucco"
head = Y(562)
h.shell(C, head, H, floor="wood")

def arched(a, b, y0, y1):
    return s.Polygon([(X(a), Y(y1)), (X(b), Y(y1)), (X(b), Y(y0 + 9)), (X((a + b) / 2), Y(y0)), (X(a), Y(y0 + 9))])

ups = [arched(a, b, y0, y1) for y0, y1, xs in ((78, 180, ((174, 231), (279, 342), (384, 448))), (252, 365, ((180, 237), (282, 346), (388, 453))),
       (438, 552, ((184, 241), (287, 351), (391, 456)))) for a, b in xs]
h.face(C, head, H, ups)
for w in ups:
    sash(h, [w], C, 2, 1, "green", "stone")
    f.relief("grey", w.buffer(.09, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, w.bounds[3] - .25, W, 99)), 0, .04)
h.band("stone", 210, .16, .07)
h.band("stone", 397, .16, .07)
h.band("stone", 557, .12, .1)
h.parapet(C, H)
f.box("iron", W - .12, W - .03, head, H, 0, .11)
win = s.box(X(170), .7, X(300), Y(652))
mid = s.box(X(315), .7, X(392), Y(652))
door = s.box(X(405), .02, X(455), Y(652))
h.face("dark", DEEP, head, [win, mid, door])
h.shopwin(win, "dark", 3, "iron", 1)
h.shopwin(mid, "dark", 2, "iron", 1)
h.door(door, "dark", "dark", .45, glazed=True, frame="iron")
board(h, "dark", .02, W - .02, Y(640), Y(580), "WINGMANS", "sash", .1, .5)
h.awning("dark", .06, W - .06, Y(642), Y(650), .45, .16)
h.counter(X(318), X(388), "stone", "wood", -1.9)
room(h, X(175), X(385), 5, (1.7,), 3)
h.chimneys(C, H)
h.save()
