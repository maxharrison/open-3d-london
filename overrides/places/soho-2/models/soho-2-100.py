from util_h6 import *

C, D = "stucco", "sash:dark"
h = start("100", {C: (0xa9abb0, 0, .85), D: (0x33353a, 0, .6), "wood": (0x55585e, 0, .7), "stucco:in": (0x8a8478, 0, .9)}, [(108, 422)], 10.3)
f, X, H = h.f, h.X, h.H
h.body(C, 2.7, inner="stucco:in")
W = lambda *a: W_(h, *a)
ups = [W(140, 172, 4.2, 5.9), W(295, 380, 4.2, 6.1), W(140, 172, 7.75, 9.25), W(300, 385, 7.7, 9.45)]
mid = [W(213, 264, 3.35, 5.45), W(217, 268, 7.0, 9.1)]
doors = [W(133, 168, .05, 2.4), W(348, 390, .05, 2.4)]
way = W(202, 236, .05, 2.15)
little = W(283, 307, 1.5, 2.3)
h.face(C, DEEP, H, ups + mid + doors + [way, little])
for w, c in zip(ups, (1, 3, 1, 3)):
    h.win(w, C, c, 2, -.16, D, D)
    h.lintel(D, w, .2, .03, .04)
h.door(mid[0], C, D, 0, -.16, True, D)
h.win(mid[1], C, 2, 1, -.16, D, D)
h.lintel(D, mid[0], .22, .03, .04); h.lintel(D, mid[1], .22, .03, .04)
f.box("wood", mid[1].bounds[0], mid[1].bounds[2], 7.0, 7.7, -.12, -.06)
for w in doors:
    h.door(w, C, "iron", .45, -.18, False, D)
h.door(way, C, "iron", 0, -.28, False, C)
h.win(little, C, 2, 3, -.12, None, D)
# Pipes along the top and down the wall.
for a, b, y0, y1 in ((150, 420, 10.0, 10.12), (180, 262, 9.15, 9.27), (180, 189, 2.1, 9.2), (260, 270, 9.2, 10.05), (108, 180, 3.25, 3.31), (180, 395, 2.95, 3.01)):
    f.box(D, X(a), X(b), y0, y1, 0, .09)
f.box(D, X(380), X(398), 2.9, 3.4, 0, .12)
h.parapet(C, H, C)
h.save()
