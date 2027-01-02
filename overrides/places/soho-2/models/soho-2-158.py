from mine_h8 import *

B, T, F = "brick", "brick:tile", "sash:frame"
h = Block("158", BASE | {B: (0xa25a3c, 0, .9), T: (0x17191d, .2, .25), F: (0x4d4f4a, 0, .5), "stone:lead": (0x74757a, .1, .7), "in": (0x8a8478, 0, .9)},
          [(85, 1052, 710, 135)], 11.2)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(415)
h.body(B, head)
gw = [R(h, 140, 196, 478, 672), R(h, 270, 362, 485, 660), R(h, 660, 750, 505, 690), R(h, 895, 955, 515, 708)]
door = R(h, 434, 570, 505, 680)
one = [R(h, 152, 212, 308, 405), R(h, 298, 376, 318, 412), R(h, 470, 566, 312, 415), R(h, 678, 750, 322, 425), R(h, 905, 955, 325, 430)]
logg = [R(h, 165, 218, 172, 240), R(h, 297, 386, 168, 240), R(h, 685, 792, 166, 240), R(h, 912, 975, 165, 238)]
mid = R(h, 482, 578, 186, 228)
h.face(B, head, H, one + logg + [mid])
for w in one:
    h.win(w, B, 4, 3, -.22, None, F)
for w in logg:
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.4, 0)
    f.relief("iron", w, -.4, -.4, "none")
    f.box(F, x0, x1, y0, y0 + .4, -.38, -.34)
    f.box(B, x0 - .08, x1 + .08, y0 - .1, y0, -.02, .08)
h.win(mid, B, 3, 1, -.18, B, F)
h.face(T, DEEP, head, gw + [door], .03)
for w in gw:
    h.win(w, T, 3, 5, -.16, None, F)
h.win(door, T, 4, 5, -.16, None, F)
f.box("stone", X(434), X(570), 0, .07, -.16, .08)
for a, b in ((75, 135), (190, 262), (366, 677), (785, 915), (1000, 1055)):
    for py in (418, 434, 450):
        f.box(T, max(0, X(a)), min(W, X(b)), Y(py) - .1, Y(py) + .06, .03, .14)
for a, b in ((85, 140), (215, 298), (388, 465), (575, 680), (795, 905), (975, 1052)):
    f.box(B, max(0, X(a)), min(W, X(b)), Y(405), H - .25, 0, .08)
for a, b in ((85, 165), (215, 297), (386, 685), (792, 912), (975, 1052)):
    f.box("stone:lead", max(0, X(a)), min(W, X(b)), H - .25, H, -.1, .14)
f.box("iron", X(232), X(242), Y(540), H, .14, .24)
f.beam("iron", (X(237), Y(540)), (X(180), Y(585)), .12, .12, .18)
roof_edge(h, B, H, "iron")
h.chimneys(B, H)
h.save()
