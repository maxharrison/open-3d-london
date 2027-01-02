from block import *
B, D, IN = "brick", "stucco:dark", "stucco:in"
H = 13.8
h = Block("54", BASE | {B: (0x8f764a, 0, .9), D: (0x2a2c2f, 0, .6), IN: (0x6a4438, 0, .8), "stucco:white": (0xdcdad2, 0, .8), "gold": (0xc8a860, .3, .4),
                        "sash:grey": (0x4a4e52, 0, .6), "lamp": (0xffb060, 0, .4), "green": (0x2f8a50, 0, .6)}, [(147, 446, 795, 197)], H)
T = "stucco:white"
head = 3.4
h.body(B, head, inner=IN)
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [w for y0, y1 in ((512, 598), (375, 455), (250, 312)) for w in h.wins([(218, 262), (331, 376)], y0, y1)]
floor = Y(605)
h.face(B, floor, H, ups)
for w in ups:
    h.win(w, B, 3, 4 if w.bounds[3] < 10 else 3, -.17, "stone")
    x0, y0, x1, y1 = w.bounds
    f.box("iron", x0, x1, y1, y1 + .16, 0, .012, (4,))
arch = f.opening((X(175) + X(214)) / 2, (X(214) - X(175)) / 2, .1, Y(658), True, 8)
win = s.box(X(255), 1.15, X(330), Y(680))
d1 = s.box(X(331), .05, X(369), Y(682))
d2 = s.box(X(371), .05, X(428), Y(682))
h.face(T, DEEP, floor, [arch, win, d1, d2], .02)
f.relief(D, s.box(X(243), 0, W, floor).difference(s.union_all([win, d1, d2])), .05, .05, "none")
for q in (win, d1, d2):
    f.reveal(D, q, -.2, .05)
f.reveal(T, arch, -.3, .02)
f.relief("iron", arch, -.3, -.3, "none")
f.box("sash", arch.bounds[0], arch.bounds[2], Y(690), Y(686), -.3, -.25)
f.surround(T, arch, .12, .02, .07, False)
for a in (154, 225):
    f.box(T, X(a), X(a + 12), 0, Y(640), .02, .1)
f.box(T, X(149), X(241), Y(640), Y(612), 0, .13)
h.win(win, D, 2, 1, -.2, None, "iron", False)
for d in (d1, d2):
    f.relief("iron", d, -.2, -.2, "none")
    f.relief("sash:grey", d.buffer(-.08, join_style="mitre"), -.19, -.19, "none")
f.relief("iron", s.Polygon([(X(398), 2.2), (X(410), 1.9), (X(398), 1.6), (X(386), 1.9)]), -.2, -.17)
f.box("sash", X(383), X(410), 1.0, 1.06, -.2, -.14)
f.box("sash", X(342), X(358), 1.7, 2.1, -.2, -.19)
f.box("green", X(312), X(328), Y(733), Y(712), .05, .08)
f.railing("iron", X(252), X(330), 0, 1.15, .11, .14)
f.box(D, X(243), W, Y(668), Y(608), .03, .09)
h.sign("SAPPHIRE", X(262), X(424), Y(643), Y(618), .09, "gold", .13)
h.sign("GENTLEMAN'S CLUB", X(268), X(420), Y(664), Y(653) + .02, .09, "gold", .15)
f.box(T, 0, W, H - .45, H, 0, .1)
h.parapet(B, H, T)
h.prism("slate", h.slab(.9, 8.5), H - .35, 14.3)
for a, b in ((225, 285), (328, 390)):
    x0, x1 = X(a), X(b)
    f.box(T, x0, x1, 14.0, 15.1, -2.2, -1.0, (0,))
    h.win(s.box(x0 + .18, 14.15, x1 - .18, 14.9), T, 3, 2, -1.0 + .005, None) if False else None
    f.box("glass", x0 + .15, x1 - .15, 14.15, 14.9, -1.0, -.99, (4,))
    f.box(T, (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, 14.15, 14.9, -.99, -.97, (4,))
    f.box("slate", x0 - .1, x1 + .1, 15.1, 15.22, -2.3, -.9)
f.box("iron", 0, W, H + .55, H + .6, -.3, -.26)
h.chimneys(B, H)
h.save()
