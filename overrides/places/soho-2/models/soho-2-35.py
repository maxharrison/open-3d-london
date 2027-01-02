from q_h2 import *
B, P, K = "brick", "stucco", "iron:black"
h = blk("35", [(91, 422, 865, 115)], {B: (0x7b6247, 0, .9), P: (0xe4e0d6, 0, .8), K: (0x26282a, .2, .6), "stone:dark": (0x5a5550, 0, .8)}, 14.9)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(640)
h.body(B, head, inner="stucco:in", floor="wood")
wins = [px(h, a, b, c, d) for c, d in ((172, 262), (340, 440), (522, 627)) for a, b in ((129, 187), (226, 283), (325, 381))]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 2, 2, -.14, "stone:dark")
    x0, y0, x1, y1 = w.bounds
    f.relief(P, s.Polygon([(x0 - .06, y1), (x1 + .06, y1), (x1 + .17, y1 + .36), (x0 - .17, y1 + .36)]), 0, .04)
    if y1 < 10.5:
        c = (x0 + x1) / 2
        f.box(P, c - .07, c + .07, y1 + .02, y1 + .44, .04, .07, (4,))
h.parapet(B, H, "stone:dark")
board(h, "slate", 170, 320, 87, 113, -.8, -1.4)
board(h, P, 392, 430, 590, 617, .13)
f.box("iron", X(424), X(429), 0, Y(130), 0, .1, (4,))
# the open front, set back
hole = s.box(X(108), .02, X(398), Y(696))
h.face(K, DEEP, head, [hole], .02)
f.reveal(K, hole, -.9, .02)
w1, door, w2 = s.box(X(163), .5, X(262), Y(715)), s.box(X(266), .04, X(325), Y(715)), s.box(X(330), .5, X(358), Y(715))
flat = s.box(X(112), .04, X(150), Y(715))
f.relief(K, hole.difference(s.union_all([w1, door, w2, flat])), -.9, -.9, "none")
for w in (w1, w2):
    f.relief("clear", w, -.9, -.9, "none")
    f.relief("wood", w.difference(w.buffer(-.06, join_style="mitre")), -.9, -.87, "holes")
f.relief("clear", door, -.9, -.9, "none")
f.relief(K, door.difference(door.buffer(-.1, join_style="mitre")), -.9, -.85, "holes")
f.relief(K, flat, -.93, -.93, "none")
board(h, K, 322, 329, 745, 865, -.3, -.9)
# checked floor and the tables out front
for i in range(12):
    for j in range(3):
        if (i + j) % 2:
            a = X(108) + i * (X(398) - X(108)) / 12
            f.box("sash", a, a + (X(398) - X(108)) / 12, .01, .03, -.9 + j * .28, -.62 + j * .28, (0, 2, 3, 4, 5))
for a in (197, 262, 372):
    f.box("sash", X(a - 22), X(a + 22), .72, .76, -.55, -.15)
    f.box("iron", X(a) - .03, X(a) + .03, .03, .72, -.38, -.32, (0, 1))
board(h, "sash", 374, 398, 766, 790, -.86, -.9)
board(h, K, 91, 420, 645, 697, .1)
board(h, K, 91, 420, 636, 645, .14)
word(h, "THE", 175, 192, 668, 678, .1, thick=.16) if False else None
word(h, "THE SOHOSOCIAL", 172, 345, 659, 682, .1, thick=.22)
h.goods(X(165), X(355), (1.8,), ("sash", "wood", "iron"), 5)
h.lights(X(150), X(370), 2.4, -1.2, 3)
h.cafe(X(205), -1.6)
h.save()
