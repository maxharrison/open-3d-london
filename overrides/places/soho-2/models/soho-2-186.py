from h9_h9 import *
B, M, K = "brick", "sash:maroon", "iron"
h, head = start("186", {B: (0x6e5a42, 0, .9), M: (0x4a1c20, 0, .5), "gold": (0xd8bc62, .3, .4), "red": (0xb8402c, 0, .6),
                        "green": (0x3c7a54, 0, .6), "blue": (0x3a5c94, 0, .6)}, (145, 430, 725, 12), B, 576)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
top = wins(h, [(210, 266), (324, 381)], 80, 162)
mid = wins(h, [(208, 264), (321, 378)], 227, 320)
low = wins(h, [(206, 260), (319, 375)], 397, 516)
h.face(B, Y(525), H, top + mid + low)
for w in top + mid:
    h.win(w, B, 3, 4)
for w in low:
    h.win(w, B, 3, 5)
for w in top + mid + low:
    f.box("sash", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[3], w.bounds[3] + .05, 0, .03, (4,))
arches(h, "brick:dark" if False else "wood", top + mid + low, .16)
h.parapet(B, H)
win, door = R(h, 182, 320, 579, 690), R(h, 343, 385, 582, 718)
h.face(M, DEEP, Y(525), [win, door])
h.shopwin(win, M, 3, M)
h.door(door, M, M, .55, -.22, True, M)
f.box(M, X(150), X(346), Y(572), Y(538), 0, .07)
h.sign("MINALIMA", X(178), X(318), Y(566), Y(545), .075, "gold", .19)
f.box(M, X(354), X(416), Y(572), Y(541), 0, .06)
for a in (145, 168, 328, 410):
    f.box(M, X(a), X(a + 14), 0, Y(540), 0, .06, (0, 4))
    f.box(M, X(a - 2), X(a + 16), Y(540), Y(520), 0, .12, (4,))
f.cornice(M, 0, W, Y(532), Y(520), .14, ends=False)
for a in (196, 246, 296, 380):
    f.lathe("iron", X(a), .12, [(.02, Y(531)), (.08, Y(543)), (.03, Y(545))], 6)
h.goods(X(185), X(320), (.9, 1.35, 1.8), ("red", "gold", "green", "blue", "sash"), 7, -1.0, .24)
f.box("wood", X(182), X(320), .04, Y(690), -.75, -.2, (0,))
h.goods(.4, W - .4, (1.5, 2.1), ("red", "green", "blue"), 8)
h.lights(.3, W - .3, head - .2)
h.save()
