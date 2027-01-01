from block import *
B, G, IN = "brick", "stucco:grey", "stucco:in"
h = Block("61", BASE | {B: (0x8c5a3c, 0, .9), "brick:light": (0xa06c46, 0, .9), "stucco": (0xe4e0d4, 0, .85), G: (0x45474a, 0, .7),
                        IN: (0x8a5c44, 0, .8), "wood": (0x9a6c40, 0, .7), "lamp": (0x5a62e8, 0, .4)}, [(176, 494, 949, 130)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
S, L = "stucco", "brick:light"
head = Y(826)
h.body(B, head, inner=IN, floor="wood")
r1 = h.wins([(240, 297), (362, 418)], 184, 249)
r2 = h.wins([(242, 298), (364, 420)], 329, 405)
arch = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(566), Y(476), True, 6) for a, b in ((244, 299), (368, 423))]
big = s.Polygon([(X(222), Y(734)), (X(452), Y(734)), (X(452), Y(652)), (X(420), Y(635)), (X(380), Y(624)), (X(340), Y(619)), (X(295), Y(624)), (X(250), Y(636)), (X(222), Y(654))])
h.face(B, head, H, r1 + r2 + arch + [big])
h.glaze(r1 + r2, B, 2, 2)
h.glaze(arch, B, 1, 2)
for w in r1:
    h.lintel(L, w, .25, .02)
for w in arch:
    f.relief(L, w.buffer(.24, quad_segs=2).difference(w).intersection(s.box(0, w.bounds[3] - .7, W, 99)), .02, .02, "none")
h.win(big, S, 6, 1, -.16, None, "sash", False, "clear")
f.box("sash", X(222), X(452), Y(667), Y(660), -.16, -.11)
f.relief(S, big.buffer(.25, join_style="mitre", mitre_limit=1.5).difference(big).intersection(s.box(0, Y(734), W, 99)), 0, .07)
f.box(S, X(328), X(353), Y(620), Y(582), 0, .1)
for a, b in ((180, 222), (452, 494)):
    for py in (650, 690, 728):
        f.box(S, X(a + (12 if py == 690 else 0)), X(b - (12 if py == 690 else 0)), Y(py), Y(py - 20), 0, .04, (4,))
for a, b in ((222, 446),):
    f.box(L, X(a), X(b), Y(447), Y(411), 0, .05)
f.sweep(B, [(0, Y(170)), (.08, Y(160)), (.08, Y(150))], 0, W, False)
f.row("brick:light", 0, W, .22, .11, Y(168), Y(156), 0, .12)
f.cornice(B, 0, W, Y(140), Y(128), .14, ends=False)
h.parapet(B, H, B)
f.box(B, W * .25, W * .75, H, H + .3, -.4, .02)
h.sign("KU", X(326), X(358), Y(668), Y(646), -.08, "lamp", .16)
# Ground floor.
d1 = s.box(X(196), .05, X(240), Y(836))
op = s.box(X(262), .05, X(352), Y(826))
w1 = s.box(X(356), .6, X(470), Y(830))
h.face(G, DEEP, head, [d1, op, w1], .02)
h.door(d1, G, "sash", 0, -.18, False, G)
f.reveal(G, op, -.2, 0)
h.door(s.box(X(352) - .05, .05, X(400), Y(826)), G, "wood", 0, -.22, False, G) if False else None
h.shopwin(w1, G, 3, "wood")
f.box(G, 0, W, head, Y(745), 0, .06)
h.awning(G, X(192), W - .02, Y(745), Y(803), .8, .4)
h.sign("LITTLE KU", X(280), X(420), Y(803) - .33, Y(803) - .08, .8, "sash", .17)
h.counter(X(300), X(420), "stone", "wood", -2.0)
h.goods(1.0, W - .6, (1.5, 2.0), ("sash", "lamp", "wood"), 6)
h.cafe(X(420), -.9)
for px in (260, 320, 380, 430):
    f.box("sash", X(px), X(px) + .08, head + .6, head + 1.1, -2.2, -2.1, (0, 3, 5))
h.save()
