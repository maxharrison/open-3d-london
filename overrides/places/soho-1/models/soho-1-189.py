from u_h9 import *
h = make("189", {"stone:pale": (0xcfcabd, 0, .85), "iron:frame": (0x3c4640, .4, .4), "gold": (0xb89860, .3, .4), "red": (0x9c2c24, 0, .6)},
         (136, 457, 1262, 225), 23.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
S, F = "stone:pale", "iron:frame"
head = 6.4
h.body(S, head, inner=IN, floor="wood", cap=4)
big = px(h, 183, 399, Y(938), Y(562))
ups = h.wins([(190, 245), (260, 318), (333, 392)], 418, 545)
h.face(S, head, H, [big] + ups)
for w in ups:
    h.win(w, S, 2, 3, -.2, None, F, False)
x0, y0, x1, y1 = big.bounds
f.reveal(S, big, -.25, 0)
f.relief("glass", big, -.25, -.25, "none")
for k in range(10):
    c = x0 + k * (x1 - x0) / 9
    f.box(F, c - .03, c + .03, y0, y1, -.25, -.2, (0, 1, 4))
for a, b in ((665, 708), (800, 845)):
    f.box(F, x0, x1, Y(b), Y(a), -.25, -.18)
for py in (590, 730, 870, 938, 565):
    f.box(F, x0, x1, Y(py) - .03, Y(py) + .03, -.25, -.19, (4,))
for a, b in ((140, 178), (408, 450)):
    f.box(S, X(a), X(b), Y(920), Y(420), 0, .14)
    f.box(S, X(a) - .05, X(b) + .05, Y(435), Y(405), 0, .2)
    f.bump("stone", X((a + b) / 2), Y(580), .25, .14, .06, 4)
f.box(S, X(183), X(399), Y(558), Y(515), 0, .08)
for a in (215, 290, 365):
    f.relief("stone", s.Polygon([(X(a - 18), Y(537)), (X(a), Y(524)), (X(a + 18), Y(537)), (X(a), Y(548))]), .08, .11)
f.cornice(S, 0, W, Y(942), Y(915), .25, ends=False)
f.box(S, X(138), X(455), Y(405), Y(345), 0, .15)
for k in range(9):
    a = .25 + k * (W - .65) / 8
    f.box(S, a, a + .18, Y(390), Y(335), .15, .55)
f.box(S, 0, W, Y(340), Y(300), 0, .65)
f.box("stone", 0, W, Y(300), Y(280), 0, .75)
f.box(S, 0, W, Y(280), H, -.4, .15)
for a in (200, 390):
    f.box(S, X(a - 30), X(a + 30), H, H + .5, -.4, .05)
t = np.linspace(0, np.pi, 13)
cx, r = (X(172) + X(405)) / 2, (X(405) - X(172)) / 2
sp = Y(1100)
opening = s.Polygon([(X(172), .1), (X(405), .1)] + [(cx + r * np.cos(q), sp + r * np.sin(q)) for q in t])
h.face(S, DEEP, head, [opening])
f.reveal(S, opening, -.35, 0)
upper = opening.intersection(s.box(0, sp + .25, W, 9))
lower = opening.intersection(s.box(0, 0, W, sp - .05))
f.relief("glass", upper, -.35, -.35, "none")
f.relief("clear", lower, -.35, -.35, "none")
for k in range(1, 8):
    c = X(172) + k * (X(405) - X(172)) / 8
    f.relief(F, s.box(c - .025, sp, c + .025, 9).intersection(opening), -.35, -.31, "none")
for y in (sp + .9, sp + 1.6):
    f.relief(F, s.box(0, y, W, y + .05).intersection(opening), -.35, -.32, "none")
f.box(F, X(172), X(405), sp - .1, sp + .3, -.35, -.24)
h.sign("22", X(260), X(305), sp - .06, sp + .26, -.23, "sash", .17)
for a in (172, 238, 268, 298, 328, 398):
    f.box(F, X(a), X(a) + .08, .1, sp - .1, -.35, -.28)
f.box(F, X(172), X(405), .1, .3, -.35, -.28)
f.box(F, X(172), X(405), 2.6, 2.68, -.35, -.3)
f.box("red", X(358), X(392), .55, 1.0, -.34, -.3)
f.box("stone", X(276), X(292), Y(975), Y(930), 0, .14)
h.counter(1.4, 3.4, "stone", "wood")
h.goods(3.8, 5.8, (1.2, 1.9), ("sash", "gold", "red", "wood"), 5)
h.cafe(5.0, -1.1)
h.lights(.8, 6, 3.0, -1.0, 4)
h.lights(.8, 6, 5.8, -1.0, 4)
h.chimneys(S, H)
h.save()
