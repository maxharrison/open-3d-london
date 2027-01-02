from util_h6 import *

P, T, D, C = "stone:port", "brick:salmon", "sash:dark", "stucco"
h = start("103", {P: (0xcdc9bd, 0, .85), T: (0xb58a72, 0, .85), D: (0x2a2e30, .2, .5), C: (0xdedcd4, 0, .85),
                  "sash:rust": (0x7d5c4e, 0, .6), "wood": (0x8a6a48, 0, .7), "stucco:in": (0x3c443e, 0, .9)}, [(38, 1381), (160, 1285)], 17.8)
h.j["roofs"][-1]["height"] = 11.9
h.keep = (T,)
H = h.H
h.body(P, 4.0, inner="stucco:in")
f, X = h.f, h.X
W = lambda *a: W_(h, *a)
bays = [(135, 353), (455, 690), (795, 1042)]
shops = [W(115, 365, .15, 3.95), W(430, 700, .15, 3.95), W(761, 1052, .15, 3.95)]
door = W(1203, 1318, .05, 3.7)
first = [W(119, 365, 5.05, 7.25), W(433, 704, 5.05, 7.25), W(766, 1057, 5.05, 7.25), W(1200, 1312, 5.0, 7.2)]
h.face(P, DEEP, H, shops + [door] + first)
for i, w in enumerate(first):
    h.win(w, P, 6 if i < 3 else 3, 3, -.22, P, D)
for w in shops:
    x0, _, x1, _ = w.bounds
    h.win(w, P, 3, 1, -.25, None, D, False, "clear")
    f.box(D, x0, x1, 2.95, 3.95, -.25, -.2)
    for k in range(2):
        f.box("iron", x0, x1, 3.15 + k * .25, 3.2 + k * .25, -.2, -.18, (0, 1, 3, 4, 5))
h.door(door, P, "iron", .6, -.6, True, D)
for a, b in bays + [(1228, 1335)]:
    for y0, y1 in ((8.65, 10.55), (11.95, 13.95), (15.4, 17.3)):
        flat(h, W(a, b, y0, y1), 3 if b - a > 150 else 2, 3, wood="sash:rust")
        f.box(P, X(a) - .05, X(b) + .05, y1, y1 + .1, 0, .06, (4,))
    for y0, y1 in ((10.65, 11.85), (14.1, 15.25)):
        f.box(T, X(a) - .08, X(b) + .08, y0, y1, 0, .03, (4,))
# Piers of the upper floors and the cornice over the base.
for a, b in ((38, 128), (362, 447), (698, 787), (1050, 1220), (1345, 1381)):
    f.box(C, X(a), X(b), 8.6, H, 0, .12, (4,))
f.box(P, 0, h.W, 8.25, 8.55, 0, .14, (4,))
h.sign("TECHNICOLOR", X(510), X(618), 4.45, 4.75, .02, "iron", .13)
h.sign("CREATIVE STUDIOS", X(483), X(645), 4.05, 4.28, .02, "iron", .14)
h.sign("127-133", X(1230), X(1312), 4.15, 4.5, .02, "iron", .14)
f.box(P, X(1178), X(1345), 4.65, 4.85, 0, .14, (4,))
for c in (X(1140), X(1360)):
    f.box(D, c - .3, c + .3, 2.65, 3.6, 0, .03, (4,))
h.parapet(P, H)
# The back on Duck Lane, painted white, its pavement lower than Wardour Street's.
h.H = 12.8
h.use(1)
h.H = H
f, X = h.f, h.X
o = 23.63 - 24.82
W = lambda a, b, y0, y1: W_(h, a, b, y0 + o, y1 + o)
cols = [(215, 372), (420, 598), (660, 872), (945, 1135)]
ups = [W(a, b, y0, y1) for a, b in cols for y0, y1 in ((5.9, 8.2), (9.25, 11.25))]
low = [W(262, 375, 2.0, 4.5), W(418, 610, 2.1, 4.7), W(660, 888, 2.0, 4.9), W(955, 1045, 2.1, 5.0)]
shut = W(1080, 1170, .05, 4.9)
h.face(C, DEEP, 11.9 + .0, ups + low + [shut])
for w in ups + low:
    h.win(w, C, 4 if w.bounds[2] - w.bounds[0] > 2 else 2, 3, -.18, "stone", D)
h.door(shut, C, "sash:rust" if False else P, 0, -.2, False, C)
for a, b in ((262, 378), (423, 470), (500, 615), (665, 815), (962, 1053)):
    f.box(D, X(a), X(b), .3 + o, .9 + o, 0, .03, (4,))
f.box("stone", 0, h.W, 11.9, 12.0, -.4, .06)
h.use(0)
h.goods(2, 8, (1.4,), (D, "sash"), 6)
h.save()
