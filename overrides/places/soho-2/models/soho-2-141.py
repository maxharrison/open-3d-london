from block import *

B, K, IN = "brick", "brick:dark", "stucco:in"
D = "sash:dark"
h = Block("141", BASE | {B: (0x644838, 0, .9), K: (0x50392e, 0, .9), IN: (0x6a6058, 0, .8), D: (0x232426, .2, .5), "wood": (0x5a4234, 0, .7),
                         "sash:red": (0xa8302a, 0, .6)}, [(95, 710, 765, 90)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(565)
h.body(B, head, inner=IN)
wide = [h.rect(192, 320, 172, 270), h.rect(378, 518, 153, 262), h.rect(186, 314, 368, 468), h.rect(377, 520, 362, 462)]
narrow = [h.rect(612, 668, 156, 252), h.rect(620, 676, 355, 463)]
gate = s.box(X(178), .02, X(522), Y(600))
side = s.box(X(614), .04, X(688), Y(585))
h.face(B, DEEP, H, wide + narrow + [gate, side])
for k, w in enumerate(wide):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 4 if k < 2 else 9, 1 if k < 2 else 5, -.28, None, D)
    if k >= 2:
        for c in (1, 2):
            q = x0 + c * (x1 - x0) / 3
            f.box(D, q - .045, q + .045, y0, y1, -.28, -.22, (0, 1, 4))
    f.box(D, x0, x1, y1 - .22, y1, -.28, -.02, (4,))
    f.box(K, x0, x1, y0 - .08, y0, -.05, .04, (4,))
for w in narrow:
    h.win(w, B, 1, 2, -.2, K, D)
x0, y0, x1, y1 = wide[2].bounds
f.box(D, x1 - .5, x1 - .42, y0, y1, -.2, .15)
# The part that stands forward above the ground floor, and its piers.
for a, b in ((95, 185), (322, 374), (522, 585)):
    f.box(B, X(a), X(b), Y(545), Y(110), 0, .09, (0, 4))
f.box(B, 0, X(585), Y(545), Y(480), 0, .09, (4,))
f.box(K, 0, X(585), Y(550), Y(540), 0, .13)
h.parapet(B, H, K)
# Ground floor: the gate with its door, a brick infill and the side door.
x0, y0, x1, y1 = gate.bounds
f.reveal(B, gate, -.4, 0)
f.relief(D, s.box(x0, y0, X(330), y1), -.4, -.4, "none")
f.box(B, X(372), x1, 0, Y(600) - .35, -.4, -.12, (0,))
f.box(D, X(372), x1, Y(600) - .35, y1, -.4, -.15, (4,))
f.box("sash", X(330), X(372), 0, Y(622), -.4, -.35, (0, 4))
f.box("sash:red", X(346), X(360), Y(678), Y(660), -.35, -.34)
f.box(D, x0 - .05, x1 + .05, y1, y1 + .18, 0, .1, (4,))
for a in (215, 260, 292):
    f.box("iron", X(a), X(a) + .05, .02, y1, -.4, -.37, (0, 1, 4))
h.door(side, B, "wood", 0, -.15, False, D)
f.box("sash", X(648), X(664), Y(698), Y(662), -.15, -.08)
for px, py in ((115, 570), (700, 560)):
    f.box("sash", X(px), X(px) + .2, Y(py), Y(py) + .16, 0, .14)
f.box("sash", X(558), X(580), Y(680), Y(664), 0, .03)
f.box(D, X(586), X(601), Y(682), Y(660), 0, .1)
h.chimneys(B, H)
h.save()
