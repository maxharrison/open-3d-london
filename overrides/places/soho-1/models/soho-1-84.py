from more_r3 import *

T, C, O = "sash:timber", "stucco", "wood"
h = K("84", BASE | {T: (0x25262a, 0, .6), C: (0xe6e0dc, 0, .85), O: (0x5a3a24, 0, .6), "gold": (0xd9ab4c, .2, .4), "red": (0xa8242a, 0, .6),
                    "brick": (0x7d4638, 0, .9), "lamp": (0xffc060, 0, .4)}, [(150, 610, 750, 195)], 10.82)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(560), Y(514)
h.j["roofs"][1]["height"] = head + .02
h.body("brick", head)
eave = Y(122)
blocks = ((183, 346, 250, (230, 300)), (413, 586, 500, (458, 532)))
wins = [h.rect(a, b, p, q) for *_, (a, b) in blocks for p, q in ((412, 492), (265, 343))]
mid = [h.rect(345, 416, p, q) for p, q in ((407, 490), (262, 340))]
h.face(T, top, H, wins + mid)
h.glaze(wins, T, 3, 2, None, wood=T)
h.glaze(mid, T, 3, 2, None, wood=T, d=-.08)
for w in wins + mid:
    f.box(T, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .12, w.bounds[1], 0, .12, (4,))
P = lambda a, b, p, q, cut=.1: h.flat(C, [h.octagon(X(a), X(b), Y(q), Y(p), cut)], .025)
for a, b, c, (wa, wb) in blocks:
    top_ = h.rect(wa, wb, 132, 190)
    h.face(T, H, eave, [top_], 0, X(a), X(b))
    f.box(T, X(a), X(b), H - .35, eave, -9, -.44, (0, 2))
    h.win(top_, T, 3, 2, sill=None, wood=T)
    h.roofgable(T, X(a), X(b), eave, Y(4) - eave, -9, T, .3, .3, .5)
    for p, q in ((412, 490), (355, 400), (262, 345), (208, 250), (126, 192)):
        P(a + 9, wa - 17, p, q)
        P(wb + 10, b - 15, p, q)
    for k, (p, q) in zip((-1, 0, 1), ((80, 114), (57, 114), (80, 114))):
        P(c + k * 29 - 11, c + k * 29 + 11, p, q, .12)
    # Two lozenges under each window.
    for p, q in ((355, 402), (208, 250)):
        x0, x1, y0, y1 = X(wa - 6), X(wb + 6), Y(q), Y(p)
        h.flat(C, [s.box(x0, y0, x1, y1)], .02)
        for k in (0, 1):
            u, v, w_ = x0 + (x1 - x0) * (k + .5) / 2, (y0 + y1) / 2, (x1 - x0) / 4
            for sx in (-1, 1):
                for sy in (-1, 1):
                    line(f, T, (u + sx * w_, v), (u, v + sy * (y1 - y0) / 2), .1, .03)
                    line(f, T, (u + sx * w_, v + sy * (y1 - y0) / 2), (u + sx * w_ * .45, v + sy * (y1 - y0) * .22), .09, .03)
        h.flat(T, [s.box((x0 + x1) / 2 - .05, y0, (x0 + x1) / 2 + .05, y1)], .03)
# Crosses below the middle windows, and the narrow strips at the ends.
x0, x1, y0, y1 = X(345), X(416), Y(402), Y(355)
h.flat(C, [s.box(x0, y0, x1, y1)], .02)
for k in (0, 1):
    a, b = x0 + k * (x1 - x0) / 2, x0 + (k + 1) * (x1 - x0) / 2
    line(f, T, (a, y0), (b, y1), .1, .03)
    line(f, T, (a, y1), (b, y0), .1, .03)
h.flat(T, [s.box((x0 + x1) / 2 - .05, y0, (x0 + x1) / 2 + .05, y1)], .03)
for a, b in ((166, 180), (590, 603)):
    for p, q in ((275, 335), (345, 400), (410, 485)):
        P(a, b, p, q, .05)
f.box("brick", 0, X(156), top, H, 0, .03, (4,))
# Moulded beams between the floors, and small roofs on brackets beside the gables.
for py, out in ((350, .1), (405, .1), (256, .1), (203, .1)):
    h.band(T, py, .13, out)
for a, b in ((150, 212), (306, 444), (552, 610)):
    h.slope(T, X(a), X(b), Y(198), Y(212), .75, .2)
for p in (168, 328, 434, 594):
    f.box(T, X(p) - .09, X(p) + .09, Y(268), Y(222), 0, .32, (4,))
    f.box(T, X(p) - .06, X(p) + .06, Y(480), Y(268), 0, .1, (0, 1, 4))
h.chimneys("brick", H)
# The hanging sign stays a plain board.
f.beam("iron", (X(366), Y(330)), (X(366), Y(395)), .08, .5, .28)
f.box("red", X(364), X(368), Y(455), Y(400), .1, .5)
# Brown board, the open passage on the left and the bar on the right.
gate = s.box(X(163), .0, X(345), Y(572))
w1, door, w2 = s.box(X(388), 1.05, X(446), 2.75), s.box(X(454), .05, X(514), 2.8), s.box(X(522), 1.05, X(582), 2.75)
h.face(O, DEEP, top, [gate, w1, door, w2])
f.reveal(T, gate, -.42, 0)
f.box(T, X(163), X(345), .04, head, -2.42, -2.38, (0, 1, 3, 4, 5))
for p in (155, 346):
    f.box(T, X(p), X(p + 7), .0, head, -2.4, -.3, (0, 1, 4))
f.box(T, X(150), X(162), 0, head, 0, .06, (4,))
f.box(T, X(346), X(368), 0, head, 0, .08, (4,))
f.box(T, 0, W, top - .06, top + .28, 0, .15, (4,))
f.box(O, 0, W, head, top - .06, 0, .1, (4,))
h.sign("SIMMONS", X(490), X(594), Y(546), Y(525), .1, "gold", .2)
h.sign("7", X(164), X(180), Y(546), Y(528), .1, "gold", .2)
for w in (w1, w2):
    h.win(w, O, 3, 3, -.14, None, O, False, "clear")
    f.relief(T, s.box(w.bounds[0], .25, w.bounds[2], .9), .02, .02, "none")
h.door(door, O, O, .45, -.25, True, O)
for p in (380, 450, 518, 590):
    f.box(O, X(p) - .06, X(p) + .06, 0, head, 0, .08, (0, 4))
h.awning("red", X(372), X(606), Y(563), Y(568), .5, .12)
h.lights(X(375), X(604), Y(580), .45, 7)
h.counter(5.0, 8.0, O, "red")
h.goods(4.6, 8.3, (1.5, 2.0), ("gold", "red", "lamp"), 8)
h.lights(4.6, 8.4, 2.9, -1.1, 4)
h.cafe(5.2, -.8)
h.cafe(8.0, -.8)
h.save()
