from q_h2 import *
P, G, K = "stucco", "stone:granite", "iron:black"
h = blk("32", [(113, 421, 860, 145)], {P: (0xdedcd6, 0, .85), G: (0x6d7072, 0, .6), "stone:board": (0xb9b7b0, 0, .8), "stone:letters": (0x4a4a4a, 0, .8), K: (0x1b1c1e, .2, .6)}, 14.2)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(560)
h.body(P, head, inner="stucco:in", floor="wood")
wins = [px(h, 182, 345, a, b) for a, b in ((228, 318), (382, 473))]
h.face(P, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, P, 3, 1, -.12, None)
    f.box("stone:board", x0 - .15, x1 + .15, y0 - .18, y0, -.05, .11)
h.parapet(P, H, K)
# glass rail and the set-back top storey
f.relief("glass", px(h, 125, 415, 115, 142), -.3, -.3, "none")
board(h, "sash", 125, 415, 113, 116, -.28, -.33)
h.prism(P, h.slab(1.6, 7), H - .35, H + 1.5, "slate")
h.prism("slate", h.slab(1.3, 7), H + 1.5, H + 1.75)
for a in (170, 260, 350):
    board(h, "glass", a, a + 45, 88, 140, -1.46, -1.52)
# the carved name
board(h, K, 113, 421, 475, 490, .13)
board(h, "stone:board", 115, 419, 490, 545, .04)
word(h, "V FALBER & SONS", 135, 398, 502, 536, .04, "stone:letters", .1)
# shop: granite frame, transom glass, board, doors
top = px(h, 150, 388, 570, 645)
stair, win, door = door_box(h, 157, 207, 703), px(h, 218, 298, 703, 855), door_box(h, 305, 368, 703)
h.face(K, DEEP, head, [top, stair, win, door])
h.win(top, K, 3, 1, -.28, None, K)
h.door(stair, K, K, .2, -.3, True, K)
h.shopwin(win, K, 1, K)
f.reveal(K, door, -.35, 0)
f.box(K, X(305), X(309), .05, Y(703), -.9, -.35)
for a, b in ((113, 138), (397, 421)):
    board(h, G, a, b, 545, 860, .08)
board(h, G, 138, 397, 545, 562, .08)
board(h, K, 138, 397, 647, 698, .1)
word(h, "REIGN", 200, 320, 650, 678, .1, thick=.2)
word(h, "WEAR", 325, 370, 660, 674, .1) if False else None
word(h, "OUTFITTERS TO THE INDEPENDENT", 195, 325, 684, 694, .1, thick=.12) if False else None
h.goods(X(220), X(390), (1.9,), ("sash", "wood", "iron"), 5)
h.lights(X(220), X(390), 2.4, -.8, 3)
for c in (238, 262, 345):
    f.box("iron", X(c) - .02, X(c) + .02, .04, 1.5, -.6, -.56, (0, 1))
    f.box("stone:board", X(c) - .18, X(c) + .18, .8, 1.45, -.66, -.52)
for k in range(5):
    f.box("stone:board" if k % 2 else "wood", X(310) + k * .2, X(310) + k * .2 + .14, .9, 1.7, -2.2, -2.0)
h.save()
