from mine_h7 import *
h = start("146", {"brick": (0x5c3a30, 0, .9), "orange": (0xa85636, 0, .9), "blue": (0x173a9c, 0, .6), "gold": (0xe6d08c, .2, .5)}, (183, 336, 697, 312), 12.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = Y(575)
h.shell(B, head, H, floor="wood")
ups = []
for y0, y1, dx in ((363, 402, 6), (438, 488, 3), (520, 569, 0)):
    ups += h.wins([(a + dx, b + dx) for a, b in ((198, 227), (238, 267), (278, 308))], y0, y1)
h.face(B, head, H, ups)
for w in ups:
    sash(h, [w], B, 3, 2, sill="stone")
    h.lintel("orange", w, .25, .02, .05)
h.parapet(B, H, "iron")
a = s.box(X(190), .02, X(214), Y(620))
win = s.box(X(220), .9, X(280), Y(620))
b = s.box(X(287), .02, X(318), Y(620))
h.face("blue", DEEP, head, [a, win, b])
h.door(a, "blue", "blue", .4, glazed=True, frame="blue")
h.door(b, "blue", "blue", .4, glazed=True, frame="blue")
h.shopwin(win, "blue", 4, "blue", 2)
board(h, "blue", .02, W - .02, Y(605), Y(576), "ADMIRAL DUNCAN", "gold", .1, .5)
f.cornice("blue", 0, W, Y(576), Y(570), .14, ends=False)
f.box("sash", .05, W - .05, Y(616), Y(608), 0, .13)
for x in (.12, W - .12):
    f.box("blue", x - .11, x + .11, 0, Y(605), 0, .08, (0, 4))
# The flag pole and the bare bracket of the hanging sign.
f.beam("iron", (X(312), Y(568)), (X(312), Y(468)), .05, .05, .12)
f.box("iron", X(259), X(262), Y(530), Y(526), 0, .14)
h.counter(X(222), X(278), "wood", "dark", -1.9)
room(h, X(218), X(282), 6, (1.5, 2.0), 1)
h.chimneys(B, H)
h.save()
