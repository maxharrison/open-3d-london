from block import *

C, G, D, IN = "stucco", "stucco:grey", "sash:dark", "stucco:in"
h = Block("93", BASE | {C: (0xd8d0bc, 0, .85), G: (0x626a70, 0, .8), D: (0x1e1f22, 0, .6), IN: (0x8c5c44, 0, .8),
                        "wood": (0x6e4428, 0, .7), "lamp": (0xffb860, 0, .4), "sash:purple": (0x7040a8, 0, .6),
                        "sash:blue": (0x3c68d8, 0, .5)}, [(172, 495, 750, 85)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(85)
head = Y(595)
h.shell(C, head, H, inner=IN, floor="wood")
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((150, 218), (286, 353)) for a, b in ((218, 261), (307, 349), (396, 440))]
h.face(C, Y(383), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 2, 1, -.14, C)
    # One casement stands open.
    f.box("sash", x0 + .05, x0 + .09, y0 + .05, y1 - .05, -.12, .12)
    f.box(C, x0 - .08, x1 + .08, y1, y1 + .09, 0, .05, (4,))
f.box(C, 0, W, Y(270), Y(264), 0, .04)
f.box(C, 0, W, Y(135), Y(128), 0, .07)
f.cornice(C, 0, W, Y(122), Y(92), .15, ends=False)
for a in (190, 278, 368, 460):
    f.box(C, X(a), X(a + 16), Y(160), Y(135), 0, .06, (4,))
h.parapet(C, H, C)
glaze = s.box(X(184), Y(563), X(475), Y(425))
h.face(G, Y(595), Y(383), [glaze], .04)
f.reveal(G, glaze, -.1, .04)
f.relief("glass", glaze, -.1, -.1, "none")
for a in (282, 378):
    f.box(G, X(a) - .03, X(a) + .03, Y(563), Y(425), -.1, -.04, (0, 1, 4))
f.box(G, 0, W, Y(418), Y(383), .04, .12)
for a in (174, 478):
    f.box(G, X(a), min(X(a + 17), W), Y(600), Y(365), .04, .13, (4,))
f.box("sash:purple", X(195), X(212), Y(540), Y(436), -.09, -.08)
h.sign("WORLD CUP", X(197), X(210), Y(530), Y(440), -.07) if False else None
f.box(D, 0, W, Y(595), Y(565), 0, .13)
House.sign(h, "30 DEAN STREET BAR & CLUB", X(190), X(488), Y(592), Y(568), .133, "sash", .17)
f.box("sash:blue", X(215), X(330), Y(606), Y(600), .05, .1)
win = s.box(X(182), .5, X(335), Y(615))
door = s.box(X(340), .05, X(405), Y(612))
side = s.box(X(418), .05, X(468), Y(628))
h.face(D, DEEP, head, [win, door, side], .02)
h.win(win, D, 3, 1, -.14, None, D, False, "clear")
f.reveal(D, door, -.3, .02)
h.door(side, D, G, .35, -.2, False, D)
f.box("sash:purple", X(192), X(228), Y(655), Y(632), -.2, -.18)
f.box("sash", X(420), X(462), .2, 1.1, .03, .07)
f.box(D, X(424), X(458), .35, .95, .07, .08)
h.goods(1.0, 4.6, (1.2, 1.7), ("sash", "wood", "sash:blue"), 7)
f.box("wood", 1.0, 3.2, .04, 1.05, -1.9, -1.5, (0,))
h.table(1.8, -.8)
h.chimneys(C, H)
h.save()
