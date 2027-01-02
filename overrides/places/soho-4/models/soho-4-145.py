from util_h7 import *

B, D, IN = "brick", "sash:dark", "stucco:in"
h = Block("145", BASE | {B: (0x2c2d30, 0, .85), "brick:dark": (0x1c1d1f, 0, .9), IN: (0xe8e4d8, 0, .8), D: (0x17181a, .2, .5),
                         "wood": (0xa87844, 0, .6), "sash:frost": (0xbcc8c6, 0, .3), "lamp": (0xffc868, 0, .4)},
          [(148, 487, 1220, 412)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
K = "brick:dark"
head = Y(1075)
h.body(B, head, inner=IN, floor="wood")
small = [(h.rect(a, b, y0, y1), 2) for y0, y1 in ((500, 558), (617, 689), (734, 811)) for a, b in ((196, 240), (293, 338), (390, 434))]
big = [(h.rect(a, b, y0, y1), n) for y0, y1 in ((865, 917), (966, 1040)) for a, b, n in ((191, 243, 2), (275, 354, 3), (385, 436, 2))]
door = s.box(X(383), .05, X(434), Y(1097))
left = s.box(X(196), .2, X(240), Y(1097))
mid = s.box(X(272), .15, X(354), Y(1105))
h.face(B, DEEP, H, [w for w, _ in small + big] + [door, left, mid])
for w, n in small:
    x0, y0, x1, y1 = w.bounds
    f.reveal(K, w, -.22, 0)
    f.relief("glass", w, -.22, -.22, "none")
    f.box(D, x0, x1, y1 - .45, y1, -.22, -.14, (4, 3, 5))
    f.relief(D, w.difference(w.buffer(-.06, join_style="mitre")), -.19, -.19, "none")
    f.relief(D, s.box((x0 + x1) / 2 - .035, y0, (x0 + x1) / 2 + .035, y1), -.19, -.19, "none")
for w, n in big:
    h.win(w, K, n, 1, -.2, None, D, False)
    x0, y0, x1, y1 = w.bounds
    f.box(K, x0, x1, y1 - .4, y1 - .33, -.2, -.15, (4, 3, 5))
for a, b in ((202, 234), (299, 332), (396, 428)):
    for py in (700, 822):
        f.box(K, X(a), X(b), Y(py + 18), Y(py), 0, .025, (4,))
# Carved panels between the two lower floors.
for a, b in ((191, 243), (275, 354), (385, 436)):
    f.box(K, X(a), X(b), Y(962), Y(921), 0, .012, (4,))
    for k in range(3):
        f.box(B, X(a + 8 + k * 7), X(b - 8 - k * 7), Y(952 - k * 9), Y(948 - k * 9), .012, .045, (4,))
for py in (478, 610):
    f.box(K, 0, W, Y(py), Y(py - 10), 0, .09, (4,))
h.parapet(B, H, K)
# The glazed lantern on the roof.
f.box("sash:frost", X(266), X(364), H, H + .55, -.7, -.35)
for a in range(266, 365, 19):
    f.box("sash", X(a) - .03, X(a) + .03, H, H + .75, -.35, -.3)
f.box("sash", X(266), X(364), H + .55, H + .62, -.75, -.3)
h.door(door, B, "wood", .45, glazed=True, frame=D)
h.door(left, B, "sash:frost", .45, glazed=True, frame=D)
h.win(mid, K, 1, 1, -.16, None, D, False, "sash:frost")
for a in (165, 255, 370, 462):
    f.box("slate", X(a) - .06, X(a) + .06, Y(1165), Y(1130), 0, .1)
    f.box("lamp", X(a) - .04, X(a) + .04, Y(1130), Y(1127), .02, .08)
h.sign("8", X(398), X(418), Y(1112), Y(1100), -.12, "sash", .17)
f.box("sash", .05, .11, Y(1090), Y(1060), .05, .14)
h.goods(1.0, 6.0, (1.4,), ("sash", "wood", "sash:frost"), 6)
h.counter(4.8, 6.6, "stone", "wood")
h.lights(.8, 6.2, 2.5, -.8, 4)
h.save()
