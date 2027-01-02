from block import *

C, IN, D = "stucco", "stucco:in", "sash:dark"
h = Block("103", BASE | {C: (0xd9d3c4, 0, .85), IN: (0xd9a868, 0, .8), D: (0x222326, 0, .55), "wood": (0x7a5234, 0, .7),
                         "red": (0xa83a30, 0, .6), "green": (0x5c7a38, 0, .7), "lamp": (0xffd080, 0, .4)},
          [(110, 290, 664, 172)], 11.9)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
h.body(C, Y(515), inner=IN, floor="wood")
ws = [h.rect(a, b, y0, y1) for y0, y1 in ((432, 507), (315, 382), (217, 258)) for a, b in ((145, 181), (222, 256))]
win = s.box(X(131), Y(634), X(232), Y(560))
door = s.box(X(236), .05, X(270), Y(562))
h.face(C, DEEP, H, ws + [win, door])
for w in ws:
    h.win(w, C, 3, 4 if w.bounds[3] - w.bounds[1] > 1.2 else 2, -.16, "stone")
    h.lintel(C, w, .16, .05, .08)
f.box("stone", 0, W, H - .18, H - .08, 0, .07)
h.parapet(C, H)
f.box("iron", X(117), X(122), Y(500), Y(190), 0, .08)
f.box("iron", X(115), X(133), Y(195), Y(181), 0, .12)
h.face(D, 0, Y(555), [win, door], .03)
h.win(win, D, 3, 1, -.1, None, "sash", False, "clear")
h.door(door, D, "sash", .3, -.2, True)
f.box(D, X(110), W, Y(558), Y(515), 0, .11)
House.sign(h, "OLIVES MEZE", X(138), X(280), Y(542), Y(522), .11, "sash", .13)
for a, b in ((134, 164), (168, 198), (202, 230)):
    f.box("wood", X(a), X(b), Y(655), Y(636), .03, .05)
f.box("sash", X(280), X(293), Y(607), Y(590), .03, .06)
h.counter(.5, 2.2, d=-1.8)
h.goods(.4, 3.4, (1.5, 2.0), ("red", "green", "wood"), 7)
h.cafe(1.2, -.8)
h.lights(.3, W - .3, Y(515) - .15)
h.save()
