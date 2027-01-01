from mine_h7 import *
h = start("150", {"stucco": (0xdddcd6, 0, .85), "green": (0x1f6b45, 0, .6), "grey": (0x8d9092, 0, .8)}, (172, 515, 750, -15), 12.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stucco"
head = Y(503)
h.shell(C, head, H, floor="wood")

def arched(a, b, y0, y1):
    return s.Polygon([(X(a), Y(y1)), (X(b), Y(y1)), (X(b), Y(y0 + 9)), (X((a + b) / 2), Y(y0)), (X(a), Y(y0 + 9))])

ups = [arched(a, b, y0, y1) for y0, y1, xs in ((15, 103, ((190, 245), (298, 353), (405, 458))), (188, 291, ((193, 248), (299, 354), (409, 465))))
       for a, b in xs] + [arched(194, 257, 381, 500), arched(299, 363, 377, 496), arched(408, 474, 369, 462)]
h.face(C, head, H, ups)
for w in ups:
    sash(h, [w], C, 2, 1, "green", "stone")
    f.relief("grey", w.buffer(.1, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, w.bounds[3] - .25, W, 99)), 0, .04)
for x, y in ((270, 148), (377, 143), (275, 340), (387, 330), (500, 322)):
    f.relief("grey", s.Point(X(x), Y(y)).buffer(.13, quad_segs=2), .02, .04)
h.parapet(C, H)
d1 = s.box(X(202), .02, X(255), Y(600))
win = s.box(X(273), .95, X(440), Y(598))
d2 = s.box(X(450), .25, X(506), Y(592))
h.face("dark", DEEP, head, [d1, win, d2])
h.door(d1, "dark", "dark", .45, frame="iron")
h.door(d2, "dark", "dark", .4, glazed=True, frame="iron")
h.shopwin(win, "dark", 3, "iron")
for a, b in ((276, 352), (360, 436)):
    p = s.box(X(a), .2, X(b), .75)
    f.relief("iron", p.difference(p.buffer(-.06, join_style="mitre")), .02, .02, "none")
board(h, "dark", .02, W - .02, Y(575), Y(505), "BLEECKER", "sash", .1, .6)
f.beam("iron", (X(388), Y(478)), (X(388), Y(420)), .05, .05, .12)
f.beam("iron", (X(388), Y(420)), (X(413), Y(402)), .05, .05, .12)
h.counter(X(390), X(435), "stone", "wood", -1.9)
room(h, X(276), X(436), 3, (1.8,), 2)
h.chimneys(C, H)
h.save()
